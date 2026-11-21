"""Additional semantic-contract invariants not expressible portably in JSON Schema.
Research-only. No PC1X writes or inference from PC2.
"""
from __future__ import annotations

from typing import Any


def validate_semantic_invariants(document: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    device = document.get("device", {})
    seen: set[tuple[str, str, str | None, int | None]] = set()
    for index, param in enumerate(document.get("parameters", [])):
        context = param.get("context", {})
        if context.get("model") != device.get("model") or context.get("os_version") != device.get("os_version"):
            errors.append(f"parameters[{index}]: device context mismatch")
        key = (param.get("id"), context.get("os_version"), context.get("program"), context.get("layer"))
        if key in seen:
            errors.append(f"parameters[{index}]: duplicate parameter/context identity")
        seen.add(key)
        domain = param.get("domain", {})
        if domain.get("status") == "known" and domain.get("kind") in ("integer_range", "decimal_range"):
            minimum, maximum = domain.get("minimum"), domain.get("maximum")
            if isinstance(minimum, (int, float)) and isinstance(maximum, (int, float)):
                if minimum > maximum:
                    errors.append(f"parameters[{index}]: minimum exceeds maximum")
                if domain["kind"] == "integer_range" and (type(minimum) is not int or type(maximum) is not int):
                    errors.append(f"parameters[{index}]: integer_range requires integer bounds")
    return errors
