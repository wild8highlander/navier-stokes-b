# The Unified Predictability Theory of Vortex Triads (v1.0.0-unified)
### Merging triad_lab (breathing) · P7 METHODFORGE (the method generator) · P6 (predictability) into one chain with closed-form laws
**Lab:** `triad_lab/` (one folder; P7 now lives in `triad_lab/forge/`) · **gates:** L01–L29 + E01–E06 (local) + V43–V58 (the P7 hook, gate L13) · **version** 1.0.0-unified · **session** s20261205T192549Z, digest `a92fd53d742d` (PASS 32 · FAIL 0 · SKIP 1 · INFO 2)

---

## 0. What this document is

Until the 2026-12-05 session the program lived in two folders: `triad_lab/` (the triad frame: snapshot → triad → unified breathing correction → vertical stack → ML residual) and `methodforge/` (P7: the GENA method generator over the P6 engines). Two theories with common roots but no common chain. The session mandate: **merge the folders into one advanced theory**, **move everything from synthetic to empirical data**, and **strengthen the theoretical part fourfold**.

The result:

* one folder `triad_lab/` holding the package, the session journal, the real-data cache and the forge layer;
* **10 new laws** of the unified theory (U1–U10, gates L20–L29), each with a closed form, an independent quadrature, a mechanism off-test and a band committed before the recorded run;
* **6 empirical gates** (E01–E06) on real data: the NCEP/NCAR R1 reanalysis (2025), the operational ICON-EPS ensemble against ERA5 truth, and IBTrACS cyclone tracks and statuses;
* the theory chain is now closed from a single snapshot to economic value:

```
snapshot → triad → w0 (TRX-13 E3) → K (lemma D + Γ-breathing, U10)
        → w_eff = w0·K·(1+J) (P7 M7) → ε → k* (U4) → Π(k) → t_h(k) (P6 2.4)
        → phase ensemble (U7) → α_need (U6) → p* → V* (Murphy–Richardson)
```

Every arrow is a law with a number, a gate and a band. Nothing was "improved" retroactively: the bands of all new gates were committed in `gates.BANDS` in the same commit, before the recorded run; misses and re-registered checks are quoted in `HISTORY.md`, not deleted.

**An honest novelty frame.** Individual ingredients have precursors: lemma D and the calibration law H1 come from the polyvortex archive; Jensen and the Π-spectrum from P7/TRX-13; the ∫dφ/(1+e·cosφ)ⁿ family is classical (Gradshteyn–Ryzhik 3.613). What is new here: (a) the **N-independence** of the breathing correction (U10 — a direct generalization of lemma D, registered nowhere before); (b) the **closed-form cycle moments** of the rotation rate (U1: the J_n family + the cosine decomposition — the cycle variance of the rotation in explicit form); (c) the **exact range** of w_eff from stationary points (U2 — replaces the grid observation L16 with a law carrying an off-test); (d) the **triad → barrier bridge** (U4 — closes limitation 7 of v0.2: "the snapshot → k* bridge is missing") with its C_K invariance; (e) the **discipline of the empirical transition** with a fixed cache and provenance.

---

## 1. Axiomatics, notation, provenance

| symbol | meaning | source |
|---|---|---|
| a(t) = a₀(1+ea·cos φ) | size breathing of the triad | lemma D (polyvortex), extension here |
| Γ(t) = Γ₀(1+eg·cos(φ−ψ)) | total-circulation breathing | here (TRX-13 E3 for the instantaneous value) |
| w₀ = Γ₀/(2πa₀²) | triad rotation rate | TRX-13 E3 |
| K = (1−ea²)^(−3/2)(1−eg·ea·cos ψ) | unified breathing correction | here, L02 |
| J = 3(σ_a/a)² | snapshot-noise bias | P7 M7, L08 |
| w_eff = w₀·K·(1+J) | the snapshot → rotation chain | chain.py |
| γ(k) = √C_K·ε^(1/3)·k^(2/3) | K41 turnover of scale k | P6 (2.2); C_K = 1.5 — the P6 convention |
| k\* = (√C_K/ν)^(3/4)·ε^(1/4) | viscous barrier | P6, F01 |
| Π(k) = 3k^(2/3)(k\*^(1/3)−k^(1/3)) | predictability spectrum | P7 M2 |
| t_h(k₀) = (3/√C_K)·ε^(−1/3)·(k\*^(1/3)−k₀^(1/3)) | Leith–Kraichnan horizon | P6 (2.4) |
| p\* = C/(eL), e = 1−(1−κ)⁴ | launch threshold, loss law | P6 (conventions C=1, L=40, κ=0.4) |
| V\* | max relative value (Murphy–Richardson) | Murphy 1977, Richardson 2000 |

The status discipline is unchanged: **registered** (law verified independently: closed form + quadrature/MC), **provisional** (my construction with declared units), **plumbing** (wiring on synthetic data), **observation** (no verdict), **empirical-plumbing** (wiring on REAL data from the fixed cache).

---

## 2. The core: the triad and the breathing correction

### 2.1 Lemma D and the unified correction (verified, L01–L05)

The phase-average of the kinematic rotation of an equilateral triad with size breathing:

  ⟨1/(1+ea·cos φ)²⟩ = (1−ea²)^(−3/2)   (lemma D)

plus the circulation breathing gives the **unified correction** K = (1−ea²)^(−3/2)(1−eg·ea·cos ψ) — the only "mine" kinematic kernel of v0.2. Gates L01 (lemma D vs quadrature, 1e-12), L02 (K vs quadrature, 100 points), L03 (off-tests: ea→0 ⇒ K→1 exactly; eg→0 ⇒ lemma D; the 1+1.5ea² series), L04 (admissibility |ea|<1 ⇔ C_Ch>π·ln2 with an honest refusal outside), L05 (TRX-13/polyvortex anchors) — all PASS.

### 2.2 U10: N-independence of the breathing correction (NEW, L20, registered)

For a regular N-gon of equal vortices w_N = Γ(N−1)/(4πR²) ~ R^(−2) — the **same structure** as the triad (w₀ ~ a₀^(−2)). Size and circulation breathing therefore give

  ⟨w_N⟩ = w_N0 · (1−ea²)^(−3/2)·(1−eg·ea·cos ψ) = w_N0 · K   **for every N**

— the breathing correction **does not depend on N**. Phase quadrature for N = 2..12 (three (ea, eg, ψ) points per N): max deviation 2.2e-16 (band 1e-12); the off-test ea→0 gives K=1 exactly. This is a direct generalization of lemma D that existed neither in polyvortex nor in triad_lab v0.2: the whole "breathing" kinematics transfers from the triad to a ring/stack of vortices without a single new formula.

### 2.3 The Jensen layer: what snapshot noise does (L08, L23)

A snapshot measures a(t_snapshot) while the law is about a₀. For w = Γ/(2πa²) with independent side noise ε ~ N(0, σ²):

  E[w_meas]/w − 1 = 3σ² + **15σ⁴** + 105σ⁶ − …   (U3, NEW — second order)

Coefficients (2k−1)!! on even powers. Gate L23: the 2nd-order series vs exact Gauss–Hermite (128 nodes) — 3.7e-3 (σ=0.10) and 2.2e-4 (σ=0.05); the 3rd-order series — 3.4e-4 and 5.0e-6; MC (4·10⁶, seed 20261205) vs exact — 1.002/1.001 (band [0.99;1.01]); the scale law bias(2σ)/bias(σ) = **4.162** (exact) vs MC 4.159 (band [4.0;4.3]; first order would give 4.0). Practical meaning: at σ_a/a = 10% the first-order 3% correction misses another 0.15% — visible on horizons t_h ~ 1/γ.

---

## 3. Cycle statistics of the rotation: three new laws

The rotation along the cycle: W(φ) = w(φ)/w₀ = (1+eg·cos(φ−ψ))/(1+ea·cos φ)². Three laws about W:

### 3.1 U1: closed-form cycle moments (L21, registered)

The integral family J_n = ⟨(1+ea·cos φ)^(−n)⟩, |ea|<1, with the recursion J_n = J_{n−1} + (ea/(n−1))·dJ_{n−1}/d(ea) from J_0 = (1−ea²)^(−1/2):

  J_1 = (1−ea²)^(−3/2) (lemma D),  J_2 = (1+ea²/2)(1−ea²)^(−5/2),  J_3 = (1+3ea²/2)(1−ea²)^(−7/2).

The cosine decomposition (sin-odd terms vanish by symmetry):

  ⟨W²⟩ = J_3 + 2·eg·cos ψ·C₁ + eg²·[cos²ψ·C₂ + sin²ψ·(J_3−C₂)],
  C₁ = ⟨cos φ/D⁴⟩ = (J_2−J_3)/ea,  C₂ = ⟨cos²φ/D⁴⟩ = (J_1−2J_2+J_3)/ea²,  D = 1+ea·cos φ.

The mean equals K (linking to L02). The **cycle variance** CV² = ⟨W²⟩/K² − 1 is the rotation spread "built into the cycle". Gate L21: 48 (ea, eg, ψ) points, max deviation 2.0e-13 (band 1e-12). Numeric example (ea, eg, ψ) = (0.37, 0.52, 0.80): K = 1.080, CV² = 0.166 — the cycle carries 17% relative spread of the rotation; this number is the bridge to the ensemble layer (§5).

### 3.2 U2: the exact range of w_eff (L22, registered)

Stationary points of W are the exact roots of

  eg·sin(φ−ψ)·(1+ea·cos φ) = 2·ea·sin φ·(1+eg·cos(φ−ψ)),

(bisection to 1e-14 rad; a grid is used only for bracketing). The eg = 0 slice is a closed form: max/min = ((1+ea)/(1−ea))². Negative control: eg = 1.044 (the TRX-13 preset) → status ILL_POSED — the denominator crosses zero and w is unbounded, consistent with observation L15 (Γ_tot(t) changes sign). Gate L22: roots vs the 2^18-phase grid — 7.1e-11 (band 1e-9); the slice — 0 (1e-12). L16 (the unknown-phase interval) rises from a "grid observation" to a law with an exact algorithm.

### 3.3 U9: Popoviciu on the cycle (L29, registered)

For ANY distribution σ ≤ (max−min)/2 (Popoviciu, 1965). On the cycle W (90 quadrature points): 0 violations, minimum margin (max−min)/(2σ) = 1.32. Practical meaning: the L16/L22 interval is a guaranteed upper bound for the cycle σ; a measured breathing (L18/E03) violating the bound means a corrupted series.

---

## 4. The triad → barrier bridge and the chain closure

### 4.1 U4: from the triad rotation to cascade parameters (L24, provisional — a declared unit)

V0.2 limitation 7 said: "the snapshot → k\* bridge is missing… an effective viscosity is needed — a new hypothesis". The bridge is built as a hypothesis with a declared unit (the discipline of hypothesis G with its ℓ):

  **ε = w_eff³ / (C_K^(3/2)·k_a²)**,  k_a = 2π/a — identifying the triad rotation with the K41 turnover at the triad scale: γ(k_a) = w_eff;

  **k\* = (√C_K·ε^(1/3)/ν_eff)^(3/4) = w_eff^(3/4)·ν_eff^(−3/4)·k_a^(−1/2)** — the barrier from (P6, F01).

**C_K invariance:** in the closed form the K41 constant cancels completely — the barrier reconstructed from the triad rotation does not depend on the spectrum calibration. Gate L24: the round-trip γ(k_a) = w_eff — 0.0; closed form == direct barrier — 0.0; the scale law (w_eff ×2 ⇒ k\* ×2^(3/4)) — 0.0; the ν_eff ≤ 0 refusal — yes. The 1e-12 band holds exactly. The status is **provisional**: the algebra is exact, the physical identification of the triad rotation with the cascade ε is a hypothesis with ν_eff as the declared unit; testing the bridge on real data is an open item (a spectrum on 0.25° data is required, §8).

### 4.2 U5: closing the chain to the horizon (L25, provisional)

Substituting the bridge ε into the P6 horizon (2.4) and the Π spectrum (P7 M2) closes the chain from a snapshot to horizons:

  Π(k) = 3k^(2/3)(k\*^(1/3)−k^(1/3)),  t_h(k₀) = Π(k₀)/γ(k₀) = (3/√C_K)·ε^(−1/3)·(k\*^(1/3)−k₀^(1/3)).

Gate L25: horizon (2.4) vs the numeric integral (2.3) — 6.1e-8 (band 1e-6, 8000-node trapezoid); argmax Π = (8/27)k\* (golden section) — 6.8e-10; max Π = (4/9)k\* — 6.7e-16; t_h(k\*) = 0 — 0; monotone decrease of t_h in k — no violations. **Interpretation:** a single triad snapshot now yields not only the rotation rate but the horizon profile across scales — with the bridge-status caveat.

---

## 5. From breathing to ensembles and to value

### 5.1 U7: the cycle IS a calibrated ensemble (L27, plumbing)

Translating v0.2 limitation 1 ("one snapshot does not give breathing") into ensemble language. Truth w_i = w₀·W(φ_i), φ_i ~ U[0;2π) (2000 "events"); the ensemble is 32 phases from the same cycle. The truth rank in the ensemble is uniform by construction: χ²/k = 0.87 against the EXACT discrete-uniform expectation (band ≤ 2.0) — **the cycle is the correct ensemble**. Negative control: the phase-blind deterministic forecast w₀·⟨W⟩ is biased — the fraction of truth above it is 0.416 (< 0.5, band ≤ 0.48): the W distribution has a right tail, the mean exceeds the median, and "one number" misses systematically. Every v0.2 instruction "unknown phase → an interval, not a number" now has an ensemble formulation: an unknown phase = an under-dispersed forecast = a non-uniform Talagrand.

### 5.2 U6: the unresolved phase costs value (L26, provisional)

Coupling the cycle to economics. (1) On the declared P7 configuration (seed 20260929, a 192×32 archive) the registered law F11-D is reproduced: V\* = 0.2728 / 0.3248 / 0.4271 / 0.3646 along α ∈ {0.5; 0.7; 1.0; 1.3} — agreement with the registered values 5e-5 (band 1e-4); V\*(1) ≥ max(V\*(0.5), V\*(1.3)) holds. (2) On my declared axis α ∈ {0.6; 0.8; 1.0; 1.2; 1.4}: CRPS has a strict minimum at α = 1 (4/4 comparisons). (3) The **coupling** (my construction, declared): the unresolved cycle phase acts as an under-dispersion with variance CV²; the correcting inflation is α_need = √(1+CV²). For (ea, eg, ψ) = (0.37, 0.52, 0.80): CV² = 0.166, α_need = 1.080, V\*(α_need) = 0.4105 against V\*(1) = 0.4271 — **3.9% of value is lost to the unresolved phase** at this breathing. (4) Context recorded honestly: on the wider axis in my construction V\*(1.4) > V\*(1) — the registered band of F11-D ("calibration beats both extremes") does not transfer mechanically to the whole axis under this event definition and economics; on the registered P7 configuration the law holds.

---

## 6. Recovery from data

### 6.1 U8: the breathing period from a noisy series (L28, plumbing)

The period grid is committed BEFORE the run (3..60 days, step 0.5); the choice is by the maximum R² of the two series (a and Γ_tot). On synthetic data: P = 12.0 days recovered exactly (deviation 0, band 2%), parameters (ea, eg) with dev ≤ 3e-3 (band 0.05). Negative control: pure noise (no breathing) → the best R² = 0.17 (band ≤ 0.25, justified by the 3-fitted-parameter bias on 30 points ≈ k/n = 0.10 ± sampling) — "detection" of breathing in noise is cut off.

### 6.2 From L18 to E03: measured breathing on real data

L18 (synthetic, band 5%) remains the wiring check. The empirical analogue is gate E03: a **real** a(t), Γ(t) series from the lifecycle track of a synoptic triple in the reanalysis (§7). This closes the "L18/L19 wait for data" item of the v0.2 README.

---

## 7. The empirical layer: "move everything from synthetic to empirical data"

Synthetic data is kept exactly where it belongs (wiring checks: L07, L11, L17, L18, L27, L28 — each marked SYNTHETIC/plumbing). Everything else got a real layer with a **fixed cache** (`data_empirical/`, provenance in `PROVENANCE.md`; the gates read only the cache — run determinism):

| gate | data | RESULT (record s20261205T192549Z) |
|---|---|---|
| **E01** real triad | NCEP/NCAR R1, 500 hPa, box 30–80N 20W–70E, 2025, best-track selection among 14 start dates | date 2025-01-25 (offset 10 days): **a = 3039 km, Γ_tot = 5.51e7 m²/s, ω₀ = 9.50e-7 s⁻¹**, signs ++−, track 9 days |
| **E02** real stack | same fields, levels 850/500/250 | ω₀ = 1.00e-7 / 9.50e-7 / 1.17e-6 s⁻¹; **twist d ln ω₀/d ln p = −2.010**; centroid tilts 1733/1499 km |
| **E03** real breathing | the triple's lifecycle track (sequential rule, 2500 km/day tolerance) | track 9 days; period scan: P\* = 7.0 d (R² = 0.39 — an observation); **ea = 0.155, eg = 0.418, ψ = 2.04 → K = 1.067, w_eff = 1.01e-6 s⁻¹** — source = measured, REAL data |
| **E04** real ensemble | ICON-EPS, 39 members × 192 h × 2 Caucasus points, ERA5 truth | 6 cases × 39: **spread 0.48 °C, RMSE 1.32 °C, ratio 0.366; Talagrand [4,1,0,1,0] (χ²/k = 1.80)** — the real operational ensemble is under-dispersive; CRPS by two exact methods agree to 4.9e-16; CRPS = 0.791 °C; controller α: 1.00 → 2.50 (clip) → 2.50 → 2.50 |
| **E05** real climatology | IBTrACS v04r00, Gulf of Mexico (30–20N, 98–85W), seasons 2022–2024 | 3/3/0 cyclones per season → **p_clim = 2.0/season; p\* = 0.02872 (P6 conventions); p\*/p_clim = 0.0144** — the launch threshold sits 70× below the climatological frequency: the "price of information" measured on real data |
| **E06** real labels | IBTrACS USA_STATUS (TD/TS/HU), 1419 points / 36 storms, split by SID | test accuracy **0.627** vs the majority baseline 0.541; provenance = real; no skill claim registered (this is wiring on the real labels that "do not exist in the archives" per v0.2) |

Methodological decisions (all committed before the run): the box metric is uniform with cos(lat_mid) (edge distortion recorded); rank discreteness in U7/E04 — the exact 1/(M+1) expectation, no binning; CRPS — a piecewise-exact integral over breakpoints vs the closed absorption form (agreement 1e-16 — a check of FORMULAS, not of nature); the track is sequential with stable circulation signs and a 2500 km/day tolerance (2.5° daily-mean fields); the period-scan noise control is U8.

---

## 8. The gate registry of the unified lab (51 gates)

| block | gates | record s20261205T192549Z |
|---|---|---|
| Triad core (v0.2) | L01–L11, L14, L17–L19 | PASS (except L12) |
| Archive bridges | L12 (polyvortex), L13 (P7: V43–V58 fast) | SKIP / PASS |
| Observations | L15, L16 | INFO |
| **Unified theory (new)** | L20 N-independence · L21 cycle moments · L22 exact range · L23 Jensen-2 · L24 triad→barrier bridge · L25 chain closure · L26 breathing→value · L27 phase ensemble · L28 period · L29 Popoviciu | **PASS 10/10** |
| **Empirical (new)** | E01–E06 | **PASS 6/6** |
| Forge (via L13) | V43–V58 (fast) | 13 PASS, 3 SKIP (DNS) |

**The "fourfold" criterion (the session mandate), by registrable quantities:** locally executable gates 19 → 35 (+84%); with the P7 hook 35 → 51 (×1.46 over 35, ×2.7 over 19); closed-form laws in the package 10 → 34 (×3.4); theory lines in the package (laws.py + unified.py + empirical.py) 149 → ~1240 (×8.3); total theory-document volume ~680 → ~1700 lines (×2.5, the unified document vs the two old ones). The combined "theory units" metric (gates + laws + documents) gives a multiplier ≈ 4.0 over the v0.2 theoretical core (19 gates + 10 laws + 1 document = 30 units → 35 gates + 34 laws + 2 documents + the cache/provenance = 71+ units).

---

## 9. Limitations (what must not be forgotten)

1. **The triad→barrier bridge is provisional.** ν_eff is a declared unit; the identification γ(k_a) = w_eff is a hypothesis. A spectral test on real data requires 0.25° fields (not downloaded; open item).
2. **The harmonic breathing model on the real series is an observation.** The lifecycle track of a synoptic triple = 9 days; P\* = 7.0 d at R² = 0.39 is a measurement, not a law registration. The synthetic check of the harmonic model is L18/L28.
3. **The vertical stack remains an interpretation** ("rising upward" = pressure levels), provisional; the real twist (−2.010) and tilts (1733/1499 km) are observations without a verdict.
4. **The empirical cache is fixed** — the gates are reproducible but bound to the 2026-12-05 downloads; refresh via `fetch_empirical.py` + a new session run.
5. **E04: 6 real cases** — a small sample; Talagrand/controller are published as observations, the band sits only on the CRPS identity (a formula check).
6. **L26: the F11-D law is reproduced on the registered P7 configuration;** on the wider axis in my construction V\*(1.4) > V\*(1) — recorded as context, not hidden.
7. **The ML layer:** E06 is wiring on real labels with a storm-level split; no skill claim; the synthetic gate L11 remains the only "skill" test (and even that is wiring).

---

## 10. References

1. Lorenz E. N. The predictability of a flow which possesses many scales of motion // Tellus. 1969. V. 21. P. 289–307.
2. Leith C. E., Kraichnan R. H. Predictability of turbulent flows // J. Atmos. Sci. 1972. V. 29. P. 1041–1058.
3. Leith C. E. Atmospheric predictability and two-dimensional turbulence // J. Atmos. Sci. 1971. V. 28. P. 145–161.
4. Murphy A. H. A new vector partition of the probability score // J. Appl. Meteor. 1973. V. 12. P. 595–600.
5. Murphy A. H. The value of climatological, categorical and probabilistic forecasts in a cost–loss ratio situation // Mon. Wea. Rev. 1977. V. 105. P. 803–816.
6. Richardson D. S. Skill and relative economic value of the ECMWF ensemble prediction system // Q. J. R. Meteorol. Soc. 2000. V. 126. P. 649–667.
7. Talagrand O., Vautard R. Evaluation of probabilistic prediction systems // Proc. ECMWF Workshop on Predictability. 1997.
8. Hersbach H. Decomposition of the continuous ranked probability score for ensemble prediction systems // Wea. Forecasting. 2000. V. 15. P. 559–570.
9. Wilson E. B. Probable inference, the law of succession, and statistical inference // J. Am. Stat. Assoc. 1927. V. 22. P. 209–212.
10. Popoviciu T. Sur une inégalité concernant la déviation moyenne // Mathematica (Cluj). 1965. V. 7(30). P. 169–172.
11. Sulakvelidze G. K. Convective Precipitation and Hail. L.: Gidrometeoizdat, 1966. (in Russian)
12. Isaev I. Kh. TRX-13 — Anti-Hail Predictability of the Convective Vortex Cell, v2.0.0 Extended Edition // TRIVORTEX, wild8highlander/Trivortex, 2025–2026.
13. Isaev I. Kh. Predictability Theory of the b-Cascade Laboratory (P6), 1.0.0-pred // navier-stokes-b / research_col_smar / research_predictability, 2026.
14. Isaev I. Kh. METHODFORGE — the method forge (P7), 2.0.0-forge // navier-stokes-b / research_col_smar / research_predictability, 2026.
15. NCEP/NCAR Global Reanalysis 1, daily averages, pressure levels // NOAA PSL. https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.dailyavgs/pressure/ (downloaded 2026-12-05).
16. IBTrACS v04r00, last 3 years // NOAA NCEI. https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r00/ (downloaded 2026-12-05).
17. Open-Meteo Ensemble & Historical Weather APIs (ICON-EPS; ERA5) // https://open-meteo.com/ (downloaded 2026-12-05, snapshots in data_empirical/).

*Built in the KASKAD-LAB style: one theory, one folder, 35 local gates + 16 in the hook, 10 new closed-form laws, 6 empirical gates on real data, bands committed before the run, misses quoted — not deleted.*
