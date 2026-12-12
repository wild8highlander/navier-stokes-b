# Push Package No. 2 — Studies No.1-No.2: the Kappa Audit and the B_theta Response

Landing package for the first two studies of the b-bridge program: a
self-contained frozen copy of the landed files (historical `python/` layout).

- `python/01_audit_kappa.py` + `python/01_cs_moment_closure_audit.md` —
  Research No.1: the audit of the hidden Smagorinsky moment closure
  (`kappa_S`) and the corrected master relation, with the Gaussian benchmark.
- `python/02_b_response_experiment.py` + `python/02_b_theta_response.md` —
  Research No.2: the response of the triad sector, `kappa_S` and the Germano
  numerator to the polarization rotation `B_theta`.
- `python/sk_core_kappa.py` — the non-breaking, `kappa_S`-explicit patch of
  the shared core.
- `python/p1a_kappa_audit.json`, `python/p2b_b_response.json` — the pinned
  protocol outputs; `python/README.md` — the historical README of the source
  research track, kept verbatim.
- `MANIFEST.sha256` — the package integrity manifest.

The files are byte-identical copies of the landed module files; the package
carries no push scripts — landing is done manually (see `../README.md`).
