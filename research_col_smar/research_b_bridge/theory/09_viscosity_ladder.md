# 9 — The viscosity ladder: the resolution / Reynolds-number trade-off of the P4 protocol

> **Protocol:** `data/p9i_viscosity_ladder.json`; **script:**
> `code/09_viscosity_ladder.py`.
> **Program:** b-bridge / Research No. 9 — the 48³-accessible subset of
> `docs/ROADMAP.md` R1.
> **Status:** executed 2026-12-11; every number below is produced by
> `09_viscosity_ladder.py` and pinned in
> `data/p9i_viscosity_ladder.json` (`all_pass = true`; gates V1–V3).
> Figure: `assets/{,ru/}fig11_viscosity_ladder.{png,svg}`;
> GIF: `assets/gif16_viscosity_ladder.gif`.
> **Design:** the committed P4 protocol re-run at four viscosities
> ν = 0.0035 / 0.005 / 0.0075 / 0.01 (seed 424242, 48³, dt = 0.004,
> 1600-step spin-up, 12 snapshots × 10 steps per rung), Δ = 4 dx sharp,
> the identical engine and diagnostics.
> **Resumable:** every finished rung is cached under `cache/`, keyed by
> the SHA-256 of the DNS engine, so a rung is never re-simulated.
> *(Русская версия: `theory/ru/09_viscosity_ladder.md`)*

---

## 0. Executive verdict

The committed protocol runs at ν = 0.0035, where k_η = 16.0 grid units and
k_max/k_η = **1.50**: the dissipation range is only marginally inside the
box, and the free band k ∈ [4, 9] has slope −2.84 — the Route-A side of the
universality curve is ill-posed (№4 §5, №5 §3.3). №9 walks the viscosity
ladder and turns that caveat into a **directed curve**. Four results:

1. **The trade-off is monotone and steep.** Re_λ falls **118.5 → 91.6 →
   66.8 → 53.0** (−55 % over the ladder) while k_max/k_η rises
   **1.50 → 1.97 → 2.74 → 3.50** (×2.3). The dissipation range moves
   steadily into the box: the canonical 48³ configuration barely contains
   it, the ν = 0.01 rung holds it with a factor 3.5 to spare.
2. **Resolving the dissipation range does not create an inertial
   range.** The free-band slope gets *steeper*, not shallower:
   **−2.84 → −3.70 → −4.82 → −5.96** — and it was already steeper than
   the Kolmogorov −5/3 = −1.67 at the canonical rung (the band k = 4…9
   is dissipation-dominated from the start). The C_K fit of the band
   collapses (**2.09 → 0.33**) and its residual rms grows
   (**0.33 → 1.19**). The "C_K" of the fit is therefore a *diagnostic
   of the band*, not a measurement of the Kolmogorov constant. This is the strongest quantitative statement
   the module can make about the 48³ limit, and it is a negative one.
3. **The coherent base is resolution-dependent.** `N_G(0)` at
   Δ = 4 dx sharp falls by a factor **4.2** along the ladder
   (**+4.481·10⁻⁴ → +1.071·10⁻⁴**), while the forward fraction stays
   at **100 %** at every rung (12/12 snapshots, 48/48 overall) — the
   *sign* of the coherent base is a property of the field at every
   resolution, its *magnitude* is a property of the configuration.
4. **The two routes separate, not converge.** The Route-B share
   `C_s^B/C_s,A` falls **0.71 → 0.51** (the Route-A prior is nearly
   constant, 0.1615 → 0.1601, because κ_S stays on its plateau,
   1.152 → 1.171), so the Route-B injection *weakens* relative to
   Route A as the dissipation range is resolved — and the C_K-implied
   value *rises* **2.37 → 3.66**, away from the Lilly anchor.

Every rung is a 12-snapshot sample of the same deterministic protocol;
the canonical rung reproduces the pinned №4 ensemble **snapshot by
snapshot bitwise** (ε, N_G(0), κ_S and Re_λ all at deviation 0.0) —
see §5.

## 1. The ladder

| ν | ε | Re_λ | k_η (grid) | k_max/k_η | band slope | C_K fit | κ_S(4 dx) | N_G(0) | fwd | C_s^B | C_s^A | share | C_K-implied | fit rms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0035 | 2.806·10⁻³ | **118.5** | 15.99 | **1.500** | −2.842 | 2.087 | 1.15166 | **+4.481·10⁻⁴** | 12/12 | 0.11454 | 0.16146 | **0.7096** | 2.370 | 0.327 |
| 0.0050 | 2.751·10⁻³ | 91.6 | 12.18 | 1.971 | −3.696 | 1.423 | 1.15985 | +3.826·10⁻⁴ | 12/12 | 0.10678 | 0.16088 | 0.6639 | 2.590 | 0.563 |
| 0.0075 | 2.485·10⁻³ | 66.8 | 8.76 | 2.740 | −4.819 | 0.699 | 1.16953 | +2.146·10⁻⁴ | 12/12 | 0.09442 | 0.16022 | 0.5896 | 3.034 | 0.874 |
| 0.0100 | 2.206·10⁻³ | **53.0** | 6.85 | **3.503** | **−5.962** | 0.329 | 1.17077 | **+1.071·10⁻⁴** | 12/12 | 0.08204 | 0.16013 | **0.5126** | **3.656** | 1.191 |

(the free band is k ∈ [4, 9] in grid units; the C_K fit is the
Kolmogorov-constant fit of that band with the prior C_K = 1.5, the
Route-A prior uses the measured κ_S; `fwd` is the fraction of snapshots
with N_G(0) > 0.)

## 2. The trade-off (gates V2, V3)

Both directions are **strictly monotone** across the four rungs, which
is what the pre-registered gates V2 and V3 require:

* Re_λ: 118.5 → 91.6 → 66.8 → 53.0 (strictly decreasing);
* k_max/k_η: 1.50 → 1.97 → 2.74 → 3.50 (strictly increasing).

The top rung reaches k_max/k_η = 3.50, comfortably above the ≥ 1.5
the design anticipated: at ν = 0.01 the dissipation range is well
inside the box. The price is a Reynolds number of 53.0 — a regime in
which the Route-B measurements of §4 are no longer the regime the
program claims to describe.

**What the trade-off buys and what it costs.** Going from the canonical
rung to ν = 0.005 buys k_max/k_η = 1.50 → 1.97 and costs 23 % of Re_λ.
Going all the way to ν = 0.01 buys a factor 2.3 in resolution and costs
55 % of Re_λ, and — see §3 — buys **no inertial range at all**: the
band slope runs away from −5/3.

## 3. The spectrum response: the negative result

This is the part of the ladder that answers the module's oldest open
question. The idea behind the viscosity ladder was: *resolve the
dissipation range and the inertial range will appear*. It does not.

| ν | band slope | distance from −5/3 | C_K fit | fit rms |
|---|---|---|---|---|
| 0.0035 | −2.842 | 1.175 | 2.087 | 0.327 |
| 0.0050 | −3.696 | 2.029 | 1.423 | 0.563 |
| 0.0075 | −4.819 | 3.152 | 0.699 | 0.874 |
| 0.0100 | −5.962 | 4.295 | 0.329 | 1.191 |

The band slope is **already steeper than the Kolmogorov value** at the
canonical rung: −2.842 against −5/3 = −1.667. The band k = 4…9 is
dissipation-dominated *from the start* — this is №4 §5’s “no inertial
range at 48³” in a number. Bringing the dissipation range into the box
makes the band **steeper still**: the distance from −5/3 grows by a
factor 3.7 along the ladder, and the C_K fit of the band falls by a
factor 6.3 while its residual rms grows by a factor 3.6. The fit is not
converging on a constant; it is degenerating.

The reading is unambiguous, and the atlas states it as a law (row D2):
**the slope tracks where the band sits relative to k_η.** In k_η units
the band k = 4…9 occupies 0.25–0.56 at the canonical rung and
0.58–1.31 at the top; the D2 prediction — *a band at k_η ≥ 0.4 must
give a slope of −4 or steeper and a C_K fit at or below 1.0* — is met
by rungs 3 and 4 (−4.82 / −5.96 and 0.70 / 0.33), while rungs 1 and 2
(band below k_η = 0.4, slopes −2.84 / −3.70) sit exactly where the law
allows them to sit. The 96³ run of №13
confirms the same law from the other side (band 0.41–0.91: slope
−4.24, C_K fit 0.962). The "C_K" column of §1 is therefore not a
measurement of C_K at any rung — it is the quantity the module's
Route-A prior is *compared against*, and its collapse is the honest form
of the resolution statement that №4 §5 and №5 §3.3 could only state
qualitatively. The canonical rung's own numbers (slope −2.842, C_K fit
2.087 on 12 snapshots against №4's −2.848 and 2.170 on 24) show the
same picture at the two sampling lengths.

## 4. The coherence base along the ladder

The coherent base `N_G(0)` at Δ = 4 dx sharp falls by a factor **4.2**
along the ladder:

| ν | N_G(0) | forward | C_s^B | C_s^A | share | C_K-implied |
|---|---|---|---|---|---|---|
| 0.0035 | +4.481·10⁻⁴ | 12/12 | 0.11454 | 0.16146 | 0.7096 | 2.370 |
| 0.0050 | +3.826·10⁻⁴ | 12/12 | 0.10678 | 0.16088 | 0.6639 | 2.590 |
| 0.0075 | +2.146·10⁻⁴ | 12/12 | 0.09442 | 0.16022 | 0.5896 | 3.034 |
| 0.0100 | +1.071·10⁻⁴ | 12/12 | 0.08204 | 0.16013 | 0.5126 | 3.656 |

Three things are worth separating here:

* **the sign is robust** — the forward fraction is 100 % at every rung,
  48/48 snapshots; consistent with №8's population result (96/96) and
  with №11's per-configuration check (24/24 at every filter width);
* **the magnitude is configuration-dependent** — a factor 4.2 across a
  factor 2.9 in ν. This is *not* a contradiction of №8: №8 varied the
  forcing stream at fixed ν, this study varies ν itself; the two
  experiments measure different axes;
* **the Route-A prior is nearly constant** (0.16146 → 0.16013) because
  κ_S(Δ = 4 dx) stays on its plateau at every rung (1.152 → 1.171), so
  the movement is entirely on the Route-B side: the injection weakens
  from 71 % to 51 % of the Route-A value, and the C_K-implied value
  consequently moves **away** from the Lilly anchor (2.37 → 3.66).

**Interpretation.** The coherent base at a *fixed* test filter Δ = 4 dx
is a coherence signal measured inside the dissipation range. As the
dissipation range is brought fully into the box, that signal is diluted
by the growing Leonard term, exactly as the filter-axis study of №11
finds on the other axis (the ratio decays with Δ on the 48³ fields).
The two results are the same statement seen from two directions: **the
coherence channel is a statement about a ratio between the odd
insertion and the dynamical base, and both ratios are
configuration-dependent.**

## 5. Gates V1–V3

| gate | threshold | measured | result |
|---|---|---|---|
| V1 the canonical rung reproduces the pinned №4 rows snapshot by snapshot | max abs deviation ≤ 1e-12 | **0.0** (ε 0.0, N_G(0) 0.0, κ_S 0.0, Re_λ 0.0 — bitwise) | OK |
| V2 Re_λ strictly decreases along the ladder | monotone | 118.5 → 91.6 → 66.8 → 53.0 | OK |
| V3 k_max/k_η strictly increases along the ladder | monotone | 1.50 → 1.97 → 2.74 → 3.50 | OK |

### The V1 first-design record (kept, not hidden)

The **first design** of V1 asked the canonical rung (12 snapshots) to
reproduce the pinned №4 **ensemble means** (24 snapshots) to 5 % on ε,
Re_λ, N_G(0) and κ_S. It **failed** on ε (measured deviations, retained
in the protocol as `provenance.canonical_rung_devs`):

| quantity | first design: ensemble-mean deviation | bound |
|---|---|---|
| eps | **6.4 %** | 5 % |
| NG0 | 7.9 % | 5 % |
| re_lambda | 0.84 % | 5 % |
| kappa_filt | 0.09 % | 5 % |

The diagnosis is **not** a different physics: ε drifts by ≈ 11 % over
the 12-snapshot window (2.986·10⁻³ → 2.639·10⁻³, snapshots 0 → 11 of
the pinned trajectory), so the short-sample mean sits above the
long-sample mean of the *same* trajectory. The configuration is in fact
identical, snapshot by snapshot, bitwise.

The gate was therefore re-registered as the **direct** test of the same
question — *is the canonical rung the pinned №4 configuration?* — which
is **stronger** than the 5 % proxy: the snapshot-level comparison to
10⁻¹² absolute (V1, above; measured 0.0). The ensemble-mean deviations
are retained in the protocol as diagnostics, and the first-design
failure is recorded in the protocol's `first_design_record`. This is
the module's convention: a gate that fails at its first design is
filed with its diagnosis, not quietly re-tuned.

## 6. Consequences for the program

1. **The resolution statement becomes a curve, with a price.** The
   program can now say *what* it would take to hold the dissipation
   range at 48³ (k_max/k_η ≥ 1.97 already at ν = 0.005) and *what that
   costs* (Re_λ 118 → 92, and at the top of the ladder → 53).
2. **The Route-A side of the curve cannot be repaired at 48³.** The
   band slope tracks the band's position in k_η units (row D2) and
   steepens monotonically as the dissipation range is resolved. The
   only remaining route to a measured C_K is a band outside the
   dissipation range — which is why the 96³ run (№13) and the
   forced-stationary variants (№19, №20) are the highest-value items.
3. **The coherent base is a configuration-dependent quantity, and its
   sign is not.** The ladder adds a second, independent piece of
   evidence for the population reading of №8/№10: the magnitude of the
   coherent base moves by a factor 4.2 when the *configuration*
   changes (while its sign survives 48/48 snapshots).
4. **The Route-B injection weakens as the dissipation range is
   resolved** (share 0.71 → 0.51). The *relative* claim of №4 (the
   channel competes with the dynamical base at the canonical ν) remains
   valid for the canonical ν; it is not a resolution-independent
   constant.

## 7. Reproduction

```
cd research_b_bridge/code
python3 09_viscosity_ladder.py     # ~12-14 min per rung (four rungs)
```

Each finished rung is written to `cache/p9i_rung_nu<nu>.json` together
with the SHA-256 of the DNS engine, so an interrupted ladder resumes
without re-simulating what it already measured. Reference verdict — see
the protocol's `gate_results` (V1 measured 0.0, bitwise; V2 and V3
monotone; `all_pass = true`).

Conventions: those of №4/№5 (kinetic E(k), `|S̄| = √(2 S:S)`, the Leonard
form of `N_G`, the Δ = 4 dx sharp filter), applied unchanged to four
viscosities of the same deterministic protocol.
