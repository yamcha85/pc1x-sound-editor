import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
ATLAS=ROOT/"schemas"/"pc1x-layer-field-atlas-v0.3.json"
EVIDENCE=ROOT/"evidence"/"pc1x-next-filter-stereo-followup-2026-11-13.json"


class TestLayerFieldAtlasV03(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas=json.loads(ATLAS.read_text(encoding="utf-8"))
        cls.evidence=json.loads(EVIDENCE.read_text(encoding="utf-8"))

    def test_all_layer_offsets_and_stereo_mask(self):
        fields={item["id"]:item for item in self.atlas["fields"]}
        self.assertEqual(self.atlas["schema_version"],"0.3")
        self.assertFalse(self.atlas["installation_ready"])
        self.assertEqual(fields["stereo_enable_mask_candidate"]["relative_offset"],7)
        self.assertEqual(fields["stereo_enable_mask_candidate"]["bit_mask_hex"],"20")
        self.assertEqual(fields["stereo_enable_mask_candidate"]["absolute_offsets_per_layer"],
                         [[297],[529],[761],[993]])
        for field in fields.values():
            for layer,absolute in enumerate(field["absolute_offsets_per_layer"]):
                expected=290+layer*232+field["relative_offset"]
                self.assertEqual(absolute,list(range(expected,expected+field["width_bytes"])))

    def test_editor_filter_values_follow_sampled_semitones(self):
        f=self.evidence["filter_coarse"]
        values=f["control_values"]
        for octave in (2,3,4,5):
            entry=next(x for x in values if x["label"]==f"C{octave}")
            self.assertEqual(entry["s8"],12*(octave-4))
            self.assertEqual(entry["u8"],entry["s8"] & 0xff)
        sharp=next(x for x in values if x["label"]=="C#3")
        self.assertEqual(sharp["s8"],-11)
        self.assertEqual(f["pc2_extracted_offset"],378)
        self.assertEqual(f["pc1x_candidate_decoded_offset"],474)

    def test_stereo_bit_is_distinct_from_keymap_ids(self):
        stereo=self.evidence["stereo_bit"]
        for experiment in stereo["experiments"]:
            before=int(experiment["before_hex"],16)
            after=int(experiment["after_hex"],16)
            self.assertEqual(before^after,0x20)
            self.assertEqual(experiment["pc1x_candidate_decoded_offset"]
                             -experiment["pc2_extracted_offset"],96)
        self.assertEqual(stereo["candidate_absolute_offsets_for_four_layers"],
                         [297,529,761,993])
        self.assertEqual(self.evidence["pc1x_os101_backup"]["candidate_second_keymap_first_layer_bytes_hex"],"00 00")
        self.assertEqual(self.evidence["pc1x_os101_backup"]["device_test_of_stereo_toggle"],"not performed")
        self.assertEqual(self.evidence["pc1x_os101_backup"]["device_test_of_second_keymap"],"not performed")

    def test_official_pc2_corpus_bit_distribution(self):
        stereo=next(x for x in self.atlas["fields"]
                    if x["id"]=="stereo_enable_mask_candidate")
        stats=stereo["pc2_corpus_independent_statistics"]
        self.assertEqual(stats["bit_set_layers"]+stats["bit_clear_layers"],293)
        self.assertEqual(sum(stats["bit_set_keymap_b"].values()),17)
        self.assertEqual(sum(stats["bit_clear_keymap_b"].values()),276)
        self.assertEqual(stats["bit_clear_keymap_b"]["other"],34)
        self.assertFalse(stereo["installation_ready"])


if __name__=="__main__":
    unittest.main()
