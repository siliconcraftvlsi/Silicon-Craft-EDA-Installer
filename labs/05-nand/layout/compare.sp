* Schematic NAND against the NAND extracted from the layout
.lib "@MODELS@" tt
.include schematic.spice
.include layout.spice
Vdd vdd 0 1.8
Vin in 0 PULSE(0 1.8 1n 100p 100p 4.9n 10n)
* Each circuit is used twice: once for input a and once for input b.
X1 in  vdd scha vdd 0 nand2
X2 vdd in  schb vdd 0 nand2
X3 in  vdd laya vdd 0 nand2_layout
X4 vdd in  layb vdd 0 nand2_layout
C1 scha 0 10f
C2 schb 0 10f
C3 laya 0 10f
C4 layb 0 10f
.control
set wr_singlescale
set wr_vecnames
tran 1p 20n
wrdata compare.dat v(in) v(scha) v(laya)
meas tran sch_tPHL_a trig v(in) val=0.9 rise=2 targ v(scha) val=0.9 fall=2
meas tran sch_tPLH_a trig v(in) val=0.9 fall=2 targ v(scha) val=0.9 rise=2
meas tran sch_tPHL_b trig v(in) val=0.9 rise=2 targ v(schb) val=0.9 fall=2
meas tran sch_tPLH_b trig v(in) val=0.9 fall=2 targ v(schb) val=0.9 rise=2
meas tran lay_tPHL_a trig v(in) val=0.9 rise=2 targ v(laya) val=0.9 fall=2
meas tran lay_tPLH_a trig v(in) val=0.9 fall=2 targ v(laya) val=0.9 rise=2
meas tran lay_tPHL_b trig v(in) val=0.9 rise=2 targ v(layb) val=0.9 fall=2
meas tran lay_tPLH_b trig v(in) val=0.9 fall=2 targ v(layb) val=0.9 rise=2
quit
.endc
.end
