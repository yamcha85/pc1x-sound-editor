"""Test one-byte, in-memory variants at two bounded PC1X OS 2.02 sites."""

import argparse
from collections import Counter
import json
from pathlib import Path

from capstone import m68k as m

from . import cpu32_layer_replay as machine
from . import pc1x_note_on_consumer as note
from .engine import sample
from .local_output import new_output, write_json

PIN = "79e7ce7aadb51df37a0df0fd47425ec81e1257f8c2df75cf8b501ea0b1f1bcd8"
ROOT = Path(__file__).resolve().parents[2]


def variant(image, address, value, record):
    start, end = record
    if (not start <= address < end or not any(lo <= start < end <= hi for lo, hi in image.data_spans)
            or not 0 <= value <= 255):
        raise ValueError("variant outside the bounded data record")
    index = address - image.base
    if image.data[index] == value:
        raise ValueError("variant must change one byte")
    data = image.data[:index] + bytes([value]) + image.data[index + 1:]
    return note.cpu.Image(data, image.base, image.data_spans)


def read_covers(read, address):
    return read.kind == "read" and read.address <= address < read.address + read.width


def trace(state):
    # Address, width, data, execution site and writer identifiers. Strip the
    # in-process event identities after the proof predicate has checked them.
    return [a.detail() for a in state.accesses], state.transfers


def signed_word(image, case, evidence):
    a, b = [image.read(case["rom"] + offset, 1)[0] for offset in case["inputs"]]
    return note.probe.packed_word(a, b, evidence["conversion"]["multiplier"])


def first_callee_use(image, run, transfer, on_copy=None):
    site = transfer[0]
    uses = None
    try:
        site = run.step(image.decode(site))
        for _ in range(24):
            insn = image.decode(site)
            if insn is None or note.cpu.operation(insn) in note.cpu.CALLS | {"jmp", "rts"}:
                return uses, "control flow boundary"
            following = run.step(insn)
            if (insn.mnemonic == "move.l" and all(op.type == m.M68K_OP_REG for op in insn.operands)
                    and [op.reg for op in insn.operands] == [machine.A0, machine.D0]
                    and run.read_register(machine.D0) == transfer[2]):
                uses = (site, run.read_register(machine.D0))
                if on_copy is not None:
                    on_copy(following)
                return uses, "first register use"
            site = following
    except machine.ReplayStop as exc:
        return uses, exc.reason
    return uses, "instruction budget"


def replay(image, case, evidence, slots, first_slot, seed, pointers, skip, *, overwrite=None, on_copy=None):
    compiled, store = note.compile_prefix(image, slots, first_slot, case, evidence, seed)
    tail, _, only_tags = note.compile_dsp_tail(image, compiled, case, evidence)
    key = (tail.load(note.PROGRAM + 0x35, 1) + tail.load(note.PROGRAM + 0x36, 1)) // 2
    runtime_input = tail
    if overwrite is not None:
        runtime_input = tail.fork(resume=True)
        runtime_input.store(store.address, 2, store.value, overwrite)
    try:
        run, reads = note.note_replay(image, runtime_input, evidence, key, 0x4000, pointers, skip)
    except machine.ReplayStop as exc:
        word_site = evidence["callback"]["word_read"]
        add_site = word_site + image.decode(word_site).size
        if overwrite == 0:
            return (exc.reason, exc.site, exc.target) == ("unknown register read", add_site, machine.A0) and any(
                a.site == word_site and read_covers(a, store.address) and a.known_bits == 0 for a in exc.accesses)
        raise
    if overwrite == 0:
        return False
    anchored = note.word_consumed(run, reads, store, evidence)
    numeric = note.numeric_word_match(run, reads, store, evidence)
    writes = []
    if on_copy is not None:
        run.register_observer = lambda register, site: writes.append((register, site))
    address_register = run.read_register(machine.A0)
    consumed_trace = (*trace(compiled), *trace(tail), *trace(run))
    reached = []
    stop = None
    site = run.site + image.decode(run.site).size
    transfer = None
    # Follow only the callback's bounded local decisions, stopping at its
    # first call or jump. No extra scratch cells are initialized here.
    for _ in range(24):
        insn = image.decode(site)
        if insn is None or note.cpu.operation(insn) in {"jmp", "rts"}:
            stop = ("control flow boundary", site, None)
            break
        try:
            if note.cpu.operation(insn) in note.cpu.CALLS:
                run.site = site
                target = note.cpu.branch_target(insn)
                if target is None:
                    target = run.address(insn, insn.operands[0])
                if image.decode(target) is None:
                    raise machine.ReplayStop("call target outside decoded code", site, target)
                transfer = (site, target, run.read_register(machine.A0))
                stop = ("resolved call boundary", site, target)
                break
            following = run.step(insn)
        except machine.ReplayStop as exc:
            stop = (exc.reason, exc.site, exc.target)
            break
        reached.append((insn.address, run.registers[machine.A0], run.register_known.get(machine.A0, 0)))
        site = following
    at_transfer = len(writes)
    inspect = None
    if on_copy is not None:
        inspect = lambda following: on_copy(image, run, anchored, transfer, reached, at_transfer, writes, following)
    callee = first_callee_use(image, run, transfer, inspect) if transfer else (None, "no resolved call")
    return dict(store=store.value, a0=address_register, anchored=anchored, numeric=numeric,
                trace=(*consumed_trace, *trace(run)), reached=reached, frontier=stop, transfer=transfer,
                callee=callee,
                dsp_tag_only=only_tags, reads=(*compiled.accesses, *tail.accesses, *run.accesses))


def choose_witnesses(cases):
    selected = []
    for partition in ("anchor", "discovery", "holdout"):
        for case in cases:
            if (case["partition"] == partition and all(case["program"] != x["program"] and case["length"] != x["length"]
                                                      for x in selected)):
                selected.append(case)
                break
        else:
            raise ValueError("missing independent witness for " + partition)
    return selected


def other_sample(image, target, groups, *, distinguish_sign=False):
    current = image.read(target, 1)[0]
    fallback = None
    for label, addresses in groups:
        for address in addresses:
            value = image.read(address, 1)[0]
            if value != current:
                if not distinguish_sign or (value ^ current) & 128:
                    return value, label
                if fallback is None:
                    fallback = (value, label)
    return fallback or (current ^ (128 if distinguish_sign else 1), "synthetic_bit_control")


def historical(directory):
    catalog = json.loads((ROOT / "coordination/results/PC1X-059/historical-observations.json").read_bytes())
    row, = [case for case in catalog["observations"] if case["case"] == "filter_coarse"]
    before, after = row["before_sha256"], row["after_sha256"]
    files = sorted(directory.glob("PC1X-*.syx"))
    matched = [(path, note.alignment.sha(path.read_bytes())) for path in files]
    matched = [(path, digest) for path, digest in matched if digest in (before, after)]
    if [digest for _, digest in matched] != [before, after, before]:
        raise ValueError("expected the historical baseline, variant and restored frame")
    a, b, restored = [sample(dict(path=p.name, sha256=d, codec="pc1x_observed_form1",
                                   bytes=1419, body_bytes=1218, program="Solar Lead", slot="User001",
                                   os="1.01", layer=0, algorithm="UNKNOWN", timestamp=None), directory)
                      for p, d in matched]
    diff = [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
    if diff != row["decoded_offsets"] or a != restored:
        raise ValueError("historical isolation or rollback did not reproduce")
    return dict(os_version_reported="1.01", decoded_offsets=diff, restored_byte_identical=True,
                raw_sha256=[before, after, before], semantic_observations=0)


def investigate(archive, provenance, memory, prior):
    if note.alignment.sha(prior) != PIN:
        raise ValueError("expected the pinned PC1X-068 output")
    accepted = {(row["case"]["program"], row["case"]["block"])
                for row in json.loads(prior)["witnesses"] if row.get("word_consumed")}
    details = note.board.verify_provenance(provenance)["details"]
    memmap = note.probe.verify_memory_map(memory)
    _, evidence = note.probe.investigate(archive, provenance, memory)
    image = note.load_image(archive, details)
    cases = list(note.layer_cases(image, details, evidence))
    selected = choose_witnesses([c for c in cases if (c["program"], c["block"]) in accepted])
    seed, _ = note.directory_storage(image, details, sorted({c["rom"] for c in cases}))
    first = memmap["slot_table"][0] - memmap["startup"]["a5"]
    args = (evidence, note.installed_handlers(details), first, seed,
            note.boot_pointers(image, details), note.layer_skip_site(image, evidence))
    rows = []
    for case in selected:
        start = case["rom"]
        block = start + case["block"]
        descriptor = block + 32
        algorithm = image.read(descriptor - 2, 1)[0]
        peers = [c for c in cases if image.read(c["rom"] + c["block"] + 30, 1)[0] == algorithm]
        baseline = replay(image, case, *args)
        stable = baseline == replay(image, case, *args)
        overwritten = replay(image, case, *args, overwrite=machine.mask(2))
        row = dict(partition=case["partition"], program=case["program"], layer_offset=case["layer"],
                   algorithm_candidate=algorithm, baseline_repeated=stable, anchored=baseline["anchored"],
                   dsp_tag_only=baseline["dsp_tag_only"], frontier=baseline["frontier"], reached=baseline["reached"],
                   transfer=baseline["transfer"], callee=baseline["callee"],
                   identical_overwrite_rejected=overwritten["numeric"] and not overwritten["anchored"],
                   unknown_word_rejected=replay(image, case, *args, overwrite=0), variants={})
        inputs = [start + offset for offset in case["inputs"]]
        for label, address in zip(("coarse", "adjacent", "word_first", "word_second"),
                                  (descriptor + 2, descriptor + 3, *inputs), strict=True):
            relative = address - block
            value, source = other_sample(image, address, (
                ("same_candidate_context", (c["rom"] + c["block"] + relative for c in peers)),
                ("other_candidate_context", (c["rom"] + c["block"] + relative for c in cases)),
            ), distinguish_sign=label.startswith("word_"))
            changed = variant(image, address, value, (start, start + case["length"]))
            adjusted = dict(case, signed_word=signed_word(changed, case, evidence))
            run = replay(changed, adjusted, *args)
            expected_a0 = note.mem.signed(run["store"], 16) + evidence["callback"]["signed_offset"]
            unsigned = (100 * changed.read(inputs[0], 1)[0] + changed.read(inputs[1], 1)[0]) & 65535
            row["variants"][label] = dict(
                value=value, original=image.read(address, 1)[0], sample_source=source,
                baseline_reads_byte=sum(read_covers(a, address) for a in baseline["reads"]),
                variant_reads_byte=sum(read_covers(a, address) for a in run["reads"]),
                same_trace=run["trace"] == baseline["trace"],
                same_frontier=run["frontier"] == baseline["frontier"],
                call_a0_changed=bool(run["transfer"] and baseline["transfer"]
                                     and run["transfer"][:2] == baseline["transfer"][:2]
                                     and run["transfer"][2] != baseline["transfer"][2]),
                callee_value_changed=bool(run["callee"][0] and baseline["callee"][0]
                                          and run["callee"][0][0] == baseline["callee"][0][0]
                                          and run["callee"][0][1] != baseline["callee"][0][1]),
                anchored=run["anchored"], a0_delta=run["a0"] - baseline["a0"],
                signed_codec_matches=(run["store"] == adjusted["signed_word"] & 65535
                                      and run["a0"] == expected_a0 & machine.mask(4)),
                unsigned_codec_matches=run["store"] == unsigned,
                word_before=baseline["store"], word_after=run["store"],
                reached=run["reached"])
        rows.append(row)
    summary = dict(
        os_version="2.02", witnesses=len(rows), algorithm_candidate_contexts=len({r["algorithm_candidate"] for r in rows}),
        repeated_baselines=sum(r["baseline_repeated"] and r["anchored"] for r in rows),
        overwrite_rejected=sum(r["identical_overwrite_rejected"] for r in rows),
        unknown_word_rejected=sum(r["unknown_word_rejected"] for r in rows),
        continuations=sorted(Counter((r["frontier"][0] if r["frontier"] else "budget") for r in rows).items()),
        continuation_steps=sorted(Counter(len(r["reached"]) for r in rows).items()),
        callee_frontiers=dict(Counter(r["callee"][1] for r in rows)),
        variants={label: dict(reads=sum(r["variants"][label]["variant_reads_byte"] for r in rows),
                              trace_unchanged=sum(r["variants"][label]["same_trace"] for r in rows),
                              frontier_unchanged=sum(r["variants"][label]["same_frontier"] for r in rows),
                              call_a0_changed=sum(r["variants"][label]["call_a0_changed"] for r in rows),
                              callee_value_changed=sum(r["variants"][label]["callee_value_changed"] for r in rows),
                              anchored=sum(r["variants"][label]["anchored"] for r in rows),
                              sample_sources=dict(Counter(r["variants"][label]["sample_source"] for r in rows)),
                              signed_codec_matches=sum(r["variants"][label]["signed_codec_matches"] for r in rows),
                              unsigned_codec_matches=sum(r["variants"][label]["unsigned_codec_matches"] for r in rows),
                              a0_changed=sum(r["variants"][label]["a0_delta"] != 0 for r in rows))
                  for label in rows[0]["variants"]},
        verified_semantic_fields=0, writable_fields=0,
    )
    return summary, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "provenance", "memory", "prior"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--local-output", type=Path)
    parser.add_argument("--historical", type=Path, required=True, help="existing folder with PC1X OS 1.01 frames")
    args = parser.parse_args()
    inputs = (args.archive, args.provenance, args.memory, args.prior)
    try:
        if args.local_output:
            new_output(args.local_output, private=True, inputs=inputs)
        summary, rows = investigate(args.archive, *(p.read_bytes() for p in inputs[1:]))
        summary["historical_user_readback"] = historical(args.historical)
        if args.local_output:
            write_json(args.local_output, rows, private=True, inputs=inputs)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
