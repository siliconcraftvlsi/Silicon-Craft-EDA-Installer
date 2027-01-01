#!/usr/bin/python3
"""Run ./tests/test_eda.py with Ubuntu's default /usr/bin/python3.

To use another interpreter, run it explicitly, e.g. python3 tests/test_eda.py.
"""
import fcntl
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "sc-eda.sh"
UBUNTU = platform.freedesktop_os_release().get("VERSION_ID") == "24.04"
HOST = UBUNTU and platform.machine() == "x86_64" and os.geteuid() != 0
HAS_ICARUS = shutil.which("iverilog") and shutil.which("vvp")


class InstallerTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.home = Path(work.name)
        self.prefix = self.home / "tools"
        self.env = dict(os.environ, HOME=str(self.home), LC_ALL="C")

    def command(self, *args, ok=True):
        result = subprocess.run(
            ["bash", str(INSTALLER), "--prefix", str(self.prefix), "--jobs", "1", *args],
            cwd=self.home, env=self.env, capture_output=True, text=True, timeout=30,
        )
        out = result.stdout + result.stderr
        self.assertEqual(result.returncode == 0, ok, out)
        return out

    def test_single_entry_point(self):
        self.assertEqual(list(ROOT.glob("*.sh")), [INSTALLER])
        self.assertFalse(list((ROOT / "tests").rglob("*.sh")))
        self.assertNotIn(b"\r", INSTALLER.read_bytes())
        subprocess.run(["bash", "-n", INSTALLER], check=True)
        help_text = self.command("--help")
        self.assertIn(INSTALLER.name, help_text)
        self.assertIn(self.command("--version").strip(), help_text)

    def test_reject_invalid_requests(self):
        for args in [
            "--unknown", "--jobs 0", "--jobs -2", "--jobs 1000", "--prefix /",
            "--cache", "--verify --deps-only", "--deps-only --no-apt",
            "--check-deps --deps-only", "--check-deps --verify", "--check-deps --no-apt",
        ]:
            with self.subTest(args=args):
                self.assertIn("ERROR:", self.command("--dry-run", *args.split(), ok=False))

    def test_tool_messages(self):
        # Exercise the real staging and publication functions without downloads.
        fixture = r'''
source "$1"
root=$2
work="$root/work"
mkdir -p "$root/releases" "$work"
fixture_builder() {
    mkdir -p "$1/bin"
    for exe in "${suite_bins[@]}"; do
        if [[ $3 == broken && $exe == z3 ]]; then continue; fi
        ln -s /bin/true "$1/bin/$exe"
    done
}
build_fixture() { fixture_builder "$1" "$2" "$mode"; }
mode=$3
component oss "$4" build_fixture bin/yosys
'''
        def probe(mode, revision, ok):
            result = subprocess.run(
                ["bash", "-c", fixture, "fixture", str(INSTALLER), str(self.prefix), mode, revision],
                env=self.env, cwd=self.home, text=True, capture_output=True, timeout=10)
            self.assertEqual(result.returncode == 0, ok, result.stderr)
            return result.stdout

        output = probe("fresh", "1", True)
        for name in ("Icarus Verilog", "vvp", "Verilator", "GTKWave", "Yosys", "ABC", "SymbiYosys", "Z3"):
            self.assertEqual(output.count(f"The tool {name} installed successfully\n"), 1)
        self.assertNotIn("installed successfully", probe("reuse", "1", True))
        # A matching revision and an intact Yosys alone do not make a complete suite.
        suite = self.prefix / "oss"
        original = suite.resolve()
        (suite / "bin/z3").unlink()
        self.assertNotIn("installed successfully", probe("broken", "1", False))
        self.assertEqual(suite.resolve(), original)
        self.assertIn("Z3 installed successfully", probe("repair", "1", True))
        self.assertTrue(os.access(suite / "bin/z3", os.X_OK))
        self.assertNotEqual(suite.resolve(), original)
        self.assertNotIn("installed successfully", probe("broken", "2", False))
        self.assertEqual((self.prefix / "oss" / ".revision").read_text().strip(), "1")

    def test_switch_installation_prefixes(self):
        fixture = r'''
source "$1"
base=$2
for root in "$base/a" "$base/b"; do
    work=$root/work
    mkdir -p "$work" "$root/oss/bin" "$root/bin"
    ln -s /bin/true "$root/oss/bin/yosys"
    publish_environment
done
mkdir -p "$base/a"/{pdks/sky130A,orfs/flow,asap7}
unset SC_EDA_ROOT SKY130A SKY130B ORFS_ROOT ASAP7_PLATFORM SKY130HD_PLATFORM ASAP7_PDK
export PDK_ROOT="$base/external" PDK=external SC_SKY130_VARIANT=sky130B
source "$base/a/activate"
[[ $PDK == sky130B && $ORFS_ROOT == "$base/a/orfs" ]]
PATH="$base/extra:$PATH"
source "$base/b/activate"
[[ $(command -v yosys) == "$base/b/oss/bin/yosys" && $PATH != *"$base/a/"* ]]
[[ $PDK_ROOT == "$base/external" && $PDK == external ]]
[[ ! -v SKY130A && ! -v SKY130B && ! -v ORFS_ROOT && ! -v ASAP7_PDK ]]
[[ ! -v ASAP7_PLATFORM && ! -v SKY130HD_PLATFORM ]]
source "$base/a/activate"
[[ $(command -v yosys) == "$base/a/oss/bin/yosys" && $PATH != *"$base/b/"* ]]
[[ :$PATH: == *":$base/extra:"* && $SKY130A == "$base/a/pdks/sky130A" ]]
previous=$PATH
source "$base/a/activate"
[[ $PATH == "$previous" ]]
'''
        result = subprocess.run(["bash", "-c", fixture, "fixture", INSTALLER, self.home],
                                cwd=self.home, env=self.env, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_lab_inputs(self):
        for folder in ("01-counter", "02-inverter", "03-asap7", "04-sky130", "05-nand"):
            self.assertTrue((ROOT / "labs" / folder / "README.md").is_file())
        example = ROOT / "examples" / "counter"
        config = json.loads((example / "config.json").read_text())
        self.assertEqual(config["CLOCK_PERIOD"], 20)
        for key in ("PNR_SDC_FILE", "SIGNOFF_SDC_FILE"):
            self.assertTrue((example / config[key].removeprefix("dir::")).is_file())
        self.assertIn("-period 20000", (ROOT / "labs/03-asap7/counter.sdc").read_text())
        self.assertIn("@WIDTH@", (ROOT / "labs/02-inverter/inverter.sp").read_text())

    def test_profile_plans(self):
        requirements = {
            "native": "digital analog physical timing riscv",
            "all": "native openlane podman gcc-riscv64-unknown-elf ngspice python3-venv",
            "digital": "iverilog verilator gtkwave z3",
            "analog": "sky130 ngspice tk-dev tcl-dev irsim",
            "physical": "digital orfs sky130 asap7 python3-venv klayout",
            "timing": "cmake swig flex bison libeigen3-dev",
            "riscv": "gcc-riscv64-unknown-elf binutils-riscv64-unknown-elf",
            "sky130": "zstd", "asap7": "orfs git",
            "openlane": "sky130 podman uidmap slirp4netns make python3 iverilog klayout",
        }
        for group, expected in requirements.items():
            with self.subTest(group=group):
                plan = self.command("--dry-run", "--" + group)
                self.assertIn("Dry run complete", plan)
                self.assertTrue(set(expected.split()) <= set(plan.split()), plan)
                packages = next(line for line in plan.splitlines() if line.startswith("Ubuntu dependencies"))
                names = packages.split(": ", 1)[1].split()
                self.assertEqual(names, sorted(set(names)))
                if group not in ("openlane", "all"):
                    self.assertNotIn("podman", names)
                if group == "digital":
                    self.assertFalse({"ngspice", "zstd", "swig"} & set(names))
        self.assertEqual(self.command("--dry-run"), self.command("--native", "--dry-run"))
        self.assertEqual(list(self.home.iterdir()), [])

    def test_combined_profiles(self):
        for flags in ("--digital --riscv", "--physical --timing", "--analog --timing"):
            groups = flags.split()
            plan = self.command("--dry-run", *groups, groups[0])
            components = next(line for line in plan.splitlines() if line.startswith("Components:"))
            for group in groups:
                self.assertEqual(components.split().count(group[2:]), 1)

    @unittest.skipUnless(HOST, "needs a non-root Ubuntu 24.04 account")
    def test_prefix_and_lock(self):
        args = ("--riscv", "--verify")
        self.assertIn("No Silicon Craft installation", self.command(*args, ok=False))
        self.assertFalse(self.prefix.exists())
        self.prefix.mkdir()
        marker = self.prefix / ".sc-eda"
        marker.write_text("unrecognized\n")
        self.assertIn("Unexpected installation marker", self.command(*args, ok=False))
        marker.write_text("SiliconCraft-V3\n")
        with marker.open() as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn("Another installer", self.command(*args, ok=False))
        self.assertEqual(list(self.prefix.iterdir()), [marker])

    @unittest.skipUnless(UBUNTU, "needs Ubuntu package queries")
    def test_read_only_package_check(self):
        # Simulate a missing package without touching the host package manager.
        probe = self.home / "dpkg-query"
        probe.write_text('#!/bin/sh\ncase "$3" in zstd) exit 1;; *) echo installed;; esac\n')
        probe.chmod(0o755)
        self.env["PATH"] = f"{self.home}:/usr/bin:/bin"
        self.assertIn("checks passed", self.command("--riscv", "--check-deps"))
        error = self.command("--sky130", "--check-deps", ok=False)
        self.assertIn("Missing Ubuntu packages (1): zstd", error)
        self.assertEqual(list(self.home.iterdir()), [probe])

    def test_sky130_handoff_metrics(self):
        for path in ("gds/counter.gds", "def/counter.def", "lef/counter.lef", "nl/counter.nl.v"):
            target = self.home / path
            target.parent.mkdir()
            target.write_text("fixture")
        metrics = dict.fromkeys((
            "route__drc_errors", "magic__drc_error__count", "klayout__drc_error__count",
            "design__lvs_error__count", "antenna__violating__nets", "antenna__violating__pins",
            "timing__setup__tns", "timing__hold__tns", "timing__setup__ws", "timing__hold__ws",
        ), 0)
        count, slack = "design__lvs_error__count", "timing__hold__ws"
        for key, value, expected in [
            (count, 0, "PASS:"), (count, 1, "Check failed"), (count, False, "Invalid error count"),
            (count, "0", "Invalid error count"), (count, None, "Invalid error count"),
            (slack, 0.274, "PASS:"), (slack, -0.01, "Check failed"),
            (slack, True, "Invalid timing"), (slack, float("inf"), "Invalid timing"),
            ("timing__setup__tns", -0.01, "Check failed"),
        ]:
            with self.subTest(key=key, value=value):
                (self.home / "metrics.json").write_text(json.dumps({**metrics, key: value}))
                result = subprocess.run([sys.executable, ROOT / "labs/04-sky130/check.py", self.home],
                                        cwd=self.home, env=self.env, text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode == 0, expected == "PASS:", result.stderr)
                self.assertIn(expected, result.stdout + result.stderr)

    @unittest.skipUnless(HAS_ICARUS, "needs Icarus Verilog")
    def test_gcd_handshakes(self):
        # Correct data must never hide a failed handshake.
        stub = """module gcd(input clk, reset, req_val, resp_rdy, input [31:0] req_msg,
                      output req_rdy, resp_val, output [15:0] resp_msg);
            assign req_rdy = 1'b{ready};
            assign resp_val = 1'b{valid};
            assign resp_msg = req_msg[31:16] == 12 ? 4 : req_msg[31:16] == 15 ? 5 :
                             req_msg[31:16] == 7 ? 1 : req_msg[31:16] == 270 ? 6 : 9;
        endmodule"""
        for ready, valid, expected in [
            ("1", "1", "PASS: five GCD requests"), ("x", "1", "Unknown req_rdy"),
            ("0", "1", "Request timeout"), ("1", "x", "Unknown resp_val"),
            ("1", "0", "Response timeout"),
        ]:
            with self.subTest(ready=ready, valid=valid):
                (self.home / "gcd.v").write_text(stub.format(ready=ready, valid=valid))
                subprocess.run(["iverilog", "-g2012", "-s", "gcd_tb", "-o", "sim", "gcd.v",
                                ROOT / "labs/03-asap7/gcd_tb.sv"], cwd=self.home, check=True, timeout=10)
                run = subprocess.run(["vvp", "./sim"], cwd=self.home, text=True, capture_output=True, timeout=5)
                self.assertEqual(run.returncode == 0, expected.startswith("PASS:"), run.stdout)
                self.assertIn(expected, run.stdout + run.stderr)

    @unittest.skipUnless(HAS_ICARUS, "needs Icarus Verilog")
    def test_counter_mutation_scoring(self):
        bench = (ROOT / "examples/counter/counter_tb.sv").read_text()
        require_trace = 'if (!$test$plusargs("trace")) $fatal(1, "missing trace");'
        extended = """rst = 0;
        repeat (200) @(negedge clk);
        check_count(200);
        rst = 1;
        @(negedge clk);
        check_count(0);"""
        for case, source, expected in [
            ("same options", bench.replace("$timeformat", require_trace + "\n        $timeformat"), 9),
            ("extra reset", bench.replace('$display("PASS:', extended + '\n        $display("PASS:'), 10),
            ("unrelated fatal", bench.replace("At %0t, expected", "Bench error at %0t, expected"), None),
        ]:
            with self.subTest(case=case):
                custom = self.home / "bench.sv"
                custom.write_text(source)
                run = subprocess.run([sys.executable, ROOT / "labs/01-counter/analyze.py",
                                      "--bench", custom, "--out", self.home], cwd=self.home,
                                     env=self.env, capture_output=True, text=True, timeout=120)
                if expected is None:
                    self.assertNotEqual(run.returncode, 0)
                    self.assertIn("UNVERIFIED", run.stderr)
                    self.assertNotIn("testbench caught", run.stdout)
                else:
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertIn(f"caught {expected} of 10 faults", run.stdout)

    @unittest.skipUnless(HAS_ICARUS, "needs Icarus Verilog")
    def test_counter_and_deliberate_reset_fault(self):
        example = ROOT / "examples" / "counter"
        rtl = (example / "counter.v").read_text()
        for fault in (False, True):
            with self.subTest(asynchronous_reset=fault):
                design = rtl.replace("@(posedge clk)", "@(posedge clk or posedge rst)") if fault else rtl
                (self.home / "dut.v").write_text(design)
                subprocess.run(["iverilog", "-g2012", "-s", "counter_tb", "-o", "sim",
                                "dut.v", str(example / "counter_tb.sv")], cwd=self.home, check=True)
                run = subprocess.run(["vvp", "./sim", "+trace"], cwd=self.home,
                                     capture_output=True, text=True, timeout=10)
                self.assertEqual(run.returncode != 0, fault)
                expected = "At 2582 ns, expected 1 but saw 0" if fault else "PASS: count sequence"
                self.assertIn(expected, run.stdout + run.stderr)
                self.assertGreater((self.home / "counter.vcd").stat().st_size, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
