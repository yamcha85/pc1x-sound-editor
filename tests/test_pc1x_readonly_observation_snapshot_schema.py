import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def example():
    return {
        "schema_version": "1.0",
        "snapshot_kind": "candidate_raw_observations",
        "instrument": "Kurzweil PC1X internal sound engine",
        "notice": "Candidate raw bytes only; interpretation and edit capability UNKNOWN.",
        "source_frame": {
            "sha256": "a" * 64,
            "checksum_status": "validated",
            "layer_count": 1,
            "model": "UNKNOWN",
            "os": "UNKNOWN",
            "program_identity": "UNKNOWN",
        },
        "candidate_fields": [{
            "id": "lfo1_phase_candidate",
            "category": "Modulation",
            "candidate_relative_offset": 183,
            "width_bytes_candidate": 1,
            "location_status": "candidate",
            "interpretation": "UNKNOWN",
            "units": "UNKNOWN",
            "domain": "UNKNOWN",
            "access": "candidate_read_only",
        }],
        "raw_observations": [{
            "parameter_id": "lfo1_phase_candidate",
            "layer_number": 1,
            "candidate_body_offsets": [473],
            "observed_raw_bytes_hex": "A5",
            "observation_kind": "candidate_raw_bytes",
        }],
    }


class ReadOnlyObservationSnapshotSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(
            (ROOT / "schemas/pc1x-readonly-observation-snapshot-v1.schema.json")
            .read_text(encoding="utf-8")
        )
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)

    def test_candidate_raw_observation_example_is_valid(self):
        self.validator.validate(example())

    def test_schema_rejects_semantic_values_and_write_claims(self):
        for field, value in (
            ("current_value", 165),
            ("proposed_value", 166),
            ("can_transmit", True),
            ("write_verified", True),
        ):
            document = example()
            document["raw_observations"][0][field] = value
            with self.subTest(field=field):
                self.assertTrue(list(self.validator.iter_errors(document)))

    def test_unknown_context_and_candidate_read_only_cannot_be_promoted(self):
        for mutate in (
            lambda doc: doc["source_frame"].update(os="1.01"),
            lambda doc: doc["candidate_fields"][0].update(access="device_write_verified"),
            lambda doc: doc["candidate_fields"][0].update(interpretation="frequency"),
            lambda doc: doc["candidate_fields"][0].update(domain="0..127"),
            lambda doc: doc["raw_observations"][0].update(observed_raw_bytes_hex="0xA5"),
        ):
            document = copy.deepcopy(example())
            mutate(document)
            with self.subTest(document=document):
                self.assertTrue(list(self.validator.iter_errors(document)))

    def test_schema_rejects_unrecognized_top_level_or_frame_bytes(self):
        document = example()
        document["raw_frame"] = "F0..."
        self.assertTrue(list(self.validator.iter_errors(document)))
        document = example()
        document["source_frame"]["raw_bytes"] = "F0..."
        self.assertTrue(list(self.validator.iter_errors(document)))


if __name__ == "__main__":
    unittest.main()
