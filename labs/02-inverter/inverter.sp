Silicon Craft VLSI - SKY130 inverter DC transfer
.lib "@MODELS@" tt
Vdd vdd 0 1.8
Vin in 0 0
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W=@WIDTH@ L=0.15
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
.control
dc Vin 0 1.8 0.01
set wr_singlescale
set wr_vecnames
wrdata transfer.dat v(out)
meas dc high find v(out) at=0
meas dc low find v(out) at=1.8
meas dc crossing when v(out)=v(in) cross=1
quit
.endc
.end
