SHELL := /bin/bash
.SHELLFLAGS := -eo pipefail -c
RTL := rtl/aes128.v
TOP := aes128
TB := tb/bench.sv
.PHONY: verify vectors sim verilator synth gate clean wave
verify: sim verilator gate
	@grep '^PASS' build/rtl.log > build/check.txt
	@for log in verilator gate; do grep '^PASS' build/$$log.log | diff -u build/check.txt -; done
	@cat build/workload.txt build/check.txt > build/summary.txt
	@echo "PASS Icarus RTL, Verilator and synthesized netlist agree" | tee -a build/summary.txt

vectors:
	@mkdir -p build
	python3 scripts/reference.py $(TRACE) | tee build/workload.txt

sim: vectors
	iverilog -g2012 -s bench -o build/rtl $(RTL) $(TB)
	vvp build/rtl +trace | tee build/rtl.log

verilator: vectors
	verilator --binary --timing --top-module bench -j 2 -Wno-TIMESCALEMOD --Mdir build/obj $(RTL) $(TB) > build/compile.log
	build/obj/Vbench | tee build/verilator.log

synth:
	@mkdir -p build
	yosys -ql build/yosys.log -p 'read_verilog $(RTL); synth -top $(TOP) -flatten; check -assert; tee -o build/synthesis.txt stat; write_verilog -noattr build/netlist.v'

gate: vectors synth
	iverilog -g2012 -DNETLIST -s bench -o build/gate build/netlist.v $(TB)
	vvp build/gate | tee build/gate.log

wave: sim
	gtkwave -r results/gtkwave.rc build/trace.vcd results/view.gtkw

clean:
	rm -rf build

.PHONY: check required
check: verify
	python3 scripts/check.py
required: vectors
	@mkdir -p build
	python3 scripts/required.py
