"""Read-only address provenance and table probes for the CPU32 audit."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass

from capstone import m68k as m

from . import cpu32_trace as cpu

ADDRESS_REGS = range(m.M68K_REG_A0, m.M68K_REG_A7 + 1)
REG_INDIRECT = m.M68K_AM_REGI_ADDR
REG_DISP = m.M68K_AM_REGI_ADDR_DISP
POST_INC = m.M68K_AM_REGI_ADDR_POST_INC
PRE_DEC = m.M68K_AM_REGI_ADDR_PRE_DEC
SIZE = {".b": 1, ".w": 2, ".l": 4}


@dataclass(frozen=True)
class Origin:
    value: int | None
    slot: int | None = None


def size(insn):
    return SIZE.get(insn.mnemonic[-2:], 0)


def signed(value, bits):
    sign = 1 << (bits - 1)
    return ((value & (sign * 2 - 1)) ^ sign) - sign


def effective_address(insn, operand, registers):
    address = cpu.absolute_operand(insn, operand)
    if address is not None:
        return address
    mode = operand.address_mode
    if mode in (REG_INDIRECT, POST_INC):
        origin = registers.get(operand.reg)
        return origin.value if origin else None
    if mode == REG_DISP:
        origin = registers.get(operand.mem.base_reg)
        if origin and origin.value is not None:
            return (origin.value + operand.mem.disp) & 0xffffffff
    return None


def _source(image, insn, operand, registers, overrides=None):
    if operand.type == m.M68K_OP_IMM:
        return Origin(operand.imm & 0xffffffff)
    if operand.type == m.M68K_OP_REG:
        return registers.get(operand.reg)
    address = effective_address(insn, operand, registers)
    width = size(insn)
    if address is None or not width or operand.address_mode in (POST_INC, PRE_DEC):
        return None
    if overrides and (address, width) in overrides:
        return Origin(overrides[(address, width)], address)
    data = image.read(address, width)
    return Origin(int.from_bytes(data, "big") if data is not None else None, address)


def register_effect(image, insn, registers, overrides=None):
    """Keep full-width constants through a small set of explicit instructions."""
    op = cpu.operation(insn)
    operands = insn.operands
    if op in (*cpu.CALLS, *cpu.EXCEPTIONS, "movem", "exg", "link", "unlk"):
        registers.clear()
        return
    destination, = operands[-1:] or (None,)
    if destination is not None and destination.type == m.M68K_OP_REG and not op.startswith(("cmp", "tst", "btst")):
        reg = destination.reg
        old = registers.pop(reg, None)
        source = operands[0]
        before = registers if old is None else registers | {reg: old}
        origin = None
        if op == "lea":
            address = effective_address(insn, source, before)
            if address is not None:
                origin = Origin(address)
        elif op == "moveq":
            origin = Origin(signed(source.imm, 8) & 0xffffffff)
        elif (op == "movea" and size(insn) in (2, 4)) or insn.mnemonic == "move.l":
            origin = _source(image, insn, source, before, overrides)
            if origin and insn.mnemonic == "movea.w" and origin.value is not None:
                origin = Origin(signed(origin.value, 16) & 0xffffffff, origin.slot)
        elif op in ("adda", "suba", "addq", "subq") and reg in ADDRESS_REGS and old and old.value is not None:
            change = _source(image, insn, source, before, overrides)
            if change and change.value is not None:
                delta = signed(change.value, 16 if size(insn) == 2 else 32)
                origin = Origin((old.value + (-delta if op.startswith("sub") else delta)) & 0xffffffff, old.slot)
        if origin:
            registers[reg] = origin
    for operand in operands:
        if operand.address_mode in (POST_INC, PRE_DEC):
            registers.pop(operand.reg, None)
    if op.startswith("db") and operands:
        registers.pop(operands[0].reg, None)


def linear_history(routine, address, incoming, ignored_edge=None, limit=16):
    """Use only a unique, sequential predecessor of the same rooted routine."""
    rows = []
    cursor = address
    while cursor != routine.entry and len(rows) < limit:
        predecessors = incoming.get(cursor, ())
        if ignored_edge is not None and cursor == address:
            predecessors = set(predecessors) - {ignored_edge}
        if len(predecessors) != 1:
            break
        previous, = predecessors
        insn = routine.nodes[previous]
        if previous + insn.size != cursor or cpu.operation(insn) in cpu.CALLS | cpu.EXCEPTIONS:
            break
        rows.append(insn)
        cursor = previous
    return reversed(rows)


def incoming_edges(routine):
    incoming = defaultdict(set)
    for source, destinations in routine.successors.items():
        for destination in destinations:
            incoming[destination].add(source)
    return incoming


def origins_before(image, routine, address, incoming, ignored_edge=None, seed=None, overrides=None, start_at=None):
    registers = {} if seed is None else seed.copy()
    visible_overrides = {} if overrides is None else overrides.copy()
    for insn in linear_history(routine, address, incoming, ignored_edge):
        if start_at is not None and insn.address < start_at:
            continue
        if (visible_overrides and insn.operands
                and cpu.operation(insn) not in {"cmp", "cmpi", "tst", "lea", "pea", "btst"}):
            destination = insn.operands[-1]
            if destination.type == m.M68K_OP_MEM:
                target = effective_address(insn, destination, registers)
                if target is None:
                    # A write of unknown address might change a seeded slot.
                    visible_overrides.clear()
                else:
                    for key in tuple(visible_overrides):
                        start, width = key
                        if target < start + width and start < target + (size(insn) or 4):
                            del visible_overrides[key]
        register_effect(image, insn, registers, visible_overrides)
    return registers


def copy_loop(routine, head):
    """Return a backedge if a post-increment memory copy is in its loop body."""
    cursor = head
    for _ in range(5):
        insn = routine.nodes.get(cursor)
        if insn is None:
            return None
        op = cpu.operation(insn)
        if op.startswith("db") and cpu.branch_target(insn) == head:
            return cursor
        next_address = cursor + insn.size
        if routine.successors.get(cursor) != (next_address,):
            return None
        cursor = next_address
    return None


def _is_copy(insn):
    return (cpu.operation(insn) == "move" and len(insn.operands) == 2
            and all(operand.address_mode == POST_INC for operand in insn.operands))


def _external_slot_origin(insn, regs, image):
    operand = insn.operands[0]
    if operand.address_mode == REG_INDIRECT:
        origin = regs.get(operand.reg)
        if origin and origin.slot is not None and image.read(origin.slot, 4) is None:
            return origin.slot
    return None


def inspect_provenance(image, routines, bank, field_targets, candidate_offsets):
    indirect = defaultdict(set)
    slots = defaultdict(set)
    slot_stores = defaultdict(set)
    copies = defaultdict(set)
    recovered = defaultdict(set)
    candidates = defaultdict(set)
    reads_bank = set()
    for routine in routines.values():
        incoming = incoming_edges(routine)
        for address, insn in routine.nodes.items():
            op = cpu.operation(insn)
            dynamic = op in cpu.CALLS | {"jmp"} and cpu.branch_target(insn) is None
            if dynamic and address not in routine.unresolved:
                continue
            operands = insn.operands
            is_copy = _is_copy(insn)
            is_move = op in ("move", "movea", "movem") and len(operands) == 2
            if not (dynamic or is_move):
                continue
            source = operands[0]
            if is_move and source.address_mode == REG_DISP and source.mem.base_reg != m.M68K_REG_A7:
                key = (size(insn), source.mem.disp)
                if key in candidate_offsets:
                    candidates[key].add(address)
            if not (dynamic or is_copy or any(o.type == m.M68K_OP_MEM for o in operands)):
                continue
            backedge = copy_loop(routine, address) if is_copy else None
            regs = origins_before(image, routine, address, incoming, backedge)
            if dynamic:
                indirect[address].add(effective_address(insn, source, regs))
                slot = _external_slot_origin(insn, regs, image)
                if slot is not None:
                    slots[address].add(slot)
                continue
            origin = effective_address(insn, source, regs)
            if origin is not None and bank[0] <= origin < bank[1]:
                reads_bank.add(address)
                for field in field_targets.get((origin, size(insn)), ()):
                    recovered[field].add((address, origin))
            if is_copy:
                if backedge is not None:
                    destination = effective_address(insn, operands[1], regs)
                    copies[address].add((backedge, origin, destination))
            elif insn.mnemonic == "move.l":
                target = effective_address(insn, operands[1], regs)
                value = _source(image, insn, source, regs)
                if target is not None and value and value.value is not None and image.read(target, 4) is None:
                    slot_stores[target].add(value.value)
    return dict(indirect=indirect, slots=slots, slot_stores=slot_stores, copies=copies,
                field_reads=recovered, displacement_candidates=candidates, reads_bank=reads_bank)


def exact_pointer_hits(image, sets):
    """Find aligned numeric words. A hit alone has no operand or table provenance."""
    lookup = defaultdict(list)
    for label, addresses in sets.items():
        for address in addresses:
            lookup[address].append(label)
    hits = {label: [] for label in sets}
    for offset in range(0, len(image.data) - 3, 2):
        value = int.from_bytes(image.data[offset:offset + 4], "big")
        for label in lookup.get(value, ()):
            hits[label].append((image.base + offset, value))
    return hits


def pointer_runs(image, entries, minimum=4):
    """Find uninterrupted big-endian vectors of distinct verified code entries."""
    hits = dict(exact_pointer_hits(image, {"code": entries})["code"])
    runs = []
    for site in hits:
        if site - 4 in hits:
            continue
        run = []
        while site in hits:
            run.append((site, hits[site]))
            site += 4
        if len(run) >= minimum and len({target for _, target in run}) >= minimum:
            runs.append(tuple(run))
    return runs


def ordered_record_tables(image, records):
    """Probe absolute, rebased and word-scaled triples of consecutive Program roots."""
    start = records[0]
    modes = [
        ("absolute32", 0, 4, 1), ("image_relative32", image.base, 4, 1),
        ("bank_relative32", start, 4, 1), ("bank_relative16", start, 2, 1),
        ("bank_relative_words16", start, 2, 2), ("block_relative16", start & ~0xffff, 2, 1),
    ]
    hits = {}
    for label, base, width, scale in modes:
        matches = set()
        for first, second, third in zip(records, records[1:], records[2:]):
            row = (first - base, second - base, third - base)
            if not all(n % scale == 0 and 0 <= n // scale < 1 << (width * 8) for n in row):
                continue
            a, b, c = (int(n // scale).to_bytes(width, "big") for n in row)
            for stride in (width, width + 2, 8):
                gap = stride - width
                if gap == 0:
                    pattern = a + b + c
                    offset = image.data.find(pattern)
                    while offset != -1:
                        matches.add((image.base + offset, stride))
                        offset = image.data.find(pattern, offset + 1)
                else:
                    offset = image.data.find(a)
                    while offset != -1:
                        if (image.data[offset + stride:offset + stride + width] == b
                                and image.data[offset + 2 * stride:offset + 2 * stride + width] == c):
                            matches.add((image.base + offset, stride))
                        offset = image.data.find(a, offset + 1)
        hits[label] = sorted(matches)
    return hits
