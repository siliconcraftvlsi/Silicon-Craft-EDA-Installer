"""Measure two inverter transfer curves with the same SKY130A model."""
from pathlib import Path
import math
import re
import subprocess
import sys

model = Path(sys.argv[1]).resolve() / "libs.tech/ngspice/sky130.lib.spice"
template = Path(__file__).with_name("inverter.sp").read_text()
crossings = []
for width in (2, 4):
    work = Path(sys.argv[2]) / f"pmos-{width}um"
    work.mkdir(parents=True, exist_ok=True)
    deck = template.replace("@MODELS@", str(model)).replace("@WIDTH@", str(width))
    (work / "inverter.sp").write_text(deck)
    run = subprocess.run(["ngspice", "-n", "-b", "inverter.sp"], cwd=work, text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
    (work / "ngspice.log").write_text(run.stdout)
    match = re.search(r"^crossing\s*=\s*(\S+)", run.stdout, re.M)
    if run.returncode or not match:
        raise SystemExit(f"Simulation failed. See {work}/ngspice.log")
    points = (work / "transfer.dat").read_text().splitlines()[1:]
    volts = [float(row.split()[1]) for row in points]
    crossing = float(match[1])
    if (len(volts) != 181 or not all(map(math.isfinite, volts))
            or volts[0] < 1.7 or abs(volts[-1]) > 0.1 or not 0 < crossing < 1.8):
        raise SystemExit(f"Bad transfer curve in {work}")
    crossings.append(crossing)
    print(f"PMOS {width} um: {len(volts)} samples, crossing {crossing:.6f} V")
if crossings[1] <= crossings[0]:
    raise SystemExit("Expected a higher crossing with a wider PMOS at this corner")
print(f"PASS: shift {(crossings[1] - crossings[0]) * 1000:.2f} mV")
