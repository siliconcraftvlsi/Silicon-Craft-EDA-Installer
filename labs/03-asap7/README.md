# Compare two digital layouts

[Printable user manual](../../manuals/03-asap7.pdf) · [All labs](../README.md)

[ASAP7 configuration](config.mk) · [Constraints](counter.sdc) · [GDS reader](../inspect_gds.py)

## Compare two GCD reference designs

This exercise uses the same greatest-common-divisor RTL on SKY130HD and ASAP7. Each platform has its own constraints and physical library. Pages 2 to 4 extend the exercise with the counter.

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

In the Cells panel, expand each layout and check that the top is gcd. The Makefile also verifies both GDS files using KLayout in batch mode. These figures count definitions in the layout database. They are different from the number of placed instances.

> Submit the clock constraints and final routing results for both runs. Explain why the bounding box alone cannot establish which process is faster.

## Map the counter to ASAP7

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

### Test the routed logic

The target simulates 6_final.v with the supplied RVT functional models. Expect the same reset and rollover checks as the RTL run. The simulator may report unsupported ifnone paths in the model files. This is a functional simulation without SDF back-annotation. Use static timing reports to evaluate delays.

> For a failure, inspect the first error under logs/asap7/counter/base. Preserve that report before rerunning. Avoid comparing outputs from different runs.

## Audit the routed geometry

### Inspect both types of evidence

```bash
make -C labs asap7-drc
r=labs/build/orfs/reports/asap7/counter/base
cat "$r/6_drc_count.rpt"
klayout labs/build/orfs/results/asap7/counter/base/6_final.gds
```

Open the marker database 6_drc.lyrdb in KLayout’s marker browser. The router finished with zero DRC errors. The independent KLayout deck reported seven markers. Two LIG.S.4-5 and two V1.S.4 items were in DFF cell contexts. One V2.M3.AUX.2 and two V4.M5.AUX.2 items were in via cell contexts.

The reference post-route report showed about 17,796 ps setup slack and 39.81 ps hold slack. The layout contains 35 cell definitions. A completed GDS file and positive slack do not resolve the seven markers.

> Keep these findings open. No waiver was applied. No foundry sign-off or independent ASAP7 LVS result is claimed.

[ASAP7 upstream kit](https://github.com/The-OpenROAD-Project/asap7) · [OpenROAD Flow Scripts](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts)
