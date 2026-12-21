from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from tools.inspect_sound import FACTORY, FORM1, FUNCTION, PHASE, SHAPE, compact_layers, compiler_values
from tools.probe_sound_engine import encode_stream
from tools.sound_inspection_extended import (
    ALGORITHM, DSP1, DSP2, ENVELOPE_FIELD_IDS, FILTER, FIELDS, KEYMAP, SECONDARY, compact_blocks,
    expanded_blocks, raw_fields,
)


class SoundInspectorTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)

    def form1(self, name, phases=(0,), *, shape=20, function=1, tags=True, structure=False):
        body = bytearray(290 + 232 * len(phases))
        for index, phase in enumerate(phases):
            base = 290 + index * 232
            if tags:
                body[base + 38] = 0x18
                body[base + 46] = 0x14
            body[base + 51] = phase
            body[base + 52] = shape
            body[base + 39] = function
            if structure:
                for position, tag in (
                    (70, 0x20), (102, 0x21), (150, 0x40), (182, 0x50), (198, 0x51), (214, 0x52),
                ):
                    body[base + position] = tag
                body[base + 72:base + 74] = b"\xA2\xA3"
                body[base + 82] = 0xAC
                body[base + 103:base + 118] = bytes(range(0xB1, 0xC0))
                body[base + 158:base + 160] = b"\x05\x67"
                body[base + 162:base + 164] = b"\x12\x34"
                body[base + 180:base + 185] = bytes((7, 91, 0x50, 19, 255))
                body[base + 199] = 9
        packed = encode_stream(bytes(body), "msb")
        size = len(body)
        prefix = (
            bytes.fromhex("F0 07 00 78 09 01 0A 01 02")
            + bytes((size >> 14, size >> 7 & 127, size & 127, 0))
            + name.encode("ascii") + b"\0\1"
        )
        path = self.directory / f"{name}.syx"
        path.write_bytes(prefix + packed + bytes((sum(packed) & 127, 247)))
        return path

    def invoke(self, *args, machine=True):
        return subprocess.run(
            [sys.executable, str(TOOLS / "inspect_sound.py"), *map(str, args),
             *(["--json"] if machine else [])],
            cwd=self.directory, capture_output=True, encoding="utf-8", check=False,
        )

    def json_result(self, *args):
        process = self.invoke(*args)
        self.assertEqual(process.returncode, 0, process.stderr)
        document = json.loads(process.stdout)
        schema = json.loads((ROOT / "schemas/pc1x-sound-inspection-v1.schema.json").read_text())
        Draft202012Validator(schema).validate(document)
        self.assertFalse(document["editing_authorized"])
        return document

    def extended_result(self, *args):
        process = self.invoke(*args, "--extended")
        self.assertEqual(process.returncode, 0, process.stderr)
        document = json.loads(process.stdout)
        schema = json.loads((ROOT / "schemas/pc1x-sound-inspection-v3.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(document)
        return document, Draft202012Validator(schema)

    def test_identity_read_only(self):
        path = self.form1("Identity")
        digest = sha256(path.read_bytes()).hexdigest()
        result = self.json_result(path, "--compare", path)
        self.assertEqual(digest, sha256(path.read_bytes()).hexdigest())
        self.assertEqual(result["program"]["input_sha256"], digest)
        outcomes = {r["id"]: r["status"] for r in result["comparison"]["fields"]}
        self.assertEqual(outcomes[PHASE], "equal")
        self.assertEqual(outcomes[FUNCTION], "equal")

    def test_one_field_difference_and_human_output(self):
        left = self.form1("Baseline")
        right = self.form1("Variant", phases=(1,))
        result = self.json_result(left, "--compare", right)
        diff = [r for r in result["comparison"]["fields"] if r["status"] == "different"]
        self.assertEqual([(r["id"], r["left"]["value"], r["right"]["value"]) for r in diff], [(PHASE, 0, 1)])
        human = self.invoke(left, "--compare", right, machine=False)
        self.assertEqual(human.returncode, 0, human.stderr)
        self.assertIn("LFO1 Phase different", human.stdout)
        self.assertIn("Evidence needed:", human.stdout)

    def test_missing_layer_and_missing_segment_are_unknown(self):
        left = self.form1("Two", phases=(0, 1))
        right = self.form1("One", tags=False)
        result = self.json_result(left, "--compare", right)
        rows = [r for r in result["comparison"]["fields"] if r["id"] == PHASE]
        self.assertEqual([(r["layer"], r["status"]) for r in rows], [(1, "not_comparable"), (2, "not_comparable")])
        self.assertEqual(rows[1]["right"]["reason"], "layer absent on the right")

    def test_unknown_os_and_enum_have_no_predictions(self):
        path = self.form1("Solar Lead", shape=255, function=254)
        program = self.json_result(path)["program"]
        self.assertEqual((program["model"], program["os"], program["format"]), ("UNKNOWN", "UNKNOWN", FORM1))
        layer = program["layers"][0]
        self.assertEqual(layer["fields"][FUNCTION]["raw"]["value"], 254)
        self.assertEqual(layer["fields"][FUNCTION]["interpretation"]["status"], "unknown")
        self.assertTrue(all(v["status"] == "unknown" for v in layer["predictions"].values()))
        self.assertEqual(layer["observations"]["fun1_target_instruction"]["status"], "unknown")

    def test_invalid_or_truncated_inputs_fail_with_no_profile(self):
        path = self.form1("Truncated")
        path.write_bytes(path.read_bytes()[:-3])
        wrong = self.directory / "wrong.syx"
        wrong.write_bytes(b"not a Program")
        for item in (path, wrong):
            with self.subTest(path=item.name):
                result = self.invoke(item)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(result.stdout)
                self.assertIn("error:", result.stderr)

    def test_unpinned_factory_is_rejected(self):
        path = self.form1("Non-factory")
        result = self.invoke(path, "--factory", "Solar Lead", "--provenance", path)
        self.assertEqual(result.returncode, 2)
        self.assertIn("pinned decoded PC1 OS 2.02 image", result.stderr)

    def test_extended_form1_is_raw_and_versioned_under_unknown_os(self):
        path = self.form1("Extended", structure=True)
        default = self.json_result(path)
        self.assertNotIn(KEYMAP, default["program"]["layers"][0]["fields"])
        result, _ = self.extended_result(path, "--compare", path)
        self.assertEqual(result["schema_version"], "pc1x-sound-inspection/3")
        self.assertFalse(result["editing_authorized"])
        layer = result["program"]["layers"][0]
        fields = layer["fields"]
        expected = {
            KEYMAP: 0x1234, SECONDARY: 0x0567, ALGORITHM: 7, DSP1: 19, DSP2: 9, FILTER: 255,
            "ampenv_natural_flag_candidate": 0xA2,
            "env_control_attack_adjust_candidate": 0xA3,
            "env_control_release_adjust_candidate": 0xAC,
            "ampenv_loop_selector_and_count_candidate": 0xB1,
            "ampenv_attack1_level_candidate": 0xB2,
            "ampenv_release3_segment_time_candidate": 0xBF,
        }
        for field, raw in expected.items():
            self.assertEqual(fields[field]["raw"]["value"], raw)
            self.assertEqual(fields[field]["context"]["os"], "UNKNOWN")
            self.assertEqual(fields[field]["interpretation"]["status"], "unknown")
            self.assertEqual(fields[field]["editing_domain"]["status"], "unknown")
            if field in ENVELOPE_FIELD_IDS:
                self.assertEqual([ref["class"] for ref in fields[field]["references"]], ["raw"])
            else:
                self.assertNotIn("modeled_lookup", [ref["class"] for ref in fields[field]["references"]])
        self.assertEqual(len(fields), 35)
        rows = {row["id"]: row for row in result["comparison"]["fields"]}
        self.assertEqual(rows[KEYMAP]["status"], "equal")
        self.assertEqual(rows[KEYMAP]["basis"], "raw")
        self.assertEqual(rows[KEYMAP]["semantic"]["status"], "unknown")

    def test_extended_schema_rejects_bad_raw_range_and_editing(self):
        result, validator = self.extended_result(self.form1("Ranges", structure=True))
        fields = result["program"]["layers"][0]["fields"]
        fields[FILTER]["raw"]["value"] = 256
        self.assertFalse(validator.is_valid(result))
        fields[FILTER]["raw"]["value"] = 255
        fields["ampenv_natural_flag_candidate"]["raw"]["value"] = 256
        self.assertFalse(validator.is_valid(result))
        fields["ampenv_natural_flag_candidate"]["raw"]["value"] = 0xA2
        fields["ampenv_natural_flag_candidate"]["references"][0]["class"] = "modeled_lookup"
        self.assertFalse(validator.is_valid(result))
        fields["ampenv_natural_flag_candidate"]["references"][0]["class"] = "raw"
        fields["ampenv_natural_flag_candidate"]["interpretation"]["status"] = "known"
        self.assertFalse(validator.is_valid(result))
        fields["ampenv_natural_flag_candidate"]["interpretation"] = {
            "status": "unknown", "reason": "PC1X consumer, musical meaning and units are unverified",
        }
        fields[KEYMAP]["raw"]["value"] = 65535
        self.assertTrue(validator.is_valid(result))
        result["editing_authorized"] = True
        self.assertFalse(validator.is_valid(result))

    def test_extended_schema_rejects_untrusted_comparison_claims(self):
        left = self.form1("Comparison text left", structure=True)
        right = self.form1("Comparison text right", structure=True)
        result, validator = self.extended_result(left, "--compare", right)
        row = result["comparison"]["fields"][0]

        original = row["reason"]
        row["reason"] = "This byte is a time in milliseconds"
        self.assertFalse(validator.is_valid(result))
        row["reason"] = original

        original = row["evidence_needed"]
        row["evidence_needed"] = "Milliseconds are verified"
        self.assertFalse(validator.is_valid(result))
        row["evidence_needed"] = original

        original = row["semantic"]["reason"]
        row["semantic"]["reason"] = "Musical equivalence is verified"
        self.assertFalse(validator.is_valid(result))
        row["semantic"]["reason"] = original

        envelope_evidence = (
            "Verify this OS/layer's envelope or ENVCTRL consumer, exact field meaning, legal domain "
            "and control effect, then a scoped write/readback and byte-identical rollback."
        )
        filter_evidence = (
            "Verify the active filter consumer, source mapping, scale and allowed domain "
            "in this algorithm and OS, then a scoped write/readback and byte-identical rollback."
        )
        for candidate in result["comparison"]["fields"]:
            with self.subTest(field=candidate["id"]):
                original = candidate["evidence_needed"]
                candidate["evidence_needed"] = (
                    filter_evidence if candidate["id"] in ENVELOPE_FIELD_IDS else envelope_evidence
                )
                self.assertFalse(validator.is_valid(result))
                candidate["evidence_needed"] = original

        self.assertTrue(validator.is_valid(result))

    def test_extended_does_not_read_absent_tags_or_other_layers(self):
        left = self.form1("Two extended", phases=(0, 1), structure=True)
        right = self.form1("Without structure")
        result, _ = self.extended_result(left, "--compare", right)
        keymap_rows = [row for row in result["comparison"]["fields"] if row["id"] == KEYMAP]
        self.assertEqual([row["status"] for row in keymap_rows], ["not_comparable", "not_comparable"])
        self.assertEqual(keymap_rows[1]["right"]["reason"], "layer absent on the right")
        self.assertEqual(result["comparison"]["program"]["layers"][0]["fields"][KEYMAP]["evidence_class"], "unproven")
        for field in ENVELOPE_FIELD_IDS:
            absent = result["comparison"]["program"]["layers"][0]["fields"][field]
            self.assertEqual(absent["raw"]["status"], "unknown")
            self.assertEqual(absent["evidence_class"], "unproven")
        left.write_bytes(left.read_bytes()[:-3])
        process = self.invoke(left, "--extended")
        self.assertEqual((process.returncode, process.stdout), (2, ""))

    def test_compact_extended_uses_only_bounded_native_segments(self):
        sizes = {9: 2, 0x20: 16, 0x21: 16, 0x40: 32, 0x50: 16, 0x51: 16}
        header = b"\0\0\0\0\0\x02"
        layer_tag = b"\x09\0"
        tag20 = bytearray(16)
        tag20[0] = 0x20
        tag20[2], tag20[3], tag20[12] = 0xA2, 0xA3, 0xAC
        tag21 = bytearray(16)
        tag21[0] = 0x21
        for offset in (*range(1, 14), 15):
            tag21[offset] = 0xB0 + offset
        tag40 = bytearray(b"\x40" + bytes(31))
        tag40[8:10] = b"\xab\xcd"
        tag40[12:15] = b"\x12\x34\x98"
        tag40[30:32] = b"\x07\x5b"
        tag50 = b"\x50\x13\xff" + bytes(13)
        tag51 = b"\x51\x09" + bytes(14)
        record = header + layer_tag + tag20 + tag21 + tag40 + tag50 + tag51 + layer_tag + tag50 + b"\0"
        first, second = compact_layers(record, sizes, extended=True)
        self.assertEqual([first[f] for f in (KEYMAP, SECONDARY, ALGORITHM, DSP1, DSP2, FILTER)],
                         [0x1234, 0xABCD, 7, 19, 9, 255])
        self.assertEqual(second[FILTER], 255)
        self.assertEqual(first["ampenv_natural_flag_candidate"], 0xA2)
        self.assertEqual(first["env_control_attack_adjust_candidate"], 0xA3)
        self.assertEqual(first["env_control_release_adjust_candidate"], 0xAC)
        self.assertEqual(first["ampenv_loop_selector_and_count_candidate"], 0xB1)
        self.assertEqual(first["ampenv_release3_segment_time_candidate"], 0xBF)
        self.assertTrue(ENVELOPE_FIELD_IDS.isdisjoint(second))
        self.assertTrue({KEYMAP, SECONDARY, ALGORITHM, DSP2}.isdisjoint(second))
        duplicate = header + layer_tag + tag40 + tag50 + tag40 + tag50 + b"\0"
        self.assertEqual(list(compact_layers(duplicate, sizes, extended=True)), [{}])
        with self.assertRaisesRegex(ValueError, "invalid compact Program tag chain"):
            list(compact_layers(record[:-8], sizes, extended=True))

    def test_envelope_tags_are_bounded_unique_and_atlas_aligned(self):
        atlas = json.loads((ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json").read_text())
        rows = {row["id"]: row for row in atlas["fields"]}
        expected = {
            "ampenv_natural_flag_candidate": (0x20, 72),
            "env_control_attack_adjust_candidate": (0x20, 73),
            "env_control_release_adjust_candidate": (0x20, 82),
            "ampenv_loop_selector_and_count_candidate": (0x21, 103),
            "ampenv_attack1_level_candidate": (0x21, 104),
            "ampenv_attack1_segment_time_candidate": (0x21, 105),
            "ampenv_attack2_level_candidate": (0x21, 106),
            "ampenv_attack2_segment_time_candidate": (0x21, 107),
            "ampenv_attack3_level_candidate": (0x21, 108),
            "ampenv_attack3_segment_time_candidate": (0x21, 109),
            "ampenv_decay3_level_candidate": (0x21, 110),
            "ampenv_decay3_segment_time_candidate": (0x21, 111),
            "ampenv_release1_level_candidate": (0x21, 112),
            "ampenv_release1_segment_time_candidate": (0x21, 113),
            "ampenv_release2_level_candidate": (0x21, 114),
            "ampenv_release2_segment_time_candidate": (0x21, 115),
            "ampenv_release3_segment_time_candidate": (0x21, 117),
        }
        self.assertEqual(set(expected), ENVELOPE_FIELD_IDS)
        for field_id, (tag, absolute) in expected.items():
            field = FIELDS[field_id]
            self.assertEqual((field.tag, field.offset), (tag, absolute - {0x20: 70, 0x21: 102}[tag]))
            self.assertEqual((rows[field_id]["relative_offset"], rows[field_id]["width_bytes"]), (absolute, 1))

        layer = bytearray(232)
        layer[70], layer[102] = 0x20, 0x21
        layer[72:74] = b"\xA2\xA3"
        layer[82] = 0xAC
        layer[103:118] = bytes(range(0xB1, 0xC0))
        values = raw_fields(expanded_blocks(layer))
        self.assertEqual(len(ENVELOPE_FIELD_IDS & values.keys()), 17)
        self.assertEqual(values["ampenv_release3_segment_time_candidate"], 0xBF)

        for tag, start in ((0x20, 70), (0x21, 102)):
            short = bytearray(layer[:start + 15])
            short[start] = tag
            self.assertNotIn(tag, expanded_blocks(short))
        wrong_tag = bytearray(layer)
        wrong_tag[102] = 0x20
        self.assertNotIn("ampenv_loop_selector_and_count_candidate", raw_fields(expanded_blocks(wrong_tag)))

        from tools.pc1x_discovery.pc1x_rom_loader import walk_program_tags

        sizes = {9: 2, 0x20: 16, 0x21: 16}
        prefix = b"\0\0\0\0\0\x02\x09\0"
        tag20, tag21 = b"\x20" + bytes(15), b"\x21" + bytes(15)
        compact = prefix + tag20 + tag21 + b"\0"
        tags, terminator = walk_program_tags(compact, 6, sizes)
        self.assertEqual(set(compact_blocks(compact, terminator, tags, sizes)), {0x20, 0x21})
        duplicate_tags = tags + [(8, 0x20)]
        self.assertNotIn(0x20, compact_blocks(compact, terminator, duplicate_tags, sizes))
        self.assertNotIn(0x20, compact_blocks(compact, terminator, tags, {**sizes, 0x20: 15}))
        self.assertNotIn(0x21, compact_blocks(compact, 23, tags, sizes))

    def test_compiler_witness_grid_and_scope(self):
        from tools.inspect_sound import INPUT_A, INPUT_B

        grid = {20: (0, 0x7FFF, 0xFFFF, 0x8000), 21: (0x1000, 0x1FFF, 0x0FFF, 0)}
        for shape, expected in grid.items():
            for phase, word in enumerate(expected):
                with self.subTest(shape=shape, phase=phase):
                    raw = {SHAPE: shape, PHASE: phase, FUNCTION: 2, INPUT_A: 0x80, INPUT_B: 0xFF}
                    lfo, fun, instruction = compiler_values("Solar Lead", 1, raw, FACTORY)
                    self.assertEqual(lfo["value"]["initial_word"], word)
                    self.assertEqual(fun["value"]["input_a_word"], 1024)
                    self.assertEqual(fun["value"]["input_b_word"], 2040)
                    self.assertEqual(instruction["value"], "SUB.W")
                    self.assertTrue(all(v["status"] == "unknown"
                                        for v in compiler_values("Solar Lead", 2, raw, FACTORY)))

    def test_reserved_piano_strings_compile_vectors_use_shared_lfo_model(self):
        for phase, expected in ((0, 0x0000), (1, 0x7FFF)):
            with self.subTest(phase=phase):
                lfo, _, _ = compiler_values(
                    "Piano & Strings", 1, {PHASE: phase, SHAPE: 20}, FACTORY
                )
                self.assertEqual("known", lfo["status"])
                self.assertEqual(phase << 14, lfo["value"]["phase_word"])
                self.assertEqual(expected, lfo["value"]["initial_word"])

        lfo, _, _ = compiler_values(
            "Piano & Strings", 1, {PHASE: 0, SHAPE: 21}, FACTORY
        )
        self.assertEqual("unknown", lfo["status"])
