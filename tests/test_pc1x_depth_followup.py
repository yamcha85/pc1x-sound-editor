import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.pc1x_discovery import depth_followup as depth
from tools.pc1x_discovery.local_output import new_output


class DepthFollowupTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        original = bytes(depth.BODY_START + depth.BODY_BYTES)
        self.files = {"baseline.arc": original, "restore.arc": original, "screen.png": b"synthetic"}
        self.ledger = dict(baseline="baseline.arc", baseline_sha256=depth.digest(original), samples=[],
                           baseline_cents={"source1": 0, "source2_max": 0},
                           restores={"source1": dict(archive="restore.arc", sha256=depth.digest(original))})
        for ident, field, code, cents in (("left", "source1", -2, -10), ("right", "source2_max", 2, 10)):
            changed = bytearray(original)
            changed[depth.BODY_START + depth.FIELDS[field][0]] = code % 256
            name = ident + ".arc"
            self.files[name] = bytes(changed)
            self.ledger["samples"].append(dict(id=ident, field=field, archive=name, screenshot="screen.png",
                                               sha256=depth.digest(changed), cents=cents,
                                               screenshot_sha256=depth.digest(self.files["screen.png"])))
        for name, data in self.files.items():
            (self.root / name).write_bytes(data)

    def test_replay_writes_only_to_temporary_scratch(self):
        summary, _ = depth.verify(self.ledger, self.root)
        self.assertEqual(summary["isolated_pairs"], 2)
        self.assertEqual(summary["reflected_comparisons"], 1)
        self.assertEqual(summary["reflected_agreements"], 1)
        self.assertEqual({p.name: p.read_bytes() for p in self.root.iterdir()}, self.files)

    def test_every_ledger_path_is_checked_before_creating_scratch(self):
        for keys in (("baseline",), ("restores", "source1", "archive"),
                     ("samples", 0, "archive"), ("samples", 1, "screenshot")):
            for invalid in ("../outside", r"C:\outside", str(self.root / "baseline.arc")):
                with self.subTest(keys=keys, invalid=invalid):
                    broken = copy.deepcopy(self.ledger)
                    target = broken
                    for key in keys[:-1]:
                        target = target[key]
                    target[keys[-1]] = invalid
                    with patch.object(depth, "TemporaryDirectory") as scratch:
                        with self.assertRaisesRegex(ValueError, "escapes"):
                            depth.verify(broken, self.root)
                    scratch.assert_not_called()

    def test_ids_are_unique_even_on_case_insensitive_filesystems(self):
        for invalid, reason in (("LEFT", "duplicate"), ("depth-control", "duplicate"), ("../screen", "invalid")):
            with self.subTest(ident=invalid):
                broken = copy.deepcopy(self.ledger)
                broken["samples"][1]["id"] = invalid
                with self.assertRaisesRegex(ValueError, reason):
                    depth.verify(broken, self.root)

    def test_conflicting_labels_fail_before_reflection(self):
        broken = copy.deepcopy(self.ledger)
        broken["samples"].append(dict(broken["samples"][0], id="left-repeat", cents=-12))
        with self.assertRaisesRegex(ValueError, "conflicting labels"):
            depth.verify(broken, self.root)

    def test_symlinked_ledger_input_and_output_alias_are_rejected(self):
        alias = self.root / "alias.arc"
        baseline = self.root / "baseline.arc"
        try:
            alias.symlink_to(baseline)
        except (NotImplementedError, OSError) as exc:
            self.skipTest(f"symlinks unavailable: {exc}")
        with self.assertRaisesRegex(ValueError, "symlinks"):
            depth.ledger_path(self.root, alias.name)
        with self.assertRaisesRegex(ValueError, "differ from input"):
            new_output(alias, inputs=(baseline,))
        self.assertEqual(baseline.read_bytes(), self.files[baseline.name])
