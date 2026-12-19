"""Interpret explicitly observed Program-common FX points without enabling edits."""
import json
from pathlib import Path


CATALOG = Path(__file__).resolve().parents[1] / "evidence/pc1x-program-common-fx-observed.json"


def decode(identifier, raw, context, catalog=None):
    if type(raw) is not int or not 0 <= raw <= 65535:
        raise ValueError("raw value must be an unsigned 16-bit integer")
    if not isinstance(context, dict):
        raise ValueError("context must be a mapping")
    catalog = catalog if catalog is not None else json.loads(CATALOG.read_text(encoding="utf-8"))
    candidates = [row for row in catalog["observations"] if row["id"] == identifier]
    result = {"raw": raw, "status": "unverified", "label": None, "editing_authorized": False}
    if len(candidates) != 1:
        return result
    observation = candidates[0]
    if raw >= 1 << (8 * observation.get("width", 1)):
        return result
    expected = {key: observation[key] for key in ("program", "slot", "effect", "os_reported")}
    if any(context.get(key) != value for key, value in expected.items()):
        return result
    if not isinstance(context.get("provenance"), str) or not context["provenance"].strip():
        return result
    if context.get("restore_exact") is not True:
        return result
    label = observation["points"].get(str(raw))
    if label is not None:
        result.update(status="observed_in_declared_context", label=label)
    return result
