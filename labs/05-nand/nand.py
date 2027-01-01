#!/usr/bin/env python3
"""Silicon Craft VLSI | Simulate a two-input NAND gate, then draw and check its layout.

Run from the repository root after activating --analog. Python standard library only.
  python3 labs/05-nand/nand.py simulate          seven experiments, plots and measurements
  python3 labs/05-nand/nand.py layout            draw, DRC, LVS, then schematic against layout
  python3 labs/05-nand/nand.py layout --script my-copy.tcl
Each run makes a new results folder. The plotting and tool helpers come from labs/02-inverter.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "02-inverter"))
import layout as tools  # noqa: E402
import waveforms as wave  # noqa: E402

GREY, BLUE, ORANGE, GREEN = wave.MUTED, wave.BLUE, wave.ORANGE, wave.GREEN
STATES = ("00", "01", "10", "11")
FANOUT = (1, 2, 4, 8)


def line(x, y):
    """Least-squares straight line. Return (slope, value at x = 0)."""
    mx, my = sum(x) / len(x), sum(y) / len(y)
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    return slope, my - slope * mx


def edges(t, curves):
    """One panel for the falling output and one for the rising output."""
    panels = []
    for start, name in ((11e-9, "Output falls (V)"), (16e-9, "Output rises (V)")):
        ps = [(v - start) * 1e12 for v in t]
        panels.append(wave.panel(name, "Time from start of input edge (ps)", (0, 300), (-.2, 2),
                                 [(n, ps, y, c, d) for n, y, c, d in curves], yticks=[0, .9, 1.8]))
    return panels


def figure(path, title, panels, curves, height=190, columns=2):
    wave.draw(path, title, title, panels, columns, height, [(n, c, d) for n, _, c, d in curves])


def simulate(folder, models):
    decks = sorted((HERE / "waveforms").glob("[0-9]*.sp"))

    def one(job):
        # Every deck may include the same NAND subcircuit that LVS uses.
        name, text = job
        return wave.simulate(folder, name, text.replace(".include nand2.spice", f'.include "{HERE}/layout/schematic.spice"'), models)

    jobs = [job for deck in decks for job in wave.variants(deck)]  # the corner deck runs once per corner
    with ThreadPoolExecutor(min(6, os.cpu_count() or 1)) as pool:
        truth, transfer, delay, sizing, leakage, effort, *corners = pool.map(one, jobs)
    value = lambda path, name: wave.measured(path, name)[0]

    print("\n01 Truth table")
    for s in STATES:
        v = value(truth, f"y{s}")
        print(f"   a={s[0]} b={s[1]}   out {v:6.3f} V")
        if (v > .9) != (s != "11"):
            raise SystemExit("FAIL: the circuit is not a NAND gate")
    t, a, b, y = wave.table(truth / "truth.dat")
    ns = [v * 1e9 for v in t]
    wave.draw(folder / "truth.svg", "NAND truth table as a waveform", "The output is low only while both inputs are high.",
              [wave.panel(n, "Time (ns)" if n[0] == "o" else "", (0, 20), (-.2, 2), [(n, ns, v, c, "")],
                          yticks=[0, 1.8], xticks=[0, 5, 10, 15, 20]) for n, v, c in (("a (V)", a, BLUE), ("b (V)", b, GREEN), ("out (V)", y, ORANGE))], 1, 62)

    print("02 Switching voltage")
    for n, text in (("a", "a moves, b high"), ("b", "b moves, a high"), ("both", "both move")):
        print(f"   {text:16} {value(transfer, 'vm_' + n):6.3f} V")
    x, ya, yb, yc = wave.table(transfer / "transfer.dat")
    curves = [("a moves, b high", ya, BLUE, ""), ("b moves, a high", yb, ORANGE, "9 4"), ("both move", yc, GREEN, "3 3")]
    figure(folder / "transfer.svg", "NAND transfer curves",
           [wave.panel("Output (V)", "Moving input (V)", (0, 1.8), (0, 1.9), [(n, x, v, c, d) for n, v, c, d in curves] + [("Vout = Vin", [0, 1.8], [0, 1.8], GREY, "2 4")],
                       xticks=[0, .3, .6, .9, 1.2, 1.5, 1.8], yticks=[0, .9, 1.8])], curves + [("Vout = Vin", None, GREY, "2 4")], 250, 1)

    print("03 Delay with 10 fF (ps)            tPHL    tPLH")
    for n, text in (("a", "NAND, input a"), ("b", "NAND, input b"), ("inv", "Inverter 2/1 um")):
        print(f"   {text:28} {value(delay, 'tphl_' + n)*1e12:7.1f} {value(delay, 'tplh_' + n)*1e12:7.1f}")
    t, vin, ya, yb, yi = wave.table(delay / "delay.dat")
    curves = [("Input", vin, GREY, "2 4"), ("NAND, a", ya, BLUE, ""), ("NAND, b", yb, ORANGE, "9 4"), ("Inverter", yi, GREEN, "3 3")]
    figure(folder / "delay.svg", "NAND and inverter delay", edges(t, curves), curves)

    print("04 Series NMOS width (ps)           tPHL    tPLH")
    for w in "123":
        print(f"   W = {w} um {'':20} {value(sizing, 'tphl_w' + w)*1e12:7.1f} {value(sizing, 'tplh_w' + w)*1e12:7.1f}")
    t, vin, y1, y2, y3 = wave.table(sizing / "sizing.dat")
    curves = [("Input", vin, GREY, "2 4"), ("W = 1 µm", y1, wave.RAMP[0], ""), ("W = 2 µm", y2, wave.RAMP[2], "9 4"), ("W = 3 µm", y3, wave.RAMP[4], "3 3")]
    figure(folder / "sizing.svg", "Effect of the series NMOS width", edges(t, curves), curves)

    print("05 Leakage")
    for s in STATES:
        print(f"   a={s[0]} b={s[1]}   {value(leakage, 'leak_' + s)*1e12:8.1f} pA")

    print("06 Logical effort (ps)        h=1     h=2     h=4     h=8   slope  at h=0")
    mean, fit = {}, {}
    for g, text in (("inv", "Inverter 2/1 um"), ("nand", "NAND, input a")):
        mean[g] = [(value(effort, f"{g}{h}_f") + value(effort, f"{g}{h}_r")) * .5e12 for h in FANOUT]
        fit[g] = line(FANOUT, mean[g])
        print(f"   {text:20}", *(f"{v:7.1f}" for v in mean[g]), "{:7.2f} {:7.2f}".format(*fit[g]))
    tau = fit["inv"][0]
    print(f"   NAND logical effort g = {fit['nand'][0]/tau:.2f}   parasitic delay p: inverter {fit['inv'][1]/tau:.2f}, NAND {fit['nand'][1]/tau:.2f}")
    series = []
    for g, colour, dash in (("inv", GREEN, "3 3"), ("nand", BLUE, "")):
        series.append((g, [0, *FANOUT], [fit[g][1]] + [fit[g][1] + fit[g][0] * h for h in FANOUT], colour, dash))
    wave.draw(folder / "effort.svg", "Delay against fan-out", "Both delays grow in a straight line. The NAND line is steeper.",
              [wave.panel("Mean delay (ps)", "Fan-out h: load divided by own input", (0, 8), (0, max(mean["nand"]) * 1.15), series,
                          marks=[(h, v, "", 0, 0) for g in mean for h, v in zip(FANOUT, mean[g])], xticks=[0, 1, 2, 4, 8])], 1, 230,
              [("Inverter, fitted line", GREEN, "3 3"), ("NAND, fitted line", BLUE, "")])

    print("07 Corners    tPHL    tPLH   VM (V)   Energy (fJ)   Leakage at 11 (pA)")
    for path in corners:
        print(f"   {path.name[-2:].upper():6} {value(path, 'tphl')*1e12:8.1f} {value(path, 'tplh')*1e12:7.1f} {value(path, 'vm'):8.3f}"
              f" {-value(path, 'charge')*1.8e15:13.1f} {-value(path, 'leak')*1e12:20.1f}")
    print(f"\nPASS: the gate is a NAND and all seven experiments completed\nPlots: {folder}/*.svg")


def layout(folder, pdk, models, script):
    shutil.copy(script, folder / "nand2.tcl")
    shutil.copy(HERE / "layout/schematic.spice", folder)
    (folder / "run.tcl").write_text(tools.MAGIC.replace("inverter", "nand2").format(script="nand2.tcl"))
    log = tools.run(["magic", "-dnull", "-noconsole", "-rcfile", str(pdk / "libs.tech/magic/sky130A.magicrc"), "run.tcl"],
                    folder, "magic.log", env={**os.environ, "PDK_ROOT": str(pdk.parent), "PDK": "sky130A"})
    count = re.search(r"DRC_COUNT=(\d+)", log)
    if not count or not (folder / "extracted.spice").is_file():
        raise SystemExit(f"UNVERIFIED: no DRC count or netlist. Read {folder}/magic.log")
    print(f"DRC errors: {count[1]}", *re.findall(r"DRC_RULE=(.+)", log), sep="\n  ", flush=True)
    log = tools.run(["netgen", "-batch", "lvs", "lvs.spice nand2", "schematic.spice nand2",
                     str(pdk / "libs.tech/netgen/sky130A_setup.tcl"), "lvs.out"], folder, "netgen.log")
    matched = "Circuits match uniquely." in log and "Property errors were found" not in log
    print("LVS:", "circuits match" if matched else "MISMATCH, read lvs.out", flush=True)
    if int(count[1]) or not matched:
        raise SystemExit("FAIL: correct the layout before you simulate it")

    # Rename the extracted subcircuit and give it the schematic pin order, so both fit in one deck.
    text = (folder / "extracted.spice").read_text()
    text = re.sub(r"(?im)^\.subckt nand2 .*$", ".subckt nand2_layout a b out vdd gnd", text)
    (folder / "layout.spice").write_text(text)
    wave.simulate(folder, "compare", (HERE / "layout/compare.sp").read_text()
                  .replace("include ", "include ../"), models)
    path = folder / "compare"
    print("Delay with 10 fF (ps)   schematic   layout")
    for n in ("tPHL_a", "tPLH_a", "tPHL_b", "tPLH_b"):
        a, b = (wave.measured(path, f"{k}_{n}")[0] * 1e12 for k in ("sch", "lay"))
        print(f"  {n[:4]}, input {n[-1]}         {a:8.1f} {b:8.1f}   {100*(b-a)/a:+.1f}%")
    t, vin, sch, lay = wave.table(path / "compare.dat")
    curves = [("Input a", vin, GREY, "2 4"), ("Schematic", sch, BLUE, ""), ("Layout", lay, ORANGE, "9 4")]
    figure(folder / "post-layout.svg", "NAND schematic against layout", edges(t, curves), curves)
    print("PASS: DRC clean, LVS matched and both circuits simulated")
    print(f"See the layout:  klayout {folder}/nand2.gds\nSee the plot:    {folder}/post-layout.svg")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("simulate", "layout"))
    parser.add_argument("--script", type=Path, default=HERE / "layout/nand2.tcl", help="layout script to draw")
    parser.add_argument("--out", type=Path, default=Path("/tmp"), help="parent for a fresh run")
    args = parser.parse_args()
    needed = ("ngspice",) if args.step == "simulate" else ("magic", "netgen", "ngspice")
    if not os.getenv("SKY130A") or not all(map(shutil.which, needed)):
        parser.error(f"activate --analog first (SKY130A, {', '.join(needed)} are required)")
    pdk = Path(os.environ["SKY130A"]).resolve()
    models = pdk / "libs.tech/ngspice/sky130.lib.spice"
    for path in (models, args.script):
        if not path.is_file():
            parser.error(f"missing {path}")
    args.out.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=f"sc-nand-{args.step}-", dir=args.out.resolve()))
    print("Results:", folder, flush=True)
    try:
        simulate(folder, models) if args.step == "simulate" else layout(folder, pdk, models, args.script)
    except (OSError, ValueError, subprocess.SubprocessError) as err:
        raise SystemExit(f"UNVERIFIED: {err}")


if __name__ == "__main__":
    main()
