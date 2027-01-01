# Eight-bit counter simulation

[Printable user manual](../../manuals/01-counter.pdf) · [All labs](../README.md)

[Counter RTL](../../examples/counter/counter.v) · [Testbench](../../examples/counter/counter_tb.sv)

## Specify an eight-bit counter

![Register-transfer diagram. An adder, a reset multiplexer and an eight-bit register form the counter.](../../docs/first-lab/counter-block.svg)

Design a synchronous binary up-counter named counter. A rising clock edge samples the reset signal. With reset high, the next stored value is zero. Otherwise the design adds one and keeps only the least significant eight bits.

### Interface contract

| Port | Direction | Required behavior |
| --- | --- | --- |
| clk | Input | Rising edge, 20 ns period for the layout labs |
| rst | Input | Active high, synchronous, takes priority |
| count[7:0] | Output | Unsigned result from 0 to 255, bit 0 is the LSB |

Before the first asserted reset edge, the stored value is unspecified. The environment must hold reset high across at least one rising edge before checking the first count. A pulse entirely between rising edges has no effect.

### Run with Icarus alone

From the repository root, this short route requires only iverilog and vvp. Skip lint and synthesis if those tools are unavailable. The fault exercise below also works with Icarus alone.

```bash
src=examples/counter
tmp=$(mktemp -d)
iverilog -g2012 -s counter_tb -Pcounter_tb.HALF_NS=10 \
  -o "$tmp/sim" "$src/counter.v" "$src/counter_tb.sv"
(cd "$tmp" && vvp ./sim +trace)
```

### Translate the specification into RTL

```verilog
always @(posedge clk) begin
    if (rst)
        count <= 0;
    else
        count <= count + 1'b1;
end
```

Read examples/counter/counter.v. The nonblocking assignment updates the register after the edge. Truncation gives modulo-256 arithmetic without a separate comparison against 255. An asynchronous reset would need a different sensitivity list.

> The implementation target is 50 MHz. This frequency is a design constraint for the block. It is not a measured maximum operating frequency.

## Read the programs line by line

### The hardware

**Program:** [counter.v](../../examples/counter/counter.v)

| Line | What it does |
| --- | --- |
| 2 to 6 | Names the block and its ports. `output reg` allows an always block to drive `count` |
| 7 | Runs the block at each rising clock edge and at no other time |
| 8, 9 | Tests reset first, so reset has priority |
| 11 | Adds one. The result is stored in eight bits, so 255 + 1 becomes 0 |

Use `<=` in clocked blocks. Every right side is read before any register changes, as in real flip-flops.

![Counter bits after reset. Each bit changes half as often as the bit before it.](../../docs/first-lab/counter-bits.svg)

**Read it.** The count is unknown, shown as x, until the first edge with reset high. count[0] runs at half the clock frequency, count[1] at a quarter. At 50 MHz, count[7] completes one cycle in 256 × 20 ns = 5.12 µs.

### The testbench

**Program:** [counter_tb.sv](../../examples/counter/counter_tb.sv)

| Line | What it does |
| --- | --- |
| 2 | Sets the time unit to 1 ns and the resolution to 1 ps |
| 3 | Makes the half period a parameter. The Makefile sets it to 10 |
| 8, 9 | Connects the counter and creates the clock |
| 11 to 14 | Compares with `!==`, so an unknown value also fails |
| 18 to 21 | Writes counter.vcd only when you add `+trace` |
| 24 to 26 | Holds reset through one rising edge, checks 0, then releases it |
| 28 to 31 | Checks every count from 1 to 255 |
| 33 to 36 | Checks the wrap to 0 and the next count |
| 39 to 43 | Raises reset between edges. The count must wait for the clock |
| 45, 46 | Prints PASS only if no check stopped the run |

This testbench is self-checking. Nobody has to read a waveform to know whether the design works.

## Simulate and read the waveform

![Testbench diagram. Clock and reset drive the counter and check_count reports PASS or FATAL. This guide uses a 20 ns clock, so the clock toggles every 10 ns.](../../docs/first-lab/counter-testbench.svg)

The diagram shows the default 5 ns half period. The Makefile run in this guide uses 10 ns.

Install the digital group with bash sc-eda.sh --digital. In a new terminal activate it, then run the lab from the repository root.

```bash
source "$HOME/.local/share/silicon-craft-eda/activate"
make -C labs rtl
gtkwave labs/build/rtl/counter.vcd
```

The Makefile uses a 10 ns half-period. Icarus runs the self-checking testbench and Verilator checks the RTL. Expect PASS for the count sequence, rollover and reset. The GTKWave command is optional. Expand counter_tb, select clk, rst and count, then choose unsigned decimal for the bus.

### Interpret the final cycles

![Counter with a 20 ns clock. The count wraps at 5130 ns with reset low. Reset rises at 5160 ns and the register clears at 5170 ns.](../../docs/first-lab/counter-20ns.svg)

At 5110 ns the counter reaches 255. At 5130 ns it wraps to zero while reset is low. It reaches 1 at 5150 ns. Reset rises at 5160 ns, halfway between active edges. The output stays at 1 until 5170 ns.

The testbench samples the registered output on falling edges to avoid races with nonblocking updates. A separate observation 2 ns after reset rises catches any premature clear.

> The standalone testbench defaults to a 5 ns half-period. Its timestamps are different. Use the Makefile for the 20 ns waveform shown here.

## Inject a fault and synthesize

### Prove the checker can fail

Change only a temporary copy. The following experiment deliberately turns reset into an asynchronous reset. Run all commands in the same Bash terminal.

```bash
tmp=$(mktemp -d)
src=examples/counter
sed 's/@(posedge clk)/@(posedge clk or posedge rst)/' \
  "$src/counter.v" > "$tmp/async.v"
iverilog -g2012 -s counter_tb -Pcounter_tb.HALF_NS=10 \
  -o "$tmp/sim" "$tmp/async.v" "$src/counter_tb.sv"
vvp "$tmp/sim"
```

This simulation should fail at 5162 ns. The expected count is 1, but the faulty circuit has already cleared to 0. A passing result here means the fault was not injected or the wrong simulation was launched.

![The same test on the correct and the faulty design. Only the check at 5162 ns separates them in time.](../../docs/first-lab/reset-fault.svg)

### Synthesize the original RTL

```bash
make -C labs synth
tail -30 labs/build/rtl/synthesis.log
test -s labs/build/rtl/counter.json
```

Yosys checks the hierarchy, infers registers, simplifies the logic and emits a generic netlist. Look for eight stored bits and no inferred memory. Cell names and combinational cell counts depend on the installed Yosys version. The physical flows perform a separate mapping to their technology libraries.

### Read the cell count

A run with Yosys 0.33 gave 24 cells. Yosys 0.67 gave 22 cells with fewer gate types. Your version can differ.

| Cell | Count | Role |
| --- | --- | --- |
| `$_SDFF_PP0_` | 8 | Flip-flop with synchronous reset to 0, one for each bit |
| `$_XOR_`, `$_XNOR_` | 7 | Sum bits of the + 1 adder |
| `$_NAND_`, `$_ANDNOT_`, `$_OR_` | 8 | Carry logic |
| `$_NOT_` | 1 | Bit 0, which simply inverts |

The reset multiplexer has disappeared. Yosys absorbed it into the flip-flops.

### See a flip-flop layout

Synthesis gives you a name in a list. In the chip, each name becomes a shape like this one.

![One SKY130 flip-flop, sky130_fd_sc_hd__dfxtp_1. The counter layout in Lab 04 contains eight of them.](../../docs/first-lab/layouts/flipflop-layout.svg)

**Read it.** A transistor exists wherever red poly crosses diffusion. Count them: this cell has 24. The upper row sits in the n-well and holds the PMOS transistors. The lower row holds the NMOS transistors. Every cell in a row has the same height, so the two supply rails join when cells stand side by side.

This cell has no reset pin. Lab 04 therefore builds the synchronous reset from separate gates in front of D.

### Record your evidence

Save the positive test output, the expected fault message, a waveform around rollover and the final synthesis statistics. Explain why the reset observation checks a different requirement from rollover.

> Only counter.v enters synthesis. The same counter_tb.sv is reused for both routed gate netlists in Labs 03 and 04.

## Analyze the counter

A passing test is the start of the work. This program answers three further questions. It works on copies, so the original files stay unchanged.

```bash
python3 labs/01-counter/analyze.py
```

It needs Icarus Verilog. The size analysis also needs Yosys.

### How often does each bit change?

![Changes of the clock and of each counter bit during one full turn of 256 cycles.](../../docs/first-lab/analysis/activity.svg)

**Calculate.** Bit k changes once every 2ᵏ cycles. All eight bits together change 256 + 128 + … + 2 = 510 times, about twice per cycle. The clock also changes twice per cycle, but it reaches all eight flip-flops every time.

**Read it.** Every change charges or discharges a wire and costs energy. The clock is the busiest net in the chip. Lab 04 measures the result: the clock tree uses 64% of the power of this counter.

### How does the size grow?

Two Yosys versions built the same RTL in two different ways.

| Width | Flip-flops | Yosys 0.33: cells, levels | Yosys 0.67: cells, levels | Your run |
| --- | --- | --- | --- | --- |
| 4 bits | 4 | 6, 3 | 6, 3 |  |
| 8 bits | 8 | 16, 5 | 14, 7 |  |
| 16 bits | 16 | 38, 7 | 30, 15 |  |
| 32 bits | 32 | 84, 9 | 62, 31 |  |

**Read it.** Flip-flops grow exactly with the width in both versions. Logic levels limit the speed. Yosys 0.33 built a carry tree: two more levels each time the width doubles. Yosys 0.67 built a ripple carry: one level less than the number of bits. The ripple carry uses fewer cells but has a longer path. Both circuits count correctly.

**Decide which one you have.** The program prints your Yosys version. Compare your levels with the two columns. Area and speed are often exchanged in this way, so always record the tool version with a result.

### How good is the testbench?

The program places one fault at a time in a copy of the counter and runs the same testbench. This method is called mutation testing.

The original and each modified design run with `+trace`. A fault counts as caught only when the simulator stops with the timed mismatch from `check_count`. Keep this message format when editing the testbench. An unrelated simulator failure stops the analysis with `UNVERIFIED` and no score.

| Fault | Result | First message |
| --- | --- | --- |
| Reset ignored | Caught | 20 ns, expected 0 but saw x |
| Reset active low | Caught | 20 ns, expected 0 but saw x |
| Asynchronous reset | Caught | 5162 ns, expected 1 but saw 0 |
| Counts by 2 | Caught | 40 ns, expected 1 but saw 2 |
| Counts down | Caught | 40 ns, expected 1 but saw 255 |
| Wraps at 254 | Caught | 5120 ns, expected 255 but saw 0 |
| Resets to 1 | Caught | 20 ns, expected 0 but saw 1 |
| Bit 7 stuck at 0 | Caught | 2580 ns, expected 128 but saw 0 |
| Falling clock edge | Caught | 20 ns, expected 0 but saw x |
| No reset above 127 | **Missed** | None |

**Read it.** The testbench applies reset only at the start and at a count of 1. It never resets the counter while bit 7 is high, so the last fault escapes. A test can prove only what it exercises.

> Try it: copy `counter_tb.sv`. Before the PASS line, release reset, wait 200 cycles, apply reset and check for 0. Run the program with `--bench your_tb.sv`. All ten faults should now be caught.

## Practice and review

### Design exercises

Work in a copy of `examples/counter`. Change the testbench as well, and make each new check fail once before you trust it.

| Exercise | Hint | Check |
| --- | --- | --- |
| Count down | Replace `+ 1'b1` with `- 1'b1` | 0 is followed by 255 |
| Add an enable input | `else if (en)` | The count holds while en is low |
| Load a value | Test load after reset and before counting | Reset wins over load |
| Count from 0 to 9 | Return to 0 when the count is 9 | 9 is followed by 0 |
| Any width | `parameter W = 8` and `[W-1:0]` | The wrap moves to 2^W − 1 |

### Common mistakes

| What you see | Likely cause | What to do |
| --- | --- | --- |
| The count stays x | No rising edge while reset was high | Hold reset through one edge |
| The count is one behind | You sampled at the edge itself | Sample on the falling edge |
| `vvp` prints PASS but no VCD appears | `+trace` is missing | Add it after the file name |
| Yosys reports a latch | A branch of a combinational block assigns nothing | Assign a value in every branch |

### Viva questions

1. Why is count declared as reg, and is every reg a flip-flop?
2. Why does the design need no comparison with 255?
3. What is the difference between `<=` and `=` in a clocked block?
4. Why does the testbench check 2 ns after reset rises?
5. Why compare with `!==` instead of `!=`?
6. How many flip-flops does a counter need to reach 1000?

### Answers

1. An always block drives it. A reg becomes a flip-flop only if a clock edge controls it.
2. Eight bits cannot hold 256, so the carry out of bit 7 is lost.
3. `<=` updates all registers together after the edge. `=` updates at once, so the order of lines matters.
4. An asynchronous reset has already cleared by then. At the next falling edge both designs show 0.
5. `!=` with an unknown value gives x, which counts as false. The error would pass unnoticed.
6. Ten, because 2⁹ = 512 is too small and 2¹⁰ = 1024 is enough.

### Analysis record

| Question | My answer | Reference |
| --- | --- | --- |
| Changes of all bits in 256 cycles |  | 510 |
| Logic levels at 16 bits |  | 7 (Yosys 0.33) or 15 (Yosys 0.67) |
| Faults caught, supplied testbench |  | 9 of 10 |
| Faults caught, my testbench |  | 10 of 10 |

### Lab record

| Check | My prediction | My result | Reference |
| --- | --- | --- | --- |
| Time of the wrap to 0 |  |  | 5130 ns |
| Time of the correct reset |  |  | 5170 ns |
| Time of the injected failure |  |  | 5162 ns |
| Number of flip-flops |  |  | 8 |
