* 07 Switching, load current, delay, energy and harmonics
.lib "@MODELS@" tt
Vdd vdd 0 1.8
Vin in 0 PULSE(0 1.8 1n 100p 100p 4.9n 10n)
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
* Vml measures the current that charges the load.
Vml out load 0
Cl load 0 10f
.control
set wr_singlescale
set wr_vecnames
tran 1p 20n
wrdata switching.dat v(in) v(out) i(Vdd) i(Vml)
meas tran tPHL trig v(in) val=0.9 rise=2 targ v(out) val=0.9 fall=2
meas tran tPLH trig v(in) val=0.9 fall=2 targ v(out) val=0.9 rise=2
meas tran t_fall trig v(out) val=1.62 fall=2 targ v(out) val=0.18 fall=2
meas tran t_rise trig v(out) val=0.18 rise=2 targ v(out) val=1.62 rise=2
let power = -1.8*i(Vdd)
meas tran energy integ power from=10n to=20n
fourier 100meg v(out)
quit
.endc
.end
