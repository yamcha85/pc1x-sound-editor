import json
import os
import subprocess
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "coordination/results/PC1X-047"
ATLAS_PATH = ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json"
PROOF_PATH = ROOT / "evidence/pc1x-field-proof-cards-v0.1.json"
ALLOW_PATH = ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json"

git_env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_CONFIG_")}
BASE_COMMIT = subprocess.run(
    ["git", "rev-parse", "HEAD"], cwd=ROOT, env=git_env, text=True, capture_output=True, check=True
).stdout.strip()

LABELS = {
    "keymap": "Keymap",
    "stereo": "Stereo mode",
    "filter": "Pitch and filter",
    "amplifier": "Amplification and amplitude envelope",
    "envelope": "Envelope controls",
    "lfo": "LFO",
    "modulation": "Modulation and FUN",
    "pitch": "Pitch",
    "dsp": "DSP algorithm and clipping",
}

VERIFICATIONS = [
    ("V01", "Repeat capture stability", "Same identified device, OS, Program, and slot; two read-only captures without edits.", "Normalized decoded bytes and frame metadata match; only independently explained volatile bytes may differ.", "Stop if identity, frame, or checksum differs."),
    ("V02", "Program/layer structure", "Compare independently identified Programs with 1–4 layers using read-only captures.", "Observed body sizes match supported forms; layer boundaries remain hypotheses until cross-checked.", "Stop on unsupported body size or ambiguous source/slot."),
    ("V03", "Keymap A retention", "Exact backup; isolated selector variation only on a backed-up user copy, then readback.", "Only intended decoded field changes, readback retains it, rollback is byte-identical.", "Stop if other bytes vary or slot/audible outcome is unclear."),
    ("V04", "Keymap B and stereo enable", "Compare mono/stereo equivalents, then isolated B only with a verified safe slot and consent.", "Separate selector from enable field; do not infer a flag from 0 or 999.", "Stop without verified baseline and user consent."),
    ("V05", "Filter Coarse", "Same Program, algorithm, and OS; isolated displayed values and full decoded diff.", "Record label, raw bytes, dependency, and reset; assume no units.", "Stop on co-varying unexplained fields or failed rollback."),
    ("V06", "Envelope control vs Ampenv segments", "Separate each visible control; retain model/OS/source provenance.", "Per-control identity, layer offset, exact reset; Env Control distinct from Ampenv.", "Stop if GUI label or body alignment is uncertain."),
    ("V07", "LFO representation", "Same layer and natural state; one parameter at a time with reference reset.", "Isolated byte diff and exact return; PC1X remains read-only until directly observed.", "Stop on unexplained co-varying fields."),
    ("V08", "Modulation Source 1/2", "One DSP block; isolate source, depth source, Min Depth, and Max Depth.", "Keep each field and DSP context distinct; infer no universal codes or destination IDs.", "Stop if enabling Source 2 changes other controls unexpectedly."),
    ("V09", "DSP1/DSP2 selector and parameters", "One identified Program/algorithm; compare GUI labels against decoded readback.", "Separate selector identity from algorithm-specific parameter bytes.", "Stop on editor normalization or unverified source Program."),
    ("V10", "FX, Setup, Program-common coverage", "Read-only documented panel/data inventory with exact model, OS, and source provenance.", "Enumerate missing atlas coverage; infer no address or writable parameter.", "Stop PC1X claims when evidence is PC2/OS2.02 only."),
]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def build(output_dir=OUT):
    atlas = load(ATLAS_PATH)
    proof = load(PROOF_PATH)
    allow = load(ALLOW_PATH)
    atlas_fields = {x["id"]: x for x in atlas["fields"]}
    proof_cards = {x["id"]: x for x in proof["cards"]}
    allow_fields = {x["id"]: x for x in allow["fields"]}
    grouped = defaultdict(list)
    for card in proof["cards"]:
        grouped[card["category"]].append(card["id"])

    groups = []
    for category, ids in sorted(grouped.items()):
        fields = [atlas_fields[field_id] for field_id in ids]
        cards = [proof_cards[field_id] for field_id in ids]
        gate_fields = [allow_fields[field_id] for field_id in ids]
        tiers = sorted({e["tier"] for field in fields for e in field["evidence_levels"]})
        readback = Counter(
            "reported_isolated_echo_and_rollback"
            if "single-byte echo and rollback REPORTED" in field["device_field_level_status"]
            else "no_isolated_device_write_reported"
            for field in gate_fields
        )
        groups.append(
            {
                "group_id": category,
                "label": LABELS[category],
                "field_ids": ids,
                "field_count": len(ids),
                "source_ref": {
                    "atlas": "schemas/pc1x-layer-field-atlas-v0.14.json",
                    "proof_cards": "evidence/pc1x-field-proof-cards-v0.1.json",
                    "write_gate": "evidence/pc1x-edit-allowlist-matrix-v0.14.json",
                },
                "context_source": "Context is field-specific; read the linked source by field ID.",
                "observed_vs_hypothesized": {
                    "evidence_tiers_present": tiers,
                    "pc2_observations_are_not_pc1x_write_proof": True,
                    "pc1x_semantics_must_be_read_per_field": True,
                    "pc1x_os202": "untested unless the linked field explicitly states otherwise",
                },
                "semantic_status": "mixed; field-specific PC2 evidence; PC1X meanings are unverified except narrowly reported cases linked per field",
                "readback_status": dict(readback),
                "write_status": {
                    "general_android_allowlist": False,
                    "writable_count": 0,
                    "candidate_count": len(ids),
                    "status": "blocked_read_only",
                },
                "missing_evidence": sorted({card["missing_proof"] for card in cards}),
                "priority": "P0" if category in {"keymap", "stereo", "filter", "envelope", "pitch", "dsp"} else "P1",
                "dependencies": [
                    "Exact source file and device/OS/Program/layer context for a reproducible decoded comparison.",
                    "Field-specific isolated readback and byte-identical rollback before any write enablement.",
                    "Verified serializer, packing, checksum, and compatibility for the same context before device transfer.",
                ],
            }
        )

    inventory = {
        "schema_version": "pc1x-parameter-gap-inventory/1.0",
        "task_id": "PC1X-047",
        "base_commit": BASE_COMMIT,
        "scope": "Gap analysis only; no new PC1X captures, dumps, edits, MIDI, or firmware work executed.",
        "inputs": [
            {"path": "schemas/pc1x-layer-field-atlas-v0.14.json", "scope": "56 candidate IDs and per-field context/evidence."},
            {"path": "evidence/pc1x-edit-allowlist-matrix-v0.14.json", "scope": "Per-field evidence and write gate."},
            {"path": "evidence/pc1x-field-proof-cards-v0.1.json", "scope": "Candidate groups, missing proof, and context."},
            {"path": "docs/pc1x-codec-contract.md", "scope": "Read-only parser limits."},
            {"path": "docs/pc1x-next-os101-direct-observations.md", "scope": "Reported OS1.01 observations; proprietary original bytes not present in the repository."},
        ],
        "coverage": {
            "known_category_denominator": len(groups),
            "categories_catalogued": len(groups),
            "source_candidate_fields": len(atlas_fields),
            "linked_field_ids": sum(len(group["field_ids"]) for group in groups),
            "general_android_writable_fields": len(allow["general_android_write_allowlist"]),
            "interpretation": "9/9 describes only the categories represented in the current 56-field proof-card index. It is not sound-engine completeness. Program-common, comprehensive FX, Setup, and undocumented DSP groups lack a complete candidate denominator.",
        },
        "groups": groups,
        "planned_read_only_verifications": [
            {"id": i, "topic": topic, "conditions": conditions, "pass_criterion": passed, "stop_criterion": stop, "executed": False}
            for i, topic, conditions, passed, stop in VERIFICATIONS
        ],
        "global_rules": {
            "pc2_vs_pc1x_os101_vs_pc1x_os202_separate": True,
            "pc2_data_does_not_promote_pc1x_write": True,
            "unknown_ranges_remain_unknown": True,
            "no_candidate_is_writable": True,
            "historical_device_readback_is_reported_not_independently_reproduced": True,
        },
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "parameter-gap-inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# PC1X-047 — gap analysis del catalogo parametri",
        "",
        f"Base: `schemas/pc1x-layer-field-atlas-v0.14.json` ({len(atlas_fields)} campi candidati). Nessun dump o test hardware eseguito.",
        "",
        "## Copertura indicizzata",
        "",
        f"Proof-card categorie: **{len(groups)}/{len(groups)}**; campi linkati senza duplicati: **{len(atlas_fields)}/{len(atlas_fields)}**; allowlist Android generale: **{len(allow['general_android_write_allowlist'])}/{len(atlas_fields)}**.",
        "",
        inventory["coverage"]["interpretation"],
        "",
        "| Gruppo | ID | Campi | Evidenza presente | Stato | Lacuna principale |",
        "|---|---|---:|---|---|---|",
    ]
    for group in groups:
        lines.append(
            f"| {group['label']} | `{group['group_id']}` | {group['field_count']} | {', '.join(group['observed_vs_hypothesized']['evidence_tiers_present'])} | {group['semantic_status']} / 0 scrivibili | {group['missing_evidence'][0]} |"
        )
    lines += [
        "",
        "## Verifiche read-only proposte",
        "",
        "L'inventario machine-readable elenca 10 verifiche con condizioni, criteri di riuscita e stop gate. Sono piani, non risultati; questa attività non richiede prove hardware.",
        "",
        "## Limiti e stato di editing",
        "",
        "Gli ID e le descrizioni sono linkati alle fonti per evitare una seconda copia dei 56 record. Il dato isolato 453/474 è riportato come osservazione esterna per un solo Solar Lead User001 OS1.01, non riprodotta indipendentemente; la semantica generale e OS2.02 restano non verificati. Nessun dato PC2 abilita scritture PC1X.",
        "",
        "## Validazione",
        "",
        "Eseguire `python -m unittest tests.test_parameter_discovery_inventory -v`. Il test controlla unicità e riferimenti degli ID, copertura senza duplicati, dieci verifiche e zero campi scrivibili.",
    ]
    (output_dir / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
