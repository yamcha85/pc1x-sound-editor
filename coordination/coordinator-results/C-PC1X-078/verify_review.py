#!/usr/bin/env python3
"""Independent read-only verification of the scoped PC1X-162 FX evidence."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from tools.decode_pc1x_fx_observed import decode  # noqa: E402
from tools.pc1x_discovery.engine import decode_observed_program  # noqa: E402
from tools.pc1x_discovery.preset_alignment import PIANO_SHA256  # noqa: E402
from tools.verify_program_identity import CONTEXT, verify  # noqa: E402

AUDIT_SHA256 = "b8e6f00302db5e7d986e2dae531786de85143cd46aa756a6e7d1bd01976fe1c1"
CHAINS_SHA256 = "3bdb57994427fe6540160b71dfa99b17ad540fcbc56b583a91d714bc5ab6ac6f"
README_SHA256 = "06b1c11285a4d5fe8a5bd21d2317d7ce0c7cda1d14d13a37cfc9b27778c9a071"
MANUAL_SHA256 = "ab25937c023d78c38f5e416b0a286b2ad7d8f43f0f7d8927a30fccd334670bed"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, expected_hash):
    raw = path.read_bytes()
    assert digest(raw) == expected_hash, str(path)
    return json.loads(raw)


def changes(left, right):
    return [dict(offset=index, before=before, after=after)
            for index, (before, after) in enumerate(zip(left, right, strict=True))
            if before != after]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--captures", type=Path,
                        default=ROOT.parent / "Kurz" / "research" / "captures")
    parser.add_argument("--manual", type=Path,
                        default=ROOT.parent / "Kurz" / "tmp" / "manual" / "PC1_Manual_Rev_B_Ver4.txt")
    args = parser.parse_args()
    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    audit = load(research / "PC1X-152" / "audit-final.json", AUDIT_SHA256)
    chains = load(research / "PC1X-152" / "chains.json", CHAINS_SHA256)

    readme_path = args.captures / "2026-11-09-fx" / "README.md"
    assert digest(readme_path.read_bytes()) == README_SHA256
    readme = readme_path.read_text(encoding="utf-8")
    for annotation in ("1794249071120 | FX-A 102 4-Tap Delay",
                       "1794249098799 | FX-A 335 Synth Distortion",
                       "1794249120478 | ritorno FX-A 200 Basic Chorus Delay",
                       "1794249428082 | FX-A 200, Mix Chorus 50%, Mix Delay 38%"):
        assert annotation in readme
    assert digest(args.manual.read_bytes()) == MANUAL_SHA256
    manual = args.manual.read_text(encoding="utf-8", errors="strict")
    for entry in ("102   4-Tap Delay", "200   BasicChorusDelay", "335   Synth Distortion"):
        assert entry in manual

    decoded = {}
    raw_cache = {}

    def decode_chain(index):
        chain = chains[index]
        comparison = audit["comparisons"][index]
        frames = []
        for role in ("baseline", "variant", "restore"):
            relative = chain[role]
            raw = raw_cache.setdefault(relative, (args.captures / relative).read_bytes())
            assert digest(raw) == comparison["hashes"][len(frames)]
            assert verify(raw, digest(raw), CONTEXT)["status"] == "PASS"
            name, body = decode_observed_program(
                raw, allow_attested_selector=digest(raw) == PIANO_SHA256
            )
            assert name == "Solar Lead" and len(body) == 1218
            frames.append((raw, body))
            decoded[relative] = body
        expected_delta = [dict(offset=row["offset"], before=row["before"], after=row["after"])
                          for row in comparison["body_changes"]]
        assert changes(frames[0][1], frames[1][1]) == expected_delta
        expected_restore = comparison["restore_body_changes"]
        assert changes(frames[0][1], frames[2][1]) == expected_restore
        assert comparison["frame_changes"] == changes(frames[0][0], frames[1][0])
        assert comparison["restore_frame_changes"] == changes(frames[0][0], frames[2][0])
        return chain, comparison, frames

    expected = {
        27: (102, [42, 43, 45, 56, 57, 58, 59], False),
        28: (335, [43, 44, 45, 56, 57, 58, 59], False),
        31: (335, [43, 44, 45, 56, 57, 58, 59], True),
    }
    identifiers = (102, 200, 335)
    for index, (variant_id, expected_offsets, final_restore) in expected.items():
        _, comparison, frames = decode_chain(index)
        baseline, variant, restored = frames
        assert int.from_bytes(baseline[1][44:46], "big") == 200
        assert int.from_bytes(variant[1][44:46], "big") == variant_id
        assert int.from_bytes(restored[1][44:46], "big") == 200
        actual_offsets = [row["offset"] for row in comparison["body_changes"]]
        assert actual_offsets == expected_offsets
        for raw, body in frames:
            assert int.from_bytes(body[44:46], "little") not in identifiers
            assert int.from_bytes(body[43:45], "big") not in identifiers
        if final_restore:
            assert baseline[0] == restored[0] and comparison["status"] == "restore_exact"
        else:
            assert baseline[0] != restored[0] and comparison["status"] == "restore_nonidentical"
            assert changes(baseline[1], restored[1]) == [
                dict(offset=56, before=50, after=100),
                dict(offset=58, before=38, after=30),
            ]

    for index, effect_id in ((23, 17), (24, 21)):
        _, comparison, frames = decode_chain(index)
        baseline, variant, restored = frames
        assert variant[1][49] == effect_id
        assert int.from_bytes(baseline[1][44:46], "big") == 200
        assert int.from_bytes(variant[1][44:46], "big") == 200
        assert baseline[0] == restored[0] and comparison["status"] == "restore_exact"

    context = dict(program="Solar Lead", slot="User 001", effect="FX-A selection",
                   os_reported="1.01", provenance="historical panel session", restore_exact=True)
    for raw, label in ((102, "4-Tap Delay"), (200, "Basic Chorus Delay"), (335, "Synth Distortion")):
        result = decode("fxa_selection_candidate", raw, context)
        assert result == {"raw": raw, "status": "observed_in_declared_context",
                          "label": label, "editing_authorized": False}
    for raw in (-1, 65536, True):
        try:
            decode("fxa_selection_candidate", raw, context)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid raw accepted")
    for raw in (79, 256, 65535):
        assert decode("fxa_selection_candidate", raw, context)["status"] == "unverified"
    for key, value in (("effect", "FX-B 18 Sax Chamber"), ("os_reported", "UNKNOWN"),
                       ("provenance", ""), ("restore_exact", False)):
        assert decode("fxa_selection_candidate", 200, dict(context, **{key: value}))["status"] == "unverified"
    mix_context = dict(context, effect="FX-A 200 Basic Chorus Delay")
    assert decode("fxa_basic_chorus_delay_mix_chorus", 256, mix_context)["status"] == "unverified"

    unique_hashes = len({row["sha256"] for row in audit["records"] if row["path"] in decoded})
    assert unique_hashes == 6
    print(json.dumps({
        "status": "PASS",
        "chains_decoded": 5,
        "chain_frames_verified": 15,
        "unique_frame_hashes": unique_hashes,
        "selector_points": [102, 200, 335],
        "initial_restore_exact": False,
        "final_restore_exact": True,
        "fxb_negative_controls": 2,
        "editing_authorized": False,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
