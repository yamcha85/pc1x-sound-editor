import json
import unittest
from pathlib import Path

DATA = json.loads(Path(__file__).with_name("inspection-index.json").read_text(encoding="utf-8"))
ROWS = DATA["records"]

def select(bank=None, program=None, factory=False):
    return [r for r in ROWS if r["context"]["type"] == "program_dependent" or (
        factory is True and r["context"]["bank"] == bank and r["context"]["program"] == program)]

class InspectionIndexTest(unittest.TestCase):
    def test_unique(self):
        self.assertEqual(len(ROWS), 27)
        self.assertEqual(len({r["id"] for r in ROWS}), 27)
    def test_readonly(self):
        for r in ROWS:
            self.assertIs(r["write_authorized"], False)
            self.assertIs(r["device_read_verified"], False)
            self.assertIsNone(r["binary_offset"])
            self.assertIsNone(r["os"])
    def test_scope(self):
        for bank, program, factory, count in [(0,"000",True,9),(0,"080",True,9),(1,"080",True,5),(0,"080",False,5),(None,None,False,5)]:
            self.assertEqual(len(select(bank,program,factory)), count)

if __name__ == "__main__":
    unittest.main()
