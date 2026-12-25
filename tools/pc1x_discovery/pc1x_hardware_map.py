"""Read-only classifier for the bounded PC1X-171 CPU address map."""
from __future__ import annotations

import json
from pathlib import Path

MAP_PATH = (
    Path(__file__).resolve().parents[2]
    / "coordination"
    / "results"
    / "PC1X-171"
    / "hardware-map.json"
)


def load_hardware_map(path: Path = MAP_PATH) -> dict:
    """Load the checked-in static map; this function performs no device I/O."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != "pc1x-hardware-map/1":
        raise ValueError("unsupported hardware map schema")
    return data


def classify_address(address: int, hardware_map: dict | None = None) -> str | None:
    """Return a known CPU chip-select window ID, or None for an unmapped address.

    The result identifies a static window in the pinned OS 2.02 model. It does
    not claim the physical jumper, installed firmware, runtime access, or a
    semantic register/device operation.
    """
    if type(address) is not int:
        raise ValueError("address must be an integer")
    data = hardware_map if hardware_map is not None else load_hardware_map()
    bits = data.get("cpu_bus", {}).get("external_address_width_bits")
    if type(bits) is not int or bits <= 0 or not 0 <= address < (1 << bits):
        raise ValueError("address is outside the declared CPU address space")

    regions = data.get("regions")
    if not isinstance(regions, list):
        raise ValueError("hardware map regions must be a list")
    matches = []
    for region in regions:
        interval = region.get("address_range", {})
        start, end = interval.get("start"), interval.get("end_exclusive")
        if (type(start) is not int or type(end) is not int or start < 0
                or start >= end or end > (1 << bits)):
            raise ValueError("invalid address range in hardware map")
        region_id = region.get("id")
        if not isinstance(region_id, str) or not region_id:
            raise ValueError("hardware map region is missing an ID")
        if start <= address < end:
            matches.append(region_id)
    if len(matches) > 1:
        raise ValueError("ambiguous overlapping hardware-map regions")
    return matches[0] if matches else None
