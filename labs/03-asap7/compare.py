#!/usr/bin/env python3
"""Silicon Craft VLSI | Compare the SKY130HD and ASAP7 builds of the GCD design.

Run from the repository root after make -C labs gcd. Python standard library only.
  python3 labs/03-asap7/compare.py
  python3 labs/03-asap7/compare.py --sky130 FOLDER --asap7 FOLDER
Each folder must hold 6_report.json and 5_2_route.json from OpenROAD Flow Scripts.
"""
import argparse
import json
from pathlib import Path

LOGS = Path(__file__).resolve().parents[1] / "build/gcd/logs"


def load(folder, seconds):
    """Read one build. seconds is the time unit of its reports."""
    try:
        d = {**json.loads((folder / "6_report.json").read_text()), **json.loads((folder / "5_2_route.json").read_text())}
        get = lambda key: float(d[key])
        kinds = {k: get(f"finish__design__instance__count__class:{k}") for k in
                 ("sequential_cell", "multi_input_combinational_cell", "timing_repair_buffer")}
        fastest, slack = get("finish__timing__fmax"), get("finish__timing__setup__ws") * seconds
        target = 1 / fastest + slack
        power = get("finish__power__total")
        return {
            "Flip-flops": kinds["sequential_cell"], "Logic gates": kinds["multi_input_combinational_cell"],
            "Repair buffers": kinds["timing_repair_buffer"],
            "Die area (um2)": get("finish__design__die__area"), "Cell area (um2)": get("finish__design__instance__area"),
            "Core use (%)": 100 * get("finish__design__instance__utilization"),
            "Wire length (um)": get("detailedroute__route__wirelength"), "Vias": get("detailedroute__route__vias"),
            "Clock target (ps)": target * 1e12, "Setup slack (ps)": slack * 1e12,
            "Hold slack (ps)": get("finish__timing__hold__ws") * seconds * 1e12,
            "Fastest clock (MHz)": fastest / 1e6, "Power at target (mW)": power * 1e3,
            "Energy per cycle (pJ)": power * target * 1e12,
            "Worst supply drop (mV)": 1e3 * max(get(k) for k in d if k.startswith("finish__design_powergrid__drop__worst__net:VDD")),
            "Routing DRC errors": get("detailedroute__route__drc_errors"),
        }
    except (OSError, KeyError, ValueError) as err:
        raise SystemExit(f"UNVERIFIED: cannot read the reports in {folder}: {err}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sky130", type=Path, default=LOGS / "sky130hd/gcd/base", help="folder with the SKY130HD reports")
    parser.add_argument("--asap7", type=Path, default=LOGS / "asap7/gcd/base", help="folder with the ASAP7 reports")
    args = parser.parse_args()
    a, b = load(args.sky130, 1e-9), load(args.asap7, 1e-12)
    print(f"{'Quantity':26}{'SKY130HD':>12}{'ASAP7':>12}{'Ratio':>9}")
    for key in a:
        ratio = f"{a[key]/b[key]:9.2f}" if a[key] > 0 and b[key] > 0 else f"{'-':>9}"
        print(f"{key:26}{a[key]:12.4g}{b[key]:12.4g}{ratio}")
    for name, d in (("SKY130HD", a), ("ASAP7", b)):
        met = d["Setup slack (ps)"] >= 0 and d["Hold slack (ps)"] >= 0
        print(f"{name}: timing {'met' if met else 'NOT met at the clock target'}")


if __name__ == "__main__":
    main()
