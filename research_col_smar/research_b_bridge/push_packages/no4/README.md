# Push Package No. 4 — Study No.4: the Unified Functional on the P4 DNS

Landing package for Research No.4 of the b-bridge program, the first
measurement on the real cascade, kept as a self-contained frozen copy in the
historical `code/python/` layout.

- `code/python/04_dns_unified_functional.py` — reproduces the pinned P4
  protocol (48^3 forced Leray DNS, seed 424242) and measures the unified
  coherent functional on the stationary ensemble: the theta = 0 response
  coefficients, the b-shift of the Germano numerator and the position on the
  universality curve.
- `code/python/04_dns_unified_functional.md` — the study document.
- `code/python/p4d_dns_functional.json` — the pinned protocol output
  (ensemble, `TD1_TD2_sweeps`, `TD3`/`TD4` results, gates).
- `code/python/README.md` — the historical README of the source research
  track; `MANIFEST.sha256` — the package integrity manifest.

The files are byte-identical copies of the landed module files; the package
carries no push scripts — landing is done manually (see `../README.md`).
