# Code of the predictability module (P6)

The executable layer of the predictability theory. Core: Python 3.9+
stdlib only; NumPy is optional and detected honestly at runtime.

- `p6_predictability.py` — the module: engines ROST (error dynamics), MERA (ensemble statistics), ANTIGRAD (decisions); tasks T26–T29; gates V27–V42; built-in self-test
- `dns_twin_experiment.py` — the twin-DNS experiment behind protocol T26: control vs perturbed Taylor–Green runs, error-growth measurements
- `make_figures.py` — regenerates every figure and animation in `../assets/` (English labels) and `../assets/ru/` (Russian labels)
- `P6_INTEGRATION.md` — ready-to-paste, comment-only hook blocks for wiring P6 into `master_col_smar.py` without breaking its golden self-test digest

Quick check:

```bash
python3 p6_predictability.py --self-test         # 16 gates, expect 16/16 PASS
python3 p6_predictability.py --self-test --fast  # skip the DNS gate
```
