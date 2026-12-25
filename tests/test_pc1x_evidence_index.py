import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import pc1x_evidence_index as evidence_index


def synthetic_documents():
    ids = ["dsp1_function_selector_candidate", "keymap_id_candidate"]
    atlas_rows = []
    matrix_rows = []
    proof_rows = []
    catalog_rows = []
    for ordinal, ident in enumerate(ids, 1):
        relative = 183 if ordinal == 1 else 45
        atlas_rows.append({
            "id": ident,
            "relative_offset": relative,
            "width_bytes": 1,
            "semantics_pc2": "synthetic PC2 observation" if ordinal == 1 else "UNKNOWN",
            "semantics_pc1x_os101": "reported candidate; synthetic only" if ordinal == 1 else "UNKNOWN",
            "semantics_pc1x_os202": "unknown",
            "evidence_levels": [{"tier": "STAT_PC2" if ordinal == 1 else "EDITOR_PC2"}],
        })
        matrix_rows.append({
            "ordinal": ordinal,
            "id": ident,
            "layer_relative_offset": relative,
            "decoded_width_bytes": 1,
            "projected_offsets": [{
                "layer": 1,
                "decoded_body_bytes": [473 if ordinal == 1 else 335] * 2,
                "packed_data_relative_bytes": [540 if ordinal == 1 else 380, 541 if ordinal == 1 else 381],
                "frame_bytes_if_payload_starts_at_25": [565 if ordinal == 1 else 405, 566 if ordinal == 1 else 406],
            }],
            "context": {
                "pc2_gui": {"model": "Kurzweil PC2 (synthetic)", "program_and_algorithm": "Example; Algorithm 1"},
                "pc1x_projection": {
                    "reported_os": "1.01 reported, not derived from bytes" if ordinal == 1 else "UNKNOWN",
                    "os_202": "untested",
                    "layers": "candidate decoded-body projection",
                },
            },
            "observed_pc2_value_set_only": ["02", "04"] if ordinal == 1 else [],
            "edit_allowed_in_android_general": False,
            "missing_proof": "isolated readback and rollback required" if ordinal == 1 else "keymap confirmation required",
            "ambiguity": "context is not universal",
            "device_field_level_status": "no independently verified device readback",
        })
        proof_rows.append({
            "id": ident,
            "category": "dsp" if ordinal == 1 else "keymap",
            "editable": False,
        })
        catalog_rows.append({
            "id": ident,
            "access": {
                "can_stage_edit": False,
                "can_export_installable": False,
                "can_transmit": False,
            },
        })

    documents = {
        "atlas": {"fields": atlas_rows},
        "allowlist": {
            "candidate_count": 2,
            "general_android_write_allowlist": [],
            "fields": matrix_rows,
        },
        "proof_cards": {"cards": proof_rows},
        "app_catalog": {"registry": {"candidate_count": 2, "writable_count": 0, "parameters": catalog_rows}},
        "os101_manifest": {
            "task": "C-PC1X-084",
            "results": {"field_count": 18, "layers": 416, "editing_authorized": False},
        },
        "dsp_domain_manifest": {
            "task": "C-PC1X-086",
            "results": {"layers": 416, "editing_authorized": False},
        },
        "dsp_support_manifest": {
            "task": "C-PC1X-087",
            "results": {"layers": 416, "editing_authorized": False},
        },
        "compact_map_manifest": {
            "task": "C-PC1X-089",
            "results": {
                "atlas_fields": 2,
                "now_mapped": 1,
                "still_unmapped": 1,
                "editing_authorized": False,
            },
        },
    }
    local_artifacts = {
        "os101_manifest": ("C-PC1X-084", "variability.json"),
        "dsp_domain_manifest": ("C-PC1X-086", "conditional_domain.json"),
        "dsp_support_manifest": ("C-PC1X-087", "domain_support.json"),
        "compact_map_manifest": ("C-PC1X-089", "residual_maps.json"),
    }
    for manifest_name, (task_id, filename) in local_artifacts.items():
        documents[manifest_name]["artifacts"] = [{
            "path": f"%LOCALAPPDATA%/Pc1xResearch/{task_id}/{filename}",
            "storage": "local_only",
            "bytes": 1,
            "sha256": "0" * 64,
        }]
    return documents


def synthetic_local_documents():
    return {
        "os101_variability": {
            "per_field": {
                "dsp1_function_selector_candidate": {
                    "present": 10,
                    "absent": 0,
                    "distinct_values": 2,
                    "min": 2,
                    "max": 4,
                    "domain_class": "tiny",
                    "values": [10, 20],
                }
            }
        },
        "dsp_conditional_domains": {
            "dsp1_domain_per_algorithm": {"1": {"layers": 3, "values": [2, 4]}}
        },
        "dsp_code_support": {
            "per_algorithm": {"1": {"dsp1": {"codes": {"2": 2, "4": 1}}}}
        },
        "compact_mapping": {"unmapped_fields": ["keymap_id_candidate"]},
    }


def synthetic_fingerprints_and_references():
    references = dict(evidence_index.SOURCE_PATHS)
    fingerprints = {path: {"storage": "git", "bytes": 1, "sha256": "a" * 64}
                    for path in evidence_index.SOURCE_PATHS.values()}
    for name in evidence_index.LOCAL_SUMMARIES:
        references[name] = f"%LOCALAPPDATA%/Pc1xResearch/{name}/summary.json"
        fingerprints[references[name]] = {"status": "verified"}
    return fingerprints, references


class Pc1xEvidenceIndexTests(unittest.TestCase):
    def test_query_filters_and_local_domains_remain_observational(self):
        documents = synthetic_documents()
        local = synthetic_local_documents()
        fingerprints, references = synthetic_fingerprints_and_references()
        index = evidence_index.build_index(
            documents, local, fingerprints, references, source_commit="synthetic", expected_count=2
        )

        self.assertEqual(2, index["metrics"]["catalog_candidates"]["count"])
        self.assertEqual(0, index["metrics"]["general_android_writable"]["count"])
        self.assertEqual("mapped_candidate", index["records"][0]["compact_mapping"])
        self.assertEqual("unmapped_candidate", index["records"][1]["compact_mapping"])
        self.assertEqual(
            ["dsp1_function_selector_candidate"],
            [row["id"] for row in evidence_index.query_index(index, coordinate_format="packed_data_relative_bytes", position=540)],
        )
        self.assertEqual(
            ["dsp1_function_selector_candidate"],
            [row["id"] for row in evidence_index.query_index(index, os_context="1.01")],
        )
        self.assertEqual(
            ["dsp1_function_selector_candidate"],
            [row["id"] for row in evidence_index.query_index(index, domain_value=0x02, domain_source="pc2")],
        )
        self.assertEqual(
            [],
            evidence_index.query_index(index, domain_value=0x02, domain_source="pc1x-os101"),
        )
        self.assertEqual(
            ["dsp1_function_selector_candidate"],
            [row["id"] for row in evidence_index.query_index(index, domain_value=10, domain_source="pc1x-os101")],
        )
        self.assertEqual(
            ["dsp1_function_selector_candidate"],
            [row["id"] for row in evidence_index.query_index(index, domain_value=0x02, domain_source="pc1x-os101-dsp")],
        )
        self.assertEqual(
            ["dsp1_function_selector_candidate"],
            [row["id"] for row in evidence_index.query_index(index, evidence="STAT_PC2", blocker="rollback")],
        )
        self.assertEqual(
            [2, 4],
            index["records"][0]["claims"]["domain"]["pc1x_os101_dsp_by_algorithm"]["per_algorithm"]["1"]["observed_raw_values"],
        )
        self.assertEqual("source_text_available", index["records"][0]["claims"]["semantics"]["pc2"])
        self.assertEqual("source_text_available", index["records"][0]["claims"]["semantics"]["pc1x_os101"])
        self.assertEqual("UNKNOWN", index["records"][0]["claims"]["semantics"]["pc1x_os202"])
        self.assertEqual("read_only", index["records"][0]["claims"]["authorization"]["status"])
        self.assertTrue(all(row["claims"]["authorization"]["general_android_edit_allowed"] is False for row in index["records"]))

    def test_missing_local_aggregates_remain_unknown(self):
        documents = synthetic_documents()
        fingerprints, references = synthetic_fingerprints_and_references()
        index = evidence_index.build_index(
            documents, {name: None for name in evidence_index.LOCAL_SUMMARIES},
            fingerprints, references, expected_count=2,
        )
        self.assertEqual("UNKNOWN", index["records"][0]["compact_mapping"])
        self.assertEqual(
            "UNKNOWN",
            index["records"][0]["claims"]["domain"]["pc1x_os101_observed_summary"]["status"],
        )
        self.assertEqual(
            "UNKNOWN",
            index["records"][0]["claims"]["domain"]["pc1x_os101_dsp_by_algorithm"]["status"],
        )
        self.assertIsNone(index["metrics"]["pc1x_os101_factory_domain_summaries"]["catalog_ids_available"])
        self.assertEqual(2, index["metrics"]["pc1x_os101_factory_domain_summaries"]["catalog_ids_unknown"])
        self.assertEqual(2, index["metrics"]["pc1x_os202_domains"]["unknown"])

    def test_conflicts_and_write_promotion_fail_closed(self):
        documents = synthetic_documents()
        fingerprints, references = synthetic_fingerprints_and_references()
        local = {name: None for name in evidence_index.LOCAL_SUMMARIES}

        conflict = copy.deepcopy(documents)
        conflict["allowlist"]["fields"][0]["layer_relative_offset"] += 1
        with self.assertRaises(evidence_index.EvidenceIndexError):
            evidence_index.build_index(conflict, local, fingerprints, references, expected_count=2)

        promoted = copy.deepcopy(documents)
        promoted["allowlist"]["fields"][0]["edit_allowed_in_android_general"] = True
        with self.assertRaises(evidence_index.EvidenceIndexError):
            evidence_index.build_index(promoted, local, fingerprints, references, expected_count=2)

        catalog_promotion = copy.deepcopy(documents)
        catalog_promotion["app_catalog"]["registry"]["parameters"][0]["access"]["can_transmit"] = True
        with self.assertRaises(evidence_index.EvidenceIndexError):
            evidence_index.build_index(catalog_promotion, local, fingerprints, references, expected_count=2)

        missing = copy.deepcopy(documents)
        del missing["proof_cards"]
        with self.assertRaises(evidence_index.EvidenceIndexError):
            evidence_index.build_index(missing, local, fingerprints, references, expected_count=2)

    def test_full_and_incremental_cache_are_equivalent_and_hash_invalidates(self):
        documents = synthetic_documents()
        with tempfile.TemporaryDirectory(prefix="pc1x-evidence-index-") as directory:
            base = Path(directory)
            root = base / "repo"
            for name, relative in evidence_index.SOURCE_PATHS.items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(documents[name], sort_keys=True), encoding="utf-8")
            cache = base / "cache" / "index.json"
            local_root = base / "local-only"
            local_payloads = synthetic_local_documents()
            local_artifacts = {
                "os101_variability": ("os101_manifest", "C-PC1X-084", "variability.json"),
                "dsp_conditional_domains": ("dsp_domain_manifest", "C-PC1X-086", "conditional_domain.json"),
                "dsp_code_support": ("dsp_support_manifest", "C-PC1X-087", "domain_support.json"),
                "compact_mapping": ("compact_map_manifest", "C-PC1X-089", "residual_maps.json"),
            }
            for name, (manifest_name, task_id, filename) in local_artifacts.items():
                data = json.dumps(local_payloads[name], sort_keys=True).encode("utf-8")
                artifact = documents[manifest_name]["artifacts"][0]
                artifact["bytes"] = len(data)
                artifact["sha256"] = evidence_index._sha256(data)
                (local_root / task_id).mkdir(parents=True, exist_ok=True)
                (local_root / task_id / filename).write_bytes(data)
                manifest_path = root / evidence_index.SOURCE_PATHS[manifest_name]
                manifest_path.write_text(json.dumps(documents[manifest_name], sort_keys=True), encoding="utf-8")

            full, first_stats = evidence_index.load_index(root, cache, local_root, expected_count=2)
            incremental, second_stats = evidence_index.load_index(root, cache, local_root, expected_count=2)
            self.assertFalse(first_stats["cache_hit"])
            self.assertTrue(second_stats["cache_hit"])
            self.assertEqual(full, incremental)
            self.assertGreater(first_stats["documents_parsed"], second_stats["documents_parsed"])
            self.assertEqual(4, second_stats["documents_parsed"])
            self.assertGreater(first_stats["cache_bytes_written"], 0)
            self.assertGreater(second_stats["cache_bytes_read"], 0)
            self.assertEqual(0, second_stats["cache_bytes_written"])

            changed_local = dict(local_payloads["os101_variability"])
            changed_local["per_field"] = dict(changed_local["per_field"])
            changed_local["per_field"]["dsp1_function_selector_candidate"] = {
                **changed_local["per_field"]["dsp1_function_selector_candidate"],
                "values": [11, 21],
            }
            changed_data = json.dumps(changed_local, sort_keys=True).encode("utf-8")
            local_path = local_root / "C-PC1X-084" / "variability.json"
            local_path.write_bytes(changed_data)
            os101_artifact = documents["os101_manifest"]["artifacts"][0]
            os101_artifact["bytes"] = len(changed_data)
            os101_artifact["sha256"] = evidence_index._sha256(changed_data)
            manifest_path = root / evidence_index.SOURCE_PATHS["os101_manifest"]
            manifest_path.write_text(json.dumps(documents["os101_manifest"], sort_keys=True), encoding="utf-8")
            local_rebuilt, local_change_stats = evidence_index.load_index(root, cache, local_root, expected_count=2)
            self.assertFalse(local_change_stats["cache_hit"])
            self.assertNotEqual(full["inputs"], local_rebuilt["inputs"])
            self.assertEqual(
                [11, 21],
                local_rebuilt["records"][0]["claims"]["domain"]["pc1x_os101_observed_summary"]["values"],
            )

            matrix_path = root / evidence_index.SOURCE_PATHS["allowlist"]
            matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
            matrix["fields"][0]["context"]["pc1x_projection"]["reported_os"] = "2.01 reported, not derived from bytes"
            matrix_path.write_text(json.dumps(matrix, sort_keys=True), encoding="utf-8")
            rebuilt, third_stats = evidence_index.load_index(root, cache, local_root, expected_count=2)
            self.assertFalse(third_stats["cache_hit"])
            self.assertNotEqual(full["inputs"], rebuilt["inputs"])

            matrix_path.unlink()
            with self.assertRaises(evidence_index.EvidenceIndexError):
                evidence_index.load_index(root, cache, local_root, expected_count=2)

    def test_repository_has_56_candidates_and_explicit_denominators(self):
        with tempfile.TemporaryDirectory(prefix="pc1x-evidence-index-cache-") as directory:
            index, stats = evidence_index.load_index(
                ROOT,
                Path(directory) / "cache.json",
                local_root=Path(directory) / "no-local-summaries",
            )
        self.assertEqual(56, len(index["records"]))
        self.assertEqual(56, index["metrics"]["catalog_candidates"]["denominator"])
        self.assertEqual(39, index["metrics"]["compact_mappings"]["count"])
        self.assertEqual(17, index["metrics"]["compact_mappings"]["unknown"])
        self.assertEqual(0, index["metrics"]["general_android_writable"]["count"])
        self.assertEqual(56, index["metrics"]["pc1x_os202_domains"]["unknown"])
        self.assertEqual(56, index["metrics"]["pc1x_os101_factory_domain_summaries"]["catalog_ids_unknown"])
        self.assertFalse(stats["cache_hit"])
        self.assertTrue(all(row["claims"]["authorization"]["status"] == "read_only" for row in index["records"]))


if __name__ == "__main__":
    unittest.main()
