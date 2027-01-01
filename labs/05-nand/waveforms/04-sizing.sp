* 04 Width of the series NMOS: 1, 2 and 3 um. Input a switches
.lib "@MODELS@" tt
Vdd vdd 0 1.8
Vin in 0 PULSE(0 1.8 1n 100p 100p 4.9n 10n)
Xpa1 out1 in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xpb1 out1 vdd vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xnb1 out1 vdd mid1 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
Xna1 mid1 in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
C1 out1 0 10f
Xpa2 out2 in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xpb2 out2 vdd vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xnb2 out2 vdd mid2 0 sky130_fd_pr__nfet_01v8 W=2 L=0.15
Xna2 mid2 in 0 0 sky130_fd_pr__nfet_01v8 W=2 L=0.15
C2 out2 0 10f
Xpa3 out3 in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xpb3 out3 vdd vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xnb3 out3 vdd mid3 0 sky130_fd_pr__nfet_01v8 W=3 L=0.15
Xna3 mid3 in 0 0 sky130_fd_pr__nfet_01v8 W=3 L=0.15
C3 out3 0 10f
.control
set wr_singlescale
set wr_vecnames
tran 1p 20n
wrdata sizing.dat v(in) v(out1) v(out2) v(out3)
meas tran tphl_w1 trig v(in) val=0.9 rise=2 targ v(out1) val=0.9 fall=2
meas tran tplh_w1 trig v(in) val=0.9 fall=2 targ v(out1) val=0.9 rise=2
meas tran tphl_w2 trig v(in) val=0.9 rise=2 targ v(out2) val=0.9 fall=2
meas tran tplh_w2 trig v(in) val=0.9 fall=2 targ v(out2) val=0.9 rise=2
meas tran tphl_w3 trig v(in) val=0.9 rise=2 targ v(out3) val=0.9 fall=2
meas tran tplh_w3 trig v(in) val=0.9 fall=2 targ v(out3) val=0.9 rise=2
quit
.endc
.end
