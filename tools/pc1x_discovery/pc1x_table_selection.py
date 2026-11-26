"""Replay the proved BLT fallthrough only as far as the first table coordinate."""

import argparse
from collections import Counter
import json
from pathlib import Path

from capstone import m68k as m

from . import cpu32_layer_replay as cpu
from . import pc1x_d0_frontier as prior
from . import pc1x_note_on_consumer as note
from .local_output import new_output, write_json

PIN = "f92b83f360aac25c3382a80b18643381773b3755a7143b45707c44416b3e3e4f"
D1 = m.M68K_REG_D1


def operands_match(steps):
    div, cmp, _, mul, clear, get_selector, double, index, offset, coordinate = steps
    reg = prior.is_reg
    return (
        all(note.probe.post_increment(i.operands[0], cpu.A1) and reg(i.operands[1], cpu.D0)
            for i in (div, cmp, mul))
        and reg(clear.operands[0], D1)
        and note.probe.runtime.relative(get_selector.operands[0], cpu.A4, 0x4d)
        and reg(get_selector.operands[1], D1)
        and all(reg(operand, D1) for operand in double.operands)
        and reg(index.operands[0], D1) and reg(index.operands[1], cpu.A1)
        and note.probe.runtime.indirect(offset.operands[0], cpu.A1)
        and reg(offset.operands[1], cpu.A1)
        and reg(coordinate.operands[0], cpu.D0) and reg(coordinate.operands[1], cpu.A1)
    )


def owning_record(records, address, width=1):
    return next((row for row in records
                 if row["address"] <= address and address + width <= row["address"] + row["size"]), None)


def replay_coordinate(image, original, threshold, records, *, control=None):
    run = original.fork(resume=True)
    sites = []
    run.register_observer = lambda reg, site: sites.append((reg, site))
    steps = []
    site = threshold["branch"]
    for name in ("divs.w", "cmp.w", "bgt.b", "muls.w", "clr.w", "move.b",
                 "add.w", "adda.w", "adda.w", "adda.l"):
        insn = image.decode(site)
        if insn is None or insn.mnemonic != name:
            return dict(state="unexpected instruction", site=site)
        steps.append(insn)
        site += insn.size
    if not operands_match(steps):
        return dict(state="unexpected operands", site=threshold["branch"])
    div, cmp, branch, mul, _, selector, _, index, jump, coordinate = steps
    try:
        cursor = run.read_register(cpu.A1)
        object_ = owning_record(records, threshold["threshold_address"], 2)
        if cursor != threshold["threshold_address"] + 2 or object_ is None:
            return dict(state="unbounded table header", site=div.address)
        if control is not None:
            run.site = div.address
            run.write_destination((True, cpu.D0), 4, run.read_register(cpu.D0),
                                  0 if control == "unknown" else cpu.mask(4))
        wrong_writer = bool(sites)
        run.step(div)
        if wrong_writer:
            return dict(state="wrong D0 origin", site=div.address)
        quotient = note.mem.signed(run.read_register(cpu.D0, 2), 16)
        run.step(cmp)
        bound = note.mem.signed(run.accesses[-1].value, 16)
        if run.step(branch) != mul.address:
            return dict(state="quotient exceeds bound", site=branch.address)
        for insn in steps[3:-1]:
            run.step(insn)
        displacement = note.mem.signed(run.read_register(cpu.D0), 32)
        base = run.read_register(cpu.A1)
        run.step(coordinate)
        address = run.read_register(cpu.A1)
        by_site = {a.site: a for a in run.accesses if a.kind == "read"}
        rom_words = [by_site[i.address] for i in (div, cmp, mul, jump)]
        if any(a.width != 2 or a.known_bits != 65535 or run.inside_scratch(a.address, 2)
               or owning_record(records, a.address, 2) != object_
               or image.read(a.address, 2) != a.value.to_bytes(2, "big") for a in rom_words):
            return dict(state="unverified ROM table metadata", site=coordinate.address)
        divisor, _, stride, offset = (note.mem.signed(a.value, 16) for a in rom_words)
        selected = by_site[selector.address]
        if (selected.width != 1 or selected.known_bits != 255
                or not run.inside_scratch(selected.address, 1)
                or (selected.address, selected.value) != (run.read_register(cpu.A4) + 0x4d, run.read_register(D1, 2) // 2)):
            return dict(state="unverified independent selector", site=selector.address)
        if (not (divisor > 0 and stride > 0 and 0 <= quotient <= bound)
                or quotient != threshold["difference"] // divisor
                or rom_words[-1].address != cursor + 6 + 2 * selected.value
                or base != rom_words[-1].address + offset
                or displacement != quotient * stride or address != base + displacement
                or not all(owning_record(records, x) == object_ for x in (base, address))
                or [s for reg, s in sites if reg == cpu.D0] != [div.address, mul.address]
                or [s for reg, s in sites if reg == cpu.A1] != [div.address, cmp.address, mul.address,
                                                              index.address, jump.address, coordinate.address]):
            return dict(state="unverified coordinate or bounds", site=coordinate.address)
        return dict(state="verified", residual=threshold["difference"], quotient=quotient, divisor=divisor,
                    bound=bound, stride=stride, selector=selected.value, offset_cell=rom_words[-1].address,
                    offset_word=offset, base=base, coordinate=address, record=object_["address"],
                    family=object_["family"], displacement=displacement)
    except cpu.ReplayStop as exc:
        if control == "unknown" and (exc.reason, exc.site, exc.target) == ("unknown register read", div.address, cpu.D0):
            return dict(state="unknown residual")
        return dict(state=exc.reason, site=exc.site)


def investigate(archive, provenance, memory, old_068, old_069, old_072):
    if note.alignment.sha(old_072) != PIN:
        raise ValueError("expected the pinned PC1X-072 output")
    pinned = {r["partition"]: r for r in json.loads(old_072)}
    records = note.board.verify_provenance(provenance)["details"]["native_loader"]["factory_objects"]
    results = {partition: {} for partition in pinned}

    def observe(partition, label, image, run, result):
        if result != pinned[partition]["results"][label]:
            raise ValueError("PC1X-072 fallthrough mismatch")
        results[partition][label] = replay_coordinate(image, run, result, records)
        if label == "baseline":
            for control in ("equal", "unknown"):
                results[partition][control] = replay_coordinate(image, run, result, records, control=control)

    _, repeated = prior.investigate(archive, provenance, memory, old_068, old_069, on_fallthrough=observe)
    if repeated != list(pinned.values()):
        raise ValueError("PC1X-072 witness set did not reproduce")
    summary = {}
    for partition, row in results.items():
        group = {label: {"state": v["state"]} for label, v in row.items()}
        baseline = row.get("baseline", {})
        for label in ("word_first", "word_second"):
            v = row.get(label, {})
            if baseline.get("state") == v.get("state") == "verified":
                group[label].update(same_record=v["record"] == baseline["record"],
                                    same_table_base=v["base"] == baseline["base"],
                                    same_selector=v["selector"] == baseline["selector"],
                                    same_quotient=v["quotient"] == baseline["quotient"],
                                    coordinate_changed=v["coordinate"] != baseline["coordinate"])
        summary[partition] = group
    families = Counter(str(r["family"]) for row in results.values() for r in row.values() if "family" in r)
    return dict(os_version="2.02", by_partition=summary, verified_record_families=dict(families),
                semantic_fields_verified=0, writable_fields=0), results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "provenance", "memory", "prior_068", "prior_069", "prior_072"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--local-output", type=Path)
    args = parser.parse_args()
    inputs = (args.archive, args.provenance, args.memory, args.prior_068, args.prior_069, args.prior_072)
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
