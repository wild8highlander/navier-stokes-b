<div align="center">

# 🧪 `tests/` — the pytest suite against the pinned protocols

**Russian version:** [README.ru.md](README.ru.md)

### **8 files · 16 tests · the engine is tested against the protocols, not against itself**

[⬆ parent README](../README.md) · **English** · [Russian](README.ru.md) · [engine →] · [data →]

[![Tests](https://img.shields.io/badge/tests-16-3FB950?style=flat-square&labelColor=0B0F1A)](#-the-tests)
[![Runtime](https://img.shields.io/badge/runtime-~4s_no_DNS-3776AB?style=flat-square&labelColor=0B0F1A)](#-running)
[![Deps](https://img.shields.io/badge/deps-pytest_·_numpy-013243?style=flat-square&labelColor=0B0F1A)](#-running)

</div>

---

## 🧭 What is tested

| Test file | Tests | What it asserts |
|---|---|---|
| `test_registry_schema.py` | schema of every pinned protocol | no protocol drifts from its shape; every gate passes or is filed |
| `test_engine_core.py` | the closed forms | the master relation, the Gaussian benchmark, the two-route consistency recomputed against `data/` |
| `test_claims_ledger.py` | the claims registry | all 90 registered numbers re-derive with zero drift |
| `test_manifest_integrity.py` | `MANIFEST.sha256` | every listed file matches, no file is missing, no file is unlisted |
| `test_figures_determinism.py` | the figure layer | figures are a pure function of the pinned protocols (matplotlib version pinned) |
| `test_state_conditional_machinery.py` | the №15 machinery | the state classifier, the conditional intervals and the Clopper–Pearson census on synthetic populations |
| `test_t_quantile.py` | the t-quantile implementation | the Student-t critical values the intervals rely on |
| `conftest.py` | — | the loader the studies themselves use (imports from `engine/` and `code/`) |

## 🚀 Running

```bash
cd research_b_bridge
python3 -m pytest tests -q          # the whole suite (~4 s, no DNS)
python3 -m pytest tests -k claims   # one layer only
make test                           # the same via the Makefile
```

Current state on the committed tree: **16/16 pass** (the manifest test
passes since the manifest was rebuilt over the full tree — see
[`docs/AUDIT_2026-12-12.md`](../docs/AUDIT_2026-12-12.md)).

## 🧱 Design rules

1. **No DNS runs in tests.** The suite re-derives from the committed
   protocols only — it finishes in seconds and never re-runs turbulence.
2. **No tolerance creep.** When a test compares against a protocol value, the
   tolerance comes from the protocol (or `docs/CLAIMS.json`), not from the
   test.
3. **Failure is a finding.** A red test here means the committed tree and the
   committed claims disagree — the fix is either a code fix (engine layer,
   not pinned) or a documented audit addendum (for pinned layers).
4. **The loader is shared.** `conftest.py` imports the study modules exactly
   the way the studies import each other, so the tests exercise the same
   code paths the runs did.
