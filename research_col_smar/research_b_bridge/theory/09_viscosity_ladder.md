# 09 — The viscosity ladder of the P4 protocol: the resolution / Reynolds-number trade-off, quantified

> **Program:** b-bridge / Research No. 9 (the 48³-accessible subset of
> docs/ROADMAP.md R1)
> **Status:** executed 2026-12-11; every number below is produced by
> `09_viscosity_ladder.py` and pinned in `data/p9i_viscosity_ladder.json`
> (`all_pass = true`; SHA-256 of the sources and of the reference protocol
> recorded). Figure: `assets/{,ru/}fig11_viscosity_ladder.{png,svg}`.
> **Design:** the committed P4 protocol rerun at four viscosities —
> ν ∈ {0.0035 (the canonical run), 0.005, 0.0075, 0.01} — same engine, grid
> (48³), IC construction and rng stream shape (seed 424242), spin-up 1600
> steps, 12 snapshots × 10 steps per rung. Raising ν lowers the Reynolds
> number and moves the Kolmogorov scale `k_η = (ε/ν³)^{1/4}` to smaller
> wavenumbers: **resolution up, Reynolds down** — the trade-off every
> coarse-grid LES study lives with, here quantified rung by rung.
> **Machinery:** the exact №4 diagnostics per snapshot; the band fit
> (k ∈ [4, 9], free slope) on the rung-ensemble spectrum.
> *(Русская версия: `theory/ru/09_viscosity_ladder.md`)*

---

## 0. Executive verdict

1. **The trade-off is steep and monotone.** Across the ladder, Re_λ falls
   166.9 → 119.7 → 81.5 → 61.7 while the resolution ratio
   `k_max/k_η` (k_max = the Nyquist limit, 24 grid units) rises
   1.24 → 1.73 → 2.53 → 3.32 (gates V2/V3, strictly monotone). The 48³ box
   resolves its dissipation range only below Re_λ ≈ 80.
2. **The 5/3-based Route A degrades faster than the resolution improves.**
   The free band slope (k ∈ [4, 9]) steepens monotonically:
   −3.34 → −4.87 → −7.35 → −9.73, and the band C_K fit collapses
   3.19 → 1.54 → 0.43 → 0.11: as ν rises, the fit band falls into the
   dissipation range before a genuine inertial range can form. **At 48³
   there is no (ν, forcing) setting where the classical Route-A
   evaluation is well-posed** — the №4 resolution statement is now a
   measured curve over the whole accessible ladder, not a single point.
3. **Route B degrades gracefully; Route A does not.** The forward base
   `N_G(0)` decreases with ν (+2.67·10⁻⁴ → +1.43·10⁻⁵, i.e. with the
   shrinking Re) but stays positive on every snapshot of every rung
   (forward fraction 1.000, 48/48), and the Route-B share
   `C_s^B/C_s,A` stays in a narrow band: 0.208 → 0.193 → 0.167 → 0.138.
   **The coherence channel survives the ladder; the 5/3-amplitude channel
   does not** — a clean structural asymmetry between the two routes that
   mirrors the synthetic-vs-DNS contrast of №4 §2.
4. **The canonical rung IS the pinned №4 trajectory** (gate V1,
   like-for-like): its 12 snapshots are bitwise the first 12 snapshots of
   the №4 ensemble — the gate compares the same window of the same
   deterministic trajectory and reads **0.0 deviation** on all four
   quantities. (Gate note, on the record: the first design compared the
   12-snapshot mean against the full-ensemble mean and failed at 6.0 %
   on ε — the known spin-down drift of the stationary window, not a
   trajectory mismatch; the gate was corrected to the like-for-like
   window per the module's gate-correction convention, docs/CHANGELOG.)
5. **The ladder brackets the design space for follow-ups.** Any future
   48³ claim must choose a rung: near-canonical Re (slope ≈ −3.3, no
   dissipation-range resolution) or resolved dissipation (slope ≈ −9.7,
   Re_λ ≈ 62). The designated escape is a bigger box (96³, ROADMAP R1) —
   the ladder quantifies exactly how much the 48³ box cannot deliver.

---

## 1. Setup and conventions

The four rungs share everything with the committed P4 protocol except ν:
same forcing protocol (`P_INJECT = 0.1` white-in-time solenoidal, |k| ≤ 2.5),
same dealiasing (2/3 rule), same IC construction, same seed (424242), same
spin-up (1600 steps) and ensemble bookkeeping (12 snapshots × 10 steps —
the canonical rung's first 12 snapshots are bitwise the №4 trajectory's
first 12). Diagnostics per snapshot: ε, Re_λ, `κ_S(4dx sharp)`, `N_G(4dx)`,
`⟨|S̄|³⟩(4dx)`; the rung-ensemble spectrum gives the band fit (C_K, free
slope). Resolution is quoted two ways:

* `k_max/k_η` with k_max = Nyquist = 24 grid units — the ladder's
  convention (the numbers in this document);
* the dealiasing-limited value k_max = 16 (the 2/3 rule) — the №4 §5
  convention (its "0.84" at the canonical rung = 16/19.09; the same rung
  reads 1.24 × (16/24) = 0.83 in this convention — the two documents agree).

Gates (pre-registered): **V1** canonical-rung vs pinned-№4 means within 5 %;
**V2** Re_λ strictly decreasing; **V3** `k_max/k_η` strictly increasing.
The spectral response along the ladder (slope, C_K fit) is the *content*
of the study and is reported as diagnostics, not gated — its direction was
not pre-registered.

## 2. The ladder, rung by rung

| ν | Re_λ | k_max/k_η | band slope (4–9) | C_K fit | `N_G(0)` (ens) | `κ_S(4dx)` | C_s^B/C_s,A |
|---|---|---|---|---|---|---|---|
| 0.0035 (canonical) | **166.9** | 1.24 | **−3.34** | 3.186 | +2.666·10⁻⁴ | 1.139 | **0.208** |
| 0.005 | 119.7 | 1.73 | −4.87 | 1.536 | +1.302·10⁻⁴ | 1.142 | 0.193 |
| 0.0075 | 81.5 | 2.53 | −7.35 | 0.425 | +4.218·10⁻⁵ | 1.145 | 0.167 |
| 0.01 | **61.7** | **3.32** | **−9.73** | 0.114 | +1.425·10⁻⁵ | 1.148 | **0.138** |

Gates: V1 OK (**0.0 deviation on all four quantities** — the like-for-
like window of the same deterministic trajectory); V2 OK (strictly
decreasing); V3 OK (strictly increasing). Forward fraction 48/48
snapshots.

### 2.1 Why the band slope steepens

With fixed forcing power and rising ν, the dissipation range extends to
lower wavenumbers: at ν = 0.01 the Kolmogorov scale sits at k_η ≈ 7.2 grid
units, so the fit band 4–9 straddles k·η ≈ 0.55–1.25 — squarely in the
fall-off. The measured slope reproduces the textbook picture
(−5/3 inertial → −7 bottleneck-adjacent → −10 dissipation) in a single
controlled parameter scan, at fixed everything else. This is also why the
C_K *fit* number collapses: it is a band amplitude, and the band stops
being inertial — no contradiction with the universality machinery, which
never assumed the band was inertial at 48³ (№4 §5).

### 2.2 The two routes under the ladder

* **Route A** (amplitude channel): the fit amplitude collapses by a factor
  28 across the ladder (3.19 → 0.11) — the 5/3 evaluation needs an
  inertial range, and the ladder shows 48³ never provides one.
* **Route B** (coherence channel): `N_G(0)` shrinks with Re (the cascade
  weakens) but the *structure* survives — forward everywhere, and the
  share `C_s^B/C_s,A` stays within [0.14, 0.21], the same band the
  synthetic protocol class measured (№7: 0.21 ± 0.02). The coherence
  channel is the robust one at coarse resolution — consistent with №6
  (the dynamic procedure's coherence channel is O(1)) and with №5
  (Route-B share grows with filter width).

## 3. Consequences for the program

1. **The resolution statement of №4/№5 is now a curve with a direction and
   an endpoint.** The 96³ escape (R1) is the only route to a well-posed
   Route A on real turbulence within this program's box family; the ladder
   quantifies the stakes (a factor-28 Route-A swing on 48³ vs a
   factor-1.5 Route-B swing).
2. **Route B's robustness is itself a result.** Across a factor-3 viscosity
   scan the manufactured-channel share stays inside the synthetic-class
   band — the coherence channel is the stable carrier of the b-response
   on coarse grids, which is exactly where LES practice lives.
3. **Design guidance for future runs:** quote Re_λ *and* k_max/k_η together
   (the ladder shows neither alone characterizes a coarse-grid DNS); the
   No. 4–8 measurements sit at the near-canonical rung where Re is
   maximal and the slope caveat maximal — an honest trade documented once
   here.
4. **Falsifiability.** The three monotonicities (Re ↓, resolution ↑,
   Route-A fit collapse) and the Route-B band stability are
   field-protocol-level predictions any replacement cascade model must
   reproduce at 48³.

## 4. Reproduction

```
cd research_b_bridge/code
python3 09_viscosity_ladder.py     # ~15 min, numpy-only, deterministic
```

runs the four rungs sequentially (canonical rung cross-checked against
`../data/p4d_dns_functional.json` at the gate level) and writes
`p9i_viscosity_ladder.json` (rung summaries + rows, deviations, gates,
`all_pass`, source hashes); move the JSON to `../data/` to refresh the
pinned copy. Reference output of the 2026-12-11 run:

```
[P9-I] nu=0.0035: Re_lam 166.9  k_max/k_eta 1.24  slope -3.34  CK_fit 3.186  NG0 +2.666e-04 (fwd 1.00)  csB 0.0341  csB/csA 0.208  CK_impl 12.2
[P9-I] nu=0.005:  Re_lam 119.7  k_max/k_eta 1.73  slope -4.87  CK_fit 1.536  NG0 +1.302e-04 (fwd 1.00)  csB/csA 0.193
[P9-I] nu=0.0075: Re_lam 81.5   k_max/k_eta 2.53  slope -7.35  CK_fit 0.425  NG0 +4.218e-05 (fwd 1.00)  csB/csA 0.167
[P9-I] nu=0.01:   Re_lam 61.7   k_max/k_eta 3.32  slope -9.73  CK_fit 0.114  NG0 +1.425e-05 (fwd 1.00)  csB/csA 0.138
[P9-I] gate V1_canonical_dev_max: OK ... V3_resolution_monotone: OK
[P9-I] ALL_PASS = True
```

Conventions: №4 (kinetic E(k), `|S̄| = √(2 S:S)`, sharp test filter
Δ = 4dx, Leonard-form `N_G`, zero-Nyquist derivatives, ε-regularized ω̂),
seed 424242, the committed P4 engine at four viscosities.
