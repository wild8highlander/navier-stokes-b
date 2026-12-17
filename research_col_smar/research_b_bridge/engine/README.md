<div align="center">

# ⚙️ `engine/` — the management and calculation layer

**Russian version:** [README.ru.md](README.ru.md)

### **One core · one registry · one claims checker · one exporter · one CLI — nothing here invents a number**

[⬆ parent README](../README.md) · **English** · [Russian](README.ru.md) · [code/] · [data/] · [web/]

[![Modules](https://img.shields.io/badge/modules-7_·_1,883_LOC-3776AB?style=flat-square&labelColor=0B0F1A)](#-the-seven-modules)
[![Selftest](https://img.shields.io/badge/selftest-18%2F18-3FB950?style=flat-square&labelColor=0B0F1A)](#-self-tests)
[![Claims](https://img.shields.io/badge/claims-150%2F150_verified-3FB950?style=flat-square&labelColor=0B0F1A)](#-the-claims-registry)
[![Deps](https://img.shields.io/badge/deps-stdlib_·_numpy_only-013243?style=flat-square&labelColor=0B0F1A)](#-dependencies)

</div>

---

The research code in [`../code/`] produces the pinned protocols in
[`../data/`]. This package is the layer **above** them. Nothing
here invents a number — every value it prints comes either from `bb_core.py`
(a closed form) or from a pinned protocol.

```mermaid
flowchart TD
    DATA["../data/p*.json<br/>the pinned protocols"] --> REG["bb_registry.py<br/>discovery · schema · gates<br/>module-wide state"]
    DATA --> CLAIMS["bb_claims.py<br/>150 registered numbers<br/>pointer + tolerance"]
    DATA --> SELF["selftest.py<br/>18 recomputations"]
    DATA --> EXP["bb_export.py<br/>bundle.json + bundle.js"]
    CORE["bb_core.py<br/>b · master relation · two routes<br/>universality · dynamic insertion<br/>two-stage · bootstrap · ANOVA"] --> SELF
    CORE --> CALC["bb_cli.py calc …"]
    REG --> CLI["bb_cli.py<br/>list · show · verify<br/>claims · export · manifest"]
    CLAIMS --> CLI
    EXP --> WEB["../web/data/<br/>the web bundle"]
    MAN["bb_manifest.py<br/>build + verify MANIFEST.sha256"] --> CLI
    CLI --> OUT["stdout: the honest state<br/>16/27 studies · 166/196 gates<br/>150/150 claims · 18/18 selftests"]
```

## 🧭 The seven modules

| Module | LOC | Role |
|---|---|---|
| `bb_core.py` | 316 | the calculation core: `b`, the master relation, the two routes, the universality curve, the dynamic insertion, the inferential apparatus (two-stage interval, cluster bootstrap, ANOVA decomposition) |
| `bb_registry.py` | 763 | the protocol registry: discovery, schema validation, gate normalization (four protocol shapes), the module-wide verification state, the study table |
| `bb_claims.py` | 74 | the claims registry: every number printed in the README, with its protocol, its JSON pointer and its tolerance — the documentation drift check |
| `bb_export.py` | 550 | the web exporter: builds `web/data/bundle.json` (and the `file://`-safe `bundle.js`) and copies the figures |
| `bb_manifest.py` | 75 | the SHA-256 manifest: build and verify |
| `bb_cli.py` | 261 | the command-line face |
| `selftest.py` | 161 | the engine's own verification — formulas recomputed from the pinned JSON |

## ⌨️ The command line

```bash
cd research_b_bridge/engine

python3 bb_cli.py list           # the study table with the verification state
python3 bb_cli.py show 10        # one study in full (number or protocol key)
python3 bb_cli.py verify         # registry + gates + manifest + claims
python3 bb_cli.py claims         # the documentation drift check
python3 bb_cli.py calc cs --ck 1.5 --kappa 1.1418394
python3 bb_cli.py calc ck --cs2 0.0011 --kappa 1.1418394
python3 bb_cli.py calc curve --b0 0.03 --beta1 0.05
python3 bb_cli.py calc balance --b0 0.03 --beta1 0.05
python3 bb_cli.py calc dynamic --a 1 --d 2 --a1 0.1 --d1 0.05
python3 bb_cli.py export         # rebuild web/data/bundle.json
python3 bb_cli.py manifest --build
python3 bb_cli.py selftest       # the engine self-tests
python3 bb_cli.py cache          # the DNS snapshot cache state
```

## 🧱 What the four layers buy

* **The calculation core** is the single source of truth for every closed
  form. The research scripts keep their own (pinned) implementations — the
  core does not replace them, it *mirrors* them, and the self-test checks the
  mirror against the protocols.
* **The registry** normalizes the four different gate conventions the module
  uses and computes the module-wide state: how many studies pass, how many
  gates pass, which issues are open.
* **The claims registry** is the anti-drift mechanism: a number can never rot
  in the text while the data moves.
* **The exporter** keeps the web front-end honest: the site contains no
  hand-typed numbers at all, and `bb export` rebuilds the whole data bundle
  from the protocols.

## 🧩 The protocol shapes the registry understands

| shape | example | handling |
|---|---|---|
| thresholds + `gate_results` | №5–№11 | direct, with a fuzzy match between the threshold key and the result key (`G2_forward_fraction_min` ↔ `G2_forward_fraction`) |
| `gates` map with boolean values | №4 | the values *are* the results |
| per-field gate maps | №3 | aggregated over the four protocol fields (conjunction) |
| no gates | №1, №2 | an audit protocol: reported as such, never as a false pass |

## 🧪 Self-tests

`python3 bb_cli.py selftest` runs **18 checks**: the geometric constant, the
master relation against the pinned protocol and against Lilly 1966/67, the
Gaussian benchmark, the Route-A/Route-B consistency, the `C_K`-implied
inversion, the two-stage interval against №10, the ANOVA decomposition
against №10, the determinism of the cluster bootstrap, the Clopper–Pearson
dual implementation of №15, the control-identity of №15/№18, and the
registry state (every study passing or filed, every gate passing or filed,
no schema issues).

Current state on the committed tree:

```text
[PASS] registry: every study passes or is filed   16/27 pass (11 filed)
[PASS] registry: every gate passes or its failure is filed   166/196 (30 filed)
[PASS] registry: no schema issues
[PASS] Clopper-Pearson dual implementation agrees (No.15)    max dev 1.1e-16
[PASS] control-b identity r(b) = b/c* (No.15/No.18)          r(b) = 1.2854
18/18 engine self-tests passed
```

## 📦 Dependencies

Python 3.9+ standard library + NumPy (read-only use). No network, no
matplotlib here — the engine never draws, it only computes and checks.
