# Push Package No. 11 — Data: Pinned Protocol Output

`p11k_b_response_filter_axis.json` — the pinned protocol output of Research
No.11 (the b-response of Route B along the filter-width axis).

Top-level sections: `constants`, `provenance`, `gates` / `gate_results`
(including the bitwise K1 check), the `first_design_record`, the per-configuration
`summary` and `rows` (eight test-filter configurations: sharp `Delta/dx` in
{1, 2, 3, 4, 6}, Gaussian in {2, 4, 6}), plus `checks` and `diagnostics`.

Produced by `../code/11_b_response_filter_axis.py`, described by
`../theory/11_b_response_filter_axis.md`; the same file is served to the web
laboratory from the module's protocol set (`web/source/src/protocols/`).
