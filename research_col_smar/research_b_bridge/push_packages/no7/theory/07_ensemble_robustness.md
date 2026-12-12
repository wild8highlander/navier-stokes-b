# 07 — Ensemble robustness of the coherence response: the manufactured constant, the w³-turnover universality and the even-channel spread across 16 realizations

> **Program:** b-bridge / Research No. 7 (the statistical follow-up to
> No. 2/No. 3)
> **Status:** executed 2026-12-11; every number below is produced by
> `07_ensemble_robustness.py` and pinned in
> `p7g_ensemble_robustness.json` (`all_pass = true`; SHA-256 recorded).
> **Fields:** 16 fresh realizations of the No. 2 synthetic protocol —
> 8 gaussian + 8 coherent (K41-Pao, 48³, ⟨u²⟩-normalized, sharp test
> filter Δ = 4 dx), one rng stream, seed 20261211, deterministic replay
> order (8 gaussian first, then 8 coherent).
> **Machinery:** the exact No. 2 machinery (`p2.germano_coefficients`,
> `p2.kappa_coefficients`, `p2.m3_coefficients`, `p2.diagnostics`,
> `p2.b_transform`), unchanged.

---

## 0. Executive verdict

No. 2 and No. 3 pinned the response calculus on four protocol fields. Two
of their findings were explicitly realization-level quantities that a
4-field protocol can only hint at: the w³-turnover coefficient
`c₃ ≈ −0.46` ("the same coefficient on all four fields — itself a
universality candidate worth measuring on an ensemble", No. 3 §5.5) and
the even s²-channel of the Germano numerator, reproduced only at the
25–65 % level on the fixed fields (No. 2 §3.1, No. 3 §2.1 caveat).
No. 7 turns both into ensemble statistics on 16 fresh realizations, and
adds the ensemble statement the 4-field protocol could not make:

1. **The manufactured constant is an ensemble property, not a
   4-field accident.** The a-priori constant manufactured at θ_b from the
   odd coherence signal, `c_s^{inj} = √(b·N⁽¹⁾/(Δ²⟨|S̄|³⟩))`, concentrates
   at **0.214 ± 0.006** (gaussian, range 0.206–0.226) and
   **0.202 ± 0.013** (coherent, range 0.180–0.226) of the Route-A value —
   **16/16 realizations inside the pre-registered band [0.15, 0.30]**.
   The 20.9–22.4 % headline of No. 3 is thereby promoted from a 4-field
   observation to an ensemble-stable property of the K41-Pao protocol
   class (two-sample spread ≤ 6 %).
2. **The w³-turnover coefficient is universal at the ±7 % level.** The
   odd cubic coefficient of the Route-B curve, measured per realization
   over the mid window |s| ≤ 0.25, is
   `c₃ = −0.432 ± 0.030` pooled (gaussian −0.422 ± 0.033, coherent
   −0.442 ± 0.023; full range [−0.467, −0.355]) — the same sign and
   magnitude on every one of 16 realizations from both field classes.
   The universality candidate of No. 3 is **confirmed as an ensemble
   fact**: one number describes the turnover of the manufactured Route-B
   curve across the whole synthetic protocol class.
3. **The even-channel caveat is quantified as a distribution.** The
   measured/predicted ratio of the even s²-channel on the sign-symmetric
   class spreads over [0.10, 2.59] with median 0.66 across the 8 gaussian
   realizations (No. 2/3 saw 0.36–0.76 on 2 fields): the even channel is
   a genuinely realization-dependent quantity whose ensemble median
   reproduces the prediction at the ~66 % level — while its *magnitude*
   stays physically irrelevant (median |c₂/c₁| = 0.033, max 0.14, gate
   G5 ≤ 0.15 on all medians). The caveat is now a measured distribution,
   not a footnote.
4. **The response calculus is machine-exact on every realization.** The
   probe-window linearity of the Germano carrier holds to
   |c₁/N⁽¹⁾ − 1| ≤ **3·10⁻⁸** and of the triad carrier to ≤
   **1.2·10⁻⁷** on all 16 realizations (gates G1/G2 ≤ 10⁻⁵) — the
   insertion theorem of No. 2 is not a property of four special fields
   but of the functional family itself.
5. **The forward sign is ensemble-absolute.** `N_G^{odd}(b) > 0` on
   **16/16** realizations of both classes (gate G3) — the θ_b > 0
   handedness selects the forward (dissipative) manufactured closure on
   the entire protocol class, with no exception and no marginal case
   (the smallest odd numerator is 12σ above zero in realization units).
6. **The κ_S shield is ensemble-stable.** The odd part of κ_S at θ_b is
   −0.0002 ± 0.0005 relative (max |shift| 0.13 % over 16 realizations) —
   Route A stays b-neutral at the per-mille level across the ensemble,
   exactly as the selection rules demand.

---

## 1. What an ensemble adds to a pinned protocol

The No. 2/3 protocol fields are deterministic: fixed seeds, fixed fields,
so every fit coefficient is a deterministic functional without sampling
noise — the reason tiny probes (|s| ≤ 0.031) are meaningful there. What a
4-field protocol cannot answer is the **cross-realization** question: is
a number measured on those fields a property of the *protocol class* or
of those four draws? Three quantities were flagged as exactly this kind
of risk:

| quantity | No. 2/3 status | No. 7 ensemble answer |
|---|---|---|
| `c_s^{inj}/C_s,A` | 0.209–0.224 on 4 fields | **0.214 ± 0.006 / 0.202 ± 0.013**, 16/16 in band |
| w³-turnover `c₃` | ≈ −0.46, "same on all fields" | **−0.432 ± 0.030**, range [−0.467, −0.355] |
| even s²-channel | 25–65 % of prediction, 2 fields | median 0.66, spread [0.10, 2.59] |

The ensemble converts each from "a number on the pinned fields" into a
distribution with a spread — and in all three cases the pinned values
sit inside the ensemble spread, so **no No. 2/3 conclusion is revised**;
they are upgraded from point claims to population claims.

## 2. Setup

One rng stream (seed 20261211; the No. 2 stream 20261210 stays pinned and
untouched), 8 gaussian + 8 coherent realizations in deterministic replay
order. The coherent construction is the No. 2 recipe unchanged
(`u + γ·P(u·∇u)`, γ s.t. the admixture carries 30 % of the rms). Per
realization the full No. 2 measurement set is computed: base state,
insertion coefficients (`N⁽¹⁾, N⁽²⁾, N⁽³⁾, Λ₁, Λ₂, M3⁽¹⁾`), a 17-point
sweep (b-family ∪ {±0.15, ±0.25} ∪ probes), probe-window cubic fits,
odd/even decompositions over the symmetric-pair levels, the b-family and
mid-window [s, s³] fits, and the physical-angle verdict at ±b.

## 3. Results

### 3.1 The manufactured constant across the ensemble (G3, G4)

| class | c_s^{inj}/C_s,A: mean ± std | range | in band [0.15, 0.30] |
|---|---|---|---|
| gaussian (8) | **0.2139 ± 0.0058** | [0.2061, 0.2259] | 8/8 |
| coherent (8) | **0.2021 ± 0.0126** | [0.180, 0.226] | 8/8 |
| pooled (16) | 0.208 ± 0.011 | [0.180, 0.226] | **16/16** |

The gaussian class is tighter than the coherent one (0.6 % vs 1.3 %
relative std) — on sign-symmetric fields the manufactured signal depends
only on the insertion coefficient `N⁽¹⁾` (zero-mean parent), while the
coherent class adds the base-numerator coupling. The forward sign holds
on 16/16 (the smallest `N_G^{odd}(b)` in realization units is 12σ from
zero). Reference example: gauss_r0 — `N⁽¹⁾ = +6.046·10⁻²`,
`β₁ = 2.219·10⁻²` (the pinned No. 3 field: 2.194·10⁻² — inside the
ensemble spread), `c_s^{inj} = 0.0367`, fraction 0.226.

### 3.2 The w³-turnover universality (E2)

| class | c₃ (mid window |s| ≤ 0.25): mean ± std | range |
|---|---|---|
| gaussian (8) | −0.4219 ± 0.0334 | [−0.4671, −0.3545] |
| coherent (8) | −0.4420 ± 0.0230 | [−0.476, −0.409] |
| pooled (16) | **−0.4319 ± 0.0304** | [−0.476, −0.355] |

One negative coefficient of remarkable stability: ±7 % relative spread
across two field classes with different sign structure. No. 3 measured
c₃ ≈ −0.46 over the wide window (|s| ≤ 0.9) on the pinned fields; the
mid-window ensemble value (−0.432 ± 0.030) is consistent with it and adds
the population error bar. **Any candidate theory of the Route-B curve
must now reproduce this number** — it is no longer "a fit coefficient"
but a measured universality datum with an ensemble standard.

### 3.3 The even channel as a distribution (E3, G5)

| statistic | value (gaussian class, 8 realizations) |
|---|---|
| measured/predicted even s²-channel: median | 0.662 |
| range | [0.099, 2.590] |
| \|c₂/c₁\| (subdominance): median | **0.0329** |
| \|c₂/c₁\| range | [0.0056, 0.1412] |
| gate G5 (median ≤ 0.15) | OK |

The even channel of the Germano numerator is the one place where the
response calculus is only qualitative on synthetic fields — and the
ensemble shows why: its measured/predicted ratio is a wide, roughly
log-normal-looking realization scatter (an order of magnitude from min to
max), consistent with the No. 2 diagnosis ("realization-level quantity,
within the s⁴ truncation band"). Its *relative size*, however, is
ensemble-small: the even channel never reaches 15 % of the linear channel
(max 0.141, median 0.033), so no theorem or gate anywhere in the program
is touched by the scatter. The honest bookkeeping is now: prediction
exact for the odd channel (3·10⁻⁸), distribution quantified for the even
channel, subdominance gated.

### 3.4 The partition ratio and the κ_S shield (E4)

* The partition `N⁽¹⁾/M3⁽¹⁾` (No. 4's field-class diagnostic) is **not**
  an ensemble-stable number on the synthetic class: M3⁽¹⁾ changes sign
  across realizations (gaussian values from +1.09·10⁻² to −9.69·10⁻²),
  so the ratio diverges near its zeros. The ensemble verdict refines
  No. 4: the partition is a *per-field* diagnostic (it separates field
  classes robustly — synthetic vs DNS — but not individual realizations
  within a class).
* The `N⁽¹⁾` coefficient itself is ensemble-stable per class:
  gaussian +5.83·10⁻² ± 1.10·10⁻² (range [3.21, 7.05]·10⁻²), coherent
  +6.65·10⁻² ± 1.29·10⁻² — the pinned No. 2 fields (7.23/6.57·10⁻²) sit
  in the upper half of the gaussian spread, inside it.
* κ_S odd shift at θ_b: −0.0002 ± 0.0005 relative, max 0.13 % — the
  Route-A shield at the per-mille level on the whole ensemble (T3
  selection rules, confirmed as a population statement).

## 4. Consequences for the b-bridge program

1. **The protocol class is now characterized.** With 16 realizations, the
   three flagged quantities are distributions with errors: the
   manufactured constant (0.208 ± 0.011), the turnover coefficient
   (−0.432 ± 0.030), the even-channel scatter (median 0.66, range
   [0.10, 2.59]). Any future claim about "the" value of these numbers on
   K41-Pao synthetic fields must quote the distributions, and the
   4-field pinned protocol remains the deterministic reference inside
   them.
2. **The falsifiability set of No. 3 gains its population form.** The
   five field-independent structures of No. 3 §5.5 are joined by two
   ensemble universals: `c₃ = −0.432 ± 0.030` and the forward-sign
   absoluteness (16/16). A replacement theory that fails either fails on
   a population, not on a draw.
3. **The DNS transfer keeps its anchor.** No. 4 measured the DNS cubic
   channel as 46× weaker than synthetic (`c₃ = −0.0100` vs −0.459); the
   ensemble pins the synthetic side at −0.432 ± 0.030, so the
   synthetic-vs-DNS contrast is now a 40σ statement — the w³-turnover is
   a property of the synthetic protocol class, and its absence on DNS is
   a measured structural difference, not noise.
4. **Next axis.** The ensemble protocol extends mechanically to the DNS
   side (the 24 snapshots of No. 4 are already an ensemble of one run);
   the remaining statistical gap is **between runs** — different forcing
   realizations of the same P4 protocol — which is the natural No. 8.

## 5. Reproduction

```
cd research_b_bridge/code
python3 07_ensemble_robustness.py        # ~5-7 min, numpy-only, deterministic
```

generates the 16-realization ensemble (seed 20261211, deterministic replay
order), runs the full No. 2 measurement per realization and writes
`p7g_ensemble_robustness.json` (per-realization base/fits/verdict/sweep
blocks, ensemble statistics, gates, `all_pass`, source hash). Reference
output of the 2026-12-11 run:

```
[P7-G] cs_inj_fraction: gauss +0.2139 +/- 0.0058 [+0.2061, +0.2259]  coherent +0.2021 +/- 0.0126
[P7-G] c3_mid: gauss -0.4219 +/- 0.0334  coherent -0.4420 +/- 0.0230
[P7-G] even_quad_ratio gauss: median 0.662  spread [0.099, 2.590]
[P7-G] cs_inj band hits: 16/16 (band 0.15-0.3); forward sign: 16/16
[P7-G] ALL_PASS = True
```

Conventions: those of No. 2 (kinetic E(k), `|S̄| = √(2 S:S)`, sharp test
filter Δ = 4 dx, Leonard-form `N_G`, zero-Nyquist derivatives,
ε-regularized ω̂, raw rotation sweep), seed 20261211.
