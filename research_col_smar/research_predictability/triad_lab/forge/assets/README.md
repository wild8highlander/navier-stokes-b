# Figures of the P7 METHODFORGE layer

Six figures (PNG + SVG each), written into this directory by
`make_figures_forge.py` in the parent `forge/` directory — regenerate with
`python3 make_figures_forge.py` from there.

- `fig_f1_barrier_spectroscopy` — barrier spectroscopy: k* as a phase boundary, the 1/4 and -3/4 exponents
- `fig_f2_pi_spectrum` — the closed-form Pi(k) identity against the numeric value, degeneration at the ends
- `fig_f3_dns_front` — the twin-DNS pollution front from a below-barrier seed
- `fig_f4_controller` — the alpha controller calibrating an ensemble, plus the off-test
- `fig_f5_seeding_tax` — the Jensen tax on seeding: eta(s) is monotone and lifts p*
- `fig_f6_budget_value` — the likelihood sweep and the budget theorem

The method register (F01–F14) and the forge gates (V43–V58) are described in
`../README.md`.
