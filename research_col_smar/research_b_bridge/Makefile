# Makefile - the orchestration of the b-bridge module.
#
#   make            verify + export + manifest (the fast path)
#   make studies    re-run the study scripts (minutes to hours; DNS)
#   make studies-atlas  the Era IV audits (No.22-26 + atlas_check; seconds)
#   make gate-g0    the G0 engine gate (No.27; the committed engine must
#                   equal the exact dealiased Leray term; seconds)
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

.PHONY: all verify studies studies-fast studies-v4-dns studies-r7 studies-atlas gate-g0 test export figures manifest selftest serve package check-duplicates clean help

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
	@cd $(CODE) && $(PY) 15_state_conditional_r.py && cp p15o_state_conditional_r.json ../$(DATA)/
	@cd $(CODE) && $(PY) 18_control_b_nulls.py && cp p18r_control_b.json ../$(DATA)/

# the v4 DNS studies (hours); every runner is resumable (--budget SECONDS)
studies-v4-dns:
	@cd $(CODE) && $(PY) 13_resolution_96.py
	@cd $(CODE) && $(PY) 14_stream_campaign.py
	@cd $(CODE) && $(PY) 16_backtransfer_state.py
	@cd $(CODE) && $(PY) 17_cross_method_check.py

# the forced-stationary axis + the natural-forcing study (the R7 ladder,
# resumable via --budget SECONDS); 19 runs in minutes, 20-21 in tens of
# minutes on a fast machine (calibration trajectories at 48^3)
studies-r7:
	@cd $(CODE) && $(PY) 19_forced_stationary.py && cp p19s_forced_stationary.json ../$(DATA)/
	@cd $(CODE) && $(PY) 20_forced_stationary_stage2.py && cp p20t_forced_stationary_stage2.json ../$(DATA)/
	@cd $(CODE) && $(PY) 21_natural_forcing.py && cp p21u_natural_forcing.json ../$(DATA)/

# Era IV: the atlas audits (pure functions of the pinned protocols;
# seconds, no DNS) + the wave-device lemniscate audit + the machine check
studies-atlas:
	@cd $(CODE) && $(PY) 22_inferential_reaudit.py && cp p22x_inferential_reaudit.json ../$(DATA)/
	@cd $(CODE) && $(PY) 23_even_channel_decomposition.py && cp p23x_even_channel.json ../$(DATA)/
	@cd $(CODE) && $(PY) 24_turnover_universality.py && cp p24x_turnover_universality.json ../$(DATA)/
	@cd $(CODE) && $(PY) 25_identifiability_budget.py && cp p25x_identifiability_budget.json ../$(DATA)/
	@cd $(CODE) && $(PY) 26_lemniscate_track.py && cp p26x_lemniscate_track.json ../$(DATA)/
	@cd $(CODE) && BB_ROOT=.. $(PY) atlas_check.py

# the G0 engine gate (Research No.27, 2026-12-14): the committed engine
# must equal the exact dealiased Leray term P[-(u.grad)u] to < 1e-4
# relative L2 on Taylor-Green and a random solenoidal field (seconds).
# NOTE: the full audit code/27_engine_audit_g0.py documents the DEFECT, so
# its "original" arm must be reproduced at the v1 engine (git history:
# p4_dns_les.py before the G0-fix commit); re-running it on the fixed
# engine would overwrite its pinned protocol with a failing E1_orig gate.
gate-g0:
	@cd $(CODE) && BB_CODE_DIR=. $(PY) gate_G0_engine.py

# the pytest suite (fast, no DNS)
test:
	@cd . && $(PY) -m pytest tests -q

# the frozen copies cannot drift (frozen-by-construction; check-duplicates spot-checks)
check-duplicates:
	@cd $(CODE) && for f in 02_b_response_experiment.py sk_core_kappa.py 03_joint_universality.py 04_dns_unified_functional.py; do \
		[ -f no2/$$f ] || [ -f no3/$$f ] || [ -f no4/$$f ] || continue; \
		dir=$$(ls -d no2 no3 no4 | while read d; do [ -f $$d/$$f ] && echo $$d && break; done); \
		cmp -s $$f $$dir/$$f && echo "OK identical: $$f ($$dir)" || { echo "DRIFT: $$f ($$dir)"; exit 1; }; \
	done
	@echo "OK: 01_audit_kappa.py differs from no2/ BY DESIGN (placement-flexible locate_results_dir)"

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
	@cd .. && zip -qr research_b_bridge_v4.zip research_b_bridge -x "*/cache/*" -x "*/__pycache__/*" -x "*.pyc" -x "*PUSH_INSTRUCTIONS*" -x "*change.md" -x "*CHANGELOG*"
	@ls -lh ../research_b_bridge_v4.zip

clean:
	@rm -rf $(CODE)/__pycache__ $(ENGINE)/__pycache__ $(WEB)/data/bundle.js
