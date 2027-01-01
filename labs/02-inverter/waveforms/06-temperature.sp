* 06 Effect of temperature, @TEMP@ degrees C
.lib "@MODELS@" tt
.temp @TEMP@
Vdd vdd 0 1.8
Vin in 0 0
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
.control
set wr_singlescale
set wr_vecnames
dc Vin 0 1.8 0.005
wrdata temp_@TEMP@.dat v(out) i(Vdd)
meas dc VM when v(out)=v(in)
quit
.endc
.end
