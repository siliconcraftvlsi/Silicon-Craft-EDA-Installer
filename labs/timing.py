#!/usr/bin/env python3
"""Silicon Craft VLSI | Static timing and power analysis of a routed counter.

Run from the repository root. It needs sta (--timing) or openroad (--physical), plus the cell library.
  python3 labs/timing.py sky130 labs/build/sky130-final
  python3 labs/timing.py asap7 labs/build/orfs/results/asap7/counter/base
It reads the routed netlist, the wire parasitics (SPEF) and the constraints (SDC). It changes no file.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

TCL = """{libs}
{lefs}
read_verilog {netlist}
link_design counter
read_sdc {sdc}
read_spef {spef}
puts "== register"
report_checks -path_delay max -from [all_registers -clock_pins] -to [all_registers -data_pins] -format full_clock_expanded -digits 4
puts "== worst"
report_checks -path_delay max -format full_clock_expanded -digits 4
puts "== hold"
report_checks -path_delay min -format full_clock_expanded -digits 4
"""
POWER = """create_clock -name clk -period {period} [get_ports clk]
set_propagated_clock [get_clocks clk]
puts "== power {mhz}"
report_power -digits 6
"""


def setup(args):
    """Return the time unit in ps and, for each corner, its libraries, LEF files and SPEF."""
    if args.platform == "sky130":
        root = Path(os.environ.get("SKY130A", "")) / "libs.ref/sky130_fd_sc_hd"
        design = dict(netlist=args.folder / "nl/counter.nl.v", sdc=args.folder / "sdc/counter.sdc")
        lefs = [root / "techlef/sky130_fd_sc_hd__nom.tlef", root / "lef/sky130_fd_sc_hd.lef", root / "lef/sky130_ef_sc_hd.lef"]
        corners = {name: ([root / f"lib/sky130_fd_sc_hd__{name}.lib"], args.folder / "spef/nom/counter.nom.spef")
                   for name in ("tt_025C_1v80", "ss_100C_1v60", "ff_n40C_1v95")}
        return 1000, design, lefs, corners
    root = Path(os.environ.get("ASAP7_PLATFORM", ""))
    design = dict(netlist=args.folder / "6_final.v", sdc=args.folder / "6_final.sdc")
    lefs = [root / "lef/asap7_tech_1x_201209.lef", root / "lef/asap7sc7p5t_28_R_1x_220121a.lef"]
    corners = {name: (sorted((root / "lib/NLDM").glob(f"asap7sc7p5t_*_RVT_{name}_nldm_2*.lib*")), args.folder / "6_final.spef")
               for name in ("TT", "SS", "FF")}
    return 1, design, lefs, corners


def path_rows(text, ps):
    """Return (data path rows, slack). A row is (pin, cell, delay in ps)."""
    data = text.split("data arrival time")[0]
    rows = [(m[4], m[5], float(m[1]) * ps) for m in re.finditer(
        r"^\s*(-?[\d.]+)\s+(-?[\d.]+)\s+([v^])\s+(\S+)\s+\((\S+)\)", data, re.M)]
    slack = re.search(r"(-?[\d.]+)\s+slack", text)
    if not rows or not slack:
        raise SystemExit("UNVERIFIED: no timing path in the report")
    return rows, float(slack[1]) * ps


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("platform", choices=("sky130", "asap7"))
    parser.add_argument("folder", type=Path, help="folder with the routed results")
    parser.add_argument("--mhz", type=float, nargs="+", default=[25, 50, 100, 200], help="clock rates for the power table")
    parser.add_argument("--out", type=Path, default=Path("/tmp"), help="parent for a fresh run")
    args = parser.parse_args()
    args.folder = args.folder.resolve()
    tool = shutil.which("sta") or shutil.which("openroad")
    if not tool:
        parser.error("activate --timing or --physical first (sta or openroad is required)")
    ps, design, lefs, corners = setup(args)
    for path in [*design.values(), *lefs, *(p for libs, spef in corners.values() for p in (*libs, spef))]:
        if not path.is_file():
            parser.error(f"missing {path}")
    if not all(libs for libs, _ in corners.values()):
        parser.error("no cell libraries found")
    args.out.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="sc-timing-", dir=args.out.resolve()))
    print("Results:", folder, flush=True)

    def analyze(item):
        name, (libs, spef) = item
        text = TCL.format(libs="\n".join(f"read_liberty {p}" for p in libs), spef=spef, **design,
                          lefs="\n".join(f"read_lef {p}" for p in lefs) if Path(tool).name == "openroad" else "")
        if name == next(iter(corners)):
            text += "".join(POWER.format(period=1e6 / mhz / ps, mhz=f"{mhz:g}") for mhz in args.mhz)
        script = folder / f"{name}.tcl"
        script.write_text(text + "exit\n")
        run = subprocess.run([tool, "-exit", str(script)], cwd=folder, text=True, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        (folder / f"{name}.rpt").write_text(run.stdout)
        incomplete = any(f"== {part}\n" not in run.stdout for part in ("register", "worst", "hold"))
        if run.returncode or incomplete or re.search(r"(?m)^(\[ERROR|Error)", run.stdout):
            raise SystemExit(f"UNVERIFIED: timing analysis failed. Read {folder}/{name}.rpt")
        return name, dict(p.split("\n", 1) for p in run.stdout.split("== ")[1:])

    with ThreadPoolExecutor(3) as pool:
        reports = dict(pool.map(analyze, corners.items()))
    typical = reports[next(iter(corners))]
    period = float(re.search(r"create_clock .*-period ([\d.]+)", design["sdc"].read_text())[1]) * ps

    rows, slack = path_rows(typical["register"], ps)
    print(f"\nLongest register-to-register path, typical corner\n  {'Pin':34}{'Cell':30}{'Delay (ps)':>10}")
    for pin, cell, delay in rows:
        print(f"  {pin:34}{cell:30}{delay:10.1f}")
    print(f"\n{'Corner':16}{'Register slack':>16}{'Worst slack':>14}{'Hold slack':>12}{'Shortest period':>18}{'Fastest clock':>16}")
    for name, report in reports.items():
        reg, worst, hold = (path_rows(report[k], ps)[1] for k in ("register", "worst", "hold"))
        shortest = period - reg
        print(f"{name:16}{reg:13.1f} ps{worst:11.1f} ps{hold:9.1f} ps{shortest:15.1f} ps{1e6/shortest:12.0f} MHz")
    print("The shortest period counts only register-to-register paths, without the input and output budgets.")
    print(f"\nPower at the typical corner (uW), default activity\n{'Clock':>8}{'Registers':>12}{'Logic':>10}{'Clock tree':>12}{'Leakage':>10}{'Total':>10}")
    for mhz in args.mhz:
        text = typical[f"power {mhz:g}"]
        group = {m[1]: [float(v) * 1e6 for v in m[2].split()[:4]] for m in
                 re.finditer(r"(?m)^(Sequential|Combinational|Clock|Total)\s+(.+)$", text)}
        if len(group) < 4:
            raise SystemExit(f"UNVERIFIED: incomplete power report. Read {folder}")
        print(f"{mhz:5g} MHz{group['Sequential'][3]:12.3f}{group['Combinational'][3]:10.3f}{group['Clock'][3]:12.3f}"
              f"{group['Total'][2]:10.4f}{group['Total'][3]:10.3f}")
    print("PASS: every corner was analyzed")


if __name__ == "__main__":
    main()
