# Eight-bit counter simulation

[Printable user manual](../../manuals/01-counter.pdf) · [All labs](../README.md)

[Counter RTL](../../examples/counter/counter.v) · [Testbench](../../examples/counter/counter_tb.sv)

## Specify an eight-bit counter

Design a synchronous binary up-counter named counter. A rising clock edge samples the reset signal. With reset high, the next stored value is zero. Otherwise the design adds one and keeps only the least significant eight bits.

### Interface contract

| Port | Direction | Required behavior |
| --- | --- | --- |
| clk | Input | Rising edge, 20 ns period for the layout labs |
| rst | Input | Active high, synchronous, takes priority |
| count[7:0] | Output | Unsigned result from 0 to 255, bit 0 is the LSB |

Before the first asserted reset edge, the stored value is unspecified. The environment must hold reset high across at least one rising edge before checking the first count. A pulse entirely between rising edges has no effect.

### Run with Icarus alone

From the repository root, this short route requires only iverilog and vvp. Skip lint and synthesis if those tools are unavailable. The fault exercise on page 3 also works with Icarus alone.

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

## Simulate and read the waveform

Install the digital group with bash sc-eda.sh --digital. In a new terminal activate it, then run the lab from the repository root.

```bash
source "$HOME/.local/share/silicon-craft-eda/activate"
make -C labs rtl
gtkwave labs/build/rtl/counter.vcd
```

The Makefile uses a 10 ns half-period. Icarus runs the self-checking testbench and Verilator checks the RTL. Expect PASS for the count sequence, rollover and reset. The GTKWave command is optional. Expand counter_tb, select clk, rst and count, then choose unsigned decimal for the bus.

### Interpret the final cycles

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

### Synthesize the original RTL

```bash
make -C labs synth
tail -30 labs/build/rtl/synthesis.log
test -s labs/build/rtl/counter.json
```

Yosys checks the hierarchy, infers registers, simplifies the logic and emits a generic netlist. Look for eight stored bits and no inferred memory. Cell names and combinational cell counts depend on the installed Yosys version. The physical flows perform a separate mapping to their technology libraries.

### Record your evidence

Save the positive test output, the expected fault message, a waveform around rollover and the final synthesis statistics. Explain why the reset observation checks a different requirement from rollover.

> Only counter.v enters synthesis. The same counter_tb.sv is reused for both routed gate netlists in Labs 03 and 04.
