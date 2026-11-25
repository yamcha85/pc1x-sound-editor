"""Bounded, read-only word and stack tracing for decoded CPU32 routines."""

from __future__ import annotations

from dataclasses import dataclass

from capstone import m68k as m

from . import cpu32_memory as mem
from . import cpu32_trace as cpu

SP = m.M68K_REG_A7
GLOBAL = m.M68K_REG_A5
RETURN = m.M68K_REG_D0


@dataclass(frozen=True)
class Address:
    space: str
    offset: int


@dataclass(frozen=True)
class Word:
    source: Address
    width: int
    value: int | None = None


class UnsupportedPath(ValueError):
    pass


class Frame:
    """Model stack and global locations independently of their runtime bases."""

    def __init__(self, image, arguments=None, globals_=None):
        self.image = image
        self.regs = {SP: Address("entry_stack", 0), GLOBAL: Address("a5", 0)}
        self.stores = {("entry_stack", offset, 2): Word(Address("entry_stack", offset), 2, value)
                       if isinstance(value, int) else value
                       for offset, value in (arguments or {}).items()}
        self.stores.update({("a5", offset, width): word for (offset, width), word in (globals_ or {}).items()})
        self.global_writes = {}
        self.global_reads = set()
        self.other_writes = set()
        self.comparison = None

    def address(self, insn, operand, width=0):
        absolute = cpu.absolute_operand(insn, operand)
        if absolute is not None:
            return Address("image", absolute)
        mode = operand.address_mode
        if mode in (mem.REG_INDIRECT, mem.PRE_DEC, mem.POST_INC):
            reg, displacement = operand.reg, 0
        elif mode == mem.REG_DISP:
            reg, displacement = operand.mem.base_reg, operand.mem.disp
        else:
            return None
        base = self.regs.get(reg)
        if not isinstance(base, Address):
            return None
        step = 2 if reg == SP and width == 1 else width
        if mode == mem.PRE_DEC:
            base = Address(base.space, base.offset - step)
            self.regs[reg] = base
        elif mode == mem.POST_INC:
            self.regs[reg] = Address(base.space, base.offset + step)
        return Address(base.space, base.offset + displacement)

    def read(self, address, width):
        if address.space == "a5":
            self.global_reads.add((address.offset, width))
        key = address.space, address.offset, width
        if key in self.stores:
            return self.stores[key]
        if any(space == address.space and address.offset < start + length and start < address.offset + width
               for space, start, length in self.stores):
            return None
        if address.space == "image":
            raw = self.image.read(address.offset, width)
            return Word(address, width, int.from_bytes(raw, "big")) if raw is not None else None
        return Word(address, width)

    def write(self, address, width, value):
        for key in tuple(self.stores):
            space, start, length = key
            if space == address.space and address.offset < start + length and start < address.offset + width:
                del self.stores[key]
                # A narrower write cannot restore the untouched provenance of a wider cell.
                if (space, start, length) != (address.space, address.offset, width):
                    for index in range(start, start + length):
                        if not address.offset <= index < address.offset + width:
                            self.stores[(space, index, 1)] = None
        self.stores[(address.space, address.offset, width)] = value
        if address.space == "a5":
            self.global_writes[(address.offset, width)] = value
        else:
            self.other_writes.add((address, width))

    def source(self, insn, operand, width):
        if operand.type == m.M68K_OP_REG:
            value = self.regs.get(operand.reg, Word(Address("incoming_register", operand.reg), width))
            return None if isinstance(value, Word) and value.width < width else value
        if operand.type == m.M68K_OP_IMM:
            return Word(Address("literal", 0), width, operand.imm)
        address = self.address(insn, operand, width)
        return self.read(address, width) if address is not None else None

    def stack(self, offset=0, width=2):
        address = self.regs.get(SP)
        if isinstance(address, Address):
            return self.read(Address(address.space, address.offset + offset), width)
        return None

    def global_values(self):
        return {(offset, width): word for (space, offset, width), word in self.stores.items() if space == "a5"}

    def push(self, width, value):
        base = self.regs.get(SP)
        if not isinstance(base, Address) or width <= 0:
            raise UnsupportedPath("unresolved stack adjustment")
        new = Address(base.space, base.offset - width)
        self.regs[SP] = new
        self.write(new, width, value)

    def step(self, insn):
        operands = insn.operands
        op = cpu.operation(insn)
        width = mem.size(insn)
        if op in {"cmpi", "tst"} and width == 2:
            left = self.source(insn, operands[-1], 2)
            right = self.source(insn, operands[0], 2) if op == "cmpi" else Word(Address("literal", 0), 2, 0)
            self.comparison = (left, right)
            return
        if op == "lea":
            self.regs[operands[1].reg] = self.address(insn, operands[0])
            return
        if op == "pea":
            self.push(4, self.address(insn, operands[0]))
            return
        if op == "movem" and operands[1].address_mode == mem.PRE_DEC and operands[1].reg == SP:
            self.push(width * operands[0].register_bits.bit_count(), None)
            return
        if op in {"addq", "subq"} and operands[1].type == m.M68K_OP_REG:
            reg = operands[1].reg
            if isinstance(base := self.regs.get(reg), Address):
                amount = operands[0].imm
                self.regs[reg] = Address(base.space, base.offset + (amount if op == "addq" else -amount))
                self.comparison = None
                return
        if op in {"clr", "move", "movea", "moveq"}:
            width = 4 if op == "moveq" else width
            value = Word(Address("literal", 0), width, 0) if op == "clr" else self.source(insn, operands[0], width)
            if op == "moveq":
                value = Word(Address("literal", 0), 4, mem.signed(value.value, 8))
            destination = operands[-1]
            if destination.type == m.M68K_OP_REG:
                if op == "movea" and isinstance(value, Word):
                    value = Address("image", value.value & 0xffffffff) if value.value is not None and width == 4 else None
                elif op == "movea" and width != 4:
                    value = None
                self.regs[destination.reg] = value
            else:
                address = self.address(insn, destination, width)
                if address is None:
                    raise UnsupportedPath("unknown write address")
                self.write(address, width, value)
            if op not in {"movea"}:
                self.comparison = None
            return
        if op in {"bra", "nop"}:
            return
        raise UnsupportedPath("unsupported instruction in bounded trace")

    def take(self, op):
        if op == "bra":
            return True
        if op not in {"bge", "blt", "ble", "bgt", "beq", "bne"} or not self.comparison:
            raise UnsupportedPath("unresolved branch")
        left, right = self.comparison
        if not all(isinstance(word, Word) and word.value is not None for word in (left, right)):
            raise UnsupportedPath("unresolved comparison")
        a, b = mem.signed(left.value, 16), mem.signed(right.value, 16)
        return {"bge": a >= b, "blt": a < b, "ble": a <= b, "bgt": a > b, "beq": a == b, "bne": a != b}[op]


def leaf(image, routine, arguments=None, globals_=None):
    """Evaluate a decoded leaf without executing firmware or writing outside the model."""
    frame = Frame(image, arguments, globals_)
    site = routine.entry
    for _ in range(80):
        insn = routine.nodes.get(site)
        if insn is None:
            raise UnsupportedPath("flow leaves the decoded routine")
        op = cpu.operation(insn)
        if op == "rts":
            return frame
        if op.startswith("b") and any(o.type == m.M68K_OP_BR_DISP for o in insn.operands):
            site = cpu.branch_target(insn) if frame.take(op) else site + insn.size
        else:
            frame.step(insn)
            site += insn.size
    raise UnsupportedPath("instruction budget exceeded")


def first_call_arguments(image, routine, count):
    frame = Frame(image)
    site = routine.entry
    for _ in range(24):
        insn = routine.nodes.get(site)
        if insn is None:
            break
        if cpu.operation(insn) in cpu.CALLS:
            target = routine.transfers.get(site)
            if target is not None:
                return site, target, tuple(frame.stack(2 * i) for i in range(count))
            break
        if routine.successors.get(site) != (site + insn.size,):
            break
        frame.step(insn)
        site += insn.size
    raise UnsupportedPath("first direct call has no linear prefix")


def leaf_call_prefix(image, routine, routines, arguments, globals_, limit=3):
    """Follow a linear caller through bounded leaves with exact modeled stack balance."""
    caller = Frame(image, arguments, globals_)
    site = routine.entry
    calls = []
    for _ in range(32):
        insn = routine.nodes.get(site)
        if insn is None or routine.successors.get(site) != (site + insn.size,):
            break
        if cpu.operation(insn) in cpu.CALLS:
            target = routine.transfers.get(site)
            if target not in routines:
                break
            values = {offset: caller.stack(offset - 4) for offset in (4, 6)}
            returned = leaf(image, routines[target], values, caller.global_values())
            if (returned.other_writes or returned.regs.get(SP) != Address("entry_stack", 0)
                    or returned.regs.get(GLOBAL) != Address("a5", 0)):
                raise UnsupportedPath("callee did not preserve stack, global base, or the write domain")
            for (offset, width), value in returned.global_writes.items():
                caller.write(Address("a5", offset), width, value)
            caller.regs = {reg: caller.regs[reg] for reg in (SP, GLOBAL)}
            caller.regs[RETURN] = returned.regs.get(RETURN)
            caller.comparison = None
            calls.append((site, target, values, returned))
            if len(calls) == limit:
                return calls
        else:
            caller.step(insn)
        site += insn.size
    raise UnsupportedPath("leaf prefix ended before the requested call count")


def caller_arguments(image, routine, site, count):
    """Read only the pushes in the proven straight-line slice before the call."""
    frame = Frame(image)
    incoming = mem.incoming_edges(routine)
    for insn in mem.linear_history(routine, site, incoming, limit=32):
        frame.step(insn)
    base = frame.regs.get(SP)
    words = []
    for i in range(count):
        offset = base.offset + 2 * i if isinstance(base, Address) else None
        words.append(frame.stack(2 * i) if ("entry_stack", offset, 2) in frame.stores else None)
    return tuple(words)


def signed_probe(image, routine, selector_offset, value_offset, slot):
    """Probe both sides of every immediate signed comparison in a word setter."""
    if any(cpu.operation(i).startswith("cmp") and i.mnemonic != "cmpi.w" for i in routine.nodes.values()):
        raise UnsupportedPath("comparison is outside the signed word subset")
    limits = {0}
    limits.update(mem.signed(i.operands[0].imm, 16) for i in routine.nodes.values() if i.mnemonic == "cmpi.w")
    samples = sorted({-32768, 32767} | {max(-32768, min(32767, n + delta)) for n in limits for delta in (-1, 0, 1)})
    observed = {}
    for selector in samples:
        for argument in samples:
            result = leaf(image, routine, {selector_offset: selector, value_offset: argument})
            if result.other_writes or set(result.global_writes) - {slot}:
                raise UnsupportedPath("setter writes another slot")
            output = result.global_writes.get(slot)
            if slot in result.global_writes and (not isinstance(output, Word) or output.value is None):
                raise UnsupportedPath("setter output is unresolved")
            observed[selector, argument] = None if output is None else mem.signed(output.value, 16)
    admitted = [n for n in samples if all(observed[n, x] is not None for x in samples)]
    outputs = [out for out in observed.values() if out is not None]
    if not admitted or not outputs:
        raise UnsupportedPath("no admitted setter case")
    selector_min, selector_max = min(admitted), max(admitted)
    value_min, value_max = min(outputs), max(outputs)
    clamp = all(output == (max(value_min, min(value_max, value)) if selector_min <= selector <= selector_max else None)
                for (selector, value), output in observed.items())
    return dict(selector_range=[selector_min, selector_max], clamped_word_range=[value_min, value_max],
                signed_boundary_cases=len(observed), results_match_guarded_clamp=clamp)
