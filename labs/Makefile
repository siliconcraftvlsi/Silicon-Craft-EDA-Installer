SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.NOTPARALLEL:
OUT := $(CURDIR)/build
DUT := ../examples/counter
RTL := $(DUT)/counter.v
TB := $(DUT)/counter_tb.sv
ORFS_OUT := $(OUT)/orfs
ASAP := $(ORFS_OUT)/results/asap7/counter/base
JOBS := $(or $(SC_JOBS),1)
PY := /usr/bin/python3
IVERILOG := iverilog -g2012 -s counter_tb -Pcounter_tb.HALF_NS=10
.PHONY: help all rtl synth inverter asap7 sky130 gcd inspect asap7-drc
help:
	@echo 'make -C labs {rtl|synth|inverter|asap7|asap7-drc|sky130|gcd|inspect|all}'
all: rtl synth inverter asap7 sky130 inspect

rtl:
	mkdir -p $(OUT)/rtl
	$(IVERILOG) -o $(OUT)/rtl/sim $(RTL) $(TB)
	cd $(OUT)/rtl && vvp ./sim +trace
	verilator --lint-only $(RTL)

synth:
	mkdir -p $(OUT)/rtl
	yosys -q -l $(OUT)/rtl/synthesis.log -p 'read_verilog $(RTL); synth -top counter; check -assert; stat; write_json $(OUT)/rtl/counter.json'
	test -s $(OUT)/rtl/counter.json

inverter:
	@test -f "$(SKY130A)/libs.tech/ngspice/sky130.lib.spice" || { echo 'Activate --analog first'; exit 1; }
	$(PY) 02-inverter/sweep.py "$(SKY130A)" "$(OUT)/inverter"

asap7 asap7-drc:
	@test -f "$(ORFS_ROOT)/flow/Makefile" || { echo 'Activate --physical first'; exit 1; }
	mkdir -p $(ORFS_OUT)
	PATH="$(SC_EDA_ROOT)/python/bin:$$PATH" $(MAKE) -C "$(ORFS_ROOT)/flow" \
	    DESIGN_CONFIG="$(CURDIR)/03-asap7/config.mk" WORK_HOME="$(ORFS_OUT)" \
	    OPENROAD_EXE="$(SC_EDA_ROOT)/openroad/bin/openroad" YOSYS_EXE="$(SC_EDA_ROOT)/oss/bin/yosys" \
	    PYTHON_EXE="$(SC_EDA_ROOT)/python/bin/python3" NUM_CORES="$(JOBS)" SYNTH_USE_SYN=0 $(if $(filter asap7-drc,$@),drc,all)
	@if [[ "$@" == asap7-drc ]]; then cat $(ORFS_OUT)/reports/asap7/counter/base/6_drc_count.rpt; fi
	test -s $(ASAP)/6_final.gds
	$(IVERILOG) -o $(OUT)/asap7-sim \
	    "$(ASAP7_PLATFORM)"/verilog/stdcell/*_RVT_TT_*.v $(ASAP)/6_final.v $(TB)
	vvp $(OUT)/asap7-sim

sky130:
	@command -v sc-openlane >/dev/null || { echo 'Activate --openlane first'; exit 1; }
	mkdir -p $(OUT)
	project=$$(mktemp -d "$(OUT)/sky130.XXXXXXXX"); \
	    cp $(RTL) $(DUT)/config.json $(DUT)/counter.sdc "$$project/"; \
	    sc-openlane "$$project/config.json" -j "$(JOBS)"; \
	    final=$$(realpath "$$project"/runs/*/final); \
	    $(PY) 04-sky130/check.py "$$final"; \
	    lib="$(SKY130A)/libs.ref/sky130_fd_sc_hd/verilog"; \
	    $(IVERILOG) -DFUNCTIONAL '-DUNIT_DELAY=#1' \
	        -o "$$project/sim" "$$lib/primitives.v" "$$lib/sky130_fd_sc_hd.v" "$$final/nl/counter.nl.v" $(TB); \
	    vvp "$$project/sim"; \
	    ln -sfnT "$$final" "$(OUT)/sky130-final"

inspect:
	"$(SC_EDA_ROOT)/python/bin/python3" inspect_gds.py counter \
	    $(ASAP)/6_final.gds $(OUT)/sky130-final/gds/counter.gds

gcd:
	mkdir -p $(OUT)/gcd
	cd $(OUT)/gcd && SC_JOBS="$(JOBS)" sc-gcd sky130hd && SC_JOBS="$(JOBS)" sc-gcd asap7
	"$(SC_EDA_ROOT)/python/bin/python3" inspect_gds.py gcd \
	    $(OUT)/gcd/results/{sky130hd,asap7}/gcd/base/6_final.gds
