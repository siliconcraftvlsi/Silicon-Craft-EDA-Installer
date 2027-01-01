# When does an 8-bit counter return to zero?

[Silicon Craft VLSI](../../README.md) · Free digital design lab

An unsigned 8-bit register can represent 256 values, from 0 through 255. In this lab you’ll use a waveform to tell whether the counter returned to zero because it rolled over or because the clock sampled a reset.

Read the `always` block in [counter.v](counter.v). Before running the test, predict what happens in each case.

1. The count is 255 and `rst` is low. What value appears after the next rising clock edge?
2. The count is 1 and `rst` goes high halfway between rising edges. Does the count change immediately?

## Run the experiment

Use Icarus Verilog (`iverilog` and `vvp`). The [digital installation profile](../../README.md#choose-a-profile) includes both. You can also use an existing Icarus installation. This simulation needs no PDK, container or graphical desktop.

From the repository root, run the following commands in Bash. They put the simulation and waveform in a new temporary directory.

```bash
lab=$(mktemp -d)
iverilog -g2012 -s counter_tb -o "$lab/sim" \
  examples/counter/counter.v examples/counter/counter_tb.sv
(cd "$lab" && vvp ./sim +trace)
```

A successful run prints this line.

```text
PASS: count sequence, 255-to-0 rollover and synchronous reset
```

The [testbench](counter_tb.sv) checks every count from 1 to 255. It samples on falling edges so that the design has finished updating after each rising edge. If an observation is wrong, the simulation reports the time, expected value and actual value.

## Read the waveform

![At 2582 ns the original holds 1 while the faulty copy has cleared.](timing.svg)

*Expected timing from the testbench. The bottom trace shows the temporary fault introduced below.*

If GTKWave is installed, run `gtkwave "$lab/counter.vcd"` in the same terminal. Expand `counter_tb`, add `clk`, `rst` and `count`, then display `count` as unsigned decimal. Zoom in on the final 40 ns.

| Time | Observation | Explanation |
| --- | --- | --- |
| 2555 ns | `count` becomes 255 | All eight bits are high. |
| 2565 ns | `count` becomes 0 while `rst` is low | The sum is 256. Only the low eight bits fit in the register. |
| 2575 ns | `count` becomes 1 | Counting continues. |
| 2580 ns | `rst` rises and `count` stays at 1 | The reset is synchronous. |
| 2585 ns | `count` becomes 0 | The rising edge samples the asserted reset. |

## Try to break the test

What would change if reset took effect immediately? In the same terminal, add `posedge rst` to the sensitivity list of a temporary copy. The original design stays unchanged.

```bash
sed 's/@(posedge clk)/@(posedge clk or posedge rst)/' \
  examples/counter/counter.v > "$lab/async.v"
iverilog -g2012 -s counter_tb -o "$lab/async" \
  "$lab/async.v" examples/counter/counter_tb.sv
(cd "$lab" && vvp ./async)
```

**This run should fail at 2582 ns.** The modified circuit clears its output as soon as reset rises. The test checks two nanoseconds later, before the next rising clock edge. That one check distinguishes the two reset behaviours.

**Record** the PASS line, the two rising edges that produce zero and the failure time. If the faulty copy passes, run `diff -u examples/counter/counter.v "$lab/async.v"` and confirm only the sensitivity list changed. A difference returns status 1.

## Next experiment

Use the [OpenLane counter instructions](../../README.md#sky130-counter-layout) to turn the original counter into a SKY130 layout. The [configuration](config.json) selects only `counter.v` for synthesis. The testbench stays in the simulator.
