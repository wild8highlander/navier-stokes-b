# 🔬 `verification/` — the Verification Framework

> **Navigation:** [repository root](../README.md) › **`verification`**

![Languages](https://img.shields.io/badge/Languages-Lean_4_·_Python-9558B2?style=flat-square)
![Lean core](https://img.shields.io/badge/Lean_core-352_theorems_·_0_sorry-2B579A?style=flat-square)
![Axiom audit](https://img.shields.io/badge/axiom_prints-128-FF8C00?style=flat-square)
![pytest](https://img.shields.io/badge/pytest-22_passed_·_0_skipped-2EA043?style=flat-square)
![License](https://img.shields.io/badge/License-IPL--RP--1.0-red?style=flat-square)

---

This directory is the **independent verification framework** of the
program: every headline claim is re-derived here from a single shared
contract — run a verifier, it prints per-assertion `[PASS]`/`[FAIL]` lines
plus a final `JSON: {…}` verdict, and exits non-zero on any failure.
**Lean 4** machine-checks the structural theorems: fifteen modules over
Mathlib v4.14.0, `0 sorry`, `0` project axioms, and the trust base is
enumerable — `Tests/AxiomAudit.lean` prints the axiom dependencies of the
core theorems. **Python** re-derives the numerical side of the same claims
from first principles (exact constants at 50 digits, the KdV soliton
residual, the probe-invariance algebra of the one constant b) and binds
the layers together with pytest. On top sits a **tree auditor** that walks
this directory and confirms its integrity in one deterministic run —
`verify_repo.py`, five evidence groups, no skip-paths: everything it
checks exists in this tree and executes.

## Contents

1. [What actually lives here](#1-what-actually-lives-here)
2. [The verification contract](#2-the-verification-contract)
3. [The Lean 4 formal core (Tier 1)](#3-the-lean-4-formal-core-tier-1)
4. [The auditors and the test layer](#4-the-auditors-and-the-test-layer)
5. [How to run everything](#5-how-to-run-everything)

## 1. What actually lives here

```text
verification/
├── lean4/                      # Tier 1 — the Lean 4 formal core (Mathlib v4.14.0)
│   ├── Foundation.lean         #   the constant b: closed form, 0 < b < 1
│   ├── Basic.lean              #   S1: sin θ_b = b, bounds, Rodrigues algebra
│   ├── BrakingForm.lean        #   braking protocol on modes + γ_eff + VortexTube
│   ├── CaptureCycle.lean       #   ★ the capture-cycle derivation of b (Paper 2)
│   ├── WaveCoupling.lean       #   ★ the Paper-3 module: chords, drift probes, one-b stability
│   ├── FluxIdentity.lean       #   the flux identity of the b-kick (experiment H)
│   ├── ProofChain.lean         #   α = √168/2π, L_min, γ = b
│   ├── Soliton.lean / KleinQuartic.lean / InfiniteTime.lean
│   ├── Bridge3D.lean / Screw3D.lean / LagrangeScrew.lean / Stability3D.lean
│   ├── Weak3D.lean             #   ★ the marked 3D gap is closed (56 theorems)
│   ├── Main.lean               #   the check executable: banner + counter
│   ├── Tests/AxiomAudit.lean   #   #print axioms of 128 core theorems
│   ├── docs/                   #   MODULES.md · 3D_CLOSURE.md · formalization_map.json
│   └── lakefile.lean · lean-toolchain · results/lean_census.json
├── tests/                      # pytest: Lean-core structure + numerical consistency
├── tools/audit/                # lean_census.py · audit_lean.py · verify_repo.py
├── pipeline/RUNBOOK.md         # the verification run, check by check
├── Makefile · CODEOWNERS · README.md
```

| Component | Language | Role | Entry point |
|---|---|---|---|
| [`lean4/`](lean4/README.md) | Lean 4 + Mathlib | machine-checked theorems: 352 `theorem`s in fifteen modules, 0 `sorry`, 0 project axioms — the marked gap to the full 3D Navier–Stokes system is closed in [`lean4/Weak3D.lean`](lean4/Weak3D.lean) | `lake build` · `lake env lean Tests/AxiomAudit.lean` |
| [`tests/`](tests/test_lean_core.py) | pytest | cross-layer consistency: Lean structure, census anchors, the numerical side of the b-algebra, the b-monitor | `make test` |
| [`tools/audit/`](tools/audit/lean_census.py) | Python | `lean_census.py` (the census, single source of truth) · `audit_lean.py` (static audit) · `verify_repo.py` (whole-tree auditor) | `make verify-repo` |
| [`pipeline/RUNBOOK.md`](pipeline/RUNBOOK.md) | doc | the verification run, check by check, with pass criteria | — |

## 2. The verification contract

Every computational suite in this framework follows one output contract:

```text
banner → per-assertion [PASS]/[FAIL] lines → one JSON: {...} verdict → exit code
```

exit `0` only if every assertion passed; nothing parses prose. The formal
tier mirrors the contract with *theorem names* instead of `[PASS]` lines,
and its trust base is enumerable — `Tests/AxiomAudit.lean` runs
`#print axioms` of 128 core theorems, and the auditors check the printed
dependencies are only the standard
`propext / Quot.sound / Classical.choice`. The pytest layer enforces the
same discipline over the numbers: a published constant, a count or a
verdict that drifts from its recomputed value turns a test red — the
census anchors (`tests/test_census_anchors.py`) re-derive the registry on
the spot instead of trusting the saved JSON.

## 3. The Lean 4 formal core (Tier 1)

The package (`NsbCore`, defined in [`lean4/lakefile.lean`](lean4/lakefile.lean))
is fifteen modules over Mathlib v4.14.0:

| Module | Content |
|---|---|
| `Foundation.lean` | the constant `bCorrection = π/(4π² + 2π√3)`, positivity, `b < 1` |
| `Basic.lean` (S1) | `0.062 < b < 0.063`, `sin θ_b = b`, the Rodrigues rotation algebra: `RᵀR = I`, `det R = 1`, norm preservation |
| `BrakingForm.lean` | the braking protocol on Leray modes (div-free steps, iterated superposition, BKM factor), the γ_eff limit theorems, the vortex-tube identities (`sin θ_b` equals the Kirchhoff value) |
| `CaptureCycle.lean` | ★ the capture-cycle derivation of b (Paper 2): path `(4π+2√3)·R`, the radius share `b = R/P`, the topology table `b(r,c)` with the uniqueness of (2,2), the dual time convention, the spectral closed forms, the complex-plane section |
| `WaveCoupling.lean` | ★ the Paper-3 module: the chord algebra of the triad (`1+ω+ω²=0`; three chords telescope to zero — (3,3) cannot brake), the three competing drift readings of b (pairwise distinct probes of ONE constant — `probe_invariance`), the derived chain exponent `α = 1/(2+√3/π)` with the pre-registered chain test vs the N-independent parallel mean, the coupling algebra (bridge, `c_Γ` round-trip, Biot–Savart), the one-b stability (family uniqueness, harmonic equal legs, damped geometry noise, exact mixes `+1/30`/`+1/15`) |
| `FluxIdentity.lean` | the exact Jacobian-level flux identity of the b-kick, both sign conventions, the half-angle identity, the monitor bound |
| `ProofChain.lean` (S2) | `α = √168/(2π)`, `L_min = 2π/√168`, `γ = α·b·L_min = b`, analytic bounds |
| `Soliton.lean` (S4) | the KdV soliton `u = (c/2)·sech²(√c(x−ct)/2)` — ★ full machine-checked PDE proof (`soliton_solves_kdv`) |
| `KleinQuartic.lean` (S5) | the Klein polynomial, box-counting dimension `ln 168/ln 7`, the bridge implication |
| `InfiniteTime.lean` (S6) | ★ infinite horizon: vorticity decay `n → ∞`, antitone convergent energy, the global 2D protocol |
| `Bridge3D.lean` (S7) | the decay hypothesis (`HypothesisExpDecay`, an argument — not an axiom) ⇒ uniform vorticity integrability `∫₀ᵀ ω ≤ ω₀/γ`; ★ sourced from the Lagrange screw |
| `Screw3D.lean` | the screw-coupled Kirchhoff triad (Chaplygin gauge `ż = p·Θ̇`): P/Q/I/H conservation, the screw invariant, axial confinement |
| `LagrangeScrew.lean` | ★ the exact 3D choreography: the Lagrange triangle lifted to a screw, forced `ω_L = 3Γ/(2πa²)` and `U = p·ω_L`, rigid braid, screw periodicity |
| `Stability3D.lean` | the proved Thomson table (translations `±3i`, phase `0`, size → `−6·phase`, shape `±3i`) and the bifurcation detector `(1,1,−1)`: `±√3`, `|m(t)|² = 12·e^{2√3·t}` |
| `Weak3D.lean` (S8) | ★ **the marked gap is closed**: the full pointwise 3D Navier–Stokes system `NSSol3D`; the braked screw wave is a smooth global solution with forced `γ = νk²` and triad-driven drift; weak-formulation machinery |

Static audit (run it yourself: `make audit`): **files 18, theorems 352,
defs 135, project axioms 0, sorries 0, bad imports 0.**

## 4. The auditors and the test layer

- [`tools/audit/lean_census.py`](../lean4/results/lean_census.json) — the
  census, THE single source of truth: module list parsed from the
  lakefile roots, theorems/defs/lines counted after comment-stripping,
  the `Main.lean` counter cross-checked. Every published count is pinned
  to it by `tests/test_census_anchors.py`.
- [`tools/audit/audit_lean.py`](tools/audit/audit_lean.py) — the static
  audit: same counting regulation, plus hygiene (0 `sorry`, 0
  `lemma/corollary`, 0 project axioms, 0 bad imports, counter agreement).
- [`tools/audit/verify_repo.py`](tools/audit/verify_repo.py) — the
  whole-tree auditor in five evidence groups (structure, trust base, Lean
  core, live numerical-consistency run, Makefile hygiene). It is the
  "nobody updated the docs" tripwire: rename a module without updating
  its count and `make verify-repo` goes red.
- [`tests/`](tests/test_lean_core.py) — 22 pytest tests, 0 skipped: the
  Lean-core structure, the census anchors, the numerical side of the
  b-algebra (exact constants at 50 digits, KdV residual, probe
  invariance, mixes `+1/30`/`+1/15`, sensitivity contraction), the
  b-monitor selftest, and — when `lake` is installed — the live
  AxiomAudit run over the compiled core.
- [`pipeline/RUNBOOK.md`](pipeline/RUNBOOK.md) — the run itself: which
  check proves what, with the exact commands and pass criteria.

## 5. How to run everything

```bash
# from the repository root
make -C verification verify-lean    # lake build + axiom audit (the REAL compilation)
make -C verification test           # pytest: 22 tests, 0 skipped
make -C verification audit          # the static Lean audit
make -C verification census         # the census — the single source of truth
make -C verification verify-repo    # the whole-tree auditor (5 groups)
make -C verification clean          # remove generated runs and caches
```

Everything is deterministic and idempotent — safe to interrupt and rerun.
`verify-lean` needs the toolchain (`elan`, Lean v4.14.0, Mathlib
v4.14.0); without it the target says so and exits non-zero, and the
pytest build-check skips with an explicit message until the toolchain
appears. Every other target is toolchain-free and always executable.

## License

Part of **navier-stokes-b**, license IPL-RP-1.0. ([LICENSE.md](../LICENSE.md)).
