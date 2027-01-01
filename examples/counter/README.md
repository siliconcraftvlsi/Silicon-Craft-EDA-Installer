# When does an 8-bit counter return to zero?

[Silicon Craft VLSI](../../README.md) · [20 ns lab and specification](../../labs/01-counter/README.md) · [SKY130 integration](../../labs/04-sky130/README.md)

**You need** Icarus Verilog (`iverilog` and `vvp`) or the [digital profile](../../README.md#choose-a-profile). No PDK or display is needed. Start in Bash at the repository root. Use the [shared setup](../../README.md#first-lab) only for a managed installation.

**Predict.** Read [counter.v](counter.v). What follows 255 with `rst=0`? If reset rises between rising clock edges when the count is 1, when should it clear?

## Run the experiment

1. Compile the design under test (DUT) and [SystemVerilog testbench](counter_tb.sv). Run only if compilation succeeds. Keep this terminal open.

```bash
lab=$(mktemp -d /tmp/sc-counter.XXXXXXXX) &&
src=examples/counter &&
iverilog -g2012 -s counter_tb -o "$lab/sim" \
  "$src/counter.v" "$src/counter_tb.sv" &&
(cd "$lab" && vvp ./sim +trace) &&
test -s "$lab/counter.vcd" &&
printf 'Trace: %s/counter.vcd\n' "$lab"
```

2. **Headless check.** Expect this line and a path to a nonempty VCD waveform.

```text
PASS: count sequence, 255-to-0 rollover and synchronous reset
```

## Read the waveform

3. Follow the blue bus. The testbench toggles `clk` every 5 ns. Its default period is **10 ns**. The DUT writes on rising edges. The testbench checks counts 1 through 255 on falling edges. This lets the register update settle first.

![Timing in ns. The correct and faulty buses wrap from 255 to 0 at 2565 and reach 1 at 2575. Reset rises at 2580. At 2582 the correct bus is 1 and the faulty bus is 0. The correct bus clears at 2585.](../../docs/first-lab/counter.svg)

| Time (ns) | Evidence |
| --- | --- |
| 2555 → 2565 | With reset low, 255 + 1 needs nine bits. The low eight bits are zero. |
| 2575 → 2580 | The count reaches 1. Reset rises at the falling edge. The count stays at 1. |
| 2582 → 2585 | The extra check still sees 1 after 2 ns. A synchronous reset takes effect only at the next rising edge. |

**Optional GTKWave.** Run `gtkwave "$lab/counter.vcd"`. Expand `counter_tb`. Add `clk`, `rst` and `count[7:0]`. Set the bus to unsigned decimal. Zoom to 2550–2590 ns. The orange bus is from the separate fault run below.

## Try to break the test

4. Make reset **asynchronous** in a temporary copy. Adding `posedge rst` clears the register as soon as reset rises at 2580 ns. The trace in `$bad/counter.vcd` ends at the failed check.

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

Run step 1 again with the original DUT to confirm the repair.

**Interpret.** Why would a check only after the 2585 ns rising edge miss this bug?

## Next experiment

The [OpenLane counter instructions](../../README.md#sky130-counter-layout) use a **20 ns** target. The [configuration](config.json) selects only `counter.v` for synthesis. The [full lab](../../labs/01-counter/README.md) uses 20 ns in its Makefile. With that period, the [published fault check](../../VALIDATION.md#lab-results) occurs at 5162 ns.
