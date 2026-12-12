# Push Package No. 10 — Data: Pinned Protocol Output

`p10j_error_budget.json` — the pinned protocol output of Research No.10 (the
statistical error budget of the b-bridge).

Top-level sections: `constants`, `provenance` (sources and the two input
protocols hashed), `gates` / `gate_results`, the `first_design_record`, the
`point_estimates`, the nested `variance_decomposition` (between-stream vs
within-stream, share `eta^2`), the bootstrap `intervals` (hierarchical and
naive) and the `leave_one_stream_out` jackknife.

Produced by `../code/10_error_budget.py`, described by
`../theory/10_error_budget.md`; the same file is served to the web laboratory
from the module's protocol set (`web/source/src/protocols/`).
