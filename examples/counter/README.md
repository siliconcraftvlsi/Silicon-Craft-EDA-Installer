# When does an 8-bit counter return to zero?

[Silicon Craft VLSI](../../README.md) · [20 ns lab and specification](../../labs/01-counter/README.md) · [SKY130 integration](../../labs/04-sky130/README.md)

**You need** Icarus Verilog (`iverilog` and `vvp`) or the [digital profile](../../README.md#choose-a-profile). No PDK or display is needed. Start in Bash at the repository root. Use the [shared setup](../../README.md#first-lab) only for a managed installation.

**Predict.** Read [counter.v](counter.v). What follows 255 with `rst=0`? If reset rises between rising clock edges when the count is 1, when should it clear?

## Block diagram

![Register-transfer diagram. An adder forms count plus one. A multiplexer picks that value or zero under rst. An eight-bit register stores it on the rising clock edge.](../../docs/first-lab/counter-block.svg)

The testbench supplies the inputs and checks the output.

![Testbench diagram. A clock generator and reset stimulus drive counter.v. check_count compares the output and reports PASS or FATAL. The trace option writes counter.vcd.](../../docs/first-lab/counter-testbench.svg)

## Run the experiment

1. **Identify the two files.** The design under test (DUT) stores eight bits. Read the [SystemVerilog testbench](counter_tb.sv) to find the clock generator and `check_count` task. The testbench supplies inputs and compares the result with an expected count.

2. **Compile and run.** Copy the entire block. `-g2012` enables SystemVerilog. `-s counter_tb` selects the simulation top. The `&&` operators stop the sequence if a command fails. `vvp` runs the compiled design. `+trace` enables the VCD waveform file in the fresh directory. Keep this terminal open.

```bash
lab=$(mktemp -d /tmp/sc-counter.XXXXXXXX) &&
src=examples/counter &&
iverilog -g2012 -s counter_tb -o "$lab/sim" \
  "$src/counter.v" "$src/counter_tb.sv" &&
(cd "$lab" && vvp ./sim +trace) &&
test -s "$lab/counter.vcd" &&
printf 'Trace: %s/counter.vcd\n' "$lab"
```

3. **Check without a display.** Expect this line and a path to a nonempty VCD waveform.

```text
PASS: count sequence, 255-to-0 rollover and synchronous reset
```

## Read the waveform

4. **Open the trace.** If GTKWave is available, run `gtkwave "$lab/counter.vcd"`. Expand `counter_tb`. Add `clk`, `rst` and `count[7:0]`. Set the bus format to unsigned decimal. Expand the bus for bits 0 and 1. Without a display, use the two measured windows below.

5. **Start at 0–40 ns.** An `X` means the register has no known value yet. At 5 ns the first rising edge samples reset high and writes 0. Reset falls at 10 ns. The register increments at 15 ns. At 25 ns the two low bits read `10` in binary, which is 2.

![First 40 ns plotted from counter.vcd. Reset is sampled at 5 ns. The count becomes 1 at 15 ns, 2 at 25 ns and 3 at 35 ns.](../../docs/first-lab/startup.svg)

6. **Move the cursor to 20 ns.** The testbench toggles `clk` every 5 ns. A full period takes **10 ns**. The rising edge at 15 ns updates the DUT. The falling edge at 20 ns checks that settled value. The testbench repeats this check for counts 1 through 255.

7. **Zoom to 2550–2590 ns.** Follow the blue bus in the original trace. Compare it with the orange bus from the separate fault run below.

![Timing in ns. The correct and faulty buses wrap from 255 to 0 at 2565 and reach 1 at 2575. Reset rises at 2580. At 2582 the correct bus is 1 and the faulty bus is 0. The correct bus clears at 2585.](../../docs/first-lab/counter.svg)

| Time (ns) | Evidence |
| --- | --- |
| 2555 → 2565 | With reset low, 255 + 1 needs nine bits. The low eight bits are zero. |
| 2575 → 2580 | The count reaches 1. Reset rises at the falling edge. The count stays at 1. |
| 2582 → 2585 | The extra check still sees 1 after 2 ns. A synchronous reset takes effect only at the next rising edge. |

**Record your evidence.** Note `rst` and `count` at 2565 ns and 2585 ns. Both counts are zero. Which reset value identifies the rollover?

## Try to break the test

8. Make reset **asynchronous** in a temporary copy. Adding `posedge rst` clears the register as soon as reset rises at 2580 ns. The trace in `$bad/counter.vcd` ends at the failed check.

```bash
bad=$(mktemp -d /tmp/sc-async.XXXXXXXX) &&
sed 's/@(posedge clk)/@(posedge clk or posedge rst)/' \
  examples/counter/counter.v > "$bad/async.v" &&
iverilog -g2012 -s counter_tb -o "$bad/sim" \
  "$bad/async.v" examples/counter/counter_tb.sv &&
(cd "$bad" && vvp ./sim +trace)
```

**Expected failure.** The simulator exits nonzero. Look for this exact part of the fatal message.

```text
At 2582 ns, expected 1 but saw 0
```

**If compilation fails**, the detector has not run. Check your working directory and keep `-g2012`. Only the timed mismatch above confirms the injected fault.

9. **Locate the first difference.** Open `gtkwave "$bad/counter.vcd"` if you have a display. The faulty output drops to 0 at 2580 ns. The testbench waits 2 ns before reporting it. Compare both traces at 2582 ns. The original still reads 1.

10. **Restore and verify.** Repeat step 2 with the original DUT. Check for the PASS line again. Save both trace paths so you can explain the difference.

**Interpret.** Why would a check only after the 2585 ns rising edge miss this bug?

## Next experiment

The [OpenLane counter instructions](../../README.md#sky130-counter-layout) use a **20 ns** target. The [configuration](config.json) selects only `counter.v` for synthesis. The [full lab](../../labs/01-counter/README.md) uses 20 ns in its Makefile. With that period, the [published fault check](../../VALIDATION.md#lab-results) occurs at 5162 ns.
