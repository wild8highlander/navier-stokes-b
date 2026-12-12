# Push Package No. 5 — Code: Filter-Width Scaling

`05_filter_scaling.py` — the executable of Research No.5: the filter-width
scaling of the two routes (`kappa_S(Delta)`, `N_G(Delta)`) on the real
cascade, the designated follow-up of No.1 §5 and No.4 §7.3.

The script reproduces the pinned P4 trajectory (48^3, nu = 0.0035, dt =
0.004, seed 424242; verified bitwise against the pinned No.4 ensemble, gate
G1) and measures both routes per snapshot over 10 test-filter configurations
(`Delta/dx` in {1, 2, 3, 4, 6} x {sharp, gaussian}), applying the No.2
machinery (`p2.diagnostics`) unchanged.

Companions in this package: `../theory/05_filter_scaling.md` (the study
document) and `../data/p5e_filter_scaling.json` (the pinned results). The
file is a byte-identical copy of the module's `code/05_filter_scaling.py`.
