# `scripts/` — the monograph generator

Rebuilds the RU/EN monograph bodies from the JSON protocols —
`summary.json`, `summary_extension.json`, `summary_predictions.json`,
`summary_dns.json`, `lean_census.json` — with the three epistemic levels
(PROVED / NUMERICALLY CONFIRMED / WATER HYPOTHESIS) separated explicitly.
No hand-typed numbers: every figure in the monograph is read from a pinned
protocol file.

```bash
python3 scripts/generate_monograph.py --lang both --format md
```
