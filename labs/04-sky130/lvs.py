#!/usr/bin/env python3
"""Silicon Craft VLSI | Layout versus schematic (LVS) check of the routed counter.

Run from the repository root after activating --analog. Python standard library only.
  python3 labs/04-sky130/lvs.py labs/build/sky130-final
  python3 labs/04-sky130/lvs.py labs/build/sky130-final --netlist my-copy.pnl.v
Magic reads the GDS file and extracts a netlist. Netgen compares it with the routed Verilog netlist.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

MAGIC = """gds read counter.gds
load counter
select top cell
extract no all
extract do local
extract all
ext2spice lvs
ext2spice -o layout.spice
quit -noprompt
"""
NETGEN = """set layout [readnet spice layout.spice]
set netlist [readnet spice {cells}]
readnet verilog netlist.v $netlist
lvs "$layout counter" "$netlist counter" {setup} lvs.out
quit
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
    parser.add_argument("final", type=Path, help="OpenLane final folder with gds/ and pnl/")
    parser.add_argument("--netlist", type=Path, help="use this powered Verilog netlist instead")
    parser.add_argument("--out", type=Path, default=Path("/tmp"), help="parent for a fresh run")
    args = parser.parse_args()
    if not os.getenv("SKY130A") or not all(map(shutil.which, ("magic", "netgen"))):
        parser.error("activate --analog first (SKY130A, magic and netgen are required)")
    pdk = Path(os.environ["SKY130A"]).resolve()
    gds, netlist = args.final / "gds/counter.gds", args.netlist or args.final / "pnl/counter.pnl.v"
    cells = pdk / "libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice"
    rc, setup = pdk / "libs.tech/magic/sky130A.magicrc", pdk / "libs.tech/netgen/sky130A_setup.tcl"
    for path in (gds, netlist, cells, rc, setup):
        if not path.is_file():
            parser.error(f"missing {path}")
    args.out.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="sc-lvs-", dir=args.out.resolve()))
    print("Results:", folder, flush=True)
    shutil.copy(gds, folder / "counter.gds")
    shutil.copy(netlist, folder / "netlist.v")
    (folder / "extract.tcl").write_text(MAGIC)
    (folder / "compare.tcl").write_text(NETGEN.format(cells=cells, setup=setup))
    run(["magic", "-dnull", "-noconsole", "-rcfile", str(rc), "extract.tcl"], folder, "magic.log",
        env={**os.environ, "PDK_ROOT": str(pdk.parent), "PDK": "sky130A"})
    log = run(["netgen", "-batch", "source", "compare.tcl"], folder, "netgen.log")
    sizes = re.findall(r"Circuit 1 contains (\d+) (devices|nets), +Circuit 2 contains (\d+) ", log)
    if not (folder / "layout.spice").is_file() or len(sizes) < 2 or not (folder / "lvs.out").is_file():
        raise SystemExit(f"UNVERIFIED: no comparison. Read {folder}/netgen.log")
    for layout, kind, schematic in sizes[-2:]:
        print(f"{kind:8} layout {layout:>4}   netlist {schematic:>4}")
    if "Circuits match uniquely." not in log or "Property errors were found" in log:
        raise SystemExit(f"FAIL: LVS mismatch. Read {folder}/lvs.out")
    print("PASS: the layout matches the netlist")


if __name__ == "__main__":
    main()
