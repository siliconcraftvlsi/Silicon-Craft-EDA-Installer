* 03 Effect of PMOS width
.lib "@MODELS@" tt
.param wp=2
Vdd vdd 0 1.8
Vin in 0 0
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W={wp} L=0.15
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
.control
set wr_singlescale
set wr_vecnames
foreach w 1 2 3 4 6
  alterparam wp = $w
  reset
  dc Vin 0 1.8 0.005
  wrdata wp-{$w}.dat v(out)
  meas dc VM when v(out)=v(in)
end
quit
.endc
.end
