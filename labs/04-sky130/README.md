# SKY130 counter to GDSII

[Printable user manual](../../manuals/04-sky130.pdf) · [All labs](../README.md)

[RTL](../../examples/counter/counter.v) · [OpenLane configuration](../../examples/counter/config.json) · [Timing constraints](../../examples/counter/counter.sdc) · [Metric checks](check.py) · [Pin map](pin-map.csv)

## Define the SKY130 block interface

Implement the included eight-bit synchronous counter with SKY130A high-density standard cells. The handoff consists of a GDS layout, a LEF abstract, the routed logic, extracted parasitics, constraints and verification evidence.

### Prepare a regular user account

```bash
bash sc-eda.sh --openlane
source "$HOME/.local/share/silicon-craft-eda/activate"
podman info
bash sc-eda.sh --openlane --verify
/usr/bin/python3 tests/test_eda.py
```

OpenLane 2.3.10 runs in rootless Podman. Check user namespaces and subordinate user and group IDs if Podman cannot start. No earlier lab is required. The project directory is writable inside the container. The installed process kit is mounted read-only and runtime networking is disabled.

### Review the design files

| File under examples/counter | Role |
| --- | --- |
| counter.v | Eight register bits and the synchronous reset logic |
| counter_tb.sv | Functional checks for RTL and post-route simulation |
| config.json | Top name, RTL file, 20 ns clock and 25% core target |
| counter.sdc | Explicit implementation and final timing constraints |

Both implementation and final static timing use the same SDC. The reset port is synchronous. Only the positive clock edge advances the state. Time is in ns and the output load is 0.010 pF, a 10 fF on-chip load.

> A 10 fF core load does not model a package, board or pad driver. Recalculate the interface timing when the top-level environment is known.

## Build the physical design

### Run the complete flow

```bash
SC_JOBS=1 make -C labs sky130
final=labs/build/sky130-final
ls -l "$final/gds/counter.gds" "$final/lef/counter.lef"
```

The target copies the RTL, configuration and SDC into a fresh directory under labs/build. OpenLane’s Classic flow proceeds through synthesis, placement, routing, extraction and checks. The sky130-final link is updated only after the metric checks and routed simulation succeed.

| Step | Inspect | Decision |
| --- | --- | --- |
| Synthesis | Sequential cells | Confirm eight stored bits |
| Floorplan | Core and I/O positions | Check margins and accessible pins |
| Power grid | VPWR and VGND shapes | Verify intended core supplies |
| Placement and CTS | Legality and clock paths | Inspect timing before routing |
| Routing | Final DRC and antenna counts | Resolve remaining violations |
| Extraction | SPEF and STA | Check setup and hold across corners |
| GDS and LVS | Stream and extracted circuits | Check geometry and connectivity |

### Recover a failed run

Inspect the newest sky130.* directory under labs/build. Find the first failing stage in its runs directory. Keep the stage log and the exact input files. An older sky130-final link can still refer to the last successful build. Check its destination with readlink -f.

> If changing the clock period, update the testbench period and revisit the I/O budgets. Do not declare a synchronous reset path false just to remove a timing failure.

## Verify the SKY130 handoff

The checker reads `labs/build/sky130-final/metrics.json`. Compare `route__drc_errors`, `magic__drc_error__count`, `klayout__drc_error__count` and `design__lvs_error__count` against zero.

### Read the final metrics

```bash
final=labs/build/sky130-final
/usr/bin/python3 labs/04-sky130/check.py "$final"
klayout "$final/gds/counter.gds"
```

The reference run completed 78 OpenLane stages. It reported zero final routing, Magic DRC, KLayout DRC, LVS, antenna net and antenna pin violations. Static timing across nine process and parasitic combinations gave worst setup slack of +16.379 ns and worst hold slack of +0.274 ns. Both total negative slacks were zero.

The final functional netlist passed the rollover and reset test with the SKY130 library models. No SDF timing simulation was performed. The layout reader found one top named counter and 19 cell definitions.

> Review intermediate routing warnings, unsupported LEF58 enclosure syntax, the unset long-wire threshold and missing voltage source locations. These checks do not establish package-level IR drop or fabrication readiness.

## Connect a future chip wrapper

The pin map describes this routed block. Positions are port centers from the DEF file in micrometres, measured from the lower-left origin. They are neither pad centers nor package ball numbers. The core uses a 1.8 V nominal digital supply.

| Port | Direction | Layer | X (µm) | Y (µm) | Function |
| --- | --- | --- | --- | --- | --- |
| clk | input | met3 | 2.000 | 34.340 | 50 MHz rising edge |
| rst | input | met3 | 2.000 | 27.540 | active high synchronous reset |
| count[0] | output | met2 | 16.330 | 2.000 | least significant bit |
| count[1] | output | met2 | 19.550 | 2.000 | bit 1 |
| count[2] | output | met3 | 45.460 | 17.340 | bit 2 |
| count[3] | output | met3 | 45.460 | 20.740 | bit 3 |
| count[4] | output | met3 | 45.460 | 34.340 | bit 4 |
| count[5] | output | met3 | 45.460 | 37.740 | bit 5 |
| count[6] | output | met2 | 25.990 | 56.180 | bit 6 |
| count[7] | output | met3 | 2.000 | 30.940 | most significant bit |
| VPWR | inout | met4 | 21.840 | 28.560 | nominal 1.8 V core |
| VGND | inout | met4 | 25.140 | 28.560 | core ground |

### Determine who owns the pad ring

If the shuttle supplies a harness, use its approved interface and power hooks. Reuse the harness pads. If building a standalone die, obtain the approved I/O library, die outline, voltage domains and package bond diagram before choosing cells. Assign clock and reset as inputs, then map each count bit in order.

Match the current LEF and DEF to labs/04-sky130/pin-map.csv before connecting the wrapper. Regenerate the coordinates after any placement change. The two met4 supply shapes require connection to a verified power grid.

> There is no selected shuttle or package. No bond pads, package numbers, level shifters, ESD cells, corner cells or seal ring have been assigned.

## Review before tapeout

### Prepare a controlled handoff

| Artifact | Review question |
| --- | --- |
| GDS and LEF | Do the top name, size, pin shapes and obstruction layers agree? |
| DEF and netlist | Are the routed design and logical top from the same run? |
| SDC, SPEF and SDF | Do units, corners, pin delays and extraction settings agree? |
| Reports | Are violations resolved, documented and independently reviewed? |
| Test evidence | Do RTL and routed models satisfy reset, wrap and counting? |

### Close the chip-level requirements

Obtain the actual provider checklist and approved process revision. Confirm I/O voltage, supply domains, pad drive and slew limits, ESD paths, power-pad count, orientation, bond clearances and package return paths. Resolve reset synchronization and test access at the chip boundary.

Rebuild the complete top level. Verify power continuity, latch-up, antenna, density and fill. Repeat extraction, setup and hold analysis with real external loads. Perform power integrity and electromigration checks using the actual supply locations and activity assumptions.

Use the provider’s required DRC, LVS and electrical rule decks, plus harness or shuttle prechecks. Review the GDS layer map, top cell and file checksums. Record exceptions only through the provider’s approval process.

### Decide whether to submit

The current result is suitable for a classroom block integration exercise. Fabrication remains on hold until the top-level requirements and provider review are complete. No submission or manufacturing authorization is part of this lab.

> Reference the SKY130 foundry I/O library and your selected provider’s current rule deck. Never substitute an ASAP7 research layout for a foundry process.

[SKY130 foundry I/O cells](https://skywater-pdk.readthedocs.io/en/main/contents/libraries/sky130_fd_io/README.html) · [SKY130 documentation](https://skywater-pdk.readthedocs.io/en/main/)
