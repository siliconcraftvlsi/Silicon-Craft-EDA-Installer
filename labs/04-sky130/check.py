"""Check OpenLane results. Missing evidence is a failure."""
import json
import math
from pathlib import Path
import sys

final = Path(sys.argv[1])
metrics = json.loads((final / "metrics.json").read_text())
for path in ["gds/counter.gds", "def/counter.def", "lef/counter.lef", "nl/counter.nl.v"]:
    if not (final / path).is_file() or not (final / path).stat().st_size:
        raise SystemExit(f"Missing or empty {path}")
for key in ("route__drc_errors", "magic__drc_error__count", "klayout__drc_error__count",
            "design__lvs_error__count", "antenna__violating__nets", "antenna__violating__pins",
            "timing__setup__tns", "timing__hold__tns", "timing__setup__ws", "timing__hold__ws"):
    if key not in metrics:
        raise SystemExit(f"Missing metric {key}")
    value = metrics[key]
    # JSON booleans compare equal to integers in Python. Require the actual type.
    if key.startswith("timing__"):
        if type(value) not in (int, float) or (type(value) is float and not math.isfinite(value)):
            raise SystemExit(f"Invalid timing metric {key}: {value!r}")
    elif type(value) is not int or value < 0:
        raise SystemExit(f"Invalid error count {key}: {value!r}")
    print(key, value)
    passed = value >= 0 if key.endswith("__ws") else value == 0
    if not passed:
        raise SystemExit(f"Check failed for {key}")
print("PASS: SKY130 layout files, reported DRC, LVS, antenna and timing")
