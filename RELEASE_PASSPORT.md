# RELEASE_PASSPORT.md — the single status dashboard

> **One page to quote.** Every row: what is claimed, the evidence artifact,
> and the date of the last verified run. Dates are honest — a row is only
> as fresh as its last real execution. Generated/refreshed by hand from the
> artifacts; the per-push CI (`.github/workflows/ci.yml`) and the nightly
> (`.github/workflows/nightly.yml`) keep the rows from going stale silently.
> The published Lean counts are pinned by `tests/test_census_anchors.py`
> to `results/lean_census.json` (single source of truth, item 1).

**Release:** v1.1.0 · **this audit round:** 2026-12-09 · **repo:** wild8highlander/navier-stokes-b · **license:** IPL-RP-1.0 · **CITATION.cff:** 1.1.0, 2026-12-07

## 1. Lean formal core (Tier 1)

| Row | Value | Last verified |
|---|---|---|
| Modules (lakefile roots) | **15** | 2026-12-09 (`lean_census.py`) |
| Kernel-checked theorems | **352** (0 `sorry`, 0 project axioms) | 2026-12-09 (`lake build` clean, audit) |
| Axiom-audit coverage | **128 `#print axioms`**, base {propext, Classical.choice, Quot.sound} | 2026-12-09 (`lake env lean Tests/AxiomAudit.lean`) |
| Whole-tree audit `verify_repo.py` | **PASS** A–E (group C now lakefile-derived) | 2026-12-09 |
| Census consistency | Main.lean counter == census == audit | 2026-12-09 (`test_census_anchors.py`) |

## 2. Verification chain (Python/Julia)

| Row | Value | Last verified |
|---|---|---|
| L1–L4 reference chain | **PASS** | 2026-12-07 (`verify_repo.py` group D) |
| L5 3D BKM | SKIP locally (10–20 min) — **nightly** | nightly (`nightly.yml`, L5-full) |
| Monolith `verify_ns_full.py --ci` (tasks 1–15) | **PASS**, exit 0 | 2026-12-07 |
| Monolith exact NS benchmarks (16–22) | **PASS** (pinned 2026-11-11; re-run in **nightly**) | nightly (monolith-full) |
| pytest (tests/, incl. census anchors) | **21 passed**, 2 honest skips | 2026-12-09 |

## 3. The b-charge research suite (nsb-lab-research)

| Row | Value | Last verified |
|---|---|---|
| Base series T/A/B/C/D/E/G/F | **PASS** (golden match, rel 1e-9) | 2026-12-07 (S14) |
| Extended battery H/I/J/K | **PASS** (golden match) | 2026-12-07 (S14) |
| **S_sign** — the sign regression of the flux identity (`+sin θ_b`, fixed 2026-12-07) | **PASS**: slope div on +(n_b·ω) = 0.06238119412102829 ≈ sin θ_b; flipped = − | 2026-12-07 |
| Julia mirror (B = 118.638640, monitor = 0.999688) | **MANDATORY with Julia** (CI `research-golden` job); honest skip without | per push (CI) / nightly |
| Kolmogorov bridge numbers (η = 10…84 µm; V₁ = 4.2·10⁻¹⁵…2.5·10⁻¹² m³; m_abs = 1.2301157) | corrected 2026-12-07 (review item 2) | 2026-12-07 |
| **VQ battery** (item 7: Q1–Q4, NEG×3 controls, ARB×8 axes, TURB bound) | **ALL PASS** (`b_volume_predictions.py`, `summary_predictions.json`) | 2026-12-07 |
| **exp L — 3D annihilation** (item 6: Crow anti-parallel pair, n=128, B(t) collapse + control retention) | see `summary_dns.json` | 2026-12-07 |
| **exp M — forced turbulence** (item 8: ε measured directly, 𝔅/W vs ½ω_η scatter) | see `summary_dns.json` | 2026-12-07 |
| **b_monitor package** (item 14: standalone CLI, [PASS]/JSON contract, port vectors) | selftest **PASS** 4/4 (`test_b_monitor.py`) | 2026-12-07 |
| **Monographs from data** (item 13: `generate_monograph.py`, three epistemic levels) | RU+EN built from JSON (`monographs/generated/`) | 2026-12-07 |

## 4. The physics prediction registry (P1–P7)

| Row | Value | Last verified |
|---|---|---|
| P1–P4 (Paper 2: transit path, ejecta azimuth, phase decorrelation, per-cycle decrement) | executed, pinned | 2026-11-11 (`data/results/`) |
| P5 (chain vs parallel, pre-registered) | registered; needs independent N = L_coh/d | open |
| P6 (drift ratio — the displacement CHANNEL; the value of b is probe-invariant) | registered; needs DNS tracers | open |
| P7 (topology mix b_eff; exact deviations +1/30, +1/15) | registered; needs per-flow mixes | open |

## 5. The 3D boundary (3D_CLOSURE.md §7 table — quote with care)

| Row | Status |
|---|---|
| Braked screw wave = global smooth NSSol3D at γ = νk²; forced decay; screw choreography; ∫₀ᵀω bound; weak layer | **PROVED in Lean** |
| `HypothesisExpDecay` | an argument — proved for the screw envelope, NOT for arbitrary data |
| Global regularity for arbitrary data | **OPEN** (the Millennium question) |
| Turbulent cascades realize the triad-screw mechanism | **HYPOTHESIS** (P5–P6 layer) |

## 6. What changed in this round (the December review, 2026-12-07)

Items 1–5, 9–12, 15 executed as described in `CHANGES.md`; items 6–8, 13–14
(3D annihilation DNS, the preregistered VQ tolerances, the DNS-forced
water bridge, monographs-from-data, the monitor as a package) are the next
round — the groundwork (S14/S15 golden steps, the S_sign test, the census)
is in place for them.
