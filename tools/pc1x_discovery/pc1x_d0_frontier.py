"""Follow the pinned OS 2.02 D0 witness through its first signed decision."""

import argparse
from collections import Counter
import json
from pathlib import Path

from capstone import m68k as m

from . import pc1x_parameter_gate as gate
from . import pc1x_note_on_consumer as note
from . import cpu32_layer_replay as cpu
from .local_output import new_output, write_json

PIN = "63bf147f6bfa1256e3af93c09f4710dd6dcc855e4e323b407418eb7338c877e5"


def is_reg(operand, register):
    return operand.type == m.M68K_OP_REG and operand.reg == register


def origin_verified(image, run, anchored, transfer, reached, at_transfer, writes):
    if not anchored or (transfer[0], "jsr", transfer[1]) not in run.transfers:
        return False
    sites = [site for reg, site in writes[:at_transfer] if reg == cpu.A0]
    insns = [image.decode(site) for site in sites]
    if [i.mnemonic for i in insns] != ["adda.w", "adda.l", "adda.w"]:
        return False
    initial, long_add, short_add = insns
    prior = {site for site, _, known in reached if known == cpu.mask(4)}
    if (not set(sites) <= prior
            or not all(is_reg(i.operands[1], cpu.A0) for i in insns)
            or not note.probe.runtime.relative(initial.operands[0], cpu.A4, 0x50)
            or not all(is_reg(i.operands[0], cpu.D0) for i in (long_add, short_add))):
        return False
    before_copy = writes[at_transfer:]
    return (not any(reg == cpu.A0 for reg, _ in before_copy)
            and bool(before_copy) and before_copy[-1] == (cpu.D0, run.site))


def threshold(image, original, following, *, control=None, on_fallthrough=None):
    run = original.fork(resume=True)
    writes = []
    run.register_observer = lambda reg, site: writes.append((reg, site))
    steps = []
    site = following
    for name in ("suba.w", "exg.l", "tst.l", "blt.b"):
        insn = image.decode(site)
        if insn is None or insn.mnemonic != name:
            return {"state": "unexpected instruction", "site": site}
        steps.append(insn)
        site += insn.size
    sub, swap, test, branch = steps
    if (not note.probe.post_increment(sub.operands[0], cpu.A1)
            or not is_reg(sub.operands[1], cpu.A0)
            or {op.reg for op in swap.operands if op.type == m.M68K_OP_REG} != {cpu.A0, cpu.D0}
            or not is_reg(test.operands[0], cpu.D0)):
        return {"state": "unexpected operands", "site": following}
    try:
        input_value = run.read_register(cpu.D0)
        if run.read_register(cpu.A0) != input_value:
            return {"state": "copy mismatch", "site": following}
        cursor = run.read_register(cpu.A1)
        run.step(sub)
        operand, = run.accesses
        if (operand.kind, operand.address, operand.width, operand.known_bits) != ("read", cursor, 2, 65535):
            return {"state": "unverified threshold read", "site": sub.address}
        if run.inside_scratch(cursor, 2) or image.read(cursor, 2) != operand.value.to_bytes(2, "big"):
            return {"state": "threshold not rooted in image", "site": sub.address}
        run.step(swap)
        value = run.read_register(cpu.D0)
        expected = (input_value - note.mem.signed(operand.value, 16)) & cpu.mask(4)
        if value != expected or writes[-2:] != [(swap.operands[0].reg, swap.address),
                                               (swap.operands[1].reg, swap.address)]:
            return {"state": "exchange provenance mismatch", "site": swap.address}
        writer = len(writes)
        if control in {"equal", "unknown"}:
            run.site = test.address
            run.write_destination((True, cpu.D0), 4, value, 0 if control == "unknown" else cpu.mask(4))
        run.step(test)
        target = run.step(branch)
        if len(writes) != writer:
            return {"state": "wrong D0 origin", "site": test.address}
        if target != (note.cpu.branch_target(branch) if note.mem.signed(value, 32) < 0 else branch.address + branch.size):
            return {"state": "branch discordance", "site": branch.address}
        result = dict(state="verified", input=input_value, threshold=note.mem.signed(operand.value, 16),
                      difference=note.mem.signed(value, 32), branch=target, site=branch.address,
                      threshold_address=cursor)
        if on_fallthrough is not None and target == branch.address + branch.size:
            on_fallthrough(image, run, result)
        return result
    except cpu.ReplayStop as exc:
        return {"state": exc.reason, "site": exc.site}


def investigate(archive, provenance, memory, old_068, old_069, *, on_fallthrough=None):
    if note.alignment.sha(old_068) != gate.PIN or note.alignment.sha(old_069) != PIN:
        raise ValueError("expected pinned PC1X-068 and PC1X-069 artifacts")
    details = note.board.verify_provenance(provenance)["details"]
    memmap = note.probe.verify_memory_map(memory)
    _, evidence = note.probe.investigate(archive, provenance, memory)
    image = note.load_image(archive, details)
    cases = list(note.layer_cases(image, details, evidence))
    verified_068 = {(r["case"]["program"], r["case"]["block"]) for r in json.loads(old_068)["witnesses"]
                    if r.get("word_consumed")}
    selected = gate.choose_witnesses([c for c in cases if (c["program"], c["block"]) in verified_068])
    seed, _ = note.directory_storage(image, details, sorted({case["rom"] for case in cases}))
    first = memmap["slot_table"][0] - memmap["startup"]["a5"]
    args = (evidence, note.installed_handlers(details), first, seed, note.boot_pointers(image, details),
            note.layer_skip_site(image, evidence))
    rows = []
    for old, case in zip(json.loads(old_069), selected, strict=True):
        if (old["partition"], old["program"], old["layer_offset"]) != (case["partition"], case["program"], case["layer"]):
            raise ValueError("witness selection disagrees with PC1X-069")
        results = {}
        for label, offset in zip(("baseline", "word_first", "word_second"), (None, *case["inputs"]), strict=True):
            active = image
            if offset is not None:
                start = case["rom"]
                active = gate.variant(image, start + offset, old["variants"][label]["value"],
                                      (start, start + case["length"]))
            updated = dict(case, signed_word=gate.signed_word(active, case, evidence))
            def inspect(img, run, anchored, transfer, reached, at_transfer, writes, following):
                pinned_value = old["transfer"][2] if label == "baseline" else old["variants"][label]["reached"][-1][1]
                if (tuple(old["transfer"][:2]) != transfer[:2] or old["callee"][0][0] != run.site
                        or transfer[2] != pinned_value):
                    results[label] = {"state": "frontier mismatch"}
                elif origin_verified(img, run, anchored, transfer, reached, at_transfer, writes):
                    observer = None
                    if on_fallthrough is not None:
                        observer = lambda image, state, result: on_fallthrough(
                            case["partition"], label, image, state, result)
                    results[label] = threshold(img, run, following, on_fallthrough=observer)
                    if label == "baseline":
                        results["equal"] = threshold(img, run, following, control="equal")
                        results["unknown"] = threshold(img, run, following, control="unknown")
                else:
                    results[label] = {"state": "unverified input origin"}
            gate.replay(active, updated, *args, on_copy=inspect)
        rows.append(dict(partition=case["partition"], results=results,
                         sources={k: old["variants"][k]["sample_source"] for k in ("word_first", "word_second")}))
    variants = {}
    for label in ("baseline", "word_first", "word_second", "equal", "unknown"):
        counts = Counter(row["results"].get(label, {}).get("state", "frontier not reached") for row in rows)
        variants[label] = dict(states=dict(counts), negative_residual=sum(
            row["results"].get(label, {}).get("difference", 0) < 0 for row in rows))
        if label.startswith("word_"):
            variants[label]["branch_changes"] = sum(
                all(row["results"].get(k, {}).get("state") == "verified" for k in ("baseline", label))
                and row["results"][label]["branch"] != row["results"]["baseline"]["branch"] for row in rows)
            variants[label]["sample_sources"] = dict(Counter(row["sources"][label] for row in rows))
            comparisons = [(r["results"]["baseline"], r["results"][label]) for r in rows
                           if all(r["results"].get(k, {}).get("state") == "verified" for k in ("baseline", label))]
            variants[label]["same_rom_threshold"] = sum(
                (a["threshold_address"], a["threshold"]) == (b["threshold_address"], b["threshold"]) for a, b in comparisons)
            variants[label]["residual_changes"] = sum(a["difference"] != b["difference"] for a, b in comparisons)
    return dict(os_version="2.02", witnesses=len(rows), variants=variants,
                sonic_interpretations_verified=0, writable_fields=0), rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "provenance", "memory", "prior_068", "prior_069"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--local-output", type=Path)
    args = parser.parse_args()
    inputs = (args.archive, args.provenance, args.memory, args.prior_068, args.prior_069)
    try:
        if args.local_output:
            new_output(args.local_output, private=True, inputs=inputs)
        summary, detail = investigate(inputs[0], *(p.read_bytes() for p in inputs[1:]))
        if args.local_output:
            write_json(args.local_output, detail, private=True, inputs=inputs)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
