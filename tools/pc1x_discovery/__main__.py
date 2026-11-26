"""python -m tools.pc1x_discovery MANIFEST OUTPUT"""
import argparse
import json
from pathlib import Path
from .engine import analyze, strict_load

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("manifest", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
manifest = strict_load(args.manifest)
directory = args.manifest.resolve().parent
protected = {args.manifest.resolve()}
for experiment in manifest.get("experiments", []):
    for side in ("before", "after"):
        if isinstance(experiment.get(side), dict) and isinstance(experiment[side].get("path"), str):
            protected.add((directory / experiment[side]["path"]).resolve())
if args.output.resolve() in protected:
    parser.error("output must not overwrite the manifest or an input capture")
result = analyze(manifest, directory)
try:
    with args.output.open("x", encoding="utf-8") as output:
        output.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
except FileExistsError:
    parser.error("output must be a new file")
