# Silicon Craft VLSI · Open-source EDA installer 3.1.0

**Dr. K. Swaminathan** · Silicic Innova Technologies Pvt Ltd, Chennai

[Download v3.1.0](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/releases/tag/v3.1.0) · [Install](#install) · [Choose tools](#choose-a-profile) · [Free labs](#first-lab) · [Test results](VALIDATION.md) · [Training and support](SUPPORT.md)

**One installer for Ubuntu 24.04 LTS on x86-64.** Use [sc-eda.sh](sc-eda.sh) to set up a Verilog workstation, a SKY130 analog lab or an RTL-to-GDSII flow with SKY130HD and predictive ASAP7. You can combine tool groups in one command.

## Our commitment to open VLSI education

We aim to earn the VLSI community’s trust by sharing working designs, practical lessons and results anyone can verify. Individuals, colleges and companies can use Silicon Craft’s installer and learning materials free of charge for education, R&D and commercial work under the [MIT License](LICENSE). Third-party tools and PDKs keep their own licenses.

**Training and engineering services are optional.** You can complete all the labs independently. For guided practice, an instructor can review your design, help diagnose a failure and show you how to verify the fix. We also offer faculty training, lab setup, customization and ongoing support. [See examples and request a quote](SUPPORT.md#optional-paid-services).

## Install

Use a regular Ubuntu 24.04 x86-64 account with sudo access for APT. Choose one way to get the project, then run the installer from the extracted or cloned directory.

**Download the installer and labs.** Save the [v3.1.0 archive](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/releases/download/v3.1.0/Silicon-Craft-EDA-Installer-3.1.0.tar.gz) and [SHA256SUMS](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/releases/download/v3.1.0/SHA256SUMS) in the same directory. Check the archive before extracting it.

```bash
grep '  Silicon-Craft-EDA-Installer-3.1.0.tar.gz$' SHA256SUMS | sha256sum --check - &&
  tar -xzf Silicon-Craft-EDA-Installer-3.1.0.tar.gz &&
  cd Silicon-Craft-EDA-Installer-3.1.0
```

**Or clone the release with Git.**

```bash
git clone --depth 1 --branch v3.1.0 https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer.git
cd Silicon-Craft-EDA-Installer
```

### Start with digital design

Preview the packages, then install the [digital profile](#choose-a-profile). Each install automatically verifies the requested components. If you already have Icarus Verilog, you can skip installation and [try the counter](examples/counter/README.md).

```bash
bash sc-eda.sh --digital --dry-run
bash sc-eda.sh --digital
source "$HOME/.local/share/silicon-craft-eda/activate"
```

### Install the full suite

For the native suite including SKY130 and ASAP7, use `bash sc-eda.sh`. To include the OpenLane 2 container, use `--all`. Only OpenLane requires rootless Podman.

```bash
bash sc-eda.sh --all --dry-run
bash sc-eda.sh --all
source "$HOME/.local/share/silicon-craft-eda/activate"
```

Run the `source` line in each new Bash session. To recheck installed tools, repeat your installation command with `--verify`, for example `bash sc-eda.sh --digital --verify`. Run `bash sc-eda.sh --help` for all options.

**Upgrading from v3.0.0** — Use `sc-eda.sh` for new commands. You can verify an existing installation with its original prefix. Running the installer again creates the new `activate` file. Source it in new Bash sessions.

### System requirements

- Use Ubuntu's **main** and **universe** repositories. The installer updates the package index, simulates the transaction, then uses APT to install dependencies and checks their installed status. APT may update packages needed to resolve dependencies. The script does not run a distribution-wide upgrade.
- Plan for 16 GiB RAM and at least 15 GiB of free space for a fresh native installation. Allow additional space for container images, downloads and designs. On small VMs, specify `--jobs 1` or `--jobs 2`.
- On WSL2 use Ubuntu 24.04 and keep the installation on the Linux filesystem. GUI tools require a working display such as WSLg. A VM or WSL instance running OpenLane must support rootless Podman. The script leaves display, shell startup and group settings unchanged.
- Builds, downloads, Python packages and PDKs stay in user space. Use a **new directory** without spaces, owned by the current account. The default is `~/.local/share/silicon-craft-eda`. Source its `activate` in each Bash session where the tools are needed.

## Choose a profile

Combine flags in one command. Repeat the same flags when verifying a partial install.

| Flag | Installs |
| --- | --- |
| `--native` (default) | All native components and both PDKs |
| `--all` | Native suite and OpenLane 2 with rootless Podman |
| `--digital` | OSS CAD Suite including Yosys, ABC, Icarus, Verilator, GTKWave, SymbiYosys and Z3 |
| `--analog` | Magic, Netgen LVS, Xschem, Ngspice, IRSIM, KLayout and SKY130 |
| `--timing` | Standalone OpenSTA (`sta`), CUDD and OpenTimer (`ot-shell`) |
| `--physical` | Digital suite, OpenROAD with integrated STA, KLayout, a pinned ORFS checkout, Python environment, both PDKs and GCD designs |
| `--riscv` | Bare-metal GCC and binutils for RISC-V |
| `--sky130` | SKY130A/B common technology files, primitive models, I/O and high-density cells |
| `--asap7` | ASAP7 r1p7 models, design rule manual and ORFS 7.5-track digital views |
| `--openlane` | OpenLane 2.3.10 container, rootless Podman prerequisites and SKY130 |

The PDK-only choices install data. Choose `--physical` to run both digital flows. The SKY130 bundle intentionally selects the HD library, I/O and primitives from [Ciel's Open_PDKs build](https://github.com/fossi-foundation/ciel-releases/releases/tag/sky130-0fe599b2afb6708d281543108caf8310912f54af).

**ASAP7 is a predictive 7 nm FinFET kit for teaching and research.** It does not supply a commercial foundry process. The sample layouts are for learning and tool validation only. The [ASAP7 release](https://github.com/The-OpenROAD-Project/asap7) includes HSPICE-format model files. Use the accompanying ORFS platform for digital exercises. SKY130 Ngspice decks and ASAP7 models are different formats.

### Combine tool groups

Use the same installer for each configuration. To add tools later, run it again with the groups you want to add and the same prefix.

| Workstation | Command |
| --- | --- |
| Digital and RISC-V | `bash sc-eda.sh --digital --riscv` |
| Physical design and standalone timing | `bash sc-eda.sh --physical --timing` |
| Analog and standalone timing | `bash sc-eda.sh --analog --timing` |
| OpenLane and SKY130 | `bash sc-eda.sh --openlane` |

## Lab setup and dependencies

`--dry-run` previews a plan. `--check-deps` reads the installed Ubuntu package list and reports missing packages. It exits with a nonzero status if prerequisites are missing. Neither command installs software, contacts a server or creates a prefix.

```bash
bash sc-eda.sh --native --check-deps
```

An administrator can provision shared packages once per machine. Each student then installs the selected components in their own account. Change `--native` to the desired group or combination throughout.

```bash
# Administrator
bash sc-eda.sh --native --deps-only

# Student
bash sc-eda.sh --native --check-deps
bash sc-eda.sh --native --no-apt --jobs 2
source "$HOME/.local/share/silicon-craft-eda/activate"
bash sc-eda.sh --native --verify
```

`--deps-only` covers Ubuntu packages. Depending on the selected groups, the installer also builds CUDD, resolves the ORFS hash-locked Python packages in a private virtual environment and fetches the selected PDKs or image. `--no-apt` checks the prerequisite list before building. It still requires network access for resources missing from the cache.

Use `--prefix "$HOME/eda-sc"` for another installation. Repeat that prefix whenever you install or verify, and source `"$HOME/eda-sc/activate"`. Use `--cache /path/to/archives` to reuse verified archives across installations. Keep this directory private or administrator-managed. An incomplete read-only cache cannot accept missing downloads.

## First lab

Choose any one of these four free, independent labs. Start each in a new Bash terminal at the repository root. For installer profiles, source the [activation file](#install) and verify the matching profile before you begin. Use your own prefix if you changed it.

**Lab record** — Save the command, one result or annotated screenshot, and one sentence explaining what it proves. The [published measurements](VALIDATION.md) are reference values. Record your own results separately.

| Goal | What you need | What to check |
| --- | --- | --- |
| [Simulate an 8-bit counter](examples/counter/README.md) | Icarus Verilog or `--digital` | Distinguish rollover from a synchronous reset and catch an intentional bug |
| [Simulate a SKY130 inverter](#sky130-inverter) | `--analog` | Measure the input voltage where input and output are equal |
| [Compare two digital layouts](#sky130hd-and-asap7-layouts) | `--physical` | Open both layouts and identify the top cell in KLayout |
| [Build the SKY130 counter layout](#sky130-counter-layout) | `--openlane` | Locate the final GDS and review the DRC and LVS results |

### SKY130HD and ASAP7 layouts

**Question** — Does the design name change when you change platforms?

```mermaid
flowchart TD
  A["GCD RTL"] --> B["SKY130HD cells and constraints"]
  A --> C["ASAP7 cells and constraints"]
  B --> D["SKY130HD GDS"]
  C --> E["ASAP7 GDS"]
  D --> F["KLayout • check each hierarchy"]
  E --> F
```

Activate the environment, create a fresh project directory, and run the two reference designs. The commands use the same GCD RTL and each platform's own constraints.

```bash
source "$HOME/.local/share/silicon-craft-eda/activate"
mkdir -p "$HOME/sc-labs"
work=$(mktemp -d "$HOME/sc-labs/gcd.XXXXXX") &&
  cd "$work" &&
  sc-gcd sky130hd &&
  sc-gcd asap7 &&
  klayout results/sky130hd/gcd/base/6_final.gds results/asap7/gcd/base/6_final.gds
```

In KLayout, select each layout in turn. Find the root of the **Cells** tree, expand it and use Zoom Fit to check for visible geometry. Record both root names and one visible difference. If a file is missing, inspect that platform’s logs under `logs/` before opening KLayout again.

Both layouts should have a top cell named `gcd`. Their libraries and constraints differ, so layout area alone cannot tell you which process performs better. See the [reference results](VALIDATION.md#gds-tests).

The launcher uses two threads by default. Set `SC_JOBS=4 sc-gcd sky130hd` to override it. Results, reports, intermediate files and logs stay in the current directory. Use a space-free path. ORFS may reuse previous results, so start in a new directory for an independent experiment. The selected ORFS revision contains experimental optimizations. Review routing, timing and verification reports separately.

### SKY130 inverter

![PMOS pull-up and NMOS pull-down with common gates and drains. The falling transfer curve intersects the unity line near 0.87 V.](examples/inverter.svg)

At low input, the PMOS pulls the output high. At high input, the NMOS pulls it low. The diagonal marks equal input and output voltages.

After installing `--analog` and sourcing `activate`, use Ngspice to see how a CMOS inverter switches. Predict the output at 0 V and 1.8 V input. Then sweep the input in 10 mV steps and find where the output equals the input.

```bash
lab=$(mktemp -d)
cat > "$lab/inverter.sp" <<SPICE
Silicon Craft VLSI - SKY130 inverter DC transfer
.lib "$SKY130A/libs.tech/ngspice/sky130.lib.spice" tt
Vdd vdd 0 1.8
Vin in 0 0
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
.control
dc Vin 0 1.8 0.01
set wr_singlescale
set wr_vecnames
wrdata transfer.dat v(out)
meas dc high find v(out) at=0
meas dc low find v(out) at=1.8
meas dc crossing when v(out)=v(in) cross=1
quit
.endc
.end
SPICE
(cd "$lab" && ngspice -n -b inverter.sp)
head "$lab/transfer.dat"
```

Read `high`, `low` and `crossing` in the terminal. Check the number of data rows with `awk 'END {print NR-1}' "$lab/transfer.dat"` (one header). If the model fails to load, check `ls "$SKY130A/libs.tech/ngspice/sky130.lib.spice"` after activation.

The [reference run](VALIDATION.md#release-checks) produced 181 samples. The output fell from about 1.8 V to nearly 0 V. Input and output were equal near 0.87 V. Try doubling the PMOS width from 2 to 4 µm. Which way does the crossing move? Compare both runs at the same supply voltage and model corner.

Run the wider device in a separate directory to preserve the original data.

```bash
wide=$(mktemp -d)
sed 's/W=2 L=/W=4 L=/' "$lab/inverter.sp" > "$wide/inverter.sp"
(cd "$wide" && ngspice -n -b inverter.sp)
```

Record both crossings and their difference. The stronger pull-up requires a higher input to balance the pull-down. The published typical-corner run shifted from 0.869827 V to 0.905816 V.

### SKY130 analog tools

For these launchers, install the `--analog` profile or the full native suite and source `activate`. The activation file exports `PDK_ROOT`, `PDK`, `SKY130A`, `SKY130B`, `ASAP7_PDK`, `ASAP7_PLATFORM`, `SKY130HD_PLATFORM` and `ORFS_ROOT` for installed components. ORFS uses its own pinned digital views. The separate Open_PDKs installation serves Magic, Xschem, Ngspice, Netgen and OpenLane.

```bash
magic-sky130
xschem-sky130
SC_SKY130_VARIANT=sky130B magic-sky130
```

The original `magic` and `xschem` commands remain available without menus. The SKY130 launchers forward command-line arguments.

### SKY130 counter layout

**Goal** — Trace the counter RTL to a layout and check its geometry and connectivity. The [configuration](examples/counter/config.json) selects only `counter.v` and targets a 20 ns clock. The simulation uses a separate 10 ns clock.

```mermaid
flowchart TD
  A["RTL and configuration"] --> B["Synthesis and floorplan"]
  B --> C["Placement and clock tree"]
  C --> D["Routing and GDS export"]
  D --> E["DRC • geometry rules"]
  D --> F["LVS • extracted vs intended circuit"]
```

For OpenLane, place the configuration and all its design inputs in a dedicated project directory and use paths relative to the configuration. Run `sc-openlane path/to/project/config.json`. The container receives the project directory read-write and the SKY130 tree read-only. Runtime networking is disabled. If `podman info` fails, ask the system administrator to check user namespaces and subordinate UID/GID assignments. You can still run the native profiles.

The repository includes a small SKY130 counter. Run these commands from the repository root after installing `--openlane` or `--all`.

```bash
source "$HOME/.local/share/silicon-craft-eda/activate"
mkdir -p "$HOME/sc-labs"
project=$(mktemp -d "$HOME/sc-labs/counter.XXXXXX") &&
  cp examples/counter/{counter.v,config.json} "$project/" &&
  sc-openlane "$project/config.json"
```

After a successful flow, inspect the single run in this fresh project.

```bash
python3 - "$project" <<'PY'
import json, pathlib, sys
final, = pathlib.Path(sys.argv[1]).glob("runs/*/final")
gds = final / "gds/counter.gds"
print(gds, gds.stat().st_size, "bytes")
metrics = json.loads((final / "metrics.json").read_text())
for key, value in sorted(metrics.items()):
    if "drc" in key.lower() or "lvs" in key.lower():
        print(key, value)
PY
```

Record the nonempty GDS path and the error counts below. Open the GDS in KLayout if available. If the final directory is missing, inspect the failed stage in `"$project/runs"`.

| Check | Routing DRC | Magic DRC | KLayout DRC | LVS |
| --- | ---: | ---: | ---: | ---: |
| [v3.0.0 baseline](VALIDATION.md#gds-tests) | 0 | 0 | 0 | 0 |
| Your run | ___ | ___ | ___ | ___ |

Treat missing checks as **unverified**. Investigate nonzero counts in the corresponding stage reports. This example uses fallback timing constraints and does not establish fabrication readiness.

## Recovery and verification

See the [validation report](VALIDATION.md) for the test environment, measured results and known limitations.

- Re-run the same command after a download or build failure. Completed components with matching revisions are reused. A failed build does not replace a previously completed component. Unpublished build directories can remain under `releases/`. Never remove a release targeted by an active symlink.
- Inspect `logs/install-*.log` and the accompanying `.packages` list in your prefix. Ubuntu package versions follow the configured repositories. Archive hashes, the ORFS Git commit and the OpenLane image digest are pinned in the script.
- `--verify` uses temporary test files. It checks selected PDK files, compiles and simulates RTL, lints and synthesizes it, runs a transistor DC test and an LVS comparison, loads both digital libraries in OpenROAD, and tests selected timing and RISC-V executables. The OpenLane check starts the image and prints its version. The two full GCD flows are separate commands.
- If verification reports an installer running, wait for the other operation to finish. Keep the installation marker in place.
- For offline project tests, run `/usr/bin/python3 tests/test_eda.py`. The tests use Python’s standard library and run the counter exercise when Icarus is available.
- To [report a bug](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/issues/new/choose), include `bash sc-eda.sh --version`, your Ubuntu version, selected groups and the first error. Remove personal and confidential information.

## Acknowledgments

The [EDA Tools Installer](https://github.com/mukulkumar011/EDA-Tools-Installer) by Mukul Kumar of NIELIT CoE Noida inspired this project. Silicon Craft VLSI implemented the installer in this repository independently.

## License

Silicic Innova Technologies Pvt Ltd releases the Silicon Craft installer, tests, examples and documentation under the [MIT License](LICENSE). Keep the copyright and license notices when distributing copies or substantial portions of this work.

## Upstream projects

We thank the engineers, researchers and maintainers who make these labs possible. The installer retrieves third-party tools and PDKs from their upstream projects. Their licenses and citation requirements continue to apply. See [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build), [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD/releases), [OpenROAD Flow Scripts](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/1c2948c95624a25774aedc459500cb53ee7d5f90), [ASAP7](https://github.com/The-OpenROAD-Project/asap7), [Ciel](https://github.com/fossi-foundation/ciel) and [OpenLane](https://openlane2.readthedocs.io/).
