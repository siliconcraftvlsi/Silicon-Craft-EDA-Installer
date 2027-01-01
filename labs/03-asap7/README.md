# Compare two digital layouts

[Printable user manual](../../manuals/03-asap7.pdf) · [All labs](../README.md)

[ASAP7 configuration](config.mk) · [Constraints](counter.sdc) · [GDS reader](../inspect_gds.py)

## Compare two GCD reference designs

![GCD controller, multiplexers, registers, subtractor and comparators.](../../docs/first-lab/gcd-block.svg)

![The shared RTL enters separate SKY130HD and ASAP7 flows. Each produces its own GDS file.](../../docs/first-lab/gcd-flow.svg)

This exercise uses the same greatest-common-divisor RTL on SKY130HD and ASAP7. Each platform has its own constraints and physical library. The later sections extend the exercise with the counter.

### Locate the upstream design

```bash
bash sc-eda.sh --physical
source "$HOME/.local/share/silicon-craft-eda/activate"
cd "$ORFS_ROOT/flow/designs"
head -30 src/gcd/gcd.v
cat sky130hd/gcd/constraint.sdc
cat asap7/gcd/constraint.sdc
cd -
```

The installer fetches these source files with ORFS. Read the request and response handshakes. Identify each clock definition, the unit used by its library and the timing budget for external signals.

### Simulate the GCD before you build it

The layout makes sense only if you know what the circuit does. This run needs Icarus Verilog from `--digital` and the GCD source from `--physical`.

```bash
work=$(mktemp -d)
iverilog -g2012 -s gcd_tb -o "$work/sim" \
  "$ORFS_ROOT/flow/designs/src/gcd/gcd.v" labs/03-asap7/gcd_tb.sv
(cd "$work" && vvp ./sim +trace)
echo "gtkwave $work/gcd.vcd"
```

Expect five results, then PASS. Icarus can print “sorry” messages about constant selects. They do not stop the run.

![GCD of 12 and 8. A transfer happens at a rising edge where valid and ready are both high.](../../docs/first-lab/gcd-wave.svg)

| Clock edge (ns) | A | B | What the controller did |
| --- | --- | --- | --- |
| 35 | 12 | 8 | Accepted the request |
| 45 | 4 | 8 | A ≥ B, so it subtracted |
| 55 | 8 | 4 | A < B, so it swapped |
| 65 | 4 | 4 | Subtracted |
| 75 | 0 | 4 | Subtracted |
| 85 | 4 | 0 | Swapped |
| 95 | 4 | 0 | B = 0, so it moved to DONE |

The number of clocks depends on the data. gcd(12, 8) needs 6 and gcd(270, 192) needs 16.

**Program:** [gcd_tb.sv](gcd_tb.sv)

| Line | What it does |
| --- | --- |
| 4 to 9 | Declares the signals of the request and response handshakes |
| 15 to 24 | Calculates the expected answer in software |
| 26 to 41 | Drives A and B, then checks request acceptance at a rising edge. Stops on an unknown ready signal or a timeout |
| 42 to 47 | Counts cycles until the response. Stops on an unknown valid signal or a timeout |
| 48 to 55 | Accepts the response and compares the transferred data with the software model |
| 65 to 69 | Runs five cases, including A smaller than B and B equal to 0 |

### Run and inspect both layouts

```bash
make -C labs gcd
r=labs/build/gcd/results
klayout "$r/sky130hd/gcd/base/6_final.gds" \
  "$r/asap7/gcd/base/6_final.gds"
```

| Platform | Top cell | Bounding box | Cell definitions |
| --- | --- | --- | --- |
| SKY130HD | gcd | 80.040 × 81.600 µm | 73 |
| ASAP7 | gcd | 8.694 × 8.640 µm | 52 |

![Both GCD layouts. The small square shows ASAP7 at the same scale as SKY130HD.](../../docs/first-lab/layouts/gcd-layouts.png)

**Calculate.** 80.040 × 81.600 = 6531 µm². 8.694 × 8.640 = 75.1 µm². The SKY130HD block covers about 87 times the area for the same function.

In the Cells panel, expand each layout and check that the top is gcd. The Makefile also verifies both GDS files using KLayout in batch mode. These figures count definitions in the layout database. They are different from the number of placed instances.

> Submit the clock constraints and final routing results for both runs. Explain why the bounding box alone cannot establish which process is faster.

### Compare the two builds

The layouts show only the size. The reports of both builds hold much more.

```bash
python3 labs/03-asap7/compare.py
```

![The same GCD circuit on two platforms. Each bar is the SKY130HD value divided by the ASAP7 value, on a logarithmic scale.](../../docs/first-lab/analysis/gcd-ratio.svg)

| Quantity | SKY130HD | ASAP7 | Your ratio |
| --- | --- | --- | --- |
| Flip-flops | 35 | 35 |  |
| Logic gates | 225 | 233 |  |
| Core use | 73.6% | 90.5% |  |
| Wire length | 7472 µm | 1002 µm |  |
| Clock target | 1100 ps | 310 ps |  |
| Setup slack | −1341 ps | −34.6 ps |  |
| Fastest clock | 410 MHz | 2902 MHz |  |
| Power at the target | 4.85 mW | 0.608 mW |  |
| Energy per cycle | 5.34 pJ | 0.189 pJ |  |

**Read it.** Start with the flip-flops. Both builds have 35, because the RTL decides the number of stored bits. Gate counts are close. Everything physical changes. Wire length shrinks about 7 times and area about 87 times. Area has two dimensions, so 7.5² = 56 explains most of it. The higher core use explains part of the rest.

**Calculate.** Energy per cycle is power × period. For SKY130HD, 4.85 mW × 1.1 ns = 5.3 pJ. Switching energy follows CV². The supplies are 1.8 and 0.77 V, so V² alone gives a factor of 5.5. Smaller capacitance must supply the other factor of about 5.

**Check the slack.** Both values are negative. Neither build reaches its own clock target. The targets in these reference designs are deliberately hard. Routing finished with no errors, but a layout without routing errors can still be too slow.

> This comparison is not exact. The flow uses typical SKY130 libraries but fast ASAP7 libraries at 0.77 V. That choice favours ASAP7. ASAP7 is also a predictive kit, not a process you can buy.

### Compare one cell

The block shrinks because its cells shrink. These are the inverters of drive strength 1 from the two libraries.

![The SKY130 and ASAP7 inverters. SKY130 cells are 2.72 µm tall and ASAP7 cells 0.27 µm.](../../docs/first-lab/layouts/inverter-cells.svg)

**Read it.** Both cells use the same plan: PMOS above, NMOS below, a shared gate and a supply rail at each edge. The ASAP7 cell also has a dummy gate on each side, because very small processes need evenly spaced gates.

## Map the counter to ASAP7

![Register-transfer diagram. An adder, a reset multiplexer and an eight-bit register form the counter.](../../docs/first-lab/counter-block.svg)

For this extension, the physical design goal is a routed counter with the behavior from Lab 01, a 20 ns clock and ten signal pins. Use the predictive 7 nm platform to study the flow. The kit does not provide a commercial fabrication process or qualified pad library.

### Prepare the flow

```bash
source "$HOME/.local/share/silicon-craft-eda/activate"
bash sc-eda.sh --physical --verify
make -C labs rtl synth
```

Check both LIBRARY_PASS messages. The installer provides a pinned OpenROAD Flow Scripts checkout, tool executables and a Python environment that includes KLayout. No OpenLane container is needed for this lab.

### Read the timing contract

| Setting | ASAP7 value | Reason |
| --- | --- | --- |
| Clock period | 20,000 ps | The Liberty library uses picoseconds |
| Input delay on rst | 500 to 2,000 ps | Reset is timed as synchronous data |
| Output delays | −5 to 2,000 ps | Hold and setup budgets at the block pins |
| Output load | 1 fF | Example on-chip receiver |
| Die and core | 10.8 and 8.64 µm sides | Explicit square floorplan and margins |

Read labs/03-asap7/config.mk and counter.sdc. The build uses regular-threshold cells. The reference timing run used the platform’s best-case fast library. This is a single-corner exercise.

> A clock period of 20 in this platform would request 20 ps. Check the library time unit before carrying a constraint across process nodes.

### Read the two input files

**Program:** [config.mk](config.mk)

| Line | What it does |
| --- | --- |
| 2 to 4 | Selects the platform and names the design |
| 5 to 7 | Finds the RTL and the constraints from any working folder |
| 8, 9 | Sets the outline and the cell area as left, bottom, right, top in µm |
| 10 | Asks the placer to fill about 35% of each region |

**Program:** [counter.sdc](counter.sdc)

| Line | What it does |
| --- | --- |
| 3 | Defines a clock of 20,000 ps |
| 4, 5 | Reserves margin for clock variation in setup and hold checks |
| 7, 8 | States when rst arrives after the clock edge |
| 10, 11 | States how much time the next block needs |
| 12 | Puts 1 fF on each output |

An SDC file does not change the logic. It tells the tools what the block must achieve and what surrounds it.

## Follow placement and routing

### Run from the project root

```bash
SC_JOBS=1 make -C labs asap7
base=labs/build/orfs
chip=asap7/counter/base
ls "$base/results/$chip"/6_final.*
```

The Makefile passes the absolute design configuration to ORFS. It directs results into the project and uses the tool versions selected by the installer. Use paths without spaces. Start with a fresh build directory after changing constraints or library settings.

| Stage | What the tool does | Evidence to inspect |
| --- | --- | --- |
| Synthesis | Maps RTL to library cells | Mapped netlist and register count |
| Floorplan | Creates rows and power grid | Core margins and pin placement |
| Placement | Places and legalizes cells | Overlap and density reports |
| Clock tree | Buffers the clock network | Clock arrivals and skew |
| Routing | Connects nets and vias | Final detailed-route violations |
| Extraction | Computes wire parasitics | SPEF and timing reports |
| Stream out | Combines cell geometry | 6_final.gds |

### Find the longest path

Static timing analysis adds the delay of every cell and wire between two registers. This program reads the routed netlist and its parasitics.

```bash
python3 labs/timing.py asap7 labs/build/orfs/results/asap7/counter/base
```

![The longest register-to-register path of the ASAP7 counter, in the order of the signal.](../../docs/first-lab/analysis/path-asap7.svg)

| Corner | Shortest period | Fastest clock | Hold slack | Your run |
| --- | --- | --- | --- | --- |
| TT, 0.70 V | 324 ps | 3090 MHz | 60.9 ps |  |
| SS, 0.63 V | 440 ps | 2275 MHz | 96.3 ps |  |
| FF, 0.77 V | 274 ps | 3651 MHz | 42.0 ps |  |

**Read it.** The path starts at bit 0 and ends at bit 4. The flip-flop itself takes about a quarter of the time. At the 20 ns target almost the whole period is unused.

**Why does the flow report only 454 MHz?** Its shortest period, 2204 ps, includes the 2000 ps reserved for the output pins. That limit comes from your constraint, not from the logic. Always ask which path sets a reported speed.

Setup is hardest at SS and hold is hardest at FF. Slow cells use up the period. Fast cells let new data arrive too early. The flow report uses the FF library, so its hold slack of 39.8 ps is close to the FF row.

### Test the routed logic

The target simulates 6_final.v with the supplied RVT functional models. Expect the same reset and rollover checks as the RTL run. The simulator may report unsupported ifnone paths in the model files. This is a functional simulation without SDF back-annotation. Use static timing reports to evaluate delays.

> For a failure, inspect the first error under logs/asap7/counter/base. Preserve that report before rerunning. Avoid comparing outputs from different runs.

## Audit the routed geometry

![Selected routing layers of the ASAP7 counter, 10.800 × 10.800 µm. This predictive layout has seven open KLayout markers.](../../docs/first-lab/asap7-counter.png)

### Inspect both types of evidence

```bash
make -C labs asap7-drc
r=labs/build/orfs/reports/asap7/counter/base
cat "$r/6_drc_count.rpt"
klayout labs/build/orfs/results/asap7/counter/base/6_final.gds
```

Open the marker database 6_drc.lyrdb in KLayout’s marker browser. The router finished with zero DRC errors. The independent KLayout deck reported seven markers. Two LIG.S.4-5 and two V1.S.4 items were in DFF cell contexts. One V2.M3.AUX.2 and two V4.M5.AUX.2 items were in via cell contexts.

![Two of the flagged rules inside the ASAP7 flip-flop cell.](../../docs/first-lab/layouts/asap7-markers.svg)

**Read it.** KLayout reports a marker once for a cell, not once for each copy. The counter has eight flip-flops and the same spot repeats in each. Two markers of each kind appear because the cell is used both upright and mirrored. The remaining three lie in via cells.

The reference post-route report showed about 17,796 ps setup slack and 39.81 ps hold slack. The layout contains 35 cell definitions. A completed GDS file and positive slack do not resolve the seven markers.

> Keep these findings open. No waiver was applied. No foundry sign-off or independent ASAP7 LVS result is claimed.

## Practice and review

### Common mistakes

| What you see | Likely cause | What to do |
| --- | --- | --- |
| Timing fails by a huge amount | The period is in ns but the library uses ps | Check the unit in the Liberty file |
| The result does not change | Old results were reused | Start with a fresh build folder |
| KLayout shows only outlines | The cell hierarchy is collapsed | Show all levels |
| Request or response timeout | Ready or valid stayed low for 100,000 cycles | Check the handshake in GTKWave |

### Analysis questions

1. The GCD has the same flip-flop count on both platforms. Why?
2. Which two numbers prove that the SKY130HD build misses its clock target?
3. Your report says 454 MHz but the register paths allow 3090 MHz. What do you change first: the logic or the constraint?

**Answers.** 1. The RTL fixes the number of stored bits. 2. The target period of 1100 ps and the slack of −1341 ps. 3. Check the constraint. The output delay uses 2000 ps.

### Viva questions

1. Why do two layouts of the same RTL have different cells?
2. What does a positive hold slack mean?
3. Why does a faster clock make setup harder but leave hold unchanged?
4. Why does gcd(270, 192) take more clocks than gcd(12, 8)?
5. The router reports zero errors and KLayout reports seven. Which one is right?
6. Why is ASAP7 called predictive?

### Answers

1. Synthesis maps the logic to the cells that each library offers.
2. New data arrives late enough that the flip-flop still captures the old value safely.
3. A shorter period leaves less time for setup. Hold compares two paths from the same edge, so the period does not enter.
4. The method subtracts or swaps once per clock. That pair needs more steps.
5. Both can be right. They use different rule sets, so the seven markers stay open until someone explains them.
6. It models a plausible 7 nm process for research. No factory makes it.

### Lab record

| Check | My result | Reference |
| --- | --- | --- |
| Clocks for gcd(12, 8) |  | 6 |
| SKY130HD GCD outline |  | 80.040 × 81.600 µm |
| ASAP7 GCD outline |  | 8.694 × 8.640 µm |
| ASAP7 counter hold slack |  | 39.81 ps |
| Open KLayout markers |  | 7 |

[ASAP7 upstream kit](https://github.com/The-OpenROAD-Project/asap7) · [OpenROAD Flow Scripts](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts)
