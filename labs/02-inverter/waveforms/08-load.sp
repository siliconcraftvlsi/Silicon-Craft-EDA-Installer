* 08 Effect of load capacitance
.lib "@MODELS@" tt
Vdd vdd 0 1.8
Vin in 0 PULSE(0 1.8 1n 100p 100p 4.9n 10n)
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
Cl out 0 10f
.control
set wr_singlescale
set wr_vecnames
foreach c 2 5 10 20 40
  alter Cl = {$c}f
  tran 2p 20n
  wrdata load-{$c}.dat v(in) v(out)
  meas tran tPHL trig v(in) val=0.9 rise=2 targ v(out) val=0.9 fall=2
  meas tran tPLH trig v(in) val=0.9 fall=2 targ v(out) val=0.9 rise=2
end
quit
.endc
.end
