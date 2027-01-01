#!/usr/bin/env python3
"""Silicon Craft VLSI | Use the inverter in a design: best width ratio, fan-out of 4 and a buffer chain.

Run from the repository root after activating --analog. Python standard library only.
  python3 labs/02-inverter/analyze.py
Every stage is made of real inverters, so input edges and loads are realistic.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import waveforms as wave

RATIOS = (1, 1.5, 2, 2.5, 3, 4)
STAGES = (1, 2, 3, 4, 5, 6)
LOAD = 256  # the chain drives 256 unit inverters
HEAD = """* {title}
.lib "@MODELS@" tt
.subckt inv in out vdd size=1
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W={wp} L=0.15 m={{size}}
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15 m={{size}}
.ends
Vdd vdd 0 1.8
Vin n0 0 PULSE(0 1.8 1n 50p 50p {high} {period})
"""


def ratio_deck(wp):
    """Each stage drives four times its own size. Stage 3 sees a natural input edge."""
    chain = "".join(f"X{k} n{k-1} n{k} vdd inv size={4**(k-1)}\n" for k in range(1, 6))
    return HEAD.format(title="Fan-out of 4", wp=wp, high="1.95n", period="4n") + chain + """.control
tran 1p 4.8n
meas tran tphl trig v(n2) val=0.9 rise=1 targ v(n3) val=0.9 fall=1
meas tran tplh trig v(n2) val=0.9 fall=1 targ v(n3) val=0.9 rise=1
quit
.endc
.end
"""


def chain_deck(stages):
    """One unit inverter first, then equal steps up to the load."""
    step = LOAD ** (1 / stages)
    half = 2 if stages > 1 else 12  # ns between edges, long enough to settle
    chain = "".join(f"X{k} n{k-1} n{k} vdd inv size={step**(k-1):.6g}\n" for k in range(1, stages + 1))
    load = f"Xload n{stages} end vdd inv size={LOAD}\n"
    first, second = ("fall", "rise") if stages % 2 else ("rise", "fall")
    return HEAD.format(title=f"{stages} stages", wp=2, high=f"{half - .05:g}n", period=f"{2 * half}n") + chain + load + f""".control
tran {2 if stages > 1 else 5}p {2 * half + .9:g}n
meas tran up trig v(n0) val=0.9 rise=1 targ v(n{stages}) val=0.9 {first}=1
meas tran down trig v(n0) val=0.9 fall=1 targ v(n{stages}) val=0.9 {second}=1
quit
.endc
.end
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=Path("/tmp"), help="parent for a fresh run")
    args = parser.parse_args()
    models = Path(os.environ.get("SKY130A", "")) / "libs.tech/ngspice/sky130.lib.spice"
    if not models.is_file() or not shutil.which("ngspice"):
        parser.error("activate --analog first (SKY130A and ngspice are required)")
    args.out.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="sc-analyze-", dir=args.out.resolve()))
    print("Results:", folder, flush=True)
    jobs = [(f"ratio-{r:g}", ratio_deck(r), ("tphl", "tplh")) for r in RATIOS]
    jobs += [(f"chain-{n}", chain_deck(n), ("up", "down")) for n in STAGES]

    def one(job):
        name, text, names = job
        path = wave.simulate(folder, name, text, models.resolve())
        return [wave.measured(path, n)[0] * 1e12 for n in names]

    try:
        with ThreadPoolExecutor(min(6, os.cpu_count() or 1)) as pool:
            results = list(pool.map(one, jobs))
    except (OSError, ValueError, subprocess.SubprocessError) as err:
        raise SystemExit(f"UNVERIFIED: {err}")
    ratio, chain = results[:len(RATIOS)], results[len(RATIOS):]

    print("\nFan-out-of-4 delay (ps), NMOS 1 um\n  PMOS (um)    tPHL    tPLH    Mean")
    for r, (a, b) in zip(RATIOS, ratio):
        print(f"  {r:9g} {a:7.1f} {b:7.1f} {(a+b)/2:7.1f}")
    print(f"\nChain from 1 to {LOAD} unit inverters\n  Stages   Step size   Mean delay (ps)")
    for n, (a, b) in zip(STAGES, chain):
        print(f"  {n:6}   {LOAD**(1/n):9.2f}   {(a+b)/2:15.1f}")

    mean = [(a + b) / 2 for a, b in ratio]
    wave.draw(folder / "ratio.svg", "Delay against PMOS width", "The mean delay has a flat minimum.",
              [wave.panel("Fan-out-of-4 delay (ps)", "PMOS width (µm), with a 1 µm NMOS", (1, 4), (40, 80),
                          [("tPHL", RATIOS, [a for a, _ in ratio], wave.BLUE, "9 4"), ("tPLH", RATIOS, [b for _, b in ratio], wave.ORANGE, "3 3"),
                           ("Mean", RATIOS, mean, wave.INK, "")], points=True, xticks=[1, 1.5, 2, 2.5, 3, 4])], 1, 220,
              [("Output falls", wave.BLUE, "9 4"), ("Output rises", wave.ORANGE, "3 3"), ("Mean", wave.INK, "")])
    total = [(a + b) / 2 for a, b in chain]
    wave.draw(folder / "chain.svg", "Buffer chain delay", "The delay is lowest near four stages. One stage is far slower and is listed only in the table.",
              [wave.panel("Total delay (ps)", "Number of stages", (2, 6), (0, max(total[1:]) * 1.1),
                          [("Total", STAGES[1:], total[1:], wave.BLUE, "")], points=True, xticks=list(STAGES[1:]))], 1, 220)
    print(f"\nPASS: all {len(jobs)} simulations completed\nPlots: {folder}/ratio.svg and chain.svg")


if __name__ == "__main__":
    main()
