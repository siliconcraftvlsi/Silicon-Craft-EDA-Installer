# Silicon Craft VLSI · Open-source EDA installer 3.2.0

**Dr. K. Swaminathan** · Silicic Innova Technologies Pvt Ltd, Chennai

[Download all five labs](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/archive/refs/heads/main.zip) · [Install](#install) · [Choose tools](#choose-a-profile) · [Free labs](#first-lab) · [Test results](VALIDATION.md) · [Training and support](SUPPORT.md)

**One installer for Ubuntu 24.04 LTS on x86-64.** Use [sc-eda.sh](sc-eda.sh) to set up a Verilog workstation, a SKY130 analog lab or an RTL-to-GDSII flow with SKY130HD and predictive ASAP7. You can combine tool groups in one command.

**[Start here · Five hands-on labs and six PDF manuals](#first-lab)**

## Our commitment to open VLSI education

We aim to earn the VLSI community’s trust by sharing working designs, practical lessons and results anyone can verify. Individuals, colleges and companies can use Silicon Craft’s installer and learning materials free of charge for education, R&D and commercial work under the [MIT License](LICENSE). Third-party tools and PDKs keep their own licenses.

**Training and engineering services are optional.** You can complete all the labs independently. For guided practice, an instructor can review your design, help diagnose a failure and show you how to verify the fix. We also offer faculty training, lab setup, customization and ongoing support. [See examples and request a quote](SUPPORT.md#optional-paid-services).

## Install

Use a regular Ubuntu 24.04 x86-64 account with sudo access for APT. Choose one way to get the project, then run the installer from the extracted or cloned directory.

**For all five labs and the latest fixes**, extract the [main branch ZIP](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/archive/refs/heads/main.zip) and open its folder in Bash, or clone the repository with Git.

```bash
git clone --depth 1 --branch main https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer.git
cd Silicon-Craft-EDA-Installer
```

**For the original four-lab release**, save the [v3.2.0 archive](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/releases/download/v3.2.0/Silicon-Craft-EDA-Installer-3.2.0.tar.gz) and [SHA256SUMS](https://github.com/siliconcraftvlsi/Silicon-Craft-EDA-Installer/releases/download/v3.2.0/SHA256SUMS) in the same directory. Check the archive before extracting it.

```bash
grep '  Silicon-Craft-EDA-Installer-3.2.0.tar.gz$' SHA256SUMS | sha256sum --check - &&
  tar -xzf Silicon-Craft-EDA-Installer-3.2.0.tar.gz &&
  cd Silicon-Craft-EDA-Installer-3.2.0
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

To switch installations in one Bash session, source the new prefix’s `activate` file. Check `echo "$SC_EDA_ROOT"` and `command -v yosys` for a digital installation. For an older installation, rerun the updated installer with the same prefix and profiles to regenerate `activate`. The `--verify` option leaves that file unchanged.

## First lab

[Print the laboratory manual (PDF, 19 pages)](docs/first-lab/first-lab.pdf) · [Choose a lab](labs/README.md) · [Setup manual](manuals/00-workstation.pdf) · [Worked results](VALIDATION.md#lab-results)

Choose **one** free exercise. Each runs independently on Ubuntu 24.04 x86-64. Open a goal for the short exercise or its PDF for the longer lab.

| Goal and manual | What&nbsp;you&nbsp;need | What to check |
| --- | --- | --- |
| [01 · Simulate an 8-bit counter](examples/counter/README.md) · [PDF](manuals/01-counter.pdf) | Icarus Verilog or<br>`--digital` | Tell rollover from synchronous reset. Catch a bug. |
| [02 · Simulate a SKY130 inverter](#sky130-inverter) · [PDF](manuals/02-inverter.pdf) | `--analog` | Find where Vin = Vout. |
| [03 · Compare two digital layouts](#sky130hd-and-asap7-layouts) · [PDF](manuals/03-asap7.pdf) | `--physical` | Identify both top cells in KLayout. |
| [04 · Build the SKY130 counter layout](#sky130-counter-layout) · [PDF](manuals/04-sky130.pdf) | `--openlane` | Find the GDS. Review DRC and LVS. |
| [05 · Design a NAND gate with layout and LVS](labs/05-nand/README.md) · [PDF](manuals/05-nand.pdf) | `--analog` | Match the layout to the schematic. Find four faults. |

**Before you start**

1. Open Bash in the repository root. Run `pwd` and `ls sc-eda.sh examples/counter/counter.v`. If either file is missing, return to the folder you [cloned or extracted](#install).
2. Use a path without spaces. Keep this terminal open. Run each Bash block as a unit. Parentheses keep directory changes inside the block.
3. Record the new `/tmp` path each time. Each run keeps earlier results intact. Copy files you want to keep to a permanent folder before rebooting.

**Standalone Icarus.** Run `command -v iverilog && command -v vvp`. If both paths appear, skip activation and go straight to [Lab 01](examples/counter/README.md). It uses the default 10 ns clock. The [full counter lab](labs/01-counter/README.md) overrides it to 20 ns.

**Managed installation.** Use your [installed profile](#choose-a-profile). Set `profile` to the one flag in your row. For a custom installation, set `prefix` to the directory you passed to `--prefix`. If activation or verification fails, check the prefix and profile. Leave the lab unverified until both steps succeed.

```bash
# Example for Lab 02. Change this flag for your lab.
profile=--analog
prefix="$HOME/.local/share/silicon-craft-eda"
source "$prefix/activate" &&
  bash sc-eda.sh "$profile" --prefix "$prefix" --verify
```

### 8-bit counter simulation

**01 · Why does the count return to zero twice?** Use standalone Icarus or `--digital`. Predict what happens after 255 when reset is low.

![Register-transfer diagram. An adder forms count plus one. A multiplexer picks that value or zero under rst. An eight-bit register stores it on the rising clock edge.](docs/first-lab/counter-block.svg)

1. Follow the [compile and trace steps](examples/counter/README.md#run-the-experiment). A passing run prints the path to `counter.vcd`. See the [startup waveform](examples/counter/README.md#read-the-waveform) to check the first four cycles.
2. Zoom to the final 40 ns. At 2565 ns, the eight-bit sum wraps to zero. At 2580 ns, reset rises. Follow the blue bus to see when the register clears.

![Counter at a 10 ns period. Both outputs wrap at 2565 ns. At 2582 ns the synchronous register still holds 1 but the faulty register has cleared to 0.](docs/first-lab/counter.svg)

3. [Inject the temporary reset fault](examples/counter/README.md#try-to-break-the-test). The orange trace ends at 2582 ns. Explain why sampling only after 2585 ns would miss the fault.

### SKY130 inverter

**02 · Where does Vin equal Vout?** Use `--analog` with Ngspice and SKY130A. **Predict** which way the crossing moves if you double only the PMOS width.

1. **Trace the current path.** In the [inverter circuit](labs/02-inverter/README.md), follow the upper PMOS from 1.8 V to Vout. Follow the lower NMOS from Vout to ground. Both gates receive Vin. Each body is tied to its source rail.

![SKY130A inverter. PMOS source and body connect to 1.8 V. NMOS source and body connect to ground. Both lengths are 0.15 µm. NMOS width is 1 µm and PMOS width changes from 2 to 4 µm.](docs/first-lab/inverter.svg)

2. **Read the deck.** On the `Xp` and `Xn` lines, read the four nodes in drain, gate, source, body order. Node `0` is ground. Both devices have a 0.15 µm channel length. The NMOS width stays at 1 µm.

3. **Run both sweeps.** Bash expands the SKY130A model path in the deck. The `tt` library selects typical NMOS and PMOS models. At 27 °C, `dc` sweeps Vin from 0 to 1.8 V in 10 mV steps. The `sed` command changes only the PMOS width in the second directory. Keep the closing `SPICE` on its own line.

```bash
(
set -eu
run=$(mktemp -d /tmp/sc-inverter.XXXXXXXX)
echo "Results: $run"
mkdir "$run/w2" "$run/w4"
cat > "$run/w2/inverter.sp" <<SPICE
Silicon Craft VLSI - SKY130A inverter DC transfer
.lib "$SKY130A/libs.tech/ngspice/sky130.lib.spice" tt
.temp 27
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
sed '/^Xp /s/W=2 /W=4 /' "$run/w2/inverter.sp" > "$run/w4/inverter.sp"
for dir in "$run/w2" "$run/w4"; do
  echo "$dir"
  cd "$dir"
  ngspice -n -b inverter.sp > run.log 2>&1
  awk 'NR > 1 && NF {n++} END {print n, "samples"; exit(n != 181)}' transfer.dat
  grep -E '^(high|low|crossing)[[:space:]]+=' run.log
  grep -Eq '^crossing[[:space:]]+=[[:space:]]*[0-9]' run.log
done
)
```

4. **Check the files.** Open `w2/transfer.dat` and `w4/transfer.dat` under the printed path. The first column is Vin and the second is Vout. Ignore the header. There are 180 intervals and **181 samples** because both endpoints count.

5. **Check the rails.** In each `run.log`, `high` should be near 1.8 V at Vin = 0 V. The PMOS conducts. At Vin = 1.8 V the NMOS conducts and `low` should be near ground.

6. **Find the switching voltage.** Follow each measured curve to the grey line where Vout = Vin. `cross=1` requests the first intersection. Ngspice estimates it between samples and prints `crossing` in volts. This plot uses both `transfer.dat` files from Ngspice 42.

![Measured Ngspice 42 data. Vout falls as Vin rises. The 2 µm curve meets Vout = Vin near 0.870 V and the 4 µm curve near 0.906 V. Both axes are in volts.](docs/first-lab/transfer.svg)

| PMOS width | Your first crossing (V) | [Published reference](VALIDATION.md#lab-results) (V) |
| --- | --- | --- |
| 2 µm | _____ | 0.869827 |
| 4 µm | _____ | 0.905816 |

7. **Compare the runs.** Subtract the 2 µm result from the 4 µm result. Multiply by 1,000 to get millivolts. The published shift is about +36 mV. These values are references, never pass limits. A wider PMOS pulls up more strongly. Vin must rise further for the NMOS to balance it.

**Missing data?** Check `run.log` for a model error. Verify `test -r "$SKY130A/libs.tech/ngspice/sky130.lib.spice"` after activation. Repeat step 2 in a fresh run.

**Interpret.** If Vin is fixed at the original crossing, what happens to Vout when the PMOS is widened?

**See every waveform.** [Twelve short Ngspice programs](labs/02-inverter/README.md#plot-every-inverter-characteristic) plot the transistor curves, transfer curve, noise margins, corners, switching, load, supply, AC, noise and a ring oscillator. Then [draw the layout](labs/02-inverter/README.md#draw-the-inverter-layout), run DRC and LVS, and compare it with the schematic.

**Go further.** [Characterize the same inverter](labs/02-inverter/README.md#characterize-the-inverter) with operating point, transfer function, DC, transient, Fourier, AC, noise, pole-zero, corner and mismatch analyses. The [PDF](docs/first-lab/first-lab.pdf) covers this in its fifth experiment.

### SKY130 analog tools

<details>
<summary>Optional Magic and Xschem launchers</summary>

For these launchers, install the `--analog` profile or the full native suite and source `activate`. The activation file exports `PDK_ROOT`, `PDK`, `SKY130A`, `SKY130B`, `ASAP7_PDK`, `ASAP7_PLATFORM`, `SKY130HD_PLATFORM` and `ORFS_ROOT` for installed components. ORFS uses its own pinned digital views. The separate Open_PDKs installation serves Magic, Xschem, Ngspice, Netgen and OpenLane.

```bash
magic-sky130
xschem-sky130
SC_SKY130_VARIANT=sky130B magic-sky130
```

The original `magic` and `xschem` commands remain available without menus. The SKY130 launchers forward command-line arguments.

</details>

### SKY130HD and ASAP7 layouts

**03 · Can the same greatest common divisor (GCD) circuit look different?** Use `--physical` and a graphical desktop for KLayout. **Predict** whether the top cell name or its dimensions will change.

![GCD block diagram. A three-state controller drives two multiplexers and two 16-bit registers. A subtractor and two comparators feed the results back.](docs/first-lab/gcd-block.svg)

1. **Compare the inputs.** OpenROAD Flow Scripts (ORFS) uses the same RTL on both branches. The standard cells and timing constraints (SDC) differ. Find the clock definition for SKY130HD and predictive 7 nm ASAP7. Check the time units before comparing the numbers.

```bash
(
set -eu
cd "$ORFS_ROOT/flow/designs"
head -n 30 src/gcd/gcd.v
for platform in sky130hd asap7; do
  echo "$platform"
  cat "$platform/gcd/constraint.sdc"
done
)
```

```mermaid
flowchart TD
  accTitle: One GCD design on two platforms
  accDescr: Shared GCD RTL feeds separate SKY130HD and predictive ASAP7 builds. Each has its own library, timing constraints and GDS.
  R["Shared GCD RTL"] --> S["SKY130HD"]
  R --> A["Predictive ASAP7"]
  S --> SL["HD cells + SDC"]
  A --> AL["ASAP7 cells + SDC"]
  SL --> SG["SKY130HD GDS"]
  AL --> AG["ASAP7 GDS"]
```

2. **Build both layouts.** Run both launchers in the same new directory. Each writes to a different platform folder. Back at the repository root, use [KLayout’s Python reader](labs/inspect_gds.py) to print the top cell and bounding box. For a headless run, omit the `klayout` line.

```bash
(
set -eu
command -v sc-gcd
run=$(mktemp -d /tmp/sc-gcd.XXXXXXXX)
echo "Results: $run"
(cd "$run" && sc-gcd sky130hd && sc-gcd asap7)
sky="$run/results/sky130hd/gcd/base/6_final.gds"
asap="$run/results/asap7/gcd/base/6_final.gds"
"$SC_EDA_ROOT/python/bin/python3" labs/inspect_gds.py \
  gcd "$sky" "$asap"
klayout "$sky" "$asap"
)
```

3. **Read the terminal output.** Match each file path to its platform. Look for `gcd`, the cell definition count and the width × height in µm. The reader stops if a reference is unresolved or the top cell is empty.

4. **Explore KLayout.** Select the SKY130HD tab. In **Cells**, double-click the root `gcd` and choose **Zoom Fit**. Expand the triangle beside `gcd`. Select a child to see a reusable cell. Return to `gcd` and show all hierarchy levels. Repeat in the ASAP7 tab.

5. **Compare the metal patterns.** Look at the wide horizontal stripes. Count them from top to bottom. Toggle layers in the Layers panel to see which shapes disappear. Record one difference before reading the example captions.

| SKY130HD | Predictive ASAP7 |
| --- | --- |
| ![SKY130HD GCD in KLayout. Five broad horizontal stripes span the layout.](docs/first-lab/sky130hd.png) | ![ASAP7 GCD in KLayout. Two pairs of broad horizontal stripes sit near the edges.](docs/first-lab/asap7.png) |
| `gcd` · 80.040 × 81.600 µm. Five evenly spaced green stripes. | `gcd` · 8.694 × 8.640 µm. Paired green stripes near the top and bottom. |

These [v3.2.0 reference views](VALIDATION.md#lab-results) show selected routing layers in KLayout. Each view is fitted separately. Your layer colours and dimensions may differ.

| Your run | SKY130HD | ASAP7 |
| --- | --- | --- |
| Top cell | _____ | _____ |
| Width × height (µm) | _____ × _____ | _____ × _____ |
| One visible difference | _____ | _____ |

**Blank view?** Select the top cell again, show all layers and fit the view. On a headless machine the reader still checks both files. Leave the visual comparison unverified until you have a display.

**Interpret.** What else would you measure before claiming one design is faster? Fitting each layout fills the window regardless of size. Width and height only describe the space the design occupies. Compare timing reports under equivalent loads, corners and clock budgets to assess speed.

The [physical design guide](labs/03-asap7/README.md) also covers the separate ASAP7 **counter**. Its seven open KLayout markers belong to that exercise.

### SKY130 counter layout

**04 · Does the routed counter match its netlist?** Use `--openlane` with rootless Podman. **Predict** whether a wire connected to the wrong pin could pass a spacing check.

![OpenLane flow. Three input files pass through synthesis, floorplan, placement, clock tree and routing to GDS. DRC and LVS report error counts to metrics.json.](docs/first-lab/asic-flow.svg)

1. **Check the inputs.** Follow the [shared RTL](examples/counter/counter.v) through the flow. The [configuration](examples/counter/config.json) sets a 20 ns clock target (50 MHz). The [SDC](examples/counter/counter.sdc) supplies the timing constraints. You need timing reports to show whether the design meets that target. The testbench uses simulation delays and checks. Only the counter hardware goes into synthesis.

2. **Trace the stages.** Synthesis maps RTL to gates and registers. Floorplanning sets the block boundary and rows. Placement assigns cells to sites. Clock tree synthesis distributes `clk`. Routing connects the pins. GDS stores the resulting geometry.

3. **Build in isolation.** Run the block below. Expect a launcher path and `Rootless: true`. Only the three hardware inputs are copied. The container can write to this project and read the PDK. Networking stays disabled. Write down the printed project path even if the build stops.

```bash
(
set -eu
command -v sc-openlane
rootless=$(podman info --format '{{.Host.Security.Rootless}}')
echo "Rootless: $rootless"
test "$rootless" = true
project=$(mktemp -d /tmp/sc-sky130.XXXXXXXX)
echo "Project: $project"
cp examples/counter/{counter.v,counter.sdc,config.json} "$project/"
sc-openlane "$project/config.json" -j 1

shopt -s nullglob
set -- "$project"/runs/*/final
if (( $# != 1 )); then
  echo "Unverified. Expected one final directory."
  exit 1
fi
final=$1
for file in "$final/gds/counter.gds" "$final/metrics.json"; do
  echo "$file"
  test -s "$file" || { echo "Missing or empty. Unverified."; exit 1; }
done
printf 'Open in KLayout: klayout "%s"\n' "$final/gds/counter.gds"
python3 - "$final/metrics.json" <<'PY'
import json, sys
with open(sys.argv[1]) as f:
    metrics = json.load(f)
keys = ("route__drc_errors", "magic__drc_error__count",
        "klayout__drc_error__count", "design__lvs_error__count")
complete = True
for key in keys:
    value = metrics.get(key)
    if type(value) is not int or value < 0:
        value = "UNVERIFIED"
        complete = False
    print(key, value)
if not complete:
    sys.exit("Check the metric names and the run logs.")
PY
)
```

4. **Find the eight stored bits.** The placement map below uses the coordinates in `final/def/counter.def` from a SKY130A teaching run. Q0 through Q7 are the flip-flops for `count[0]` through `count[7]`. Find Q0 near the lower left and its output at the bottom edge. The three orange buffers distribute the clock. Grey cells provide physical support such as fill, taps and decoupling.

![Scaled SKY130A counter placement from the final DEF. Eight labelled flip-flops and three clock tree buffers sit among 13 rows. The clock and reset enter on the left.](docs/first-lab/placement.svg)

5. **Open your final GDS.** Copy the printed `klayout` command into a graphical terminal. Confirm the path ends in `runs/<run>/final/gds/counter.gds`. Select top cell `counter`, fit the view and show all hierarchy levels. The example below is a KLayout capture of the same 47.46 × 58.18 µm block.

<img src="docs/first-lab/counter-gds.png" width="480" alt="KLayout view of the routed SKY130A counter. Two vertical metal 4 supply straps cross horizontal metal 1 rails. Clock and reset reach the left edge.">

6. **Read the layers.** In the Layers panel, isolate metal 4 (`71/20`). The two broad vertical strips in this capture are VPWR on the left and VGND on the right. Restore metal 1 through 3 (`68/20`, `69/20`, `70/20`). Match the left-edge clock and reset and the bottom two outputs to the [pin map](labs/04-sky130/pin-map.csv). Colours depend on your layer settings. A crossing on different layers needs a via to make a connection.

7. **Review the checks.** Copy the four final counts from this run’s `final/metrics.json`. Ignore intermediate keys ending in `__iter:N`. Zero means that check reported no errors. A failed run, missing file, absent key or invalid count is **unverified**. Never fill a blank with zero.

| Check and metric key | Errors |
| --- | --- |
| Routing DRC<br>`route__drc_errors` | _____ |
| Magic DRC<br>`magic__drc_error__count` | _____ |
| KLayout DRC<br>`klayout__drc_error__count` | _____ |
| LVS<br>`design__lvs_error__count` | _____ |

**Podman fails?** Run `podman info` as a regular user. Check user namespaces and subordinate UID/GID assignments.

- **Design rule checking (DRC)** checks geometry such as width and spacing. In this run, inspect the `*-openroad-detailedrouting`, `*-magic-drc` or `*-klayout-drc` reports.
- **Layout versus schematic (LVS)** compares extracted connections with the netlist. Check `*-netgen-lvs` for opens, shorts or device mismatches.

**Interpret.** What evidence would you check if all DRC counts were zero but LVS found a short?

**Scope.** The [SKY130 guide](labs/04-sky130/README.md) and [pin map](labs/04-sky130/pin-map.csv) describe a teaching core without bond pads. No shuttle or package has been selected. None of these exercises provides fabrication signoff.

**Release evidence.** The [v3.0.0 layout baseline](VALIDATION.md#gds-tests) used fallback constraints for the counter. The [v3.1.0 release checks](VALIDATION.md#version-310-checks) did not repeat those layout flows. The [v3.2.0 results](VALIDATION.md#lab-results) used the explicit counter SDC. Keep your measurements separate.

<details>
<summary>Optional Makefile exercises and their output paths</summary>

Use a separate checkout for these longer runs. The Makefile reuses `labs/build`. Choose only your installed profile.

| Profile | Run one command |
| --- | --- |
| `--digital` | `make -C labs rtl` (20 ns) |
| `--analog` | `make -C labs inverter` |
| `--physical` | `make -C labs gcd` |
| `--openlane` | `make -C labs sky130` |

The Makefile’s last successful SKY130 result is at `labs/build/sky130-final/gds/counter.gds` with `labs/build/sky130-final/metrics.json`. For the predictive counter extension use `make -C labs asap7` and `make -C labs asap7-drc`.

</details>

## Recovery and verification

See the [validation report](VALIDATION.md) for the test environment, measured results and known limitations.

- Re-run the same command after a download or build failure. The installer checks each component’s revision and required files before reuse. If a required OSS CAD Suite executable is missing, empty or no longer executable, the installer rebuilds the suite. A failed build leaves the previous component link in place. Unpublished build directories can remain under `releases/`. Never remove a release targeted by an active symlink.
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
