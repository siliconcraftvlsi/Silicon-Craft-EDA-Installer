* 01 Transistor curves and load lines
.lib "@MODELS@" tt
Vdd vdd 0 1.8
Vin in 0 0
Vout out 0 0
* Zero-volt sources Vmp and Vmn measure the two drain currents.
Xp dp in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Vmp dp out 0
Vmn out dn 0
Xn dn in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
.control
set wr_singlescale
set wr_vecnames
dc Vout 0 1.8 0.01 Vin 0 1.8 0.3
wrdata family.dat i(Vmn) i(Vmp)
dc Vout 0 1.8 0.01 Vin 0.6 1.2 0.15
wrdata loadline.dat i(Vmn) i(Vmp)
quit
.endc
.end
