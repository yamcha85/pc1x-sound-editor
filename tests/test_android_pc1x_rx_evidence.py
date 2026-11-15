import copy
import json
import tempfile
import unittest
from pathlib import Path
from tools.validate_android_pc1x_rx_evidence import InvalidReport, validate, main

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/android-pc1x-rx-synthetic.json"

def physical():
    x = json.loads(FIXTURE.read_text(encoding="utf-8"))
    x["session_kind"] = "physical"
    x["consent"] = {"specific_session_authorized": True, "receive_only_opt_in": True}
    x["setup"].update(usb_host=True, transport="android_midi", cable_direction="pc1x_out_to_interface_in", rx_port=0)
    x["evidence"] = [{"id": "e1", "kind": "operator_observation", "origin": "physical_session", "storage": "local_only", "redacted": True, "sha256": None}]
    for result in x["results"]:
        if result["scenario"] in ("connect", "receive_event"):
            result.update(status="passed", evidence_ids=["e1"])
    return x

class EvidenceValidationTests(unittest.TestCase):
    def setUp(self): self.synthetic = json.loads(FIXTURE.read_text(encoding="utf-8"))
    def invalid(self, report):
        with self.assertRaises(InvalidReport): validate(report)
    def test_synthetic_fixture_is_unambiguously_unverified(self):
        self.assertTrue(validate(self.synthetic))
        self.assertTrue(all(r["status"] == "not_tested" for r in self.synthetic["results"]))
        example = json.loads((FIXTURE.parent / "android-pc1x-rx-synthetic-events.json").read_text(encoding="utf-8"))
        self.assertTrue(validate(example))
        self.assertEqual("not_tested", example["results"][-1]["status"])
    def test_fictional_physical_validity_is_only_metadata(self): self.assertTrue(validate(physical()))
    def test_missing_unknown_and_private_fields_are_rejected(self):
        for key in ("setup", "consent", "results"):
            x = copy.deepcopy(self.synthetic); del x[key]; self.invalid(x)
        for extra in ("payload", "raw_sysex", "serial_number", "email", "ip_address"):
            x = copy.deepcopy(self.synthetic); x["setup"][extra] = "hidden"; self.invalid(x)
        for bad in ("someone@example.org", "192.168.1.42", "serial 12345678", "1234567890", "../private"):
            x = copy.deepcopy(self.synthetic); x["setup"]["tablet_model"] = bad; self.invalid(x)
    def test_safety_and_explicit_permission(self):
        for key in ("midi_tx", "device_write", "firmware_flash"):
            x = physical(); x["safety"][key] = True; self.invalid(x)
        x = physical(); x["consent"]["specific_session_authorized"] = False; self.invalid(x)
        x = physical(); x["consent"]["receive_only_opt_in"] = False; self.invalid(x)
    def test_hardware_pass_needs_physical_evidence_and_coherent_rx_chain(self):
        x = physical(); x["results"][-1]["evidence_ids"] = []; self.invalid(x)
        x = physical(); x["evidence"][0]["origin"] = "synthetic"; self.invalid(x)
        x = physical(); x["results"][2].update(status="not_tested", evidence_ids=[]); self.invalid(x)
        x = physical(); x["setup"]["cable_direction"] = "unknown"; self.invalid(x)
        x = copy.deepcopy(self.synthetic); x["results"][-1].update(status="passed", evidence_ids=[]); self.invalid(x)
    def test_screenshot_redaction_and_references(self):
        x = physical(); x["evidence"][0].update(kind="redacted_screenshot", sha256="f" * 64); self.assertTrue(validate(x))
        x["evidence"][0]["redacted"] = False; self.invalid(x)
        x = physical(); x["evidence"][0].update(kind="redacted_screenshot", sha256="bad"); self.invalid(x)
        x = physical(); x["evidence"][0]["storage"] = "public"; self.invalid(x)
        x = physical(); x["results"][-1]["evidence_ids"] = ["e999"]; self.invalid(x)
    def test_inconsistent_status_error_and_duplicates(self):
        for status, error in (("passed", "other"), ("failed", "none"), ("blocked", "none")):
            x = physical(); x["results"][-1].update(status=status, error=error); self.invalid(x)
        x = copy.deepcopy(self.synthetic); x["results"].append(copy.deepcopy(x["results"][0])); self.invalid(x)
        x = copy.deepcopy(self.synthetic); x["results"][0]["status"] = "unknown"; self.invalid(x)
        x = copy.deepcopy(self.synthetic); x["results"].pop(0); self.invalid(x)
    def test_bad_dates_ports_and_types(self):
        for value in ("2025-02-29", "tomorrow", 20251115):
            x = copy.deepcopy(self.synthetic); x["date_utc"] = value; self.invalid(x)
        for port in (True, -1, 256, "0"):
            x = copy.deepcopy(self.synthetic); x["setup"]["rx_port"] = port; self.invalid(x)
    def test_failed_and_blocked_are_descriptive_without_payload(self):
        x = copy.deepcopy(self.synthetic)
        x["results"][0].update(status="blocked", error="unavailable")
        self.assertTrue(validate(x))
    def test_cli_rejects_duplicate_keys_and_oversized_file(self):
        import subprocess, sys
        tool = ROOT / "tools/validate_android_pc1x_rx_evidence.py"
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "report.json"
            path.write_text('{"schema_version":"1.0","schema_version":"1.0"}', encoding="utf-8")
            result = subprocess.run([sys.executable, str(tool), str(path)], capture_output=True, text=True)
            self.assertNotEqual(0, result.returncode); self.assertIn("duplicate", result.stdout)
            path.write_bytes(b" " * 65537)
            result = subprocess.run([sys.executable, str(tool), str(path)], capture_output=True, text=True)
            self.assertNotEqual(0, result.returncode); self.assertIn("size limit", result.stdout)
