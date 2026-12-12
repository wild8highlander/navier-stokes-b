# Push Package No. 9 — Data: Pinned Protocol Output

`p9i_viscosity_ladder.json` — the pinned protocol output of Research No.9
(the viscosity ladder of the P4 protocol).

Top-level sections: `constants`, `provenance`, `gates` / `gate_results`
(V1-V3), the `first_design_record`, the per-rung `rungs` rows
(`k_eta`, `k_max/k_eta`, `Re_lambda`, band slope, `C_K` fit, `kappa_S`,
`N_G`), the `all_pass` verdict and the `integrity` block.

Produced by `../code/09_viscosity_ladder.py`, described by
`../theory/09_viscosity_ladder.md`; the same file is served to the web
laboratory from the module's protocol set (`web/source/src/protocols/`).
