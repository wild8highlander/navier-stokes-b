# `papers/correction-b/derivation/` — the derivation audit and the capture-cycle mechanism

> **Navigation:** [`papers`](../../README.md) › [`correction-b`](../README.md) › **`derivation`**

This folder answers the December-2026 scientific audit: *where is `b = 1/(4π+2√3)`
derived?* Three papers, in order:

1. **The audit** (`main.pdf`): what is exact, what is provably impossible
   (the no-go theorem for the static-triad class), what is defective.
2. **The mechanism** (`capture_cycle.pdf`): the physical derivation demanded by
   the audit — the capture cycle of the whirl with the strong trunk, whose
   cycle invariant is *exactly* `4π+2√3`.
3. **The wave coupling** (`wave_coupling.pdf`): the answer to the second
   review — scope (wave ≠ vortex), coupling semantics, the pre-registered
   chain-vs-parallel test, the drift reading of b with its three competing
   values resolved as three probes of one constant (§5.3), and the b-family
   reconciliation with the C_S spread, with the stability of the constant
   proved exact: unique per topology, geometry noise damped by the path
   shares, the topology mixes exact rational multiples +1/30 and +1/15
   (§7.3).
   Russian summary: [`wave_coupling.ru.md`](wave_coupling.ru.md).

## Contents

| File | Role |
|---|---|
| [`main.tex`](main.tex) / [`main.pdf`](main.pdf) | **Paper 1 — the audit** (8 pages): no-go theorem, scans, exact identities, version-A predictions |
| [`capture_cycle.tex`](capture_cycle.tex) / [`capture_cycle.pdf`](capture_cycle.pdf) | **Paper 2 — the capture-cycle mechanism** (8 pages): the whirl-trunk particle cycle, cycle path `(4π+2√3)R`, topology selection, falsifiable predictions |
| [`wave_coupling.tex`](wave_coupling.tex) / [`wave_coupling.pdf`](wave_coupling.pdf) | **Paper 3 — the wave coupling** (12 pages, the second review): scope (wave ≠ vortex), the three meanings of coupling, the pre-registered chain test `cos^{αN}θ_b` with derived α, the ω-algebra and the three drift readings (one b, three probes — §5.3), the b-family with the one-b stability (uniqueness, damped geometry noise, exact mixes — §7.3) and the C_S spread |
| [`wave_coupling.ru.md`](wave_coupling.ru.md) | Russian summary of Paper 3 |
| [`derive_b_scan.py`](derive_b_scan.py) | Paper 1: Block A exact identities (50 digits, mpmath) · Block B monomial no-go scan · Block C additive + spectral classes → `derivation_scan.json` |
| [`kirchhoff_triad.py`](kirchhoff_triad.py) | Paper 1: the **real** Kirchhoff three-vortex system (RK4): Lagrange relative equilibrium to 2.9e−12, invariant drifts, the factor-2 normalization check, the γ_eff(dt) step artifact → `kirchhoff_triad.json` |
| [`verify_capture_cycle.py`](verify_capture_cycle.py) | Paper 2: exact chord/cycle identities, the topology table, the strong trunk under impacts, the protocol applied **per capture cycle** on the live triad → `capture_cycle.json` |
| [`verify_wave_coupling.py`](verify_wave_coupling.py) | Paper 3: the ω-identity and chord algebra, the three drift readings, the derived α and the chain table, the coupling algebra (c_Γ round-trip, O1 benchmark, Biot–Savart), the b-family mixes → `wave_coupling.json` |
| [`verify_b_stability.py`](verify_b_stability.py) | Paper 3 §5.3/§7.3: the probe invariance (one b, three probes), the harmonic equal-leg family, the perturbation damping shares, the exact mix multiples +1/30 and +1/15 → `b_stability.json` |
| [`fig_gamma_eff.pdf`](fig_gamma_eff.pdf), [`fig_monomial_gap.pdf`](fig_monomial_gap.pdf), [`fig_cycle_decay.pdf`](fig_cycle_decay.pdf) | the figures of the two papers (source PNGs alongside) |
| [`derivation_scan.json`](derivation_scan.json), [`kirchhoff_triad.json`](kirchhoff_triad.json), [`capture_cycle.json`](capture_cycle.json), [`wave_coupling.json`](wave_coupling.json), [`b_stability.json`](b_stability.json) | pinned numerical protocols of the papers |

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

## Paper 3 — the wave coupling (the second review)

The December-2026 second review accepted the hierarchy *b local and
universal; C_K couples along the wave; C_S is the population of the flow*
and demanded precision in eight places. The paper supplies all eight:

* **Scope (D1).** A wave is not a vortex: the potential wave is irrotational
  and its orbits carry no circulation; the capture cycle is claimed only for
  the **vortical carriers** — the breaking-wave barrel and Langmuir cells —
  with the irrotational sweep entering as "down and up". P1 carries the null
  control.
* **Coupling semantics (D2).** The U4 bridge `ε = w³/(C_K^{3/2}k²)` (algebra
  exact, identification provisional), the measured C_K as a spectral
  amplitude, and the Biot–Savart side coupling `Γ/(2πd)` — linear,
  superposing, not part of C_K. The reviewer normalization
  `C_K = c_Γ²/(2π)^{10/3}` is recorded as the exact round-trip
  `c_Γ = (2π)^{5/3}√C_K = 26.203` — OPEN as a measurement (O1; the bare
  triad benchmark `1/(8π³)` does not match).
* **Chain vs parallel, pre-registered (D3).** The exponent is DERIVED from
  the dual time convention alone: `α = 1/(2+√3/π) = 0.39195` (Lean bounds
  `1/3 < α < 2/5`); the chain factor `cos^{αN}θ_b` strictly decays in N
  while the parallel mean is `cos θ_b` for ANY N (≈ −0.195 %). The
  pre-registered test P5: correlate published C_S with the independently
  measured `N = L_coh/d`. The review's α = 1 fit through N ≈ 280
  (`cos²⁸⁰θ_b = 0.5793`) is one free parameter — at the derived α the same
  ratio needs N ≈ 714.
* **The drift reading (D4, D5).** R is the orbit-centre displacement; b =
  drift ratio = 6.24 %. The ω-algebra (`1+ω+ω² = 0`, machine-exact) proves
  three consecutive chords give zero net displacement — (3,3) cannot brake;
  two chords end at the third vertex with `√3·R`, the middle chord purely
  vertical. The honest tension (chord sum `√3·b = 0.108` vs tangency
  `b = 0.0624` vs vertical `(√3/2)·b = 0.054`) is three exact, pairwise
  distinct readings, separated by one DNS measurement (P6).
* **When braking (D6).** One law, two clocks: per cycle `0.194760 %`
  (`γ_step = 1.9495·10⁻³`), per revolution `0.076382 %` (`γ_rev =
  7.6411·10⁻⁴`, e-fold 1308.7 revolutions) — the mechanism reading is the
  per-cycle one.
* **The b-family (D8).** `b(r,c) = 1/(2πr+√3c)` with the constant as the
  minimal closed member; the topology mix `b_eff = Σ w_j·b(r_j,c_j)` gives
  +3.33 % (70/20/10) and +6.67 % (40/40/20) — of the order of the C_S
  spread; both placements of b (into C_K vs into the multiplier inside C_S)
  carried OPEN with the discriminator D-b (Version-A exponents ±1 vs ∓3/4,
  the amplified-b b-scan, the per-flow `b_eff` measurement). Transcendence
  and "fluid-only" caveats recorded (D7).

## Reproduce

```bash
python3 derive_b_scan.py          # ~1 min: exact identities + scans (writes derivation_scan.json)
python3 kirchhoff_triad.py        # ~1 min: real triad dynamics (writes kirchhoff_triad.json)
python3 verify_capture_cycle.py   # ~2 min: capture-cycle identities, topology, protocol-per-cycle (writes capture_cycle.json)
python3 verify_wave_coupling.py   # ~1 min: Paper 3 — chord algebra, drift readings, chain table, coupling algebra (writes wave_coupling.json)
python3 verify_b_stability.py     # seconds: Paper 3 §5.3/§7.3 — probe invariance, damping, exact mixes (writes b_stability.json)
tectonic main.tex                 # rebuild Paper 1
tectonic capture_cycle.tex        # rebuild Paper 2
tectonic wave_coupling.tex        # rebuild Paper 3
```

---

*Part of [wild8highlander/navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b) — see [`papers/correction-b/README.md`](../README.md) for the program context.*
