#!/usr/bin/env python3
"""Incremental, read-only queries over canonical PC1X evidence metadata."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "pc1x-evidence-index/2"
COORDINATE_SPACES = (
    "decoded_body_bytes",
    "packed_data_relative_bytes",
    "frame_bytes_if_payload_starts_at_25",
)

SOURCE_PATHS = {
    "atlas": "schemas/pc1x-layer-field-atlas-v0.14.json",
    "allowlist": "evidence/pc1x-edit-allowlist-matrix-v0.14.json",
    "proof_cards": "evidence/pc1x-field-proof-cards-v0.1.json",
    "app_catalog": "android/app/src/main/assets/parameter_catalog.json",
    "os101_manifest": "coordination/coordinator-results/C-PC1X-084/manifest.json",
    "dsp_domain_manifest": "coordination/coordinator-results/C-PC1X-086/manifest.json",
    "dsp_support_manifest": "coordination/coordinator-results/C-PC1X-087/manifest.json",
    "compact_map_manifest": "coordination/coordinator-results/C-PC1X-089/manifest.json",
}

LOCAL_SUMMARIES = {
    "os101_variability": ("os101_manifest", "C-PC1X-084"),
    "dsp_conditional_domains": ("dsp_domain_manifest", "C-PC1X-086"),
    "dsp_code_support": ("dsp_support_manifest", "C-PC1X-087"),
    "compact_mapping": ("compact_map_manifest", "C-PC1X-089"),
}

DOMAIN_FIELD_IDS = {
    "dsp1_function_selector_candidate": "dsp1",
    "dsp2_function_selector_candidate": "dsp2",
}


class EvidenceIndexError(ValueError):
    """Raised when source metadata is inconsistent or would promote a field."""


def _json_bytes(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def _git_commit(root):
    try:
        return subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="ascii",
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return "UNKNOWN"


def _default_cache_path():
    local_app_data = os.environ.get("LOCALAPPDATA")
    base = Path(local_app_data) if local_app_data else Path.home() / ".cache"
    return base / "Pc1xResearch" / "pc1x-evidence-index-v1" / "index-cache.json"


def _read_inputs(root, local_root=None):
    root = Path(root)
    if local_root is None:
        local_app_data = os.environ.get("LOCALAPPDATA")
        local_root = (Path(local_app_data) if local_app_data else Path.home()) / "Pc1xResearch"
    local_root = Path(local_root)

    source_bytes = {}
    local_bytes = {}
    early_documents = {}
    fingerprints = {}
    references = {}
    source_bytes_read = 0
    for name, relative_path in SOURCE_PATHS.items():
        path = root / relative_path
        try:
            data = path.read_bytes()
        except OSError as exc:
            raise EvidenceIndexError(f"required source missing or unreadable: {relative_path}") from exc
        source_bytes_read += len(data)
        source_bytes[name] = data
        fingerprints[relative_path] = {
            "storage": "git",
            "hash_basis": "working_tree_bytes",
            "bytes": len(data),
            "sha256": _sha256(data),
        }
        references[name] = relative_path

    tool_path = Path(__file__).resolve()
    tool_bytes = tool_path.read_bytes()
    source_bytes_read += len(tool_bytes)
    tool_ref = tool_path.relative_to(ROOT).as_posix()
    fingerprints[tool_ref] = {
        "storage": "git",
        "hash_basis": "working_tree_bytes",
        "bytes": len(tool_bytes),
        "sha256": _sha256(tool_bytes),
    }

    for name, (manifest_name, task_id) in LOCAL_SUMMARIES.items():
        try:
            manifest = json.loads(source_bytes[manifest_name])
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise EvidenceIndexError(f"required source is invalid JSON: {SOURCE_PATHS[manifest_name]}") from exc
        early_documents[manifest_name] = manifest
        artifact = next(
            (
                item
                for item in manifest.get("artifacts", [])
                if item.get("storage") == "local_only" and f"/{task_id}/" in item.get("path", "")
            ),
            None,
        )
        if artifact is None:
            raise EvidenceIndexError(f"{manifest_name} has no declared local-only summary")
        local_ref = artifact["path"]
        relative_to_appdata = local_ref.replace("%LOCALAPPDATA%/Pc1xResearch/", "", 1)
        path = local_root / Path(relative_to_appdata.replace("/", os.sep))
        fingerprint = {
            "storage": "local_only",
            "hash_basis": "exact_local_artifact_bytes",
            "expected_bytes": artifact.get("bytes"),
            "expected_sha256": artifact.get("sha256"),
        }
        try:
            data = path.read_bytes()
        except OSError:
            fingerprint.update({"status": "missing", "bytes": None, "sha256": None})
            local_bytes[name] = None
        else:
            source_bytes_read += len(data)
            actual_hash = _sha256(data)
            fingerprint.update({"bytes": len(data), "sha256": actual_hash})
            if len(data) != artifact.get("bytes") or actual_hash != artifact.get("sha256"):
                fingerprint["status"] = "hash_mismatch"
                local_bytes[name] = None
            else:
                fingerprint["status"] = "hash_match"
                local_bytes[name] = data
        fingerprints[local_ref] = fingerprint
        references[name] = local_ref
    return source_bytes, local_bytes, fingerprints, references, source_bytes_read, early_documents


def _decode_inputs(source_bytes, local_bytes, early_documents=None):
    documents = dict(early_documents or {})
    documents_parsed = len(documents)
    local_documents = {}
    for name, data in source_bytes.items():
        if name in documents:
            continue
        try:
            documents[name] = json.loads(data)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise EvidenceIndexError(f"required source is invalid JSON: {SOURCE_PATHS[name]}") from exc
        documents_parsed += 1
    for name, data in local_bytes.items():
        if data is None:
            local_documents[name] = None
            continue
        try:
            local_documents[name] = json.loads(data)
        except (json.JSONDecodeError, UnicodeDecodeError):
            local_documents[name] = None
        documents_parsed += 1
    return documents, local_documents, documents_parsed


def _field_map(rows, name):
    result = {}
    for row in rows:
        ident = row.get("id")
        if not isinstance(ident, str) or not ident or ident in result:
            raise EvidenceIndexError(f"{name} contains a missing or duplicate parameter ID")
        result[ident] = row
    return result


def _validate_sources(documents, expected_count=56):
    try:
        atlas_rows = documents["atlas"]["fields"]
        matrix = documents["allowlist"]
        matrix_rows = matrix["fields"]
        proof_rows = documents["proof_cards"]["cards"]
        catalog = documents["app_catalog"]["registry"]
        catalog_rows = catalog["parameters"]
    except (KeyError, TypeError) as exc:
        raise EvidenceIndexError("canonical source structure is incomplete") from exc

    if type(expected_count) is not int or expected_count < 1:
        raise EvidenceIndexError("expected_count must be a positive integer")
    if (
        len(atlas_rows) != expected_count
        or len(matrix_rows) != expected_count
        or len(proof_rows) != expected_count
        or len(catalog_rows) != expected_count
        or matrix.get("candidate_count") != expected_count
        or catalog.get("candidate_count") != expected_count
        or catalog.get("writable_count") != 0
        or matrix.get("general_android_write_allowlist") != []
    ):
        raise EvidenceIndexError("candidate count or read-only baseline changed; review required")

    atlas = _field_map(atlas_rows, "atlas")
    matrix_fields = _field_map(matrix_rows, "allowlist")
    proof_cards = _field_map(proof_rows, "proof cards")
    app_catalog = _field_map(catalog_rows, "app catalog")
    expected_ids = [row["id"] for row in atlas_rows]
    if any(list(mapped) != expected_ids for mapped in (matrix_fields, proof_cards, app_catalog)):
        raise EvidenceIndexError("canonical sources have conflicting or misordered parameter IDs")

    for ident in expected_ids:
        a, m, c = atlas[ident], matrix_fields[ident], app_catalog[ident]
        if (
            a.get("relative_offset") != m.get("layer_relative_offset")
            or a.get("width_bytes") != m.get("decoded_width_bytes")
        ):
            raise EvidenceIndexError(f"location conflict for {ident}")
        if m.get("edit_allowed_in_android_general") is not False:
            raise EvidenceIndexError(f"write permission is not explicitly false for {ident}")
        access = c.get("access", {})
        if any(access.get(key) is not False for key in ("can_stage_edit", "can_export_installable", "can_transmit")):
            raise EvidenceIndexError(f"app catalog is not read-only for {ident}")
    return atlas, matrix_fields, proof_cards, app_catalog, expected_ids


def _validate_manifests(documents, expected_count):
    try:
        os101 = documents["os101_manifest"]["results"]
        dsp = documents["dsp_domain_manifest"]["results"]
        support = documents["dsp_support_manifest"]["results"]
        compact = documents["compact_map_manifest"]["results"]
        checks = (
            documents["os101_manifest"].get("task") == "C-PC1X-084"
            and os101.get("field_count") == 18
            and os101.get("layers") == 416
            and os101.get("editing_authorized") is False
            and documents["dsp_domain_manifest"].get("task") == "C-PC1X-086"
            and dsp.get("layers") == 416
            and dsp.get("editing_authorized") is False
            and documents["dsp_support_manifest"].get("task") == "C-PC1X-087"
            and support.get("layers") == 416
            and support.get("editing_authorized") is False
            and documents["compact_map_manifest"].get("task") == "C-PC1X-089"
            and compact.get("atlas_fields") == expected_count
            and compact.get("now_mapped", 0) + compact.get("still_unmapped", 0) == expected_count
            and compact.get("editing_authorized") is False
        )
    except (KeyError, TypeError) as exc:
        raise EvidenceIndexError("aggregate evidence manifests are incomplete") from exc
    if not checks:
        raise EvidenceIndexError("aggregate evidence manifest conflicts with the read-only 56-field baseline")
    return os101, dsp, support, compact


def _int_value(value):
    if type(value) is int:
        return value
    if not isinstance(value, str):
        return None
    try:
        return int(value, 16)
    except ValueError:
        return None


def _semantic_source_status(value):
    if not isinstance(value, str) or not value.strip():
        return "UNKNOWN"
    normalized = value.strip().casefold()
    if normalized in {"unknown", "untested", "not tested"}:
        return "UNKNOWN"
    return "source_text_available"


def build_index(documents, local_documents, fingerprints, references, source_commit="UNKNOWN", expected_count=56):
    """Build a compact query index containing pointers, not a second parameter atlas."""
    atlas, matrix, proof, catalog, ids = _validate_sources(documents, expected_count)
    os101_manifest, dsp_manifest, support_manifest, compact_manifest = _validate_manifests(documents, expected_count)
    local_status = {}
    for name in LOCAL_SUMMARIES:
        fingerprint_status = fingerprints.get(references[name], {}).get("status", "missing")
        local_status[name] = (
            "verified"
            if fingerprint_status == "hash_match" and isinstance(local_documents.get(name), dict)
            else "invalid_json"
            if fingerprint_status == "hash_match"
            else fingerprint_status
        )

    compact_local = local_documents.get("compact_mapping")
    mapped_ids = None
    if isinstance(compact_local, dict):
        unmapped = compact_local.get("unmapped_fields")
        if (
            isinstance(unmapped, list)
            and len(unmapped) == compact_manifest["still_unmapped"]
            and len(set(unmapped)) == len(unmapped)
            and set(unmapped).issubset(ids)
        ):
            mapped_ids = set(ids) - set(unmapped)

    variability = local_documents.get("os101_variability")
    per_field_variability = variability.get("per_field", {}) if isinstance(variability, dict) else {}
    conditional = local_documents.get("dsp_conditional_domains")
    support = local_documents.get("dsp_code_support")

    records = []
    pc2_domain_count = 0
    for ident in ids:
        a, m, p, c = atlas[ident], matrix[ident], proof[ident], catalog[ident]
        position_rows = []
        for position in m.get("projected_offsets", []):
            position_rows.append({
                "layer": position.get("layer"),
                **{space: position.get(space) for space in COORDINATE_SPACES},
            })

        pc2_values = list(m.get("observed_pc2_value_set_only") or [])
        if pc2_values:
            pc2_domain_count += 1
        os101_domain = per_field_variability.get(ident)
        if isinstance(os101_domain, dict):
            os101_domain = {
                key: os101_domain[key]
                for key in ("present", "absent", "distinct_values", "min", "max", "domain_class", "values")
                if key in os101_domain
            }
            os101_domain["status"] = "observed aggregate only; not a valid or writable range"
        else:
            os101_domain = {
                "status": "UNKNOWN",
                "reason": "verified local-only OS 1.01 variability summary unavailable for this ID",
            }

        dsp_domains = None
        if ident in DOMAIN_FIELD_IDS and isinstance(conditional, dict) and isinstance(support, dict):
            selector = DOMAIN_FIELD_IDS[ident]
            per_algorithm = {}
            for algorithm, domain in conditional.get(f"{selector}_domain_per_algorithm", {}).items():
                support_row = support.get("per_algorithm", {}).get(algorithm, {}).get(selector, {})
                per_algorithm[algorithm] = {
                    "layers": domain.get("layers"),
                    "observed_raw_values": domain.get("values"),
                    "support_counts": support_row.get("codes"),
                }
            if per_algorithm:
                dsp_domains = {
                    "status": "observed aggregate by OS 1.01 factory algorithm; not a valid DSP domain",
                    "per_algorithm": per_algorithm,
                }
        if dsp_domains is None and ident in DOMAIN_FIELD_IDS:
            dsp_domains = {"status": "UNKNOWN", "reason": "verified local-only DSP aggregate unavailable"}

        context = m.get("context", {})
        pc1x_context = context.get("pc1x_projection", {})
        pc2_context = context.get("pc2_gui", {})
        access = c.get("access", {})
        records.append({
            "id": ident,
            "category": p.get("category", "UNKNOWN"),
            "claims": {
                "localization": {
                    "status": "candidate",
                    "layer_relative_offset": a.get("relative_offset"),
                    "width_bytes": a.get("width_bytes"),
                    "coordinate_candidates": position_rows,
                },
                "semantics": {
                    "pc2": _semantic_source_status(a.get("semantics_pc2")),
                    "pc1x_os101": _semantic_source_status(a.get("semantics_pc1x_os101")),
                    "pc1x_os202": _semantic_source_status(a.get("semantics_pc1x_os202")),
                    "source_ref": f"{references['atlas']}#fields[id={ident}]",
                    "status": "source-text availability only; meanings are not inferred or merged",
                },
                "domain": {
                    "status": "observations only; valid PC1X write range is not established",
                    "pc2_observed_values_hex": pc2_values,
                    "pc1x_os101_observed_summary": os101_domain,
                    "pc1x_os101_dsp_by_algorithm": dsp_domains,
                    "valid_write_range_source_text": m.get("valid_write_range", "UNKNOWN"),
                },
                "authorization": {
                    "status": "read_only",
                    "general_android_edit_allowed": m.get("edit_allowed_in_android_general"),
                    "can_stage_edit": access.get("can_stage_edit"),
                    "can_export_installable": access.get("can_export_installable"),
                    "can_transmit": access.get("can_transmit"),
                },
            },
            "compact_mapping": (
                "mapped_candidate"
                if mapped_ids is not None and ident in mapped_ids
                else "unmapped_candidate"
                if mapped_ids is not None
                else "UNKNOWN"
            ),
            "contexts": {
                "pc2_model_and_software": pc2_context.get("model", "UNKNOWN"),
                "pc2_program_and_algorithm": pc2_context.get("program_and_algorithm", "UNKNOWN"),
                "pc1x_reported_os": pc1x_context.get("reported_os", "UNKNOWN"),
                "pc1x_os202": f"2.02: {pc1x_context.get('os_202', 'UNKNOWN')}",
                "pc1x_layer_projection": pc1x_context.get("layers", "UNKNOWN"),
            },
            "evidence_tiers": [entry.get("tier", "UNKNOWN") for entry in a.get("evidence_levels", [])],
            "blockers": {
                "missing_proof": m.get("missing_proof", "UNKNOWN"),
                "ambiguity": m.get("ambiguity", "UNKNOWN"),
                "device_status": m.get("device_field_level_status", "UNKNOWN"),
            },
            "source_refs": {
                "atlas": f"{references['atlas']}#fields[id={ident}]",
                "allowlist": f"{references['allowlist']}#fields[id={ident}]",
                "proof_card": f"{references['proof_cards']}#cards[id={ident}]",
                "app_catalog": f"{references['app_catalog']}#registry.parameters[id={ident}]",
            },
        })

    compact_count = compact_manifest["now_mapped"]
    os101_ids = set(per_field_variability).intersection(ids)
    metrics = {
        "catalog_candidates": {"count": len(ids), "denominator": expected_count, "status": "candidate registry only"},
        "candidate_positions": {"count": len(ids), "denominator": expected_count, "status": "offset candidates; not universal verification"},
        "pc1x_semantics": {
            "count": None,
            "denominator": expected_count,
            "unknown": None,
            "status": "UNKNOWN as an aggregate; verbatim PC2/PC1X OS-specific claims remain per-field",
        },
        "compact_mappings": {
            "count": compact_count,
            "denominator": expected_count,
            "unknown": compact_manifest["still_unmapped"],
            "status": "aggregate structural mapping from C-PC1X-089; per-ID status is UNKNOWN without verified local summary",
        },
        "general_android_writable": {"count": 0, "denominator": expected_count, "status": "explicitly read-only"},
        "pc2_observed_value_sets": {
            "count": pc2_domain_count,
            "denominator": expected_count,
            "unknown": expected_count - pc2_domain_count,
            "status": "PC2 observations only; not PC1X domains",
        },
        "pc1x_os101_factory_domain_summaries": {
            "inspector_fields": os101_manifest["field_count"],
            "inspector_field_denominator": os101_manifest["field_count"],
            "catalog_ids_available": (
                len(os101_ids)
                if local_status["os101_variability"] == "verified" and isinstance(variability, dict)
                else None
            ),
            "catalog_denominator": expected_count,
            "catalog_ids_unknown": (
                expected_count - len(os101_ids)
                if local_status["os101_variability"] == "verified" and isinstance(variability, dict)
                else expected_count
            ),
            "status": "observed aggregates; missing per-ID data remains UNKNOWN",
        },
        "pc1x_os202_domains": {
            "count": None,
            "denominator": expected_count,
            "unknown": expected_count,
            "status": "UNKNOWN in this index",
        },
    }
    return {
        "schema": SCHEMA,
        "source_commit": source_commit,
        "inputs": [
            {"path": path, **fingerprints[path]}
            for path in sorted(fingerprints)
        ],
        "local_summary_status": local_status,
        "metrics": metrics,
        "records": records,
        "limits": [
            "This is a derived search index, not a second atlas or source of truth.",
            "Offsets and observed values are candidates/observations only; they do not establish PC1X semantics, valid ranges, causality or writability.",
            "Compact per-ID status and OS 1.01 domains are UNKNOWN unless the matching local-only aggregate hash is verified.",
            "No write capability is granted by evidence presence or query results.",
        ],
    }


def load_index(root=ROOT, cache_path=None, local_root=None, expected_count=56):
    started = time.perf_counter()
    root = Path(root).resolve()
    cache_path = Path(cache_path or _default_cache_path()).resolve()
    try:
        cache_path.relative_to(root)
    except ValueError:
        pass
    else:
        raise EvidenceIndexError("cache must remain outside the repository")

    source_bytes, local_bytes, fingerprints, references, bytes_read, early_documents = _read_inputs(root, local_root)
    current_commit = _git_commit(root)
    cache_key = _sha256(_json_bytes(fingerprints))
    cached = None
    cache_bytes_read = 0
    try:
        cached_bytes = cache_path.read_bytes()
        cache_bytes_read = len(cached_bytes)
        cached = json.loads(cached_bytes)
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        pass

    cache_hit = False
    inputs_parsed = len(early_documents)
    cache_needs_write = True
    cached_index_bytes = None
    serialized_index = None
    if (
        isinstance(cached, dict)
        and cached.get("schema") == SCHEMA
        and cached.get("cache_key") == cache_key
        and isinstance(cached.get("index"), dict)
    ):
        candidate_bytes = _json_bytes(cached["index"])
        if cached.get("index_sha256") == _sha256(candidate_bytes):
            serialized_index = candidate_bytes
            cached_index_bytes = len(candidate_bytes)
            index = cached["index"]
            if index.get("source_commit") != current_commit:
                index = dict(index)
                index["source_commit"] = current_commit
            else:
                cache_needs_write = False
            cache_hit = True
    if not cache_hit:
        documents, local_documents, inputs_parsed = _decode_inputs(source_bytes, local_bytes, early_documents)
        index = build_index(documents, local_documents, fingerprints, references, current_commit, expected_count)

    if serialized_index is None:
        serialized_index = _json_bytes(index)
    index_size = len(serialized_index)
    cache_bytes_written = 0
    if cache_needs_write:
        payload = {
            "schema": SCHEMA,
            "cache_key": cache_key,
            "index_sha256": _sha256(serialized_index),
            "index_bytes": index_size,
            "index": index,
        }
        payload_bytes = _json_bytes(payload)
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("wb", dir=cache_path.parent, prefix=".pc1x-index-", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(payload_bytes)
        os.replace(temporary, cache_path)
        cache_bytes_written = len(payload_bytes)

    stats = {
        "cache_hit": cache_hit,
        "source_bytes_read": bytes_read,
        "cache_bytes_read": cache_bytes_read,
        "cache_bytes_written": cache_bytes_written,
        "documents_parsed": inputs_parsed,
        "index_bytes": cached_index_bytes if cached_index_bytes is not None else index_size,
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 3),
    }
    return index, stats


def _observed_values(record, source="any"):
    values = set()
    domain = record.get("claims", {}).get("domain", {})
    if source in ("any", "pc2"):
        for encoded in domain.get("pc2_observed_values_hex", []):
            parsed = _int_value(encoded)
            if parsed is not None:
                values.add(parsed)
    if source in ("any", "pc1x-os101"):
        summary = domain.get("pc1x_os101_observed_summary", {})
        if isinstance(summary, dict) and isinstance(summary.get("values"), list):
            values.update(value for value in summary["values"] if type(value) is int)
    if source in ("any", "pc1x-os101-dsp"):
        dsp = domain.get("pc1x_os101_dsp_by_algorithm")
        if isinstance(dsp, dict):
            for algorithm in dsp.get("per_algorithm", {}).values():
                values.update(value for value in algorithm.get("observed_raw_values", []) if type(value) is int)
    return values


def query_index(index, *, ident=None, coordinate_format=None, position=None, os_context=None,
                domain_value=None, domain_source="any", evidence=None, blocker=None):
    selected = []
    for record in index["records"]:
        if ident and ident.casefold() not in record["id"].casefold():
            continue
        location = record["claims"]["localization"]
        if coordinate_format and not any(
            row.get(coordinate_format) is not None for row in location["coordinate_candidates"]
        ):
            continue
        if position is not None:
            candidates = [] if coordinate_format else [location["layer_relative_offset"]]
            for row in location["coordinate_candidates"]:
                spaces = (coordinate_format,) if coordinate_format else COORDINATE_SPACES
                for space in spaces:
                    span = row.get(space)
                    if isinstance(span, list):
                        candidates.extend(value for value in span if type(value) is int)
                    elif type(span) is int:
                        candidates.append(span)
            if position not in candidates:
                continue
        if os_context and os_context.casefold() not in json.dumps(record["contexts"], ensure_ascii=True).casefold():
            continue
        if domain_value is not None and domain_value not in _observed_values(record, domain_source):
            continue
        if evidence and not any(evidence.casefold() in tier.casefold() for tier in record["evidence_tiers"]):
            continue
        if blocker and not any(blocker.casefold() in str(value).casefold() for value in record["blockers"].values()):
            continue
        selected.append(record)
    return selected


def _parse_integer(text):
    try:
        return int(text, 0)
    except ValueError:
        try:
            return int(text, 10)
        except ValueError as exc:
            raise argparse.ArgumentTypeError("expected decimal or 0x-prefixed integer") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="local-only cache path (default under LOCALAPPDATA)")
    parser.add_argument("--id", dest="ident", help="case-insensitive substring of a canonical candidate ID")
    parser.add_argument(
        "--format", dest="coordinate_format", choices=COORDINATE_SPACES,
        help="candidate coordinate space; not a claim about a universal wire format",
    )
    parser.add_argument("--position", type=_parse_integer, help="candidate coordinate or layer-relative position")
    parser.add_argument("--os", dest="os_context", help="substring of an explicit source OS/model context")
    parser.add_argument("--domain-value", type=_parse_integer, help="observed raw value (decimal or 0x-prefixed)")
    parser.add_argument(
        "--domain-source",
        choices=("any", "pc2", "pc1x-os101", "pc1x-os101-dsp"),
        default="any",
        help="provenance for --domain-value; default searches all observed sources without merging their labels",
    )
    parser.add_argument("--evidence", help="substring of an evidence tier such as STAT_PC2")
    parser.add_argument("--blocker", help="substring of a field-specific missing-proof/blocker note")
    parser.add_argument("--json", action="store_true", help="emit concise JSON instead of text")
    args = parser.parse_args(argv)

    try:
        index, stats = load_index(ROOT, args.cache)
    except EvidenceIndexError as exc:
        parser.error(str(exc))
    filters = {
        "id": args.ident,
        "format": args.coordinate_format,
        "position": args.position,
        "os": args.os_context,
        "domain_value": args.domain_value,
        "domain_source": args.domain_source,
        "evidence": args.evidence,
        "blocker": args.blocker,
    }
    has_filter = any(value is not None for key, value in filters.items() if key != "domain_source")
    matches = query_index(
        index,
        ident=args.ident,
        coordinate_format=args.coordinate_format,
        position=args.position,
        os_context=args.os_context,
        domain_value=args.domain_value,
        domain_source=args.domain_source,
        evidence=args.evidence,
        blocker=args.blocker,
    ) if has_filter else []
    if args.json:
        print(json.dumps({
            "schema": SCHEMA,
            "source_commit": index["source_commit"],
            "query": filters,
            "metrics": index["metrics"],
            "match_count": len(matches),
            "matches": matches,
            "run": stats,
        }, ensure_ascii=True, indent=2))
    else:
        print(
            f"PC1X evidence index | {index['source_commit']} | "
            f"{'cache hit' if stats['cache_hit'] else 'rebuilt'} | "
            f"{stats['source_bytes_read']} source bytes | {stats['index_bytes']} index bytes | "
            f"{stats['elapsed_ms']} ms"
        )
        print(
            f"Candidates {index['metrics']['catalog_candidates']['count']}/"
            f"{index['metrics']['catalog_candidates']['denominator']} | "
            f"compact mapped {index['metrics']['compact_mappings']['count']}/"
            f"{index['metrics']['compact_mappings']['denominator']} | "
            f"writable {index['metrics']['general_android_writable']['count']}/"
            f"{index['metrics']['general_android_writable']['denominator']} | "
            f"OS 2.02 domains UNKNOWN"
        )
        if not has_filter:
            print("No filter supplied; use --id, --format/--position, --os, --domain-value, --evidence or --blocker.")
        else:
            for record in matches:
                print(
                    f"{record['id']} | +{record['claims']['localization']['layer_relative_offset']} | "
                    f"{','.join(record['evidence_tiers']) or 'UNKNOWN'} | "
                    f"compact={record['compact_mapping']} | writable=NO"
                )
            if not matches:
                print("No matching indexed candidates.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
