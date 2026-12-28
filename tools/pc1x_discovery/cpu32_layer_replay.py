"""Bounded replay of decoded instructions in a private image and scratch memory."""

from __future__ import annotations

from dataclasses import dataclass

from capstone import m68k as m

from . import cpu32_memory as mem
from . import cpu32_trace as cpu

A0, A1, A2, A3, A4, A5, A6, SP = (getattr(m, f"M68K_REG_A{i}") for i in range(8))
D0 = m.M68K_REG_D0
SR = m.M68K_REG_SR
REGISTERS = (*range(D0, D0 + 8), *range(A0, SP + 1))
INDEXED = {m.M68K_AM_AREGI_INDEX_8_BIT_DISP, m.M68K_AM_AREGI_INDEX_BASE_DISP,
           m.M68K_AM_PCI_INDEX_8_BIT_DISP, m.M68K_AM_PCI_INDEX_BASE_DISP}
PC_INDEXED = {m.M68K_AM_PCI_INDEX_8_BIT_DISP, m.M68K_AM_PCI_INDEX_BASE_DISP}
COMPARE = {"cmp", "cmpi", "cmpa"}
LOGICAL = {"and", "andi", "or", "ori", "eor", "eori"}
BRANCH_FLAGS = {name: bits for names, bits in (
    (("beq", "bne"), 4), (("bpl", "bmi"), 8), (("bge", "blt"), 10),
    (("bgt", "ble"), 14), (("bhi", "bls"), 5), (("bcc", "bhs", "bcs", "blo"), 1),
    (("bvc", "bvs"), 2),
) for name in names}


def mask(width):
    return (1 << (width * 8)) - 1


class ReplayStop(ValueError):
    def __init__(self, reason, site, target=None):
        super().__init__(reason)
        self.reason = reason
        self.site = site
        self.target = target
        self.accesses = ()
        self.transfers = ()


@dataclass(frozen=True)
class Access:
    site: int
    kind: str
    address: int
    width: int
    value: int
    known_bits: int
    writer: int | None = None
    last_writers: tuple[Access | None, ...] = ()

    def detail(self):
        return dict(site=self.site, kind=self.kind, address=self.address, width=self.width, value=self.value,
                    known_bits=self.known_bits, writer=self.writer,
                    last_writers=[event.writer if event else None for event in self.last_writers])


class Replay:
    """Interpret only the addressed slice. Writes are confined to explicit scratch regions."""

    def __init__(self, image, regions, registers=None, storage=None):
        self.image = image
        self.regions = tuple(regions)
        self.memory = dict(storage or {})
        self.registers = dict.fromkeys(REGISTERS, 0)
        self.registers.update(registers or {})
        self.register_known = dict.fromkeys(registers or {}, mask(4))
        self.flags = 0
        self.flags_known = 0
        self.memory_unknown = {}
        self.last_writer = {}
        self.write_number = 0
        self.site = 0
        self.accesses = []
        self.transfers = []
        self.register_observer = None

    def fork(self, *, registers=None, resume=False):
        """Carry byte ownership across phases. Resume also carries CPU state."""
        state = Replay(self.image, self.regions, registers, self.memory)
        state.memory_unknown.update(self.memory_unknown)
        state.last_writer.update(self.last_writer)
        state.write_number = self.write_number
        if resume:
            state.registers.update(self.registers)
            state.register_known = self.register_known.copy()
            state.flags = self.flags
            state.flags_known = self.flags_known
        return state

    def inside_scratch(self, address, width):
        return any(base <= address < address + width <= end for base, end in self.regions)

    def _memory_bits(self, address, width):
        last_writers = ()
        if self.inside_scratch(address, width):
            try:
                raw = bytes(self.memory[address + i] for i in range(width))
            except KeyError:
                raise ReplayStop("uninitialized scratch read", self.site, address) from None
            known = int.from_bytes(bytes(255 ^ self.memory_unknown.get(address + i, 0)
                                         for i in range(width)), "big")
            last_writers = tuple(self.last_writer.get(address + i) for i in range(width))
        else:
            raw = self.image.read(address, width)
            if raw is None:
                raise ReplayStop("read outside the image and scratch", self.site, address)
            known = mask(width)
        value = int.from_bytes(raw, "big")
        self.accesses.append(Access(self.site, "read", address, width, value, known, last_writers=last_writers))
        return value, known

    def load(self, address, width):
        value, known = self._memory_bits(address, width)
        if known != mask(width):
            raise ReplayStop("unknown data in scratch read", self.site, address)
        return value

    def store(self, address, width, value, known=None):
        if not self.inside_scratch(address, width):
            raise ReplayStop("write outside scratch", self.site, address)
        value &= mask(width)
        known = mask(width) if known is None else known & mask(width)
        self.write_number += 1
        access = Access(self.site, "write", address, width, value, known, writer=self.write_number)
        for i, (octet, valid) in enumerate(zip(value.to_bytes(width, "big"), known.to_bytes(width, "big"), strict=True)):
            cell = address + i
            self.memory[cell] = octet
            self.last_writer[cell] = access
            if valid == 255:
                self.memory_unknown.pop(cell, None)
            else:
                self.memory_unknown[cell] = 255 ^ valid
        self.accesses.append(access)
        return access

    def _register_bits(self, register, width):
        bits = mask(width)
        if register == SR:
            return self.flags & bits, self.flags_known & bits
        if register in self.registers:
            return self.registers[register] & bits, self.register_known.get(register, 0) & bits
        raise ReplayStop("unsupported register", self.site, register)

    def read_register(self, register, width=4):
        value, known = self._register_bits(register, width)
        if known != mask(width):
            raise ReplayStop("unknown register read", self.site, register)
        return value

    def _put_register(self, register, width, value, known):
        bits = mask(width)
        if register == SR:
            self.flags = (self.flags & ~bits) | (value & bits)
            self.flags_known = (self.flags_known & ~bits) | (known & bits)
        elif register in self.registers:
            self.registers[register] = (self.registers[register] & ~bits) | (value & bits)
            self.register_known[register] = (self.register_known.get(register, 0) & ~bits) | (known & bits)
            if self.register_observer is not None:
                self.register_observer(register, self.site)
        else:
            raise ReplayStop("unsupported register", self.site, register)

    def address(self, insn, operand, width=0):
        mode = operand.address_mode
        absolute = cpu.absolute_operand(insn, operand)
        if absolute is not None:
            return mem.signed(absolute, 16) & mask(4) if mode == m.M68K_AM_ABSOLUTE_DATA_SHORT else absolute
        if mode in (mem.REG_INDIRECT, mem.POST_INC, mem.PRE_DEC):
            register = operand.reg
            address = self.read_register(register)
            step = 2 if register == SP and width == 1 else width
            if mode == mem.PRE_DEC:
                address -= step
                self._put_register(register, 4, address, mask(4))
            elif mode == mem.POST_INC:
                self._put_register(register, 4, address + step, mask(4))
            return address & mask(4)
        info = operand.mem
        if mode == mem.REG_DISP:
            return (self.read_register(info.base_reg) + info.disp) & mask(4)
        if mode in INDEXED and not info.out_disp:
            # Capstone reports the full-extension PC-indexed source as AREGI
            # base displacement in some versions, while retaining PC as base.
            # Accept only the direct, non-base-suppressed encoding witnessed
            # here; leave other ambiguous or memory-indirect forms closed.
            raw = bytes(insn.bytes)
            pc_full = (mode == m.M68K_AM_AREGI_INDEX_BASE_DISP
                       and info.base_reg == m.M68K_REG_PC and len(raw) >= 4
                       and int.from_bytes(raw[:2], "big") & 0x3f == 0x3b
                       and int.from_bytes(raw[2:4], "big") & 0x0187 == 0x0100)
            pc_relative = mode in PC_INDEXED or pc_full
            bases = {m.M68K_REG_INVALID, m.M68K_REG_PC} if pc_relative else {m.M68K_REG_INVALID}
            if ((info.base_reg not in bases and info.base_reg not in self.registers)
                    or (info.index_reg != m.M68K_REG_INVALID and info.index_reg not in self.registers)):
                raise ReplayStop("unsupported index register", self.site)
            base = insn.address + 2 if pc_relative else 0
            if not pc_relative and info.base_reg != m.M68K_REG_INVALID:
                base = self.read_register(info.base_reg)
            index = 0
            if info.index_reg != m.M68K_REG_INVALID:
                index_width = 4 if info.index_size else 2
                index = mem.signed(self.read_register(info.index_reg, index_width), 8 * index_width)
            displacement = mem.signed(info.in_disp, 32) if info.in_disp else info.disp
            return (base + displacement + index * (info.scale or 1)) & mask(4)
        raise ReplayStop("unsupported effective address", self.site)

    def _source_bits(self, insn, operand, width):
        if operand.type == m.M68K_OP_IMM:
            return operand.imm & mask(width), mask(width)
        if operand.type == m.M68K_OP_REG:
            return self._register_bits(operand.reg, width)
        return self._memory_bits(self.address(insn, operand, width), width)

    def source(self, insn, operand, width):
        if operand.type == m.M68K_OP_IMM:
            return operand.imm & mask(width)
        if operand.type == m.M68K_OP_REG:
            return self.read_register(operand.reg, width)
        return self.load(self.address(insn, operand, width), width)

    def destination(self, insn, operand, width):
        return (True, operand.reg) if operand.type == m.M68K_OP_REG else (False, self.address(insn, operand, width))

    def read_destination(self, destination, width):
        register, position = destination
        return self.read_register(position, width) if register else self.load(position, width)

    def _destination_bits(self, destination, width):
        register, position = destination
        return self._register_bits(position, width) if register else self._memory_bits(position, width)

    def write_destination(self, destination, width, value, known=None):
        register, position = destination
        known = mask(width) if known is None else known
        if register:
            self._put_register(position, width, value, known)
        else:
            self.store(position, width, value, known)

    def set_flags(self, value, width, *, carry=False, overflow=False, known=None):
        result = value & mask(width)
        sign = 1 << (width * 8 - 1)
        negative = bool(result & sign)
        known = mask(width) if known is None else known
        self.flags = (self.flags & ~15) | (negative << 3) | ((result == 0) << 2) | (overflow << 1) | carry
        # Only NZVC is modeled. In particular the extend bit is not inferred.
        zero_known = known == mask(width) or bool(result & known)
        self.flags_known = 3 | (bool(known & sign) << 3) | (zero_known << 2)

    def condition(self, operation):
        if operation == "bra":
            return True
        required = BRANCH_FLAGS.get(operation)
        if required is None:
            raise ReplayStop("unsupported branch condition", self.site)
        if self.flags_known & required != required:
            raise ReplayStop("unknown branch flags", self.site, required)
        negative, zero, overflow, carry = (bool(self.flags & bit) for bit in (8, 4, 2, 1))
        known = {
            "beq": zero, "bne": not zero, "bpl": not negative, "bmi": negative,
            "bge": negative == overflow, "blt": negative != overflow, "bgt": not zero and negative == overflow,
            "ble": zero or negative != overflow, "bhi": not carry and not zero, "bls": carry or zero,
            "bcc": not carry, "bhs": not carry, "bcs": carry, "blo": carry,
            "bvc": not overflow, "bvs": overflow,
        }
        return known[operation]

    def binary(self, operation, left, right, width):
        if operation in {"add", "addi", "addq", "sub", "subi", "subq"} | COMPARE:
            subtract = operation not in {"add", "addi", "addq"}
            result = left - right if subtract else left + right
            bits = width * 8
            signed = mem.signed(left, bits) + (-1 if subtract else 1) * mem.signed(right, bits)
            self.set_flags(result, width, carry=(left < right if subtract else result > mask(width)),
                           overflow=mem.signed(signed, bits) != signed)
            return result
        if operation in {"lsl", "lsr", "asr", "asl", "ror"}:
            if not 0 <= right < width * 8:
                raise ReplayStop("unsupported shift", self.site)
            if operation in {"lsl", "asl"}:
                result = left << right
                carry = bool(right and left & (1 << (width * 8 - right)))
            elif operation == "ror" and right:
                result = (left >> right) | (left << (width * 8 - right))
                carry = bool(left & (1 << (right - 1)))
            else:
                result = (mem.signed(left, width * 8) if operation == "asr" else left) >> right
                carry = bool(right and left & (1 << (right - 1)))
            signed_result = mem.signed(left, width * 8) << right
            self.set_flags(result, width, carry=carry, overflow=(operation == "asl" and mem.signed(result, width * 8) != signed_result))
            return result
        raise ReplayStop("unsupported binary instruction", self.site)

    def logical(self, operation, left, right):
        lhs, lhs_known = left
        rhs, rhs_known = right
        known = lhs_known & rhs_known
        if operation.startswith("and"):
            return lhs & rhs, known | (lhs_known & ~lhs) | (rhs_known & ~rhs)
        if operation.startswith("or"):
            return lhs | rhs, known | (lhs_known & lhs) | (rhs_known & rhs)
        return lhs ^ rhs, known

    def push(self, width, value, known=None):
        address = (self.read_register(SP) - width) & mask(4)
        self._put_register(SP, 4, address, mask(4))
        self.store(address, width, value, known)

    def _pop_bits(self, width):
        address = self.read_register(SP)
        bits = self._memory_bits(address, width)
        self._put_register(SP, 4, address + width, mask(4))
        return bits

    def step(self, insn):
        self.site = insn.address
        following = self.site + insn.size
        operation = cpu.operation(insn)
        operands = insn.operands
        width = mem.size(insn)
        if operation in cpu.CALLS | {"jmp", "rts"}:
            if operation == "rts":
                stack = self.read_register(SP)
                target = self.load(stack, 4)
                self._put_register(SP, 4, stack + 4, mask(4))
            else:
                target = cpu.branch_target(insn)
                if target is None:
                    target = self.address(insn, operands[0])
                if operation in cpu.CALLS:
                    self.push(4, following)
            self.transfers.append((self.site, operation, target))
            return target
        if operation.startswith("db") and any(o.type == m.M68K_OP_BR_DISP for o in operands):
            if operation == "dbra" or not self.condition(operation[1:]):
                target = (True, operands[0].reg)
                value = (self.read_destination(target, 2) - 1) & mask(2)
                self.write_destination(target, 2, value)
                if value != mask(2):
                    return cpu.branch_target(insn)
            return following
        if operation.startswith("b") and any(o.type == m.M68K_OP_BR_DISP for o in operands):
            return cpu.branch_target(insn) if self.condition(operation) else following
        if operation == "nop":
            return following
        if operation in {"link", "unlk"}:
            frame = operands[0].reg
            if operation == "link":
                self.push(4, *self._register_bits(frame, 4))
                stack = self.read_register(SP)
                self._put_register(frame, 4, stack, mask(4))
                self._put_register(SP, 4, stack + mem.signed(operands[1].imm, width * 8), mask(4))
            else:
                self._put_register(SP, 4, self.read_register(frame), mask(4))
                self._put_register(frame, 4, *self._pop_bits(4))
            return following
        if operation == "movem" and width == 4:
            if operands[0].type == m.M68K_OP_REG_BITS and operands[1].address_mode == mem.PRE_DEC and operands[1].reg == SP:
                for i, register in reversed(tuple(enumerate(REGISTERS))):
                    if operands[0].register_bits & (1 << i):
                        self.push(4, *self._register_bits(register, 4))
            elif operands[1].type == m.M68K_OP_REG_BITS and operands[0].address_mode == mem.POST_INC and operands[0].reg == SP:
                for i, register in enumerate(REGISTERS):
                    if operands[1].register_bits & (1 << i):
                        self._put_register(register, 4, *self._pop_bits(4))
            elif operands[0].type == m.M68K_OP_REG_BITS and operands[1].address_mode in {mem.REG_INDIRECT, mem.REG_DISP}:
                address = self.address(insn, operands[1])
                for i, register in enumerate(REGISTERS):
                    if operands[0].register_bits & (1 << i):
                        self.store(address, 4, *self._register_bits(register, 4))
                        address += 4
            else:
                raise ReplayStop("unsupported MOVEM mode", self.site)
            return following
        if operation in {"lea", "pea"}:
            address = self.address(insn, operands[0])
            if operation == "pea":
                self.push(4, address)
            else:
                self._put_register(operands[1].reg, 4, address, mask(4))
            return following
        if operation == "swap":
            register = operands[0].reg
            value, known = self._register_bits(register, 4)
            value = (value >> 16) | ((value & mask(2)) << 16)
            known = (known >> 16) | ((known & mask(2)) << 16)
            self._put_register(register, 4, value, known)
            self.set_flags(value, 4, known=known)
            return following
        if operation == "exg" and all(op.type == m.M68K_OP_REG and op.reg in REGISTERS for op in operands):
            left, right = (op.reg for op in operands)
            lhs, rhs = self._register_bits(left, 4), self._register_bits(right, 4)
            self._put_register(left, 4, *rhs)
            self._put_register(right, 4, *lhs)
            return following
        if operation == "moveq":
            value = mem.signed(operands[0].imm, 8)
            self.write_destination((True, operands[1].reg), 4, value)
            self.set_flags(value, 4)
            return following
        if width not in (1, 2, 4):
            raise ReplayStop("unsupported instruction width", self.site)
        if operation in {"move", "movea"}:
            value, known = self._source_bits(insn, operands[0], width)
            target = self.destination(insn, operands[1], width)
            if operation == "move":
                self.write_destination(target, width, value, known)
                if target != (True, SR):
                    self.set_flags(value, width, known=known)
            else:
                sign = 1 << (8 * width - 1)
                extension = mask(4) ^ mask(width) if known & sign else 0
                self.write_destination(target, 4, mem.signed(value, width * 8), known | extension)
            return following
        if operation in {"adda", "suba"}:
            register = operands[1].reg
            if operation == "suba" and width == 4 and operands[0].type == m.M68K_OP_REG and operands[0].reg == register:
                # SUBA.L An,An is a full-width zero idiom and does not need
                # the old value or modify the condition flags.
                self._put_register(register, 4, 0, mask(4))
                return following
            value = mem.signed(self.source(insn, operands[0], width), width * 8)
            result = self.read_register(register) + (-value if operation == "suba" else value)
            self._put_register(register, 4, result, mask(4))
            return following
        if operation in {"addq", "subq"} and operands[1].type == m.M68K_OP_REG and operands[1].reg in mem.ADDRESS_REGS:
            register = operands[1].reg
            result = self.read_register(register) + operands[0].imm * (-1 if operation == "subq" else 1)
            self._put_register(register, 4, result, mask(4))
            return following
        if operation in {"btst", "bset", "bclr"}:
            destination = self.destination(insn, operands[1], 1)
            bit_width = 4 if destination[0] else 1
            old, known = self._destination_bits(destination, bit_width)
            index, index_known = self._source_bits(insn, operands[0], bit_width)
            index_mask = 8 * bit_width - 1
            if index_known & index_mask != index_mask:
                raise ReplayStop("unknown bit index", self.site)
            bit = 1 << (index & index_mask)
            self.flags = (self.flags & ~4) | ((old & bit == 0) << 2)
            self.flags_known = (self.flags_known & ~4) | (bool(known & bit) << 2)
            if operation != "btst":
                self.write_destination(destination, bit_width, old | bit if operation == "bset" else old & ~bit,
                                       known | bit)
            return following
        if operation == "tst":
            value, known = self._destination_bits(self.destination(insn, operands[0], width), width)
            self.set_flags(value, width, known=known)
            return following
        if operation in {"ext", "extb", "clr", "not", "neg"}:
            destination = self.destination(insn, operands[0], width)
            source_width = (1 if width == 2 or operation == "extb" else 2) if operation in {"ext", "extb"} else width
            value = 0 if operation == "clr" else self.read_destination(destination, source_width)
            original = value
            if operation in {"ext", "extb"}:
                value = mem.signed(value, source_width * 8)
            elif operation == "not":
                value = ~value
            elif operation == "neg":
                value = -value
            self.write_destination(destination, width, value)
            self.set_flags(value, width, carry=(operation == "neg" and original != 0),
                           overflow=(operation == "neg" and original == 1 << (width * 8 - 1)))
            return following
        if len(operands) != 2:
            raise ReplayStop("unsupported operand count", self.site)
        if operation in LOGICAL:
            source = self._source_bits(insn, operands[0], width)
            destination = self.destination(insn, operands[1], width)
            value, known = self.logical(operation, self._destination_bits(destination, width), source)
            self.write_destination(destination, width, value, known)
            if destination != (True, SR):
                self.set_flags(value, width, known=known)
            return following
        source = self.source(insn, operands[0], width)
        if operation == "divs" and width == 2 and operands[1].type == m.M68K_OP_REG:
            divisor = mem.signed(source, 16)
            dividend = mem.signed(self.read_register(operands[1].reg), 32)
            if divisor == 0:
                raise ReplayStop("signed division by zero", self.site)
            quotient = abs(dividend) // abs(divisor)
            if (divisor < 0) != (dividend < 0):
                quotient = -quotient
            if not -32768 <= quotient <= 32767:
                raise ReplayStop("signed division overflow", self.site)
            remainder = dividend - divisor * quotient
            self.write_destination((True, operands[1].reg), 4, ((remainder & mask(2)) << 16) | (quotient & mask(2)))
            self.set_flags(quotient, 2)
            return following
        dest_width = 4 if operation == "cmpa" else width
        destination = self.destination(insn, operands[1], dest_width)
        left = self.read_destination(destination, dest_width)
        if operation in {"muls", "mulu"} and width == 2:
            value = mem.signed(left, 16) * mem.signed(source, 16) if operation == "muls" else left * source
            self.write_destination(destination, 4, value)
            self.set_flags(value, 4)
        else:
            right = (mem.signed(source, width * 8) & mask(4)) if operation == "cmpa" else source
            value = self.binary(operation, left, right, dest_width)
            if operation not in COMPARE:
                self.write_destination(destination, dest_width, value)
        return following

    def run(self, entry, stop, limit=2000):
        site = entry
        for _ in range(limit):
            if stop(self, site):
                return site
            self.site = site
            insn = self.image.decode(site)
            if insn is None:
                raise ReplayStop("unresolved transfer or unsupported decode", site)
            site = self.step(insn)
        raise ReplayStop("instruction budget exceeded", site)
