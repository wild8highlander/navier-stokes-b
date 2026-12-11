# Makefile - the orchestration of the b-bridge module.
#
#   make            verify + export + manifest (the fast path)
#   make studies    re-run the study scripts (minutes to hours; DNS)
#   make figures    regenerate the figures from the pinned protocols
#   make serve      local preview of the web front-end
#   make package    build research_b_bridge_v3.zip
#
PY      ?= python3
CODE    := code
ENGINE  := engine
DATA    := data
WEB     := web
ROOT    := .

.PHONY: all verify studies studies-fast export figures manifest selftest serve package clean help

help:
	@sed -n '2,9p' Makefile

# the order matters: export writes web/data/bundle.*, manifest hashes
# the result, verify then checks the manifest against the files.
all: export manifest verify
	@echo "--- b-bridge: exported, manifested and verified ---"

verify:
	@cd $(ENGINE) && $(PY) bb_cli.py verify

selftest:
	@cd $(ENGINE) && $(PY) bb_cli.py selftest

# the cheap studies (seconds); the DNS ones are run by "make studies"
studies-fast:
	@cd $(CODE) && $(PY) 10_error_budget.py && cp p10j_error_budget.json ../$(DATA)/

# the full ladder (hours on a slow machine, ~65 min on a fast one)
studies:
	@cd $(CODE) && $(PY) 01_audit_kappa.py
	@cd $(CODE) && $(PY) 02_b_response_experiment.py && cp p2b_b_response.json ../$(DATA)/
	@cd $(CODE) && $(PY) 03_joint_universality.py && cp p3c_joint_universality.json ../$(DATA)/
	@cd $(CODE) && $(PY) 04_dns_unified_functional.py && cp p4d_dns_functional.json ../$(DATA)/
	@cd $(CODE) && $(PY) 05_filter_scaling.py && cp p5e_filter_scaling.json ../$(DATA)/
	@cd $(CODE) && $(PY) 06_dynamic_b_procedure.py && cp p6f_dynamic_b_procedure.json ../$(DATA)/
	@cd $(CODE) && $(PY) 07_ensemble_robustness.py && cp p7g_ensemble_robustness.json ../$(DATA)/
	@cd $(CODE) && $(PY) 08_multistream_ensemble.py && cp p8h_multistream.json ../$(DATA)/
	@cd $(CODE) && $(PY) 09_viscosity_ladder.py && cp p9i_viscosity_ladder.json ../$(DATA)/
	@cd $(CODE) && $(PY) 10_error_budget.py && cp p10j_error_budget.json ../$(DATA)/
	@cd $(CODE) && $(PY) 11_b_response_filter_axis.py && cp p11k_b_response_filter_axis.json ../$(DATA)/
	@cd $(CODE) && $(PY) 12_stream_extension.py && cp p12l_stream_extension.json ../$(DATA)/

figures:
	@cd $(CODE) && $(PY) make_figures.py --all

export:
	@cd $(ENGINE) && $(PY) bb_cli.py export

manifest:
	@cd $(ENGINE) && $(PY) bb_cli.py manifest --build

serve:
	@cd $(WEB) && $(PY) -m http.server 8765

package: all
	@cd .. && zip -qr research_b_bridge_v3.zip research_b_bridge -x "*/cache/*" -x "*/__pycache__/*" -x "*.pyc"
	@ls -lh ../research_b_bridge_v3.zip

clean:
	@rm -rf $(CODE)/__pycache__ $(ENGINE)/__pycache__ $(WEB)/data/bundle.js
