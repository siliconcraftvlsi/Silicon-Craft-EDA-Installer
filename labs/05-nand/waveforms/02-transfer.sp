* 02 Transfer curves: one input moves, then both move together
.lib "@MODELS@" tt
.include nand2.spice
Vdd vdd 0 1.8
Vin in 0 0
X1 in  vdd outa vdd 0 nand2
X2 vdd in  outb vdd 0 nand2
X3 in  in  outc vdd 0 nand2
.control
set wr_singlescale
set wr_vecnames
dc Vin 0 1.8 0.002
wrdata transfer.dat v(outa) v(outb) v(outc)
meas dc vm_a when v(outa)=v(in)
meas dc vm_b when v(outb)=v(in)
meas dc vm_both when v(outc)=v(in)
quit
.endc
.end
