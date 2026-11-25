"""Create toy data for the offline CLI; never creates PC1X Program data."""
import hashlib
import json
import sys
from pathlib import Path

directory = Path(sys.argv[1])
directory.mkdir(parents=True, exist_ok=True)
before = bytes(1218)
after = bytearray(before)
after[474] = 32

def spec(name, data):
    (directory / name).write_bytes(data)
    return {"path": name, "sha256": hashlib.sha256(data).hexdigest(), "codec": "decoded_body",
            "bytes": len(data), "body_bytes": len(data), "program": "SYNTHETIC", "slot": "UNKNOWN",
            "os": "UNKNOWN", "layer": 0, "algorithm": "UNKNOWN", "timestamp": None}

experiment = {"id": "toy", "source": "SYNTHETIC", "action": "change one toy byte",
              "layout": "pc1x_observed_290_232", "confounders": ["synthetic geometry only"],
              "before": spec("a.body", before), "after": spec("b.body", after)}
(directory / "experiment.json").write_text(
    json.dumps({"schema_version": "pc1x-discovery-experiments/1", "experiments": [experiment]}, indent=2) + "\n",
    encoding="utf-8"
)
