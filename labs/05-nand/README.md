# SKY130 NAND gate with layout and LVS

[Printable user manual](../../manuals/05-nand.pdf) · [All labs](../README.md)

[Program](nand.py) · [Experiments](waveforms) · [Layout script](layout/nand2.tcl) · [Schematic netlist](layout/schematic.spice)

## Design a two-input NAND gate

Lab 02 gave you one input, two transistors and detailed steps. This lab has two inputs and four transistors, and it asks you to predict more. You choose sizes, simulate the gate, draw its layout and prove with LVS that the two agree.

### Reconstruct the circuit

![NAND gate as a symbol and as four transistors. Each body connects to its own supply.](../../docs/first-lab/nand/nand-circuit.svg)

The two PMOS sit in parallel between `vdd` and `out`. Either one can pull the output high. The two NMOS sit in series between `out` and `gnd`. Both must conduct to pull the output low. The net between them is called `mid`.

Complete the table before you simulate. Write ON or OFF for each transistor.

| a | b | Xpa | Xpb | Xna | Xnb | out |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 |  |  |  |  |  |
| 0 | 1 |  |  |  |  |  |
| 1 | 0 |  |  |  |  |  |
| 1 | 1 |  |  |  |  |  |

### Choose the widths

The reference is the Lab 02 inverter with a 2 µm PMOS and a 1 µm NMOS.

**Calculate.** Treat each transistor as a resistor. Doubling the width halves the resistance. Two 2 µm NMOS in series give R/2 + R/2 = R, the same as one 1 µm NMOS. In the worst case only one PMOS conducts, so each PMOS stays at 2 µm.

Each NAND input drives 2 + 2 = 4 µm of gate width. Each inverter input drives 2 + 1 = 3 µm. The NAND therefore loads its driver about 4/3 as much for a similar drive. This ratio is called the logical effort.

**Program:** [layout/schematic.spice](layout/schematic.spice)

| Line | What it does |
| --- | --- |
| 2 | Names the gate and its five ports |
| 3, 4 | PMOS in parallel. Both connect out to vdd |
| 5 | Upper NMOS, from out to mid |
| 6 | Lower NMOS, from mid to gnd |

The simulations and LVS both read this one file. They always test the same circuit.

## Simulate the gate

### Install and run

```bash
bash sc-eda.sh --analog
source "$HOME/.local/share/silicon-craft-eda/activate"
python3 labs/05-nand/nand.py simulate
```

Skip installation if you already have the analog or native suite. Run the commands from the repository root. Expect `PASS`, a table of results and five plots in the printed folder. The run takes about a minute. All runs use typical models, 1.8 V and 27 °C.

### Experiment 1. Check the truth table

![Inputs step through 00, 01, 10 and 11. The output falls only at 11.](../../docs/first-lab/nand/nand-truth.svg)

**Read it.** Divide the plot into four parts of 5 ns. Read a, b and out in each part. Compare them with your table.

### Experiment 2. Plot the transfer curves

![Transfer curves when one input moves and when both move together.](../../docs/first-lab/nand/nand-transfer.svg)

| Moving input | Reference switching voltage | Your run |
| --- | --- | --- |
| a, with b high | 0.820 V |  |
| b, with a high | 0.826 V |  |
| Both together | 0.911 V |  |

**Read it.** When both inputs move, both PMOS pull up together. The NMOS stack needs a higher input to balance them, so the curve moves right. A NAND gate has no single switching voltage.

**Program:** [waveforms/02-transfer.sp](waveforms/02-transfer.sp)

| Line | What it does |
| --- | --- |
| 2, 3 | Loads the models and the NAND subcircuit |
| 6 to 8 | Places three copies of the gate. Each has a different moving input |
| 12 | Sweeps the input in 2 mV steps |
| 14 to 16 | Finds where each output equals the input |

### Experiment 3. Measure the delay of each input

![Output edges for input a, input b and the reference inverter, each with 10 fF.](../../docs/first-lab/nand/nand-delay.svg)

| Gate and input | tPHL | tPLH | Your tPHL | Your tPLH |
| --- | --- | --- | --- | --- |
| NAND, input a | 41.9 ps | 67.7 ps |  |  |
| NAND, input b | 40.2 ps | 58.9 ps |  |  |
| Inverter, 2 µm and 1 µm | 47.1 ps | 55.6 ps |  |  |

**Read it.** Input b drives the NMOS next to the output and is faster. Look at a rising output. When a falls, Xnb still conducts, so the PMOS must charge `mid` as well as `out`. When b falls, Xnb turns off and separates `mid` from the output. Connect the signal that arrives last to input b.

The NAND falls slightly faster than the inverter, although the resistor model predicts equal drive. Short transistors are limited by carrier velocity, so two in series lose less than half their current.

### Experiment 4. Size the NMOS stack

![Output edges with series NMOS widths of 1, 2 and 3 µm. Input a switches.](../../docs/first-lab/nand/nand-sizing.svg)

| NMOS width | tPHL | tPLH | Your tPHL | Your tPLH |
| --- | --- | --- | --- | --- |
| 1 µm | 62.3 ps | 61.0 ps |  |  |
| 2 µm | 41.9 ps | 67.7 ps |  |  |
| 3 µm | 34.1 ps | 74.5 ps |  |  |

**Read it.** Wider NMOS pull down faster. They also add capacitance, which the same PMOS must charge, so the rising edge slows. Sizing is always a trade. Which width gives the smallest average of the two delays?

### Experiment 5. Compare leakage in the four states

| a | b | Supply current | Path that leaks | Your run |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0.1 pA | Two NMOS in series, both off |  |
| 0 | 1 | 0.4 pA | Xna |  |
| 1 | 0 | 0.5 pA | Xnb |  |
| 1 | 1 | 642 pA | Both PMOS, side by side |  |

**Read it.** Two off transistors in series leak several times less than one. This is the stack effect. Designers use it to save standby power. The 11 state leaks most because these PMOS models leak far more than the NMOS models, and two of them are in parallel.

> These values come from the typical models at 27 °C. Lab 02 shows how strongly leakage grows with heat.

### Experiment 6. Measure the logical effort

You calculated a logical effort of 4/3 from the gate widths. Now measure it. Each gate drives h copies of itself, first in a chain of inverters and then in a chain of NAND gates.

![Mean delay against fan-out. Dots are simulations and lines are fitted.](../../docs/first-lab/analysis/effort.svg)

| Mean delay | h = 1 | h = 2 | h = 4 | h = 8 | Slope | At h = 0 |
| --- | --- | --- | --- | --- | --- | --- |
| Inverter | 20.0 ps | 33.2 ps | 60.1 ps | 114.5 ps | 13.5 ps | 6.2 ps |
| NAND, input a | 32.5 ps | 47.7 ps | 77.9 ps | 139.5 ps | 15.3 ps | 17.1 ps |
| Your inverter |  |  |  |  |  |  |
| Your NAND |  |  |  |  |  |  |

**Calculate.** Logical effort is the ratio of the slopes: 15.3 / 13.5 = 1.13. The parasitic delay is the value at h = 0 divided by the inverter slope. It is 6.2 / 13.5 = 0.46 for the inverter and 17.1 / 13.5 = 1.26 for the NAND.

**Read it.** The measured effort is below 4/3. Experiment 3 already showed the reason: the NMOS stack is stronger than the resistor model predicts. The fixed delay of the NAND is almost three times larger, because its output joins more drains and `mid` must also be charged.

> Use the line: predict the delay of a NAND that drives six copies of itself. Then edit `06-effort.sp` and check.

### Experiment 7. Compare the process corners

| Corner | tPHL | tPLH | VM, input a | Energy per cycle | Leakage at 11 |
| --- | --- | --- | --- | --- | --- |
| TT | 41.9 ps | 67.7 ps | 0.820 V | 49.2 fJ | 642 pA |
| SS | 49.0 ps | 88.3 ps | 0.822 V | 50.2 fJ | 6.1 pA |
| FF | 35.7 ps | 55.4 ps | 0.814 V | 49.0 fJ | 8763 pA |
| SF | 35.0 ps | 88.4 ps | 0.719 V | 48.9 fJ | 1.0 pA |
| FS | 49.8 ps | 54.7 ps | 0.932 V | 50.1 fJ | 27,543 pA |

In these models SF pairs a strong NMOS with a weak PMOS. FS is the reverse.

**Read it.** Compare how much each column changes. Energy moves by 3%, because it depends on capacitance and supply. Delay moves by about 30%. Leakage changes by more than 10,000 times, because it depends exponentially on the threshold voltage. At 11 the two PMOS leak, so the corners with a strong PMOS, FF and FS, leak most.

**Calculate.** The load needs CV² = 10 fF × 1.8² = 32.4 fJ per cycle. The gate uses 49.2 fJ. The other 16.8 fJ charge its own drains and `mid`, and flow while both networks conduct. The inverter in Lab 02 used 37.7 fJ.

## Draw the NAND layout

### Plan before you draw

Two neighbouring transistors can share one piece of diffusion. Sharing saves area and reduces capacitance. Decide which net each strip of diffusion carries.

| Row | Left of gate a | Between the gates | Right of gate b |
| --- | --- | --- | --- |
| PMOS | vdd | out | vdd |
| NMOS | gnd | mid | out |

`mid` connects only to the two transistors beside it. It needs no contact and no wire.

![The layout in the order of the program.](../../docs/first-lab/nand/nand-layout.svg)

**Read it.** Each vertical poly strip crosses both rows, so one strip serves one input. Find the output wire. It starts between the two PMOS, steps to the right and reaches the NMOS beside gate b.

### Draw, check and simulate

```bash
python3 labs/05-nand/nand.py layout
```

Expect `DRC errors: 0`, `circuits match` and `PASS`. The last lines name the layout file for KLayout and a plot.

### Read the layout program

**Program:** [layout/nand2.tcl](layout/nand2.tcl)

| Line | What it does |
| --- | --- |
| 3 to 12 | Defines the two helpers from Lab 02 |
| 16 to 20 | Draws the n-well, two diffusions and two gates |
| 23, 24 | Ties the n-well to vdd and the substrate to gnd |
| 27 to 33 | Adds contacts to the outer strips and the PMOS middle strip |
| 34 to 37 | Adds one poly contact for each input |
| 40 to 44 | Draws the gnd and vdd wires |
| 45 to 47 | Draws the output wire in three pieces |
| 48, 49 | Draws the two input wires |
| 52 to 56 | Names the five ports |

## Compare layout versus schematic

![Six nets in the schematic and in the layout. X0 to X3 are the names that Magic gives to the devices.](../../docs/first-lab/nand/lvs-nand.svg)

**Read it.** Follow one colour at a time. `out` touches three transistors in both drawings: both PMOS and the upper NMOS. `mid` is the grey diffusion between the two NMOS gates.

Use `extracted.spice` from your run to complete the table.

| Schematic | Layout device | Gate net | Other two nets | Width |
| --- | --- | --- | --- | --- |
| Xpa | X1 |  |  |  |
| Xpb | X2 |  |  |  |
| Xnb | X3 |  |  |  |
| Xna | X0 |  |  |  |

Magic names the middle net `a_30_0#`, because the layout has no label there. The source and drain of a device may also be exchanged. Netgen accepts both, because it compares connections, not names. Port names are different: they must agree.

### Read the LVS report

Open `lvs.out` in the results folder. The last part should contain these lines.

```text
Number of devices: 4            |Number of devices: 4
Number of nets: 6               |Number of nets: 6
Netlists match uniquely.
Final result: Circuits match uniquely.
```

### Find the fault

![One correct layout and three faults. Pink marks a net with no partner in the schematic.](../../docs/first-lab/nand/nand-faults.svg)

Copy `nand2.tcl`, make one change, and run `python3 labs/05-nand/nand.py layout --script your-copy.tcl`. All four faults pass DRC.

| Fault | Change in your copy | LVS report |
| --- | --- | --- |
| Swapped inputs | Lines 52 and 53: exchange the names `a` and `b` | Nets match. Pins a and b do not |
| Open | Line 43: `5.46` to `4.88` | 7 nets against 6 |
| Short | Line 48: `0.04` to `0.38` | 5 nets against 6 |
| Wrong width | Line 17: `2.00` to `1.96` | Property error on both NMOS |

**Read it.** The open removes the supply of one PMOS. The gate still gives the right output for three of the four input states. A short simulation could miss it, but LVS does not.

The swapped gate has the correct truth table. It is still a mismatch, because Experiment 3 showed that the inputs have different delays.

### Compare the delays

![Output edges of the schematic and the extracted layout. Input a switches with a 10 fF load.](../../docs/first-lab/nand/nand-post-layout.svg)

| Quantity | Schematic | Layout | Change | Your run |
| --- | --- | --- | --- | --- |
| tPHL, input a | 41.9 ps | 45.4 ps | +8% |  |
| tPLH, input a | 67.7 ps | 73.5 ps | +9% |  |
| tPHL, input b | 40.2 ps | 43.2 ps | +7% |  |
| tPLH, input b | 58.9 ps | 63.4 ps | +8% |  |

**Read it.** Lab 02 found +6% for the inverter. The NAND adds more because its output joins three drains and has a longer wire. Extraction here includes capacitance but not wire resistance.

## Practice and review

### Design a NOR gate

Use copies of `schematic.spice` and `nand2.tcl`. Build a two-input NOR gate.

1. Exchange the roles: NMOS in parallel, PMOS in series.
2. Choose widths that match the 2 µm and 1 µm inverter in the worst case.
3. Plan the diffusion strips. Which net needs no contact now?
4. Compare the gate width of one input with the NAND. Which gate loads its driver more?

### Common mistakes

| What you see | Likely cause | What to do |
| --- | --- | --- |
| `activate --analog first` | The terminal is new | Run the `source` command again |
| LVS finds one net too many | A wire does not reach its contact | Find `(no matching net)` in `lvs.out` |
| LVS reports pin mismatch | A port name is wrong or exchanged | Compare the labels with line 2 of the netlist |
| The contact row causes DRC errors | You added a contact without a wire over it | Cover each contact with local interconnect |

### Viva questions

1. Why are the PMOS in parallel and the NMOS in series?
2. Why is each series NMOS twice as wide as the inverter NMOS?
3. Which input is faster, and why?
4. Why does `mid` need no contact?
5. Why does the 00 state leak less than the 01 state?
6. The layout works as a NAND, but LVS fails. Give one possible reason.
7. Why do designers often prefer NAND gates to NOR gates?
8. Which changes most between corners: delay, energy or leakage?

### Answers

Truth table: Xpa and Xna follow a, and Xpb and Xnb follow b. A PMOS is ON at 0 and an NMOS is ON at 1. The output is 1, 1, 1, 0.

1. The output must go low only when both inputs are high. Series NMOS need both inputs. Parallel PMOS cover every other case.
2. Two resistances add in series. Doubling each width halves each resistance, so the sum equals one inverter NMOS.
3. Input b. Its NMOS is next to the output and separates `mid` from it when b falls.
4. It joins only two neighbouring transistors, and they share the same diffusion.
5. Two off transistors are in series. The voltage on `mid` rises slightly and turns the upper one off harder.
6. The inputs are exchanged, or a width is wrong.
7. A NOR gate puts the PMOS in series. PMOS carry less current for the same width, so they must be made very wide.
8. Leakage. It depends exponentially on the threshold voltage.

Experiment 6, six copies: 17.1 + 15.3 × 6 = 109 ps.

NOR gate: the PMOS need 4 µm each and the NMOS 1 µm each. The net between the two PMOS needs no contact. Each input drives 5 µm, against 4 µm for the NAND.

Experiment 4: the averages are 61.7, 54.8 and 54.3 ps. Going from 2 to 3 µm gains almost nothing but costs area and input load.

### Lab record

| Check | My run | Reference |
| --- | --- | --- |
| Truth table |  | 1, 1, 1, 0 |
| Switching voltage, a, b, both |  | 0.820, 0.826, 0.911 V |
| tPHL and tPLH, input a |  | 41.9, 67.7 ps |
| Leakage at 00 and 11 |  | 0.1, 642 pA |
| Logical effort and parasitic delay |  | 1.13, 1.26 |
| Slowest corner for tPLH |  | SF, 88.4 ps |
| Magic DRC errors |  | 0 |
| LVS devices and nets |  | 4, 6 |
| Layout tPHL and tPLH, input a |  | 45.4, 73.5 ps |

Reference values come from one run with Ngspice 42 and Magic 8.3.465. They are not pass limits.
