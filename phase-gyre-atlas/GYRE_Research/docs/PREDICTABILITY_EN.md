# PREDICTABILITY (EN · canonical) · P35+ · THE NATURAL VORTEX

**Module goal:** turn the `GYRE_Research` observation archive (175 years of HURDAT2, 298 IBTrACS ζ-solutions, 10 NDBC buoy encounters, 6 NCEP/NCAR R1 synoptic windows and the P28–P34 DNS anchors) into a **reproducible predictability system** — where a formula takes the *type* and *size* of a natural vortex as input, and the measured empirical data immediately grades its accuracy.

> Russian twin: [PREDICTABILITY_RU.md](PREDICTABILITY_RU.md) (auxiliary; this EN file is canonical).

## 1 · The working prediction formulas

For a vortex phenomenon with characteristic radius $R$ (m), maximum wind $V$ (m/s), latitude $\varphi$ (°) and lifetime $T$ (h) — all formulas from the pinned Track-A engine `src/real_gyre.py`:

$$
f = 2\Omega_{\oplus}|\sin\varphi|, \qquad Ro = \frac{V}{fR}, \qquad \zeta_{\max}^{\text{R}} = \frac{2V}{R}
$$

The BKM integral over the life cycle is predicted through the temporal **shape factor** $\eta = I_{\text{BKM}} / (\zeta_{\max}\cdot T)$:

$$
I_{\text{BKM}}^{\text{pred}} = \zeta_{\max}^{\text{R}} \cdot T \cdot \eta(V, T, R)
$$

**v3 continuous calibration** (replaces the coarse 3-bin $\eta$ of v2), fitted once by OLS in log₁₀ space on the same pinned 298-storm table and pinned in `data/predictability_audit.json`:

$$
\log_{10}\eta = c_0 + c_1\log_{10}V_{\text{kt}} + c_2\log_{10}T_{\text{h}} + c_3\log_{10}R_{\text{km}}
$$

| coefficient | value | meaning |
|---|---:|---|
| $c_0$ | **−0.150029** | intercept |
| $c_1$ | **−0.012793** | sharper peak with stronger wind |
| $c_2$ | **−0.309665** | longer life → more time below the peak |
| $c_3$ | **+0.282106** | larger core radius → flatter profile |

Every covariate is a **scenario input** of the predictor (wind, duration, core radius); no post-hoc knowledge (fix counts, pressure, the RI ledger) enters the model. The calibrated residual scatter gives honest prediction bands: **50 % band ×0.85–1.22**, **90 % band ×0.60–1.56** around the point estimate.

**The v2 baseline (disclosed, kept for comparison):** the 3-bin medians $\eta(V)$ = 0.519 (TD/TS) / 0.350 (Cat 1–2) / 0.278 (Major 3–5):

| Intensity class | n (IBTrACS) | Median $RMW_{\text{eff}}$ | Median $\zeta_{\max}$ | Median $C_{\text{BKM}}$ | Shape factor $\eta$ | Median APE v2 → v3 |
|---|---|---|---|---|---|---|
| TD / TS (< 64 kt) | 155 | 55.56 km | $8.89\times 10^{-4}\ \text{s}^{-1}$ | 1.637 | 0.519 | 22.0 % → **19.6 %** |
| Cat 1–2 (64–95 kt) | 60 | 27.78 km | $3.33\times 10^{-3}\ \text{s}^{-1}$ | 2.140 | 0.350 | 22.4 % → **16.5 %** |
| Major Cat 3–5 (≥ 96 kt) | 83 | 18.52 km | $7.78\times 10^{-3}\ \text{s}^{-1}$ | 2.312 | 0.278 | 24.9 % → **18.1 %** |

**Key empirical finding (unchanged):** the stronger and more compact the tropical cyclone, the *sharper* its temporal peak — the shape factor $\eta$ falls monotonically ($0.519 \to 0.350 \to 0.278$) while the crest factor $C_{\text{BKM}}$ grows ($1.637 \to 2.140 \to 2.312$). The v3 formula reproduces this trend continuously, with no bin edges.

## 2 · Verification on the 298 real storms

`src/predict_gyre.py` runs the formula over all 298 storms with a measured $\zeta_{\max}$ and writes `data/predictability_audit.json`. Because the RMW is inverted from the same $\zeta_{\max}$, the **entire error budget is the shape factor** — so the validation measures exactly the $\eta$ model, nothing else. Results (median absolute percent error, APE):

| model | median APE | mean APE | median $\lvert\Delta\log_{10}\rvert$ | within ×2 | within ×1.5 | $R^2(\log_{10} I)$ |
|---|---:|---:|---:|---:|---:|---:|
| v2 3-bin $\eta$ (LOO) | 22.2 % | 34.2 % | 0.1005 | 92.6 % | 74.8 % | 0.907 |
| v3 in-sample | 17.9 % | 25.7 % | 0.0802 | 97.0 % | 83.9 % | 0.940 |
| **v3 leave-one-out (headline)** | **18.3 %** | **26.1 %** | **0.0813** | **97.0 %** | **83.9 %** | **0.938** |

The leave-one-out column is the honest headline: every storm is predicted by a calibration fitted *without* it. Improvement over the v2 baseline: median error **−17.6 % relative** (22.2 → 18.3), mean error **−24 %** (34.2 → 26.1).

**Disclosed systematic, not used:** the residual correlates with the RMW-fix cadence $n_{\text{fixes,rmw}}/n_{\text{fixes}}$ ($r = -0.57$): storms whose RMW track is incompletely reported have their trapezoid integral computed over a truncated window while $T$ is the full lifetime, which biases their $\eta$ low. That is an *archive-resolution* property, not physics — it is measured in the audit file and deliberately excluded from the predictive formula. With it included (M8 diagnostic, in-sample) the median APE would drop to 15.2 %; we do not claim that number, because a real forecast cannot know the fix cadence in advance.

## 3 · The cyclone/anticyclone asymmetry $A(Ro)$

$A_{\text{pred}}(Ro)$ is interpolated log-linearly across four pinned anchors of the archive (no fitting to the real NCEP/NCAR windows):

- `Ro = 0.10` → `A = 2.18` (sQG+1, Hakim, Snyder & Muraki 2002)
- `Ro = 0.25` → `A = 1.83` (DNS 32³, `ctrl`, synoptic regime)
- `Ro = 0.60` → `A = 1.52` (DNS 32³, `ctrl`, extratropical regime)
- `Ro = 1.50` → `A = 1.55` (DNS 32³, `ctrl`, tropical core)

The real Track-C measurements (4 storm windows of NCEP/NCAR R1: `1.74–1.89`; the 78-year Gulf ledger: `1.514`; the N. Atlantic ledger: `1.275`) all fall inside the theoretical and DNS corridor.

## 4 · Prospective and creative ideas (pre-registered gates RG11–RG16)

1. **RI early-warning predictor (RG11):** use the jump of the slope `dζ/dt` (median ×2.43 in the archive at $n=178$) as a leading trigger for rapid intensification 12–24 h before the wind peak.
2. **Cross-scale scaling law (RG12):** merge NEXRAD (tornadoes/mesocyclones), IBTrACS (TC cores), NDBC buoys and ERA5/NCEP (Rossby waves) into one `ζ_max(R, V)` curve spanning 6 orders of scale.
3. **Real-time buoy phase gyroscope (RG13):** track the simultaneous drift of $|\Delta\varphi|$ and the cyclostrophic coherence $\kappa$ as an indicator of eyewall collapse or extratropical transition.
4. **Planetary and oceanic universality (RG14):** test the asymmetry $A(Ro)$ on polar vortices, Gulf Stream / Kuroshio ocean rings and the vortices of Jupiter / Saturn.
5. **Holonomic / phase index (RG15):** test whether the polarization constant `b = 1/(4π + 2√3) ≈ 0.06238` (`θ_b ≈ 3.5765°`) and the holonomy slope `1.84` (the P34EN archive) correlate with real turbulent helicity and vortex-tube alignment in 3D-PTV and radar Doppler tomography data.
6. **Integrated climatic risk (BKM × PDI, RG16):** join the 175-year PDI ledger (×1.386 from 1950–1975 to 2000–2025) with the cumulative BKM integral for long-term monitoring of seasonal energy.

## 5 · The honesty contract

- The model does **not** claim the brake `B_θ` operates in the real atmosphere.
- `ζ_max = 2V/RMW` is a Rankine solid-core estimate, not a direct measurement of the vorticity maximum.
- The v3 calibration is fitted **on the same 298-storm pinned table it is audited against**; the honest out-of-sample accuracy is the leave-one-out column (18.3 % median APE), reported next to the in-sample fit (17.9 %) — never the latter alone.
- The residual $\eta$ scatter (50 % band ×0.85–1.22) is the real storm-to-storm variability of intensity profiles; no formula of the archive removes it, and the lab reports it as a band rather than hiding it behind a bare point estimate.
- The 2.5° grid (NCEP/NCAR) does not resolve the TC eyewall — the NDBC buoy layer (Track B) and the empirical anchors of Wu et al. (2018) cover that scale.
- The ideas RG11–RG16 are pre-registered **hypotheses for future expeditions**, not proven results.
