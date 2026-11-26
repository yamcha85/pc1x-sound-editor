"""Connect the OS 2.02 serialized layer root to the note dispatch."""

from __future__ import annotations

from capstone import m68k as m

from . import cpu32_memory as mem
from . import cpu32_parameter_audit as audit
from . import cpu32_trace as cpu
from . import pc1x_provenance_paths as paths

A0, A1, A2, A3, A4, A5, A6, A7 = (getattr(m, f"M68K_REG_A{i}") for i in range(8))
D0 = m.M68K_REG_D0
reg = paths._register


def relative(operand, base, offset=None):
    return (operand.address_mode == mem.REG_DISP and operand.mem.base_reg == base
            and (offset is None or operand.mem.disp == offset))


def indirect(operand, base, mode=mem.REG_INDIRECT):
    return operand.address_mode == mode and operand.reg == base


def sequence(routine, start, names):
    result = []
    for name in names.split():
        insn = routine.nodes.get(start)
        if insn is None or insn.mnemonic != name:
            return ()
        result.append(insn)
        start += insn.size
    return result


def publisher(compiler, layer):
    slots = set()
    for site in compiler.nodes:
        window = sequence(compiler, site, "lea.l move.l")
        if not window:
            continue
        lea, save = window
        if (relative(lea.operands[0], A4) and reg(lea.operands[1], A0)
                and reg(save.operands[0], A0) and relative(save.operands[1], A6)):
            slots.add((lea.operands[0].mem.disp, save.operands[1].mem.disp))
    root_slot, link_slot = _unique(slots, "compiler's layer root")
    opening = sequence(layer, layer.entry, "movea.l lea.l move.l movea.l move.l move.l")
    if not opening:
        raise ValueError("unrecognized layer publication")
    save, lea, emit, load_root, publish, next_link = opening
    if not (reg(save.operands[0], A2) and reg(save.operands[1], A1)
            and lea.operands[0].address_mode == m.M68K_AM_PCI_DISP and reg(lea.operands[1], A0)
            and reg(emit.operands[0], A0) and indirect(emit.operands[1], A2, mem.POST_INC)
            and relative(load_root.operands[0], A6, link_slot) and reg(load_root.operands[1], A0)
            and reg(publish.operands[0], A1) and indirect(publish.operands[1], A0)
            and reg(next_link.operands[0], A2) and relative(next_link.operands[1], A6, link_slot)):
        raise ValueError("layer root publication fails operand checks")
    return root_slot, cpu.absolute_operand(lea, lea.operands[0]), publish.address


def _unique(values, label):
    if len(values) != 1:
        raise ValueError(f"expected one {label}")
    result, = values
    return result


def note_dispatch(routines, root_slot):
    result = set()
    for routine in routines.values():
        for site, load in routine.nodes.items():
            if load.mnemonic != "movea.l" or not relative(load.operands[0], A4, root_slot):
                continue
            window = sequence(routine, site, "movea.l movea.l jsr")
            if not window:
                continue
            load, fetch, call = window
            if (reg(load.operands[1], A3) and indirect(fetch.operands[0], A3, mem.POST_INC)
                    and reg(fetch.operands[1], A0) and indirect(call.operands[0], A0)
                    and any(i.mnemonic == "movea.l" and relative(i.operands[0], A6, 8) and reg(i.operands[1], A4)
                            for i in list(mem.linear_history(routine, load.address, mem.incoming_edges(routine), limit=32)))):
                result.add((routine.entry, call.address, load.address, fetch.address))
    return _unique(result, "unadjusted runtime dispatch of the layer root")


def reaches(routine, target, blocked=None):
    pending = [routine.entry]
    seen = {blocked}
    while pending:
        position = pending.pop()
        if position in seen:
            continue
        if position == target:
            return True
        seen.add(position)
        pending.extend(routine.successors.get(position, ()))
    return False


def indexed_source(routine, call_site):
    """Check that the first call argument comes from the A5 slot indexed by a word."""
    incoming = mem.incoming_edges(routine)
    before = list(mem.linear_history(routine, call_site, incoming, limit=1))
    if not before or before[0].mnemonic != "move.l" or not indirect(before[0].operands[1], A7, mem.PRE_DEC):
        return None
    push = before[0].operands[0]
    if push.type != m.M68K_OP_REG or push.reg not in (A3, A4):
        return None
    for site, i in routine.nodes.items():
        if i.mnemonic != "lea.l" or site >= call_site or not relative(i.operands[0], A5):
            continue
        span = sequence(routine, site, "lea.l move.w ext.l lsl.l adda.l movea.l")
        if not span:
            continue
        base, index, extend, shift, add, read = span
        if not (reg(base.operands[1], A0) and relative(index.operands[0], A7) and reg(index.operands[1], D0)
                and reg(extend.operands[0], D0) and shift.operands[0].type == m.M68K_OP_IMM and shift.operands[0].imm == 2
                and reg(shift.operands[1], D0) and reg(add.operands[0], D0) and reg(add.operands[1], A0)
                and indirect(read.operands[0], A0) and reg(read.operands[1], push.reg)):
            continue
        between = (k for addr, k in routine.nodes.items() if read.address < addr < call_site)
        if (any(cpu.operation(k) in cpu.CALLS or (len(k.operands) > 1 and reg(k.operands[-1], push.reg)) for k in between)
                or reaches(routine, call_site, blocked=read.address)):
            continue
        return base.operands[0].mem.disp, site
    return None


def note_on_route(image, routines, switches, note_callers):
    matches = set()
    for switch in switches.values():
        for routine in routines.values():
            if switch.guard not in routine.nodes:
                continue
            previous = list(mem.linear_history(routine, switch.guard, mem.incoming_edges(routine), limit=3))
            if [i.mnemonic for i in previous] != ["move.w", "ror.w", "subq.w"]:
                continue
            source, shift, bias = previous
            mask_reg = source.operands[0].reg
            if (not reg(source.operands[0], mask_reg) or not all(reg(i.operands[1], D0) for i in previous)
                    or not (shift.operands[0].type == bias.operands[0].type == m.M68K_OP_IMM)
                    or shift.operands[0].imm != 4 or bias.operands[0].imm != 8):
                continue
            masked = set()
            for site in routine.nodes:
                if site >= source.address or not (ops := sequence(routine, site, "move.w clr.w move.b and.w")):
                    continue
                mask, reset, load, combine = ops
                if (mask.operands[0].type == m.M68K_OP_IMM and mask.operands[0].imm == 0xf0
                        and reg(mask.operands[1], mask_reg) and reg(reset.operands[0], D0)
                        and relative(load.operands[0], A7) and reg(load.operands[1], D0)
                        and reg(combine.operands[0], D0) and reg(combine.operands[1], mask_reg)
                        and not reaches(routine, source.address, blocked=combine.address)):
                    masked.add(load.address)
            if len(masked) != 1 or len(switch.targets) < 2:
                continue
            note_on = cpu.walk(image, switch.targets[1], lower=routine.entry, upper=max(routine.nodes) + 16)
            for site, target in note_on.transfers.items():
                if target in note_callers:
                    matches.add((routine.entry, switch.address, next(iter(masked)), site, target))
    return _unique(matches, "MIDI note-on branch reaching the layer runtime")


def trace(image, local, layer_handler):
    _, routines, _, switches, _, _ = audit.recover(image)
    consumer = local["consumer"]
    compiler = routines[consumer["consumer"]]
    root, layer_entry, store = publisher(compiler, cpu.walk(image, layer_handler))
    reader, dispatch, root_load, stream_fetch = note_dispatch(routines, root)
    feeds = set(consumer["conditional_feeds"])
    wrapper = _unique({r.entry for r in routines.values() if any(r.transfers.get(site) == compiler.entry for site in feeds)},
                      "conditional Program compiler wrapper")
    callers = {}
    for target in (wrapper, reader):
        callers[target] = sorted((r.entry, site, *source) for r in routines.values() for site, entry in r.transfers.items()
                                if entry == target and (source := indexed_source(r, site)))
    matching = {row[2] for row in callers[wrapper]} & {row[2] for row in callers[reader]}
    slot = _unique(matching, "shared compiled Program object table")
    note_on = note_on_route(image, routines, switches, {row[0] for row in callers[reader] if row[2] == slot})
    if image.decode(layer_entry) is None:
        raise ValueError("published runtime entry does not decode")
    return dict(compiler=compiler.entry, compile_wrapper=wrapper, layer_root_offset=root, publish=store,
                runtime_reader=reader, runtime_dispatch=dispatch, layer_entry=layer_entry,
                runtime_root_load=root_load, runtime_stream_fetch=stream_fetch,
                object_table_offset=slot, matching_compile_callers=callers[wrapper], matching_runtime_callers=callers[reader],
                note_on_route=note_on)
