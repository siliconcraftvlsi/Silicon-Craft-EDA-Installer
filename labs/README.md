# Five independent VLSI labs

**[Laboratory manual (PDF)](../docs/first-lab/first-lab.pdf)** · Diagrams, step-by-step procedures, observation tables and answers for Labs 01 to 04, plus inverter characterization, which it numbers as its fifth lab. [The NAND gate, Lab 05 here, has its own PDF](../manuals/05-nand.pdf).

Start at the project root on Ubuntu 24.04 x86-64. Choose one row, install the listed group with `bash sc-eda.sh` followed by the flag, then run `source "$HOME/.local/share/silicon-craft-eda/activate"`. The manuals give complete procedures, explain each program line by line and end with exercises, viva questions, answers and a lab record. You can start with any exercise.

| Goal | What you need | Run from the root | What to check |
| --- | --- | --- | --- |
| [01 · Simulate an 8-bit counter](01-counter/README.md) | Icarus Verilog alone, or `--digital` | [Icarus commands](01-counter/README.md#run-with-icarus-alone) or `make -C labs rtl` | Distinguish rollover from reset, then deliberately trigger the 5162 ns failure. |
| [02 · Simulate a SKY130 inverter](02-inverter/README.md) | `--analog` | `make -C labs inverter`, then [twelve waveform experiments](02-inverter/README.md#plot-every-inverter-characteristic) | Measure equal input and output at 0.870 V and 0.906 V for the two widths. |
| [03 · Compare two digital layouts](03-asap7/README.md) | `--physical` | `make -C labs gcd` | Open both streams in KLayout and confirm that each top cell is `gcd`. |
| [04 · Build the SKY130 counter layout](04-sky130/README.md) | `--openlane` | `make -C labs sky130` | Find `labs/build/sky130-final/gds/counter.gds` and check `metrics.json` for DRC and LVS. |
| [05 · Design a NAND gate with layout and LVS](05-nand/README.md) | `--analog` | `python3 labs/05-nand/nand.py simulate`, then `layout` | Get zero DRC errors and an LVS match, then find four faults that DRC misses. |

## Analyze your results

| Lab | Command | Question |
| --- | --- | --- |
| 01 | `python3 labs/01-counter/analyze.py` | Which faults does the testbench miss? |
| 02 | `python3 labs/02-inverter/analyze.py` | Which width ratio and buffer chain are fastest? |
| 03 | `python3 labs/03-asap7/compare.py` | What changes between two processes, and what does not? |
| 03, 04 | `python3 labs/timing.py --help` | What limits the clock, and where does the power go? |
| 05 | `python3 labs/05-nand/nand.py simulate` | How much harder is a NAND to drive than an inverter? |

## From specification to layout

The [counter RTL](../examples/counter/counter.v) and [self-checking testbench](../examples/counter/counter_tb.sv) are shared. With `--all` installed, run `make -C labs all` for RTL, lint, synthesis, inverter sweeps, both counter layouts and KLayout readback. Run `make -C labs gcd` for the separate two-platform GCD comparison. Run `make -C labs asap7-drc` for the independent research deck.

The ASAP7 layout is a predictive study with seven unresolved KLayout markers. The SKY130 block has [core pin locations](04-sky130/pin-map.csv) for later integration. It has no pad ring and no selected package or shuttle. Neither output is approved for fabrication.

[Setup manual](../manuals/00-workstation.pdf) · [Measured results](../VALIDATION.md) · [Return to the installer](../README.md)
