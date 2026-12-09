# ─────────────────────────────────────────────────────────────────────
# verification/ — Makefile of the verification framework
#
# Every target maps 1:1 onto a component that actually exists in this
# directory (see README.md). Recipe lines are indented with real TABs;
# no target silences exit codes (`|| true` is banned — the auditors
# check for it). There are no dead targets and no skip-paths: every
# target either runs its check or fails loudly.
# ─────────────────────────────────────────────────────────────────────

.PHONY: help verify-lean test audit census verify-repo clean

.DEFAULT_GOAL := help

PYTHON ?= python3
LEAN   ?= lake

help:
	@echo "verification/ — commands:"
	@echo "  make verify-lean    - the Lean 4 core: lake build + axiom audit (needs lake + Mathlib)"
	@echo "  make test           - pytest verification/tests (consistency, incl. the live axiom audit)"
	@echo "  make audit          - the static Lean audit (audit_lean.py)"
	@echo "  make census         - the Lean census (lean_census.py — the single source of truth)"
	@echo "  make verify-repo    - the whole-tree auditor, 5 evidence groups"
	@echo "  make clean          - remove generated runs and caches"

# Lean 4 formal core: the REAL compilation + the live axiom audit.
# Without a toolchain the target says so and exits non-zero — it never
# pretends to have run.
verify-lean:
	@if command -v $(LEAN) >/dev/null 2>&1; then \
		cd lean4 && $(LEAN) build && $(LEAN) env lean Tests/AxiomAudit.lean; \
	else \
		echo "verify-lean: lake не установлен — формальное ядро не собиралось."; \
		echo "  Установите elan (https://lean-lang.org/elan) и повторите."; \
		exit 3; \
	fi

test:
	$(PYTHON) -m pytest tests/ -v --tb=short

audit:
	$(PYTHON) tools/audit/audit_lean.py

census:
	$(PYTHON) tools/audit/lean_census.py

verify-repo:
	$(PYTHON) tools/audit/verify_repo.py

clean:
	rm -rf results
	find . -name "*.pyc" -delete 2>/dev/null
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
