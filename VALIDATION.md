# Silicon Craft VLSI · Installer 3.0 validation

**Silicic Innova Technologies Pvt Ltd, Chennai**

**Dr. K. Swaminathan**

The native tests ran as an unprivileged student in a disposable Ubuntu 24.04.5 LTS x86-64 container. The OpenLane image ran separately under rootless Podman. No EDA packages were installed into the host operating system.

## Reproduction

```bash
bash tests/cli.sh
bash install.sh --all --deps-only
bash install.sh --native --no-apt
source "$HOME/.local/share/silicon-craft-eda/env.sh"
bash install.sh --verify
```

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
