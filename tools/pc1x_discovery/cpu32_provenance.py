"""Bounded interprocedural provenance for decoded CPU32 evidence slices.

Addresses are object-relative. The interpreter carries origins through an
explicit ABI, conservative branches and byte copies without replaying writes.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, order=True)
class Pointer:
    base: str
    offset: int = 0


@dataclass(frozen=True)
class Span:
    origin: Pointer
    width: int


@dataclass(frozen=True)
class Region:
    start: int
    end: int
    read_only: bool = False


@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Advance:
    pointer: Var | Pointer
    displacement: int


@dataclass(frozen=True)
class Instruction:
    kind: str
    arguments: tuple


@dataclass(frozen=True)
class Block:
    instructions: tuple[Instruction, ...]
    successors: tuple[str, ...] = ()
    result: Var | Pointer | Span | int | None = None


@dataclass(frozen=True)
class Routine:
    arguments: tuple[tuple[int, int], ...]
    blocks: dict[str, Block]
    entry: str = "entry"


@dataclass(frozen=True)
class Evidence:
    kind: str
    routine: str
    address: Pointer | None
    width: int
    value: object


@dataclass
class State:
    regions: dict[str, Region]
    values: dict[str, object] = field(default_factory=dict)
    cells: dict[Pointer, object] = field(default_factory=dict)
    issues: tuple[str, ...] = ()
    evidence: tuple[Evidence, ...] = ()
    epoch: int = 0

    def fork(self):
        return State(self.regions.copy(), self.values.copy(), self.cells.copy(), self.issues, self.evidence, self.epoch)

    def note(self, issue):
        if issue not in self.issues:
            self.issues += (issue,)

    def bounded(self, pointer, width, writable=False):
        region = self.regions.get(pointer.base) if isinstance(pointer, Pointer) else None
        return (region is not None and (not writable or not region.read_only)
                and 0 < width <= 8192 and region.start <= pointer.offset <= region.end - width)

    def bytes_at(self, pointer, width):
        if not self.bounded(pointer, width):
            self.note("load_bounds")
            return []
        immutable = self.regions[pointer.base].read_only
        cells = (Pointer(pointer.base, pointer.offset + i) for i in range(width))
        return [self.cells.get(cell, Span(cell, 1) if immutable else None) for cell in cells]

    def load(self, pointer, width):
        data = self.bytes_at(pointer, width)
        first = data[0] if data else None
        if isinstance(first, Span) and first.width == 1:
            expected = [Span(Pointer(first.origin.base, first.origin.offset + i), 1) for i in range(width)]
            if data == expected:
                return Span(first.origin, width)
        if isinstance(first, tuple) and first[1:] == (0, width):
            if data == [(first[0], i, width) for i in range(width)]:
                return first[0]
        return None

    def clobber(self, reason):
        self.note(reason)
        self.cells.clear()
        self.epoch += 1

    def write(self, pointer, data):
        width = len(data)
        if pointer is None:
            self.clobber("unknown_alias")
            return
        if not self.bounded(pointer, width, writable=True):
            self.note("store_bounds")
            # A partly resolved invalid destination cannot substantiate a previous value.
            if isinstance(pointer, Pointer) and not self.regions.get(pointer.base, Region(0, 0)).read_only:
                self.cells = {cell: value for cell, value in self.cells.items() if cell.base != pointer.base}
            return
        self.cells.update((Pointer(pointer.base, pointer.offset + i), value) for i, value in enumerate(data))

    def store(self, pointer, width, value):
        if not 0 < width <= 8192:
            self.clobber("store_bounds")
            return
        if isinstance(value, Span) and value.width == width:
            self.write(pointer, self.bytes_at(value.origin, width) or [None] * width)
        elif isinstance(value, (int, Pointer)):
            self.write(pointer, [(value, i, width) for i in range(width)])
        else:
            self.write(pointer, [None] * width)

    def copy(self, source, target, width):
        if not 0 < width <= 8192:
            self.clobber("copy_bounds")
            return
        if source is None:
            self.note("copy_source_unresolved")
            self.write(target, [None] * width)
        elif not self.bounded(source, width) or not self.bounded(target, width, writable=True):
            self.note("copy_bounds")
            self.write(target, [None] * width)
        else:
            self.write(target, self.bytes_at(source, width))


def evaluate(state, value):
    if isinstance(value, Var):
        return state.values.get(value.name)
    if isinstance(value, Advance):
        pointer = evaluate(state, value.pointer)
        return Pointer(pointer.base, pointer.offset + value.displacement) if isinstance(pointer, Pointer) else None
    return value


@dataclass(frozen=True)
class Return:
    value: object
    state: State


def consensus(rows):
    """A join preserves alternative origins, and admits only an unambiguous one."""
    values = {row.value for row in rows}
    if len(values) == 1:
        value, = values
        return value
    return None


class Engine:
    def __init__(self, routines, max_depth=6, max_steps=300, max_paths=32):
        self.routines = routines
        self.max_depth = max_depth
        self.max_steps = max_steps
        self.max_paths = max_paths
        self.frame_serial = 0

    def _instruction(self, state, insn, owner, depth):
        data = insn.arguments
        if insn.kind == "set":
            name, value = data
            state.values[name] = evaluate(state, value)
        elif insn.kind == "load":
            name, source, width = data
            address = evaluate(state, source)
            value = state.load(address, width)
            state.values[name] = value
            state.evidence += (Evidence("load", owner, address, width, value),)
        elif insn.kind == "store":
            destination, width, value = data
            pointer, origin = evaluate(state, destination), evaluate(state, value)
            state.store(pointer, width, origin)
            state.evidence += (Evidence("store", owner, pointer, width, origin),)
        elif insn.kind == "copy":
            source, destination, width = data
            pointer, target = evaluate(state, source), evaluate(state, destination)
            state.copy(pointer, target, width)
            state.evidence += (Evidence("copy", owner, target, width, pointer),)
        elif insn.kind == "call":
            name, target, arguments = data
            state.evidence += (Evidence("call", owner, None, 0, target),)
            children = self.run(target, state, tuple(evaluate(state, x) for x in arguments), depth + 1)
            for result in children:
                result.state.values[name] = result.value
            return [result.state for result in children]
        else:
            state.clobber("indirect_call" if insn.kind == "indirect" else "unsupported_instruction")
            state.values = {"sp": state.values.get("sp")}
        return [state]

    def run(self, name, state, arguments=(), depth=0):
        caller = state.values.copy()
        caller_epoch = state.epoch
        routine = self.routines.get(name)
        state = state.fork()
        if routine is None or depth >= self.max_depth or len(arguments) != len(routine.arguments):
            state.clobber("call_unresolved" if routine is None else "call_budget_or_abi")
            state.values = {"sp": caller.get("sp")}
            return [Return(None, state)]
        self.frame_serial += 1
        base = f"stack:{self.frame_serial}"
        frame = Pointer(base)
        state.regions[base] = Region(0, max((offset + width for offset, width in routine.arguments), default=0) + 1)
        state.values = {"sp": frame}
        for (offset, width), value in zip(routine.arguments, arguments, strict=True):
            state.store(Pointer(base, offset), width, value)
        pending = [(routine.entry, state, 0)]
        returns = []
        while pending:
            label, current, steps = pending.pop()
            block = routine.blocks.get(label)
            if block is None or steps + len(block.instructions) >= self.max_steps:
                current.clobber("control_flow_budget")
                returns.append(Return(None, current))
                continue
            paths = [current]
            for instruction in block.instructions:
                paths = [child for parent in paths for child in self._instruction(parent, instruction, name, depth)]
                if len(paths) + len(pending) + len(returns) > self.max_paths:
                    current.clobber("path_budget")
                    returns.append(Return(None, current))
                    paths = []
                    pending.clear()
                    break
            if block.successors:
                pending.extend((successor, path.fork(), steps + len(block.instructions) + 1)
                               for path in paths for successor in reversed(block.successors))
            else:
                returns.extend(Return(evaluate(path, block.result), path) for path in paths)
            if len(pending) + len(returns) > self.max_paths:
                current.clobber("path_budget")
                returns.append(Return(None, current))
                pending.clear()
        finished = []
        for row in returns:
            row.state.values = caller.copy() if row.state.epoch == caller_epoch else {"sp": caller.get("sp")}
            row.state.regions.pop(base, None)
            row.state.cells = {cell: value for cell, value in row.state.cells.items() if cell.base != base}
            if isinstance(row.value, Pointer) and row.value.base == base:
                row.state.note("stack_escape")
                finished.append(Return(None, row.state))
            else:
                finished.append(row)
        return finished
