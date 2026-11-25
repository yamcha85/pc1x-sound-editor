"""Trace candidate method records through a narrow stack-argument registration idiom."""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass

from capstone import m68k as m

from . import cpu32_memory as mem
from . import cpu32_trace as cpu

METHOD_HEADER_SIZE = 12
METHOD_COUNT = 5
SYMBOLIC_A5 = 0xf1000000


@dataclass(frozen=True, order=True)
class Registration:
    header: int
    argument_site: int
    call_site: int
    callee: int
    store_site: int
    displacement: int


@dataclass(frozen=True, order=True)
class ConditionalCall:
    header: int
    site: int
    method_index: int
    cell: int
    target: int


def record_headers(vectors):
    return {run[0][0] - METHOD_HEADER_SIZE: tuple(run) for run in vectors if len(run) == METHOD_COUNT}


def _a5_slot(operand):
    if operand.address_mode == mem.REG_DISP and operand.mem.base_reg == m.M68K_REG_A5:
        return operand.mem.disp
    return None


def _argument_stores(routine):
    """Verify that an intact first stack argument reaches an A5-relative longword."""
    entry = routine.nodes.get(routine.entry)
    if entry is None or entry.mnemonic != "movea.l":
        return set()
    source, target = entry.operands
    if (source.address_mode != mem.REG_DISP or source.mem.base_reg != m.M68K_REG_A7
            or source.mem.disp != 4 or target.type != m.M68K_OP_REG or target.reg == m.M68K_REG_A5):
        return set()
    reg = target.reg
    pending = deque(routine.successors.get(entry.address, ()))
    visited, stores = set(), set()
    while pending and len(visited) < 80:
        address = pending.popleft()
        if address in visited or address not in routine.nodes:
            continue
        visited.add(address)
        insn = routine.nodes[address]
        op = cpu.operation(insn)
        operands = insn.operands
        if op in cpu.CALLS | cpu.EXCEPTIONS | {"movem", "exg", "link", "unlk"}:
            continue
        if any(o.address_mode in (mem.POST_INC, mem.PRE_DEC) and o.reg in (reg, m.M68K_REG_A5)
               for o in operands):
            continue
        if operands and not op.startswith(("cmp", "tst", "btst")):
            destination = operands[-1]
            if destination.type == m.M68K_OP_REG and destination.reg in (reg, m.M68K_REG_A5):
                continue
        if insn.mnemonic == "move.l" and operands[0].type == m.M68K_OP_REG and operands[0].reg == reg:
            displacement = _a5_slot(operands[1])
            if displacement is not None:
                stores.add((address, displacement))
        pending.extend(routine.successors.get(address, ()))
    return stores


def registrations(routines, headers):
    inspectors = {entry: stores for entry, routine in routines.items() if (stores := _argument_stores(routine))}
    recovered = set()
    for routine in routines.values():
        incoming = mem.incoming_edges(routine)
        for site, target in routine.transfers.items():
            if target not in inspectors or cpu.operation(routine.nodes[site]) not in cpu.CALLS:
                continue
            previous = incoming.get(site, ())
            if len(previous) != 1:
                continue
            insn = routine.nodes[next(iter(previous))]
            if cpu.operation(insn) != "pea" or insn.address + insn.size != site:
                continue
            header = cpu.absolute_operand(insn, insn.operands[0])
            if header in headers:
                recovered.update(Registration(header, insn.address, site, target, store, offset)
                                 for store, offset in inspectors[target])
    return sorted(recovered)


def conditional_calls(image, routines, tables, registered):
    """Resolve method alternatives if a particular verified registration is active."""
    by_slot = defaultdict(set)
    for row in registered:
        by_slot[row.displacement].add(row.header)
    recovered = set()
    for routine in routines.values():
        incoming = mem.incoming_edges(routine)
        for site in routine.unresolved:
            insn = routine.nodes[site]
            if cpu.operation(insn) not in cpu.CALLS | {"jmp"}:
                continue
            history = tuple(mem.linear_history(routine, site, incoming))
            source_slots = {
                offset: prior.address for prior in history if cpu.operation(prior) in {"lea", "movea"}
                and (offset := _a5_slot(prior.operands[0])) in by_slot
            }
            for offset, anchor in source_slots.items():
                for header in by_slot[offset]:
                    regs = mem.origins_before(
                        image, routine, site, incoming, seed={m.M68K_REG_A5: mem.Origin(SYMBOLIC_A5)},
                        overrides={(SYMBOLIC_A5 + offset, 4): header}, start_at=anchor,
                    )
                    argument = insn.operands[0]
                    if argument.address_mode != mem.REG_INDIRECT:
                        continue
                    origin = regs.get(argument.reg)
                    if origin is None:
                        continue
                    for index, (cell, target) in enumerate(tables[header]):
                        if (origin.slot, origin.value) == (cell, target):
                            recovered.add(ConditionalCall(header, site, index, cell, target))
    return sorted(recovered)
