* 12 Five-stage ring oscillator
.lib "@MODELS@" tt
.subckt inv in out vdd
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
Cl out 0 10f
.ends
Vdd vdd 0 1.8
X1 n5 n1 vdd inv
X2 n1 n2 vdd inv
X3 n2 n3 vdd inv
X4 n3 n4 vdd inv
X5 n4 n5 vdd inv
* Start from unequal voltages so that the loop begins to oscillate.
.ic v(n5)=0
.control
set wr_singlescale
set wr_vecnames
tran 1p 5n uic
wrdata ring.dat v(n1) v(n2) v(n3) v(n4) v(n5)
meas tran period trig v(n5) val=0.9 rise=3 targ v(n5) val=0.9 rise=4
quit
.endc
.end
