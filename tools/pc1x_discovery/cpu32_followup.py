"""Trace the PC1X-063 method arguments and test exact alternate DSP anchors."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
import json
from pathlib import Path

from . import cpu32_arguments as args
from . import cpu32_memory as memory
from . import cpu32_objects as objects
from . import cpu32_parameter_audit as audit
from . import cpu32_trace as cpu
from . import factory_miner as miner

VERSION = "pc1x-cpu32-argument-followup/1"
DSP_WIDTH = miner.END - miner.MARKER


def _state_relay(image, routine, routines, slot, guard):
    """Check producer -> getter -> second store using a bounded call prefix."""
    lo, hi = guard["selector_range"]
    minimum, maximum = guard["clamped_word_range"]
    selectors = sorted({x for x in (lo - 1, lo, hi, hi + 1) if -32768 <= x <= 32767})
    values = sorted({x for x in (minimum - 1, minimum, minimum + 1, maximum - 1, maximum, maximum + 1)
                     if -32768 <= x <= 32767})
    previous = args.Word(args.Address("a5", slot[0]), 2, (minimum + maximum) // 2)
    paths = set()
    for selector in selectors:
        for value in values:
            prefix = args.leaf_call_prefix(image, routine, routines, {4: selector, 6: value}, {slot: previous})
            (first_site, first, _, writer), (second_site, second, _, getter), (third_site, third, inputs, receiver) = prefix
            current = writer.global_writes.get(slot, previous)
            admitted = lo <= selector <= hi
            expected = max(minimum, min(maximum, value)) if admitted else previous.value
            returned = getter.regs.get(args.RETURN)
            if (set(writer.global_writes) != ({slot} if admitted else set())
                    or not isinstance(current, args.Word) or current.value != expected or slot not in getter.global_reads
                    or getter.global_writes or returned != current or inputs[4] != current
                    or len(receiver.global_writes) != 1):
                return None
            (destination, copied), = receiver.global_writes.items()
            if destination == slot or destination[1] != 2 or copied != current:
                return None
            paths.add((first_site, first, second_site, second, third_site, third, destination))
    if len(paths) != 1:
        return None
    path, = paths
    first_site, first, second_site, second, third_site, third, destination = path
    return dict(call_sites=[first_site, second_site, third_site], callees=[first, second, third],
                second_state_word=destination, boundary_cases=len(selectors) * len(values))


def _method(image, routine, routines):
    try:
        result = args.leaf(image, routine)
    except args.UnsupportedPath:
        site, helper, arguments = args.first_call_arguments(image, routine, 2)
        origins = tuple(word.source.offset for word in arguments
                        if isinstance(word, args.Word) and word.source.space == "entry_stack" and word.width == 2)
        if len(origins) != 2 or set(origins) != {4, 6} or helper not in routines:
            raise args.UnsupportedPath("helper does not receive both caller words")
        probe = args.leaf(image, routines[helper], {4: 0, 6: 0})
        if len(probe.global_writes) != 1:
            raise args.UnsupportedPath("helper does not write a single state word")
        slot, = probe.global_writes
        if slot[1] != 2:
            raise args.UnsupportedPath("helper slot is not a word")
        guard = args.signed_probe(image, routines[helper], 4, 6, slot)
        try:
            relay = _state_relay(image, routine, routines, slot, guard)
        except args.UnsupportedPath:
            relay = None
        return dict(kind="forward_to_guarded_setter", slot=slot, argument_offsets=origins,
                    first_call=site, helper=helper, guard=guard, relay=relay)
    returned = result.regs.get(args.RETURN)
    if not result.global_writes and isinstance(returned, args.Word) and returned.source.space == "a5":
        return dict(kind="read_state_word", slot=(returned.source.offset, returned.width), argument_offsets=())
    if len(result.global_writes) == 1:
        (slot, word), = result.global_writes.items()
        if (isinstance(word, args.Word) and word.source.space == "entry_stack"
                and word.width == slot[1] == 2 and word.source.offset in (4, 6)):
            return dict(kind="store_stack_word", slot=slot, argument_offsets=(word.source.offset,))
    raise args.UnsupportedPath("method outside the word accessor subset")


def _origin(word, primary):
    if not isinstance(word, (args.Word, args.Address)):
        return "unresolved"
    location = word.source if isinstance(word, args.Word) else word
    if location.space == "image":
        return "primary" if primary[0] <= location.offset < primary[1] else "other_image"
    if location.space == "entry_stack":
        return "stack_before_slice"
    return location.space


def trace_methods(image, routines, conditional, primary):
    targets = {row.target for row in conditional}
    profiles = {}
    for target in sorted(targets):
        try:
            profiles[target] = _method(image, routines[target], routines)
        except args.UnsupportedPath:
            profiles[target] = dict(kind="unresolved", argument_offsets=())
    pairs = []
    for header in sorted({row.header for row in conditional}):
        methods = {row.target for row in conditional if row.header == header}
        for getter in sorted(methods):
            for setter in sorted(methods - {getter}):
                left, right = profiles[getter], profiles[setter]
                if (left["kind"] == "read_state_word" and right["kind"] in {"store_stack_word", "forward_to_guarded_setter"}
                        and left["slot"] == right["slot"]):
                    pairs.append(dict(header=header, getter=getter, setter=setter, slot=left["slot"]))

    callsites = {row.site for row in conditional if profiles[row.target]["argument_offsets"]}
    owners = defaultdict(list)
    for routine in routines.values():
        for site in callsites & routine.nodes.keys():
            owners[site].append(routine)
    evidence = []
    for site in sorted(callsites):
        variants = set()
        for routine in owners[site]:
            try:
                variants.add(args.caller_arguments(image, routine, site, 2))
            except args.UnsupportedPath:
                variants.add((None, None))
        words = []
        for index in range(2):
            possibilities = {row[index] for row in variants}
            word = next(iter(possibilities)) if len(possibilities) == 1 else None
            words.append(dict(origin=_origin(word, primary), evidence=asdict(word) if word is not None else None))
        evidence.append(dict(site=site, words=words, conditional_targets=sorted(
            {row.target for row in conditional if row.site == site}
        )))
    return profiles, pairs, evidence


def _occurrences(data, needle, lo, hi):
    offset = data.find(needle, lo, hi)
    while offset != -1:
        yield offset
        offset = data.find(needle, offset + 1, hi)


def alternate_dsp_anchors(image, primary, factory, descriptors, records, starts):
    """Verify full descriptor equality in each disjoint address range."""
    signatures = {image.read(site, DSP_WIDTH) for site in descriptors}
    if None in signatures:
        raise ValueError("descriptor extends beyond the mapped image")
    intervals = {
        "before_primary": (image.base, primary[0]),
        "adjacent_factory_data": (primary[1], factory[1]),
        "after_factory_data": (factory[1], image.end),
    }
    distinct = set()
    occurrences = {}
    for label, (lo, hi) in intervals.items():
        locations = set()
        for signature in signatures:
            matches = {image.base + offset for offset in _occurrences(image.data, signature, lo - image.base, hi - image.base)}
            if matches:
                distinct.add(signature)
                locations.update(matches)
        occurrences[label] = sorted(locations)
    copies = set().union(*map(set, occurrences.values()))
    references = {(site, address) for site, insn in starts.items() for address in audit.instruction_addresses(insn)
                  if address in copies or address - 2 in copies}
    full_records = sum(any(image.data.find(raw, lo - image.base, hi - image.base) >= 0
                           for lo, hi in intervals.values()) for raw in records)
    summary = dict(unique_primary_dsp_groups=len(signatures), duplicated_primary_groups=len(distinct),
                   copies_by_region={key: len(value) for key, value in occurrences.items()},
                   rooted_references=len({site for site, _ in references}), duplicated_full_program_records=full_records)
    return summary, dict(occurrences=occurrences, references=sorted(references))


def followup(archive, captures):
    base, data, programs, _atlas, bank_summary, dataset, hashes = audit.load_sources(archive, captures)
    primary, factory, _roots, descriptors, _neighbors = audit.program_bank(data, base, programs, dataset)
    image = cpu.Image(data, base, (factory,))
    _, routines, starts, _, _, _ = audit.recover(image)
    headers = objects.record_headers(memory.pointer_runs(image, routines.keys()))
    registrations = objects.registrations(routines, headers)
    conditional = objects.conditional_calls(image, routines, headers, registrations)
    profiles, pairs, calls = trace_methods(image, routines, conditional, primary)
    guards = [profile["guard"] for profile in profiles.values() if "guard" in profile]
    relays = [profile["relay"]["boundary_cases"] for profile in profiles.values() if profile.get("relay")]
    alternatives, local_alternatives = alternate_dsp_anchors(image, primary, factory, descriptors, programs.values(), starts)
    summary = dict(
        schema_version=VERSION, visibility="aggregate", os_version=audit.OS, source_sha256=hashes,
        source_inventory=dict(primary_records=len(programs), descriptor_windows=len(descriptors),
                              unclassified_positions=bank_summary["selector_screen"]["screened_positions"]),
        dispatch=dict(conditional_sites=len({row.site for row in conditional}), different_destinations=len(profiles),
                      method_types=dict(sorted(Counter(profile["kind"] for profile in profiles.values()).items())),
                      accessor_pairs_sharing_a_word=len(pairs), guarded_setters=guards,
                      producer_getter_receiver_relays=len(relays), relay_boundary_cases=relays),
        caller_provenance=dict(consuming_call_sites=len(calls),
                               first_word_sources=dict(sorted(Counter(row["words"][0]["origin"] for row in calls).items())),
                               second_word_sources=dict(sorted(Counter(row["words"][1]["origin"] for row in calls).items()))),
        alternate_dsp_anchors=alternatives,
        verified_filter_coarse_conversions=0, writable_fields=0,
    )
    detail = dict(schema_version=VERSION, visibility="local_only", summary=summary, methods=profiles,
                  shared_slot_accessors=pairs, caller_arguments=calls, alternate_dsp_anchors=local_alternatives)
    return summary, detail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for source in ("archive", "solar", "piano"):
        parser.add_argument(source, type=Path)
    parser.add_argument("--local-output", type=Path, help="new evidence file outside Git")
    command = parser.parse_args()
    try:
        output = miner.local_destination(command.local_output) if command.local_output else None
        summary, detail = followup(command.archive, (command.solar.read_bytes(), command.piano.read_bytes()))
        if output:
            with output.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(detail, stream, indent=2)
                stream.write("\n")
        print(json.dumps(summary, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
