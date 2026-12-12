# Push Package No. 5 — Data: Pinned Protocol Output

`p5e_filter_scaling.json` — the pinned protocol output of Research No.5
(filter-width scaling of the two routes on the real cascade).

Top-level sections: `constants`, `provenance` (SHA-256 of the sources and of
the reference protocol), `gates` / `gate_results` (including the bitwise G1
check against the pinned No.4 ensemble), `summary`, the per-snapshot
per-filter `rows`, the `all_pass` verdict and the `integrity` block.

Produced by `../code/05_filter_scaling.py`, described by
`../theory/05_filter_scaling.md`; the same file is served to the web
laboratory from the module's protocol set (`web/source/src/protocols/`).
