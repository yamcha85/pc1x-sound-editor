"""Bounded replay of decoded instructions in a private image and scratch memory."""

from __future__ import annotations

from dataclasses import dataclass

from capstone import m68k as m

from . import cpu32_memory as mem
from . import cpu32_trace as cpu

A0, A1, A2, A3, A4, A5, A6, SP = (getattr(m, f"M68K_REG_A{i}") for i in range(8))
D0 = m.M68K_REG_D0
SR = m.M68K_REG_SR
INDEXED = {m.M68K_AM_AREGI_INDEX_8_BIT_DISP, m.M68K_AM_AREGI_INDEX_BASE_DISP,
           m.M68K_AM_PCI_INDEX_8_BIT_DISP, m.M68K_AM_PCI_INDEX_BASE_DISP}
PC_INDEXED = {m.M68K_AM_PCI_INDEX_8_BIT_DISP, m.M68K_AM_PCI_INDEX_BASE_DISP}
COMPARE = {"cmp", "cmpi", "cmpa"}


def mask(width):
    return (1 << (width * 8)) - 1


class ReplayStop(ValueError):
    def __init__(self, reason, site, target=None):
        super().__init__(reason)
        self.reason = reason
        self.site = site
        self.target = target


@dataclass(frozen=True)
class Access:
    site: int
    kind: str
    address: int
    width: int
    value: int


class Replay:
    """Interpret only the addressed slice. Writes are confined to explicit scratch regions."""

    def __init__(self, image, regions, registers=None, storage=None):
        self.image = image
        self.regions = tuple(regions)
        self.memory = dict(storage or {})
        self.registers = {reg: 0 for reg in (*range(D0, D0 + 8), *range(A0, SP + 1))}
        self.registers.update(registers or {})
        self.flags = 0
        self.site = 0
        self.accesses = []
        self.transfers = []

    def inside_scratch(self, address, width):
        return any(base <= address < address + width <= end for base, end in self.regions)

    def load(self, address, width):
        if self.inside_scratch(address, width):
            try:
                raw = bytes(self.memory[address + i] for i in range(width))
            except KeyError:
                raise ReplayStop("uninitialized scratch read", self.site, address) from None
        else:
            raw = self.image.read(address, width)
            if raw is None:
                raise ReplayStop("read outside the image and scratch", self.site, address)
        value = int.from_bytes(raw, "big")
        self.accesses.append(Access(self.site, "read", address, width, value))
        return value

    def store(self, address, width, value):
        if not self.inside_scratch(address, width):
            raise ReplayStop("write outside scratch", self.site, address)
        value &= mask(width)
        self.memory.update((address + i, octet) for i, octet in enumerate(value.to_bytes(width, "big")))
        self.accesses.append(Access(self.site, "write", address, width, value))

    def address(self, insn, operand, width=0):
        mode = operand.address_mode
        absolute = cpu.absolute_operand(insn, operand)
        if absolute is not None:
            return mem.signed(absolute, 16) & mask(4) if mode == m.M68K_AM_ABSOLUTE_DATA_SHORT else absolute
        if mode in (mem.REG_INDIRECT, mem.POST_INC, mem.PRE_DEC):
            register = operand.reg
            address = self.registers[register]
            step = 2 if register == SP and width == 1 else width
            if mode == mem.PRE_DEC:
                address -= step
                self.registers[register] = address
            elif mode == mem.POST_INC:
                self.registers[register] += step
            return address
        info = operand.mem
        if mode == mem.REG_DISP:
            return (self.registers[info.base_reg] + info.disp) & mask(4)
        if mode in INDEXED and not info.out_disp:
            bases = {m.M68K_REG_INVALID, m.M68K_REG_PC} if mode in PC_INDEXED else {m.M68K_REG_INVALID}
            if ((info.base_reg not in bases and info.base_reg not in self.registers)
                    or (info.index_reg != m.M68K_REG_INVALID and info.index_reg not in self.registers)):
                raise ReplayStop("unsupported index register", self.site)
            base = insn.address + 2 if mode in PC_INDEXED else self.registers.get(info.base_reg, 0)
            index = mem.signed(self.registers.get(info.index_reg, 0), 32 if info.index_size else 16)
            displacement = mem.signed(info.in_disp, 32) if info.in_disp else info.disp
            return (base + displacement + index * (info.scale or 1)) & mask(4)
        raise ReplayStop("unsupported effective address", self.site)

    def source(self, insn, operand, width):
        if operand.type == m.M68K_OP_IMM:
            return operand.imm & mask(width)
        if operand.type == m.M68K_OP_REG:
            if operand.reg == SR:
                return self.flags
            if operand.reg in self.registers:
                return self.registers[operand.reg] & mask(width)
            raise ReplayStop("unsupported source register", self.site)
        return self.load(self.address(insn, operand, width), width)

    def destination(self, insn, operand, width):
        return (True, operand.reg) if operand.type == m.M68K_OP_REG else (False, self.address(insn, operand, width))

    def read_destination(self, destination, width):
        register, position = destination
        if register:
            if position == SR:
                return self.flags & mask(width)
            if position not in self.registers:
                raise ReplayStop("unsupported destination register", self.site)
            return self.registers[position] & mask(width)
        return self.load(position, width)

    def write_destination(self, destination, width, value):
        register, position = destination
        if register:
            if position == SR:
                self.flags = value & mask(width)
            elif position in self.registers:
                self.registers[position] = (self.registers[position] & ~mask(width)) | (value & mask(width))
            else:
                raise ReplayStop("unsupported destination register", self.site)
        else:
            self.store(position, width, value)

    def set_flags(self, value, width, *, carry=False, overflow=False):
        result = value & mask(width)
        negative = bool(result & (1 << (width * 8 - 1)))
        self.flags = (self.flags & ~15) | (negative << 3) | ((result == 0) << 2) | (overflow << 1) | carry

    def condition(self, operation):
        negative, zero, overflow, carry = (bool(self.flags & bit) for bit in (8, 4, 2, 1))
        known = {
            "bra": True, "beq": zero, "bne": not zero, "bpl": not negative, "bmi": negative,
            "bge": negative == overflow, "blt": negative != overflow, "bgt": not zero and negative == overflow,
            "ble": zero or negative != overflow, "bhi": not carry and not zero, "bls": carry or zero,
            "bcc": not carry, "bhs": not carry, "bcs": carry, "blo": carry,
            "bvc": not overflow, "bvs": overflow,
        }
        if operation not in known:
            raise ReplayStop("unsupported branch condition", self.site)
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
        if operation in {"and", "andi", "or", "ori", "eor", "eori"}:
            result = left & right if operation.startswith("and") else left ^ right if operation.startswith("eor") else left | right
        elif operation in {"lsl", "lsr", "asr", "asl", "ror"}:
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
        else:
            raise ReplayStop("unsupported binary instruction", self.site)
        self.set_flags(result, width)
        return result

    def push(self, width, value):
        self.registers[SP] -= width
        self.store(self.registers[SP], width, value)

    def pop(self, width):
        result = self.load(self.registers[SP], width)
        self.registers[SP] += width
        return result

    def step(self, insn):
        self.site = insn.address
        following = self.site + insn.size
        operation = cpu.operation(insn)
        operands = insn.operands
        width = mem.size(insn)
        if operation in cpu.CALLS | {"jmp", "rts"}:
            if operation == "rts":
                target = self.pop(4)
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
                self.push(4, self.registers[frame])
                self.registers[frame] = self.registers[SP]
                self.registers[SP] += mem.signed(operands[1].imm, width * 8)
            else:
                self.registers[SP] = self.registers[frame]
                self.registers[frame] = self.pop(4)
            return following
        if operation == "movem" and width == 4:
            registers = (*range(D0, D0 + 8), *range(A0, SP + 1))
            if operands[0].type == m.M68K_OP_REG_BITS and operands[1].address_mode == mem.PRE_DEC and operands[1].reg == SP:
                for i, register in reversed(tuple(enumerate(registers))):
                    if operands[0].register_bits & (1 << i):
                        self.push(4, self.registers[register])
            elif operands[1].type == m.M68K_OP_REG_BITS and operands[0].address_mode == mem.POST_INC and operands[0].reg == SP:
                for i, register in enumerate(registers):
                    if operands[1].register_bits & (1 << i):
                        self.registers[register] = self.pop(4)
            elif operands[0].type == m.M68K_OP_REG_BITS and operands[1].address_mode in {mem.REG_INDIRECT, mem.REG_DISP}:
                address = self.address(insn, operands[1])
                for i, register in enumerate(registers):
                    if operands[0].register_bits & (1 << i):
                        self.store(address, 4, self.registers[register])
                        address += 4
            else:
                raise ReplayStop("unsupported MOVEM mode", self.site)
            return following
        if operation in {"lea", "pea"}:
            address = self.address(insn, operands[0])
            if operation == "pea":
                self.push(4, address)
            else:
                self.registers[operands[1].reg] = address
            return following
        if operation == "swap":
            register = operands[0].reg
            value = self.registers[register] & mask(4)
            self.registers[register] = (value >> 16) | ((value & mask(2)) << 16)
            self.set_flags(self.registers[register], 4)
            return following
        if operation == "moveq":
            value = mem.signed(operands[0].imm, 8)
            self.write_destination((True, operands[1].reg), 4, value)
            self.set_flags(value, 4)
            return following
        if width not in (1, 2, 4):
            raise ReplayStop("unsupported instruction width", self.site)
        if operation in {"move", "movea", "adda", "suba"}:
            value = self.source(insn, operands[0], width)
            target = self.destination(insn, operands[1], width)
            if operation == "move":
                self.write_destination(target, width, value)
                if target != (True, SR):
                    self.set_flags(value, width)
            else:
                signed = mem.signed(value, width * 8)
                old = self.registers[operands[1].reg] if operation != "movea" else 0
                self.write_destination(target, 4, old + (-signed if operation == "suba" else signed))
            return following
        if operation in {"addq", "subq"} and operands[1].type == m.M68K_OP_REG and operands[1].reg in mem.ADDRESS_REGS:
            self.registers[operands[1].reg] += operands[0].imm * (-1 if operation == "subq" else 1)
            return following
        if operation in {"btst", "bset", "bclr"}:
            destination = self.destination(insn, operands[1], 1)
            bit_width = 4 if destination[0] else 1
            old = self.read_destination(destination, bit_width)
            bit = 1 << (self.source(insn, operands[0], bit_width) % (8 * bit_width))
            self.flags = (self.flags & ~4) | ((old & bit == 0) << 2)
            if operation != "btst":
                self.write_destination(destination, bit_width, old | bit if operation == "bset" else old & ~bit)
            return following
        if operation in {"ext", "extb", "clr", "tst", "not", "neg"}:
            destination = self.destination(insn, operands[0], width)
            value = 0 if operation == "clr" else self.read_destination(destination, width)
            original = value
            if operation in {"ext", "extb"}:
                value = mem.signed(value, 8 if width == 2 or operation == "extb" else 16)
            elif operation == "not":
                value = ~value
            elif operation == "neg":
                value = -value
            if operation != "tst":
                self.write_destination(destination, width, value)
            self.set_flags(value, width, carry=(operation == "neg" and original != 0),
                           overflow=(operation == "neg" and original == 1 << (width * 8 - 1)))
            return following
        if len(operands) != 2:
            raise ReplayStop("unsupported operand count", self.site)
        source = self.source(insn, operands[0], width)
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
