# Push Package No. 3 — Study No.3: Joint Universality

Landing package for Research No.3 of the b-bridge program — the final theorem
of the chain `b -> phase coherence -> transport statistics -> (C_K, C_s)` —
a self-contained frozen copy in the historical `python/` layout.

- `python/03_joint_universality.py` — builds the two-route universality curve
  `(C_s, C_K)` of the coherence angle `s = sin(theta)` on the pinned synthetic
  protocol (seed 20261210, 48^3, the four fields of Research No.2) and
  verifies theorems J1-J4: two-route determinism, the response of the curve,
  the balance angle and route agreement.
- `python/03_joint_universality.md` — the study document.
- `python/p3c_joint_universality.json` — the pinned protocol output
  (fields, gates, `J1_max_inversion_rel`, `universality_summary`, `all_pass`).
- `python/README.md` — the historical README of the source research track;
  `MANIFEST.sha256` — the package integrity manifest.

The files are byte-identical copies of the landed module files; the package
carries no push scripts — landing is done manually (see `../README.md`).
