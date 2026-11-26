"""Mine the pinned OS 2.02 Primary bank offline. Stdout contains aggregate metadata only."""

from __future__ import annotations

import argparse
import itertools
import json
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from . import preset_alignment as alignment

VERSION = "pc1x-factory-mining/1"
ATLAS = Path(__file__).resolve().parents[2] / "schemas/pc1x-layer-field-atlas-v0.14.json"
FIRST = 150
MARKER = 182
END = 230
GUARD = 178
ALGORITHM = 180
WIDTH = END - FIRST
TRAILER_SIZE = 2
COMMON_SAMPLE = 16
PERMUTATIONS = 32
MIN_DISCOVERY = 8
MIN_HOLDOUT = 4
SELECTORS = (183, 199)


@dataclass(frozen=True)
class Program:
    number: int
    name: bytes
    size: int
    header: bytes
    prefix: bytes
    starts: tuple[int, ...]
    windows: tuple[bytes, ...]
    unknown: str | None = None


def reference_windows(frames):
    references = {}
    hashes = (alignment.REFERENCE_101_SHA256, alignment.PIANO_SHA256)
    for name, frame, digest in zip(alignment.NAMES, frames, hashes, strict=True):
        if alignment.sha(frame) != digest:
            raise ValueError("reference capture hash mismatch")
        parsed = alignment.decode_reported_form1_frame(frame)
        if not parsed["prefix"].endswith(b"\0" + name + b"\0\x01"):
            raise ValueError("reference capture name mismatch")
        body = parsed["decoded_body"]
        fields = alignment.dsp_descriptors(body)
        references[name] = tuple(
            body[start + FIRST:start + END + TRAILER_SIZE]
            for start in range(290, 290 + 232 * len(fields), 232)
        )
    return references


def locate_program(number, name, raw, guard, trailer):
    """Locate complete windows in a length-bounded record."""
    name_end = raw.index(0, 6) + 1
    starts = tuple(sorted(alignment.marker_offsets(raw, alignment.MARKERS)))
    lead = MARKER - FIRST
    tail = END - MARKER
    header = raw[4:6]

    def unknown(reason):
        return Program(number, name, len(raw), header, b"", (), (), reason)

    if not 1 <= len(starts) <= 4:
        return unknown("missing_or_excess_descriptor_markers")
    first = starts[0] - lead
    if first < name_end + COMMON_SAMPLE or any(start + tail > len(raw) for start in starts):
        return unknown("descriptor_window_out_of_bounds")
    if any(b - a < WIDTH for a, b in itertools.pairwise(starts)):
        return unknown("overlapping_descriptor_windows")
    if any(raw[start + GUARD - MARKER] != guard for start in starts):
        return unknown("preceding_guard_mismatch")
    if starts[-1] + tail + len(trailer) != len(raw) or not raw.endswith(trailer):
        return unknown("terminal_boundary_mismatch")
    return Program(number, name, len(raw), header, raw[name_end:name_end + COMMON_SAMPLE], starts,
                   tuple(raw[start - lead:start + tail] for start in starts))


def verify_anchors(programs, references):
    matched, swapped, permuted, attempted = 0, 0, 0, 0
    names = tuple(references)
    for name, other in (names, names[::-1]):
        program = programs.get(name)
        expected = references[name]
        if program is None or program.unknown or program.windows != tuple(row[:WIDTH] for row in expected):
            raise ValueError("factory record does not match its pinned reference windows in layer order")
        matched += len(program.windows)
        swapped += sum(a == b[:WIDTH] for a, b in zip(program.windows, references[other]))
        observed_order = tuple(range(len(expected)))
        for order in itertools.permutations(observed_order):
            if order != observed_order:
                attempted += 1
                permuted += tuple(expected[index][:WIDTH] for index in order) == program.windows
    if swapped or permuted:
        raise ValueError("reference identity or layer order is ambiguous")
    return dict(programs=len(names), exact_windows=matched, swapped_matches=swapped,
                alternative_orders_tested=attempted, permuted_matches=permuted)


def partition(program, references):
    if program.name in references:
        return "anchor"
    return "holdout" if program.number % 5 == 0 else "discovery"


def observed_columns(rows, start):
    columns = []
    for position, values in enumerate(zip(*rows), start):
        distinct = set(values)
        columns.append(dict(position=position, minimum=min(distinct), maximum=max(distinct),
                            distinct=len(distinct)))
    return columns


def atlas_positions(atlas):
    covered = defaultdict(list)
    for field in atlas["fields"]:
        start, width = field["relative_offset"], field.get("width_bytes", 1)
        for position in range(start, start + width):
            if FIRST <= position < END:
                covered[position].append(field["id"])
    covered[ALGORITHM].append("dsp_context_algorithm_candidate")
    return dict(sorted(covered.items()))


def by_algorithm(programs, rng=None):
    """Group windows by the observed algorithm-candidate byte."""
    assigned = defaultdict(list)
    for program in programs:
        assigned[len(program.windows)].append(program)
    clusters = defaultdict(list)
    for same_size in assigned.values():
        sources = same_size.copy()
        if rng is not None:
            rng.shuffle(sources)
        for program, source in zip(same_size, sources, strict=True):
            for window, label in zip(program.windows, source.windows, strict=True):
                clusters[label[ALGORITHM - FIRST]].append((program.number, window))
    return clusters


def constant_profiles(clusters, positions, minimum):
    profiles = defaultdict(dict)
    for code, rows in clusters.items():
        programs = len({number for number, _ in rows})
        if programs < minimum:
            continue
        for position in positions:
            values = {window[position - FIRST] for _, window in rows}
            if len(values) == 1:
                profiles[position][code] = dict(value=values.pop(), programs=programs)
    return profiles


def selector_hypotheses(discovery, holdout, positions):
    trained = constant_profiles(discovery, positions, MIN_DISCOVERY)
    held = constant_profiles(holdout, positions, MIN_HOLDOUT)
    hypotheses, confirmed = {}, {}
    for position, profile in trained.items():
        if len({sample["value"] for sample in profile.values()}) < 2:
            continue
        hypotheses[position] = profile
        if all(code in held.get(position, {}) and held[position][code]["value"] == sample["value"]
               for code, sample in profile.items()):
            confirmed[position] = [dict(algorithm=code, discovery=sample, holdout=held[position][code])
                                   for code, sample in sorted(profile.items())]
    return hypotheses, confirmed


def screen_selectors(discovery, holdout, positions):
    hypotheses, confirmed = selector_hypotheses(by_algorithm(discovery), by_algorithm(holdout), positions)
    rng = random.Random(202)
    reproduced = set()
    control_hits = 0
    for _ in range(PERMUTATIONS):
        _, controls = selector_hypotheses(by_algorithm(discovery, rng), by_algorithm(holdout, rng), positions)
        reproduced.update(controls)
        control_hits += bool(controls)
    cards = [
        dict(id=f"pc1x-202-primary-layer-byte-{position:03}", relative_position=position,
             scope="OS 2.02 Primary factory descriptor-relative window",
             evidence=evidence, confidence="structural_association_only",
             alternatives=["redundant algorithm encoding", "layout tag correlated with the algorithm candidate"])
        for position, evidence in sorted(confirmed.items()) if position not in reproduced
    ]
    counts = dict(screened_positions=len(positions), discovery_hypotheses=len(hypotheses),
                  rejected_by_holdout=len(hypotheses) - len(confirmed),
                  reproduced_by_control=len(set(confirmed) & reproduced),
                  control_trials=PERMUTATIONS, control_trials_with_any_hit=control_hits,
                  new_candidates=len(cards))
    return cards, counts


def mine(records, references, atlas, source_hashes):
    guards = {row[GUARD - FIRST] for rows in references.values() for row in rows}
    trailers = {rows[-1][WIDTH:] for rows in references.values()}
    if len(guards) != 1 or len(trailers) != 1 or any(len(t) != TRAILER_SIZE for t in trailers):
        raise ValueError("reference anchors disagree about the guard or terminal boundary")
    guard, trailer = guards.pop(), trailers.pop()
    programs = {name: locate_program(number, name, raw, guard, trailer)
                for number, (name, raw) in enumerate(records.items(), 1)}
    anchors = verify_anchors(programs, references)
    for order in itertools.permutations(alignment.MARKERS):
        if order != alignment.MARKERS:
            anchors.setdefault("alternative_marker_hits", []).append(
                sum(len(alignment.marker_offsets(raw, order)) for raw in records.values())
            )

    known = atlas_positions(atlas)
    admitted = [program for program in programs.values() if program.unknown is None]
    split = {label: [p for p in admitted if partition(p, references) == label]
             for label in ("anchor", "discovery", "holdout")}
    discovery, holdout = split["discovery"], split["holdout"]
    discovery_columns = observed_columns([row for p in discovery for row in p.windows], FIRST)
    eligible = [column["position"] for column in discovery_columns
                if column["position"] not in known and column["distinct"] > 1]
    cards, screen = screen_selectors(discovery, holdout, eligible)
    clusters = by_algorithm(admitted)
    cluster_details = [
        dict(algorithm=algorithm, programs=len({number for number, _ in rows}), layers=len(rows),
             columns=observed_columns([window for _, window in rows], FIRST),
             selector_cooccurrences=[
                 dict(codes=codes, layers=count) for codes, count in sorted(Counter(
                     tuple(window[position - FIRST] for position in SELECTORS) for _, window in rows
                 ).items())
             ])
        for algorithm, rows in sorted(clusters.items())
    ]
    window_columns = observed_columns([row for p in admitted for row in p.windows], FIRST)
    common_header = observed_columns([p.header for p in admitted], 4)
    common_prefix = observed_columns([p.prefix for p in admitted], 0)
    gaps = [b - a for p in admitted for a, b in itertools.pairwise(p.starts)]
    coverage = dict(records=len(records), bounded_windows=sum(len(p.windows) for p in admitted),
                    recognized_records=len(admitted), unknown_records=len(records) - len(admitted),
                    unknown_reasons=dict(sorted(Counter(p.unknown for p in programs.values() if p.unknown).items())),
                    record_length_distinct=len({p.size for p in programs.values()}),
                    records_by_window_count=[sum(len(p.windows) == i for p in admitted) for i in range(1, 5)],
                    programs_per_partition={label: len(rows) for label, rows in split.items()},
                    windows_per_partition={label: sum(len(p.windows) for p in rows) for label, rows in split.items()},
                    distinct_descriptor_placements=len({p.starts for p in admitted}),
                    distinct_consecutive_descriptor_gaps=len(set(gaps)),
                    consecutive_gaps_equal_to_dump_stride=gaps.count(232),
                    algorithm_cluster_sizes=sorted(map(len, clusters.values()), reverse=True))
    counts = dict(known_positions=len(known), window_positions=len(window_columns),
                  window_invariant=sum(col["distinct"] == 1 for col in window_columns),
                  header_invariant=sum(col["distinct"] == 1 for col in common_header),
                  name_relative_prefix_invariant=sum(col["distinct"] == 1 for col in common_prefix))
    shared = dict(schema_version=VERSION, os_version="2.02", source_sha256=source_hashes,
                  atlas_version=atlas["schema_version"], coverage=coverage, anchors=anchors,
                  comparison_counts=counts, selector_screen=screen)
    summary = dict(visibility="aggregate", **shared)
    dataset = dict(
        visibility="local_only", **shared, known_layer_positions=known,
        common_header=common_header, common_name_relative_prefix=common_prefix,
        window_columns=window_columns, clusters=cluster_details, candidates=cards,
        records=[
            dict(number=p.number, name=p.name.decode("ascii"), bytes=p.size, partition=partition(p, references),
                 header=p.header.hex(), name_relative_prefix=p.prefix.hex(), unknown=p.unknown,
                 windows=[dict(descriptor_offset=start, data=window.hex())
                          for start, window in zip(p.starts, p.windows, strict=True)])
            for p in programs.values()
        ],
    )
    return summary, dataset


def local_destination(path):
    path = path.resolve()
    if any((parent / ".git").exists() for parent in path.parents):
        raise ValueError("local dataset must be outside Git working trees")
    if path.exists():
        raise ValueError("local dataset destination already exists")
    if not path.parent.is_dir():
        raise ValueError("local dataset parent directory does not exist")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for source in ("archive", "solar", "piano"):
        parser.add_argument(source, type=Path)
    parser.add_argument("--local-output", type=Path, help="explicit destination outside Git working trees")
    args = parser.parse_args()
    try:
        output = local_destination(args.local_output) if args.local_output else None
        frames = (args.solar.read_bytes(), args.piano.read_bytes())
        references = reference_windows(frames)
        frames_202 = alignment.data_blocks(args.archive)
        image = b"".join(alignment.aligned_block(frame, i * alignment.BLOCK_SIZE)[4:-4]
                         for i, frame in enumerate(frames_202, 1))
        atlas_bytes = ATLAS.read_text(encoding="utf-8").encode("utf-8")
        sources = dict(archive=alignment.ARCHIVE_202_SHA256, solar=alignment.REFERENCE_101_SHA256,
                       piano=alignment.PIANO_SHA256, atlas=alignment.sha(atlas_bytes))
        summary, dataset = mine(alignment.primary_records(image), references, json.loads(atlas_bytes), sources)
        if output:
            with output.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(dataset, stream, indent=2)
                stream.write("\n")
        print(json.dumps(summary, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
