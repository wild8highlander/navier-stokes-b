# 9 — The viscosity ladder: the resolution / Reynolds-number trade-off of the P4 protocol

> **Program:** b-bridge / Research No. 9 — the 48³-accessible subset of
> `docs/ROADMAP.md` R1.
> **Status:** executed 2026-12-11; every number below is produced by
> `09_viscosity_ladder.py` and pinned in
> `data/p9i_viscosity_ladder.json` (`all_pass = true`; gates V1–V3).
> Figure: `assets/{,ru/}fig11_viscosity_ladder.{png,svg}`.
> **Design:** the committed P4 protocol re-run at four viscosities
> ν = 0.0035 / 0.005 / 0.0075 / 0.01 (seed 424242, 48³, dt = 0.004,
> 1600-step spin-up, 12 snapshots × 10 steps per rung), Δ = 4 dx sharp,
> the identical engine and diagnostics.
> **Resumable:** every finished rung is cached under `cache/`, keyed by
> the SHA-256 of the DNS engine, so a rung is never re-simulated.
> *(Русская версия: `theory/ru/09_viscosity_ladder.md`)*

---

## 0. Executive verdict

The committed protocol runs at ν = 0.0035, where k_η = 19.4 grid units and
k_max/k_η = **1.24**: the dissipation range is *not* resolved, and the
free band k ∈ [4, 9] has slope −3.34 — the Route-A side of the
universality curve is ill-posed (№4 §5, №5 §3.3). №9 walks the viscosity
ladder and turns that caveat into a **directed curve**. Four results:

1. **The trade-off is monotone and steep.** Re_λ falls **166.9 → 119.7 →
   81.5 → 61.7** (−63 % over the ladder) while k_max/k_η rises
   **1.24 → 1.73 → 2.53 → 3.32** (×2.7). The dissipation range enters
   the box already at the **second** rung (ν = 0.005): the canonical
   48³ configuration does not resolve it, the ν = 0.005 one does.
2. **Resolving the dissipation range does not create an inertial
   range.** The free-band slope gets *steeper*, not shallower:
   **−3.34 → −4.87 → −7.35 → −9.73** — and it was already steeper than
   the Kolmogorov −5/3 = −1.67 at the canonical rung (the band k = 4…9
   is dissipation-dominated from the start). The C_K fit of the band
   collapses (**3.19 → 0.11**) and its residual rms grows
   (**0.50 → 2.29**). The "C_K" of the fit is therefore a *diagnostic
   of the band*, not a measurement of the Kolmogorov constant. This is the strongest quantitative statement
   the module can make about the 48³ limit, and it is a negative one.
3. **The coherent base is resolution-dependent.** `N_G(0)` at
   Δ = 4 dx sharp falls by a factor **18.7** along the ladder
   (**+2.666·10⁻⁴ → +1.425·10⁻⁵**), while the forward fraction stays
   at **100 %** at every rung (12/12 snapshots) — the *sign* of the
   coherent base is a property of the field at every resolution, its
   *magnitude* is a property of the configuration.
4. **The two routes separate more, not less.** The Route-B share
   `C_s^B/C_s,A` falls **0.208 → 0.138** (the Route-A prior is constant,
   0.1624 → 0.1621, because κ_S is a plateau at every rung), so the
   Route-B injection *weakens* relative to Route A as the dissipation
   range is resolved — and the C_K-implied value *rises*
   **12.17 → 21.03**, away from the Lilly anchor.

Every rung is a 12-snapshot sample of the same deterministic protocol;
the canonical rung reproduces the pinned №4 ensemble **snapshot by
snapshot to machine precision** (ε to 3.5·10⁻¹⁸, N_G(0) to
3.3·10⁻¹⁹) — see §5.

## 1. The ladder

| ν | ε | Re_λ | k_η (grid) | k_max/k_η | band slope | C_K fit | κ_S(4 dx) | N_G(0) | fwd | C_s^B | C_s^A | share | C_K-implied | fit rms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0035 | 6.045·10⁻³ | **166.9** | 19.375 | **1.239** | −3.337 | 3.186 | 1.13849 | **+2.666·10⁻⁴** | 12/12 | 0.03379 | 0.16239 | **0.2080** | 12.17 | 0.504 |
| 0.0050 | 4.648·10⁻³ | 119.7 | 13.885 | 1.729 | −4.866 | 1.536 | 1.13895 | +1.302·10⁻⁴ | 12/12 | 0.03134 | 0.16235 | 0.1930 | 13.45 | 0.929 |
| 0.0075 | 3.416·10⁻³ | 81.5 | 9.485 | 2.531 | −7.349 | 0.425 | 1.14042 | +4.218·10⁻⁵ | 12/12 | 0.02709 | 0.16225 | 0.1670 | 16.31 | 1.625 |
| 0.0100 | 2.738·10⁻³ | **61.7** | 7.233 | **3.318** | **−9.730** | 0.115 | 1.14243 | **+1.425·10⁻⁵** | 12/12 | 0.02237 | 0.16211 | **0.1380** | **21.03** | 2.291 |

(the free band is k ∈ [4, 9] in grid units; the C_K fit is the
Kolmogorov-constant fit of that band with the prior C_K = 1.5, the
Route-A prior uses the measured κ_S; `fwd` is the fraction of snapshots
with N_G(0) > 0.)

## 2. The trade-off (gates V2, V3)

Both directions are **strictly monotone** across the four rungs, which
is what the pre-registered gates V2 and V3 require:

* Re_λ: 166.9 → 119.7 → 81.5 → 61.7 (strictly decreasing);
* k_max/k_η: 1.24 → 1.73 → 2.53 → 3.32 (strictly increasing).

The top rung reaches k_max/k_η = 3.32, comfortably above the ≥ 1.5
the design anticipated: at ν = 0.01 the dissipation range is well
inside the box. The price is a Reynolds number of 61.7 — a regime in
which the Route-B measurements of §4 are no longer the regime the
program claims to describe.

**What the trade-off buys and what it costs.** Going from the canonical
rung to ν = 0.005 buys the resolved dissipation range (k_max/k_η = 1.24
→ 1.73) and costs 28 % of Re_λ. Going all the way to ν = 0.01 buys a
factor 2.7 in resolution and costs 63 % of Re_λ, and — see §3 — buys
**no inertial range at all**: the band slope runs away from −5/3.

## 3. The spectrum response: the negative result

This is the part of the ladder that answers the module's oldest open
question. The idea behind the viscosity ladder was: *resolve the
dissipation range and the inertial range will appear*. It does not.

| ν | band slope | distance from −5/3 | C_K fit | fit rms |
|---|---|---|---|---|
| 0.0035 | −3.337 | 1.671 | 3.186 | 0.504 |
| 0.0050 | −4.866 | 3.199 | 1.536 | 0.929 |
| 0.0075 | −7.349 | 5.683 | 0.425 | 1.625 |
| 0.0100 | −9.730 | 8.064 | 0.115 | 2.291 |

The band slope is **already steeper than the Kolmogorov value** at the
canonical rung: −3.337 against −5/3 = −1.667. The band k = 4…9 is
dissipation-dominated *from the start* — this is №4 §5’s “no inertial
range at 48³” in a number. Bringing the dissipation range into the box
makes the band **steeper still**: the distance from −5/3 grows by a
factor 4.8 along the ladder, and the C_K fit of the band falls by a
factor 28 while its residual rms grows by a factor 4.5. The fit is not
converging on a constant; it is degenerating.

The reading is unambiguous: **at 48³ the band k = 4…9 is dissipation at
every rung, and resolving the dissipation range makes it *more*
dominated, not less.** The "C_K" column of §1 is therefore not a
measurement of C_K at any rung — it is the quantity the module's
Route-A prior is *compared against*, and its collapse is the honest form
of the resolution statement that №4 §5 and №5 §3.3 could only state
qualitatively. The canonical rung's own numbers (slope −3.337, C_K fit
3.186 on 12 snapshots against №4's −3.347 and 3.300 on 24) show the
same picture at the two sampling lengths.

## 4. The coherence base along the ladder

The coherent base `N_G(0)` at Δ = 4 dx sharp falls by a factor **18.7**
along the ladder:

| ν | N_G(0) | forward | C_s^B | C_s^A | share | C_K-implied |
|---|---|---|---|---|---|---|
| 0.0035 | +2.666·10⁻⁴ | 12/12 | 0.03379 | 0.16239 | 0.2080 | 12.17 |
| 0.0050 | +1.302·10⁻⁴ | 12/12 | 0.03134 | 0.16235 | 0.1930 | 13.45 |
| 0.0075 | +4.218·10⁻⁵ | 12/12 | 0.02709 | 0.16225 | 0.1670 | 16.31 |
| 0.0100 | +1.425·10⁻⁵ | 12/12 | 0.02237 | 0.16211 | 0.1380 | 21.03 |

Three things are worth separating here:

* **the sign is robust** — the forward fraction is 100 % at every rung,
  48/48 snapshots; consistent with №8's population theorem (96/96) and
  with №11's per-width check;
* **the magnitude is configuration-dependent** — a factor 18.7 across a
  factor 2.9 in ν. This is *not* a contradiction of №8: №8 varied the
  forcing stream at fixed ν, this study varies ν itself; the two
  experiments measure different axes;
* **the Route-A prior is insensitive** (0.16239 → 0.16211) because
  κ_S(Δ = 4 dx) is a plateau at every rung (1.1385 → 1.1424), so the
  movement is entirely on the Route-B side: the injection weakens from
  20.8 % to 13.8 % of the Route-A value, and the C_K-implied value
  consequently moves **away** from the Lilly anchor (12.17 → 21.03).

**Interpretation.** The coherent base at a *fixed* test filter Δ = 4 dx
is a coherence signal measured deep inside the dissipation range. As the
dissipation range is brought into the box, that signal is diluted by the
growing Leonard term, exactly as the filter-axis study of №11 finds on
the other axis (the channel decays with Δ). The two results are the
same statement seen from two directions: **the coherence channel is a
statement about a ratio between the odd insertion and the dynamical
base, and both ratios are configuration-dependent.**

## 5. Gates V1–V3

| gate | threshold | measured | result |
|---|---|---|---|
| V1 the canonical rung reproduces the pinned №4 rows | max abs deviation ≤ 1e-12 | **8.5·10⁻¹⁴** (ε 3.5·10⁻¹⁸, N_G(0) 3.3·10⁻¹⁹, κ_S 4.4·10⁻¹⁶, Re_λ 8.5·10⁻¹⁴) | OK |
| V2 Re_λ strictly decreases along the ladder | monotone | 166.9 → 119.7 → 81.5 → 61.7 | OK |
| V3 k_max/k_η strictly increases along the ladder | monotone | 1.24 → 1.73 → 2.53 → 3.32 | OK |

### The V1 first-design record (kept, not hidden)

The **first design** of V1 asked the canonical rung (12 snapshots) to
reproduce the pinned №4 **ensemble means** (24 snapshots) to 5 % on ε,
Re_λ, N_G(0) and κ_S. It **failed** on ε:

| quantity | first design: ensemble-mean deviation | bound |
|---|---|---|
| eps | **6.0 %** | 5 % |
| NG0 | 3.2 % | 5 % |
| re_lambda | 0.41 % | 5 % |
| kappa_filt | 8.3·10⁻⁶ | 5 % |

The diagnosis is **not** a different physics: ε drifts by 11 % over the
12-snapshot window (6.400·10⁻³ → 5.713·10⁻³), so the short-sample mean
sits above the long-sample mean of the *same* trajectory. The
configuration is in fact identical, snapshot by snapshot, to machine
precision.

The gate was therefore re-registered as the **direct** test of the same
question — *is the canonical rung the pinned №4 configuration?* — which
is **stronger** than the 5 % proxy: the snapshot-level comparison to
10⁻¹² absolute (V1, above). The ensemble-mean deviations are retained
in the protocol as diagnostics (`provenance.canonical_rung_devs`), and
the failure is recorded in the protocol's `first_design_record`. This
is the module's convention: a gate that fails at its first design is
filed with its diagnosis, not quietly re-tuned.

## 6. Consequences for the program

1. **The resolution statement becomes a curve, with a price.** The
   program can now say *what* it would take to resolve the dissipation
   range at 48³ (ν ≥ 0.005) and *what that costs* (Re_λ 167 → 120, and
   at the top of the ladder → 62).
2. **The Route-A side of the curve cannot be repaired at 48³.** The
   band slope runs away from −5/3 as the dissipation range is resolved.
   The only remaining route to a measured C_K is more resolution, not
   more viscosity — which is why ROADMAP R1's 96³ (P5b) run stays the
   highest-value item.
3. **The coherent base is a configuration-dependent quantity, and its
   sign is not.** The ladder adds a second, independent piece of
   evidence for №10's conclusion: the magnitude of the coherent base
   moves by a factor 18.7 when the *configuration* changes (while its
   sign survives 48/48 snapshots).
4. **The O(1) b-shift of №4 is a statement about a configuration in
   which the dissipation range is unresolved.** №9 shows the Route-B
   injection weakening (20.8 % → 13.8 %) as that configuration is
   changed. The *relative* claim of №4 (the channel competes with the
   dynamical base at the canonical ν) remains valid for the canonical
   ν; it is not a resolution-independent constant.

## 7. Reproduction

```
cd research_b_bridge/code
python3 09_viscosity_ladder.py     # ~12-14 min per rung (four rungs)
```

Each finished rung is written to `cache/p9i_rung_nu<nu>.json` together
with the SHA-256 of the DNS engine, so an interrupted ladder resumes
without re-simulating what it already measured. Reference output:

```
[P9-I] V1 canonical rung vs pinned No.4 rows: max abs diff = 8.5e-14 (eps 3.5e-18) (re_lambda 8.5e-14) (kappa_filt 4.4e-16) (NG0 3.3e-19)
[P9-I]     (first design, ensemble means at 5 %: eps 6.0e-02, re_lambda 4.1e-03, NG0 3.2e-02, kappa_filt 8.3e-06)
[P9-I] nu=0.0035: Re_lam 166.9  k_max/k_eta 1.24  slope -3.34  CK_fit 3.186  NG0 +2.666e-04 (fwd 1.00)  csB 0.0338  csB/csA 0.208  CK_impl 12.17
[P9-I] nu=0.0050: Re_lam 119.7  k_max/k_eta 1.73  slope -4.87  CK_fit 1.536  NG0 +1.302e-04 (fwd 1.00)  csB 0.0313  csB/csA 0.193  CK_impl 13.45
[P9-I] nu=0.0075: Re_lam 81.5  k_max/k_eta 2.53  slope -7.35  CK_fit 0.425  NG0 +4.218e-05 (fwd 1.00)  csB 0.0271  csB/csA 0.167  CK_impl 16.31
[P9-I] nu=0.0100: Re_lam 61.7  k_max/k_eta 3.32  slope -9.73  CK_fit 0.114  NG0 +1.425e-05 (fwd 1.00)  csB 0.0224  csB/csA 0.138  CK_impl 21.03
[P9-I] gate V1_snapshot_reproduction_max: OK
[P9-I] gate V2_re_lambda_monotone: OK
[P9-I] gate V3_resolution_monotone: OK
[P9-I] ALL_PASS = True
```

Conventions: those of №4/№5 (kinetic E(k), `|S̄| = √(2 S:S)`, the Leonard
form of `N_G`, the Δ = 4 dx sharp filter), applied unchanged to four
viscosities of the same deterministic protocol.
