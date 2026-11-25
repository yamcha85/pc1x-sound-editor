"""Trace bounded ROM descriptor tables, object registration and native tag hooks."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass

from capstone import m68k as m

from . import cpu32_arguments as args
from . import cpu32_loader_audit as loader
from . import cpu32_loader_model as model
from . import cpu32_memory as mem
from . import cpu32_provenance as prov
from . import cpu32_trace as cpu
from . import pc1x_provenance_paths as paths


@dataclass(frozen=True)
class Record:
    address: int
    size: int
    family: int
    ident: int


def _integer(image, address, width, signed=False):
    raw = image.read(address, width)
    if raw is None:
        raise ValueError("ROM interval extends past the verified image")
    return int.from_bytes(raw, "big", signed=signed)


def scan_region(image, base, declared, header_size=32):
    """Apply signed chunk bounds and the verified type/ID and even-length rules."""
    end = min(image.end, base + declared)
    cursor = base + header_size
    chunks, records = [], []
    for _ in range(512):
        if cursor + 4 > end:
            raise ValueError("region missing a bounded chunk terminator")
        size = _integer(image, cursor, 4, signed=True)
        if size == 0:
            return chunks, records
        after = cursor + abs(size)
        if not cursor + 4 <= after <= end:
            raise ValueError("chunk exceeds declared memory region")
        start_index = len(records)
        if size < 0:
            position = cursor + 4
            while position < after:
                if position + 6 > after:
                    raise ValueError("truncated object header")
                tag = _integer(image, position, 1)
                ident = _integer(image, position + 1, 1)
                width = (_integer(image, position + 2, 2) + 1) & ~1
                if tag < 96 or not 6 <= width <= after - position:
                    raise ValueError("object does not fit its signed chunk")
                family = tag if tag < 128 else (tag >> 2) + 96
                if tag >= 128:
                    ident |= (tag & 3) << 8
                records.append(Record(position, width, family, ident))
                position += width
        chunks.append(dict(header=cursor, bytes=abs(size), object_count=len(records) - start_index, objects=size < 0))
        cursor = after
    raise ValueError("chunk budget exhausted")


def _move_literal_to(routine, register):
    return {i.operands[0].imm for i in routine.nodes.values() if i.mnemonic == "movea.l"
            and i.operands[0].type == m.M68K_OP_IMM and paths._register(i.operands[1], register)}


def directory_layout(image, routines, initializer, header_readers):
    """Verify the parent descriptor copy and bounded pointer insertion path."""
    root = routines[initializer]
    parents = {owner for owner, _ in loader._direct_calls(routines, initializer)}
    parent = routines[loader._single(parents, "ROM descriptor selector")]
    table_sources = sorted(_move_literal_to(parent, m.M68K_REG_A4))
    if not table_sources:
        raise ValueError("no rooted ROM descriptor table")
    pivot = loader._single((i.operands[0].imm for i in parent.nodes.values()
                           if i.mnemonic == "cmpi.l" and i.operands[1].address_mode == mem.REG_INDIRECT
                           and i.operands[1].reg == m.M68K_REG_A4), "descriptor pointer override")
    override = loader._single(_move_literal_to(parent, m.M68K_REG_A2), "descriptor relocation value")
    copies_pointer = any(i.mnemonic == "move.l" and paths._register(i.operands[0], m.M68K_REG_A2)
                         and i.operands[1].address_mode == mem.REG_DISP and i.operands[1].mem.base_reg == m.M68K_REG_A3
                         and i.operands[1].mem.disp == 8 for i in parent.nodes.values())
    header_sizes = {i.operands[0].mem.disp for i in root.nodes.values() if i.mnemonic == "lea.l"
                    and i.operands[0].address_mode == mem.REG_DISP and i.operands[0].mem.base_reg == m.M68K_REG_A0
                    and paths._register(i.operands[1], m.M68K_REG_A0)}
    region_head = loader._single(header_sizes, "ROM region header size")
    if not copies_pointer or not set(header_readers.values()).issubset(root.transfers.values()):
        raise ValueError("missing descriptor copy or object shape readers")
    matches = [i for i in root.nodes.values() if i.mnemonic == "move.l" and paths._register(i.operands[0], m.M68K_REG_A3)
               and i.operands[1].address_mode == mem.REG_INDIRECT and i.operands[1].reg == m.M68K_REG_A2]
    store = loader._single(matches, "original-object directory insertion")
    cell_lookups = []
    for site, target in root.transfers.items():
        if not 0 < store.address - site < 70 or target not in routines:
            continue
        if any(i.mnemonic == "lea.l" and i.operands[0].address_mode in model.INDEXED
               and i.operands[0].mem.scale == 4 for i in routines[target].nodes.values()):
            cell_lookups.append((site, target))
    slot_call, lookup_cell = loader._single(cell_lookups, "record directory cell lookup")
    return dict(selector=parent.entry, source_tables=table_sources, pivot=pivot, override=override, region_header=region_head,
                original_pointer_store=store.address, cell_call=slot_call, cell_reader=lookup_cell)


def select_factory_region(image, layout, primary_roots):
    valid_tables, matching = [], []
    wanted = set(primary_roots)
    for address in layout["source_tables"]:
        entries = []
        for index in range(8):
            slot = address + index * 16
            words = [_integer(image, slot + offset, 4) for offset in (0, 4, 8, 12)]
            kind, signature, pointer, length = words
            if not signature:
                break
            if kind == layout["pivot"]:
                pointer = layout["override"]
            compatible = image.read(pointer, 4) == signature.to_bytes(4, "big")
            entry = dict(pointer=pointer, declared_length=length, signature_match=compatible)
            if compatible:
                chunks, records = scan_region(image, pointer, length, layout["region_header"])
                entry.update(chunks=chunks, records=records)
                if wanted.issubset({row.address for row in records if row.family == 138}):
                    matching.append((address, index))
            entries.append(entry)
        valid_tables.append((address, entries))
    address, position = loader._single(matching, "ROM table selecting the factory record container")
    table = next(rows for selected, rows in valid_tables if selected == address)
    return table, position, valid_tables


def _trampoline(routine):
    rows = sorted(routine.nodes.values(), key=lambda x: x.address)
    if [i.mnemonic for i in rows] != ["movea.l", "addq.l", "adda.w", "jmp"]:
        return False
    arg, add, delta, jump = rows
    a0 = m.M68K_REG_A0
    return (arg.operands[0].address_mode == mem.REG_DISP and arg.operands[0].mem.base_reg == args.SP
            and arg.operands[0].mem.disp == 4 and paths._register(arg.operands[1], a0)
            and add.operands[0].imm == 4 and paths._register(add.operands[1], a0)
            and delta.operands[0].address_mode == mem.REG_INDIRECT and delta.operands[0].reg == a0
            and paths._register(delta.operands[1], a0)
            and jump.operands[0].address_mode == mem.REG_INDIRECT and jump.operands[0].reg == a0)


def native_registrations(image, routines, initializer, region_entries, dispatch):
    loader._single((routines[target].entry for target in set(routines[initializer].transfers.values())
                    if target in routines and _trampoline(routines[target])), "native object trampoline")
    first, count = dispatch["first_slot"], dispatch["slots"]
    modules, writes = [], {}
    for section in region_entries:
        for record in section.get("records", ()):
            if record.family != 98:
                continue
            entry = record.address + 4 + _integer(image, record.address + 4, 2, signed=True)
            if not record.address <= entry < record.address + record.size or entry % 2:
                raise ValueError("native object entry outside bounded record")
            route = cpu.walk(image, entry, lower=record.address, upper=record.address + record.size, limit=600)
            if not route.returns or route.limited:
                raise ValueError("native initializer has no bounded return path")
            module = dict(record=record.address, entry=entry, writes=[])
            incoming = mem.incoming_edges(route)
            for site, insn in sorted(route.nodes.items()):
                if insn.mnemonic != "move.l" or insn.operands[0].type != m.M68K_OP_REG:
                    continue
                target = insn.operands[1]
                if target.address_mode != mem.REG_DISP or target.mem.base_reg != args.GLOBAL:
                    continue
                delta = target.mem.disp - first
                if not 0 <= delta < count * 4 or delta % 4:
                    continue
                origin = mem.origins_before(image, route, site, incoming).get(insn.operands[0].reg)
                if origin is None or origin.value is None or image.decode(origin.value) is None:
                    raise ValueError("unresolved native tag binding")
                tag = delta // 4
                if tag in writes:
                    raise ValueError("competing native tag writes")
                writes[tag] = origin.value
                module["writes"].append((tag, site, origin.value))
            modules.append(module)
    return modules, writes


def walk_program_tags(raw, payload, lengths):
    if not 0 <= payload < len(raw):
        raise ValueError("payload outside Program record")
    cursor = payload
    sections = []
    while cursor < len(raw):
        tag = raw[cursor]
        if tag == 0:
            return sections, cursor
        size = lengths.get(tag, 0)
        if not 0 < size <= len(raw) - cursor:
            return sections, None
        sections.append((cursor, tag))
        cursor += size
    return sections, None


def initial_header_guard(routine):
    """Recognize the actual byte read and signed bounds before native dispatch."""
    position = routine.entry
    seq = []
    for _ in range(5):
        insn = routine.nodes.get(position)
        if insn is None:
            raise ValueError("incomplete Program-entry guard")
        seq.append(insn)
        position += insn.size
    if [i.mnemonic for i in seq] != ["move.b", "cmpi.b", "blt.b", "cmpi.b", "bgt.b"]:
        raise ValueError("unexpected Program-entry guard")
    read, lower, _too_small, upper, _too_large = seq
    if (read.operands[0].address_mode != mem.POST_INC or read.operands[0].reg != m.M68K_REG_A3
            or not paths._register(read.operands[1], m.M68K_REG_D0)
            or any(not paths._register(i.operands[1], m.M68K_REG_D0)
                   or i.operands[0].type != m.M68K_OP_IMM for i in (lower, upper))):
        raise ValueError("Program-entry bounds do not apply to the read byte")
    return read.address, (mem.signed(lower.operands[0].imm, 8), mem.signed(upper.operands[0].imm, 8))


def registry_roundtrip(record, index_low, index_high, image, payload):
    """Carry an original ROM pointer through the observed bounded slot branch."""
    if not index_low <= record.ident <= index_high:
        raise ValueError("ID outside constructed type directory")
    if not 0 <= payload < record.size or image.read(record.address, record.size) is None:
        raise ValueError("payload or record outside bounded ROM object")
    cell = prov.Pointer("type_directory", 12 + 4 * (record.ident - index_low))
    pointer = prov.Pointer("rom", record.address - image.base)
    stack = prov.Var("sp")
    assign = prov.Routine(((4, 4), (8, 4)), {"entry": prov.Block((
        prov.Instruction("load", ("original", prov.Advance(stack, 4), 4)),
        prov.Instruction("load", ("cell", prov.Advance(stack, 8), 4)),
        prov.Instruction("store", (prov.Var("cell"), 4, prov.Var("original"))),
    ))})
    read = prov.Routine((), {"entry": prov.Block((
        prov.Instruction("call", ("result", "insert-empty-slot", (pointer, cell))),
        prov.Instruction("load", ("record", cell, 4)),
        prov.Instruction("load", ("tag", prov.Advance(prov.Var("record"), payload), 1)),
    ), result=prov.Var("tag"))})
    state = prov.State({"rom": prov.Region(0, len(image.data), True),
                        "type_directory": prov.Region(0, 12 + 4 * (index_high - index_low + 1))})
    rows = prov.Engine({"insert-empty-slot": assign, "lookup": read}).run("lookup", state)
    if prov.consensus(rows) != prov.Span(prov.Pointer("rom", pointer.offset + payload), 1):
        raise ValueError("model did not preserve the original ROM record")
    return [asdict(step) for step in rows[0].state.evidence]
