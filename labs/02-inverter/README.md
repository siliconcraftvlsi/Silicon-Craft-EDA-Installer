# SKY130 inverter simulation

[Printable user manual](../../manuals/02-inverter.pdf) · [All labs](../README.md)

[SPICE template](inverter.sp) · [Sweep program](sweep.py) · [Characterization](characterize.py)

## Design a CMOS inverter experiment

Measure how PMOS width changes the voltage at which a CMOS inverter has equal input and output voltages. Hold the supply, NMOS geometry, model corner and temperature constant. This lab uses a DC sweep, so it measures switching voltage rather than propagation delay.

### Reconstruct the circuit

![SKY130A inverter with PMOS, NMOS, body ties and dimensions.](../../docs/first-lab/inverter.svg)

The PMOS connects the output to the positive supply and the NMOS connects it to ground. Tie each bulk to its source supply. Drive both gates from Vin. Both drains connect to Vout. The model names end in 01v8.

| Parameter | Run A | Run B |
| --- | --- | --- |
| PMOS width | 2 µm | 4 µm |
| NMOS width | 1 µm | 1 µm |
| Both channel lengths | 0.15 µm | 0.15 µm |
| Supply and model corner | 1.8 V, typical | 1.8 V, typical |
| Input sweep | 0 to 1.8 V | 0 to 1.8 V |

> Before running, predict which curve moves right. A stronger pull-up changes the input voltage needed for the pull-down to balance it.

## Run both DC sweeps

### Install and locate the model

```bash
bash sc-eda.sh --analog
source "$HOME/.local/share/silicon-craft-eda/activate"
test -s "$SKY130A/libs.tech/ngspice/sky130.lib.spice"
ngspice -v
```

Skip installation if you already have the analog or native suite. Run the commands from the repository root. The sweep uses the installed SKY130A model library and the typical section named tt.

### Inspect the input and run

```bash
cat labs/02-inverter/inverter.sp
make -C labs inverter
cd labs/build/inverter
head pmos-2um/transfer.dat
grep crossing pmos-*/ngspice.log
```

The .sp file is a template. The Python runner replaces the model path and width, then writes a complete deck in each output directory. Use the generated decks when running Ngspice manually. The original template stays unchanged.

| File in each run | How to use it |
| --- | --- |
| inverter.sp | Compare widths and verify that all other inputs match |
| ngspice.log | Review the measured high, low and crossing voltages |
| transfer.dat | Plot output (column 2) versus input (column 1) |

The sweep advances by 0.01 V. Including both endpoints produces 181 numeric rows plus one header. The checker rejects missing measurements, incomplete curves and incorrect high or low output levels.

> If the model cannot be opened, confirm SKY130A in the same terminal and check the generated .lib line. Do not substitute the ASAP7 HSPICE models.

## Interpret the switching point

![Measured transfer curves for both PMOS widths. They meet the Vout = Vin line near 0.870 V and 0.906 V.](../../docs/first-lab/transfer.svg)

The intersection with the equal-voltage line defines the switching point. The sample spacing is 10 mV, and Ngspice interpolates the crossing between adjacent samples.

| Simulation at 27 °C | Output at 0 V input | Crossing |
| --- | --- | --- |
| 2 µm PMOS | 1.8 V | 0.869827 V |
| 4 µm PMOS | 1.8 V | 0.905816 V |

The change is 0.905816 minus 0.869827 V, or about 35.99 mV. Each run ended near 0 V output at 1.8 V input. This result is specific to this sizing, bias and process corner.

### Extend the experiment

Copy one generated deck into a new directory. Change only the NMOS width to 2 µm and predict the direction of the shift. Run ngspice -n -b inverter.sp there and compare the crossing with the original. Record the two geometries and supply voltage.

> Submit both original transfer curves, your new value and a short explanation based on the competing pull-up and pull-down currents.

## Plot every inverter characteristic

Twelve short Ngspice programs each answer one question. Read the program, predict the curve, run it, then compare your plot with the figure. The figures come from one Ngspice 42 run with TT models at 1.8 V and 27 °C, unless a step says otherwise. They have no layout parasitics. Use them for comparison, never as pass limits.

| Experiment | Waveforms | Question |
| --- | --- | --- |
| 1 | [Transistor curves and load lines](#experiment-1-transistor-curves-and-load-lines) | Where does the output settle? |
| 2 | [Transfer curve, gain and noise margins](#experiment-2-transfer-curve-gain-and-noise-margins) | How clean must a logic level be? |
| 3 | [Effect of PMOS width](#experiment-3-effect-of-pmos-width) | Can you move the switching voltage? |
| 4 | [Effect of supply voltage](#experiment-4-effect-of-supply-voltage) | Does the gate work at 0.6 V? |
| 5 | [Process corners](#experiment-5-process-corners) | What does manufacturing change? |
| 6 | [Effect of temperature](#experiment-6-effect-of-temperature) | What does heat change? |
| 7 | [Switching waveforms](#experiment-7-switching-waveforms) | How fast, and how much energy? |
| 8 | [Effect of load](#experiment-8-effect-of-load) | What does a larger load cost? |
| 9 | [Speed and energy against supply](#experiment-9-speed-and-energy-against-supply) | Why are low-power chips slow? |
| 10 | [Small-signal gain and phase](#experiment-10-small-signal-gain-and-phase) | How does it amplify? |
| 11 | [Noise](#experiment-11-noise) | How quiet is it? |
| 12 | [Ring oscillator](#experiment-12-ring-oscillator) | How is delay measured on a chip? |

### Run all twelve programs

```bash
python3 labs/02-inverter/waveforms.py
```

Open the `index.html` that the last line names. The run takes about one to two minutes with the default four parallel simulations. Each folder keeps its `deck.sp`, `ngspice.log` and data. To run selected programs, give their numbers, for example `python3 labs/02-inverter/waveforms.py 07 12`.

### Edit and rerun one program

Copy a result folder, change one line of `deck.sp` and remove the `quit` line from the copy. Run `ngspice -n deck.sp` there. In the interactive session, type `plot v(out)` to see the new curve.

| What you write | What Ngspice understands |
| --- | --- |
| `10f`, `100p`, `1n` | 10⁻¹⁴, 10⁻¹⁰ and 10⁻⁹. A unit letter after the prefix is ignored |
| `1m` and `1meg` | One thousandth and one million. `1M` also means one thousandth |
| `* text` | A comment. The first line of a deck is always a title |
| `X...` | A subcircuit. SKY130 transistors use it, with W and L in µm |
| `i(Vdd)` | The current into the plus terminal. A supply that delivers power shows a negative value |

> A deck that works in one folder can fail in another if its `.lib` path is relative. The runner writes the full path for you.

## Experiment 1. Transistor curves and load lines

What current can each transistor deliver? The inverter output settles where the two currents are equal.

**Program:** [waveforms/01-devices.sp](waveforms/01-devices.sp)

| Line | What it does |
| --- | --- |
| 2 | Loads the typical (TT) transistor models |
| 3 to 5 | Sets the supply, the shared gate voltage and a forced output voltage |
| 7, 10 | Places the PMOS and the NMOS. Pin order is drain, gate, source, bulk |
| 8, 9 | Adds 0 V sources. Each one works as an ammeter |
| 12, 13 | Writes one shared x column and a header line in each data file |
| 14 | Sweeps the output voltage for seven input voltages |
| 16 | Repeats the sweep close to the switching voltage |

![Drain current of each transistor. Gate drive is VGS for the NMOS and VSG for the PMOS.](../../docs/first-lab/inverter-waves/devices.svg)

**Read it.** At low VDS the current rises steeply. This is the linear region. It then flattens in saturation. At full drive the 1 µm NMOS carries 501 µA and the 2 µm PMOS 403 µA. Twice the width does not fully make up for the lower hole mobility.

![Load lines. Each dot is the output voltage at which both transistors carry the same current.](../../docs/first-lab/inverter-waves/loadline.svg)

**Read it.** For an input of 0.9 V the curves cross at 0.499 V and 27.1 µA. Move the input to 0.75 V and the crossing jumps to 1.742 V. Plot crossing against input and you have the transfer curve of Experiment 2.

> Try it: change the PMOS width to 2.5 µm. Does its current match the NMOS at full drive?

## Experiment 2. Transfer curve, gain and noise margins

How does the output follow the input, and how much noise can a logic level tolerate?

**Program:** [waveforms/02-transfer.sp](waveforms/02-transfer.sp)

| Line | What it does |
| --- | --- |
| 5, 6 | Connects both gates to `in` and both drains to `out` |
| 10 | Sweeps the input from 0 to 1.8 V in 1 mV steps |
| 11 | Saves the output voltage and the supply current |
| 12 | Finds the switching voltage VM, where the output equals the input |
| 13, 14 | Reverses the current sign and finds its largest value |

![Transfer curve with regions A to E. The dashed line is Vout = Vin.](../../docs/first-lab/inverter-waves/vtc.svg)

| Region | NMOS | PMOS | Output |
| --- | --- | --- | --- |
| A | Off | Linear | High |
| B | Saturated | Linear | Starts to fall |
| C | Saturated | Saturated | Falls steeply through VM |
| D | Linear | Saturated | Nearly low |
| E | Linear | Off | Low |

The figure places A and E where the supply current is below 1% of its peak. It places the edges of C where the slope is −1. These measured edges are close to the change of region in each transistor, but not identical.

![Slope of the transfer curve, and the current that flows from supply to ground.](../../docs/first-lab/inverter-waves/gain-current.svg)

**Read it.** Between VIL and VIH the gate amplifies, so an input in this range is not a valid logic level. Current flows mainly here, because both transistors conduct. At 0 V and 1.8 V one transistor is off and only leakage remains.

![Two inverters in a loop. The wide openings on each side show the noise the pair can tolerate.](../../docs/first-lab/inverter-waves/noise-margin.svg)

**Calculate.** NML = VIL − VOL = 0.744 − 0.068 = 0.676 V. NMH = VOH − VIH = 1.748 − 0.980 = 0.768 V. The smaller value limits the gate.

> Try it: predict which margin grows when the PMOS becomes 4 µm wide. Change line 5 and check.

## Experiment 3. Effect of PMOS width

Can you place the switching voltage where you want it?

**Program:** [waveforms/03-width.sp](waveforms/03-width.sp)

| Line | What it does |
| --- | --- |
| 3, 6 | Defines the parameter `wp` and uses it as the PMOS width |
| 11 to 17 | Repeats the sweep for five widths |
| 12, 13 | Changes the parameter, then rebuilds the circuit with it |

![A wider PMOS moves the curve to the right. The NMOS stays at 1 µm.](../../docs/first-lab/inverter-waves/width.svg)

**Read it.** VM rises from 0.838 V at 1 µm to 0.928 V at 6 µm. The steps become smaller. The balance depends on the ratio of strengths, so doubling a wide device moves VM only a little.

> Try it: find the width that puts VM at 0.900 V. Interpolate from the plot, then simulate your answer.

## Experiment 4. Effect of supply voltage

Does the inverter still work when the supply drops?

**Program:** [waveforms/04-supply.sp](waveforms/04-supply.sp)

| Line | What it does |
| --- | --- |
| 10 | Runs a nested sweep. Vin is the inner sweep and Vdd steps through five values |

![Transfer curves for five supplies. Dots mark the switching voltages.](../../docs/first-lab/inverter-waves/supply.svg)

| VDD (V) | VM (V) | VM / VDD | Steepest slope (V/V) |
| --- | --- | --- | --- |
| 0.6 | 0.376 | 0.63 | −11.6 |
| 0.9 | 0.489 | 0.54 | −13.8 |
| 1.2 | 0.605 | 0.50 | −14.2 |
| 1.5 | 0.738 | 0.49 | −13.5 |
| 1.8 | 0.870 | 0.48 | −12.9 |

**Read it.** The gate still switches at 0.6 V. Experiment 9 shows the price, which is speed.

## Experiment 5. Process corners

What happens when manufacturing makes one transistor stronger than the other?

**Program:** [waveforms/05-corner.sp](waveforms/05-corner.sp)

| Line | What it does |
| --- | --- |
| 2 | Loads one corner. The runner replaces `@CORNER@` with tt, ss, ff, sf and fs |

![Five process corners. SF has a strong NMOS and a weak PMOS in these models.](../../docs/first-lab/inverter-waves/corners.svg)

**Read it.** SS and FF keep almost the same VM, because both transistors change together. Their peak currents differ by more than four times. SF and FS upset the balance and move the curve. Other kits may use the opposite letter order, so check before you compare.

## Experiment 6. Effect of temperature

Which changes more with heat: the switching point or the leakage?

**Program:** [waveforms/06-temperature.sp](waveforms/06-temperature.sp)

| Line | What it does |
| --- | --- |
| 3 | Sets the circuit temperature. The runner uses −40, 27 and 100 °C |

![Transfer curve, and supply current on a logarithmic scale.](../../docs/first-lab/inverter-waves/temperature.svg)

| Temperature | VM (V) | Current at Vin = 0 | Current at Vin = 1.8 V | Peak current |
| --- | --- | --- | --- | --- |
| −40 °C | 0.834 | 1.8 pA | 2.9 pA | 13.6 µA |
| 27 °C | 0.870 | 2.0 pA | 323 pA | 27.5 µA |
| 100 °C | 0.910 | 15 pA | 14.1 nA | 43.0 µA |

**Read it.** VM moves by 75 mV in total. Leakage with a high input grows more than 4000 times. That leakage flows through the PMOS, which should be off. A logarithmic axis is the only way to see both currents in one plot.

## Experiment 7. Switching waveforms

How long does each edge take, where does the current go and how much energy does one cycle use?

**Program:** [waveforms/07-switching.sp](waveforms/07-switching.sp)

| Line | What it does |
| --- | --- |
| 4 | Creates the pulse: low, high, delay, rise, fall, width, period |
| 8, 9 | Measures the current into a 10 fF load |
| 13 | Simulates two cycles with a 1 ps step |
| 15, 16 | Measures delay from 0.9 V on the input to 0.9 V on the output |
| 17, 18 | Measures the 90% to 10% and 10% to 90% edge times |
| 19, 20 | Integrates supply power over the second cycle |
| 21 | Lists the harmonics of the output |

![Two cycles. Measure on the second cycle, when start-up effects are over.](../../docs/first-lab/inverter-waves/transient.svg)

![Each output edge, with the load and supply currents below it.](../../docs/first-lab/inverter-waves/edges.svg)

**Read it.** On a falling output the NMOS empties the load, with a peak of 407 µA, and the supply delivers almost nothing. On a rising output the PMOS fills the load with up to 312 µA. The supply delivers 353 µA at its peak. The difference charges the transistors and flows to ground. The output first moves above 1.8 V, to 1.858 V, because the gate-drain capacitance couples the input edge to it.

| Quantity | Reference | Your run |
| --- | --- | --- |
| tPHL, output falls | 47.1 ps |  |
| tPLH, output rises | 55.6 ps |  |
| Fall time, 90% to 10% | 45.7 ps |  |
| Rise time, 10% to 90% | 67.6 ps |  |
| Energy per cycle | 37.7 fJ |  |

![Energy taken from the supply in one cycle, and the odd harmonics of the output.](../../docs/first-lab/inverter-waves/energy-harmonics.svg)

**Calculate.** CV² = 10 fF × (1.8 V)² = 32.4 fJ. The other 5.3 fJ goes to device capacitance and the direct path. The supply pays only when the output rises. At 100 MHz the power is 37.7 fJ × 100 MHz = 3.77 µW. The harmonics follow 1, 1/3, 1/5, as in a square wave.

## Experiment 8. Effect of load

How much slower is the gate when it drives more?

**Program:** [waveforms/08-load.sp](waveforms/08-load.sp)

| Line | What it does |
| --- | --- |
| 11, 12 | Changes the load capacitor to 2, 5, 10, 20 and 40 fF |
| 15, 16 | Measures both delays for each load |

![Falling outputs for five loads, and both delays against load.](../../docs/first-lab/inverter-waves/load.svg)

**Calculate.** From 10 to 40 fF, tPHL grows from 47.1 to 104.6 ps, or 1.92 ps per fF. In the simple model, delay = 0.69 RC. The NMOS then acts like R = 1.92 ps / (0.69 × 1 fF) ≈ 2.8 kΩ. The same sum for tPLH, from 55.6 to 130.9 ps, gives about 3.6 kΩ for the PMOS.

> Try it: predict tPHL at 30 fF from the straight line. Then simulate it. How large is your error?

## Experiment 9. Speed and energy against supply

Why do low-power chips run slowly?

**Program:** [waveforms/09-delay-supply.sp](waveforms/09-delay-supply.sp)

| Line | What it does |
| --- | --- |
| 3 to 5 | Uses one parameter for both the supply and the input height |
| 5 | Uses a 20 ns period so that slow edges can finish |
| 16 to 18 | Measures delay at half of each supply |
| 19, 20 | Integrates power over the second cycle |

![Mean delay and energy per cycle for seven supplies with a 10 fF load.](../../docs/first-lab/inverter-waves/delay-supply.svg)

**Read it.** From 1.8 to 1.0 V the energy falls by 69% and the delay grows 3.4 times. At 0.8 V the delay is 14 times longer. The supply is then close to the threshold voltages, so little drive current remains.

## Experiment 10. Small-signal gain and phase

What does the inverter do to a very small signal when it is held at VM?

**Program:** [waveforms/10-ac.sp](waveforms/10-ac.sp)

| Line | What it does |
| --- | --- |
| 4 | Holds the input at VM and adds a unit AC signal |
| 13 | Sweeps frequency with 30 points per decade |
| 14 | Saves gain in dB and phase in radians |

![Gain and phase for three loads.](../../docs/first-lab/inverter-waves/ac.svg)

| Load | −3 dB bandwidth | Unity-gain frequency |
| --- | --- | --- |
| 5 fF | 893 MHz | 11.57 GHz |
| 10 fF | 478 MHz | 6.10 GHz |
| 25 fF | 200 MHz | 2.54 GHz |

**Read it.** At low frequency the gain is 22.06 dB, or 12.7 times. The phase is 180° because the gate inverts. More load lowers the bandwidth but not the low-frequency gain. AC analysis uses a straight-line model around VM. It does not show the limits at 0 V and 1.8 V.

## Experiment 11. Noise

How much noise do the transistors add by themselves?

**Program:** [waveforms/11-noise.sp](waveforms/11-noise.sp)

| Line | What it does |
| --- | --- |
| 11 | Calculates output noise and refers it back to Vin |
| 12 | Selects the spectrum rather than the integrated total |

![Noise density. Dividing the output noise by the gain gives the input-referred noise.](../../docs/first-lab/inverter-waves/noise.svg)

**Read it.** At 1 kHz the input-referred noise is 1186 nV/√Hz. It falls to 12 nV/√Hz at 100 MHz. The falling part is flicker noise. The flat part is thermal noise. Ngspice can warn that source and drain conductances were reset. Keep that warning with your results.

## Experiment 12. Ring oscillator

How do engineers measure gate delay on a real chip, where no probe is fast enough?

**Program:** [waveforms/12-ring.sp](waveforms/12-ring.sp)

| Line | What it does |
| --- | --- |
| 3 to 7 | Packs the inverter and its 10 fF load into a subcircuit |
| 9 to 13 | Connects five copies in a loop |
| 15, 19 | Starts from chosen voltages instead of a settled state |
| 21 | Measures one period after oscillation has built up |

![Three of the five nodes. Each one switches one gate delay after the node before it.](../../docs/first-lab/inverter-waves/ring.svg)

**Read it.** All nodes first settle near VM, where every inverter is balanced. The balance is unstable and grows into full oscillation after about 1.5 ns.

**Calculate.** An edge must pass through all five stages twice in one period. Delay per stage = 578 ps / (2 × 5) = 57.8 ps, and the frequency is 1.73 GHz. This is slower than Experiment 7 because each stage also drives the gates of the next one.

> Try it: predict the period of a seven-stage ring. Add two inverters and check. Then try six stages and explain the result.

## Draw the inverter layout

A schematic says which devices connect. A layout says where every shape goes. In this section you draw the same 2 µm and 1 µm inverter, check it and measure what the real wires cost.

### Draw, check and simulate

```bash
python3 labs/02-inverter/layout.py
```

Expect `DRC errors: 0`, `circuits match` and `PASS`. The last lines name the layout file for KLayout and a plot. This run needs Magic, Netgen and Ngspice, which `--analog` installs.

![The layout in the order of the program. Ties use the opposite diffusion type to the transistor beside them.](../../docs/first-lab/layouts/inverter-layout.svg)

**Read it.** The gate is where poly crosses diffusion. Width W is measured along the gate and length L across it. Both gates share one strip of poly, which is the input. The purple wire on the right joins both drains, which is the output. Compare each part with Figure 1.

**Program:** [layout/inverter.tcl](layout/inverter.tcl)

| Line | What it does |
| --- | --- |
| 3 to 12 | Defines two helpers. One paints a rectangle and one adds a port |
| 16 | Draws the n-well that holds the PMOS |
| 17 to 19 | Draws both diffusions and the shared gate. 1.00 and 2.00 µm are the widths |
| 22, 23 | Ties the n-well to vdd and the substrate to gnd |
| 26 to 33 | Adds contacts, which are the only links between layers |
| 36 to 41 | Draws the supply, output and input wires |
| 44 to 47 | Names the four ports for the netlist |

### Understand the three checks

| Check | Tool | Question | Reference |
| --- | --- | --- | --- |
| DRC | Magic | Can the factory make these shapes? | 0 errors |
| LVS | Netgen | Is it the circuit in [schematic.spice](layout/schematic.spice)? | 2 devices and 4 nets match |
| Extraction | Magic | Which capacitances did the shapes add? | 0.44 fF on the output wire |

### Compare layout versus schematic

LVS proves that the layout is the circuit you designed. Magic reads the shapes and writes a netlist. Netgen then compares it with the schematic netlist.

![The same four nets in the schematic and in the layout. Follow one colour from port to port.](../../docs/first-lab/layouts/lvs-inverter.svg)

**Read it.** Start at `in`. In the schematic it reaches two gates. In the layout the blue wire meets the blue poly, which crosses both diffusions. Now follow `out`. It joins one side of Xp to one side of Xn in both drawings.

Trace each net yourself and fill in the table.

| Net | In the schematic it joins | In the layout it is made of | Same? |
| --- | --- | --- | --- |
| in | Gates of Xp and Xn | Input wire, one contact, poly strip |  |
| out | Drains of Xp and Xn | Right wire and its contacts |  |
| vdd | Source and body of Xp | Top wire, left PMOS contacts, n-well tie |  |
| gnd | Source and body of Xn | Bottom wire, left NMOS contacts, substrate tie |  |

Netgen sees only these two lists. The first is [schematic.spice](layout/schematic.spice). The second is `extracted.spice` from your run, shown without its area and capacitance values.

```text
Schematic   Xp  out in vdd vdd  pfet_01v8  W=2 L=0.15
            Xn  out in gnd gnd  nfet_01v8  W=1 L=0.15

Layout      X1  out in vdd vdd  pfet_01v8  w=2 l=0.15
            X0  out in gnd gnd  nfet_01v8  w=1 l=0.15
```

Device names may differ. Netgen compares device types, connections, sizes and port names.

### Read the LVS report

Open `lvs.out` in the results folder. Read it from the bottom up. Circuit 1 is the layout and Circuit 2 is the schematic.

```text
Number of devices: 2            |Number of devices: 2
Number of nets: 4               |Number of nets: 4
Netlists match uniquely.
Final result: Circuits match uniquely.
```

1. Read `Final result`. Also check that no line says `Property errors were found`.
2. Compare the device counts. A difference means a missing or extra transistor.
3. Compare the net counts. More nets in the layout suggest an open. Fewer suggest a short.
4. Find `(no matching net)`. It names the net to inspect in KLayout.

### Find the fault

![One correct layout and three faults. Pink marks a net that has no partner in the schematic.](../../docs/first-lab/layouts/lvs-faults.svg)

Copy `inverter.tcl`, make one change, and run `python3 labs/02-inverter/layout.py --script your-copy.tcl`.

| Fault | Change in your copy | DRC | LVS report |
| --- | --- | --- | --- |
| Open | Line 40: `3.88` to `1.60` | 8 errors | 5 nets against 4. `out` has no match |
| Short | Line 41: `0.04` to `0.38` | 0 errors | 3 nets against 4. `in` has no match |
| Wrong width | Line 18: `3.90` to `3.86` | 0 errors | Nets match. Property error: w is 1.96, not 2 |
| Close wires | Line 41: `0.04` to `0.10` | 2 errors | Match |

**Read it.** The short and the wrong width pass DRC, because every shape is legal. Only LVS finds them. The close wires pass LVS, because the circuit is still correct. You need both checks.

### Compare the delays

![Outputs of both circuits with the same input and the same 10 fF load.](../../docs/first-lab/layouts/post-layout.svg)

| Quantity | Schematic | Layout | Change | Your run |
| --- | --- | --- | --- | --- |
| tPHL | 47.1 ps | 50.0 ps | +6% |  |
| tPLH | 55.6 ps | 58.9 ps | +6% |  |
| VM | 0.870 V | 0.870 V | None |  |

**Read it.** The layout is slower because the output must also charge the wire and the drain junctions. VM does not move, because capacitance carries no current in a DC sweep. Extraction here includes capacitance but not wire resistance.

> Try it: change both transistors to half their width. Update `schematic.spice` too. Which result do you expect to change most?

## Characterize the inverter

The experiments above show one curve at a time. This [standard-library Python script](characterize.py) measures them together and adds process, voltage, temperature and mismatch sweeps. It writes one table, `summary.csv`. The [laboratory manual](../../docs/first-lab/first-lab.pdf) covers it in its fifth experiment. Next, [design a NAND gate](../05-nand/README.md).

**Nominal conditions.** TT models, 1.8 V, 27 °C, PMOS 2 µm, NMOS 1 µm, 10 fF load, 100 ps input edges and a 10 ns period. The small-signal analyses bias the input at 0.869827 V.

![Measurement circuit. Vdd supplies the inverter, Vin drives its input and a 10 fF capacitor loads its output.](../../docs/first-lab/inverter-bench.svg)

### Run the nominal case, then the sweeps

Activate `--analog` and start at the repository root. Run one line at a time. Each run creates a fresh folder under `/tmp`. Use `--out` to choose another parent folder.

```bash
python3 labs/02-inverter/characterize.py
python3 labs/02-inverter/characterize.py --sweep --jobs 4
python3 labs/02-inverter/characterize.py --grid --samples 30 --jobs 4
```

`--jobs` sets how many simulations run at once. The results do not depend on it. The last line covers 53 conditions and 30 mismatch samples.

| Analysis | Ngspice command | What to read in `summary.csv` |
| --- | --- | --- |
| Operating point | `op` | `op_out_V`, `op_supply_A` |
| Transfer function | `tf v(out) Vin`, `tf v(out) Vdd` | `tf_V_per_V`, `Rout_ohm`, `supply_tf_V_per_V` |
| DC sweep | `dc Vin 0 1.8 0.001` | `VM_V`, noise margins, leakage and peak current |
| Transient | `tran 5p 20n` | `tPHL_ps`, `tPLH_ps`, rise, fall, energy and power |
| Fourier | `fourier 100meg v(out)` | Harmonic table in `ngspice.log` |
| AC | `ac dec 30 1k 100G` | `gain_dB`, `bandwidth_Hz`, `unity_Hz` |
| Noise | `noise v(out) Vin dec 30 1k 1G` | `input_noise_Vrms`, `output_noise_Vrms` |
| Pole-zero | `pz in 0 out 0 vol pz` | `pole_Hz` |
| Design sweeps | `--sweep` | Width, load, input edge and clock rate |
| PVT | `--grid` | Five corners, three supplies, three temperatures |
| Mismatch | `--samples 30` | Spread of `VM_V` with the `tt_mm` models |

The script stops with `UNVERIFIED` if a measurement is missing. Read the log it names. The nominal AC noise run can print a warning that source and drain conductance were reset. Keep the warning with your results.

Sensitivity analysis (`sens`) is left out. Ngspice 42 pushed these models to invalid dimensions and reported fatal errors.

### Read the DC curve

VIL and VIH are the two inputs where the slope is −1. VOH and VOL are the outputs at those points.

| Quantity | Reference |
| --- | ---: |
| VIL / VOH | 0.744 / 1.748 V |
| VIH / VOL | 0.980 / 0.068 V |
| Low noise margin, VIL − VOL | 0.676 V |
| High noise margin, VOH − VIH | 0.768 V |
| Peak supply current | 27.54 µA |

### Measure delay and energy

Each row changes one condition from nominal.

| Condition | tPHL (ps) | tPLH (ps) | Energy (fJ) | Power (µW) |
| --- | ---: | ---: | ---: | ---: |
| Nominal | 47.1 | 55.6 | 37.7 | 3.77 |
| PMOS width 4 µm | 49.3 | 40.3 | 40.0 | 4.00 |
| NMOS width 2 µm | 31.7 | 57.5 | 39.6 | 3.96 |
| Load 5 fF | 34.8 | 41.8 | 21.0 | 2.10 |
| Load 25 fF | 76.1 | 93.3 | 87.2 | 8.72 |
| Input edge 50 ps | 35.9 | 43.2 | 38.3 | 3.83 |
| Input edge 250 ps | 69.6 | 86.0 | 37.6 | 3.76 |
| Clock 50 MHz | 47.1 | 55.6 | 37.7 | 1.89 |
| Clock 200 MHz | 47.1 | 55.6 | 37.7 | 7.54 |

Charging 10 fF to 1.8 V draws CV² = 32.4 fJ per cycle. The measured 37.7 fJ also includes device capacitance and the current that flows while both transistors conduct. Total harmonic distortion through the ninth harmonic is 42.8%. An ideal square wave gives 42.9%.

### Read the small-signal response

| Quantity | Reference |
| --- | ---: |
| DC gain (`tf`) | -12.67 V/V |
| Gain at 1 kHz (`ac`) | 22.06 dB |
| Output resistance | 30.8 kΩ |
| −3 dB bandwidth (`ac`) | 478.4 MHz |
| Dominant pole (`pz`) | 479.5 MHz |
| Input noise, 1 kHz to 1 GHz | 356 µV rms |

The two gains agree because 12.67 V/V is 22.06 dB. The pole and the bandwidth come from different analyses and agree within 0.3%.

### Compare process, voltage and temperature

These rows use 1.8 V and 27 °C. In these models SF pairs a strong NMOS with a weak PMOS. FS is the reverse. Other kits may use the opposite letter order.

| Corner | VM (V) | tPHL (ps) | tPLH (ps) | Mean delay (ps) |
| --- | ---: | ---: | ---: | ---: |
| TT | 0.870 | 47.1 | 55.6 | 51.3 |
| SS | 0.870 | 54.4 | 69.9 | 62.2 |
| FF | 0.869 | 40.1 | 46.3 | 43.2 |
| SF | 0.758 | 39.5 | 71.9 | 55.7 |
| FS | 0.997 | 55.0 | 44.4 | 49.7 |

Across all 45 combinations:

| Result | Lowest | Highest |
| --- | --- | --- |
| VM (V) | 0.641 (SF, 1.62 V, −40 °C) | 1.026 (FS, 1.8 V, 100 °C) |
| Mean delay (ps) | 43.2 (FF, 1.8 V, −40 °C) | 79.6 (SS, 1.62 V, −40 °C) |
| Energy per cycle (fJ) | 30.2 (FF, 1.62 V, −40 °C) | 40.3 (FS, 1.8 V, 100 °C) |

The slowest point is cold. At this low supply, the higher threshold voltage at −40 °C outweighs the better carrier mobility.

Thirty mismatch samples gave a mean VM of 0.8693 V and a sample standard deviation of 6.9 mV. This is enough to see the spread. It cannot support a yield claim.

All values come from one Ngspice 42 schematic run without layout parasitics. Use them for comparison, never as pass limits.

> Which measurement changes most between TT and SS: the switching voltage or the delay? Explain why.

## Use the inverter in a design

The earlier experiments use an ideal input edge and a fixed load. In a chip, one gate drives another. This program builds every stage from real inverters. It answers two design questions in 12 simulations.

```bash
python3 labs/02-inverter/analyze.py
```

### Which PMOS width is best?

Each stage drives four copies of itself. The delay of this stage is the fan-out-of-4 delay, or FO4. Designers use it to compare speeds between processes.

![Fan-out-of-4 delay against PMOS width. The axis starts at 40 ps.](../../docs/first-lab/analysis/ratio.svg)

| PMOS width | tPHL | tPLH | Mean | Your mean |
| --- | --- | --- | --- | --- |
| 1 µm | 55.0 ps | 72.0 ps | 63.5 ps |  |
| 1.5 µm | 54.4 ps | 64.0 ps | 59.2 ps |  |
| 2 µm | 56.8 ps | 62.7 ps | 59.7 ps |  |
| 2.5 µm | 59.3 ps | 62.2 ps | 60.7 ps |  |
| 3 µm | 62.3 ps | 62.6 ps | 62.5 ps |  |
| 4 µm | 68.4 ps | 64.8 ps | 66.6 ps |  |

**Read it.** A wider PMOS pulls up faster, but it also loads the stage before it. The edges are equal near 3 µm. The mean delay is lowest near 1.5 µm. The minimum is very flat: 1.5, 2 and 2.5 µm differ by less than 3%. Equal edges and the highest speed are two different goals.

### How do you drive a large load?

One small inverter must drive a load equal to 256 inverters. Add stages between them and make each one larger by the same step.

![Total delay against the number of stages, from two stages upward.](../../docs/first-lab/analysis/chain.svg)

| Stages | Step size | Total delay | Your run |
| --- | --- | --- | --- |
| 1 | 256 | 2198 ps |  |
| 2 | 16 | 359 ps |  |
| 3 | 6.35 | 246 ps |  |
| 4 | 4 | 226 ps |  |
| 5 | 3.03 | 227 ps |  |
| 6 | 2.52 | 237 ps |  |

**Calculate.** With N stages the step is 256^(1/N). A common rule asks for a step near 4, so N = ln 256 / ln 4 = 4.

**Read it.** The simulation agrees with the rule. Four stages are almost ten times faster than one. Five stages give the same delay but use more area and power. Clock trees and output pads use this method.

## Check your understanding

### Common mistakes

| What you see | Likely cause | What to do |
| --- | --- | --- |
| Every curve in a sweep is identical | The parameter changed but the circuit was not rebuilt | Add `reset` after `alterparam` |
| The supply current is negative | Ngspice counts current into the source | Plot `-i(Vdd)` |
| No oscillation | An even number of stages, or a settled start | Use an odd number, `.ic` and `uic` |
| A delay measurement fails | The output never crossed the level | Plot the waveform and extend the run |
| A capacitor of 10 behaves strangely | The unit is missing, so it means 10 farads | Write `10f` |

### Viva questions

1. Why does a static CMOS inverter draw almost no current with a steady valid input?
2. In which region is the gain largest, and why?
3. Why is the PMOS usually wider than the NMOS?
4. What limits the noise margin when VM is lower than half the supply?
5. Which doubles the switching power: doubling the load or doubling the supply?
6. Why does the supply deliver no load energy when the output falls?
7. Why does delay rise sharply near 0.8 V?
8. Why must a ring oscillator have an odd number of inverters?
9. Can a layout pass DRC and fail LVS?
10. The layout has one net fewer than the schematic. What do you look for first?
11. Why is a PMOS three times as wide as the NMOS not the fastest choice?

### Answers

1. One transistor is off at each valid level, so no direct path exists. Only leakage flows.
2. Region C. Both transistors are saturated and have a high output resistance.
3. Holes move more slowly than electrons. Extra width brings the rising edge closer to the falling edge.
4. The low margin. VIL moves down with VM, so less noise is allowed on a low input.
5. Doubling the load nearly doubles it. Doubling the supply raises CV² four times.
6. The load already holds its charge. The NMOS moves that charge to ground.
7. The gate voltage is only slightly above the threshold, so the drive current is very small.
8. An odd loop has no stable logic state. An even loop can settle with alternate highs and lows.
9. Yes. DRC checks only shapes. A short between `in` and `out` can have legal shapes.
10. A short. Two schematic nets have become one in the layout.
11. It makes the edges equal, but its larger gate slows the stage that drives it.

### Lab record

| Experiment | My prediction | Measured | Reference | Reason for any difference |
| --- | --- | --- | --- | --- |
| 2. VM |  |  | 0.870 V |  |
| 2. Smaller noise margin |  |  | 0.676 V |  |
| 7. tPHL, tPLH |  |  | 47.1, 55.6 ps |  |
| 7. Energy per cycle |  |  | 37.7 fJ |  |
| 8. NMOS resistance |  |  | 2.8 kΩ |  |
| 10. Bandwidth, 10 fF |  |  | 478 MHz |  |
| 12. Delay per stage |  |  | 57.8 ps |  |
| Design. Best PMOS width |  |  | About 1.5 µm |  |
| Design. Best number of stages |  |  | 4 |  |
| Layout. tPHL, tPLH |  |  | 50.0, 58.9 ps |  |
