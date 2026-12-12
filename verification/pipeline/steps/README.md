# Pipeline step scripts

The separately executable steps of the verification pipeline; the remaining
steps (environment, data integrity, Kirchhoff, Lean checks, Lean build,
patch and packaging) run inline in `../run_pipeline.py`. Each script here is
also runnable standalone and exits 0 only on success.

- `derive_constants.py` — S02: the canonical constant ledger at 80-digit working precision (mpmath); the single source of pinned numbers
- `lean_static_audit.py` — S07: the toolchain-free static audit of `verification/lean4` (no `sorry`/`admit`/axiom declarations, import checks)
- `make_complex_plane_figure.py` — S08: regenerates and validates the complex-plane braking figure
- `crosscheck_numbers.py` — S09: the rationalization closure — every pinned literal is re-derived; hand-typed numbers are fatal
- `map_closure.py` — S10: verifies the formalization-map linkage (finding -> Lean symbols -> machine checks -> numbers)
- `research_golden.py` — S14: re-executes the research experiments T–K (seeded, deterministic) and golden-compares against the shipped summaries
- `research_julia.py` — S15: the Julia mirror of the key research states; mandatory where Julia exists, an honest skip otherwise
