"""Recover the Program tag scanner and distinguish boot defaults from bindings."""

from __future__ import annotations

from capstone import m68k as m

from . import cpu32_arguments as args
from . import cpu32_loader_model as model
from . import cpu32_memory as mem
from . import cpu32_trace as cpu


def _reg(operand, number):
    return operand.type == m.M68K_OP_REG and operand.reg == number


def _immediate(operand):
    return operand.imm if operand.type == m.M68K_OP_IMM else None


def size_dispatch(routine):
    rows = sorted(routine.nodes.values(), key=lambda insn: insn.address)
    if [i.mnemonic for i in rows] != ["move.w", "cmpi.w", "bhi.b", "lsl.w", "addi.w", "movea.l", "jmp"]:
        return None
    load, bound, _outside, scale, offset, indexed, jump = rows
    data, pointer = m.M68K_REG_D0, m.M68K_REG_A0
    src = load.operands[0]
    mem_index = indexed.operands[0]
    target = jump.operands[0]
    if (src.address_mode != mem.REG_DISP or src.mem.base_reg != args.SP or src.mem.disp != 4
            or any(not _reg(i.operands[1], data) for i in (load, bound, scale, offset))
            or _immediate(scale.operands[0]) != 2 or _immediate(bound.operands[0]) != 127
            or _immediate(offset.operands[0]) is None or mem_index.address_mode not in model.INDEXED
            or mem_index.mem.base_reg != args.GLOBAL or mem_index.mem.index_reg != data
            or mem_index.mem.index_size or mem_index.mem.scale not in (0, 1)
            or mem_index.mem.in_disp or mem_index.mem.out_disp or mem_index.mem.disp
            or not _reg(indexed.operands[1], pointer)
            or target.address_mode != mem.REG_DISP or target.mem.base_reg != pointer):
        return None
    return dict(entry=routine.entry, first_slot=mem.signed(offset.operands[0].imm, 16),
                slots=128, stride=4, target_adjustment=target.mem.disp)


def _scanner(routine, routines):
    if len(set(routine.transfers.values())) != 1:
        return None
    child, = set(routine.transfers.values())
    dispatch = size_dispatch(routines[child]) if child in routines else None
    if not dispatch:
        return None
    for insn in routine.nodes.values():
        if insn.mnemonic != "cmpi.b" or insn.operands[1].address_mode != mem.REG_INDIRECT:
            continue
        tag = _immediate(insn.operands[0])
        cursor = insn.operands[1].reg
        if tag is None:
            continue
        reads_tag = any(i.mnemonic == "move.b" and i.operands[0].address_mode == mem.REG_INDIRECT
                        and i.operands[0].reg == cursor for i in routine.nodes.values())
        makes_step = any(i.mnemonic == "adda.l" and _reg(i.operands[0], m.M68K_REG_D0)
                         and _reg(i.operands[1], cursor) for i in routine.nodes.values())
        if reads_tag and makes_step:
            return dict(scanner=routine.entry, match_tag=tag, dispatch=dispatch)
    return None


def scanners_near_calls(routines, program_payload_calls):
    found = {}
    for owner, site in program_payload_calls:
        for position, target in routines[owner].transfers.items():
            if site < position <= site + 70 and target in routines and (row := _scanner(routines[target], routines)):
                found[target] = row
    return [found[entry] for entry in sorted(found)]


def boot_vectors(image, starts):
    """Check the counted pointer-copy loops immediately before A0 becomes A5."""
    anchor = [i for i in starts.values() if i.mnemonic == "movea.l"
              and _reg(i.operands[0], m.M68K_REG_A0) and _reg(i.operands[1], args.GLOBAL)]
    if len(anchor) != 1:
        raise ValueError("A5 bootstrap is ambiguous")
    anchor = anchor[0]
    rows = sorted((i for i in starts.values() if anchor.address - 80 < i.address <= anchor.address),
                  key=lambda insn: insn.address)
    loops = []
    for i in range(len(rows) - 5):
        source, count, store, advance, subtract, back = rows[i:i + 6]
        if [item.mnemonic for item in (source, count, store, advance, subtract)] != [
            "lea.l", "move.l", "move.l", "addq.l", "subq.l"
        ]:
            continue
        if (not _reg(source.operands[1], m.M68K_REG_A1) or not _reg(count.operands[1], m.M68K_REG_D0)
                or not _reg(store.operands[0], m.M68K_REG_A1) or store.operands[1].address_mode != mem.POST_INC
                or store.operands[1].reg != m.M68K_REG_A0 or _immediate(advance.operands[0]) != 2
                or not _reg(advance.operands[1], m.M68K_REG_A1) or _immediate(subtract.operands[0]) != 4
                or not _reg(subtract.operands[1], m.M68K_REG_D0) or cpu.operation(back) not in {"bne", "bgt"}
                or cpu.branch_target(back) != store.address
                or any(a.address + a.size != b.address for a, b in zip(rows[i:i + 5], rows[i + 1:i + 6]))):
            continue
        size = _immediate(count.operands[0])
        address = cpu.absolute_operand(source, source.operands[0])
        if size is None or not 0 < size <= 4096 or size % 4 or address is None or image.read(address, size // 2) is None:
            raise ValueError("unbounded bootstrap vector source")
        loops.append(dict(site=source.address, after=back.address + back.size, source=address, pointer_count=size // 4))
    if len(loops) != 2 or loops[0]["after"] != loops[1]["site"] or loops[1]["after"] != anchor.address:
        raise ValueError("bootstrap vector loops do not run up to A5 initialization")
    return loops


def projected_slots(loops, dispatch):
    values = [row["source"] + 2 * i for row in loops for i in range(row["pointer_count"])]
    first, stride, count = dispatch["first_slot"], dispatch["stride"], dispatch["slots"]
    if first % 4 or stride != 4 or not -len(values) * 4 <= first < 0 or first + (count - 1) * stride >= 0:
        raise ValueError("tag pointer vector is outside the proven bootstrap writes")
    return {tag: values[(first + stride * tag) // 4] + dispatch["target_adjustment"] for tag in range(count)}


def fixed_bindings(image, starts, routines, dispatch):
    first, stride, count = dispatch["first_slot"], dispatch["stride"], dispatch["slots"]
    sites = {}
    for address, insn in starts.items():
        if insn.mnemonic != "move.l":
            continue
        src, dst = insn.operands
        if src.type != m.M68K_OP_REG or dst.address_mode != mem.REG_DISP or dst.mem.base_reg != args.GLOBAL:
            continue
        delta = dst.mem.disp - first
        if 0 <= delta < count * stride and delta % stride == 0:
            sites[address] = delta // stride
    evidence = set()
    for routine in routines.values():
        incoming = mem.incoming_edges(routine)
        for site in routine.nodes.keys() & sites.keys():
            previous = incoming.get(site, ())
            if len(previous) != 1:
                continue
            lea = routine.nodes[next(iter(previous))]
            if (lea.mnemonic != "lea.l" or lea.address + lea.size != site
                    or not _reg(lea.operands[1], starts[site].operands[0].reg)):
                continue
            pointer = cpu.absolute_operand(lea, lea.operands[0])
            if pointer is None:
                continue
            target = pointer + dispatch["target_adjustment"]
            try:
                size = model.execute(image, cpu.walk(image, target), {}, {}, {})
            except args.UnsupportedPath:
                continue
            if 0 < size <= 4096:
                evidence.add((site, sites[site], target, size))
    return sorted(evidence)


def inspect(image, starts, routines, scanners, primary_payloads):
    dispatches = {tuple(sorted(row["dispatch"].items())) for row in scanners}
    if len(dispatches) != 1:
        raise ValueError("Program scanners have ambiguous dispatch")
    dispatch = dict(next(iter(dispatches)))
    loops = boot_vectors(image, starts)
    slots = projected_slots(loops, dispatch)
    invalid = sum(image.read(address, 2) == b"\x4a\xfc" for address in slots.values())
    bindings = fixed_bindings(image, starts, routines, dispatch)
    initial = {image.read(address, 1)[0] for address in primary_payloads}
    resolved_tags = {tag for _, tag, _, _ in bindings}
    summary = dict(
        tag_scanners=len(scanners), scan_targets=sorted(row["match_tag"] for row in scanners),
        tag_dispatch_slots=dispatch["slots"], bootstrap_pointer_copy_counts=[x["pointer_count"] for x in loops],
        bootstrap_slots_pointing_to_illegal=invalid,
        fixed_tag_bindings=[dict(tag=tag, block_length=length) for _, tag, _, length in bindings],
        initial_primary_payload_tags=sorted(initial),
        primary_payloads_with_known_initial_tag_binding=sum(image.read(addr, 1)[0] in resolved_tags
                                                           for addr in primary_payloads),
    )
    detail = dict(scanners=scanners, dispatch=dispatch, startup_loops=loops, boot_targets=slots, fixed_bindings=bindings)
    return summary, detail
