#!/usr/bin/env python3
"""Profile keymap-like field at relative layer offset 163 in official PC2 GM Programs.

Scope: independent offline PC2 cross-check for user-reported PC1X OS 1.01
Program at decoded offset 453 (290 + 163). Not a PC1X firmware decoder,
hardware test, SysEx transmitter, or proof of sound-engine execution.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages

GM_URL = "https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
BASE = 290
STRIDE = 232
KEYMAP = 163
FILTER_CANDIDATE = 184

# IDs and names transcribed as short reference facts from official PC2 Musician's Guide
# appendix "PC2 Keymaps"; not a complete library or claim of PC1X OS compatibility.
DOCUMENTED_KEYMAPS = {
    150: "Sine Wave",
    173: "Partials prime",
    174: "Sawtooth Wave",
    175: "Saw Wave Dull",
    176: "Saw Wave Duller",
    177: "Saw Wave Dullest",
    178: "Triangle Wave",
    179: "Square Wave",
    180: "Square Wave Dull",
    181: "Pulse Wave 1/3",
    182: "Buzz Wave",
    183: "Bell Wave",
    184: "Clav Wave",
    200: "Steel String Gtr",
    202: "Clean Elec Gtr",
    203: "Distorted Guitar",
    210: "EBass1 Finger",
    214: "EBass2 Finger",
    215: "EBass Slap",
}
FOCUS = (174, 175, 176, 177, 178, 179, 210, 214, 215)
ANCHOR_PROGRAM_NAMES = (
    "Synth Bass 1", "Synth Brass 1", "Synth Brass 2", "5th Saw Wave",
    "Finger Bass", "Slap Bass 2", "Gtr Fret Noise", "Overdrive Gtr",
)


def records_from_programs(programs: list[dict]) -> list[dict]:
    records = []
    for program in programs:
        data = program["data"]
        n, remainder = divmod(len(data) - BASE, STRIDE)
        if remainder != 0 or not 1 <= n <= 4:
            continue
        for i in range(n):
            start = BASE + STRIDE * i
            segment = data[start:start+STRIDE]
            records.append({
                "name": program["name"],
                "layer": i+1,
                "layer": i+1,
                "byte_162": segment[162],
                "byte_163": segment[KEYMAP],
                "byte_164": segment[164],
                "byte_183": segment[183],
                "byte_184": segment[FILTER_CANDIDATE],
                "byte_185": segment[185],
            })
    return records


def analyze_records(records: list[dict]) -> dict:
    if not records:
        raise ValueError("No candidate PC2 layer records")
    distributions = {}
    for position in (162,163,164,183,184,185):
        values = [r[f"byte_{position}"] for r in records]
        histogram = Counter(values)
        reference_count = sum(v in DOCUMENTED_KEYMAPS for v in values)
        distributions[str(position)] = {
            "distinct_values":len(histogram),
            "hits_in_documented_keymap_subset":reference_count,
            "hits_pct":round(100*reference_count/len(records),2),
            "top_values":[{"id":v,"count":n,
                           "documented_pc2_keymap":DOCUMENTED_KEYMAPS.get(v)}
                          for v,n in histogram.most_common(14)],
        }
    focus = {}
    for number in FOCUS:
        matches = [r for r in records if r["byte_163"]==number]
        focus[str(number)] = {
            "pc2_keymap_name": DOCUMENTED_KEYMAPS.get(number),
            "layer_count": len(matches),
            "example_programs":[{"name":r["name"],"layer":r["layer"],
                                  "byte_184":r["byte_184"]}
                                for r in matches[:14]]
        }
    anchors = {
        name: [{"layer":r["layer"],"field_163":r["byte_163"],
                "documented_keymap_name":DOCUMENTED_KEYMAPS.get(r["byte_163"]),
                "neighbor_162":r["byte_162"],"neighbor_164":r["byte_164"],
                "field_184_unsigned":r["byte_184"],
                "field_184_signed8":r["byte_184"] if r["byte_184"]<128 else r["byte_184"]-256}
               for r in records if r["name"]==name]
        for name in ANCHOR_PROGRAM_NAMES
    }
    return {
        "provenance":"Official PC2 GMRAM Program bank + PC2 Musician's Guide keymap ID appendix",
        "no_device_validation":"This evidence does not show what PC1X synthesizes; references PC2 keymap IDs only.",
        "candidate_layer_records":len(records),
        "layer_model":"290-byte prefix + N * 232-byte records",
        "candidate_keymap_byte": {"absolute_layer1_offset":453, "relative_offset":163},
        "tested_offsets":distributions,
        "known_id_examples":focus,
        "named_program_anchors":anchors,
        "filter_byte_184_interpretation":{
            "what_is_known":"Varies among Programs and PC1X Next external lab changed F4 to 00 with exact dump echo",
            "signed8_example":{"0xf4_unsigned":244, "0xf4_if_twos_complement":-12, "0x00":0},
            "warning":"Signed two's-complement reading is unverified. Do NOT treat -12 as semitones or a filter frequency without independent documentation."
        }
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    programs = [parse_program(m) for m in get_messages(download(GM_URL))]
    report = analyze_records(records_from_programs(programs))
    body=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else:
        print(body)


if __name__=="__main__":
    main()
