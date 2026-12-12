<div align="center">

# 📚 `docs/` — the module's own documentation

### **14 files: guides, audits, the claims ledger, the glossary, the roadmap — the module explains itself**

[⬆ parent README](../README.md) · **English** · [Русский](README_RU.md) · [theory →](../theory/) · [claims →](CLAIMS.json)

[![Files](https://img.shields.io/badge/files-14-3776AB?style=flat-square&labelColor=0B0F1A)](#-the-map)
[![Claims](https://img.shields.io/badge/CLAIMS.json-90_entries-3FB950?style=flat-square&labelColor=0B0F1A)](CLAIMS.json)
[![Audits](https://img.shields.io/badge/audits-2_(12-11_·_12-12)-F7B733?style=flat-square&labelColor=0B0F1A)](#-the-map)

</div>

---

## 🧭 The map

| Document | What it is | Read when… | RU twin |
|---|---|---|---|
| [`NUMBERS_GUIDE.md`](NUMBERS_GUIDE.md) | how to read, interpret and verify every number in the module | you want to check a headline number yourself | [`NUMBERS_GUIDE_RU.md`](NUMBERS_GUIDE_RU.md) |
| [`AUDIT_2026-12-12.md`](AUDIT_2026-12-12.md) | the maintenance addendum: manifest rebuilt over all files, re-run verification of №10/№15/№18, the №18 input-hash finding | you want to know what changed in the v4.1 maintenance pass | — |
| [`REPO_STATE_SNAPSHOT.md`](../REPO_STATE_SNAPSHOT.md) | the v5.1 fixation of the pre-pass state: the tree, the configs, the full link map, the verification state | you want the "before" on the record | — |
| [`CLAIMS.json`](CLAIMS.json) | the claims ledger: the printed numbers, each with protocol, pointer, value, tolerance | you want machine-checkable documentation | — |
| [`GLOSSARY.md`](GLOSSARY.md) | every symbol, defined once | a term looks unfamiliar | — |
| [`ROADMAP.md`](ROADMAP.md) | the open axes, ordered by value ÷ cost | you ask "what's next" | — |
| [`FAQ.md`](FAQ.md) | the module FAQ | quick questions | — |
| [`DERIVATIONS.md`](DERIVATIONS.md) | the derivations behind the theorems | you want the math, not the summary | — |
| [`ENVIRONMENT_PINNING.md`](ENVIRONMENT_PINNING.md) | how the producing environment is pinned and qualified | you re-run in another environment | — |

## 🧾 The claims ledger in 30 seconds

```bash
python3 engine/bb_cli.py claims
# N/N claims verified (see bb claims), 0 drifted, 0 missing
```

Every headline number printed in the root README is registered here with:

```json
{
  "id": "n12_ng0_point",
  "doc": "README.md",
  "label": "No.12 N_G(0) hierarchical t(9) point",
  "protocol": "p12l_stream_extension",
  "pointer": "intervals.NG0.two_stage_hierarchical.point",
  "expected": 0.00018643,
  "tol": 0.05
}
```

`bb claims` re-resolves the pointer inside the pinned protocol, recomputes
the relative deviation against the expected value and reports drift. The
documentation cannot quietly disagree with the data.

## 🔬 The two audits

| Audit | Scope | Headline |
|---|---|---|
| `AUDIT_2026-12-12.md` | the v4.1 maintenance pass: manifest coverage (371 formerly-unlisted files pinned), the re-run verification of №10/№15/№18, the №18 input-hash finding | the fast studies reproduce bitwise; №18's recorded input hash is stale (documented, not hidden) |

*The 2026-12-11 audit (the v3 revision) was removed from the tree by the author's decision; its headline lives on in `AUDIT_2026-12-12.md` and in the pinned protocols' `first_design_record` entries.*

## ➕ Adding documentation

New docs land here with: a row in the map above, a claims entry if they
print numbers, and (for anything that must survive re-runs) a determinism
note. Keep the RU twins synchronized: `_RU.md` suffix, same structure.
