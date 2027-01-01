"""Check OpenLane results. Missing evidence is a failure."""
import json
import math
from pathlib import Path
import sys

final = Path(sys.argv[1])
metrics = json.loads((final / "metrics.json").read_text())
for path in ["gds/counter.gds", "def/counter.def", "lef/counter.lef", "nl/counter.nl.v"]:
    if not (final / path).stat().st_size:
        raise SystemExit(f"Empty {path}")
for key in ("route__drc_errors", "magic__drc_error__count", "klayout__drc_error__count",
            "design__lvs_error__count", "antenna__violating__nets", "antenna__violating__pins",
            "timing__setup__tns", "timing__hold__tns", "timing__setup__ws", "timing__hold__ws"):
    if key not in metrics:
        raise SystemExit(f"Missing metric {key}")
    value = float(metrics[key])
    print(key, value)
    if not math.isfinite(value) or (value < 0 if key.endswith("__ws") else value != 0):
        raise SystemExit(f"Check failed for {key}")
print("PASS: SKY130 layout files, reported DRC, LVS, antenna and timing")
