# Silicon Craft VLSI · Open-source EDA installer 3.0

**Dr. K. Swaminathan** · Silicic Innova Technologies Pvt Ltd, Chennai

Set up a VLSI lab on **Ubuntu 24.04 LTS, x86-64**. Start with Verilog simulation, explore analog circuits with SKY130A/B, or take a digital design from RTL to layout with SKY130HD and ASAP7.

[Install the tools](#install) · [Try the free counter lab](examples/counter/README.md) · [See validation results](VALIDATION.md)

## Our commitment to open VLSI education

Our goal is to earn the VLSI community’s trust by sharing practical lessons, working designs and results anyone can verify. Students, independent researchers, colleges and companies can use our installer, lessons, examples and tests free of charge under the [MIT License](LICENSE). Each downloaded tool and PDK keeps its own license.

**Silicon Craft charges for optional training and engineering services.** You can complete every public lab on your own. If you want guidance, our instructors can review your design, help you diagnose a failure and show you how to verify the fix. We also offer faculty training, lab setup, customization and ongoing support.

[Explore training and services](SUPPORT.md#optional-paid-services) · [Request a quote](SUPPORT.md#request-a-quote) · [Report a bug](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/issues/new/choose)

**About 7 nm.** ASAP7 is a predictive FinFET kit for research and teaching. It does not provide a commercial foundry process. Sample GDS files and verification results do not constitute fabrication sign-off.

## Install

### Get the source and lessons

Clone the repository to follow the labs in this guide.

```bash
git clone --depth 1 https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer.git
cd Silicon-Craft-EDA-Installer
```

### Get the versioned installer

If you prefer the [v3.0.0 release](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/releases/tag/v3.0.0), download its archive and `SHA256SUMS` to the same folder. The release predates the counter simulation lesson. Verify and extract the archive with these commands.

```bash
grep '  Silicon-Craft-EDA-Installer-3.0.0.tar.gz$' SHA256SUMS | sha256sum --check -
tar -xzf Silicon-Craft-EDA-Installer-3.0.0.tar.gz
cd Silicon-Craft-EDA-Installer-3.0.0
```

### Choose what to install

For the [counter lesson](examples/counter/README.md), use the digital profile. If you already have Icarus Verilog, you can go straight to the lesson.

```bash
bash install.sh --digital --dry-run
bash install.sh --digital
source "$HOME/.local/share/silicon-craft-eda/env.sh"
bash install.sh --digital --verify
```

For the complete suite, including OpenLane 2, use the commands below. Run the [installer](install.sh) from a regular Ubuntu account with sudo access for APT. Review the dry run before installing.

```bash
bash install.sh --all --dry-run
bash install.sh --all
source "$HOME/.local/share/silicon-craft-eda/env.sh"
bash install.sh --all --verify
```

For a workstation without container support, use `bash install.sh` and `bash install.sh --verify`. These commands use the native suite, including both PDKs. Only OpenLane 2 needs a container.

- Use Ubuntu's **main** and **universe** repositories. The installer updates the package index, simulates the transaction, then uses APT to install dependencies and checks their installed status. APT may update packages needed to resolve dependencies. The script does not run a distribution-wide upgrade.
- Plan for 16 GiB RAM and at least 15 GiB of free space for a fresh native installation. Allow additional space for container images, downloads and designs. On small VMs, specify `--jobs 1` or `--jobs 2`.
- On WSL2 use Ubuntu 24.04 and keep the installation on the Linux filesystem. GUI tools require a working display such as WSLg. A VM or WSL instance running OpenLane must support rootless Podman. The script leaves display, shell startup and group settings unchanged.
- Builds, downloads, Python packages and PDKs stay in user space. Use a **new directory** without spaces, owned by the current account. The default is `~/.local/share/silicon-craft-eda`. Source its `env.sh` in each Bash session where the tools are needed.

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

The PDK-only choices install data. Choose `--physical` to run both digital flows. The SKY130 bundle intentionally selects the HD library, I/O and primitives from [Ciel's Open_PDKs build](https://github.com/fossi-foundation/ciel-releases/releases/tag/sky130-0fe599b2afb6708d281543108caf8310912f54af). The [ASAP7 release](https://github.com/The-OpenROAD-Project/asap7) includes HSPICE-format model files. Use the accompanying ORFS platform for digital exercises. SKY130 Ngspice decks and ASAP7 models are different formats.

## Lab setup and dependencies

An administrator can provision the shared Ubuntu packages once from a sudo-enabled account. Each student then installs under their own home directory.

```bash
# Administrator
bash install.sh --all --deps-only

# Student
bash install.sh --native --no-apt --jobs 2
source "$HOME/.local/share/silicon-craft-eda/env.sh"
bash install.sh --native --verify
```

`--deps-only` covers Ubuntu packages. During each user's install the script also builds CUDD, resolves the ORFS hash-locked Python packages in a private virtual environment and fetches any selected PDK or image. `--no-apt` checks the prerequisite list before building. It still requires network access for resources missing from the cache.

Use `--prefix "$HOME/eda-sc"` for another installation. Repeat that prefix whenever you install or verify, and source `"$HOME/eda-sc/env.sh"`. Use `--cache /path/to/archives` to reuse verified archives across installations. Keep this directory private or administrator-managed. An incomplete read-only cache cannot accept missing downloads.

## First lab

Choose an exercise based on the tools you have installed. All three are free to complete independently.

| Goal | What you need | What to check |
| --- | --- | --- |
| [Simulate an 8-bit counter](examples/counter/README.md) | Icarus Verilog or `--digital` | Distinguish rollover from a synchronous reset and catch an intentional bug |
| [Compare two digital layouts](#sky130hd-and-asap7-layouts) | `--physical` | Open both layouts and identify the top cell in KLayout |
| [Build the SKY130 counter layout](#sky130-counter-layout) | `--openlane` | Locate the final GDS and review the DRC and LVS results |

### SKY130HD and ASAP7 layouts

Activate the environment, create a fresh project directory, and run the two reference designs. The commands use the same GCD RTL and each platform's own constraints.

```bash
source "$HOME/.local/share/silicon-craft-eda/env.sh"
mkdir -p "$HOME/sc-labs/gcd"
cd "$HOME/sc-labs/gcd"
sc-gcd sky130hd
sc-gcd asap7
klayout results/sky130hd/gcd/base/6_final.gds results/asap7/gcd/base/6_final.gds
```

Both layouts should have a top cell named `gcd`. Their libraries and constraints differ, so layout area alone cannot tell you which process performs better. See the [reference results](VALIDATION.md#gds-tests).

The launcher uses two threads by default. Set `SC_JOBS=4 sc-gcd sky130hd` to override it. Results, reports, intermediate files and logs stay in the current directory. Use a space-free path. ORFS may reuse previous results, so start in a new directory for an independent experiment. The selected ORFS revision contains experimental optimizations. Review routing, timing and verification reports separately.

### SKY130 analog tools

For these launchers, install the `--analog` profile or the full native suite and source `env.sh`. The activation file exports `PDK_ROOT`, `PDK`, `SKY130A`, `SKY130B`, `ASAP7_PDK`, `ASAP7_PLATFORM`, `SKY130HD_PLATFORM` and `ORFS_ROOT` for installed components. ORFS uses its own pinned digital views. The separate Open_PDKs installation serves Magic, Xschem, Ngspice, Netgen and OpenLane.

```bash
magic-sky130
xschem-sky130
SC_SKY130_VARIANT=sky130B magic-sky130
```

The original `magic` and `xschem` commands remain available without menus. The SKY130 launchers forward command-line arguments.

### SKY130 counter layout

For OpenLane, place the configuration and all its design inputs in a dedicated project directory and use paths relative to the configuration. Run `sc-openlane path/to/project/config.json`. The container receives the project directory read-write and the SKY130 tree read-only. Runtime networking is disabled. If `podman info` fails, ask the system administrator to check user namespaces and subordinate UID/GID assignments. You can still run the native profiles.

The repository includes a small SKY130 counter. Run these commands from the repository root after installing `--openlane` or `--all`.

```bash
source "$HOME/.local/share/silicon-craft-eda/env.sh"
mkdir -p "$HOME/sc-labs"
cp -r examples/counter "$HOME/sc-labs/"
sc-openlane "$HOME/sc-labs/counter/config.json"
```

Look in the latest run under `~/sc-labs/counter/runs/`. If you have KLayout, open `final/gds/counter.gds` to inspect the layout. Check the design rule check (DRC) and layout versus schematic (LVS) counts in `final/metrics.json` against the [validation report](VALIDATION.md#gds-tests).

## Recovery and verification

See the [validation report](VALIDATION.md) for the test environment, measured results and known limitations.

- Re-run the same command after a download or build failure. Completed components with matching revisions are reused. A failed build does not replace a previously completed component. Unpublished build directories can remain under `releases/`. Never remove a release targeted by an active symlink.
- Inspect `logs/install-*.log` and the accompanying `.packages` list in your prefix. Ubuntu package versions follow the configured repositories. Archive hashes, the ORFS Git commit and the OpenLane image digest are pinned in the script.
- `--verify` uses temporary test files. It checks selected PDK files, compiles and simulates RTL, lints and synthesizes it, runs a transistor DC test and an LVS comparison, loads both digital libraries in OpenROAD, and tests selected timing and RISC-V executables. The OpenLane check starts the image and prints its version. The two full GCD flows are separate commands.
- `bash tests/cli.sh` checks Bash syntax, line endings, invalid arguments, profile dependencies and dry-run behavior without installing any software.

## Acknowledgments

The [EDA Tools Installer](https://github.com/mukulkumar011/EDA-Tools-Installer) by Mukul Kumar of NIELIT CoE Noida inspired this project. Silicon Craft VLSI implemented the installer in this repository independently.

## License

Silicic Innova Technologies Pvt Ltd releases the Silicon Craft installer, tests, example and documentation under the [MIT License](LICENSE). Keep the copyright and license notices when distributing copies or substantial portions of this work.

## Upstream projects

We thank the engineers, researchers and maintainers who make these labs possible. The installer retrieves third-party tools and PDKs from their upstream projects. Their licenses and citation requirements continue to apply. See [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build), [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD/releases), [OpenROAD Flow Scripts](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/1c2948c95624a25774aedc459500cb53ee7d5f90), [ASAP7](https://github.com/The-OpenROAD-Project/asap7), [Ciel](https://github.com/fossi-foundation/ciel) and [OpenLane](https://openlane2.readthedocs.io/).
