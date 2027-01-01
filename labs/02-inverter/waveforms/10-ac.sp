* 10 Small-signal gain and phase
.lib "@MODELS@" tt
Vdd vdd 0 1.8
Vin in 0 DC 0.869827 AC 1
Xp out in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
Xn out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
Cl out 0 10f
.control
set wr_singlescale
set wr_vecnames
foreach c 5 10 25
  alter Cl = {$c}f
  ac dec 30 10k 100G
  wrdata ac-{$c}.dat vdb(out) vp(out)
end
quit
.endc
.end
