#!/usr/bin/env python3
"""Silicon Craft VLSI | Plot every inverter characteristic from the decks in waveforms/.

Run from the repository root after activating --analog. Python standard library only.
  python3 labs/02-inverter/waveforms.py            all decks
  python3 labs/02-inverter/waveforms.py 07 12      only the decks whose names start with 07 or 12
Open index.html in the printed results folder. Each run keeps its decks, logs and data.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import html
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
INK, MUTED, GRID = "#13283e", "#4a6076", "#d5e0e7"
BLUE, ORANGE, GREEN = "#0056a4", "#d9622b", "#00897b"
RAMP = ["#86b4de", "#4f8fcb", "#1f6fb2", "#0b4a86", "#062a4f"]  # low to high value
DASH = ["", "9 4", "3 3", "12 3 3 3", "6 2"]


# ---- Simulation -------------------------------------------------------------

def variants(deck):
    """Corner and temperature are fixed inside one Ngspice run, so those decks run once per value."""
    text = deck.read_text()
    for key, values in (("@CORNER@", ("tt", "ss", "ff", "sf", "fs")), ("@TEMP@", ("-40", "27", "100"))):
        if key in text:
            return [(f"{deck.stem}_{v}", text.replace(key, v)) for v in values]
    return [(deck.stem, text)]


def simulate(folder, name, text, library):
    path = folder / name
    path.mkdir()
    (path / "deck.sp").write_text(text.replace("@MODELS@", str(library)))
    run = subprocess.run(["ngspice", "-n", "-b", "deck.sp"], cwd=path, text=True, errors="replace",
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    (path / "ngspice.log").write_text(run.stdout)
    if run.returncode or re.search(r"(?im)^\s*(?:fatal|error)\b|failed|aborted", run.stdout):
        raise ValueError(f"{name}: Ngspice reported an error")
    return path


def table(path):
    """Return the columns of a wrdata file, with the sweep variable first."""
    rows = [list(map(float, line.split())) for line in path.read_text().splitlines()[1:] if line.strip()]
    if len(rows) < 2 or not all(math.isfinite(v) for row in rows for v in row):
        raise ValueError(f"missing or invalid data in {path}")
    return [list(column) for column in zip(*rows)]


def split(columns):
    """Separate a nested DC sweep each time its inner variable starts again."""
    x = columns[0]
    cuts = [0] + [i for i in range(1, len(x)) if x[i] < x[i-1]] + [len(x)]
    return [[c[a:b] for c in columns] for a, b in zip(cuts, cuts[1:])]


def measured(path, name):
    values = [float(v) for v in re.findall(rf"(?im)^{name}\s*=\s*(\S+)", (path / "ngspice.log").read_text())]
    if not values or not all(map(math.isfinite, values)):
        raise ValueError(f"no {name} in {path}")
    return values


def crossing(x, y, level, falling=False):
    for i in range(1, len(x)):
        a, b = y[i-1] - level, y[i] - level
        if (a > 0 >= b) if falling else (a < 0 <= b):
            return x[i-1] + (x[i] - x[i-1]) * a / (a - b)
    raise ValueError(f"no crossing at {level}")


def at(x, y, value):
    """Linear interpolation of y at x = value."""
    i = next(k for k in range(1, len(x)) if x[k] >= value)
    return y[i-1] + (y[i] - y[i-1]) * (value - x[i-1]) / (x[i] - x[i-1])


# ---- Drawing ----------------------------------------------------------------

def ticks(low, high, count=5):
    raw = (high - low) / count
    power = 10 ** math.floor(math.log10(raw))
    step = next(m * power for m in (1, 2, 2.5, 5, 10) if m * power >= raw * .999)
    first = math.ceil(low / step - 1e-9)
    return [k * step for k in range(first, math.floor(high / step + 1e-9) + 1)]


def si(value):
    for scale, prefix in ((1e9, "G"), (1e6, "M"), (1e3, "k")):
        if value >= scale:
            return f"{value/scale:g}{prefix}"
    return f"{value:g}"


def panel(title, xlabel, x, y, series, marks=(), lines=(), spans=(), logx=False, logy=False,
          points=False, xticks=None, yticks=None):
    """x and y are (low, high). series holds (label, xs, ys, colour, dash)."""
    return dict(title=title, xlabel=xlabel, x=x, y=y, series=series, marks=marks, lines=lines, spans=spans,
                logx=logx, logy=logy, points=points, xticks=xticks, yticks=yticks)


def draw(path, title, description, panels, columns=1, height=230, legend=None):
    """Write one SVG figure. Text stays in ink colours and every series also has its own dash."""
    width, left, gap = 720, 52, 62
    w = (width - left - 16 - gap * (columns - 1)) / columns
    top = 34 if legend else 8
    o = []

    def text(px, py, s, colour=INK, anchor="middle", size=13, bold=False):
        weight = ' font-weight="600"' if bold else ""
        o.append(f'<text x="{px:.1f}" y="{py:.1f}" text-anchor="{anchor}" font-size="{size}" '
                 f'fill="{colour}"{weight}>{html.escape(str(s))}</text>')

    if legend:
        px = left
        for label, colour, dash in legend:
            o.append(f'<path d="M{px} 14h28" stroke="{colour}" stroke-width="2.6" stroke-dasharray="{dash}"/>')
            text(px + 34, 18.5, label, anchor="start")
            px += 52 + 7.2 * len(label)
    for k, p in enumerate(panels):
        x0, y0 = left + (k % columns) * (w + gap), top + (k // columns) * (height + 66) + 22
        (xl, xh), (yl, yh) = p["x"], p["y"]
        fx = (lambda v: math.log10(v)) if p["logx"] else (lambda v: v)
        fy = (lambda v: math.log10(max(v, 1e-30))) if p["logy"] else (lambda v: v)
        X = lambda v: x0 + w * (fx(v) - fx(xl)) / (fx(xh) - fx(xl))
        Y = lambda v: y0 + height * (1 - (fy(v) - fy(yl)) / (fy(yh) - fy(yl)))
        text(x0 - 40, y0 - 9, p["title"], anchor="start", bold=True)
        decades = lambda a, b: [10.0 ** e for e in range(math.ceil(math.log10(a) - 1e-9), math.floor(math.log10(b) + 1e-9) + 1)]
        for a, b, label in p["spans"]:
            o.append(f'<path d="M{X(b):.1f} {y0}V{y0+height}" stroke="{MUTED}" stroke-dasharray="2 4"/>')
            text((X(a) + X(b)) / 2, y0 + 15, label, MUTED, bold=True)
        for t in p["yticks"] or (decades(yl, yh) if p["logy"] else ticks(yl, yh)):
            o.append(f'<path d="M{x0} {Y(t):.1f}h{w:.1f}" stroke="{GRID}"/>')
            label = f"{t:.0e}".replace("e-0", "e-") if p["logy"] and t < .01 else f"{t:.6g}".replace("-", "−")
            text(x0 - 7, Y(t) + 4.5, label, MUTED, "end", 12)
        for t in p["xticks"] or (decades(xl, xh)[::2] if p["logx"] else ticks(xl, xh)):
            o.append(f'<path d="M{X(t):.1f} {y0+height}v5" stroke="{MUTED}"/>')
            text(X(t), y0 + height + 18, si(t) if p["logx"] else f"{t:.6g}".replace("-", "−"), MUTED, size=12)
        o.append(f'<path d="M{x0} {y0+height}h{w:.1f}" stroke="{MUTED}"/>')
        text(x0 + w / 2, y0 + height + 36, p["xlabel"])
        for xs, ys in p["lines"]:
            d = "M" + "L".join(f"{X(a):.1f} {Y(b):.1f}" for a, b in zip(xs, ys))
            o.append(f'<path d="{d}" fill="none" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="4 4"/>')
        o.append(f'<clipPath id="{path.stem}-{k}"><path d="M{x0} {y0-3}h{w:.1f}v{height+6}h-{w:.1f}z"/></clipPath>')
        o.append(f'<g clip-path="url(#{path.stem}-{k})" fill="none" stroke-width="2.3" stroke-linejoin="round">')
        for label, xs, ys, colour, dash in p["series"]:
            d, last, pen = "", None, False
            pts = [(X(a), Y(b)) for a, b in zip(xs, ys) if xl - .2 * (xh - xl) <= a <= xh + .2 * (xh - xl)]
            for i, q in enumerate(pts):
                if pen and i < len(pts) - 1 and math.dist(q, last) < .8:
                    continue
                d += f'{"L" if pen else "M"}{q[0]:.1f} {q[1]:.1f}'
                last, pen = q, True
            o.append(f'<path d="{d}" stroke="{colour}" stroke-dasharray="{dash}"/>')
            if p["points"]:
                o.extend(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4" fill="{colour}" stroke="#fff" stroke-width="1.5"/>'
                         for a, b in pts)
        o.append("</g>")
        for a, b, label, dx, dy in p["marks"]:
            o.append(f'<circle cx="{X(a):.1f}" cy="{Y(b):.1f}" r="4.2" fill="{INK}" stroke="#fff" stroke-width="1.5"/>')
            text(X(a) + dx, Y(b) + dy, label, anchor="end" if dx < 0 else "start" if dx else "middle", bold=True)
    total = top + ((len(panels) + columns - 1) // columns) * (height + 66) + 2
    stem = path.stem
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{total}" viewBox="0 0 {width} {total}" '
        f'role="img" aria-labelledby="t-{stem} d-{stem}">\n<title id="t-{stem}">{html.escape(title)}</title>\n'
        f'<desc id="d-{stem}">{html.escape(description)}</desc>\n<rect width="{width}" height="{total}" fill="#fff"/>\n'
        '<g font-family="IBM Plex Sans, Segoe UI, Arial, sans-serif">\n' + "\n".join(o) + "\n</g>\n</svg>\n")


# ---- One plot function for each deck ----------------------------------------

V = (0, 1.8)
VT = [0, .3, .6, .9, 1.2, 1.5, 1.8]
IN, OUT = "Input Vin (V)", "Output Vout (V)"
micro = lambda values: [v * 1e6 for v in values]


def styles(labels, colours=None):
    return [(s, c, d) for s, c, d in zip(labels, colours or RAMP, DASH)]


def vtc(title, curves, style, **more):
    return panel(title, IN, V, (0, 1.9), [(s, c[0], c[1], colour, dash) for c, (s, colour, dash) in zip(curves, style)],
                 lines=[((0, 1.8), (0, 1.8))], xticks=VT, yticks=VT, **more)


def devices(runs, save):
    d = runs["01-devices"]
    sweep = split(table(d / "family.dat"))  # Vin = 0 to 1.8 V in 0.3 V steps
    on_n, on_p = sweep[2:], sweep[4::-1]
    top = max(max(s[1]) for s in on_n) * 1.05e6
    style = styles([f"{v:g} V" for v in (.6, .9, 1.2, 1.5, 1.8)])
    # Both panels share one legend: drive is VGS for the NMOS and VSG for the PMOS.
    save("devices", "Transistor output curves", "Drain current against drain-source voltage for five gate drives.", [
        panel("NMOS, W = 1 µm: current (µA)", "VDS (V)", V, (0, top),
              [(s, c[0], micro(c[1]), col, dash) for c, (s, col, dash) in zip(on_n, style)], xticks=VT),
        panel("PMOS, W = 2 µm: current (µA)", "VSD (V)", V, (0, top),
              [(s, [1.8 - v for v in c[0]][::-1], micro(c[2])[::-1], col, dash) for c, (s, col, dash) in zip(on_p, style)], xticks=VT),
    ], 2, legend=[(("Gate drive " if i == 0 else "") + s, c, dash) for i, (s, c, dash) in enumerate(style)])
    curves = split(table(d / "loadline.dat"))
    style = styles([f"Vin {.6+.15*k:.4g} V" for k in range(5)])
    series, marks = [], []
    for (x, n, p), (s, colour, dash) in zip(curves, style):
        series += [(s, x, micro(n), colour, ""), (s, x, micro(p), colour, "7 4")]
        vo = crossing(x, [a - b for a, b in zip(n, p)], 0)
        marks.append((vo, at(x, n, vo) * 1e6, "", 0, 0))
    peak = max(m[1] for m in marks)
    save("loadline", "Load lines of the inverter", "NMOS and PMOS currents against output voltage. Each crossing is one point of the transfer curve.", [
        panel("Drain current (µA). Solid: NMOS. Dashed: PMOS", OUT, V, (0, peak * 2.2), series, marks, xticks=VT)],
        height=270, legend=[(s, c, "") for s, c, _ in style])


def transfer(runs, save):
    d = runs["02-transfer"]
    x, y, i = table(d / "transfer.dat")
    current = [-v * 1e6 for v in i]
    gain = [(b - a) / (r - l) for a, b, l, r in zip(y, y[2:], x, x[2:])]
    vm = measured(d, "vm")[0]
    vil = crossing(x[1:-1], gain, -1, True)
    low = gain.index(min(gain))
    vih = crossing(x[1:-1][low:], gain[low:], -1)
    voh, vol = at(x, y, vil), at(x, y, vih)
    peak = max(current)
    on, off = crossing(x, current, peak / 100), crossing(x, current[:], peak / 100, True)
    spans = list(zip((0, on, vil, vih, off), (on, vil, vih, off, 1.8), "ABCDE"))
    save("vtc", "Voltage transfer curve", f"The output falls from 1.8 V to 0 V. It equals the input at {vm:.3f} V.", [
        panel(OUT, IN, V, (0, 2.0), [("Vout", x, y, BLUE, "")],
              [(vm, vm, f"VM {vm:.3f} V", 10, 18), (vil, voh, f"VIL {vil:.3f}, VOH {voh:.3f}", -10, 16),
               (vih, vol, f"VIH {vih:.3f}, VOL {vol:.3f}", 10, -8)],
              [((0, 1.8), (0, 1.8))], spans, xticks=VT, yticks=VT)], height=280)
    save("gain-current", "Gain and supply current", f"The steepest slope is −{-min(gain):.1f} V/V. The supply current peaks at {peak:.2f} µA.", [
        panel("Slope dVout/dVin (V/V)", IN, V, (-15, 1), [("slope", x[1:-1], gain, BLUE, "")],
              [(x[1:-1][low], gain[low], f"{min(gain):.1f}".replace("-", "−"), -10, 4), (vil, -1, "VIL", -8, 16), (vih, -1, "VIH", 8, 16)],
              [((0, 1.8), (-1, -1))], xticks=VT),
        panel("Supply current (µA)", IN, V, (0, 30), [("current", x, current, BLUE, "")],
              [(x[current.index(peak)], peak, f"{peak:.2f} µA", 10, 2)], xticks=VT)], 2)
    save("noise-margin", "Noise margins", f"Low margin {vil-vol:.3f} V and high margin {voh-vih:.3f} V.", [
        panel("Inverter 1 output = inverter 2 input (V)", "Inverter 1 input = inverter 2 output (V)", V, (0, 1.9),
              [("1", x, y, BLUE, ""), ("2", y[::-1], x[::-1], ORANGE, "9 4")],
              [(vil, voh, f"VIL {vil:.3f}, VOH {voh:.3f}", 12, 2), (vih, vol, f"VIH {vih:.3f}, VOL {vol:.3f}", 10, -8)],
              xticks=VT, yticks=VT)], height=280,
         legend=[("Inverter 1", BLUE, ""), ("Inverter 2, axes swapped", ORANGE, "9 4")])


def width(runs, save):
    d = runs["03-width"]
    w, vm = (1, 2, 3, 4, 6), measured(d, "vm")
    style = styles([f"{k} µm" for k in w])
    save("width", "Effect of PMOS width", "A wider PMOS moves the transfer curve to the right.", [
        vtc(OUT, [table(d / f"wp-{k}.dat") for k in w], style),
        panel("Switching voltage VM (V)", "PMOS width (µm), NMOS 1 µm", (0, 7), (.8, .95), [("VM", w, vm, BLUE, "")],
              [(k, v, f"{v:.3f}", 9, 15) for k, v in zip(w, vm)], points=True, xticks=list(range(8)))], 2,
         legend=[(("PMOS " if i == 0 else "") + s, c, a) for i, (s, c, a) in enumerate(style)])


def supply(runs, save):
    curves = split(table(runs["04-supply"] / "supply.dat"))
    vdd = (.6, .9, 1.2, 1.5, 1.8)
    # The inner sweep always reaches 1.8 V. Keep only inputs inside each supply range.
    curves = [[c[:round(v / .005) + 1] for c in curve] for v, curve in zip(vdd, curves)]
    style = styles([f"{v:g} V" for v in vdd])
    save("supply", "Transfer curves at five supplies", "The switching voltage falls with the supply.", [vtc(OUT, curves, style,
         marks=[(crossing(c[0], [a - b for a, b in zip(c[1], c[0])], 0, True),) * 2 + ("", 0, 0) for c in curves])],
         height=270, legend=[(("VDD " if i == 0 else "") + s, c, a) for i, (s, c, a) in enumerate(style)])


def corner(runs, save):
    names = ("tt", "ss", "ff", "sf", "fs")
    data = [table(runs[f"05-corner_{n}"] / f"corner-{n}.dat") for n in names]
    style = list(zip([n.upper() for n in names], (INK, BLUE, ORANGE, GREEN, "#8a4fb0"), DASH))
    save("corners", "Process corners", "SF moves the curve left and FS moves it right. FF draws the most current.", [
        vtc(OUT, data, style),
        panel("Supply current (µA)", IN, V, (0, 60), [(s, c[0], [-v * 1e6 for v in c[2]], col, a) for c, (s, col, a) in zip(data, style)], xticks=VT)],
         2, legend=style)


def temperature(runs, save):
    temps = ("-40", "27", "100")
    data = [table(runs[f"06-temperature_{t}"] / f"temp_{t}.dat") for t in temps]
    style = [(f"{t} °C".replace("-", "−"), c, a) for t, c, a in zip(temps, (RAMP[1], BLUE, RAMP[4]), DASH)]
    save("temperature", "Effect of temperature", "Heat moves the curve to the right and raises the off current.", [
        vtc(OUT, data, style),
        panel("Supply current (A, log scale)", IN, V, (1e-13, 1e-4),
              [(s, c[0], [abs(v) for v in c[2]], col, a) for c, (s, col, a) in zip(data, style)], logy=True, xticks=VT,
              yticks=[1e-12, 1e-10, 1e-8, 1e-6, 1e-4])], 2, legend=style)


def switching(runs, save):
    d = runs["07-switching"]
    t, vi, vo, supply_i, load_i = table(d / "switching.dat")
    hl, lh = (measured(d, k)[0] * 1e12 for k in ("tphl", "tplh"))
    wave = [("Vin", BLUE, ""), ("Vout", ORANGE, "9 4")]
    ns = [v * 1e9 for v in t]
    save("transient", "Two full cycles", "The output is high when the input is low.", [
        panel("Voltage (V)", "Time (ns)", (0, 20), (0, 2), [("Vin", ns, vi, BLUE, ""), ("Vout", ns, vo, ORANGE, "9 4")], yticks=[0, .9, 1.8])],
         height=120, legend=wave)
    panels = []
    for start, name in ((11e-9, f"Output falls, tPHL = {hl:.1f} ps"), (16e-9, f"Output rises, tPLH = {lh:.1f} ps")):
        ps = [(v - start) * 1e12 for v in t]
        panels.append(panel(name, "Time from start of input edge (ps)", (0, 300), (-.2, 2), [("Vin", ps, vi, BLUE, ""), ("Vout", ps, vo, ORANGE, "9 4")],
                            lines=[((0, 300), (.9, .9))], yticks=[0, .9, 1.8]))
    for start in (11e-9, 16e-9):
        ps = [(v - start) * 1e12 for v in t]
        panels.append(panel("Current (µA)", "Time from start of input edge (ps)", (0, 300), (-450, 350),
                            [("load", ps, micro(load_i), GREEN, ""), ("supply", ps, [-v * 1e6 for v in supply_i], INK, "3 3")],
                            lines=[((0, 300), (0, 0))]))
    save("edges", "Both output edges", "Voltage above and current below for each edge.", panels, 2, 150,
         wave + [("Current into load", GREEN, ""), ("Current from supply", INK, "3 3")])
    first = next(k for k, v in enumerate(t) if v >= 10e-9)
    total, energy = 0, []
    for a, b, p, q in zip(t[first:], t[first + 1:], supply_i[first:], supply_i[first + 1:]):
        total -= 1.8 * (p + q) * (b - a) / 2 * 1e15
        energy.append(total)
    log = (d / "ngspice.log").read_text()
    bars = [(int(a), float(b) * 100) for a, b in re.findall(r"(?m)^\s*(\d+)\s+\S+\s+\S+\s+\S+\s+(\S+)\s+\S+\s*$", log) if 0 < int(a) < 10]
    if len(bars) != 9:
        raise ValueError("missing Fourier table")
    save("energy-harmonics", "Energy and harmonics", f"One cycle takes {energy[-1]:.1f} fJ. The third harmonic is {bars[2][1]:.1f}% of the first.", [
        panel("Energy from supply in one cycle (fJ)", "Time (ns)", (10, 20), (-5, 45), [("energy", ns[first + 1:], energy, BLUE, "")],
              [(20, energy[-1], f"{energy[-1]:.1f} fJ", -8, -10)], xticks=[10, 12, 14, 16, 18, 20]),
        panel("Harmonic size (% of the first)", "Harmonic of 100 MHz", (0, 10), (0, 110),
              [(str(n), (n, n), (0, h), BLUE, "") for n, h in bars],
              [(n, h, f"{h:.0f}", 0, -9) for n, h in bars if n % 2], xticks=list(range(1, 10)))], 2)


def load(runs, save):
    d = runs["08-load"]
    c = (2, 5, 10, 20, 40)
    hl, lh = ([v * 1e12 for v in measured(d, k)] for k in ("tphl", "tplh"))
    style = styles([f"{k} fF" for k in c])
    data = [table(d / f"load-{k}.dat") for k in c]
    save("load", "Effect of load", "More capacitance slows both edges. The delay grows in nearly a straight line.", [
        panel("Falling output (V)", "Time from start of input edge (ps)", (0, 400), (0, 1.9),
              [(s, [(v - 11e-9) * 1e12 for v in x[0]], x[2], col, a) for x, (s, col, a) in zip(data, style)], yticks=[0, .9, 1.8]),
        panel("Delay (ps)", "Load capacitance (fF)", (0, 45), (0, 150), [("tPLH", c, lh, ORANGE, "9 4"), ("tPHL", c, hl, BLUE, "")],
              [(40, lh[-1], "tPLH", -10, -6), (40, hl[-1], "tPHL", 0, 22)], points=True)], 2,
         legend=[(("Load " if i == 0 else "") + s, col, a) for i, (s, col, a) in enumerate(style)])


def delay_supply(runs, save):
    d = runs["09-delay-supply"]
    v = (.8, .9, 1, 1.2, 1.4, 1.6, 1.8)
    hl, lh, e = (measured(d, k) for k in ("tphl", "tplh", "energy"))
    mean = [(a + b) * 5e11 for a, b in zip(hl, lh)]
    e = [k * 1e15 for k in e]
    save("delay-supply", "Speed and energy against supply", "A low supply saves energy but makes the gate much slower.", [
        panel("Mean delay (ps)", "Supply VDD (V)", (.7, 1.9), (0, 800), [("delay", v, mean, BLUE, "")],
              [(v[k], mean[k], f"{mean[k]:.0f} ps", 10 if k < 6 else 0, -4 if k < 6 else -12) for k in (0, 2, 6)], points=True, xticks=[.8, 1, 1.2, 1.4, 1.6, 1.8]),
        panel("Energy per cycle (fJ)", "Supply VDD (V)", (.7, 1.9), (0, 45), [("energy", v, e, BLUE, "")],
              [(v[k], e[k], f"{e[k]:.1f} fJ", 0, -12) for k in (0, 2, 6)], points=True, xticks=[.8, 1, 1.2, 1.4, 1.6, 1.8])], 2)


def small_signal(runs, save):
    d = runs["10-ac"]
    c = (5, 10, 25)
    data = [table(d / f"ac-{k}.dat") for k in c]
    style = [(f"{k} fF", col, a) for k, col, a in zip(c, (RAMP[1], BLUE, RAMP[4]), DASH)]
    f, g, _ = data[1]
    band = crossing(f, g, g[0] - 3, True)
    xt = [1e4, 1e6, 1e8, 1e10]
    degrees = lambda p: [math.degrees(v) % 360 for v in p]
    save("ac", "Gain and phase", f"Gain {g[0]:.2f} dB. With 10 fF the gain falls 3 dB at {band/1e6:.0f} MHz.", [
        panel("Gain (dB)", "Frequency (Hz, log scale)", (1e4, 1e11), (-30, 30), [(s, x[0], x[1], col, a) for x, (s, col, a) in zip(data, style)],
              [(band, g[0] - 3, f"−3 dB, {band/1e6:.0f} MHz", -10, 18)], [((1e4, 1e11), (0, 0))], logx=True, xticks=xt),
        panel("Phase (degrees)", "Frequency (Hz, log scale)", (1e4, 1e11), (0, 200), [(s, x[0], degrees(x[2]), col, a) for x, (s, col, a) in zip(data, style)],
              logx=True, xticks=xt, yticks=[0, 45, 90, 135, 180])], 2,
         legend=[(("Load " if i == 0 else "") + s, col, a) for i, (s, col, a) in enumerate(style)])


def noise(runs, save):
    f, out, inp = table(runs["11-noise"] / "noise.dat")
    nano = lambda v: [k * 1e9 for k in v]
    save("noise", "Noise spectrum", "Flicker noise falls with frequency until thermal noise dominates.", [
        panel("Noise density (nV per √Hz, log scale)", "Frequency (Hz, log scale)", (1e3, 1e10), (1, 3e4),
              [("Output", f, nano(out), ORANGE, "9 4"), ("Input-referred", f, nano(inp), BLUE, "")], logx=True, logy=True)],
         height=210, legend=[("Output", ORANGE, "9 4"), ("Input-referred", BLUE, "")])


def ring(runs, save):
    d = runs["12-ring"]
    data = table(d / "ring.dat")
    period = measured(d, "period")[0]
    ns = [v * 1e9 for v in data[0]]
    save("ring", "Ring oscillator", f"The loop oscillates with a period of {period*1e12:.0f} ps.", [
        panel("Voltage (V)", "Time (ns)", (0, 3), (-.2, 2), [(f"n{k}", ns, data[k], col, a) for k, col, a in ((1, BLUE, ""), (2, ORANGE, "9 4"), (3, GREEN, "3 3"))],
              yticks=[0, .9, 1.8])], height=170, legend=[("n1", BLUE, ""), ("n2", ORANGE, "9 4"), ("n3", GREEN, "3 3")])


PLOTS = {"01-devices": devices, "02-transfer": transfer, "03-width": width, "04-supply": supply,
         "05-corner": corner, "06-temperature": temperature, "07-switching": switching, "08-load": load,
         "09-delay-supply": delay_supply, "10-ac": small_signal, "11-noise": noise, "12-ring": ring}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("deck", nargs="*", help="start of a deck name, such as 07")
    parser.add_argument("--jobs", type=int, default=4, help="simulations to run at once")
    parser.add_argument("--out", type=Path, default=Path("/tmp"), help="parent for a fresh run")
    args = parser.parse_args()
    chosen = [k for k in PLOTS if not args.deck or any(k.startswith(p) for p in args.deck)]
    if not chosen or args.jobs < 1:
        parser.error("choose decks from: " + ", ".join(PLOTS))
    if not os.getenv("SKY130A") or not shutil.which("ngspice"):
        parser.error("activate --analog first (SKY130A and ngspice are required)")
    library = Path(os.environ["SKY130A"]).resolve() / "libs.tech/ngspice/sky130.lib.spice"
    if not library.is_file():
        parser.error(f"missing model file {library}")
    args.out.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="sc-waveforms-", dir=args.out.resolve()))
    print("Results:", folder, flush=True)
    page, bad = [], []
    with ThreadPoolExecutor(args.jobs) as pool:
        todo = {k: {n: pool.submit(simulate, folder, n, text, library) for n, text in
                    variants(HERE / "waveforms" / f"{k}.sp")} for k in chosen}
        for k in chosen:
            figures = []

            def save(name, title, description, *rest, **more):
                draw(folder / f"{name}.svg", title, description, *rest, **more)
                figures.append((name, title, description))

            try:
                PLOTS[k]({n: run.result() for n, run in todo[k].items()}, save)
            except (OSError, ValueError, StopIteration, subprocess.SubprocessError) as err:
                print(f"UNVERIFIED {k}: {err}", flush=True)
                bad.append(k)
                continue
            for name, title, description in figures:
                print(f"{k}: {name}.svg  {description}", flush=True)
                page.append(f'<h2>{html.escape(title)}</h2><p>{html.escape(description)} Deck {k}.</p>'
                            f'<img src="{name}.svg" alt="{html.escape(description)}">')
    (folder / "index.html").write_text(
        '<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Inverter waveforms</title>'
        '<style>body{font:16px/1.5 system-ui;max-width:760px;margin:2rem auto;padding:0 1rem;color:#13283e}'
        'img{width:100%}</style><h1>Inverter waveforms</h1>' + "\n".join(page) + "</html>\n")
    if bad:
        raise SystemExit("Check ngspice.log for: " + ", ".join(bad))
    print("Completed. Open", folder / "index.html")


if __name__ == "__main__":
    main()
