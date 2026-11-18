import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

class OverlapTest(unittest.TestCase):
    def test_projection(self):
        atlas = json.loads((ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json").read_text())
        matrix = json.loads((ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json").read_text())
        report = json.loads((HERE / "overlap.json").read_text())
        fields = atlas["fields"]
        self.assertEqual(len(fields), 56)
        self.assertEqual(matrix["general_android_write_allowlist"], [])
        by_id = {f["id"]: f for f in matrix["fields"]}
        occupied = set()
        for f in fields:
            span = set(range(f["relative_offset"], f["relative_offset"] + f["width_bytes"]))
            self.assertFalse(occupied & span)
            occupied |= span
        self.assertEqual(len(occupied), 58)
        for layer in range(4):
            rows = []
            for f in fields:
                b = 290 + layer * 232 + f["relative_offset"]
                p = [8*b//7, (8*(b+f["width_bytes"])-1)//7]
                self.assertEqual(by_id[f["id"]]["projected_offsets"][layer]["packed_data_relative_bytes"], p)
                rows.append((f["id"], p))
            pairs = [[a, b] for i, (a, x) in enumerate(rows) for b, y in rows[i+1:] if x[0] <= y[1] and y[0] <= x[1]]
            self.assertEqual(pairs, report["groups"][layer]["pairs"])
            self.assertEqual(len(pairs), [37,34,33,34][layer])

if __name__ == "__main__":
    unittest.main()
