#!/usr/bin/env python3
"""Silicon Craft VLSI | SKY130A inverter characterization with Ngspice.

Run from the repository root after activating --analog. Python standard library only.
Each invocation creates a new results tree and keeps every generated deck and log.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import dataclass, asdict, replace
from itertools import product
import math
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import tempfile


@dataclass(frozen=True)
class Case:
    name: str = "typical"
    corner: str = "tt"
    supply_V: float = 1.8
    temp_C: int = 27
    wp_um: float = 2
    wn_um: float = 1
    load_fF: float = 10
    edge_ps: int = 100
    period_ns: int = 10
    seed: int = 0


def cases(args):
    base = Case()
    yield base
    if args.sweep:
        for name, changes in (
            ("wide_p", dict(wp_um=4)), ("wide_n", dict(wn_um=2)),
            ("light", dict(load_fF=5)), ("heavy", dict(load_fF=25)),
            ("fast_edge", dict(edge_ps=50)), ("slow_edge", dict(edge_ps=250)),
            ("half_rate", dict(period_ns=20)), ("double_rate", dict(period_ns=5)),
        ):
            yield replace(base, name=name, **changes)
        for corner, v, t in product(("tt", "ss", "ff", "sf", "fs"),
                                    (1.8, 1.62, 1.71), (27, -40, 100)):
            differences = (corner != "tt") + (v != 1.8) + (t != 27)
            if differences == 0 or (differences > 1 and not args.grid):
                continue
            yield Case(f"{corner}_{v:g}V_{t}C", corner, v, t)
    for i in range(args.samples):
        yield Case(f"mismatch_{i+1:03}", corner="tt_mm", seed=51+i)


def deck(c, library):
    v, period = c.supply_V, c.period_ns
    width = period * 500 - c.edge_ps  # 50% between input midpoints
    # Keep the basic lab's reference bias fixed only for the nominal linear analyses.
    bias = "DC 0.869827 AC 1" if c == Case() else "DC 0"
    seed = f".option seed={c.seed}" if c.seed else ""
    text = f"""Silicon Craft VLSI - SKY130A inverter - {c.name}
.lib "{library}" {c.corner}
{seed}
.temp {c.temp_C}
Vdd vdd 0 {v}
Vin in 0 {bias} PULSE(0 {v} 1n {c.edge_ps}p {c.edge_ps}p {width}p {period}n)
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W={c.wp_um} L=0.15
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W={c.wn_um} L=0.15
Cl out 0 {c.load_fF}f
.control
set wr_singlescale
set wr_vecnames
set numdgt=12
dc Vin 0 {v} 0.001
wrdata dc.dat v(out) i(Vdd)
"""
    if not c.seed:
        text += f"""tran 5p {period*2}n
wrdata transient.dat v(in) v(out) i(Vdd)
fourier {1000/period:g}meg v(out)
"""
    if c == Case():
        text += """op
print v(in) v(out) i(Vdd)
tf v(out) Vin
print all
ac dec 30 1k 100G
wrdata ac.dat vdb(out) vp(out)
noise v(out) Vin dec 30 1k 1G
print all
setplot noise1
wrdata noise.dat onoise_spectrum inoise_spectrum
tf v(out) Vdd
print transfer_function
pz in 0 out 0 vol pz
print all
"""
    return text + "quit\n.endc\n.end\n"


def rows(path, columns):
    values = [list(map(float, line.split())) for line in path.read_text().splitlines()[1:]
              if line.strip()]
    if len(values) < 2 or any(len(row) != columns or not all(map(math.isfinite, row))
                              for row in values):
        raise ValueError(f"missing or invalid data in {path}")
    if any(a[0] >= b[0] for a, b in zip(values, values[1:])):
        raise ValueError(f"non-increasing scale in {path}")
    return list(zip(*values))


def cross(x, y, threshold, rising=True, start=0):
    """Interpolate a threshold crossing. Require a real bracket."""
    for i in range(1, len(x)):
        a, b = y[i-1], y[i]
        bracketed = (a <= threshold < b) if rising else (a >= threshold > b)
        if bracketed:
            result = x[i-1] + (x[i]-x[i-1]) * (threshold-a) / (b-a)
            if result >= start:
                return result
    raise ValueError(f"no crossing at {threshold:g} after {start:g}")


def static(path, c):
    x, y, i = rows(path / "dc.dat", 3)
    if len(x) != round(c.supply_V * 1000) + 1 or any(
            abs(v - k/1000) > 1e-8 for k, v in enumerate(x)):
        raise ValueError("incomplete 1 mV sweep")
    if y[0] < 0.9*c.supply_V or y[-1] > 0.1*c.supply_V:
        raise ValueError("check rail levels")
    vm = cross(x, [b-a for a, b in zip(x, y)], 0, False)
    slope = [(b-a)/(r-l) for a, b, l, r in zip(y, y[2:], x, x[2:])]
    vil = cross(x[1:-1], slope, -1, False)
    vih = cross(x[1:-1], slope, -1, True, vm)
    if not vil < vm < vih:
        raise ValueError("unexpected transition region")
    # Guaranteed output levels at the boundaries of the valid input ranges.
    def output(v):
        k = int(v*1000)
        return y[k] + (v-x[k]) * (y[k+1]-y[k]) / (x[k+1]-x[k])
    voh, vol = output(vil), output(vih)
    return dict(VM_V=vm, VIL_V=vil, VIH_V=vih, VOH_V=voh, VOL_V=vol,
                NML_V=vil-vol, NMH_V=voh-vih, peak_abs_gain=max(map(abs, slope)),
                I_at_0_A=-i[0], I_at_VDD_A=-i[-1], peak_DC_A=-min(i))


def switching(path, c):
    t, vi, vo, current = rows(path / "transient.dat", 4)
    v, period = c.supply_V, c.period_ns * 1e-9
    if t[0] != 0 or not math.isclose(t[-1], 2 * period, rel_tol=1e-6):
        raise ValueError("incomplete transient run")
    def edge(vec, portion, rising):
        return cross(t, vec, portion*v, rising, period)
    hl = edge(vo, .5, False) - edge(vi, .5, True)
    lh = edge(vo, .5, True) - edge(vi, .5, False)
    rise = edge(vo, .9, True) - edge(vo, .1, True)
    fall = edge(vo, .1, False) - edge(vo, .9, False)
    energy = 0
    for a, b, ia, ib in zip(t, t[1:], current, current[1:]):
        if b <= period:
            continue
        # Clip the first trapezoid to exactly one settled cycle.
        if a < period:
            ia += (ib-ia)*(period-a)/(b-a)
            a = period
        energy -= v * (ia+ib) * (b-a) / 2
    if energy <= 0 or min(rise, fall) <= 0:
        raise ValueError("check transient edges and supply polarity")
    delay = (hl+lh)/2
    return dict(tPHL_ps=hl*1e12, tPLH_ps=lh*1e12, mean_delay_ps=delay*1e12,
                rise_ps=rise*1e12, fall_ps=fall*1e12, energy_fJ=energy*1e15,
                avg_power_uW=energy/period*1e6, PDP_fJ=energy/period*delay*1e15)


def small_signal(path, log):
    def read(key, nth=0):
        found = re.findall(r"^\s*" + re.escape(key) + r"\s*=\s*(\S+)", log, re.M | re.I)
        if len(found) <= nth or not math.isfinite(float(found[nth])):
            raise ValueError(f"missing {key}")
        return float(found[nth])
    poles = [float(p) for p in re.findall(r"^pole\(\d+\)\s*=\s*([^,\s]+),", log, re.M)]
    if not poles or max(poles) >= 0:
        raise ValueError("missing or unstable poles")
    freq, gain, phase = rows(path / "ac.dat", 3)
    noise, _, _ = rows(path / "noise.dat", 3)
    if not all(math.isclose(a, b, rel_tol=1e-6) for a, b in
               [(freq[0], 1e3), (freq[-1], 1e11), (noise[0], 1e3), (noise[-1], 1e9)]):
        raise ValueError("incomplete AC or noise sweep")
    return dict(op_out_V=read("v(out)"), op_supply_A=-read("i(vdd)"),
                tf_V_per_V=read("transfer_function"),
                supply_tf_V_per_V=read("transfer_function", 1),
                pole_Hz=-max(poles)/(2*math.pi),
                Rout_ohm=read("output_impedance_at_v(out)"), gain_dB=gain[0],
                phase_deg=math.degrees(phase[0]),
                bandwidth_Hz=cross(freq, gain, gain[0]-3, False),
                unity_Hz=cross(freq, gain, 0, False),
                input_noise_Vrms=read("inoise_total"), output_noise_Vrms=read("onoise_total"))


def simulate(folder, c, library):
    path = folder / c.name
    path.mkdir()
    (path / "inverter.sp").write_text(deck(c, library))
    with (path / "ngspice.log").open("w") as log:
        subprocess.run(["ngspice", "-n", "-b", "inverter.sp"], cwd=path,
                       stdout=log, stderr=subprocess.STDOUT, check=True, timeout=300)
    log = (path / "ngspice.log").read_text(errors="replace")
    if re.search(r"(?im)^\s*(?:fatal|error)\b|simulation\(s\) aborted", log):
        raise ValueError("Ngspice reported an error")
    result = {**asdict(c), **static(path, c)}
    if not c.seed:
        result.update(switching(path, c))
        if "Fourier analysis for v(out)" not in log:
            raise ValueError("missing Fourier analysis")
    if c == Case():
        result.update(small_signal(path, log))
    warnings = [line.strip() for line in log.splitlines() if "warning:" in line.lower()]
    result["warnings"] = len(warnings)
    for message in dict.fromkeys(warnings):
        print(f"{c.name}: {message}", flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sweep", action="store_true", help="vary one condition at a time")
    parser.add_argument("--grid", action="store_true", help="include all 45 PVT combinations")
    parser.add_argument("--samples", type=int, default=0, help="extra TT mismatch DC runs")
    parser.add_argument("--jobs", type=int, default=1, help="simulations to run at once")
    parser.add_argument("--out", type=Path, default=Path("/tmp"), help="parent for a fresh run")
    args = parser.parse_args()
    if args.samples < 0 or args.samples == 1:
        parser.error("use zero or at least two mismatch samples")
    if args.jobs < 1:
        parser.error("use at least one job")
    args.sweep = args.sweep or args.grid
    if not os.getenv("SKY130A") or not shutil.which("ngspice"):
        parser.error("activate --analog first (SKY130A and ngspice are required)")
    library = Path(os.environ["SKY130A"]).resolve() / "libs.tech/ngspice/sky130.lib.spice"
    if not library.is_file():
        parser.error(f"missing model file {library}")
    args.out.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="sc-inverter-", dir=args.out.resolve()))
    print("Results:", folder, flush=True)
    mismatch = []
    todo = list(cases(args))
    with (folder / "summary.csv").open("w", newline="") as out, \
            ThreadPoolExecutor(args.jobs) as pool:
        # Results are collected in case order, so the table does not depend on --jobs.
        runs = [pool.submit(simulate, folder, c, library) for c in todo]
        for k, (c, run) in enumerate(zip(todo, runs)):
            try:
                record = run.result()
            except (OSError, ValueError, subprocess.SubprocessError) as err:
                pool.shutdown(wait=False, cancel_futures=True)
                raise SystemExit(f"UNVERIFIED: {err}. Inspect {folder/c.name}/ngspice.log") from err
            if k == 0:
                writer = csv.DictWriter(out, fieldnames=list(record))
                writer.writeheader()
            writer.writerow(record)
            out.flush()
            if c.seed:
                mismatch.append(record["VM_V"])
            print(f"{c.name}: VM = {record['VM_V']:.6f} V", flush=True)
    if mismatch:
        if len(set(mismatch)) == 1:
            raise SystemExit("UNVERIFIED: no variation, inspect tt_mm and seeds")
        print(f"Mismatch VM: n={len(mismatch)}, mean={statistics.mean(mismatch):.6f} V, "
              f"sample SD={statistics.stdev(mismatch)*1e3:.3f} mV")
    print("Completed. Inspect summary.csv and warnings in the logs.")


if __name__ == "__main__":
    main()
