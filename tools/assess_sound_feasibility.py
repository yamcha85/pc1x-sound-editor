"""Assess a layered pad brief with two local v2 profiles and report blocked intents."""
import argparse
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.pc1x_discovery.engine import strict_load
from tools.pc1x_discovery.frq_firmware_anchor import PC1_SHA
from tools.plan_sound_recipe import BriefError, plan
from tools.inspect_sound import FACTORY, FACTORY_101, FACTORY_101_SHA256
from tools.inspect_dsp_context_v013 import published_dsp_advisory
from tools.sound_inspection_extended import ALGORITHM, DSP1, DSP2

SCHEMAS = ROOT / "schemas"
FACTORY_IDENTITIES = {
    FACTORY: ("2.02", PC1_SHA),
    FACTORY_101: ("1.01", FACTORY_101_SHA256),
}
PINNED_FACTORY_FORMATS = {sha256: format_name for format_name, (_, sha256) in FACTORY_IDENTITIES.items()}
KEYMAP = "keymap_id_candidate"
FILTER = "filter_coarse_candidate_unverified"
ATTACK = "ampenv_attack1_segment_time_candidate"
RELEASE = "ampenv_release1_segment_time_candidate"
REFERENCES = {"Solar Lead": "lead", "Piano & Strings": "piano_strings"}
INTENTS = (
    (KEYMAP, "Sustained body with a distinct bright component", "resource", (),
     "PC1X-146 directory association and OS 1.01 keymap A/B in PC1X-144",
     "Identify the sounding PC1X resource, active layer and allowed IDs in the target OS."),
    (FILTER, "Keep the bright layer distinguishable above the sustained body", "filter/DSP", (KEYMAP,),
     "PC1X-144 OS 1.01 Filter Coarse raw A/B",
     "Prove the active DSP algorithm, PC1X filter units, domain and compatible resource combination."),
    (ATTACK, "Allow the sustained layer to emerge gradually after note onset", "envelope", (KEYMAP,),
     "PC1X-115 structural copy and PC2-only segment display evidence",
     "Anchor the PC1X Attack1 consumer, Natural branch and timing domain for the active layer."),
    (RELEASE, "Keep an audible tail after note release", "envelope", (KEYMAP, ATTACK),
     "PC1X-115 structural copy and PC2-only segment display evidence",
     "Anchor the PC1X Release1 consumer, Note Off behavior and timing domain in the same context."),
)


def check_factory_identity(format_name, os_version, input_sha256=None, *, subject="profile"):
    expected = FACTORY_IDENTITIES.get(format_name)
    if expected is not None:
        expected_os, expected_hash = expected
        if os_version != expected_os or (input_sha256 is not None and input_sha256 != expected_hash):
            raise BriefError(f"Factory {subject} identity is inconsistent")
    elif input_sha256 in PINNED_FACTORY_FORMATS:
        raise BriefError(f"Factory {subject} identity is inconsistent")


def assess(brief, documents, atlas, profile_validator):
    validated = plan(brief)
    goals = validated["timbral_goals"]
    if (validated["family"] != "pad" or goals.get("attack") not in ("moderate", "slow")
            or goals.get("release") != "long" or goals.get("brightness", 0) < 3):
        raise BriefError("Brief is incompatible with the layered pad assessment")

    fields = {item["id"] for item in atlas["fields"]}
    if not {item[0] for item in INTENTS} <= fields:
        raise BriefError("The atlas is missing a required field")
    if len(documents) != 2:
        raise BriefError("Supply two independent v2 profiles")

    profiles = []
    for doc in documents:
        if not profile_validator.is_valid(doc) or doc["comparison"] is not None:
            raise BriefError("Each donor must be a valid standalone v2 profile")
        profile = doc["program"]
        check_factory_identity(profile["format"], profile["os"], profile["input_sha256"])
        layers = profile["layers"]
        if sorted(layer["layer"] for layer in layers) != list(range(1, len(layers) + 1)):
            raise BriefError("Donor layer identities are inconsistent")
        for layer in layers:
            expected = {key: profile[key] for key in ("model", "os", "format")}
            expected["layer"] = layer["layer"]
            for field in layer["fields"].values():
                context = field["context"]
                check_factory_identity(context["format"], context["os"], subject="field context")
                if context != expected:
                    raise BriefError("Donor field context disagrees with profile")
        profiles.append(profile)
    if {profile["program"] for profile in profiles} != REFERENCES.keys():
        raise BriefError("The contrast requires Solar Lead and Piano & Strings")

    os_version = brief.get("constraints", {}).get("os_version", "UNKNOWN")
    matching_context = os_version in {"1.01", "2.02"} and all(
        profile["model"] == "Kurzweil PC1X" and profile["os"] == os_version for profile in profiles)
    operations = []
    for field, intent, family, dependencies, references, missing in INTENTS:
        operations.append({
            "id": field, "intent": intent, "control_family": family, "target_layer": "unassigned",
            "evidence": references, "requires": list(dependencies),
            "feasibility": {"semantics": "unproven", "domain": "unproven", "compatibility": "unproven",
                            "os": "matching_declared_profiles_only" if matching_context else "unverified",
                            "dependencies": "unproven" if dependencies else "none"},
            "specific_missing_requirement": missing, "authorized": False,
        })

    observations = []
    for profile in profiles:
        values = []
        dsp_advisories = []
        for layer in profile["layers"]:
            for field in (KEYMAP, FILTER):
                raw = layer["fields"][field]["raw"]
                values.append({"layer": layer["layer"], "id": field, "raw_status": raw["status"],
                               "observed_raw": raw.get("value")})
            dsp_raw = []
            for field in (ALGORITHM, DSP1, DSP2):
                raw = layer.get("fields", {}).get(field, {}).get("raw", {})
                dsp_raw.append(raw.get("value") if raw.get("status") == "known" else None)
            dsp_advisories.append({"layer": layer["layer"],
                                   **published_dsp_advisory(profile["model"], profile["os"], *dsp_raw)})
        observations.append({"program": profile["program"], "family": REFERENCES[profile["program"]],
                             "model": profile["model"], "os": profile["os"], "format": profile["format"],
                             "input_sha256": profile["input_sha256"], "values": values,
                             "dsp_advisory": dsp_advisories})
    return {
        "schema_version": "pc1x-original-sound-feasibility/1", "installability": validated["installability"],
        "status": "NO_AUTHORIZED_OPERATIONS", "editing_authorized": False,
        "brief": validated["requested_sound"], "contrast_program": "Solar Lead",
        "target": {"model": "Kurzweil PC1X", "os": os_version},
        "proposal": operations, "donor_observations": observations,
        "requirements_ordered": ["Confirm the target PC1X OS and active layer context",
                                 *(operation["specific_missing_requirement"] for operation in operations),
                                 "Verify the controls together with an independent PC1X observation"],
        "historical_scope": "Two isolated OS 1.01 raw A/B comparisons, with no acoustic or combined-control result",
        "identity_scope": "PC1X-147 verifies byte identity only and grants no editing permission",
    }


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("brief", type=Path)
    cli.add_argument("profiles", nargs=2, type=Path)
    args = cli.parse_args(argv)
    try:
        validator = Draft202012Validator(strict_load(SCHEMAS / "pc1x-sound-inspection-v2.schema.json"))
        atlas = strict_load(SCHEMAS / "pc1x-layer-field-atlas-v0.14.json")
        result = assess(strict_load(args.brief), [strict_load(path) for path in args.profiles], atlas, validator)
    except (OSError, ValueError, TypeError) as error:
        cli.error(str(error))
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
