# ASAP7 NLDM uses ps and fF. 20,000 ps = 20 ns = 50 MHz.
current_design counter
create_clock -name clk -period 20000 [get_ports clk]
set_clock_uncertainty -setup 100 [get_clocks clk]
set_clock_uncertainty -hold 5 [get_clocks clk]
set_clock_transition 20 [get_clocks clk]
set_input_delay -clock clk -min 500 [get_ports rst]
set_input_delay -clock clk -max 2000 [get_ports rst]
set_input_transition 20 [get_ports rst]
set_output_delay -clock clk -min -5 [all_outputs]
set_output_delay -clock clk -max 2000 [all_outputs]
set_load 1.0 [all_outputs]
