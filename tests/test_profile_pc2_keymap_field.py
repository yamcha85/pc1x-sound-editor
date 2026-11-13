import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from profile_pc2_keymap_field import (
    DOCUMENTED_KEYMAPS, records_from_programs, analyze_records,
)


class TestPC2KeymapFieldProfile(unittest.TestCase):
    def test_manual_reference_identifies_sawtooth_variants(self):
        self.assertEqual(DOCUMENTED_KEYMAPS[174], "Sawtooth Wave")
        self.assertEqual(DOCUMENTED_KEYMAPS[177], "Saw Wave Dullest")

    def test_layer_stride_and_offsets(self):
        body = bytearray(290 + 4 * 232)
        for i, km in enumerate((174, 174, 177, 177)):
            off = 290 + i * 232
            body[off + 163] = km
            body[off + 184] = 244 if i == 0 else 0
        records = records_from_programs([{"name": "Synthetic Solar", "data": bytes(body)}])
        self.assertEqual(len(records), 4)
        self.assertEqual([r["byte_163"] for r in records], [174,174,177,177])
        result = analyze_records(records)
        self.assertEqual(result["candidate_layer_records"], 4)
        self.assertEqual(result["known_id_examples"]["174"]["layer_count"], 2)
        self.assertEqual(result["known_id_examples"]["177"]["layer_count"], 2)
        self.assertEqual(result["filter_byte_184_interpretation"]["signed8_example"]["0xf4_if_twos_complement"], -12)

    def test_invalid_length_not_treated_as_layers(self):
        self.assertEqual(records_from_programs([{"name": "Other", "data": bytes(1306)}]), [])
        with self.assertRaises(ValueError):
            analyze_records([])
