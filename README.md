# Silicon Craft VLSI · Open-source EDA installer 3.2.0

**Dr. K. Swaminathan** · Silicic Innova Technologies Pvt Ltd, Chennai

[Download v3.2.0](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/releases/tag/v3.2.0) · [Install](#install) · [Choose tools](#choose-a-profile) · [Free labs](#first-lab) · [Test results](VALIDATION.md) · [Training and support](SUPPORT.md)

**One installer for Ubuntu 24.04 LTS on x86-64.** Use [sc-eda.sh](sc-eda.sh) to set up a Verilog workstation, a SKY130 analog lab or an RTL-to-GDSII flow with SKY130HD and predictive ASAP7. You can combine tool groups in one command.

**[Start here · Four hands-on labs and five PDF manuals](#first-lab)**

## Our commitment to open VLSI education

We aim to earn the VLSI community’s trust by sharing working designs, practical lessons and results anyone can verify. Individuals, colleges and companies can use Silicon Craft’s installer and learning materials free of charge for education, R&D and commercial work under the [MIT License](LICENSE). Third-party tools and PDKs keep their own licenses.

**Training and engineering services are optional.** You can complete all the labs independently. For guided practice, an instructor can review your design, help diagnose a failure and show you how to verify the fix. We also offer faculty training, lab setup, customization and ongoing support. [See examples and request a quote](SUPPORT.md#optional-paid-services).

## Install

Use a regular Ubuntu 24.04 x86-64 account with sudo access for APT. Choose one way to get the project, then run the installer from the extracted or cloned directory.

**Download the installer and labs.** Save the [v3.2.0 archive](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/releases/download/v3.2.0/Silicon-Craft-EDA-Installer-3.2.0.tar.gz) and [SHA256SUMS](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/releases/download/v3.2.0/SHA256SUMS) in the same directory. Check the archive before extracting it.

```bash
grep '  Silicon-Craft-EDA-Installer-3.2.0.tar.gz$' SHA256SUMS | sha256sum --check - &&
  tar -xzf Silicon-Craft-EDA-Installer-3.2.0.tar.gz &&
  cd Silicon-Craft-EDA-Installer-3.2.0
```

**Or clone the release with Git.**

```bash
git clone --depth 1 --branch v3.2.0 https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer.git
cd Silicon-Craft-EDA-Installer
```

### Start with digital design

Preview the packages, then install the [digital profile](#choose-a-profile). Each install automatically verifies the requested components. If you already have Icarus Verilog, you can skip installation and [try the counter](labs/01-counter/README.md).

```bash
bash sc-eda.sh --digital --dry-run
bash sc-eda.sh --digital
source "$HOME/.local/share/silicon-craft-eda/activate"
```

After each new tool installation, look for a message such as `The tool Yosys installed successfully`. An existing matching component reports reuse. Wait for the final verification result before starting a lab.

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
| `--openlane` | OpenLane 2.3.10, Podman, SKY130, Make, Python 3, Icarus and KLayout |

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

[Choose a lab](labs/README.md) · [Setup manual](manuals/00-workstation.pdf) · [Worked results](VALIDATION.md#lab-results)

All four exercises are free and independent. Install your chosen profile and source the activation file. Run the commands from the repository root, using a path without spaces. Lab 01 includes a direct Icarus-only option.

| Goal | What you need | What to check | User manual |
| --- | --- | --- | --- |
| [01 · Simulate an 8-bit counter](labs/01-counter/README.md) | Icarus Verilog or `--digital` | Distinguish rollover from a synchronous reset and catch an intentional bug. | [PDF](manuals/01-counter.pdf) |
| [02 · Simulate a SKY130 inverter](labs/02-inverter/README.md) | `--analog` | Measure the input voltage where input and output are equal. | [PDF](manuals/02-inverter.pdf) |
| [03 · Compare two digital layouts](labs/03-asap7/README.md) | `--physical` | Open both GCD layouts and identify the top cell in KLayout. | [PDF](manuals/03-asap7.pdf) |
| [04 · Build the SKY130 counter layout](labs/04-sky130/README.md) | `--openlane` | Locate the final GDS and review the DRC and LVS results. | [PDF](manuals/04-sky130.pdf) |

```bash
make -C labs rtl       # Lab 01 with --digital
make -C labs inverter  # Lab 02
make -C labs gcd       # Lab 03
make -C labs sky130    # Lab 04
```

### SKY130HD and ASAP7 layouts

The [physical design guide](labs/03-asap7/README.md) compares the bundled ORFS GCD designs and extends the counter exercise to predictive ASAP7. Use `make -C labs asap7` for the counter and `make -C labs asap7-drc` to inspect the seven KLayout markers. The GCD reference commands `sc-gcd sky130hd` and `sc-gcd asap7` remain available. Work in a fresh project directory for an independent run.

### SKY130 inverter

The [inverter lab](labs/02-inverter/README.md) includes a SPICE template and sweep program. The [reference measurements](VALIDATION.md#lab-results) show the crossing shift when the PMOS width doubles.

### SKY130 analog tools

For these launchers, install the `--analog` profile or the full native suite and source `activate`. The activation file exports `PDK_ROOT`, `PDK`, `SKY130A`, `SKY130B`, `ASAP7_PDK`, `ASAP7_PLATFORM`, `SKY130HD_PLATFORM` and `ORFS_ROOT` for installed components. ORFS uses its own pinned digital views. The separate Open_PDKs installation serves Magic, Xschem, Ngspice, Netgen and OpenLane.

```bash
magic-sky130
xschem-sky130
SC_SKY130_VARIANT=sky130B magic-sky130
```

The original `magic` and `xschem` commands remain available without menus. The SKY130 launchers forward command-line arguments.

### SKY130 counter layout

The [SKY130 guide](labs/04-sky130/README.md) uses the [shared RTL](examples/counter/counter.v), [timing constraints](examples/counter/counter.sdc) and [OpenLane configuration](examples/counter/config.json). Find the last successful layout at `labs/build/sky130-final/gds/counter.gds` and the checks in `labs/build/sky130-final/metrics.json`.

For your own design, keep configuration and inputs in a dedicated project folder and run `sc-openlane path/to/project/config.json`. The container mounts the project read-write and SKY130 read-only with runtime networking disabled. Check user namespaces and subordinate UID/GID assignments if `podman info` fails.

The [pin map](labs/04-sky130/pin-map.csv) describes a core without bond pads. A shuttle or package has yet to be selected. Neither layout is ready for fabrication.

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
