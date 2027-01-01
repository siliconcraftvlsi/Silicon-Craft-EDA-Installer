#!/usr/bin/env python3
"""Silicon Craft VLSI | Draw the inverter layout, check it and simulate it.

Run from the repository root after activating --analog. Python standard library only.
  python3 labs/02-inverter/layout.py
Steps: Magic draws layout/inverter.tcl, runs DRC and extracts the circuit. Netgen compares it with
layout/schematic.spice (LVS). Ngspice then compares the schematic with the extracted layout.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import waveforms as wave

HERE = Path(__file__).resolve().parent / "layout"
MAGIC = """source {script}
select top cell
drc style drc(full)
drc euclidean on
drc check
drc catchup
puts "DRC_COUNT=[drc list count total]"
foreach {{rule boxes}} [drc listall why] {{ puts "DRC_RULE=$rule" }}
save inverter
gds write inverter.gds
extract all
ext2spice lvs
ext2spice -o lvs.spice
ext2spice cthresh 0
ext2spice -o extracted.spice
quit -noprompt
"""


def run(command, folder, log, **more):
    done = subprocess.run(command, cwd=folder, text=True, errors="replace", stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300, **more)
    (folder / log).write_text(done.stdout)
    if done.returncode:
        raise SystemExit(f"UNVERIFIED: {command[0]} failed. Read {folder / log}")
    return done.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--script", type=Path, default=HERE / "inverter.tcl", help="layout script to draw")
    parser.add_argument("--out", type=Path, default=Path("/tmp"), help="parent for a fresh run")
    args = parser.parse_args()
    missing = [tool for tool in ("magic", "netgen", "ngspice") if not shutil.which(tool)]
    if missing or not os.getenv("SKY130A"):
        parser.error("activate --analog first (SKY130A, magic, netgen and ngspice are required)")
    pdk = Path(os.environ["SKY130A"]).resolve()
    rc, setup = pdk / "libs.tech/magic/sky130A.magicrc", pdk / "libs.tech/netgen/sky130A_setup.tcl"
    models = pdk / "libs.tech/ngspice/sky130.lib.spice"
    for path in (args.script, rc, setup, models):
        if not path.is_file():
            parser.error(f"missing {path}")
    args.out.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="sc-layout-", dir=args.out.resolve()))
    print("Results:", folder, flush=True)

    shutil.copy(args.script, folder / "inverter.tcl")
    shutil.copy(HERE / "schematic.spice", folder)
    (folder / "run.tcl").write_text(MAGIC.format(script="inverter.tcl"))
    log = run(["magic", "-dnull", "-noconsole", "-rcfile", str(rc), "run.tcl"], folder, "magic.log",
              env={**os.environ, "PDK_ROOT": str(pdk.parent), "PDK": "sky130A"})
    count = re.search(r"DRC_COUNT=(\d+)", log)
    if not count or not (folder / "extracted.spice").is_file():
        raise SystemExit(f"UNVERIFIED: no DRC count or netlist. Read {folder}/magic.log")
    rules = re.findall(r"DRC_RULE=(.+)", log)
    print(f"DRC errors: {count[1]}", *rules, sep="\n  ", flush=True)

    log = run(["netgen", "-batch", "lvs", "lvs.spice inverter", "schematic.spice inverter", str(setup), "lvs.out"],
              folder, "netgen.log")
    matched = "Circuits match uniquely." in log and "Property errors were found" not in log
    print("LVS:", "circuits match" if matched else "MISMATCH, read lvs.out", flush=True)
    if int(count[1]) or not matched:
        raise SystemExit("FAIL: correct the layout before you simulate it")

    (folder / "compare.sp").write_text((HERE / "compare.sp").read_text().replace("@MODELS@", str(models)))
    log = run(["ngspice", "-n", "-b", "compare.sp"], folder, "ngspice.log")
    found = {k.lower(): float(v) for k, v in re.findall(r"(?im)^((?:sch|lay)_\w+)\s*=\s*(\S+)", log)}
    try:
        for name, unit, scale in (("tphl", "ps", 1e12), ("tplh", "ps", 1e12), ("vm", "V", 1)):
            a, b = found[f"sch_{name}"] * scale, found[f"lay_{name}"] * scale
            print(f"{name:5} schematic {a:8.3f} {unit}   layout {b:8.3f} {unit}   change {100*(b-a)/a:+.1f}%")
        t, vin, sch, lay = wave.table(folder / "compare.dat")
    except (KeyError, ValueError) as err:
        raise SystemExit(f"UNVERIFIED: missing measurement {err}. Read {folder}/ngspice.log")
    panels = []
    for start, name in ((11e-9, "Output falls (V)"), (16e-9, "Output rises (V)")):
        ps = [(v - start) * 1e12 for v in t]
        panels.append(wave.panel(name, "Time from start of input edge (ps)", (0, 300), (-.2, 2),
                                 [("Vin", ps, vin, wave.MUTED, "3 3"), ("Schematic", ps, sch, wave.BLUE, ""),
                                  ("Layout", ps, lay, wave.ORANGE, "9 4")], yticks=[0, .9, 1.8]))
    wave.draw(folder / "post-layout.svg", "Schematic against layout",
              "The extracted layout switches later than the schematic.", panels, 2, 190,
              [("Vin", wave.MUTED, "3 3"), ("Schematic", wave.BLUE, ""), ("Layout", wave.ORANGE, "9 4")])
    print("PASS: DRC clean, LVS matched and both circuits simulated")
    print(f"See the layout:  klayout {folder}/inverter.gds\nSee the plot:    {folder}/post-layout.svg")


if __name__ == "__main__":
    main()
