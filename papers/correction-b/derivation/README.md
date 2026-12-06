# `papers/correction-b/derivation/` — the derivation audit and the capture-cycle mechanism

> **Navigation:** [`papers`](../../README.md) › [`correction-b`](../README.md) › **`derivation`**

This folder answers the December-2026 scientific audit: *where is `b = 1/(4π+2√3)`
derived?* Two papers, in order:

1. **The audit** (`main.pdf`): what is exact, what is provably impossible
   (the no-go theorem for the static-triad class), what is defective.
2. **The mechanism** (`capture_cycle.pdf`): the physical derivation demanded by
   the audit — the capture cycle of the whirl with the strong trunk, whose
   cycle invariant is *exactly* `4π+2√3`.

## Contents

| File | Role |
|---|---|
| [`main.tex`](main.tex) / [`main.pdf`](main.pdf) | **Paper 1 — the audit** (8 pages): no-go theorem, scans, exact identities, version-A predictions |
| [`capture_cycle.tex`](capture_cycle.tex) / [`capture_cycle.pdf`](capture_cycle.pdf) | **Paper 2 — the capture-cycle mechanism** (7 pages): the whirl-trunk particle cycle, cycle path `(4π+2√3)R`, topology selection, falsifiable predictions |
| [`derive_b_scan.py`](derive_b_scan.py) | Paper 1: Block A exact identities (50 digits, mpmath) · Block B monomial no-go scan · Block C additive + spectral classes → `derivation_scan.json` |
| [`kirchhoff_triad.py`](kirchhoff_triad.py) | Paper 1: the **real** Kirchhoff three-vortex system (RK4): Lagrange relative equilibrium to 2.9e−12, invariant drifts, the factor-2 normalization check, the γ_eff(dt) step artifact → `kirchhoff_triad.json` |
| [`verify_capture_cycle.py`](verify_capture_cycle.py) | Paper 2: exact chord/cycle identities, the topology table, the strong trunk under impacts, the protocol applied **per capture cycle** on the live triad → `capture_cycle.json` |
| [`fig_gamma_eff.pdf`](fig_gamma_eff.pdf), [`fig_monomial_gap.pdf`](fig_monomial_gap.pdf), [`fig_cycle_decay.pdf`](fig_cycle_decay.pdf) | the figures of the two papers (source PNGs alongside) |
| [`derivation_scan.json`](derivation_scan.json), [`kirchhoff_triad.json`](kirchhoff_triad.json), [`capture_cycle.json`](capture_cycle.json) | pinned numerical protocols of both papers |

## Paper 1 — headline results

1. **No-go theorem.** Every dimensionless monomial `T^α Ω^β A^δ R^ε P^κ I^φ u^υ`
   of the equal-circulation Lagrange equilateral triad has the value
   `2^x·3^y·π^p` (rational x, y, p) — it can never equal `b`, which is
   transcendental. The auditor's enumeration program is therefore provably
   empty; executed anyway: 9,765,624 monomials, 0 exact hits, nearest miss
   `2^-4·3^(25/4)·π^-6` at **0.01498 %** below `b`.
2. **Spectral exclusion (exact).** The linearized equilateral relative
   equilibrium has characteristic polynomial `λ²(4π²λ²+9)²/(16π⁴)` — the mode
   ratios are `{0, ±1}`, algebraic, no new dimensionless number exists in the
   triad's internal clock.
3. **Additive class.** The only small-integer representations of `1/b` are
   `4π+2√3` itself — the definition restated, not a mechanism.
4. **Exact identities.** `sin θ_b = b`; `γ_step = −ln cos θ_b = −½ln(1−b²)`;
   `ε_b/ε = (1−b²)^{3/2}`; `k*_b/k* = (1−b²)^{3/8}`; and the exact K41
   commutation `k*_b η_b = k* η`.
5. **Version A, closed form.** `C_K^obs = C_K(1−b²)^{±1}`,
   `C_s^obs = C_s(1−b²)^{∓3/4}` (Lilly-compatible, both readings recorded);
   at the physical `b` the shift is ±0.39 % — below DNS uncertainty, hence
   falsifiable only through the b-scan at amplified `b`.
6. **Two new defects** (beyond the audit): the monograph's Hamiltonian
   normalization `H = −(1/4π)Σ_{i<j}` rotates the triad at **half** the
   Biot–Savart rate (measured ratio 0.5), and the monograph uses
   `b ≈ 0.0785` while the Lean core defines `b ≈ 0.0624` — the same name for
   two different constants.

## Paper 2 — the capture-cycle mechanism

The physical picture of the program's author, formalized: *a whirl with a
strong trunk moves through particles; they brake it through 90°-phase motions
as it sweeps them down and up, and it collapses under the impacts.*

* **The strong trunk** is the equilateral triad column — the Lagrange relative
  equilibrium (rigid; side drift 3.8e−15; under a 1e−3 impact the sides
  oscillate boundedly, no secular growth: *the trunk bends and survives*).
* **The capture cycle**: one revolution carried down (`2πR`), one collapse
  crossing along the vertex-to-vertex chord (`√3·R`, exact — Lemma 2), one
  revolution carried up (`2πR`), the exit crossing (`√3·R`).
* **The cycle invariant** is exactly `P/R = 4π+2√3 = 16.0304722294…`, and the
  braking share of one cycle is `b = R/P = 1/(4π+2√3)` — the repository
  constant to **all fifty pinned digits** (`sin θ_b = b`,
  `cos θ_b = 0.99805`, decrement `−ln cos θ_b = 1.9495e−3` per cycle).
  Terminology (post-audit): `b` is the **radius share** — one radius of path
  per cycle. The two chords make up `2√3/(4π+2√3) = 0.21609 = 2√3·b` of the
  path; reading b as the chord share is a different, falsifiable calibration
  (it would predict a 2.363% decrement per cycle, 12.13× the radius-share
  one) — excluded by the constant.
* **Topology — uniqueness of the decomposition.** `b(r,c) = 1/(2πr+√3·c)`:
  of all (r, c) cycles only the minimal closed cycle **(2, 2)** decomposes
  `4π+2√3` as `2πr+√3c` (uniqueness proved in Lean modulo the classical
  irrationality of `π²`, Legendre 1794 — Lindemann–Weierstrass is not
  needed). Honest scope: the theorem proves uniqueness of the decomposition;
  the physical identification of the measured constant with the minimal
  closed cycle is the post-factum input, and what uniqueness adds is that
  the fit is exclusive. The dimensionless transit path 16.03 core radii
  remains a DNS-falsifiable prediction (P1–P4 in the paper).
* **The step is physical.** `γ_eff(dt) → 0` (Paper 1, Lean-confirmed) means no
  *continuous* braking rate exists — the braking lives in countable collision
  events. One protocol step = one capture cycle
  (`T_cyc = (2+√3/π)·T ≈ 2.551` turnover periods). **Dual time convention**
  (post-audit, both first-class, exact conversion): per CYCLE the vorticity
  factor is `cos θ_b` (decrement 0.194760% per cycle, `γ_step = 1.9495e−3`);
  per REVOLUTION it is `cos^{1/2.5513}θ_b` (decrement **0.076382%**,
  `γ_rev = 7.6411e−4`, e-folding time **1308.7 ≈ 1309 revolutions**); the
  spectral ratios `ε_b/ε = cos³θ_b`, `k*_b/k* = cos^{3/4}θ_b` attach to the
  cycle (per revolution: `cos^{3/2.5513}θ_b`, `cos^{0.75/2.5513}θ_b`).
  Executed end-to-end on the real triad: the trunk stays equilateral (side
  deviation 2.2e−16) while `Ω_n = Ω_0·cos^n θ_b` to **7.6e−12** over eight
  cycles (`capture_cycle.json`, block `protocol_per_cycle`; machine-checked
  in `verification/lean4/capture_cycle_check.py`, 40/40 checks).
* **Status register** (§8 of the paper): geometry and algebra EXACT; the unit
  `J₀ = 1` impulse per cycle is **declared** (provisional, like `ℓ` in H1);
  the realization of the cycle in nature is a **hypothesis** with named
  measurements attached.

## Reproduce

```bash
python3 derive_b_scan.py          # ~1 min: exact identities + scans (writes derivation_scan.json)
python3 kirchhoff_triad.py        # ~1 min: real triad dynamics (writes kirchhoff_triad.json)
python3 verify_capture_cycle.py   # ~2 min: capture-cycle identities, topology, protocol-per-cycle (writes capture_cycle.json)
tectonic main.tex                 # rebuild Paper 1
tectonic capture_cycle.tex        # rebuild Paper 2
```

---

*Part of [wild8highlander/navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b) — see [`papers/correction-b/README.md`](../README.md) for the program context.*
