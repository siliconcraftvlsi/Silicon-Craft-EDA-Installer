* 07 Process corners: delay of input a, switching voltage, energy and leakage
.lib "@MODELS@" @CORNER@
.include nand2.spice
.option gmin=1e-15
Vdd vdd 0 1.8
Vin in 0 PULSE(0 1.8 1n 100p 100p 4.9n 10n)
X1 in vdd out vdd 0 nand2
C1 out 0 10f
.control
tran 1p 20n
meas tran tphl trig v(in) val=0.9 rise=2 targ v(out) val=0.9 fall=2
meas tran tplh trig v(in) val=0.9 fall=2 targ v(out) val=0.9 rise=2
meas tran charge integ i(Vdd) from=10n to=20n
dc Vin 0 1.8 0.002
meas dc vm when v(out)=v(in)
meas dc leak find i(Vdd) at=1.8
quit
.endc
.end
