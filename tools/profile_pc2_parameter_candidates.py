#!/usr/bin/env python3
"""Statistical comparison of verified PC2 object payloads to identify candidate
field offsets (no parameter semantics inferred and no MIDI emitted).
"""
from __future__ import annotations
import argparse
from collections import Counter
import itertools
import json
from pathlib import Path
from decode_pc2_program_objects import parse_program, COMMON_LENGTH, LAYER_LENGTH
from inspect_pc2_program_wire import get_messages
from analyze_pc2_examples import download

URL = "https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"


def changed_ranges(indices: list[int]) -> list[list[int]]:
    if not indices:
        return []
    blocks = [[indices[0], indices[0]]]
    for i in indices[1:]:
        if i == blocks[-1][1]+1:
            blocks[-1][1]=i
        else:
            blocks.append([i,i])
    return blocks


def closest_pairs(programs: list[dict], count: int = 20) -> list[dict]:
    matches=[]
    for a,b in itertools.combinations(programs,2):
        if len(a["data"])!=len(b["data"]):
            continue
        changes=[i for i,(x,y) in enumerate(zip(a["data"],b["data"])) if x!=y]
        matches.append({
            "first_program":a["name"], "second_program":b["name"],
            "size":len(a["data"]),
            "different_bytes":len(changes),
            "difference_fraction":round(len(changes)/len(a["data"]),4),
            "first_changed_offsets":changes[:64],
            "changed_ranges":changed_ranges(changes)[:35],
            "candidate_common_prefix_changes":sum(x<COMMON_LENGTH for x in changes),
            "candidate_layer_section_changes":sum(x>=COMMON_LENGTH for x in changes),
        })
    return sorted(matches,key=lambda m:(m["different_bytes"],m["size"]))[:count]


def variability_summary(programs: list[dict]) -> dict:
    # The 290+232*n model is size-evidenced but record start not yet proven.
    model=[p for p in programs if (p["size"]-COMMON_LENGTH)%LAYER_LENGTH==0 and
           1 <= (p["size"]-COMMON_LENGTH)//LAYER_LENGTH <=4]
    if not model:
        return {"model_objects":0}
    common=[p["data"][:COMMON_LENGTH] for p in model]
    candidate_layers=[]
    for p in model:
        n=(p["size"]-COMMON_LENGTH)//LAYER_LENGTH
        candidate_layers.extend(p["data"][COMMON_LENGTH+j*LAYER_LENGTH:
                                          COMMON_LENGTH+(j+1)*LAYER_LENGTH] for j in range(n))
    def stats(blocks):
        report=[]
        for offset in range(len(blocks[0])):
            frequency=Counter(b[offset] for b in blocks)
            most=frequency.most_common(1)[0]
            report.append({
                "offset":offset,"distinct":len(frequency),
                "dominant_pct":round(100*most[1]/len(blocks),1),
                "zero_pct":round(100*frequency[0]/len(blocks),1),
            })
        return {
            "observations":len(blocks),
            "constant_byte_count":sum(f["distinct"]==1 for f in report),
            "highly_variable_positions":[f for f in sorted(
                report,key=lambda x:-x["distinct"])[:30]],
            "highly_stable_nonzero_positions":[f for f in report
                if f["distinct"]<=3 and f["zero_pct"]<10][:40],
        }
    return {"size_model":"290 + (232 * N), N=1..4; offset 290 is provisional",
            "model_objects":len(model),
            "common_prefix_290":stats(common),
            "candidate_layer_232":stats(candidate_layers)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    bank=[parse_program(m) for m in get_messages(download(URL))]
    report={
        "status":"candidate field offsets only, no labels proven",
        "source":"Kurzweil official PC2 GMRAM.zip",
        "programs":len(bank),
        "closest_same_size_program_pairs":closest_pairs(bank),
        "structural_variability":variability_summary(bank),
        "warning":"Differences can reflect unrelated parameters or patch metadata; this is not yet an oscillator/filter mapping."
    }
    out=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(out,encoding="utf-8")
    else:print(out)


if __name__=="__main__":
    main()
