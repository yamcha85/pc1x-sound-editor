#!/usr/bin/env python3
"""Validate the synthetic read-only overlay for the PC1X semantic contract."""
import argparse
import json
import math
import sys
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "C-PC1X-059"))
from validate_coverage import load_json


def matches_type(value, value_type):
    if value_type == "decimal":
        return type(value) is int or (type(value) is float and math.isfinite(value))
    return type(value) is {"integer": int, "boolean": bool, "string": str}[value_type]


def validate(graph, schema):
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(graph)
    nodes = {node["parameter_id"]: node for node in graph["nodes"]}
    if len(nodes) != len(graph["nodes"]):
        raise ValueError("Duplicate parameter ID")

    prerequisites = {}
    for parameter_id, node in nodes.items():
        refs = set(node["requires"])
        missing = refs - nodes.keys()
        if missing:
            raise ValueError(f"{parameter_id}: missing references {sorted(missing)}")
        for field in ("visible_when", "editable_when"):
            if not set(node[field]["refs"]) <= refs:
                raise ValueError(f"{parameter_id}: {field} references must appear in requires")
        if refs and node["visible_when"]["state"] != "unknown":
            raise ValueError(f"{parameter_id}: visibility dependencies are unverified")
        domain, value_type = node["allowed_values"], node["value_type"]
        if value_type == "unknown":
            if domain is not None:
                raise ValueError(f"{parameter_id}: unknown type requires a null domain")
        elif domain is None or not all(matches_type(value, value_type) for value in domain):
            raise ValueError(f"{parameter_id}: allowed values must match the declared type")
        prerequisites[parameter_id] = refs

    try:
        order = tuple(TopologicalSorter(prerequisites).static_order())
    except CycleError as exc:
        raise ValueError(f"Cyclic dependency: {exc.args[1]}") from exc

    seen_scenarios = set()
    for scenario in graph["scenarios"]:
        scenario_id, root = scenario["id"], scenario["changed"]
        if scenario_id in seen_scenarios:
            raise ValueError(f"Duplicate scenario ID: {scenario_id}")
        seen_scenarios.add(scenario_id)
        if root not in nodes:
            raise ValueError(f"{scenario_id}: unknown change target {root}")
        affected = {root}
        for parameter_id in order:
            if prerequisites[parameter_id] & affected:
                affected.add(parameter_id)
        if set(scenario["affected"]) != affected:
            raise ValueError(f"{scenario_id}: affected IDs must equal the transitive impact")

    return {
        "status": "valid_read_only",
        "target_os": graph["target"]["os"],
        "identity_verified": False,
        "node_count": len(nodes),
        "scenario_count": len(seen_scenarios),
        "writable_count": 0,
        "parameters": {
            parameter_id: {
                "visibility": node["visible_when"]["state"],
                "visible": node["visible_when"]["state"] != "false",
                "editability": node["editable_when"]["state"],
                "editable": False,
            }
            for parameter_id, node in nodes.items()
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    args = parser.parse_args()
    result = validate(load_json(args.graph), load_json(HERE / "semantic-dependencies.schema.json"))
    print(json.dumps(result, indent=2, sort_keys=True))
