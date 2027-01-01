# Silicon Craft VLSI | Draw the 2 um / 1 um SKY130A inverter in Magic.
# paint <x1> <y1> <x2> <y2> <layer> draws one rectangle. Sizes are in micrometres.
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
load inverter -silent

# 1. Transistors. Poly crossing diffusion makes a gate, 0.15 um long.
paint_um -0.47  1.72  0.62  4.70 nwell
paint_um -0.29  0.00  0.44  1.00 ndiff
paint_um -0.29  1.90  0.44  3.90 pdiff
paint_um  0.00 -0.13  0.15  4.03 poly

# 2. Body ties. They fix the well and the substrate to the supplies.
paint_um -0.29  4.23  0.44  4.52 nsubdiff
paint_um -0.29 -0.62  0.44 -0.33 psubdiff

# 3. Contacts from diffusion and poly up to local interconnect.
paint_um -0.23  0.10 -0.06  0.90 ndiffc
paint_um  0.21  0.10  0.38  0.90 ndiffc
paint_um -0.23  2.00 -0.06  3.80 pdiffc
paint_um  0.21  2.00  0.38  3.80 pdiffc
paint_um -0.17  4.29  0.32  4.46 nsubdiffcont
paint_um -0.17 -0.56  0.32 -0.39 psubdiffcont
paint_um -0.27  1.28  0.00  1.61 poly
paint_um -0.22  1.36 -0.05  1.53 polycont

# 4. Wires in local interconnect.
paint_um -0.23 -0.56 -0.06  0.98 li
paint_um -0.29 -0.56  0.44 -0.39 li
paint_um -0.23  1.92 -0.06  4.46 li
paint_um -0.29  4.29  0.44  4.46 li
paint_um  0.21  0.02  0.38  3.88 li
paint_um -0.55  1.36  0.04  1.53 li

# 5. Ports. The names must match the schematic.
port_um -0.55  1.36 -0.38  1.53 in  1 signal
port_um  0.21  1.36  0.38  1.53 out 2 signal
port_um -0.29  4.29 -0.20  4.46 vdd 3 power
port_um -0.29 -0.56 -0.20 -0.39 gnd 4 ground
