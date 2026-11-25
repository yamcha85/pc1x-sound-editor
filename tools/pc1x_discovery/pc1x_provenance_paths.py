"""Lift narrow CPU32 loader, handler installation and memcpy evidence slices."""

from __future__ import annotations

from dataclasses import asdict
import re

from capstone import m68k as m

from . import cpu32_arguments as args
from . import cpu32_loader_audit as loader
from . import cpu32_loader_model as model
from . import cpu32_memory as mem
from . import cpu32_provenance as prov
from . import cpu32_tag_frontier as tags
from . import cpu32_trace as cpu


def _register(operand, reg):
    return operand.type == m.M68K_OP_REG and operand.reg == reg


def _forward(back, following):
    return back.address + back.size == following.address


def install_blocks(image, routines, dispatch):
    first, count, stride = dispatch["first_slot"], dispatch["slots"], dispatch["stride"]
    found = set()
    for routine in routines.values():
        body = sorted(routine.nodes.values(), key=lambda x: x.address)
        for source, target, limit, store, repeat in zip(body, body[1:], body[2:], body[3:], body[4:]):
            sequence = (source, target, limit, store, repeat)
            if [insn.mnemonic for insn in sequence] != ["lea.l", "lea.l", "move.w", "move.l", "dbra"]:
                continue
            if not all(_forward(a, b) for a, b in zip(sequence, sequence[1:])):
                continue
            dst = target.operands[0]
            if dst.address_mode != mem.REG_DISP or dst.mem.base_reg != args.GLOBAL:
                continue
            delta = dst.mem.disp - first
            if not 0 <= delta < count * stride or delta % stride:
                continue
            installed = cpu.absolute_operand(source, source.operands[0])
            if (not _register(source.operands[1], m.M68K_REG_A0) or not _register(target.operands[1], m.M68K_REG_A1)
                    or limit.operands[0].type != m.M68K_OP_IMM or not _register(limit.operands[1], m.M68K_REG_D0)
                    or not _register(store.operands[0], m.M68K_REG_A0)
                    or store.operands[1].address_mode != mem.POST_INC or store.operands[1].reg != m.M68K_REG_A1
                    or not _register(repeat.operands[0], m.M68K_REG_D0) or cpu.branch_target(repeat) != store.address
                    or installed is None or image.decode(installed) is None):
                continue
            length = limit.operands[0].imm + 1
            start = delta // stride
            if not 1 <= length <= count - start:
                raise ValueError("unbounded tag installation range")
            found.add((routine.entry, source.address, start, length, installed))
    installed = {}
    for _, _, start, length, handler in sorted(found):
        for tag in range(start, start + length):
            if tag in installed:
                raise ValueError("ambiguous grouped installation order")
            installed[tag] = handler
    if len(installed) != count or len({x[0] for x in found}) != 1:
        raise ValueError("partial installation or multiple owners")
    return installed, sorted(found)


def tag_lengths(image, installed, dispatch):
    lengths = {}
    for tag, pointer in sorted(installed.items()):
        leaf = pointer + dispatch["target_adjustment"]
        try:
            lengths[tag] = model.execute(image, cpu.walk(image, leaf), {}, {}, {})
        except args.UnsupportedPath:
            continue
    return lengths


def _saved_continuation(image, routine, entry, dispatch):
    """Link a handler's restored registers to the caller saving the same slot."""
    path = cpu.walk(image, entry)
    decoded = sorted(path.nodes.values(), key=lambda x: x.address)
    if len(decoded) != 2 or [i.mnemonic for i in decoded] != ["movem.l", "jmp"]:
        return None
    restore, tail = decoded
    slot, mask = restore.operands
    if (slot.address_mode != mem.REG_DISP or slot.mem.base_reg != args.GLOBAL
            or tail.operands[0].address_mode != mem.REG_INDIRECT or tail.operands[0].reg != m.M68K_REG_A0
            or mask.register_bits & 0x1ff != 1 << 8):
        return None
    frame = routine.nodes[routine.entry]
    if cpu.operation(frame) != "link" or not _register(frame.operands[0], m.M68K_REG_A6):
        return None
    argument = [i for i in routine.nodes.values() if i.mnemonic == "movea.l" and _register(i.operands[1], m.M68K_REG_A3)]
    if len(argument) != 1:
        return None
    src = argument[0].operands[0]
    if src.address_mode != mem.REG_DISP or src.mem.base_reg != m.M68K_REG_A6 or src.mem.disp != 12:
        return None
    for insn in routine.nodes.values():
        if insn.mnemonic != "movem.l":
            continue
        a, b = insn.operands
        if (a.type != m.M68K_OP_REG_BITS or a.register_bits != mask.register_bits
                or b.address_mode != mem.REG_DISP or b.mem.base_reg != args.GLOBAL or b.mem.disp != slot.mem.disp):
            continue
        incoming = mem.incoming_edges(routine)
        prior = incoming.get(insn.address, ())
        if len(prior) != 1:
            continue
        lea = routine.nodes[next(iter(prior))]
        if lea.mnemonic != "lea.l" or not _register(lea.operands[1], m.M68K_REG_A0):
            continue
        target = cpu.absolute_operand(lea, lea.operands[0])
        if target is None or not routine.entry <= target < routine.entry + 256:
            continue
        follow = cpu.walk(image, target, lower=routine.entry, upper=routine.entry + 256)
        if not follow.returns or not any(cpu.operation(i) == "unlk" and _register(i.operands[0], m.M68K_REG_A6)
                                         for i in follow.nodes.values()):
            continue
        index_reads = [i for i in routine.nodes.values() if i.mnemonic == "movea.l"
                       and i.operands[0].address_mode in model.INDEXED
                       and i.operands[0].mem.base_reg == args.GLOBAL and i.operands[0].mem.scale == dispatch["stride"]
                       and mem.signed(i.operands[0].mem.in_disp or i.operands[0].mem.disp, 32) == dispatch["first_slot"]]
        for read in index_reads:
            before = incoming.get(read.address, ())
            jump = routine.nodes.get(read.address + read.size)
            if len(before) != 1 or jump is None or cpu.operation(jump) != "jsr":
                continue
            guard = routine.nodes[next(iter(before))]
            tag_sources = incoming.get(guard.address, ())
            if cpu.operation(guard) != "ble" or not _forward(guard, read) or len(tag_sources) != 1:
                continue
            tag_read = routine.nodes[next(iter(tag_sources))]
            zero = [routine.nodes[site] for site in incoming.get(tag_read.address, ())]
            if (tag_read.mnemonic == "move.b" and tag_read.operands[0].address_mode in (mem.REG_INDIRECT, mem.POST_INC)
                    and tag_read.operands[0].reg == m.M68K_REG_A3 and tag_read.operands[1].reg == m.M68K_REG_D0
                    and len(zero) == 1 and zero[0].mnemonic == "clr.w" and _register(zero[0].operands[0], m.M68K_REG_D0)
                    and jump.operands[0].address_mode == mem.REG_INDIRECT and jump.operands[0].reg == m.M68K_REG_A0
                    and target in follow.nodes):
                return dict(consumer=routine.entry, reg_mask=mask.register_bits, slot=slot.mem.disp,
                            save=insn.address, restore=entry, continuation=target, tag_load=tag_read.address,
                            tag_advances_cursor=tag_read.operands[0].address_mode == mem.POST_INC,
                            indexed_dispatch=jump.address)
    return None


def _forwarded_second_argument(routine, wrapper_site, consumer):
    """Check that a payload result can survive to the two-longword call ABI."""
    to = routine.nodes[wrapper_site].address + routine.nodes[wrapper_site].size
    pending = [(to, True, False, 0)]
    seen = set()
    forwards, lost = set(), set()
    allowed = {"addq", "move", "movea", "clr", "cmpi", "tst", "suba", "bra", "beq", "bne"}
    a3 = m.M68K_REG_A3
    while pending:
        site, d0_live, live, depth = pending.pop()
        if (site, d0_live, live) in seen or depth >= 24 or site not in routine.nodes:
            continue
        seen.add((site, d0_live, live))
        insn = routine.nodes[site]
        op = cpu.operation(insn)
        if op in cpu.CALLS or op not in allowed:
            continue
        if insn.mnemonic == "movea.l" and all(_register(o, r) for o, r in zip(insn.operands, (args.RETURN, a3))):
            live = d0_live
        elif insn.operands and _register(insn.operands[-1], a3) and op in {"movea", "suba", "addq", "move", "clr"}:
            live = False
        if insn.operands and _register(insn.operands[-1], args.RETURN) and op in {"suba", "addq", "move", "clr"}:
            d0_live = False
        if any(o.address_mode in (mem.PRE_DEC, mem.POST_INC) and o.reg == a3 for o in insn.operands):
            live = False
        if (insn.mnemonic == "move.l" and _register(insn.operands[0], a3)
                and insn.operands[1].address_mode == mem.PRE_DEC and insn.operands[1].reg == args.SP):
            push = routine.nodes.get(insn.address + insn.size)
            call = routine.nodes.get(push.address + push.size) if push else None
            if (push and push.mnemonic == "move.l" and _register(push.operands[0], m.M68K_REG_A4)
                    and push.operands[1].address_mode == mem.PRE_DEC and push.operands[1].reg == args.SP
                    and call and routine.transfers.get(call.address) == consumer
                    and routine.successors.get(site) == (push.address,) and routine.successors.get(push.address) == (call.address,)):
                (forwards if live else lost).add(call.address)
        pending.extend((successor, d0_live, live, depth + 1) for successor in routine.successors.get(site, ()))
    return forwards, lost


def locate_consumer(image, routines, loader_detail, installed, first_tag):
    wrapper = loader_detail["program_payload_forwarding_sites"][0]["routine"]
    callers = loader._direct_calls(routines, wrapper)
    targets = {target for owner, _ in callers for target in routines[owner].transfers.values() if target in routines}
    dispatch = loader_detail["tag_dispatch_frontier"]["dispatch"]
    selected = [x for target in targets if (x := _saved_continuation(image, routines[target], installed[first_tag], dispatch))]
    if len(selected) != 1:
        raise ValueError("ambiguous continuation consumer")
    observed = selected[0]
    sites, lost = set(), set()
    for owner, site in callers:
        complete, alternate = _forwarded_second_argument(routines[owner], site, observed["consumer"])
        sites.update(complete)
        lost.update(alternate)
    return observed | dict(conditional_feeds=sorted(sites), alternatives_without_payload=sorted(lost))


def _slot(reader):
    return prov.Pointer("a5", reader)


def replay_program_tag_consumption(record_size, payload, trace, *, initialized=False):
    """Replay the lifted ABI with the selected boot or initialized handler."""
    stack = prov.Var("sp")
    saved = _slot(trace["slot"])
    body = prov.Routine(((4, 4), (8, 4)), {"entry": prov.Block((
        prov.Instruction("store", (saved, 4, prov.Pointer("continuation"))),
        prov.Instruction("load", ("payload", prov.Advance(stack, 8), 4)),
        prov.Instruction("load", ("tag", prov.Var("payload"), 1)),
        prov.Instruction("call", ("destination", "restore-caller", ())),
    ), result=prov.Var("destination"))})
    restore = prov.Routine((), {"entry": prov.Block((
        prov.Instruction("load", ("target", saved, 4)),
    ), result=prov.Var("target"))})
    if initialized:
        if not trace["tag_advances_cursor"]:
            raise ValueError("dispatcher does not advance the tag cursor")
        body = prov.Routine(((4, 4), (8, 4)), {"entry": prov.Block((
            prov.Instruction("load", ("payload", prov.Advance(stack, 8), 4)),
            prov.Instruction("load", ("tag", prov.Var("payload"), 1)),
            prov.Instruction("call", ("header", "native-header", (prov.Advance(prov.Var("payload"), 1),))),
        ), result=prov.Var("header"))})
        restore = prov.Routine(((4, 4),), {"entry": prov.Block((
            prov.Instruction("load", ("cursor", prov.Advance(stack, 4), 4)),
            prov.Instruction("load", ("header", prov.Var("cursor"), 1)),
        ), result=prov.Var("header"))})
    state = prov.State({"factory": prov.Region(0, record_size, True), "a5": prov.Region(-4096, 4096),
                        "continuation": prov.Region(0, 2, True)})
    name = "native-header" if initialized else "restore-caller"
    result = prov.Engine({"consumer": body, name: restore}).run("consumer", state, (None, prov.Pointer("factory", payload)))
    return prov.consensus(result), [asdict(row) for row in result[0].state.evidence], list(result[0].state.issues)


def diagnostic_objects(image, routines, loader_detail):
    """Locate only typed requests with a unique, independently bounded record."""
    directory = loader_detail["directory_entry"]
    want = set()
    for owner, _ in loader_detail["diagnostic_direct_callers"]:
        routine = routines[owner]
        for site, callee in routine.transfers.items():
            if callee != directory:
                continue
            history = list(mem.linear_history(routine, site, mem.incoming_edges(routine), limit=5))
            if len(history) < 2:
                continue
            last = history[-2:]
            if all(i.mnemonic == "move.w" and i.operands[0].type == m.M68K_OP_IMM
                   and i.operands[1].address_mode == mem.PRE_DEC and i.operands[1].reg == args.SP for i in last):
                want.add((last[-1].operands[0].imm, last[0].operands[0].imm))
    results = []
    for family, ident in sorted(want):
        if not 128 <= family <= 159 or not 0 <= ident <= 1023:
            continue
        tag = ((family - 96) << 2) | (ident >> 8)
        signature = bytes((tag, ident & 255))
        candidates = []
        for match in re.finditer(re.escape(signature), image.data):
            offset = match.start()
            record = image.base + offset
            header = image.read(record, 6)
            if header is None:
                continue
            size, payload = int.from_bytes(header[2:4], "big"), 4 + int.from_bytes(header[4:6], "big")
            if not 8 <= payload < size or image.read(record, size) is None:
                continue
            name = image.read(record + 6, payload - 6)
            end = name.find(b"\0")
            if end > 0 and all(32 <= byte < 127 for byte in name[:end]) and payload == ((end + 8) & ~1):
                candidates.append((record, size, payload))
        if len(candidates) == 1:
            record, size, payload = candidates[0]
            actual = {key: loader._read_object(image, routines[entry], record)
                      for key, entry in loader_detail["header_readers"].items()}
            first = loader._read_object(image, routines[loader_detail["relative_reader_entry"]], record)
            if actual == {"type": family, "id": ident, "length": size} and first == record + payload:
                results.append(dict(type=family, id=ident, record=record, bytes=size, payload=first))
    return want, results


def _stack_copy_destination(routine, site, backedge):
    insn = routine.nodes[site]
    register = insn.operands[1].reg
    if register == args.SP:
        return True
    for prior in reversed(tuple(mem.linear_history(routine, site, mem.incoming_edges(routine), backedge, limit=28))):
        if not prior.operands or not _register(prior.operands[-1], register):
            continue
        src = prior.operands[0]
        return ((prior.mnemonic == "movea.l" and _register(src, args.SP))
                or (prior.mnemonic == "lea.l" and src.address_mode == mem.REG_INDIRECT and src.reg == args.SP))
    return False


def copy_evidence(image, routines, primary, factory):
    observed = mem.inspect_provenance(image, routines, primary, {}, set())["copies"]
    details = []
    for site, alternatives in sorted(observed.items()):
        owners = [r for r in routines.values() if site in r.nodes]
        for backedge, source, destination in sorted(alternatives, key=repr):
            for owner in owners:
                insn = owner.nodes[site]
                repeat = owner.nodes.get(backedge)
                if repeat is None or repeat.mnemonic != "dbra":
                    continue
                counter = repeat.operands[0].reg
                incoming = mem.incoming_edges(owner)
                registers = mem.origins_before(image, owner, site, incoming, backedge)
                seed = registers.get(counter)
                width = mem.size(insn) * ((seed.value & 0xffff) + 1) if seed and seed.value is not None else 0
                if width < 1 or not _stack_copy_destination(owner, site, backedge):
                    details.append(dict(site=site, owner=owner.entry, source=source, destination=destination,
                                        width=width, classification="unresolved_copy_extent_or_destination"))
                    continue
                origin = None if source is None else prov.Pointer("rom", source - image.base)
                record_hit = source is not None and primary[0] <= source and source + width <= primary[1]
                factory_overlap = source is not None and source < factory[1] and factory[0] < source + width
                target = prov.Pointer("scratch")
                run_copy = prov.Routine(((4, 4), (8, 4)), {"entry": prov.Block((
                    prov.Instruction("load", ("source", prov.Advance(prov.Var("sp"), 4), 4)),
                    prov.Instruction("load", ("target", prov.Advance(prov.Var("sp"), 8), 4)),
                    prov.Instruction("copy", (prov.Var("source"), prov.Var("target"), width)),
                    prov.Instruction("load", ("snapshot", prov.Var("target"), width)),
                ), result=prov.Var("snapshot"))})
                state = prov.State({"rom": prov.Region(0, len(image.data), True), "scratch": prov.Region(0, width)})
                outcomes = prov.Engine({"copy-loop": run_copy}).run("copy-loop", state, (origin, target))
                result = prov.consensus(outcomes)
                details.append(dict(site=site, owner=owner.entry, source=source, destination="stack-scratch",
                                    width=width, source_in_primary=record_hit, source_overlaps_factory=factory_overlap,
                                    classification="anchored_rom_copy" if result else "unresolved_copy_source",
                                    issues=list(outcomes[0].state.issues)))
    return details


def _last_definitions(routine, site, reg):
    incoming = mem.incoming_edges(routine)
    pending = [(site, reg, 0)]
    visited = set()
    paths = set()
    preserving = {"move", "movea", "lea", "moveq", "cmp", "cmpi", "tst", "btst", "clr", "addq", "subq",
                  "add", "sub", "adda", "suba", "and", "andi", "or", "ext", "lsl", "lsr", "asl", "asr",
                  "bra", "beq", "bne", "bge", "bgt", "ble", "blt", "bcs", "bcc", "bhi", "bls",
                  "dbra", "dbne", "movem", "link", "unlk", "pea", "nop"}
    while pending:
        at, register, depth = pending.pop()
        if (at, register) in visited:
            continue
        visited.add((at, register))
        preceding = incoming.get(at, ())
        if depth >= 50 or not preceding or at == routine.entry:
            paths.add(("frame_or_budget", at))
            continue
        for position in preceding:
            insn = routine.nodes[position]
            operation = cpu.operation(insn)
            if operation in cpu.CALLS:
                paths.add(("unresolved_register_across_call", position))
                continue
            if operation not in preserving:
                paths.add(("unsupported_register_effect", position))
                continue
            operands = insn.operands
            writes = operands and _register(operands[-1], register) and operation not in {
                "cmp", "cmpi", "tst", "btst",
            }
            if writes and operation in {"move", "movea", "moveq"}:
                source = operands[0]
                if source.type == m.M68K_OP_REG:
                    pending.append((position, source.reg, depth + 1))
                elif source.type == m.M68K_OP_IMM:
                    paths.add(("literal", position))
                else:
                    base = source.mem.base_reg if source.address_mode == mem.REG_DISP else source.reg
                    paths.add(("stack_slot" if base == args.SP else "a5_slot" if base == args.GLOBAL
                               else "unresolved_memory_base", position))
            elif writes or (operation == "movem" and operands[1].type == m.M68K_OP_REG_BITS):
                paths.add(("unresolved_register_definition", position))
            else:
                pending.append((position, register, depth + 1))
    return sorted(paths)


def backtrack_method_arguments(routines, calls):
    roots = {row["site"] for row in calls}
    traced = []
    for routine in routines.values():
        incoming = mem.incoming_edges(routine)
        for site in sorted(roots & routine.nodes.keys()):
            history = tuple(mem.linear_history(routine, site, incoming, limit=32))
            pushes = [i for i in history if i.mnemonic == "move.w"
                      and i.operands[1].address_mode == mem.PRE_DEC and i.operands[1].reg == args.SP]
            if len(pushes) >= 2 and pushes[-2].operands[0].type == m.M68K_OP_REG:
                older = pushes[-2]
                traced.append(dict(owner=routine.entry, call=site, register=older.operands[0].reg,
                                   definition_alternatives=_last_definitions(routine, older.address, older.operands[0].reg)))
    return traced
