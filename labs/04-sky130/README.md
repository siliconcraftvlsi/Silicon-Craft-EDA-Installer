# SKY130 counter to GDSII

[Printable user manual](../../manuals/04-sky130.pdf) · [All labs](../README.md)

[RTL](../../examples/counter/counter.v) · [OpenLane configuration](../../examples/counter/config.json) · [Timing constraints](../../examples/counter/counter.sdc) · [Metric checks](check.py) · [Pin map](pin-map.csv)

## Define the SKY130 block interface

![Register-transfer diagram. An adder, a reset multiplexer and an eight-bit register form the counter.](../../docs/first-lab/counter-block.svg)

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

### Read the input files

**Program:** [config.json](../../examples/counter/config.json)

| Line | What it does |
| --- | --- |
| 2 to 5 | Names the top module and finds the RTL beside this file |
| 6, 7 | Names the clock port and sets a 20 ns period |
| 8 | Fills about 25% of the core with cells, which leaves room for routing |
| 9, 10 | Uses one constraint file for layout and for final timing |

**Program:** [counter.sdc](../../examples/counter/counter.sdc)

| Line | What it does |
| --- | --- |
| 2 | Creates the clock with the period from config.json |
| 3, 4 | Reserves 0.10 ns for setup and 0.025 ns for hold |
| 7, 8 | States that rst arrives 0.5 to 2 ns after the clock edge |
| 10, 11 | Reserves 2 ns for the circuit after the outputs |
| 12 | Puts 0.010 pF, or 10 fF, on each output |

![Setup budget from counter.sdc. The colours show who may use each part of the 20 ns period.](../../docs/first-lab/timing-budget.svg)

**Calculate.** Setup slack = time available − time used. For an input path the block has 20 − 2 − 0.1 = 17.9 ns. The reference worst slack is 16.379 ns. Most of the period is unused, so this block could run faster than 50 MHz. Change the constraint and rebuild to learn how much faster.

## Build the physical design

![OpenLane flow from three input files through routing and GDS to DRC, LVS and metrics.json.](../../docs/first-lab/asic-flow.svg)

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

![Selected routing layers of the SKY130A counter, 47.460 × 58.180 µm, without pads.](../../docs/first-lab/counter-gds.png)

![The same block layer by layer. In KLayout, hide layers to get these views.](../../docs/first-lab/layouts/counter-layers.svg)

| View | Layers in KLayout | What to look for |
| --- | --- | --- |
| Cells | 236/0 | Eight flip-flops and three clock buffers |
| Local wires, metal 1 | 67/20, 68/20 | Short wires inside cells, and the supply rails of each row |
| Metal 2 and metal 3 | 69/20, 70/20 | Metal 2 runs vertically to other rows. Metal 3 runs sideways to the pins |
| Metal 4 | 71/20 | One strap for VPWR and one for VGND. They feed every row |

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

### Read the checking program

**Program:** [check.py](check.py)

| Line | What it does |
| --- | --- |
| 7, 8 | Opens the final folder and reads metrics.json |
| 9 to 11 | Stops if a layout file is missing or empty |
| 12 to 16 | Stops if a metric is missing. Missing evidence is a failure |
| 17 to 23 | Requires nonnegative integer counts and finite timing numbers. Rejects booleans and quoted values |
| 24 to 27 | Requires nonnegative worst slack, zero total negative slack and zero errors or violations |

## Analyze timing and power

The checker tells you that timing passes. This analysis tells you why, and by how much.

```bash
python3 labs/timing.py sky130 labs/build/sky130-final
```

It needs `sta` from `--timing` or `openroad` from `--physical`. It reads the routed netlist, the wire parasitics and the constraints.

### Follow the longest path

![The longest register-to-register path at the typical corner, in the order of the signal.](../../docs/first-lab/analysis/path-sky130.svg)

**Read it.** The clock takes 225 ps to reach the flip-flop of count[0]. The flip-flop needs 398 ps to change its output. Two four-input AND gates check that all lower bits are 1. Two small gates then decide the next value of count[7]. You traced these last two gates, `_23_` and `_24_`, in the layout of bit 7.

**Calculate.** Build the shortest period from the report.

| Step | Time (ps) | Your run |
| --- | --- | --- |
| Data arrives at D | 1379 |  |
| Clock arrives at the capturing flip-flop | −225 |  |
| Clock uncertainty | +100 |  |
| Setup time of the flip-flop | +107 |  |
| Shortest period | 1361 |  |

The clock delay appears in the launch and in the capture, so it almost cancels. The 20 ns target leaves 18,639 ps unused on this path.

### Compare the corners

| Corner | Shortest period | Fastest clock | Worst setup slack | Hold slack |
| --- | --- | --- | --- | --- |
| Typical, 25 °C, 1.80 V | 1361 ps | 735 MHz | 17,102 ps | 457 ps |
| Slow, 100 °C, 1.60 V | 2688 ps | 372 MHz | 16,386 ps | 635 ps |
| Fast, −40 °C, 1.95 V | 888 ps | 1126 MHz | 17,377 ps | 276 ps |

**Read it.** A chip must work at every corner, so the slow corner sets the clock. The worst setup slack belongs to a pin path, because 2 ns is reserved for each pin. Those slacks agree with `metrics.json`.

These periods describe paths inside the block. They are estimates from this one layout, which was built for 50 MHz. A build with a shorter target would choose larger cells.

### See where the power goes

![Power at the typical corner for four clock rates.](../../docs/first-lab/analysis/power.svg)

| Group at 50 MHz | Power | Share | Your run |
| --- | --- | --- | --- |
| Clock tree | 32.5 µW | 64% |  |
| Flip-flops | 17.0 µW | 33% |  |
| Logic | 1.5 µW | 3% |  |
| Leakage, included above | 0.0003 µW | Below 0.01% |  |

**Read it.** Power doubles when the clock rate doubles, because nearly all of it is switching power. The logic uses very little. Lab 01 explains this: the high bits rarely change, but the clock never stops.

OpenLane reports 59.3 µW in `metrics.json`. That value belongs to the fast corner at 1.95 V. Check the voltage before you compare two power numbers. The tool assumes an average activity for the logic, so treat these values as estimates.

> Predict first: if the clock stopped whenever the counter was idle, which bar would shrink most? This method is called clock gating.

## Compare layout versus schematic

In Lab 02 the schematic had two transistors. Here the reference is the routed Verilog netlist, and the devices are library cells. The question is the same: does the layout contain exactly this circuit?

![Bit 7 of the counter in the netlist and in the layout. Each colour is one net, traced through the metal layers.](../../docs/first-lab/layouts/lvs-counter.svg)

**Read it.** Follow `net9` from Q of the flip-flop `_38_`. In the netlist it drives three inputs. In the layout the same wire reaches A of `output9`, A1 of `_23_` and A1 of `_24_`. Wires of two colours may cross because they use different metal layers.

Net `_11_` is high when all lower bits are 1. Cells `_23_` and `_24_` then invert bit 7. When `rst` is high they force D to 0.

### Run LVS yourself

OpenLane already ran LVS inside the flow. This program repeats it in two visible steps. It needs Magic and Netgen from `--analog`.

```bash
final=labs/build/sky130-final
python3 labs/04-sky130/lvs.py "$final"
```

| Item | Layout | Netlist | Your run |
| --- | --- | --- | --- |
| Devices | 44 | 44 |  |
| Nets | 43 | 43 |  |
| Result | PASS |  |  |

The counts cover cells, not transistors. Netgen merges identical fill and decoupling cells before it counts them.

These are the main commands that [lvs.py](lvs.py) gives to the two tools. File paths are shortened.

```text
Magic    gds read counter.gds          Read the finished layout
         extract all                   Find devices and connections
         ext2spice lvs                 Choose the LVS netlist format
         ext2spice -o layout.spice     Write the layout netlist

Netgen   readnet spice layout.spice    Circuit 1, the layout
         readnet verilog netlist.v     Circuit 2, the routed netlist
         lvs ... sky130A_setup.tcl     Compare with the SKY130 rules
```

The program stops with `FAIL` on any mismatch, including a wrong size. It prints `UNVERIFIED` if a tool gives no result.

### Swap two wires

Exchange the D inputs of two flip-flops in a copy of the netlist. Then run LVS again.

```bash
sed 's/\.D(_00_)/.D(_T_)/; s/\.D(_01_)/.D(_00_)/; s/\.D(_T_)/.D(_01_)/' \
  "$final/pnl/counter.pnl.v" > /tmp/swapped.pnl.v
python3 labs/04-sky130/lvs.py "$final" --netlist /tmp/swapped.pnl.v
```

Expect `FAIL: LVS mismatch`. The counts are still 44 and 43. Equal counts alone never prove a match, because the connections must agree too.

> This check treats each library cell as a finished block. It does not compare the transistors inside the cells.

## Connect a future chip wrapper

![Placement and edge pins of the block. Clock, reset and Q7 are on the left. Q0 and Q1 are at the bottom, Q6 at the top, Q2 to Q5 on the right.](../../docs/first-lab/placement.svg)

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

## Practice and review

### Explore the flow

Change one setting at a time in a copy of `examples/counter` and keep both results.

| Change | Predict | Compare |
| --- | --- | --- |
| Clock period 20 to 5 ns | Setup slack falls | Worst setup and hold slack |
| Core use 25 to 50% | The block shrinks | Outline and routing errors |
| Load 0.010 to 0.050 pF | Output paths slow down | Output cells and slack |

### Common mistakes

| What you see | Likely cause | What to do |
| --- | --- | --- |
| Podman refuses to start | No subordinate user IDs | Run `podman info` as a normal user |
| Old numbers appear | The link still points to an earlier run | Check it with `readlink -f` |
| A metric is missing | A stage failed before it reported | Read the log of that stage |

### Viva questions

1. What does LVS find that DRC cannot?
2. Why does the clock need its own buffers?
3. Why does the flow check setup at slow corners and hold at fast corners?
4. What is the difference between GDS and LEF?
5. Why does the layout contain cells without logic?
6. All checks pass. Why is the block still not ready to manufacture?
7. Which group uses most of the power, and why?
8. Why does the slow corner set the clock rate?

### Answers

1. Wrong connections. Shapes can follow every spacing rule and still join the wrong nets.
2. One weak driver cannot reach all flip-flops at nearly the same time. Buffers share the load and control skew.
3. Slow cells use up the period, which hurts setup. Fast cells let new data arrive too early, which hurts hold.
4. GDS holds every shape. LEF gives only the outline, pins and blocked areas that a larger layout needs.
5. Tap cells tie the wells to the supplies. Fill cells keep rows continuous.
6. It has no pads, ESD protection or package, and no foundry has reviewed it.
7. The clock tree. It changes twice in every cycle and drives all the flip-flops.
8. Every manufactured chip must work, including one with slow transistors, low supply and high temperature.

### Lab record

| Check | My run | Reference |
| --- | --- | --- |
| Outline |  | 47.460 × 58.180 µm |
| Worst setup slack |  | +16.379 ns |
| Worst hold slack |  | +0.274 ns |
| Routing, Magic and KLayout DRC |  | 0, 0, 0 |
| LVS errors |  | 0 |
| Shortest period, typical and slow |  | 1361, 2688 ps |
| Power at 50 MHz, typical |  | 51.0 µW |

[SKY130 foundry I/O cells](https://skywater-pdk.readthedocs.io/en/main/contents/libraries/sky130_fd_io/README.html) · [SKY130 documentation](https://skywater-pdk.readthedocs.io/en/main/)
