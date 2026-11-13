import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"tools"))
from decode_pc2_program_objects import parse_program, infer_layer_model, summarize
from probe_sound_engine import encode_stream


def synthetic_message(raw, name="Test", form=1, slot=1):
    size=len(raw)
    header=bytes.fromhex("f0 07 00 78 09 01 0a 01")+bytes([slot,0,size>>7,size&127,0])
    if form==1:
        packed=encode_stream(raw,"msb")
    elif form==0:
        packed=bytes(v for b in raw for v in (b>>4,b&15))
    else:
        packed=bytes([0])*len(raw)
    return header + name.encode("ascii") + b"\x00" + bytes([form]) + packed + b"\x39\xf7"


class TestPC2ProgramDecode(unittest.TestCase):
    def test_bitstream_roundtrip(self):
        raw=bytes((i*137+31)&255 for i in range(522))
        parsed=parse_program(synthetic_message(raw,"Example Piano",1))
        self.assertEqual(parsed["data"],raw)
        self.assertEqual(parsed["form"],1)
        self.assertEqual(parsed["name"],"Example Piano")
        self.assertTrue(parsed["reencode_same_except_padding"])

    def test_nibble_roundtrip(self):
        raw=bytes((i*47+4)&255 for i in range(1306))
        parsed=parse_program(synthetic_message(raw,"Electric",0))
        self.assertEqual(parsed["data"],raw)
        self.assertEqual(parsed["form"],0)

    def test_bad_encoding_rejected(self):
        with self.assertRaises(ValueError):
            parse_program(synthetic_message(b"\x01\x02\x03","Tst",3))

    def test_layer_size_model(self):
        patches=[parse_program(synthetic_message(bytes([n])*size,"Test",1,n))
                 for n,size in enumerate((522,754,986,1218),start=1)]
        r=infer_layer_model(patches)
        self.assertEqual(r["objects_fitting"],4)
        self.assertEqual(r["layer_records_examined"],10)
        self.assertEqual(r["counts_by_inferred_layer_number"],[(1,1),(2,1),(3,1),(4,1)])


if __name__=="__main__":
    unittest.main()
