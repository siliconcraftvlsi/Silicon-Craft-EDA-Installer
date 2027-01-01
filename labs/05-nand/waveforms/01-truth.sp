* 01 Truth table as a waveform
.lib "@MODELS@" tt
.include nand2.spice
Vdd vdd 0 1.8
* a is the slow input and b the fast one: 00, 01, 10, 11.
Va a 0 PULSE(0 1.8 10n 100p 100p 9.9n 20n)
Vb b 0 PULSE(0 1.8 5n 100p 100p 4.9n 10n)
X1 a b out vdd 0 nand2
C1 out 0 10f
.control
set wr_singlescale
set wr_vecnames
tran 5p 20n
wrdata truth.dat v(a) v(b) v(out)
meas tran y00 find v(out) at=2.5n
meas tran y01 find v(out) at=7.5n
meas tran y10 find v(out) at=12.5n
meas tran y11 find v(out) at=17.5n
quit
.endc
.end
