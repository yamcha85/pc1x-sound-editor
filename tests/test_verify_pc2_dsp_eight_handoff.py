import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from verify_pc2_dsp_eight_handoff import validate_reference,verify_programs,sha256

EVIDENCE=ROOT/"evidence"/"pc2-dsp-eight-window-handoff-2026-11-13.json"


class TestPC2EightDSPHandoff(unittest.TestCase):
    def test_eight_reported_entries_have_correct_window_shape(self):
        ref=json.loads(EVIDENCE.read_text(encoding="utf-8"))
        validate_reference(ref)
        self.assertEqual(len(ref["entries"]),8)
        keys={(e["program"],e["layer"]) for e in ref["entries"]}
        self.assertEqual(len(keys),8)
        self.assertEqual(len({x["program"] for x in ref["entries"]}),7)
        for entry in ref["entries"]:
            bs=bytes.fromhex(entry["byte_window_hex"])
            self.assertEqual(len(bs),34)
            self.assertEqual([bs[0],bs[16],bs[32],bs[33]],[0x50,0x51,0x52,0x01])
            self.assertEqual(entry["byte183_hex"],f"{bs[1]:02X}")
            self.assertEqual(entry["byte199_hex"],f"{bs[17]:02X}")
            self.assertFalse(entry["dsp_editor_labels_collected"])
            self.assertFalse(entry["pc2_manager_dsp_replacement_tested"])

    def test_synthetic_2_layer_program_both_hashes_and_spans(self):
        blob=bytearray(290+2*232)
        seg1=bytes.fromhex("50 02"+" 00"*14+" 51 0F"+" 00"*14+" 52 01")
        seg2=bytes.fromhex("50 10"+" 00"*14+" 51 3C"+" 00"*14+" 52 01")
        self.assertEqual(len(seg1),34)
        blob[290+182:290+216]=seg1
        blob[522+182:522+216]=seg2
        original=b"\xF0\x01\x02\xF7"
        p={"name":"Synthetic DSP","original":original,"data":bytes(blob),
           "program_id_field":18}
        entries=[]
        for i,segment in enumerate((seg1,seg2),1):
            entries.append({
                "program":"Synthetic DSP","layer":i,
                "frame_sha256":sha256(original),
                "decoded_program_body_sha256":sha256(p["data"]),
                "byte_window_hex":segment.hex(" ").upper(),
                "byte183_hex":f"{segment[1]:02X}",
                "byte199_hex":f"{segment[17]:02X}",
            })
        ref={"entries":entries,"source":{"zip_sha256_reported":sha256(b"zip")}}
        r=verify_programs([p],ref,sha256(b"zip"),strict_handoff=False)
        self.assertEqual(r["program_objects_verified"],1)
        self.assertEqual(r["layer_windows_verified"],2)
        self.assertTrue(r["zip_sha256_same_as_collaborator"])
        self.assertEqual(r["unique_183_codes_in_verified"],2)
        self.assertEqual(r["unique_199_codes_in_verified"],2)
        self.assertTrue(all(x["all_34_relative_window_bytes_verified"] for x in r["outcomes"]))

    def test_reject_corrupted_reported_segment(self):
        blob=bytearray(290+232)
        segment=bytes.fromhex("50 02"+" 00"*14+" 51 3C"+" 00"*14+" 52 01")
        blob[290+182:290+216]=segment
        p={"name":"Synthetic","original":b"f","data":bytes(blob),"program_id_field":1}
        fake=bytearray(segment)
        fake[2]=0x99
        entry={
            "program":"Synthetic","layer":1,
            "frame_sha256":sha256(p["original"]),
            "decoded_program_body_sha256":sha256(p["data"]),
            "byte_window_hex":fake.hex(" ").upper(),
            "byte183_hex":"02","byte199_hex":"3C"
        }
        with self.assertRaises(AssertionError):
            verify_programs([p],{"entries":[entry],
                                  "source":{"zip_sha256_reported":"0"*64}},strict_handoff=False)
        entry["byte_window_hex"]=segment.hex(" ").upper()
        entry["frame_sha256"]="0"*64
        with self.assertRaises(AssertionError):
            verify_programs([p],{"entries":[entry],
                                  "source":{"zip_sha256_reported":"0"*64}},strict_handoff=False)
        entry["frame_sha256"]=sha256(p["original"])
        entry["byte183_hex"]="FF"
        with self.assertRaises(ValueError):
            validate_reference({"entries":[entry]},strict_count=False)

    def test_genuine_report_does_not_claim_editor_proof(self):
        ref=json.loads(EVIDENCE.read_text(encoding="utf-8"))
        self.assertIn("no GUI DSP labels",
                      ref["source"]["local_report_states"])
        self.assertTrue(all(not row["dsp_editor_labels_collected"]
                            for row in ref["entries"]))
        self.assertTrue(any("not confirmed" in note.lower()
                            for note in ref["limitations"]))
        self.assertTrue(all(not row["pc2_manager_dsp_replacement_tested"]
                            for row in ref["entries"]))


if __name__=="__main__":
    unittest.main()
