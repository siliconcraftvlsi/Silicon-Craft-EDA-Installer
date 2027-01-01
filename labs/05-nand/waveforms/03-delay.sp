* 03 Delay from each input, with the 2 um / 1 um inverter as reference
.lib "@MODELS@" tt
.include nand2.spice
Vdd vdd 0 1.8
Vin in 0 PULSE(0 1.8 1n 100p 100p 4.9n 10n)
X1 in  vdd outa vdd 0 nand2
X2 vdd in  outb vdd 0 nand2
Xp outi in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xn outi in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
C1 outa 0 10f
C2 outb 0 10f
C3 outi 0 10f
.control
set wr_singlescale
set wr_vecnames
tran 1p 20n
wrdata delay.dat v(in) v(outa) v(outb) v(outi)
meas tran tphl_a trig v(in) val=0.9 rise=2 targ v(outa) val=0.9 fall=2
meas tran tplh_a trig v(in) val=0.9 fall=2 targ v(outa) val=0.9 rise=2
meas tran tphl_b trig v(in) val=0.9 rise=2 targ v(outb) val=0.9 fall=2
meas tran tplh_b trig v(in) val=0.9 fall=2 targ v(outb) val=0.9 rise=2
meas tran tphl_inv trig v(in) val=0.9 rise=2 targ v(outi) val=0.9 fall=2
meas tran tplh_inv trig v(in) val=0.9 fall=2 targ v(outi) val=0.9 rise=2
quit
.endc
.end
