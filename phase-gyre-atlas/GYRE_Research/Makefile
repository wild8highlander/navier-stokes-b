# P35 · THE REAL GYRE — the expedition, one command at a time
#
#   make fetch      — download ~150 MB of real NOAA data (idempotent)
#   make run        — all tracks A/A2/B/C/D  ->  data/*.csv + summary
#   make figures    — 7 figures × {en, ru}
#   make protocol   — pinned protocol p35x + gates + SHA-256 ledger
#   make lab        — the bilingual offline 3-D lab is shipped; rebuild hook
#   make zip        — pack the push-ready archive
#   make all        — fetch → run → figures → protocol

PY := python3

.PHONY: fetch run figures protocol lab zip all

fetch:
	$(PY) src/fetch_realdata.py

run:
	$(PY) src/run_all.py

figures:
	$(PY) src/make_figures.py

protocol:
	$(PY) src/build_protocol.py

lab:
	@echo "lab_3d/index.html ships pre-built (offline, no CDN). Rebuild hooks live in docs."

zip:
	$(PY) src/pack_zip.py

all: fetch run figures protocol
	@echo "P35 · THE REAL GYRE: expedition complete. Protocol: results/real-gyre.protocol.json"
