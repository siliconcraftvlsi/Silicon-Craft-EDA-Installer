* 05 Leakage of the four input states
.lib "@MODELS@" tt
.include nand2.spice
.option gmin=1e-15
Vhigh hi 0 1.8
V00 s00 0 1.8
X00 0 0 out00 s00 0 nand2
V01 s01 0 1.8
X01 0 hi out01 s01 0 nand2
V10 s10 0 1.8
X10 hi 0 out10 s10 0 nand2
V11 s11 0 1.8
X11 hi hi out11 s11 0 nand2
.control
op
let leak_00 = -i(v00)
print leak_00
let leak_01 = -i(v01)
print leak_01
let leak_10 = -i(v10)
print leak_10
let leak_11 = -i(v11)
print leak_11
quit
.endc
.end
