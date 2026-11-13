import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from verify_pc2_program_roundtrip import encode_payload, rebuild_existing_program
from decode_pc2_program_objects import parse_program
from probe_sound_engine import encode_stream

def synthetic_program(payload:bytes, form:int)->bytes:
    declared=len(payload)
    header=(b"\xf0\x07\x00\x78\x09\x01\x0a\x01\x00\x00" +
            bytes([declared>>7,declared&127,0]) + b"Test\x00" + bytes([form]))
    enc=encode_payload(payload,form)
    return header+enc+bytes([sum(enc)&127,0xf7])

class TestPC2Roundtrip(unittest.TestCase):
    def test_roundtrip_7bit_form1(self):
        payload=bytes((i*73+211)&255 for i in range(522))
        msg=synthetic_program(payload,1)
        self.assertEqual(rebuild_existing_program(parse_program(msg)),msg)

    def test_roundtrip_nibble_form0(self):
        payload=bytes((i*13+147)&255 for i in range(1306))
        msg=synthetic_program(payload,0)
        self.assertEqual(rebuild_existing_program(parse_program(msg)),msg)

    def test_checksum_changes_on_data_mutation(self):
        payload=b"\x01\x02\x03\x04\x05\x06\x07"
        original=synthetic_program(payload,1)
        changed=synthetic_program(payload[:-1]+b"\x08",1)
        self.assertNotEqual(original[-2],changed[-2])
