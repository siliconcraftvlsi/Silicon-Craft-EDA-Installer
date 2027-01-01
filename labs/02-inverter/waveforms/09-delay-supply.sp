* 09 Delay and energy against supply voltage
.lib "@MODELS@" tt
.param vs=1.8
Vdd vdd 0 {vs}
Vin in 0 PULSE(0 {vs} 1n 100p 100p 9.9n 20n)
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
Cl out 0 10f
.control
set wr_singlescale
set wr_vecnames
foreach v 0.8 0.9 1.0 1.2 1.4 1.6 1.8
  alterparam vs = $v
  reset
  tran 5p 40n
  let half = $v/2
  meas tran tPHL trig v(in) val=half rise=2 targ v(out) val=half fall=2
  meas tran tPLH trig v(in) val=half fall=2 targ v(out) val=half rise=2
  let power = -$v*i(Vdd)
  meas tran energy integ power from=20n to=40n
end
quit
.endc
.end
