#!/usr/bin/env python3
"""Silicon Craft VLSI | Three analyses of the counter: activity, size and test quality.

Run from the repository root. It needs iverilog and vvp; the size analysis also needs yosys.
  python3 labs/01-counter/analyze.py
  python3 labs/01-counter/analyze.py --bench my_counter_tb.sv
It works on copies in a new folder. counter.v and counter_tb.sv are never changed.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

SOURCE = Path(__file__).resolve().parents[2] / "examples/counter"
RTL, BENCH = SOURCE / "counter.v", SOURCE / "counter_tb.sv"
# Each fault replaces one piece of text in a copy of counter.v.
FAULTS = (
    ("Reset ignored", "if (rst)", "if (1'b0)"),
    ("Reset active low", "if (rst)", "if (!rst)"),
    ("Asynchronous reset", "@(posedge clk)", "@(posedge clk or posedge rst)"),
    ("Counts by 2", "1'b1", "2'd2"),
    ("Counts down", "count + 1'b1", "count - 1'b1"),
    ("Wraps at 254", "count + 1'b1", "(count == 254) ? 8'd0 : count + 1'b1"),
    ("Resets to 1", "count <= 0", "count <= 1"),
    ("Bit 7 stuck at 0", "count + 1'b1", "(count + 1'b1) & 8'h7f"),
    ("Falling clock edge", "posedge clk", "negedge clk"),
    ("No reset above 127", "if (rst)", "if (rst && count[7] !== 1'b1)"),
)


def run(command, folder):
    return subprocess.run(command, cwd=folder, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)


def simulate(folder, rtl, bench):
    """Return the simulator output, or stop if the design does not compile."""
    folder.mkdir()
    (folder / "counter.v").write_text(rtl)
    build = run(["iverilog", "-g2012", "-s", "counter_tb", "-Pcounter_tb.HALF_NS=10", "-o", "sim", "counter.v", str(bench)], folder)
    if build.returncode:
        raise SystemExit(f"UNVERIFIED: {folder.name} did not compile\n{build.stdout}")
    return run(["vvp", "sim", "+trace"], folder)


def activity(vcd, cycles=256):
    """Count the changes of every counter bit during one full turn, starting when reset falls."""
    text = vcd.read_text()
    codes = {m[2]: m[1] for m in re.finditer(r"\$var\s+\w+\s+\d+\s+(\S+)\s+(\w+)", text.split("$upscope")[0])}
    clock, count, reset = codes["clk"], codes["count"], codes["rst"]
    changes, previous, edges, running = [0] * 8, None, 0, False
    for moment in text.split("$enddefinitions")[1].split("\n#"):
        lines = moment.splitlines()
        if "1" + clock in lines and running:
            edges += 1
            if edges > cycles:
                break
        for value in (x.split()[0][1:].rjust(8, "0") for x in lines if x.startswith("b") and x.split()[1] == count):
            if running and previous and "x" not in previous:
                for bit in range(8):
                    changes[bit] += value[7 - bit] != previous[7 - bit]
            previous = value
        running = running or "0" + reset in lines
    return changes


def synthesize(folder, rtl, width):
    folder.mkdir()
    (folder / "counter.v").write_text(rtl.replace("[7:0]", f"[{width-1}:0]"))
    done = run(["yosys", "-p", "read_verilog counter.v; synth -flatten -top counter; "
                "write_json counter.json; ltp -noff"], folder)
    (folder / "yosys.log").write_text(done.stdout)
    depth = re.search(r"Longest topological path.*length=(\d+)", done.stdout)
    if done.returncode or not depth:
        raise SystemExit(f"UNVERIFIED: synthesis failed for {width} bits. Read {folder}/yosys.log")
    # Count from the JSON netlist. The layout of the printed statistics changes between Yosys versions.
    cells = json.loads((folder / "counter.json").read_text())["modules"]["counter"]["cells"].values()
    flops = sum("DFF" in cell["type"] for cell in cells)
    return width, flops, len(cells) - flops, int(depth[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=Path("/tmp"), help="parent for a fresh run")
    parser.add_argument("--bench", type=Path, default=BENCH, help="your own copy of counter_tb.sv")
    args = parser.parse_args()
    bench = args.bench.resolve()
    if not bench.is_file():
        parser.error(f"missing {bench}")
    if not shutil.which("iverilog") or not shutil.which("vvp"):
        parser.error("iverilog and vvp are required")
    args.out.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="sc-counter-", dir=args.out.resolve()))
    print("Results:", folder)
    rtl = RTL.read_text()

    good = simulate(folder / "original", rtl, bench)
    if "PASS:" not in good.stdout or good.returncode:
        raise SystemExit(f"FAIL: the original counter does not pass\n{good.stdout}")
    changes = activity(folder / "original/counter.vcd")
    print("\nActivity in 256 clock cycles\n  Bit   Changes   Per cycle")
    for bit, n in enumerate(changes):
        print(f"  {bit:3}   {n:7}   {n/256:9.4f}")
    print(f"  All   {sum(changes):7}   {sum(changes)/256:9.4f}\n  clk   {512:7}   {2:9.4f}")

    if shutil.which("yosys"):
        version = re.match(r"Yosys \S+", run(["yosys", "-V"], folder).stdout)
        print(f"\nSize against width, {version[0] if version else 'unknown Yosys version'}\n  Bits   Flip-flops   Logic cells   Logic levels")
        with ThreadPoolExecutor(4) as pool:
            for row in pool.map(lambda w: synthesize(folder / f"width-{w}", rtl, w), (4, 8, 16, 32)):
                print("  {:4}   {:10}   {:11}   {:12}".format(*row))
    else:
        print("\nSize against width: skipped, yosys is not installed")

    def trial(item):
        k, (name, old, new) = item
        if rtl.count(old) != 1:
            raise SystemExit(f"UNVERIFIED: fault '{name}' does not fit counter.v")
        done = simulate(folder / f"fault-{k}", rtl.replace(old, new), bench)
        # Only the counter checker's timed mismatch proves that a fault was caught.
        mismatch = re.search(r"^FATAL: .*?(At \d+ ns, expected \d+ but saw [0-9xXzZ]+)$", done.stdout, re.M)
        if done.returncode > 0 and mismatch and "PASS:" not in done.stdout:
            return name, True, mismatch[1]
        if done.returncode == 0 and not mismatch and "PASS:" in done.stdout:
            return name, False, ""
        raise SystemExit(f"UNVERIFIED: unexpected simulator result for '{name}'\n{done.stdout}")

    print("\nFaults placed in copies of the counter")
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(trial, enumerate(FAULTS, 1)))
    for name, caught, message in results:
        print(f"  {name:20} {'caught' if caught else 'MISSED':8} {message if caught else ''}")
    print(f"PASS: original counter correct. The testbench caught {sum(r[1] for r in results)} of {len(results)} faults")


if __name__ == "__main__":
    main()
