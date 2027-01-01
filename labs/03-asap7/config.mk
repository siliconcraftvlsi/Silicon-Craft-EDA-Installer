# ORFS configuration. Call through make -C labs asap7.
export PLATFORM = asap7
export DESIGN_NAME = counter
export DESIGN_NICKNAME = counter
LAB_DIR := $(dir $(abspath $(DESIGN_CONFIG)))
export VERILOG_FILES = $(abspath $(LAB_DIR)/../../examples/counter/counter.v)
export SDC_FILE = $(LAB_DIR)counter.sdc
export DIE_AREA = 0 0 10.8 10.8
export CORE_AREA = 1.08 1.08 9.72 9.72
export PLACE_DENSITY = 0.35
