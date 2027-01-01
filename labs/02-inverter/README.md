# SKY130 inverter simulation

[Printable user manual](../../manuals/02-inverter.pdf) · [All labs](../README.md)

[SPICE template](inverter.sp) · [Sweep program](sweep.py)

## Design a CMOS inverter experiment

Measure how PMOS width changes the voltage at which a CMOS inverter has equal input and output voltages. Hold the supply, NMOS geometry, model corner and temperature constant. This lab uses a DC sweep, so it measures switching voltage rather than propagation delay.

### Reconstruct the circuit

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

The intersection with the equal-voltage line defines the switching point. The sample spacing is 10 mV, and Ngspice interpolates the crossing between adjacent samples.

| Simulation at 27 °C | Output at 0 V input | Crossing |
| --- | --- | --- |
| 2 µm PMOS | 1.8 V | 0.869827 V |
| 4 µm PMOS | 1.8 V | 0.905816 V |

The change is 0.905816 minus 0.869827 V, or about 35.99 mV. Each run ended near 0 V output at 1.8 V input. This result is specific to this sizing, bias and process corner.

### Extend the experiment

Copy one generated deck into a new directory. Change only the NMOS width to 2 µm and predict the direction of the shift. Run ngspice -n -b inverter.sp there and compare the crossing with the original. Record the two geometries and supply voltage.

> Submit both original transfer curves, your new value and a short explanation based on the competing pull-up and pull-down currents.
