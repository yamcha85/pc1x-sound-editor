"""Replay a factory layer into the OS 2.02 Note On consumer in scratch memory."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from capstone import m68k as m

from . import cpu32_layer_replay as machine
from . import cpu32_memory as mem
from . import cpu32_parameter_audit as audit
from . import cpu32_trace as cpu
from . import pc1x_memory_edges as board
from . import pc1x_rom_loader as rom
from . import pc1x_threaded_parameter_probe as probe
from . import preset_alignment as alignment
from .local_output import new_output, write_json

SCRATCH = 0x01000000
REGIONS = ((SCRATCH, SCRATCH + 0x10000), (SCRATCH + 0x20000, SCRATCH + 0x60000))
FRAME = SCRATCH + 0x1000
GLOBALS = SCRATCH + 0x3000
PROGRAM = SCRATCH + 0x6000
STREAM = SCRATCH + 0x8000
VOICE = SCRATCH + 0xb000
STACK = SCRATCH + 0xf000
RETURN = SCRATCH + 0x10000
DIRECTORY = SCRATCH + 0x20000
RESOURCE_CACHE = {0x66: 0x2d4, 0x85: 0x2d8, 0x9e: 0x2dc, 0x72: 0x2e0, 0x73: 0x2e4, 0x93: 0x2e8}


def load_image(archive, data):
    frames = alignment.data_blocks(archive)
    blocks = [alignment.aligned_block(frame, i * alignment.BLOCK_SIZE) for i, frame in enumerate(frames, 1)]
    base = int.from_bytes(blocks[0][:4], "big")
    raw = b"".join(block[4:-4] for block in blocks)
    records = board.factory_spans(cpu.Image(raw, base), data["native_loader"]["factory_objects"])
    return cpu.Image(raw, base, ((records[0][0], records[-1][1]),))


def layer_cases(image, provenance, evidence):
    factory = provenance["native_loader"]
    sizes = {int(tag): size for tag, size in factory["initialized_tag_sizes"].items()}
    rows = factory["traversals"]
    records = alignment.primary_records(image.data)
    position = image.base + image.data.index(b"Stereo Grand\0") - 6
    trusted = {(row["program"], row["block"]): row for row in evidence["witnesses"]}
    for number, (raw, row) in enumerate(zip(records.values(), rows, strict=True), 1):
        first = 4 + int.from_bytes(raw[4:6], "big")
        tags, terminator = rom.walk_program_tags(raw, first, sizes)
        if row["record_number"] != number or terminator is None:
            raise ValueError("invalid Primary record in layer case list")
        layer = None
        for offset, tag in tags:
            if tag == 9:
                layer = offset
            if tag == 0x40 and (number, offset) in trusted:
                if layer is None:
                    raise ValueError("layer header does not precede the candidate block")
                record = trusted[number, offset]
                yield dict(record, rom=position, length=len(raw), layer=layer)
        position += len(raw)


def installed_handlers(details):
    slots = {int(tag): address for tag, address in details["boot_tag_pointers"].items()}
    modules = details["native_loader"]["native_registrations"]
    for module in modules:
        for tag, _, address in module["writes"]:
            slots[tag] = address
    return slots


def boot_pointers(image, details):
    startup = cpu.walk(image, details["boot_installations"][0][0])
    incoming = mem.incoming_edges(startup)
    pointers = defaultdict(set)
    for insn in startup.nodes.values():
        if insn.mnemonic != "move.l":
            continue
        src, dst = insn.operands
        if not probe.paths._register(src, machine.A0) or not probe.runtime.relative(dst, machine.A5):
            continue
        predecessors = list(mem.linear_history(startup, insn.address, incoming, limit=1))
        if predecessors and predecessors[0].mnemonic == "lea.l":
            load = predecessors[0]
            pointer = cpu.absolute_operand(load, load.operands[0])
            if probe.paths._register(load.operands[1], machine.A0) and pointer is not None:
                pointers[dst.mem.disp].add(pointer)
    return {offset: next(iter(targets)) for offset, targets in pointers.items() if len(targets) == 1}


def verify_resource_cache(image, routines):
    """Recognize the contiguous type lookup and A5 cache writes at startup."""
    matches = set()
    for routine in routines.values():
        for site, insn in routine.nodes.items():
            if insn.mnemonic != "move.w" or insn.operands[0].type != m.M68K_OP_IMM or insn.operands[0].imm != 0x66:
                continue
            opened = probe.runtime.sequence(routine, site, "move.w movea.l jsr move.l")
            if not opened:
                continue
            _, address, _, _ = opened
            if (address.operands[0].type != m.M68K_OP_IMM
                    or not probe.paths._register(address.operands[1], machine.A4)
                    or image.decode(address.operands[0].imm) is None):
                continue
            seen = {}
            for index in range(len(RESOURCE_CACHE)):
                seq = opened if index == 0 else probe.runtime.sequence(routine, site, "move.w jsr move.l")
                if not seq:
                    break
                push, call, store = seq[0], seq[-2], seq[-1]
                if (push.operands[0].type != m.M68K_OP_IMM
                        or not probe.runtime.indirect(push.operands[1], machine.SP, mem.PRE_DEC)
                        or not probe.runtime.indirect(call.operands[0], machine.A4)
                        or not probe.paths._register(store.operands[0], machine.D0)
                        or not probe.runtime.relative(store.operands[1], machine.A5)):
                    break
                seen[push.operands[0].imm] = store.operands[1].mem.disp
                site = store.address + store.size
            if seen == RESOURCE_CACHE:
                matches.add(address.address)
    if len(matches) != 1:
        raise ValueError("the OS 2.02 resource cache binding is ambiguous")
    return next(iter(matches))


def directory_storage(image, provenance, roots):
    native = provenance["native_loader"]
    regions, _, _ = rom.select_factory_region(image, native["selector"], roots)
    records = defaultdict(lambda: defaultdict(set))
    for region in regions:
        if region["signature_match"]:
            for record in region["records"]:
                records[record.family][record.ident].add(record.address)
    scratch = machine.Replay(image, REGIONS)
    unresolved = {}
    table = image.decode(provenance["directory_initializer"]["store"])
    store = table.operands[1]
    if not probe.runtime.relative(store, machine.A5):
        raise ValueError("directory root does not use a fixed A5 cell")
    scratch.store(GLOBALS + store.mem.disp, 4, DIRECTORY)
    low, high = min(records), max(records)
    scratch.store(DIRECTORY + 8, 2, low)
    scratch.store(DIRECTORY + 10, 2, high - low)
    cursor = DIRECTORY + 12 + 4 * (high - low + 1)
    for family in range(low, high + 1):
        ids = records.get(family)
        scratch.store(DIRECTORY + 12 + 4 * (family - low), 4, cursor if ids else 0)
        if family in RESOURCE_CACHE:
            scratch.store(GLOBALS + RESOURCE_CACHE[family], 4, cursor if ids else 0)
        if not ids:
            continue
        first, last = min(ids), max(ids)
        scratch.store(cursor + 8, 2, first)
        scratch.store(cursor + 10, 2, last - first)
        for ident in range(first, last + 1):
            candidates = ids.get(ident, ())
            cell = cursor + 12 + 4 * (ident - first)
            if len(candidates) <= 1:
                scratch.store(cell, 4, next(iter(candidates), 0))
            else:
                unresolved[cell] = (family, ident, sorted(candidates))
        cursor += 12 + 4 * (last - first + 1)
    return scratch.memory, unresolved


def compile_prefix(image, slots, first_slot, case, evidence, seed):
    binding = evidence["runtime_object_binding"]
    conversion = evidence["conversion"]
    cpu_ = machine.Replay(image, REGIONS, {machine.A3: case["rom"] + case["layer"] + 1,
                                          machine.A2: STREAM, machine.A5: GLOBALS, machine.A6: FRAME, machine.SP: STACK}, seed)
    for address, width, value in (
        (FRAME + 8, 4, PROGRAM), (FRAME - 4, 4, PROGRAM + binding["layer_root_offset"]),
        (FRAME - 10, 2, 0), (FRAME - 12, 1, 0), (PROGRAM + 0x2b, 1, 0),
        (PROGRAM + 0x35, 1, 127), (PROGRAM + 0x36, 1, 0),
        (STACK, 4, RETURN),
    ):
        cpu_.store(address, width, value)
    for tag, address in slots.items():
        cpu_.store(GLOBALS + first_slot + 4 * tag, 4, address)
    cpu_.accesses.clear()
    cpu_.run(slots[9], lambda state, site: state.site == conversion["word_store"] or site == RETURN)
    stores = [a for a in cpu_.accesses if a.kind == "write" and a.site == conversion["word_store"]]
    loads = [a for a in cpu_.accesses if a.kind == "read" and a.site in conversion["input_reads"]]
    expected = [(site, case["rom"] + offset, 1, machine.mask(1))
                for site, offset in zip(conversion["input_reads"], case["inputs"], strict=True)]
    if len(stores) == 1 and [(a.site, a.address, a.width, a.known_bits) for a in loads] != expected:
        raise machine.ReplayStop("compiled input origin mismatch", stores[0].site)
    if (len(stores) != 1 or stores[0].width != 2 or stores[0].known_bits != machine.mask(2)
            or mem.signed(stores[0].value, 16) != case["signed_word"]
            or cpu_.load(stores[0].address - 4, 4) != conversion["callback"]
            or cpu_.load(PROGRAM + binding["layer_root_offset"], 4) != STREAM):
        raise machine.ReplayStop("compiled word or layer root lost provenance", cpu_.site)
    return cpu_, stores[0]


def layer_skip_site(image, evidence):
    routine = cpu.walk(image, evidence["runtime_object_binding"]["layer_entry"])
    matches = set()
    for site in routine.nodes:
        instructions = probe.runtime.sequence(routine, site, "movea.l clr.b movea.l jmp")
        if not instructions:
            continue
        restore, flags, fetch, jump = instructions
        if (probe.runtime.relative(restore.operands[0], machine.A6, -12)
                and probe.paths._register(restore.operands[1], machine.A3)
                and probe.runtime.relative(flags.operands[0], machine.A6)
                and probe.post_increment(fetch.operands[0], machine.A3)
                and probe.paths._register(fetch.operands[1], machine.A0)
                and probe.runtime.indirect(jump.operands[0], machine.A0)):
            matches.add(site)
    if len(matches) != 1:
        raise ValueError("ambiguous layer rejection continuation")
    return next(iter(matches))


def note_replay(image, compiled, evidence, note, velocity, pointers, skip_site, layer_mask=0, patch_cells=()):
    binding = evidence["runtime_object_binding"]
    callback = evidence["callback"]
    state = compiled.fork(registers={machine.A5: GLOBALS, machine.SP: STACK})
    for offset, target in pointers.items():
        state.store(GLOBALS + offset, 4, target)
    for address, width, value in ((STACK, 4, RETURN), (STACK + 4, 4, PROGRAM),
                                  (STACK + 8, 2, note << 8), (STACK + 10, 2, velocity), (STACK + 12, 4, 0),
                                  (PROGRAM + 0x56, 4, layer_mask), (GLOBALS + 0x2fa, 2, 2)):
        state.store(address, width, value)
    # Chosen Note On environment: channel zero and neutral (resolved) controller outputs.
    for offset in (0x20, 0x21, 0x2a, 0x34, 0x44):
        state.store(PROGRAM + offset, 1, 0)
    for offset in range(0x74, 0x11a + 2, 2):
        state.store(PROGRAM + offset, 2, 0)
    for offset in (0x64, 0x66, 0x6a, 0x6e, 0x11e, 0x120, 0x12a, 0x12e, 0x156, 0x176):
        state.store(PROGRAM + offset, 2, 0)
    for index in (0, 1):
        voice = VOICE + index * 0x36a
        for address, width, value in ((GLOBALS + 0x39a + 4 * index, 4, voice),
                                      (GLOBALS + 0x49a + 2 * index, 2, 0), (voice + 0x14, 1, 0xff),
                                      (voice + 0x1a, 1, index << 4), (voice + 0x34, 4, pointers[-0x580]),
                                      (voice + 0x12, 2, 0), (voice + 0x4c, 1, 0)):
            state.store(address, width, value)
        for offset in (0xfc, 0x112, 0x122, 0x13c, 0x14c, 0x162, 0x172, 0x1ec):
            state.store(voice + offset, 2, 0)
    for address, value in patch_cells:
        state.store(address, 4, value)
    state.accesses.clear()
    use = callback["word_read"] + image.decode(callback["word_read"]).size
    try:
        end = state.run(binding["runtime_reader"], lambda run, site: run.site == use or site in {RETURN, skip_site})
        if end == skip_site:
            raise machine.ReplayStop("layer rejected", end)
    except machine.ReplayStop as exc:
        exc.accesses = tuple(state.accesses)
        exc.transfers = tuple(state.transfers)
        raise
    return state, [a for a in state.accesses if a.kind == "read" and a.site == callback["word_read"]]


def compile_dsp_tail(image, compiled, case, evidence):
    state = compiled.fork(resume=True)
    instruction = image.decode(evidence["conversion"]["word_store"])
    state.run(instruction.address + instruction.size, lambda run, site: site == RETURN)
    expected_calls = {evidence["layer_calls"][tag]["call"] for tag in board.DSP_TAGS}
    if not expected_calls.issubset({site for site, _, _ in state.transfers}):
        raise machine.ReplayStop("layer tail didn't reach all three DSP tag calls", state.site)
    dsp = case["rom"] + case["block"] + 32
    end = dsp + 48
    reads = [a for a in state.accesses if a.kind == "read" and a.address < end and dsp < a.address + a.width]
    expected = {(dsp + 16 * i, 1) for i in range(3)}
    return state, reads, {(a.address, a.width) for a in reads} == expected


def numeric_word_match(state, reads, store, evidence):
    if (len(reads) != 1 or reads[0].kind != "read" or store.kind != "write" or store.width != 2
            or (reads[0].address, reads[0].width, reads[0].value) != (store.address, 2, store.value)
            or reads[0].known_bits != machine.mask(2) or store.known_bits != machine.mask(2)):
        return False
    try:
        result = state.read_register(machine.A0)
    except machine.ReplayStop:
        return False
    expected = mem.signed(store.value, 16) + evidence["callback"]["signed_offset"]
    return result == expected & machine.mask(4)


def word_consumed(state, reads, store, evidence):
    return (numeric_word_match(state, reads, store, evidence)
            and len(reads[0].last_writers) == 2
            and all(event is store for event in reads[0].last_writers))


def root_perturbation_observed(accesses, transfers, evidence, root_cell, shifted):
    binding = evidence["runtime_object_binding"]
    if not any(a.kind == "read" and (a.site, a.address, a.width, a.value, a.known_bits)
               == (binding["runtime_root_load"], root_cell, 4, shifted, machine.mask(4)) for a in accesses):
        return None
    for access in accesses:
        if (access.kind == "read" and (access.site, access.address, access.width, access.known_bits)
                == (binding["runtime_stream_fetch"], shifted, 4, machine.mask(4))
                and (binding["runtime_dispatch"], "jsr", access.value) in transfers):
            return access.value
    return None


def note_control_outcome(label, exc, run, reads, store, evidence, root_cell, skip):
    if exc is None and word_consumed(run, reads, store, evidence):
        return "failed"
    if label == "rejected_layer":
        return "rejected" if exc and (exc.reason, exc.site) == ("layer rejected", skip) else "inconclusive"
    accesses, transfers = (exc.accesses, exc.transfers) if exc else (run.accesses, run.transfers)
    if label == "shifted_root":
        target = root_perturbation_observed(accesses, transfers, evidence, root_cell, STREAM + 2)
        if target is not None and ((exc and (exc.reason, exc.site)
                                   == ("unresolved transfer or unsupported decode", target))
                                  or (exc is None and reads)):
            return "rejected"
    elif (exc and (exc.reason, exc.site) == ("unresolved transfer or unsupported decode", RETURN + 2)
          and any(a.kind == "read" and (a.address, a.width, a.value, a.known_bits)
                  == (store.address - 4, 4, RETURN + 2, machine.mask(4)) for a in accesses)
          and any(target == RETURN + 2 for _, _, target in transfers)):
        return "rejected"
    return "inconclusive"


def dsp_comparisons(image, starts, slots):
    starts = starts.copy()
    for handler in sorted(set(slots.values())):
        starts.update(cpu.walk(image, handler).nodes)
    found = []
    for insn in starts.values():
        if insn.mnemonic != "cmpi.b" or insn.operands[0].imm not in board.DSP_TAGS:
            continue
        cursor = insn.operands[1]
        if cursor.address_mode in {mem.POST_INC, mem.REG_INDIRECT} and cursor.reg == machine.A3:
            found.append(insn.address)
    return sorted(found)


def continuation_variants(image, evidence):
    """Check the two adjusted callbacks and how they consume the next pointer."""
    entry = evidence["continuation"]
    callback = evidence["conversion"]["callback"]
    variants = []
    for adjustment in (-8, -4):
        stub = image.decode(entry + adjustment)
        receiver = image.decode(callback + adjustment)
        if (stub is None or receiver is None or cpu.operation(stub) != "jmp" or cpu.operation(receiver) != "jmp"
                or cpu.branch_target(stub) is None or cpu.branch_target(receiver) is None):
            raise ValueError("adjusted layer invocation has no rooted entry")
        body = probe.walk_prefix(image, cpu.branch_target(stub), "addq.l movea.l jmp")
        advance, fetch, transfer = body
        if (advance.operands[0].type != m.M68K_OP_IMM or advance.operands[0].imm != 8
                or not probe.paths._register(advance.operands[1], machine.A2)
                or not probe.post_increment(fetch.operands[0], machine.A3)
                or not probe.paths._register(fetch.operands[1], machine.A0)
                or not probe.runtime.relative(transfer.operands[0], machine.A0, adjustment)):
            raise ValueError("adjusted layer continuation changes the projected cursor")
        variants.append(dict(adjustment=adjustment, stream_bytes=4, next_jump=transfer.address,
                             receiver=cpu.branch_target(receiver)))
    return variants


def investigate(archive, provenance_bytes, memory_bytes):
    provenance = board.verify_provenance(provenance_bytes)["details"]
    memory = probe.verify_memory_map(memory_bytes)
    _, evidence = probe.investigate(archive, provenance_bytes, memory_bytes)
    image = load_image(archive, provenance)
    first_slot = memory["slot_table"][0] - memory["startup"]["a5"]
    slots = installed_handlers(provenance)
    pointers = boot_pointers(image, provenance)
    variants = continuation_variants(image, evidence)
    _, routines, starts, _, _, _ = audit.recover(image)
    resource_cache_site = verify_resource_cache(image, routines)
    skip = layer_skip_site(image, evidence)
    cases = list(layer_cases(image, provenance, evidence))
    seed, unresolved = directory_storage(image, provenance, sorted({case["rom"] for case in cases}))
    checks, replayed = [], []
    compiled_counts, runtime_counts, dsp_counts = Counter(), Counter(), Counter()
    witnesses = []
    for case in cases:
        row = {"case": case}
        try:
            compiled, store = compile_prefix(image, slots, first_slot, case, evidence, seed)
        except machine.ReplayStop as exc:
            ambiguous = unresolved.get(exc.target) if exc.reason == "uninitialized scratch read" else None
            reason = "competing ROM directory records" if ambiguous is not None else exc.reason
            compiled_counts[reason] += 1
            row["compile_stop"] = dict(reason=reason, site=exc.site, target=exc.target, record_alternatives=ambiguous)
        else:
            compiled_counts["accepted"] += 1
            row["store"] = store.detail()
            row["compile_transfers"] = compiled.transfers
            try:
                _, dsp_reads, only_tags = compile_dsp_tail(image, compiled, case, evidence)
            except machine.ReplayStop as exc:
                dsp_counts[exc.reason] += 1
                row["dsp_stop"] = dict(reason=exc.reason, site=exc.site, target=exc.target)
            else:
                dsp_counts["only tag reads" if only_tags else "other reads"] += 1
                row["dsp_reads"] = [a.detail() for a in dsp_reads]
            try:
                note = (compiled.load(PROGRAM + 0x35, 1) + compiled.load(PROGRAM + 0x36, 1)) // 2
                note_, reads = note_replay(image, compiled, evidence, note, 0x4000, pointers, skip)
            except machine.ReplayStop as exc:
                runtime_counts[exc.reason] += 1
                row["runtime_stop"] = dict(reason=exc.reason, site=exc.site, target=exc.target)
            else:
                row["runtime_transfers"] = note_.transfers
                row["reads"] = [a.detail() for a in reads]
                dsp = case["rom"] + case["block"] + 32
                row["runtime_original_dsp_reads"] = sum(a.kind == "read" and a.address < dsp + 48 and dsp < a.address + a.width
                                                        for a in note_.accesses)
                row["numeric_word_match"] = numeric_word_match(note_, reads, store, evidence)
                row["word_consumed"] = word_consumed(note_, reads, store, evidence)
                reason = ("accepted" if row["word_consumed"] else "lost word provenance" if row["numeric_word_match"]
                          else "unbound read")
                runtime_counts[reason] += 1
                if row["word_consumed"]:
                    row["word_in_use"] = note_.registers[machine.A0]
                    if (case["partition"] != "holdout" and len(replayed) < 2
                            and not any(q[0]["length"] == case["length"] for q in replayed)):
                        replayed.append((case, compiled, store, note))
                    elif case["partition"] == "holdout" and len(replayed) == 2 and not any(q[0]["partition"] == "holdout" for q in replayed):
                        replayed.append((case, compiled, store, note))
        witnesses.append(row)
    for case, compiled, store, note in replayed:
        shifted = dict(case, inputs=[offset + 1 for offset in case["inputs"]])
        try:
            compile_prefix(image, slots, first_slot, shifted, evidence, seed)
        except machine.ReplayStop as exc:
            status = ("rejected" if (exc.reason, exc.site)
                      == ("compiled input origin mismatch", evidence["conversion"]["word_store"]) else "inconclusive")
            checks.append(dict(program=case["program"], control="shifted_input", status=status,
                               reason=exc.reason, site=exc.site))
        else:
            checks.append(dict(program=case["program"], control="shifted_input", status="failed"))
        root_cell = PROGRAM + evidence["runtime_object_binding"]["layer_root_offset"]
        for label, layer_mask, overrides in (
            ("shifted_root", 0, ((root_cell, STREAM + 2),)),
            ("rejected_layer", 1, ()),
            ("unresolved_callback", 0, ((store.address - 4, RETURN + 2),)),
        ):
            try:
                run, reads = note_replay(image, compiled, evidence, note, 0x4000, pointers, skip, layer_mask, overrides)
            except machine.ReplayStop as exc:
                status = note_control_outcome(label, exc, None, (), store, evidence, root_cell, skip)
                checks.append(dict(program=case["program"], control=label, status=status,
                                   reason=exc.reason, site=exc.site, target=exc.target))
            else:
                status = note_control_outcome(label, None, run, reads, store, evidence, root_cell, skip)
                checks.append(dict(program=case["program"], control=label, status=status))
    accepted = [row for row in witnesses if row.get("word_consumed")]
    explicit = dsp_comparisons(image, starts, slots)
    known = {evidence["layer_calls"][tag]["compare"] for tag in board.DSP_TAGS}
    summary = dict(os_version="2.02", visibility="aggregate", layers=len(witnesses),
                   compile_paths=dict(compiled_counts), runtime_paths=dict(runtime_counts), dsp_tail_paths=dict(dsp_counts),
                   anchored_word_reads_by_partition=dict(Counter(row["case"]["partition"] for row in accepted)),
                   anchored_distinct_programs=len({row["case"]["program"] for row in accepted}),
                   anchored_distinct_program_lengths=len({row["case"]["length"] for row in accepted}),
                   verified_resource_cache_bindings=len(RESOURCE_CACHE),
                   verified_adjusted_continuations=len(variants),
                   explicit_dsp_tag_comparisons=len(explicit), additional_dsp_cursor_comparisons=len(set(explicit) - known),
                   original_dsp_reads_before_anchored_word=sum(row["runtime_original_dsp_reads"] for row in accepted),
                   control_witnesses=dict(expected=3, selected=len(replayed),
                                          selected_holdout=sum(case["partition"] == "holdout" for case, *_ in replayed),
                                          distinct_discovery_lengths=len({case["length"] for case, *_ in replayed
                                                                         if case["partition"] != "holdout"})),
                   control_outcomes=dict(Counter(row["status"] for row in checks)),
                   tested_controls=len(checks), rejected_controls=sum(row["status"] == "rejected" for row in checks),
                   verified_filter_coarse_reads=0)
    return summary, dict(summary=summary, witnesses=witnesses, controls=checks, layer_skip_site=skip,
                         dsp_comparisons=explicit, resource_cache_site=resource_cache_site,
                         adjusted_continuations=variants)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("provenance", type=Path)
    parser.add_argument("memory_map", type=Path)
    parser.add_argument("--local-output", type=Path)
    args = parser.parse_args()
    inputs = (args.archive, args.provenance, args.memory_map)
    try:
        if args.local_output:
            new_output(args.local_output, private=True, inputs=inputs)
        summary, detail = investigate(args.archive, args.provenance.read_bytes(), args.memory_map.read_bytes())
        if args.local_output:
            write_json(args.local_output, detail, private=True, inputs=inputs)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
