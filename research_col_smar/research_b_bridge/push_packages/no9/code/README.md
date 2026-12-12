# Push Package No. 9 — Code: the Viscosity Ladder

`09_viscosity_ladder.py` — the executable of Research No.9: the resolution /
Reynolds-number trade-off of the P4 protocol, quantified (the 48^3-accessible
subset of the module ROADMAP R1).

The committed protocol runs at nu = 0.0035, where the dissipation range is
unresolved and the Route-A side of the universality curve is ill-posed. The
script reruns the protocol at increasing viscosity —
nu in {0.0035, 0.005, 0.0075, 0.01}, one rung per value (seed 424242, the
identical engine and diagnostics) — and reports per rung `k_eta`,
`k_max/k_eta`, `Re_lambda`, the free band slope, the `C_K` fit, `kappa_S` and
`N_G`. Finished rungs are cached under the module's `cache/`, keyed by the
SHA-256 of the DNS engine, so a rung is never re-simulated.

Companions in this package: `../theory/09_viscosity_ladder.md` and
`../data/p9i_viscosity_ladder.json`. Byte-identical copy of the module's
`code/09_viscosity_ladder.py`.
