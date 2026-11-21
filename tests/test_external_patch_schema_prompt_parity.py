"""Keep the external-AI prompt, JSON example, schema, and Android preview aligned."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "pc1x-ai-parameter-patch.schema.json"
SAMPLE_PATH = ROOT / "coordination" / "results" / "PC1X-048" / "sample-patch.synthetic.json"
PROMPT_PATH = ROOT / "coordination" / "results" / "PC1X-048" / "EXTERNAL-AI-PROMPT.md"
PREVIEW_PATH = ROOT / "android" / "app" / "src" / "main" / "java" / "it" / "giuseppe" / "pc1xcontrol" / "pc1x" / "ExternalPatchPreview.kt"


class ExternalPatchPromptParity(unittest.TestCase):
    def test_schema_example_prompt_and_android_preview_share_safety_contract(self):
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        sample = json.loads(SAMPLE_PATH.read_text(encoding="utf-8"))
        prompt = PROMPT_PATH.read_text(encoding="utf-8")
        preview = PREVIEW_PATH.read_text(encoding="utf-8")

        root_props = schema["properties"]
        self.assertEqual(schema["required"], ["schema_version", "instrument", "mode", "source_program", "changes"])
        self.assertEqual(root_props["schema_version"]["const"], "0.1")
        self.assertEqual(root_props["mode"]["const"], "dry_run")
        source_props = root_props["source_program"]["properties"]
        self.assertEqual(set(source_props), {"os_version", "program_identity", "sha256"})
        self.assertEqual(source_props["sha256"]["pattern"], "^[a-f0-9]{64}$")
        change_props = root_props["changes"]["items"]["properties"]
        self.assertEqual(change_props["layer_index"]["minimum"], 0)
        self.assertEqual(change_props["layer_index"]["maximum"], 3)

        self.assertEqual(sample["mode"], "dry_run")
        self.assertEqual(sample["source_program"]["os_version"], "1.01 (synthetic placeholder; unverified)")
        self.assertEqual(sample["source_program"]["sha256"], "0" * 64)
        self.assertEqual(sample["changes"][0]["layer_index"], 0)
        self.assertEqual(sample["changes"][0]["expected_current_value"], "UNKNOWN")
        self.assertIn("SYNTHETIC", sample["source_program"]["program_identity"])

        for phrase in (
            "`dry_run`", "`layer_index`", "0-based", "`source_program.os_version`",
            "`source_program.sha256`", "64 caratteri esadecimali minuscoli", "`UNKNOWN`",
        ):
            self.assertIn(phrase, prompt)
        self.assertRegex(preview, r'optString\("mode"\)\s*!=\s*"dry_run"')
        self.assertIn('"os_version", "program_identity", "sha256"', preview)
        self.assertRegex(preview, r'Regex\("\[0-9a-f\]\{64\}"\)')
        self.assertIn("layer !in 0..3", preview)
        self.assertIn('"UNKNOWN"', preview)
        self.assertRegex(preview, r'canApply:\s*Boolean\s+get\(\)\s*=\s*false')


if __name__ == "__main__":
    unittest.main()
