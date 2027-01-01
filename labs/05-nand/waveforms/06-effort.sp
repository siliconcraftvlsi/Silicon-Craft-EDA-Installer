* 06 Logical effort: inverter and NAND chains with a fan-out of 1, 2, 4 and 8
.lib "@MODELS@" tt
.subckt inv in out vdd size=1
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15 m={size}
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15 m={size}
.ends
* Input a switches. Input b stays high.
.subckt nand in out vdd size=1
Xpa out in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15 m={size}
Xpb out vdd vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15 m={size}
Xnb out vdd mid 0 sky130_fd_pr__nfet_01v8 W=2 L=0.15 m={size}
Xna mid in 0 0 sky130_fd_pr__nfet_01v8 W=2 L=0.15 m={size}
.ends
Vdd vdd 0 1.8
Vin in 0 PULSE(0 1.8 1n 50p 50p 1.95n 4n)
* Each stage is h times larger than the one before. Stage 3 is measured.
Xinv1_1 in inv1_1 vdd inv size=1
Xinv1_2 inv1_1 inv1_2 vdd inv size=1
Xinv1_3 inv1_2 inv1_3 vdd inv size=1
Xinv1_4 inv1_3 inv1_4 vdd inv size=1
Xinv2_1 in inv2_1 vdd inv size=1
Xinv2_2 inv2_1 inv2_2 vdd inv size=2
Xinv2_3 inv2_2 inv2_3 vdd inv size=4
Xinv2_4 inv2_3 inv2_4 vdd inv size=8
Xinv4_1 in inv4_1 vdd inv size=1
Xinv4_2 inv4_1 inv4_2 vdd inv size=4
Xinv4_3 inv4_2 inv4_3 vdd inv size=16
Xinv4_4 inv4_3 inv4_4 vdd inv size=64
Xinv8_1 in inv8_1 vdd inv size=1
Xinv8_2 inv8_1 inv8_2 vdd inv size=8
Xinv8_3 inv8_2 inv8_3 vdd inv size=64
Xinv8_4 inv8_3 inv8_4 vdd inv size=512
Xnand1_1 in nand1_1 vdd nand size=1
Xnand1_2 nand1_1 nand1_2 vdd nand size=1
Xnand1_3 nand1_2 nand1_3 vdd nand size=1
Xnand1_4 nand1_3 nand1_4 vdd nand size=1
Xnand2_1 in nand2_1 vdd nand size=1
Xnand2_2 nand2_1 nand2_2 vdd nand size=2
Xnand2_3 nand2_2 nand2_3 vdd nand size=4
Xnand2_4 nand2_3 nand2_4 vdd nand size=8
Xnand4_1 in nand4_1 vdd nand size=1
Xnand4_2 nand4_1 nand4_2 vdd nand size=4
Xnand4_3 nand4_2 nand4_3 vdd nand size=16
Xnand4_4 nand4_3 nand4_4 vdd nand size=64
Xnand8_1 in nand8_1 vdd nand size=1
Xnand8_2 nand8_1 nand8_2 vdd nand size=8
Xnand8_3 nand8_2 nand8_3 vdd nand size=64
Xnand8_4 nand8_3 nand8_4 vdd nand size=512
.control
tran 1p 4.8n
meas tran inv1_f trig v(inv1_2) val=0.9 rise=1 targ v(inv1_3) val=0.9 fall=1
meas tran inv1_r trig v(inv1_2) val=0.9 fall=1 targ v(inv1_3) val=0.9 rise=1
meas tran inv2_f trig v(inv2_2) val=0.9 rise=1 targ v(inv2_3) val=0.9 fall=1
meas tran inv2_r trig v(inv2_2) val=0.9 fall=1 targ v(inv2_3) val=0.9 rise=1
meas tran inv4_f trig v(inv4_2) val=0.9 rise=1 targ v(inv4_3) val=0.9 fall=1
meas tran inv4_r trig v(inv4_2) val=0.9 fall=1 targ v(inv4_3) val=0.9 rise=1
meas tran inv8_f trig v(inv8_2) val=0.9 rise=1 targ v(inv8_3) val=0.9 fall=1
meas tran inv8_r trig v(inv8_2) val=0.9 fall=1 targ v(inv8_3) val=0.9 rise=1
meas tran nand1_f trig v(nand1_2) val=0.9 rise=1 targ v(nand1_3) val=0.9 fall=1
meas tran nand1_r trig v(nand1_2) val=0.9 fall=1 targ v(nand1_3) val=0.9 rise=1
meas tran nand2_f trig v(nand2_2) val=0.9 rise=1 targ v(nand2_3) val=0.9 fall=1
meas tran nand2_r trig v(nand2_2) val=0.9 fall=1 targ v(nand2_3) val=0.9 rise=1
meas tran nand4_f trig v(nand4_2) val=0.9 rise=1 targ v(nand4_3) val=0.9 fall=1
meas tran nand4_r trig v(nand4_2) val=0.9 fall=1 targ v(nand4_3) val=0.9 rise=1
meas tran nand8_f trig v(nand8_2) val=0.9 rise=1 targ v(nand8_3) val=0.9 fall=1
meas tran nand8_r trig v(nand8_2) val=0.9 fall=1 targ v(nand8_3) val=0.9 rise=1
quit
.endc
.end
