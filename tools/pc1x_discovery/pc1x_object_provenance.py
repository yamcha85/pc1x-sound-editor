"""Audit the OS 2.02 link from a Program record to its scoped CPU32 consumer."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from capstone import m68k as m

from . import cpu32_arguments as args
from . import cpu32_followup as followup
from . import cpu32_loader_audit as loader
from . import cpu32_memory as mem
from . import cpu32_objects as objects
from . import cpu32_parameter_audit as audit
from . import cpu32_provenance as prov
from . import cpu32_trace as cpu
from . import factory_miner as miner
from . import pc1x_provenance_paths as paths
from . import pc1x_rom_loader as rom

VERSION = "pc1x-object-provenance/1"
OS = "2.02"


def predict_descriptors(record, payload, signature, prefix_size, descriptor_size, version):
    if version != OS or not 0 <= payload < len(record) or prefix_size <= len(signature) or descriptor_size < 1:
        raise ValueError("unverified layout identity or geometry")
    limit = len(record) - descriptor_size - prefix_size
    return [index + prefix_size for index in range(payload, limit + 1, 4) if record.startswith(signature, index)]


def layout_match(expected, actual):
    return (actual["version"] == expected["version"] and actual["record_number"] == expected["record_number"]
            and actual["positions"] == expected["positions"])


def layout_audit(records, dataset, lengths):
    prefix, dsp = lengths[0x40], sum(lengths[tag] for tag in (0x50, 0x51, 0x52))
    samples = [
        (raw, 4 + int.from_bytes(raw[4:6], "big"), row, [window["descriptor_offset"] for window in row["windows"]])
        for raw, row in zip(records, dataset["records"], strict=True)
    ]
    signatures = {raw[offset - prefix:offset - prefix + 2] for raw, _, row, offsets in samples
                  if row["partition"] == "anchor" for offset in offsets}
    if len(signatures) != 1:
        raise ValueError("two independent reference programs disagree on the non-DSP block signature")
    signature, = signatures
    if len(signature) != 2 or signature[0] != 0x40:
        raise ValueError("non-DSP block does not match the independently decoded size routine")
    counts = defaultdict(Counter)
    controls = Counter()
    results = []
    for raw, payload, row, offsets in samples:
        actual = predict_descriptors(raw, payload, signature, prefix, dsp, OS)
        expected = dict(version=OS, record_number=row["number"], positions=offsets)
        prediction = dict(expected, positions=actual)
        c = counts[row["partition"]]
        c.update(records=1, expected_windows=len(offsets), matched_windows=len(set(actual) & set(offsets)),
                 unexpected_windows=len(set(actual) - set(offsets)), exact_records=int(layout_match(expected, prediction)))
        shifted = predict_descriptors(raw, payload + 2, signature, prefix, dsp, OS)
        controls["shifted_base_trials"] += 1
        controls["shifted_base_rejected"] += not layout_match(expected, dict(expected, positions=shifted))
        wrong = next(other for other in samples if len(other[0]) != len(raw))
        other_positions = predict_descriptors(wrong[0], wrong[1], signature, prefix, dsp, OS)
        controls["wrong_record_trials"] += 1
        controls["wrong_record_rejected"] += not layout_match(
            expected, dict(version=OS, record_number=wrong[2]["number"], positions=other_positions))
        controls["wrong_record_geometry_rejected"] += other_positions != offsets
        if len(offsets) > 1:
            controls["permuted_layer_trials"] += 1
            controls["permuted_layer_rejected"] += not layout_match(expected, dict(expected, positions=offsets[::-1]))
        controls["wrong_os_trials"] += 1
        controls["wrong_os_rejected"] += not layout_match(expected, dict(prediction, version="1.01"))
        results.append(dict(record_number=row["number"], partition=row["partition"], expected=offsets, predicted=actual))
    summary = dict(by_partition={k: dict(v) for k, v in sorted(counts.items())}, controls=dict(sorted(controls.items())),
                   non_dsp_prefix_bytes=prefix, descriptor_group_bytes=dsp,
                   independent_reference_records=sum(row["partition"] == "anchor" for row in dataset["records"]))
    return summary, results


def _startup_reaches_installation(routines, installation):
    for routine in routines.values():
        if installation not in routine.transfers.values():
            continue
        for insn in routine.nodes.values():
            if (insn.mnemonic == "movea.l" and insn.operands[0].type == m.M68K_OP_REG
                    and insn.operands[0].reg == m.M68K_REG_A0 and insn.operands[1].reg == args.GLOBAL):
                return True
    return False


def _native_loader_audit(image, routines, loader_details, programs, dataset, roots, installed, initial_sizes):
    initializer = loader_details["initializer"]["writer"]
    selector = rom.directory_layout(image, routines, initializer, loader_details["header_readers"])
    region_table, position, tables = rom.select_factory_region(image, selector, roots)
    factory = region_table[position]
    directory = {row.address: row for row in factory["records"]}
    dispatch = loader_details["tag_dispatch_frontier"]["dispatch"]
    modules, native = rom.native_registrations(image, routines, initializer, region_table, dispatch)
    fixed = {tag: target - dispatch["target_adjustment"]
             for _, tag, target, _ in loader_details["tag_dispatch_frontier"]["fixed_bindings"]}
    if any(native[tag] != fixed[tag] for tag in native.keys() & fixed.keys()):
        raise ValueError("competing native and fixed tag bindings")
    active = installed | fixed | native
    lengths = paths.tag_lengths(image, active, dispatch)
    handler = cpu.walk(image, active[8], limit=600)
    header_read, bounds = rom.initial_header_guard(handler)
    counts = defaultdict(Counter)
    validations = []
    for raw, row in zip(programs.values(), dataset["records"], strict=True):
        first = 4 + int.from_bytes(raw[4:6], "big")
        blocks, end = rom.walk_program_tags(raw, first, lengths)
        markers = [address for address, tag in blocks if tag == 0x50]
        actual = [window["descriptor_offset"] for window in row["windows"]]
        _, old_end = rom.walk_program_tags(raw, first, initial_sizes)
        counts[row["partition"]].update(
            records=1, matched_windows=len(set(markers) & set(actual)), extra_windows=len(set(markers) - set(actual)),
            exact_records=int(markers == actual), reached_terminator=int(end is not None),
            parsed_sections=len(blocks), pre_module_control_rejected=int(old_end is None),
            native_header_reads_in_guard=int(first + 1 < len(raw) and bounds[0] <= mem.signed(raw[first + 1], 8) <= bounds[1]),
        )
        validations.append(dict(record_number=row["number"], partition=row["partition"], predicted=markers,
                                expected=actual, sections=len(blocks), terminator=end))
    type_ids = [row.ident for row in directory.values() if row.family == 138]
    roundtrips = []
    for address in loader_details["forwarding_record_cases"]:
        given, = [row for row in loader_details["decoded_factory_metadata"] if row["record"] == address]
        record = directory[address]
        if record.family != 138 or record.ident != given["decoded"]["id"] or record.size != given["decoded"]["length"]:
            raise ValueError("the directory would register a different object")
        steps = rom.registry_roundtrip(record, min(type_ids), max(type_ids), image, given["decoded"]["payload"] - address)
        roundtrips.append(dict(record=address, partition=given["partition"], steps=steps))
    short_dsp = {}
    for tag in (0x50, 0x51, 0x52):
        ret = cpu.walk(image, active[tag])
        code = sorted(ret.nodes.values(), key=lambda row: row.address)
        if [row.mnemonic for row in code] == ["lea.l", "rts"]:
            source, target = code[0].operands
            if (source.address_mode == mem.REG_DISP and source.mem.base_reg == m.M68K_REG_A3
                    and source.mem.disp + 1 == lengths[tag] and target.reg == m.M68K_REG_A3):
                short_dsp[tag] = active[tag]
    if lengths[8] < 1 or cpu.operation(handler.nodes[active[8]]) == "rts":
        raise ValueError("native input did not install a Program entry")
    aggregate = dict(
        compiled_descriptor_tables=len(tables),
        signature_matched_regions_in_factory_table=sum(row["signature_match"] for row in region_table),
        container_objects=len(factory["records"]), container_programs=len(type_ids),
        primary_records_in_container=len(set(roots) & directory.keys()),
        replayed_original_pointer_insertions=len(roundtrips),
        replayed_holdout_pointer_insertions=sum(row["partition"] == "holdout" for row in roundtrips),
        native_initializers=len(modules), native_overrides=len(native),
        registered_initial_tag_length=lengths[8],
        initialized_tag8_indirect_transfers=len(handler.unresolved),
        dsp_tags_with_cursor_only_handlers=len(short_dsp),
        traversal={part: dict(value) for part, value in sorted(counts.items())},
    )
    detail = dict(
        selector=selector, factory_region_position=position, factory_chunks=factory["chunks"],
        factory_objects=[dict(address=r.address, size=r.size, family=r.family, ident=r.ident) for r in factory["records"]],
        region_descriptors=[(address, [dict(pointer=e["pointer"], length=e["declared_length"],
                                            signature_match=e["signature_match"]) for e in entries]) for address, entries in tables],
        native_registrations=modules, initialized_tag_sizes=lengths, traversals=validations,
        original_pointer_roundtrips=roundtrips, cursor_only_handlers=short_dsp,
        native_header_guard=dict(site=header_read, bounds=bounds),
    )
    return aggregate, detail


def object_audit(archive, captures):
    _, loader_details = loader.loader_audit(archive, captures)
    base, data, programs, _atlas, bank_summary, dataset, hashes = audit.load_sources(archive, captures)
    primary, factory, roots, descriptors, _neighbors = audit.program_bank(data, base, programs, dataset)
    image = cpu.Image(data, base, (factory,))
    _, routines, starts, switches, _, _ = audit.recover(image)
    dispatch = loader_details["tag_dispatch_frontier"]["dispatch"]
    installed, installs = paths.install_blocks(image, routines, dispatch)
    sizes = paths.tag_lengths(image, installed, dispatch)
    native_loader, native_details = _native_loader_audit(image, routines, loader_details, programs, dataset, roots, installed, sizes)
    layout, layout_rows = layout_audit(programs.values(), dataset, sizes)
    first_tag = {image.read(row["decoded"]["payload"], 1)[0] for row in loader_details["decoded_factory_metadata"][:128]}
    if len(first_tag) != 1:
        raise ValueError("ambiguous Primary entry tag")
    first_tag, = first_tag
    consumer = paths.locate_consumer(image, routines, loader_details, installed, first_tag)
    witnesses = []
    native_witnesses = []
    for record in loader_details["forwarding_record_cases"]:
        row, = [row for row in loader_details["decoded_factory_metadata"] if row["record"] == record]
        size = row["decoded"]["length"]
        offset = row["decoded"]["payload"] - record
        result, evidence, issues = paths.replay_program_tag_consumption(size, offset, consumer)
        if (not isinstance(result, prov.Pointer) or result.base != "continuation" or issues or not consumer["conditional_feeds"]
                or not any(item["kind"] == "load" and item["value"] ==
                           {"origin": {"base": "factory", "offset": offset}, "width": 1} for item in evidence)):
            raise ValueError("conditional ABI replay did not retain recorded tag provenance")
        witnesses.append(dict(record=record, length=size, payload=offset, partition=row["partition"], steps=evidence))
        result, evidence, issues = paths.replay_program_tag_consumption(size, offset, consumer, initialized=True)
        if issues or result != prov.Span(prov.Pointer("factory", offset + 1), 1):
            raise ValueError("initialized ABI replay did not retain Program header provenance")
        native_witnesses.append(dict(record=record, length=size, payload=offset, partition=row["partition"], steps=evidence))
    native_loader["replayed_native_header_reads"] = len(native_witnesses)
    native_loader["replayed_holdout_native_header_reads"] = sum(w["partition"] == "holdout" for w in native_witnesses)

    headers = objects.record_headers(mem.pointer_runs(image, routines.keys()))
    registry = objects.registrations(routines, headers)
    indirect = objects.conditional_calls(image, routines, headers, registry)
    method_profiles, pairs, method_calls = followup.trace_methods(image, routines, indirect, primary)
    back = paths.backtrack_method_arguments(routines, method_calls)
    copied = paths.copy_evidence(image, routines, primary, factory)
    requests, diagnostics = paths.diagnostic_objects(image, routines, loader_details)

    kind_counts = Counter(label for row in back for label, _ in row["definition_alternatives"])
    summary = dict(
        schema_version=VERSION, visibility="aggregate", os_version=OS, source_sha256=hashes,
        input_coverage=dict(programs=len(programs), descriptor_windows=len(descriptors),
                            reference_windows=bank_summary["anchors"]["exact_windows"],
                            bounded_switches=len(switches), conditional_dispatch_sites=len({cell.site for cell in indirect})),
        runtime_context=dict(directory_root_allocators=1, installed_tag_slots=len(installed), installation_loops=len(installs),
                             distinct_initial_handlers=len(set(installed.values())), decoded_size_returns=len(sizes),
                             startup_reaches_installation=_startup_reaches_installation(routines, installs[0][0]),
                             initial_primary_tag=first_tag, pre_module_primary_tag_scanner_size=sizes[first_tag],
                             pre_module_handler_restores_continuation=True),
        native_loader=native_loader,
        method_ownership=dict(targets=len(method_profiles), shared_word_pairs=len(pairs),
                              distinct_a5_words=len({pair["slot"] for pair in pairs}), argument_callers=len(method_calls),
                              stack_sources_before_slice=sum(row["words"][0]["origin"] == "stack_before_slice" for row in method_calls),
                              caller_register_sites_traced=len(back), definition_frontiers=dict(sorted(kind_counts.items())),
                              anchored_primary_method_arguments=0),
        factory_provenance=dict(
            layout=layout, conditional_payload_feeds=len(consumer["conditional_feeds"]),
            feeds_with_alternate_unbound_path=len(set(consumer["conditional_feeds"]) & set(consumer["alternatives_without_payload"])),
            replayed_program_tag_reads=len(witnesses), replayed_holdout_tag_reads=sum(x["partition"] == "holdout" for x in witnesses),
            verified_relocation_to_parameter_objects=0,
        ),
        copying=dict(known_loops=len(copied), stack_scratch_destinations=sum(row["destination"] == "stack-scratch" for row in copied),
                     bounded_widths=sorted(row["width"] for row in copied),
                     anchored_image_sources=sum(row["classification"] == "anchored_rom_copy" for row in copied),
                     primary_sources=sum(row.get("source_in_primary", False) for row in copied)),
        alternative_object_lookup=dict(distinct_typed_requests=len(requests), matched_bounded_records=len(diagnostics)),
        evidence=dict(verified_filter_coarse_reads=0, verified_filter_coarse_conversions=0,
                      independent_same_os_semantic_observations=0, writable_fields=0),
    )
    details = dict(schema_version=VERSION, visibility="local_only", summary=summary, details=dict(
        boot_installations=installs, boot_tag_pointers=installed, tag_sizes=sizes, consumer=consumer,
        program_tag_witnesses=witnesses, layout_validation=layout_rows, method_argument_paths=back,
        copy_loops=copied, diagnostic_typed_requests=sorted(requests), diagnostic_objects=diagnostics,
        directory_initializer=loader_details["initializer"],
        native_loader=native_details | {"native_header_witnesses": native_witnesses},
    ))
    return summary, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for source in ("archive", "solar", "piano"):
        parser.add_argument(source, type=Path)
    parser.add_argument("--local-output", type=Path, help="new private evidence file outside Git")
    command = parser.parse_args()
    try:
        output = miner.local_destination(command.local_output) if command.local_output else None
        summary, detail = object_audit(command.archive, (command.solar.read_bytes(), command.piano.read_bytes()))
        if output:
            with output.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(detail, stream, indent=2)
                stream.write("\n")
        print(json.dumps(summary, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
