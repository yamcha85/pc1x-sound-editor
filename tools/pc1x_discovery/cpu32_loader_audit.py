"""Trace the diagnostic poll and the object directory that its callers use."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from capstone import m68k as m

from . import cpu32_arguments as args
from . import cpu32_loader_model as model
from . import cpu32_memory as mem
from . import cpu32_parameter_audit as audit
from . import cpu32_tag_frontier as tags
from . import cpu32_trace as cpu
from . import factory_miner as miner

VERSION = "pc1x-cpu32-loader-audit/1"


def _global_slot(operand):
    if operand.address_mode == mem.REG_DISP and operand.mem.base_reg == args.GLOBAL:
        return operand.mem.disp
    return None


def _single(items, label):
    items = list(items)
    if len(items) != 1:
        raise ValueError(f"ambiguous {label}: {len(items)} candidates")
    return items[0]


def _bit_operand(insn):
    if insn.operands[0].type == m.M68K_OP_IMM and insn.operands[1].type == m.M68K_OP_REG:
        return insn.operands[0].imm, insn.operands[1].reg
    return None


def diagnostic_poll(image, routine, routines, references):
    """Corroborate the diagnostic by its call, bit test, loop, and control store."""
    calls = {target for target in routine.transfers.values() if target in routines}
    tests, controls = [], []
    for target in calls:
        body = routines[target]
        first = body.nodes[target]
        if first.mnemonic == "move.w" and first.operands[1].type == m.M68K_OP_REG:
            address = cpu.absolute_operand(first, first.operands[0])
            if address is not None and image.read(address, 2) is None:
                for insn in body.nodes.values():
                    if cpu.operation(insn) == "btst" and (bit := _bit_operand(insn)) and bit[1] == first.operands[1].reg:
                        tests.append((target, address, bit[0]))
        if first.mnemonic != "movea.l" or first.operands[0].type != m.M68K_OP_IMM:
            continue
        address, reg = first.operands[0].imm, first.operands[1].reg
        clear = {_bit_operand(i) for i in body.nodes.values() if cpu.operation(i) == "bclr"}
        set_ = {_bit_operand(i) for i in body.nodes.values() if cpu.operation(i) == "bset"}
        for pair in clear & set_:
            if pair is None:
                continue
            bit, data = pair
            reads = [i for i in body.nodes.values() if i.mnemonic == "move.w"
                     and i.operands[0].address_mode == mem.REG_INDIRECT and i.operands[0].reg == reg
                     and i.operands[1].type == m.M68K_OP_REG and i.operands[1].reg == data]
            writes = [i for i in body.nodes.values() if i.mnemonic == "move.w"
                      and i.operands[0].type == m.M68K_OP_REG and i.operands[0].reg == data
                      and i.operands[1].address_mode == mem.REG_INDIRECT and i.operands[1].reg == reg]
            if reads and writes:
                controls.append((target, address, bit))
    test, control = _single(((a, b) for a in tests for b in controls if a[1] == b[1]), "shared status/control word")
    poll_site = _single((site for site, target in routine.transfers.items() if target == test[0]), "status call")
    loop = _single((i for i in routine.nodes.values() if cpu.operation(i) == "blt"
                    and cpu.branch_target(i) == poll_site), "poll backedge")
    incoming = mem.incoming_edges(routine)
    compare, = incoming[loop.address]
    cmp_ = routine.nodes[compare]
    if cmp_.mnemonic != "cmpi.w" or cmp_.operands[0].type != m.M68K_OP_IMM:
        raise ValueError("expected word counter comparison")
    bound, counter = cmp_.operands
    increment, = incoming[compare]
    add = routine.nodes[increment]
    if (add.mnemonic != "addq.w" or add.operands[0].imm != 1 or add.operands[1].reg != counter.reg):
        raise ValueError("expected unit counter increment")
    after = routine.nodes.get(loop.address + loop.size)
    abort = routine.nodes.get(after.address + after.size) if after else None
    if (after is None or after.mnemonic != "cmpi.w" or after.operands[0].imm != bound.imm
            or after.operands[1].reg != counter.reg or abort is None or cpu.operation(abort) != "bne"
            or not any(row["site"] == abort.address + abort.size for row in references)):
        raise ValueError("diagnostic does not follow the exhausted counter branch")
    return dict(status_bit=test[2], control_bit=control[2], counter_limit=bound.imm,
                status_address=test[1], status_helper=test[0], control_helper=control[0],
                poll_site=poll_site, backedge=loop.address)


def _directory_shape(routine):
    first = routine.nodes[routine.entry]
    slot = _global_slot(first.operands[0]) if first.mnemonic == "movea.l" else None
    if slot is None or first.operands[1].reg != m.M68K_REG_A0:
        return None
    increments = [i.operands[0].imm for i in routine.nodes.values() if i.mnemonic == "addq.l"
                  and i.operands[1].reg == m.M68K_REG_A0]
    post_increment = [i for i in routine.nodes.values() if i.mnemonic in {"sub.w", "cmp.w"}
                      and i.operands[0].address_mode == mem.POST_INC
                      and i.operands[0].reg == m.M68K_REG_A0]
    # Independently check the source EA bits. Mode 3 is (An)+.
    if any(int.from_bytes(i.bytes[:2], "big") & 0x3f != 0x18 for i in post_increment):
        return None
    indexed = [i for i in routine.nodes.values() if i.mnemonic == "move.l"
               and i.operands[0].address_mode in model.INDEXED
               and i.operands[0].mem.base_reg == m.M68K_REG_A0 and i.operands[0].mem.scale == 4]
    if len(increments) == len(indexed) == 2 and len(set(increments)) == 1 and len(post_increment) == 4:
        return slot, increments[0]
    return None


def _payload_shape(routine):
    first = routine.nodes[routine.entry]
    if first.mnemonic != "movea.l":
        return None
    origin, target = first.operands
    if origin.address_mode != mem.REG_DISP or origin.mem.base_reg != args.SP or origin.mem.disp != 4:
        return None
    adjust = {i.operands[0].mem.disp for i in routine.nodes.values() if i.mnemonic == "lea.l"
              and i.operands[0].address_mode == mem.REG_DISP and i.operands[0].mem.base_reg == target.reg}
    words = {i.operands[0].mem.disp for i in routine.nodes.values() if i.mnemonic == "move.w"
             and i.operands[0].address_mode == mem.REG_DISP and i.operands[0].mem.base_reg == target.reg}
    if len(adjust & words) == 1 and any(i.mnemonic == "add.l" for i in routine.nodes.values()):
        return next(iter(adjust & words))
    return None


def _direct_calls(routines, entry):
    return {(routine.entry, site) for routine in routines.values() for site, target in routine.transfers.items()
            if target == entry and cpu.operation(routine.nodes[site]) in cpu.CALLS}


def _literal_words(image, routine, site, count):
    try:
        result = args.caller_arguments(image, routine, site, count)
    except args.UnsupportedPath:
        return ()
    if all(isinstance(word, args.Word) and word.source.space == "literal" for word in result):
        return tuple(word.value for word in result)
    return ()


def directory_initializer(image, routines, starts, slot, prefix):
    site = _single((site for site, insn in starts.items() if insn.mnemonic == "move.l"
                    and _global_slot(insn.operands[1]) == slot), "directory root write")
    owner = _single((r for r in routines.values() if site in r.nodes), "directory root writing routine")
    incoming = mem.incoming_edges(owner)
    history = list(mem.linear_history(owner, site, incoming, limit=10))
    if not history or history[-1].mnemonic != "movea.l":
        raise ValueError("root store lacks an allocation result")
    source, destination = history[-1].operands
    if (source.reg != args.RETURN or owner.nodes[site].operands[0].reg != destination.reg):
        raise ValueError("root pointer provenance differs from the allocator result")
    preceding = _single(incoming[history[0].address], "allocator call before root write")
    callee = owner.transfers.get(preceding)
    words = _literal_words(image, owner, preceding, 3)
    if callee not in routines or len(words) != 3:
        raise ValueError("missing directory range at initialization")
    constructor = routines[callee]
    writes = {i.operands[1].mem.disp for i in constructor.nodes.values() if i.mnemonic == "move.w"
              and i.operands[1].address_mode == mem.REG_DISP and i.operands[1].mem.base_reg == m.M68K_REG_A4}
    if not {prefix, prefix + 2}.issubset(writes) or not any(cpu.operation(i) == "lsl" for i in constructor.nodes.values()):
        raise ValueError("allocator did not corroborate the lookup layout")
    return dict(writer=owner.entry, store=site, call=preceding, allocator=callee, root_bounds=list(words[1:]),
                writes_both_bound_words=True, direct_root_write_sites=1)


def compare_factory_geometry(image, dataset, records, start, raw_tag_bounds, adjustment):
    matches = Counter()
    trials = Counter()
    outside_root = 0
    cursor = start
    for item, raw in zip(dataset["records"], records, strict=True):
        family = raw[0]
        outside_root += not raw_tag_bounds[0] <= family <= raw_tag_bounds[1]
        if item["windows"]:
            label = item["partition"]
            trials[label] += 1
            focus = item["windows"][0]["descriptor_offset"]
            word = image.read(cursor + adjustment, 2)
            if word is not None and adjustment + int.from_bytes(word, "big") == focus:
                matches[label] += 1
        cursor += len(raw)
    return dict(records_outside_direct_tag_range=outside_root,
                first_descriptor_trials=dict(sorted(trials.items())),
                first_descriptor_predictions={label: matches[label] for label in sorted(trials)})


def _header_readers(routines, initializer):
    recognized = {}
    for entry in set(routines[initializer].transfers.values()) & routines.keys():
        routine = routines[entry]
        first = routine.nodes[entry]
        if (first.mnemonic != "movea.l" or first.operands[0].address_mode != mem.REG_DISP
                or first.operands[0].mem.base_reg != args.SP or first.operands[0].mem.disp != 4):
            continue
        operations = {insn.mnemonic for insn in routine.nodes.values()}
        for label, shape in (
            ("type", {"cmpi.b", "asr.w", "addi.w"}), ("id", {"cmpi.b", "andi.w", "lsl.w"}),
            ("length", {"cmpi.b", "bclr.b", "addq.w"}),
        ):
            if shape.issubset(operations):
                recognized.setdefault(label, []).append(entry)
    if set(recognized) != {"type", "id", "length"}:
        raise ValueError("incomplete object header readers")
    return {label: _single(entries, f"object {label} reader") for label, entries in recognized.items()}


def _read_object(image, routine, pointer):
    word = args.Word(args.Address("record_pointer", 0), 4, pointer)
    return model.execute(image, routine, {4: word}, {}, {})


def factory_header_replay(image, routines, dataset, primary, neighbor_sizes, readers, offset_helper):
    """Use actual decoded firmware routines on the independently length-bounded corpus."""
    methods = {name: routines[entry] for name, entry in {**readers, "payload": offset_helper}.items()}
    cursor = primary[0]
    expected_type = _read_object(image, methods["type"], cursor)
    details = []
    by_partition = Counter()
    tests = Counter()
    for bank, number in enumerate((len(dataset["records"]), *neighbor_sizes)):
        for index in range(1, number + 1):
            bounded = image.read(cursor + 2, 2)
            size = int.from_bytes(bounded, "big")
            raw = image.read(cursor, size)
            name_end = raw.index(b"\0", 6) + 1
            partition = dataset["records"][index - 1]["partition"] if bank == 0 else "adjacent_banks"
            actual = {name: _read_object(image, method, cursor) for name, method in methods.items()}
            expected = dict(type=expected_type, id=(bank << 8) + index, length=size,
                            payload=cursor + ((name_end + 1) & ~1))
            checks = {name: got == expected[name] for name, got in actual.items()}
            tests[partition] += 1
            by_partition[partition] += all(checks.values())
            details.append(dict(record=cursor, partition=partition, expected=expected, decoded=actual, checks=checks))
            cursor += size
        if bank == 0 and cursor != primary[1]:
            raise ValueError("metadata replay did not reproduce Primary extent")
    counts = dict(normalized_common_type=expected_type, records_by_partition=dict(sorted(tests.items())),
                  full_agreement_by_partition={label: by_partition[label] for label in sorted(tests)},
                  type_matches=sum(row["checks"]["type"] for row in details),
                  id_matches=sum(row["checks"]["id"] for row in details),
                  length_matches=sum(row["checks"]["length"] for row in details),
                  name_aligned_payload_matches=sum(row["checks"]["payload"] for row in details))
    return counts, details


def _forward_to_reader(image, routine, lookup_site, reader, record):
    frame = model.Frame(image, {}, {}, {})
    frame.regs[args.RETURN] = args.Word(args.Address("returned_object", 0), 4, record)
    site = lookup_site + routine.nodes[lookup_site].size
    try:
        for _ in range(26):
            insn = routine.nodes.get(site)
            if insn is None:
                return None
            operation = cpu.operation(insn)
            if operation in cpu.CALLS:
                if routine.transfers.get(site) == reader and model.number(frame.stack(0, 4)) == record:
                    return site
                return None
            if operation.startswith("b") and any(o.type == m.M68K_OP_BR_DISP for o in insn.operands):
                site = cpu.branch_target(insn) if frame.take(operation) else site + insn.size
            else:
                frame.step(insn)
                site += insn.size
    except args.UnsupportedPath:
        return None
    return None


def program_lookup_callers(image, routines, lookup_sites, reader, program_type, cases):
    typed, forwards = [], []
    for owner, site in sorted(lookup_sites):
        if _literal_words(image, routines[owner], site, 1) != (program_type,):
            continue
        typed.append((owner, site))
        outcomes = {_forward_to_reader(image, routines[owner], site, reader, record) for record in cases}
        if len(outcomes) == 1 and None not in outcomes:
            forwards.append(dict(routine=owner, lookup_site=site, reader_site=outcomes.pop()))
    return typed, forwards


def loader_audit(archive, captures):
    base, data, records, _atlas, _summary, dataset, hashes = audit.load_sources(archive, captures)
    primary, factory, roots, descriptors, neighbors = audit.program_bank(data, base, records, dataset)
    image = cpu.Image(data, base, (factory,))
    _, routines, starts, _, _, _ = audit.recover(image)
    roles, evidence = audit.diagnostic_strings(image, starts, routines)
    entry = _single(roles["algorithm_diagnostic"], "algorithm diagnostic routine")
    poll = diagnostic_poll(image, routines[entry], routines, evidence["algorithm_diagnostic"])
    parents = _direct_calls(routines, entry)
    sibling_calls = {target for parent, _ in parents for target in routines[parent].transfers.values()
                     if target in routines and target != entry}
    directory, layout = _single(((target, layout) for target in sibling_calls
                                 if (layout := _directory_shape(routines[target])) is not None), "two-level lookup")
    offset_helper, adjustment = _single(((target, adjustment) for target in sibling_calls
                                         if (adjustment := _payload_shape(routines[target])) is not None),
                                        "relative word reader")
    slot, prefix = layout
    creator = directory_initializer(image, routines, starts, slot, prefix)
    header_readers = _header_readers(routines, creator["writer"])
    directory_check = model.directory_probe(image, routines[directory], slot, prefix)
    relative_check = model.payload_probe(image, routines[offset_helper], adjustment)
    if (directory_check["cases"] != directory_check["successful"]
            or relative_check["cases"] != relative_check["successful"]):
        raise ValueError("decoded code did not reproduce the proposed object layout")
    dir_sites = _direct_calls(routines, directory)
    offset_sites = _direct_calls(routines, offset_helper)
    parent_entries = {parent for parent, _ in parents}
    parent_words = [(parent, site, words) for parent, site in sorted(dir_sites)
                    if parent in parent_entries and (words := _literal_words(image, routines[parent], site, 2))]
    geometry = compare_factory_geometry(image, dataset, records.values(), primary[0], creator["root_bounds"], adjustment)
    readbacks, factory_paths = factory_header_replay(image, routines, dataset, primary, neighbors,
                                                   header_readers, offset_helper)
    held_record = next(row["record"] for row in factory_paths if row["partition"] == "holdout")
    other_record = next(row["record"] for row in factory_paths if row["partition"] == "discovery"
                        and row["expected"]["length"] != factory_paths[0]["expected"]["length"])
    forwarding_cases = (roots[0], other_record, held_record)
    program_sites, forwarding = program_lookup_callers(image, routines, dir_sites, offset_helper,
                                                        readbacks["normalized_common_type"], forwarding_cases)
    payloads = {row["record"]: row["decoded"]["payload"] for row in factory_paths if row["partition"] != "adjacent_banks"}
    wrapper_calls = set().union(*(_direct_calls(routines, row["routine"]) for row in forwarding))
    scanners = tags.scanners_near_calls(routines, wrapper_calls)
    frontier, frontier_details = tags.inspect(image, starts, routines, scanners, list(payloads.values()))
    feed_sites = []
    for owner, site in sorted(wrapper_calls):
        for scanner in scanners:
            outcomes = {_forward_to_reader(image, routines[owner], site, scanner["scanner"], payloads[record])
                        for record in forwarding_cases}
            if len(outcomes) == 1 and None not in outcomes:
                feed_sites.append(dict(routine=owner, call=site, scanner_call=outcomes.pop()))
    public = dict(
        schema_version=VERSION, visibility="aggregate", os_version=audit.OS, source_sha256=hashes,
        source_inventory=dict(primary_records=len(records), descriptor_windows=len(descriptors)),
        algorithm_diagnostic=dict(status_bit=poll["status_bit"], control_bit=poll["control_bit"],
                                  counter_limit=poll["counter_limit"], direct_call_sites=len(parents),
                                  common_external_status_control_word=True),
        runtime_object_lookup=dict(
            root_range=creator["root_bounds"], levels=2, entry_width_bytes=4, root_write_sites=1,
            directory_caller_sites=len(dir_sites), relative_reader_caller_sites=len(offset_sites),
            typed_calls_in_diagnostic_callers=len(parent_words),
            bounds_and_empty_entries=directory_check, relative_word_projection=relative_check,
        ),
        factory_header_replay=readbacks,
        program_callers=dict(lookup_sites_with_literal_program_type=len(program_sites),
                             lookup_returns_forwarded_to_payload_reader=len(forwarding),
                             record_pointer_models=len(forwarding_cases), payload_returns_forwarded_to_scanner=len(feed_sites)),
        tag_dispatch_frontier=frontier,
        factory_layout_controls=geometry, verified_filter_coarse_conversions=0, writable_fields=0,
    )
    detail = dict(schema_version=VERSION, visibility="local_only", summary=public, diagnostic=poll,
                  diagnostic_direct_callers=sorted(parents), directory_entry=directory, root_slot=slot,
                  header_prefix=prefix, initializer=creator, relative_reader_entry=offset_helper,
                  relative_word_displacement=adjustment, typed_diagnostic_caller_arguments=parent_words,
                  header_readers=header_readers, decoded_factory_metadata=factory_paths,
                  program_type_lookup_sites=program_sites, program_payload_forwarding_sites=forwarding,
                  forwarding_record_cases=list(forwarding_cases),
                  payload_scanner_feeds=feed_sites, tag_dispatch_frontier=frontier_details,
                  directory_caller_sites=sorted(dir_sites), relative_reader_caller_sites=sorted(offset_sites))
    return public, detail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for source in ("archive", "solar", "piano"):
        parser.add_argument(source, type=Path)
    parser.add_argument("--local-output", type=Path, help="new evidence file outside Git")
    command = parser.parse_args()
    try:
        output = miner.local_destination(command.local_output) if command.local_output else None
        summary, detail = loader_audit(command.archive, (command.solar.read_bytes(), command.piano.read_bytes()))
        if output:
            with output.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(detail, stream, indent=2)
                stream.write("\n")
        print(json.dumps(summary, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
