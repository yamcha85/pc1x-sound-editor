"""Bounded static control-flow recovery for the CPU32/68k instruction subset."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from functools import lru_cache
import re

from capstone import CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020, Cs
from capstone import m68k as m

RETURNS = frozenset(("rts", "rte", "rtr", "rtd"))
CALLS = frozenset(("jsr", "bsr"))
EXCEPTIONS = frozenset(("trap", "trapv", "bkpt", "stop", "lpstop"))
ABSOLUTE = frozenset((m.M68K_AM_ABSOLUTE_DATA_SHORT, m.M68K_AM_ABSOLUTE_DATA_LONG))
FRAMES = re.compile(rb"\x48\xe7|\x4e\x56")
ABS_TRANSFERS = re.compile(rb"\x4e[\xb9\xf9]")
MAX_ROUTINE_BYTES = 8192
MAX_INSTRUCTIONS = 800


def operation(insn):
    return insn.mnemonic.split(".")[0]


def absolute_operand(insn, operand):
    if operand.address_mode in ABSOLUTE:
        return operand.imm & 0xffffffff
    if operand.address_mode == m.M68K_AM_PCI_DISP:
        return insn.address + 2 + operand.mem.disp
    return None


def branch_target(insn):
    for operand in insn.operands:
        if operand.type == m.M68K_OP_BR_DISP:
            return insn.address + 2 + operand.br_disp.disp
        address = absolute_operand(insn, operand)
        if address is not None:
            return address
    return None


class Image:
    """One CPU address mapping with known data intervals excluded from decode."""

    def __init__(self, data, base, data_spans=()):
        if base < 0 or base % 2 or base + len(data) > 1 << 32:
            raise ValueError("invalid CPU address range")
        if any(not base <= start < end <= base + len(data) for start, end in data_spans):
            raise ValueError("invalid data interval")
        self.data = data
        self.base = base
        self.end = base + len(data)
        self.data_spans = tuple(data_spans)
        self.decoder = Cs(CS_ARCH_M68K, CS_MODE_M68K_020 | CS_MODE_BIG_ENDIAN)
        self.decoder.detail = True

    def read(self, address, size):
        offset = address - self.base
        if 0 <= offset <= offset + size <= len(self.data):
            return self.data[offset:offset + size]
        return None

    def code_allowed(self, start, size=2):
        return (start % 2 == 0 and self.base <= start < start + size <= self.end
                and not any(start < end and lo < start + size for lo, end in self.data_spans))

    @lru_cache(maxsize=262144)
    def decode(self, address):
        if not self.code_allowed(address):
            return None
        offset = address - self.base
        insn = next(self.decoder.disasm(self.data[offset:offset + 16], address, count=1), None)
        # Capstone's M68020 front end can return ID 0 for an unsupported word.
        if insn and insn.id and operation(insn) != "illegal" and self.code_allowed(address, insn.size):
            return insn
        return None


@dataclass
class Routine:
    entry: int
    nodes: dict = field(default_factory=dict)
    successors: dict = field(default_factory=dict)
    transfers: dict = field(default_factory=dict)
    unresolved: set = field(default_factory=set)
    decode_stops: set = field(default_factory=set)
    out_of_window: set = field(default_factory=set)
    returns: set = field(default_factory=set)
    limited: bool = False


def walk(image, entry, switches=None, *, lower=None, upper=None, limit=MAX_INSTRUCTIONS):
    """Follow decoded branches within a bounded routine. Calls are edges to other entries."""
    switches = {} if switches is None else switches
    lower = entry - 32 if lower is None else lower
    upper = entry + MAX_ROUTINE_BYTES if upper is None else upper
    routine = Routine(entry)
    pending = deque([entry])
    occupied = {}
    while pending:
        address = pending.popleft()
        if address in routine.nodes or address in routine.decode_stops or address in routine.out_of_window:
            continue
        if len(routine.nodes) >= limit:
            routine.limited = True
            break
        if not lower <= address < upper:
            routine.out_of_window.add(address)
            continue
        insn = image.decode(address)
        if insn is None:
            routine.decode_stops.add(address)
            continue
        words = range(address, address + insn.size, 2)
        if any(occupied.get(word, address) != address for word in words):
            routine.decode_stops.add(address)
            continue
        occupied.update((word, address) for word in words)
        routine.nodes[address] = insn
        op = operation(insn)
        following = address + insn.size
        if op in RETURNS:
            routine.returns.add(address)
            continue
        if op in EXCEPTIONS:
            routine.unresolved.add(address)
            continue
        if op in CALLS or op == "jmp":
            target = branch_target(insn)
            if address in switches:
                neighbors = switches[address].targets
            else:
                if target is None:
                    routine.unresolved.add(address)
                else:
                    routine.transfers[address] = target
                neighbors = (following,) if op in CALLS else ()
        elif op.startswith("b") or op.startswith("db"):
            target = branch_target(insn)
            neighbors = (following,) if target is None else (target, following)
            if op == "bra" and target is not None:
                neighbors = (target,)
        else:
            neighbors = (following,)
        routine.successors[address] = neighbors
        pending.extend(neighbors)
    return routine


def framed_return(routine):
    opening = routine.nodes.get(routine.entry)
    if opening is None or routine.decode_stops or routine.limited:
        return False
    for address, insn in routine.nodes.items():
        if not any(target in routine.returns for target in routine.successors.get(address, ())):
            continue
        if operation(opening) == "link" and operation(insn) == "unlk":
            if opening.operands[0].reg == insn.operands[0].reg:
                return True
        if opening.bytes[:2] == b"\x48\xe7" and insn.bytes[:2] == b"\x4c\xdf":
            if opening.operands[0].register_bits == insn.operands[1].register_bits:
                return True
    return False


def framed_entries(image):
    entries = {}
    for match in FRAMES.finditer(image.data):
        address = image.base + match.start()
        if image.code_allowed(address):
            routine = walk(image, address)
            if framed_return(routine):
                entries[address] = routine
    return entries


def recover(image, roots, switches=None):
    """Decode from framed roots and follow direct calls and tail transfers."""
    routines = {}
    starts = {}
    pending = deque(sorted(roots))
    while pending:
        entry = pending.popleft()
        if entry in routines or (entry in starts and entry not in roots):
            continue
        routine = walk(image, entry, switches)
        if len(routine.nodes) < 2 or routine.limited:
            continue
        routines[entry] = routine
        starts.update(routine.nodes)
        pending.extend(sorted(set(routine.transfers.values())))
    return routines, starts


def raw_absolute_transfers(image):
    return [(image.base + match.start(), int.from_bytes(image.data[match.end():match.end() + 4], "big"))
            for match in ABS_TRANSFERS.finditer(image.data)
            if match.start() % 2 == 0 and match.end() + 4 <= len(image.data)]


def map_checks(image, starts, framed, shifts=(0, 2, -2, 256, -256, 65536, -65536, 131072, -131072)):
    raw = raw_absolute_transfers(image)
    proven_sources = [(site, target) for site, target in raw
                      if site in starts and branch_target(starts[site]) == target]
    controls = [
        dict(delta=delta, raw_targets_at_framed_entries=sum(target + delta in framed for _, target in raw),
             rooted_absolute_sites_at_code=sum(target + delta in starts for _, target in proven_sources),
             rooted_absolute_sites_at_framed_entries=sum(target + delta in framed for _, target in proven_sources))
        for delta in shifts
    ]
    return dict(raw_absolute_words=len(raw), rooted_absolute_sites=len(proven_sources),
                tested_maps=controls)


@dataclass(frozen=True)
class Dispatch:
    guard: int
    address: int
    table: int
    default: int
    targets: tuple[int, ...]


def _linear_predecessors(starts):
    predecessors = {}
    for address, insn in starts.items():
        following = address + insn.size
        predecessors[following] = None if following in predecessors else insn
    return predecessors


def _indexed_pc(insn):
    operand = insn.operands[0]
    if operand.address_mode == m.M68K_AM_PCI_INDEX_8_BIT_DISP:
        return operand.mem
    return None


def _switch_at(image, jump, preceding):
    """Match unsigned range check, word lookup, signed word-offset jump."""
    jump_index = _indexed_pc(jump)
    load = preceding.get(jump.address)
    if jump_index is None or jump_index.index_size != 0 or jump_index.scale not in (0, 1):
        return None
    if load is None or load.mnemonic != "move.w":
        return None
    index = _indexed_pc(load)
    branch = preceding.get(load.address)
    if index is None or index.index_size != 0 or index.scale != 2 or branch is None or operation(branch) != "bhi":
        return None
    guard = preceding.get(branch.address)
    if guard is None or guard.mnemonic != "cmpi.w":
        return None
    bound, reg = guard.operands
    if (bound.type != m.M68K_OP_IMM or reg.type != m.M68K_OP_REG
            or not m.M68K_REG_D0 <= reg.reg <= m.M68K_REG_D7
            or index.index_reg != reg.reg or load.operands[1].type != m.M68K_OP_REG
            or load.operands[1].reg != jump_index.index_reg or not 1 <= bound.imm <= 255):
        return None
    table = load.address + 2 + index.disp
    if table != jump.address + 2 + jump_index.disp or table != jump.address + jump.size:
        return None
    raw = image.read(table, 2 * (bound.imm + 1))
    default = branch_target(branch)
    if raw is None or default is None or image.decode(default) is None:
        return None
    end = table + len(raw)
    targets = tuple(table + int.from_bytes(raw[i:i + 2], "big", signed=True) for i in range(0, len(raw), 2))
    if len(set(targets)) < 2 or any(table <= t < end or image.decode(t) is None for t in (*targets, default)):
        return None
    return Dispatch(guard.address, jump.address, table, default, targets)


def bounded_switches(image, starts):
    predecessors = _linear_predecessors(starts)
    interiors = {word for address, insn in starts.items() for word in range(address + 2, address + insn.size, 2)}
    direct_destinations = {branch_target(insn) for insn in starts.values()
                           if operation(insn) in CALLS | {"jmp"}
                           or any(operand.type == m.M68K_OP_BR_DISP for operand in insn.operands)}
    switches = {}
    for insn in starts.values():
        if operation(insn) == "jmp":
            dispatch = _switch_at(image, insn, predecessors)
            if (dispatch and not (set(dispatch.targets) & interiors)
                    and not any(address in direct_destinations for address in
                                range(dispatch.guard + starts[dispatch.guard].size, dispatch.table, 2))):
                switches[insn.address] = dispatch
    return switches
