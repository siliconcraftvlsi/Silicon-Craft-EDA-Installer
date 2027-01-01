#!/usr/bin/python3
"""Run ./tests/test_eda.py with Ubuntu's default /usr/bin/python3.

To use another interpreter, run it explicitly, e.g. python3 tests/test_eda.py.
"""
import fcntl
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "sc-eda.sh"
UBUNTU = platform.freedesktop_os_release().get("VERSION_ID") == "24.04"
HOST = UBUNTU and platform.machine() == "x86_64" and os.geteuid() != 0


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
        self.assertNotIn("installed successfully", probe("broken", "2", False))
        self.assertEqual((self.prefix / "oss" / ".revision").read_text().strip(), "1")

    def test_lab_inputs(self):
        import json
        for folder in ("01-counter", "02-inverter", "03-asap7", "04-sky130"):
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

    @unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "needs Icarus Verilog")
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
