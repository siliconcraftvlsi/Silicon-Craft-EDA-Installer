# Silicon Craft VLSI | Draw the two-input NAND gate in SKY130A. Sizes are in micrometres.
# paint <x1> <y1> <x2> <y2> <layer> draws one rectangle.
proc paint_um {x1 y1 x2 y2 layer} {
    box values ${x1}um ${y1}um ${x2}um ${y2}um
    paint $layer
}
proc port_um {x1 y1 x2 y2 name number use} {
    box values ${x1}um ${y1}um ${x2}um ${y2}um
    label $name center li
    port make $number
    port use $use
}
load nand2 -silent

# 1. Transistors. Gate a is on the left and gate b on the right.
paint_um -0.47  2.72  1.06  5.70 nwell
paint_um -0.29  0.00  0.88  2.00 ndiff
paint_um -0.29  2.90  0.88  4.90 pdiff
paint_um  0.00 -0.13  0.15  5.03 poly
paint_um  0.44 -0.13  0.59  5.03 poly

# 2. Body ties.
paint_um -0.29  5.23  0.88  5.52 nsubdiff
paint_um -0.29 -0.62  0.88 -0.33 psubdiff

# 3. Contacts. The NMOS diffusion between the gates gets none.
paint_um -0.23  0.10 -0.06  1.90 ndiffc
paint_um  0.65  0.10  0.82  1.90 ndiffc
paint_um -0.23  3.00 -0.06  4.80 pdiffc
paint_um  0.21  3.00  0.38  4.80 pdiffc
paint_um  0.65  3.00  0.82  4.80 pdiffc
paint_um -0.17  5.29  0.76  5.46 nsubdiffcont
paint_um -0.17 -0.56  0.76 -0.39 psubdiffcont
paint_um -0.27  2.28  0.00  2.61 poly
paint_um -0.22  2.36 -0.05  2.53 polycont
paint_um  0.59  2.28  0.86  2.61 poly
paint_um  0.64  2.36  0.81  2.53 polycont

# 4. Wires in local interconnect.
paint_um -0.23 -0.56 -0.06  1.98 li
paint_um -0.29 -0.56  0.88 -0.39 li
paint_um -0.23  2.92 -0.06  5.46 li
paint_um  0.65  2.92  0.82  5.46 li
paint_um -0.29  5.29  0.88  5.46 li
paint_um  0.21  1.93  0.38  4.88 li
paint_um  0.21  1.93  0.82  2.10 li
paint_um  0.65  0.02  0.82  2.10 li
paint_um -0.55  2.36  0.04  2.53 li
paint_um  0.55  2.36  1.14  2.53 li

# 5. Ports. The names must match the schematic.
port_um -0.55  2.36 -0.38  2.53 a   1 signal
port_um  0.97  2.36  1.14  2.53 b   2 signal
port_um  0.21  2.36  0.38  2.53 out 3 signal
port_um -0.29  5.29 -0.20  5.46 vdd 4 power
port_um -0.29 -0.56 -0.20 -0.39 gnd 5 ground
