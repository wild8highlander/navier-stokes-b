# Push Package No. 9 — Theory: Study Document

`09_viscosity_ladder.md` — the theory document of Research No.9: the
viscosity ladder — the resolution / Reynolds-number trade-off of the P4
protocol.

The document states the design (the committed P4 protocol re-run at nu =
0.0035 / 0.005 / 0.0075 / 0.01, seed 424242, 48^3, 12 snapshots x 10 steps
per rung, the identical engine and diagnostics), why higher nu moves
`k_eta` into the box, and the measured per-rung results (gates V1-V3); every
number is produced by `../code/09_viscosity_ladder.py` and pinned in
`../data/p9i_viscosity_ladder.json` (`all_pass = true`). The study is the
basis of the module's pre-registered 96^3 plan.
