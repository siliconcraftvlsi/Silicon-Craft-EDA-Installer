# Silicon Craft VLSI · Installer validation

**Dr. K. Swaminathan** · Silicic Innova Technologies Pvt Ltd, Chennai

## Lab results

The 3.2.0 labs use the same synchronous 8-bit counter RTL at a 20 ns target on SKY130A and ASAP7. The independent GCD reference designs use their own constraints. Commands below assume an activated installation. The generated file paths are relative to the checkout.

| Lab | Evidence from the run |
| --- | --- |
| [01](labs/01-counter/README.md) | At 50 MHz the count wrapped at 5130 ns. Reset rose at 5160 ns and cleared the count at 5170 ns. The deliberate asynchronous fault was caught at 5162 ns. Verilator lint and Yosys synthesis passed. |
| [02](labs/02-inverter/README.md) | Ngspice 42, typical SKY130A models, 1.8 V, 27 °C. Two sweeps of 181 samples each produced crossings of 0.869827 V and 0.905816 V, a 35.99 mV increase. |
| [03](labs/03-asap7/README.md) | KLayout read both GCD streams and verified one nonempty top named `gcd` in each. SKY130HD measured 80.040 × 81.600 µm with 73 cell definitions. ASAP7 measured 8.694 × 8.640 µm with 52. |
| [04](labs/04-sky130/README.md) | OpenLane 2.3.10 completed the Classic flow with explicit SDC files. Magic DRC, KLayout DRC, routing errors, antenna violations and LVS errors were all zero. Both setup and hold TNS were zero. |

### Two counter layouts

| Check | SKY130A HD | ASAP7 RVT |
| --- | ---: | ---: |
| Top read back with KLayout | counter | counter |
| GDS dimensions (µm) | 47.460 × 58.180 | 10.800 × 10.800 |
| GDS bytes | 184,330 | 252,728 |
| Final router DRC errors | 0 | 0 |
| Independent KLayout markers | 0 | **7 open** |
| LVS errors | 0 | No LVS result |
| Worst setup slack | +16.379 ns | +17,796 ps |
| Worst hold slack | +0.274 ns | +39.81 ps |
| Routed functional simulation | Passed | Passed |

SKY130 timing covers nine combinations of three process corners and three extraction corners. ASAP7 timing here is single-corner, using fast cells at 0.77 V and 25 °C. Loads and timing budgets differ. These data do not establish relative process performance. Both simulations used functional library models without SDF back-annotation. Icarus reported unsupported edge-sensitive `ifnone` paths in the ASAP7 models.

The ASAP7 KLayout report contains two LIG.S.4-5 and two V1.S.4 entries in flip-flop contexts, one V2.M3.AUX.2 and two V4.M5.AUX.2 entries in via contexts. Keep the report and investigate each item. No exclusions or waivers were added. SKY130 warnings included interim routing, an unsupported LEF58 enclosure syntax, no long-wire limit and no voltage-source coordinates. No package-level IR result is claimed.

Both outputs are teaching blocks. No pad ring, provider precheck or fabrication approval is included. Review the [SKY130 integration checklist](labs/04-sky130/README.md#review-before-tapeout) when a target becomes available.

### Reproduce the labs

Run `./tests/test_eda.py` for nine offline tests. Optional tests can skip when their tools or host are unavailable. Run `make -C labs all`, `make -C labs gcd` and `make -C labs asap7-drc` with `--all` active. The reference runs used separate host and isolated Ubuntu environments for these targets. The installed tool profiles were checked independently. A combined full-suite install on a single new machine was not repeated.

New installations report each installed tool by name. The tests check that failed and reused components do not print success. A real fresh SKY130 install printed both variant names, and the repeat run reported reuse.

## Version 3.1.0 checks

The following checks cover the single [sc-eda.sh](sc-eda.sh) installer, version `3.1.0`. The full physical-design results below were measured with v3.0.0.

| Check | Result |
| --- | --- |
| Installer structure | One tracked shell script. Bash parsing and ShellCheck 0.9.0 passed for the installer and the generated activation and launcher code. |
| Offline tests | Seven tests passed with Python 3.12.3 and Icarus Verilog 12.0, including the prefix lock, invalid options and missing dependencies. |
| Profile compatibility | The ten profiles select the same components and packages as v3.0.0. The four former shortcut commands matched the [new combinations](README.md#combine-tool-groups). |
| Package resolution | APT simulated all 103 named packages in a fresh Ubuntu 24.04.5 x86-64 container. The plan added 584 packages, upgraded six and removed none. Counts depend on the starting image and package mirrors. |
| RISC-V installation | The package check identified four missing prerequisites. After provisioning in the container, the unprivileged install, standalone verification and repeat install all passed. GCC 13.2.0 produced an RV32I ELF32 object. |
| Digital and SKY130 verification | A temporary prefix used existing local OSS CAD Suite and SKY130 files. Yosys 0.67+24, Verilator 5.051 development, SymbiYosys 0.67 and Z3 4.15.5 ran. Both SKY130 variants passed the file checks. |
| Fresh PDK installation | `--sky130 --asap7 --no-apt` fetched all five pinned archives and the ORFS commit. Both PDKs passed verification. A second run reused the three installed components. |
| Counter lab | The expected design passed. The testbench caught the deliberate asynchronous reset at 2582 ns. |
| Inverter lab | Ngspice 42 produced 181 samples with SKY130A at the typical corner, 1.8 V and 27 °C. Increasing PMOS width from 2 to 4 µm moved the crossing from 0.869827 V to 0.905816 V. |

The v3.1.0 checks did not repeat the full native build, OpenLane flow or both GDS runs. Use the baseline measurements below as a reference for those flows.

## Reproduction

Run the offline tests from the project root. On `main`, `./tests/test_eda.py` uses Ubuntu’s `/usr/bin/python3` even when a virtual environment is active. To use your active interpreter instead, run `python3 tests/test_eda.py`. The counter test skips when Icarus Verilog is missing. The prefix test requires an ordinary Ubuntu 24.04 x86-64 account.

```bash
/usr/bin/python3 tests/test_eda.py
bash sc-eda.sh --all --dry-run
```

To prepare and check a native installation, use a regular account with sudo access. The first step installs system packages.

```bash
bash sc-eda.sh --native --deps-only
bash sc-eda.sh --native --check-deps
bash sc-eda.sh --native --no-apt
source "$HOME/.local/share/silicon-craft-eda/activate"
bash sc-eda.sh --native --verify
```

## v3.0.0 baseline

The native tests ran as an unprivileged student in a disposable Ubuntu 24.04.5 LTS x86-64 container. The OpenLane image ran separately under rootless Podman. No EDA packages were installed into the host operating system.

The clean Ubuntu APT transaction resolved all 103 named packages. It installed 581 new packages including dependencies and upgraded six in that test image. Counts will vary with existing packages and mirror updates. Components were installed in groups, then the native suite was rerun against the same prefix. The installer reused 12 components and verified them again.

| Check | Result |
| --- | --- |
| Bash parsing, ShellCheck and CLI tests | Passed, including invalid options and non-writing dry runs |
| RTL simulation and synthesis | Icarus produced the expected truth table, Verilator lint succeeded and Yosys generated JSON |
| Analog | SKY130A NMOS DC current had the expected sign and Netgen matched two equivalent resistor netlists |
| Static timing | OpenSTA 3.2.0 and OpenTimer 2.1.0 started successfully |
| RISC-V | GCC 13.2.0 compiled a freestanding RV32I function to an ELF32 object |
| Physical design | OpenROAD read LEF and Liberty for both platforms and the Python dependency check passed |

The tested OSS CAD Suite reported Yosys 0.72+162, Verilator 5.055 development, Icarus 14.0 development, SymbiYosys 0.72 and Z3 4.15.5. Other tools included OpenROAD 26Q4-5229-g4460b8d2ae, Magic 8.3.722, Netgen 1.5.337, Xschem 3.4.8RC, Ngspice 42 and KLayout 0.28.16. ORFS used its own locked KLayout Python package.

## GDS tests

The two `sc-gcd` runs used the pinned OpenROAD Flow Scripts checkout. KLayout reopened both final layouts and confirmed a nonempty top cell named `gcd`. Both runs reported zero final detailed-routing violations.

| ORFS platform | GDS bytes | Bounding box in µm | Cells in layout database |
| --- | ---: | ---: | ---: |
| SKY130HD | 836,966 | 80.04 × 81.60 | 73 |
| ASAP7 | 792,106 | 8.694 × 8.64 | 52 |

These values identify the tested outputs. The platforms use different constraints and libraries, so the table is unsuitable for comparing process performance.

OpenLane 2.3.10 completed the 78-stage Classic flow for an eight-bit SKY130A counter with a 20 ns clock. The image ran without networking and with the PDK mounted read-only. Its final metrics reported zero routing DRC, Magic DRC, KLayout DRC and LVS errors. This example uses fallback timing constraints. The run also warned about interim global routing, unsupported LEF58 enclosure rules, an unset wire-length threshold and absent voltage-source locations. Use the example for tool validation only.

The tests did not cover desktop GUI interaction, WSL2, VirtualBox, fabrication sign-off or a single end-to-end `--all` transaction on a physical machine. PDK data, binaries and generated design outputs are fetched or built locally and are excluded from the installer package.
