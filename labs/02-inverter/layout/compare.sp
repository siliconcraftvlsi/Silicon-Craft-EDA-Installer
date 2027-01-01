* Schematic inverter against the inverter extracted from the layout
.lib "@MODELS@" tt
.include extracted.spice
Vdd vdd 0 1.8
Vin in 0 PULSE(0 1.8 1n 100p 100p 4.9n 10n)
* Schematic: ideal wires and no drawn source or drain area.
Xp sch in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xn sch in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
C1 sch 0 10f
* Layout: drawn junctions and wire capacitance from Magic.
Xlay in lay vdd 0 inverter
C2 lay 0 10f
.control
set wr_singlescale
set wr_vecnames
tran 1p 20n
wrdata compare.dat v(in) v(sch) v(lay)
meas tran sch_tPHL trig v(in) val=0.9 rise=2 targ v(sch) val=0.9 fall=2
meas tran sch_tPLH trig v(in) val=0.9 fall=2 targ v(sch) val=0.9 rise=2
meas tran lay_tPHL trig v(in) val=0.9 rise=2 targ v(lay) val=0.9 fall=2
meas tran lay_tPLH trig v(in) val=0.9 fall=2 targ v(lay) val=0.9 rise=2
dc Vin 0 1.8 0.001
meas dc sch_VM when v(sch)=v(in)
meas dc lay_VM when v(lay)=v(in)
quit
.endc
.end
