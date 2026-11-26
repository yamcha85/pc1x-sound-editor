"""Audit the pinned PC1 OS 2.02 update locally. Stdout is an aggregate summary."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
from dataclasses import asdict
import json
from pathlib import Path
import re

import capstone
from capstone import m68k as m

from . import cpu32_memory as memory
from . import cpu32_objects as objects
from . import cpu32_trace as cpu
from . import factory_miner as miner
from . import preset_alignment as alignment
from .engine import strict_load

VERSION = "pc1x-cpu32-parameter-audit/1"
OS = "2.02"
ROOT = Path(__file__).resolve().parents[2]
PARAMETERS = (
    "filter_coarse_candidate_unverified", "filter_source1_depth_candidate", "filter_max_depth_candidate",
    "dsp1_function_selector_candidate", "dsp2_function_selector_candidate", "keymap_id_candidate",
)
MAX_SWITCH_PASSES = 6


def load_sources(archive, captures):
    frames = alignment.data_blocks(archive)
    blocks = [alignment.aligned_block(frame, i * alignment.BLOCK_SIZE) for i, frame in enumerate(frames, 1)]
    base = int.from_bytes(blocks[0][:4], "big")
    data = b"".join(block[4:-4] for block in blocks)
    atlas_bytes = miner.ATLAS.read_text(encoding="utf-8").encode("utf-8")
    hashes = dict(archive=alignment.ARCHIVE_202_SHA256, solar=alignment.REFERENCE_101_SHA256,
                  piano=alignment.PIANO_SHA256, atlas=alignment.sha(atlas_bytes))
    atlas = json.loads(atlas_bytes)
    records = alignment.primary_records(data)
    references = miner.reference_windows(captures)
    summary, dataset = miner.mine(records, references, atlas, hashes)
    hashes["decoded_image"] = alignment.sha(data)
    return base, data, records, atlas, summary, dataset, hashes


def program_bank(data, base, records, dataset):
    start = base + data.index(b"Stereo Grand\0") - 6
    cursor = start
    roots, descriptors = [], []
    for row, raw in zip(dataset["records"], records.values(), strict=True):
        roots.append(cursor)
        descriptors.extend(cursor + field["descriptor_offset"] for field in row["windows"])
        cursor += len(raw)
    primary_end = cursor
    # The subsequent runs use the same bounded name and length shape. Treat
    # them as data, without attributing their names or payloads to Primary.
    neighbor_counts = []
    for tag in range(0xa9, 0x100):
        index = 1
        while index < 256 and cursor + 8 <= base + len(data):
            offset = cursor - base
            if data[offset:offset + 2] != bytes((tag, index)):
                break
            length = int.from_bytes(data[offset + 2:offset + 4], "big")
            name_end = data.find(b"\0", offset + 6, offset + length)
            if (not 8 <= length <= 4096 or offset + length > len(data) or name_end <= offset + 6
                    or not all(32 <= c < 127 for c in data[offset + 6:name_end])):
                break
            cursor += length
            index += 1
        if index == 1:
            break
        neighbor_counts.append(index - 1)
    return (start, primary_end), (start, cursor), roots, descriptors, neighbor_counts


def recover(image):
    framed = cpu.framed_entries(image)
    routines, starts = cpu.recover(image, framed)
    baseline = len(starts)
    switches = {}
    for _ in range(MAX_SWITCH_PASSES):
        new = {site: row for site, row in cpu.bounded_switches(image, starts).items() if site not in switches}
        if not new:
            return framed, routines, starts, switches, baseline, True
        switches.update(new)
        routines, starts = cpu.recover(image, framed, switches)
    return framed, routines, starts, switches, baseline, False


def instruction_addresses(insn):
    for operand in insn.operands:
        address = cpu.absolute_operand(insn, operand)
        if address is not None:
            yield address
        elif operand.type == m.M68K_OP_IMM and memory.size(insn) == 4:
            yield operand.imm & 0xffffffff
        elif operand.address_mode == m.M68K_AM_PCI_INDEX_8_BIT_DISP:
            yield insn.address + 2 + operand.mem.disp


def _diagnostic_text_labels(image):
    token = re.compile(rb"[ -~]{4,}\0")
    categories = (b"program", b"sysex", b"object", b"loading", b"keymap", b"parameter")
    texts = {}
    for match in token.finditer(image.data):
        address = image.base + match.start()
        if any(lo <= address < hi for lo, hi in image.data_spans):
            continue
        text = match[0].lower()
        labels = {word.decode("ascii") for word in categories if word in text}
        if b"algorithm" in text and b"error" in text:
            labels.add("algorithm_diagnostic")
        if labels:
            texts[address] = labels
    return texts


def diagnostic_strings(image, starts, routines):
    texts = _diagnostic_text_labels(image)
    refs = defaultdict(set)
    for site, insn in starts.items():
        for address in instruction_addresses(insn):
            refs[address].add(site)
    roles = defaultdict(set)
    evidence = defaultdict(list)
    owners = defaultdict(set)
    for root, routine in routines.items():
        for site in routine.nodes:
            owners[site].add(root)
    for address, labels in texts.items():
        for site in refs.get(address, ()):
            for label in labels:
                roles[label].update(owners[site])
                evidence[label].append(dict(site=site, text_address=address, owners=sorted(owners[site])))
    return roles, evidence


def _diagnostic_map_checks(image, starts, maps):
    texts = _diagnostic_text_labels(image)
    absolute = defaultdict(set)
    for site, insn in starts.items():
        if cpu.operation(insn) not in {"lea", "pea", "movea", "move"}:
            continue
        for operand in insn.operands:
            if operand.address_mode in cpu.ABSOLUTE:
                absolute[site].add(operand.imm & 0xffffffff)
            elif operand.type == m.M68K_OP_IMM and memory.size(insn) == 4:
                absolute[site].add(operand.imm & 0xffffffff)
    for row in maps["tested_maps"]:
        row["absolute_sites_at_diagnostic_text"] = sum(
            any(address + row["delta"] in texts for address in values) for values in absolute.values()
        )
    return maps


def call_edges(routines, exact_indirect):
    edges = defaultdict(dict)
    for entry, routine in routines.items():
        for site, target in routine.transfers.items():
            if target in routines:
                edges[entry][target] = site
        for site in routine.unresolved:
            if (target := exact_indirect.get(site)) in routines:
                edges[entry][target] = site
    return edges


def nearest_path(source, destinations, edges):
    pending = deque([source])
    seen = {source: None}
    end = None
    while pending:
        node = pending.popleft()
        if node != source and node in destinations:
            end = node
            break
        for target in sorted(edges.get(node, ())):
            if target not in seen:
                seen[target] = node
                pending.append(target)
    path = []
    while end is not None and seen[end] is not None:
        parent = seen[end]
        path.append(dict(caller=parent, site=edges[parent][end], callee=end))
        end = parent
    return list(reversed(path))


def rooted_paths(roles, edges):
    paths = {}
    for source, target in (("program", "algorithm_diagnostic"), ("sysex", "algorithm_diagnostic"),
                           ("program", "loading"), ("sysex", "loading"), ("object", "algorithm_diagnostic")):
        key = f"{source}_to_{target}"
        paths[key] = [found for entry in sorted(roles[source])
                      if (found := nearest_path(entry, roles[target], edges))]
    return paths


def _path_entries(paths):
    return {edge[key] for path in paths for edge in path for key in ("caller", "callee")}


def _sign_extension_candidates(routines, sites):
    matches = set()
    immediate_offsets = set()
    for routine in routines.values():
        for site in routine.nodes.keys() & sites:
            load = routine.nodes[site]
            if load.mnemonic != "move.b" or load.operands[1].type != m.M68K_OP_REG:
                continue
            reg = load.operands[1].reg
            following = routine.nodes.get(site + load.size)
            if (following and following.mnemonic in {"ext.w", "extb.l"}
                    and following.operands[0].reg == reg):
                matches.add(site)
                addition = routine.nodes.get(following.address + following.size)
                if (addition and cpu.operation(addition) in {"addi", "subi", "addq", "subq"}
                        and addition.operands[0].type == m.M68K_OP_IMM
                        and addition.operands[1].type == m.M68K_OP_REG and addition.operands[1].reg == reg):
                    immediate_offsets.add(site)
    return matches, immediate_offsets


def _data_targets(atlas, descriptors, dataset):
    fields = [row for row in atlas["fields"] if miner.FIRST <= row["relative_offset"]
              and row["relative_offset"] + row.get("width_bytes", 1) <= miner.END]
    discovery_rows = [bytes.fromhex(window["data"])
                      for row in dataset["records"] if row["partition"] == "discovery" for window in row["windows"]]
    known = miner.atlas_positions(atlas)
    unknown_positions = [row["position"] for row in miner.observed_columns(discovery_rows, miner.FIRST)
                         if row["position"] not in known and row["distinct"] > 1]
    fields.extend(dict(id=f"unclassified_relative_{p}", relative_offset=p, width_bytes=1)
                  for p in unknown_positions)
    targets = defaultdict(set)
    offsets = set()
    for row in fields:
        relative = row["relative_offset"]
        width = row.get("width_bytes", 1)
        offsets.update(((width, relative), (width, relative - miner.MARKER)))
        for descriptor in descriptors:
            targets[(descriptor + relative - miner.MARKER, width)].add(row["id"])
    return targets, offsets | {(1, 1), (1, 3)}, unknown_positions


def _code_spans(starts):
    spans = []
    for address, insn in sorted(starts.items()):
        end = address + insn.size
        if spans and address <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], end)
        else:
            spans.append([address, end])
    return spans


def _claim_scope(claim):
    keys = {"os_version", "image_sha256", "field", "scope", "load", "flow", "interpretation"}
    if (not isinstance(claim, dict) or claim.keys() != keys
            or not isinstance(claim["os_version"], str) or not claim["os_version"]
            or not isinstance(claim["image_sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", claim["image_sha256"])
            or claim["field"] not in PARAMETERS or not isinstance(claim["interpretation"], str)
            or not claim["interpretation"].strip()):
        raise ValueError("invalid static claim or field outside the audited catalog")
    scope = claim["scope"]
    if (not isinstance(scope, dict) or scope.keys() != {"bank", "program_number", "layer_index"}
            or scope["bank"] != "Primary" or type(scope["program_number"]) is not int or not 1 <= scope["program_number"] <= 128
            or type(scope["layer_index"]) is not int or not 0 <= scope["layer_index"] < 4):
        raise ValueError("expected a Primary Program number and zero-based layer index")
    load, flow = claim["load"], claim["flow"]
    if (not isinstance(load, list) or len(load) != 2 or not isinstance(flow, list) or len(flow) > cpu.MAX_INSTRUCTIONS
            or not all(type(address) is int and 0 <= address < 1 << 32 for address in load + flow)):
        raise ValueError("invalid claim load or flow addresses")
    return scope["program_number"], scope["layer_index"]


def _claim_contexts(atlas, roots, dataset):
    offsets = {row["id"]: row["relative_offset"] - miner.MARKER for row in atlas["fields"] if row["id"] in PARAMETERS}
    contexts = defaultdict(set)
    for root, row in zip(roots, dataset["records"], strict=True):
        for layer, window in enumerate(row["windows"]):
            for field, position in offsets.items():
                contexts[(field, root + window["descriptor_offset"] + position)].add((row["number"], layer))
    return contexts


def classify_claims(claims, identity, field_reads, routines, contexts):
    """Recognize an anchored load and its adjacent CFG edges without proving value flow."""
    if not isinstance(claims, (list, tuple)):
        raise ValueError("expected an array of static claims")
    results = []
    supported = defaultdict(list)
    for claim in claims:
        scope = _claim_scope(claim)
        flow = claim["flow"]
        if (claim["os_version"], claim["image_sha256"]) != identity:
            state = "incompatible_image"
        elif tuple(claim["load"]) not in field_reads.get(claim["field"], ()):
            state = "unanchored_load"
        elif contexts.get((claim["field"], claim["load"][1])) != {scope}:
            state = "incompatible_scope"
        elif (len(flow) < 2 or flow[0] != claim["load"][0]
              or not any(all(b in r.nodes and b in r.successors.get(a, ()) for a, b in zip(flow, flow[1:]))
                         for r in routines.values() if flow[0] in r.nodes)):
            state = "unresolved_flow"
        else:
            state = "static_route_only"
        row = dict(claim=claim, state=state, value_flow_verified=False, interpretation_verified=False)
        results.append(row)
        if state == "static_route_only":
            supported[(claim["field"], scope)].append(row)
    for group in supported.values():
        if len({row["claim"]["interpretation"] for row in group}) > 1:
            for row in group:
                row["state"] = "conflicting_interpretations"
    return results


def audit(archive, captures, claims=()):
    base, data, records, atlas, bank_summary, dataset, hashes = load_sources(archive, captures)
    primary, factory, program_roots, descriptors, neighbors = program_bank(data, base, records, dataset)
    image = cpu.Image(data, base, (factory,))
    framed, routines, starts, switches, baseline, converged = recover(image)
    targets, offsets, unknown_positions = _data_targets(atlas, descriptors, dataset)
    provenance = memory.inspect_provenance(image, routines, primary, targets, offsets)
    indirect = provenance["indirect"]
    exact = {site: target for site, possible in indirect.items() if len(possible) == 1
             and (target := next(iter(possible))) in starts}
    readers = provenance["field_reads"]
    edges = call_edges(routines, {})
    roles, string_evidence = diagnostic_strings(image, starts, routines)
    paths = rooted_paths(roles, edges)
    with_indirect = rooted_paths(roles, call_edges(routines, exact))

    pointer_trials = memory.ordered_record_tables(image, program_roots)
    pointer_hits = memory.exact_pointer_hits(image, {
        "program_roots": program_roots, "descriptors": descriptors,
        "filter_coarse": {address + 2 for address in descriptors},
    })
    code_vectors = memory.pointer_runs(image, routines.keys())
    vectors_beginning = {rows[0][0] for rows in code_vectors}
    vector_refs = [(site, address) for site, insn in starts.items()
                   for address in instruction_addresses(insn) if address in vectors_beginning]
    headers = objects.record_headers(code_vectors)
    header_refs = {(site, address) for site, insn in starts.items()
                   for address in instruction_addresses(insn) if address in headers}
    registrations = objects.registrations(routines, headers)
    conditional_calls = objects.conditional_calls(image, routines, headers, registrations)
    program_path = _path_entries(paths["program_to_algorithm_diagnostic"])
    program_path_sites = set().union(*(routines[entry].nodes for entry in program_path))
    sign_extensions, immediate_offsets = _sign_extension_candidates(
        routines, provenance["displacement_candidates"][(1, 2)]
    )
    slots = set().union(*provenance["slots"].values())
    stores = provenance["slot_stores"]
    known_slot_initializers = {slot: sorted(stores[slot]) for slot in slots if slot in stores}
    any_bank_operand = {site for site, insn in starts.items()
                        if any(primary[0] <= v < primary[1] for v in instruction_addresses(insn))}
    copies = provenance["copies"]
    named_parameters = {row["id"]: row for row in atlas["fields"] if row["id"] in PARAMETERS}
    candidate_loads = {}
    for label in PARAMETERS:
        row = named_parameters[label]
        position, width = row["relative_offset"], row.get("width_bytes", 1)
        candidate_loads[label] = dict(descriptor_displacement=len(provenance["displacement_candidates"][
            (width, position - miner.MARKER)]),
            expanded_layer_displacement=len(provenance["displacement_candidates"][(width, position)]),
            anchored_reads=len(readers[label]))
    contexts = _claim_contexts(atlas, program_roots, dataset) if claims else {}
    claims_report = classify_claims(claims, (OS, hashes["decoded_image"]), readers, routines, contexts)
    instruction_blocks = Counter((site - base) // alignment.BLOCK_SIZE + 1 for site in starts)
    spans = _code_spans(starts)
    summary = dict(
        schema_version=VERSION, visibility="aggregate", os_version=OS, source_sha256=hashes,
        decoder=dict(name="Capstone M68K_020 big-endian subset", version=capstone.__version__),
        source_inventory=dict(primary_records=len(program_roots), descriptor_windows=len(descriptors),
                              unclassified_positions=len(unknown_positions),
                              captured_reference_windows=bank_summary["anchors"]["exact_windows"],
                              adjacent_length_chained_records=neighbors),
        mapping=_diagnostic_map_checks(image, starts, cpu.map_checks(image, starts, framed)),
        flow=dict(framed_entries=len(framed), routine_entries=len(routines),
                  instructions_before_switches=baseline, rooted_instructions=len(starts), code_spans=len(spans),
                  populated_transport_blocks=sorted(instruction_blocks),
                  relative_branch_sites=len({site for r in routines.values() for site in r.transfers
                                             if cpu.operation(starts[site]) == "bsr"}),
                  decode_stop_sites=len(set().union(*(r.decode_stops for r in routines.values()))),
                  unresolved_transfer_sites=len(set().union(*(r.unresolved for r in routines.values())))),
        dispatch=dict(bounded_switches=len(switches), switch_entries=sum(len(s.targets) for s in switches.values()),
                      switch_targets_reached=sum(t in starts for s in switches.values() for t in s.targets),
                      converged=converged, indirect_sites=len(indirect),
                      same_origin_indirect_targets=len(exact), external_pointer_slots=len(slots),
                      external_slots_with_candidate_initializers=len(known_slot_initializers),
                      static_code_pointer_runs=len(code_vectors), rooted_references_to_run_starts=len(vector_refs)),
        handler_records=dict(
            five_method_candidates=len(headers), referenced_headers=len({address for _, address in header_refs}),
            header_reference_sites=len({site for site, _ in header_refs}),
            confirmed_registration_sites=len({row.call_site for row in registrations}),
            explicitly_registered_headers=len({row.header for row in registrations}),
            registry_slots=len({row.displacement for row in registrations}),
            registration_sites_on_program_diagnostic_route=sum(row.call_site in program_path_sites for row in registrations),
            conditional_dispatch_sites=len({row.site for row in conditional_calls}),
            conditional_dispatch_alternatives=len(conditional_calls),
            distinct_conditional_destinations=len({row.target for row in conditional_calls}),
            referenced_method_indexes=len({row.method_index for row in conditional_calls}),
        ),
        diagnostics=dict(references={k: len(v) for k, v in sorted(string_evidence.items())},
                         direct_paths={k: len(v) for k, v in paths.items()},
                         direct_path_lengths={k: sorted(map(len, v)) for k, v in paths.items()},
                         paths_with_indirect_provenance={k: len(v) for k, v in with_indirect.items()}),
        bank_provenance=dict(numeric_pointer_hits={k: len(v) for k, v in pointer_hits.items()},
                             ordered_table_candidates={k: len(v) for k, v in pointer_trials.items()},
                             rooted_operands_in_primary=len(any_bank_operand), anchored_reads=len(provenance["reads_bank"]),
                             memory_copy_loops=len(copies),
                             copy_loops_from_primary=sum(any(a is not None and primary[0] <= a < primary[1]
                                                             for _, a, _ in origins) for origins in copies.values()),
                             adjacent_byte_displacement_controls=[
                                 len(provenance["displacement_candidates"][(1, p)]) for p in (1, 3)
                             ],
                             unclassified_positions_with_displacement_hits=sum(
                                 bool(provenance["displacement_candidates"][(1, p - miner.MARKER)])
                                 for p in unknown_positions)),
        parameter_loads=candidate_loads,
        filter_coarse_screen=dict(unanchored_plus_two_reads_with_immediate_sign_extension=len(sign_extensions),
                                  sign_extended_then_immediate_offset=len(immediate_offsets)),
        evidence=dict(verified_parameter_interpretations=0, independent_same_os_observations=0,
                      claims_by_state=dict(sorted(Counter(r["state"] for r in claims_report).items())),
                      writable_fields=0),
    )
    detail = dict(schema_version=VERSION, visibility="local_only", summary=summary,
                  transport_base=base, primary_range=primary, excluded_factory_range=factory,
                  code_spans=spans, framed_entries=sorted(framed), dispatches=[asdict(s) for s in switches.values()],
                  diagnostic_references=string_evidence, diagnostic_paths=paths, indirect_diagnostic_paths=with_indirect,
                  pointer_hits=pointer_hits, candidate_record_tables=pointer_trials, code_pointer_tables=code_vectors,
                  code_pointer_table_references=vector_refs, resolved_indirect_sites=exact,
                  method_header_references=sorted(header_refs), registration_evidence=[asdict(s) for s in registrations],
                  conditional_method_calls=[asdict(s) for s in conditional_calls],
                  external_slots={site: sorted(rows) for site, rows in provenance["slots"].items()},
                  external_slot_initializers=known_slot_initializers, unresolved_indirect_sites=sorted(set(indirect) - set(exact)),
                  primary_operands=sorted(any_bank_operand), primary_read_sites=sorted(provenance["reads_bank"]),
                  unclassified_positions=unknown_positions, copy_loops=[
                      dict(site=site, alternatives=sorted(rows, key=repr)) for site, rows in sorted(copies.items())
                  ],
                  filter_coarse_unanchored_sign_extension_sites=sorted(sign_extensions),
                  displacement_candidates=[
                      dict(width=width, displacement=disp, sites=sorted(sites))
                      for (width, disp), sites in sorted(provenance["displacement_candidates"].items())
                  ],
                  anchored_field_reads={k: sorted(v) for k, v in readers.items() if v},
                  claims=claims_report)
    return summary, detail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for source in ("archive", "solar", "piano"):
        parser.add_argument(source, type=Path)
    parser.add_argument("--local-output", type=Path, help="new report path outside Git")
    parser.add_argument("--claims", type=Path, help="local JSON array of proposed static traces")
    args = parser.parse_args()
    try:
        output = miner.local_destination(args.local_output) if args.local_output else None
        claims = strict_load(args.claims) if args.claims else []
        summary, detail = audit(args.archive, (args.solar.read_bytes(), args.piano.read_bytes()), claims)
        if output:
            with output.open("x", encoding="utf-8", newline="\n") as file:
                json.dump(detail, file, indent=2)
                file.write("\n")
        print(json.dumps(summary, indent=2))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
