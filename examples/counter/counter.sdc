# SKY130A core contract. Time in ns, port load in pF.
create_clock -name clk -period $::env(CLOCK_PERIOD) [get_ports clk]
set_clock_uncertainty -setup 0.10 [get_clocks clk]
set_clock_uncertainty -hold 0.025 [get_clocks clk]
set_clock_transition 0.05 [get_clocks clk]
# rst is synchronous. Both setup and hold are timed.
set_input_delay -clock clk -min 0.50 [get_ports rst]
set_input_delay -clock clk -max 2.00 [get_ports rst]
set_input_transition 0.05 [get_ports rst]
set_output_delay -clock clk -min -0.05 [all_outputs]
set_output_delay -clock clk -max 2.00 [all_outputs]
set_load 0.010 [all_outputs]
