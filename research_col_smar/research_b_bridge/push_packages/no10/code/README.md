# Push Package No. 10 — Code: the Error Budget

`10_error_budget.py` — the executable of Research No.10: the statistical
error budget of the DNS-side headline numbers — a two-level (hierarchical)
bootstrap over the committed between-run ensemble, a variance decomposition
into between-stream and within-stream parts, and the propagated uncertainty
on the reported pair `(C_s, C_K)`.

No new simulation: the script re-analyses the committed No.8 ensemble (4
forcing streams x 24 snapshots) and the committed No.5 filter axis with a
nested ANOVA decomposition (share `eta^2`), a hierarchical cluster bootstrap
(resample streams, then snapshots inside each drawn stream; B = 4000, seed
pinned), the naive i.i.d.-snapshot bootstrap for comparison, a
leave-one-stream-out jackknife, and the recommended two-stage estimator with
a Student-t interval.

Companions in this package: `../theory/10_error_budget.md` and
`../data/p10j_error_budget.json`. Byte-identical copy of the module's
`code/10_error_budget.py`.
