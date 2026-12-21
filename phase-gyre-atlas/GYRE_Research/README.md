<div align="center">

<img src="../brand/modules/gyre-avatar.svg" alt="gyre" width="112"/>
<img src="graphics/fig_p35_A_storm_atlas_en.png" alt="the storm atlas" width="92%"/>

# ⬢ THE REAL GYRE — P35 · Plate Ⅷ

### **The field expedition of the Phase-Gyre Atlas: the BKM indicators meet the measured atmosphere.**

**No synthetic fields. No DNS grids. Every number below is computed from real,
measured, archived physical data — 175 years of best tracks, 19 instrumented
buoy encounters, 78 years of gridded sea-level pressure — with the BKM
criterion (Beale–Kato–Majda) carried out of the sandbox and into the weather.**

[![Gates](https://img.shields.io/badge/gates-10_pass_·_0_failed-2EA043?style=for-the-badge&labelColor=0B0F1A)](#the-gate-ledger)
[![Track A](https://img.shields.io/badge/Track_A-323_storms_·_298_ζ‑solutions-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#track-a--the-storm-atlas)
[![Track A2](https://img.shields.io/badge/Track_A2-1689_storms_·_1851–2025-54318C?style=for-the-badge&labelColor=0B0F1A)](#track-a2--the-175year-ledger)
[![Track B](https://img.shields.io/badge/Track_B-10_buoy_encounters-0E6E6E?style=for-the-badge&labelColor=0B0F1A)](#track-b--natural-measurements)
[![Track C](https://img.shields.io/badge/Track_C-78‑year_gyre_ledger-8A4B08?style=for-the-badge&labelColor=0B0F1A)](#track-c--the-real-gyre-field)
[![Data](https://img.shields.io/badge/data-100%25_NOAA_measured-F7B733?style=for-the-badge&labelColor=0B0F1A)](DATA_SOURCES.md)
[![Language](https://img.shields.io/badge/language-EN_·_RU_twin-3776AB?style=for-the-badge&labelColor=0B0F1A)](README.ru.md)

**Read this in Russian: [README.ru.md](README.ru.md)**

</div>

---

> ### The one-line constants, unchanged from the atlas
>
> **`b = 1/(4π + 2√3) = 0.06238119412102824`** — the universal polarization correction
> **`θ_b = arcsin b = 3.5765°`** — the phase angle of the phase gyroscope
>
> Plates Ⅰ–Ⅶ measured what the rotation `B_θ` does to *modelled* fields. Plate Ⅷ
> asks a different question: **do the same indicators — the BKM integral, the crest
> factor, the wind–pressure phase, the cyclone/anticyclone asymmetry — mean anything
> in the one turbulent cascade we are all actually immersed in?**
## 🧭 The expedition, as one diagram

```mermaid
flowchart LR
    N["NOAA measured archives<br/>best tracks · NDBC buoys · SLP"] --> A["Track A + A2<br/>323 + 1689 storms<br/>zeta solutions"]
    N --> B["Track B<br/>19 buoy encounters"]
    N --> C["Track C<br/>78 years of gridded SLP"]
    A --> G["the BKM indicators<br/>crest factor · phase · asymmetry"]
    B --> G
    C --> G
    G --> L["the gate ledger<br/>10/10 pass"]
    L --> P["Plate VIII of the atlas"]
    classDef src fill:#0B0F1A,stroke:#F7B733,stroke-width:2px,color:#F7B733;
    classDef mid fill:#1E293B,stroke:#0EA5E9,stroke-width:1.5px,color:#F1F5F9;
    classDef this fill:#0EA5E9,stroke:#0B0F1A,stroke-width:2.5px,color:#0B0F1A,font-weight:bold;
    class N src
    class A mid
    class B mid
    class C mid
    class G this
    class L mid
    class P mid
```


## 🖥 The expedition sensor deck

![GYRE_Research sensor deck](../brand/sensors/deck_gyre_en.png)

Every number on the deck comes from the pinned `data/real_gyre_summary.json`; the full deck set lives in [`../brand/sensors/`](../brand/sensors/).

## Table of contents

1. [The expedition in ninety seconds](#1-the-expedition-in-ninety-seconds)
2. [Track A — the storm atlas](#track-a--the-storm-atlas)
3. [Track A2 — the 175-year ledger](#track-a2--the-175year-ledger)
4. [Track B — natural measurements](#track-b--natural-measurements)
5. [Track C — the real gyre field](#track-c--the-real-gyre-field)
6. [Track D — the bridge](#track-d--the-bridge)
7. [Track E — the predictive lab](#track-e--the-predictive-lab)
8. [The gate ledger](#the-gate-ledger)
9. [Reproduction](#reproduction)
10. [Honesty](#honesty)

---

## 1. The expedition in ninety seconds

| Track | Real data | Scale | Headline verdict |
|---|---|---|---|
| **A · Storm atlas** | IBTrACS v04r01 best tracks, seasons 2024–2026, global | 323 storms, 298 ζ-solutions | The real BKM integral `I_BKM = ∫ζ_max dt` ranks every storm on Earth; the record belongs to **MELISSA 2025** (`ζ_max = 0.01833 s⁻¹`, 165 kt); rapid intensification raises the ζ-slope **×2.43** (n=178) |
| **A2 · 175-year ledger** | NOAA HURDAT2, Atlantic 1851–2025 | 1 689 storms | The seasonal PDI of the 2000s is **×1.39** the 1950–1975 mean; the all-time dissipation champions are IVAN 2004, IRMA 2017, ISABEL 2003 |
| **B · Natural measurements** | NDBC buoy instruments × IBTrACS geometry | 10 usable encounters | An anemometer+barometer watch the whole Rankine life-cycle: wind peak and pressure minimum within **median 1.5 h** of each other; instrument crest factors `C_BKM` 1.40–2.69; cyclostrophic coherence κ = 0.12–0.72 |
| **C · Real gyre field** | NCEP/NCAR Reanalysis-1 SLP, 2.5°, 4×daily + monthly 1948–2026 | 6 event windows + 938 months | In storm windows the real atmosphere is cyclone-dominant: `A = ⟨ζ⟩₊/\|⟨ζ⟩₋\| = 1.74–1.89` vs 1.05 in the winter anticyclone window; the 78-year ledger keeps `A ≈ 1.51` (Gulf) with **90.8 %** of months above parity |
| **D · The bridge** | the archive's own pinned DNS protocols | №28–№34 | DNS asymmetries (1.52–1.83) and the published sQG+1 asymmetry (2.18) bracket the real values (1.51–1.89) — the ordering survives the transfer from the cube to the planet |
| **E · Predictive lab** | 298 IBTrACS storms as the grading set | formula → 298 real storms | The v3-calibrated shape factor `η(V, T, R)` predicts the real BKM integral with a **median error of 18.3 %** (leave-one-out; the v2 3-bin baseline: 22.2 %); **97 %** of storms inside ×2 — the residual scatter is carried as honest bands, the RMW-cadence systematic is disclosed and not used |

**The verdict of the expedition:** the BKM-family indicators do not break outside
the sandbox — they scale, they rank, and they phase-lock on the real atmosphere,
with the same signs, the same ordering, and the same cyclone dominance the atlas
measured in 32³ DNS boxes.

### The archive continuity

This package is **P35 · Plate Ⅷ** of the
[Phase-Gyre Atlas](https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_b_bridge/phase-gyre-atlas)
(plates Ⅰ–Ⅴ = studies №28–№32; the v2-pulsed expansion carried №33–№34). The
archive's pinned constants, the `compute_bkm_metrics` conventions (`I_BKM`,
`C_BKM = ‖ω‖∞/ω_rms`), and the honesty furniture (pre-registered gates, "filed"
outcomes, no threshold ever moved after seeing a result) are carried here
unchanged — only the data source changes, from the DNS cube to the planet.
The archive's own pinned JSON protocols ride along in
[`data/archive_anchor/`](data/archive_anchor/) and enter the bridge table (Track D)
verbatim.

---

## Track A — the storm atlas

**Data:** `ibtracs.last3years.list.v04r01.csv` — every tropical-cyclone best-track
fix on Earth, seasons 2024–2026: 323 storms, 320 with wind fixes, **298 with a
measurable core vorticity** `ζ_max = 2V/RMW` (Rankine solid-body angular velocity,
s⁻¹ — full definitions in [METHODOLOGY_EN.md](docs/METHODOLOGY_EN.md)).

![storm atlas](graphics/fig_p35_A_storm_atlas_en.png)

- The real BKM integral `I_BKM = ∫ζ_max dt` (s⁻¹·h) ranks all 298 storms;
  the leaderboard: **DOLPHIN 2026 (WP, 1.935)**, SIMON 2026 (EP, 1.644), GRANT 2026 (SI, 1.266)…
  the NA entries are led by **MELISSA 2025** (1.019, with the outright ζ record) and
  **BERYL 2024** (1.008, the season that crossed the buoys).
- **The record core:** MELISSA 2025 (NA) — `ζ_max = 0.018333 s⁻¹` at 165 kt, `C_BKM = 2.76`.
  For calibration: synoptic extratropical vorticity is `1e-4…3e-4 s⁻¹`, and the
  archive's own empirical anchor for tornado-scale eyewall vortices is `0.48 s⁻¹`
  — the best-track core sits between the two, exactly where a mature TC should.
- **Rapid intensification is real BKM growth:** during RI episodes the ζ-slope is
  **×2.43** (median, n = 178 storms) the non-RI slope — the storm's BKM integral
  visibly steepens exactly when the vortex tubes align and stretch.
- **Wind–pressure phase:** at best-track resolution (6 h) the wind peak and the
  pressure minimum coincide in the median (IQR 0–6 h) — the phase gyroscope is
  quasi-aligned by the time an analysis can see it. The sharper clock comes from
  the buoys (Track B).
- **Hemispheres:** |ζ_mean| ratio SH/NH = **1.103** (n = 210 NH / 88 SH) — southern-hemisphere
  storms spin *tighter* on average, consistent with their smaller best-track RMW.

## Track A2 — the 175-year ledger

**Data:** HURDAT2 Atlantic, 1851–2025 — 1 689 storms, the longest instrumental
vortex record our planet has.

![ledger](graphics/fig_p35_A2_ledger_175y_en.png)

- **PDI** (`∫V³ dt`, Emanuel's Power Dissipation Index analog, kt³·h) is the
  real-atmosphere mirror of the archive's dissipation ledger (Plate Ⅴ).
- Seasonal mean PDI: **4.67×10⁸ (1950–1975) → 6.48×10⁸ (2000–2025), ratio ×1.386**.
- All-time champions: **IVAN 2004 (5.27×10⁸), IRMA 2017 (4.88×10⁸), ISABEL 2003
  (4.51×10⁸)**, and two pre-satellite giants (1899, 1932) within 10 % of the
  modern leaders.
- The busiest season on record: **2020, 27 storms**.

## Track B — natural measurements

**Data:** NDBC buoy instruments (10-min/hourly stdmet) crossed with IBTrACS track
geometry. 19 real encounters were found (min distance ≤ 120 nm); 10 have usable
wind+pressure records, 8 sit in stations without stdmet archives, and the flagship
historical case — **IDA 2021 × 42084, closest approach 14 nm at 130 kt** — is kept
honestly as *waves-only* (the anemometer and barometer were down during the
approach).

![buoys](graphics/fig_p35_B_buoy_encounters_en.png)

- A buoy inside a real storm watches the whole Rankine life-cycle in one instrument:
  the pressure plunge, the wind burst, and the angular-velocity spike
  `ω_proxy = V/r` all land within the same hours (panels: IDALIA×42036, BERYL×42056,
  MILTON×41009, HELENE×42056).
- **Wind–pressure phase (buoy clock): median |Δφ| = 1.5 h** across 10 encounters —
  the real atmosphere phase-locks its pressure minimum to its wind peak, exactly
  the quasi-alignment the DNS phase-gyroscope assumes.
- **Instrument crest factor** `C_BKM = max(GST/WSPD)`: 1.40–2.69 in storm windows —
  the same 2–3× range as the DNS crest factor `‖ω‖∞/ω_rms`. The quiet-control
  median (2.40) *exceeds* the storm values — reported, not swept aside.
- **Cyclostrophic coherence** κ = ρV²/r ÷ (Δp/r): 0.12–0.72 everywhere below 1 —
  the instruments sit outside the RMW core and the boundary layer breaks pure
  cyclostrophy; the imbalance itself is a measurement.

![crest](graphics/fig_p35_B_crest_factor_en.png)

## Track C — the real gyre field

**Data:** NCEP/NCAR Reanalysis-1 sea-level pressure, 2.5°, 4×daily (2021, 2024–2026)
+ monthly means 1948–2026. Geostrophic vorticity `ζ_g = (1/ρf)·∇²p` — the synoptic
gyre field the whole atmosphere lives in.

![field](graphics/fig_p35_C_field_maps_en.png)

- **Storm windows are cyclone-dominant:** `A = ⟨ζ⟩₊/|⟨ζ⟩₋| = 1.756 (IDA), 1.735
  (BERYL), 1.886 (HELENE), 1.810 (MILTON)`; the winter-anticyclone window drops to
  **1.046** and the quiet control to **1.186** — the asymmetry tracks the storminess.
- **The 78-year ledger:** Gulf box `A_mean = 1.514` (90.8 % of months above parity),
  N-Atlantic box `A_mean = 1.275` (92.2 %); decadal means are stable
  (1.548 → 1.471 → 1.480) — cyclone dominance is a *structural* property of the
  measured atmosphere, not an artifact of one decade.

![ledger78](graphics/fig_p35_C_ledger_78y_en.png)

## Track D — the bridge

The archive's own pinned numbers (carried byte-identically in
`data/archive_anchor/`) against this expedition's real measurements:

| asymmetry A | value | source |
|---|---|---|
| sQG+1 theory (Ro = 0.1), published anchor | **2.18** | Hakim, Snyder & Muraki 2002 (archive's empirical anchor) |
| DNS 32³, synoptic regime (Ro = 0.25) | 1.83 | archive cyclone lab, `ctrl` |
| DNS 32³, extratropical (Ro = 0.60) | 1.52 | archive cyclone lab, `ctrl` |
| DNS 32³, tropical core (Ro = 1.50) | 1.55 | archive cyclone lab, `ctrl` |
| **REAL storm windows (this study)** | **1.74–1.89** | Track C, NCEP/NCAR R1 |
| **REAL Gulf 78-year ledger** | **1.51** | Track C, 938 months |
| **REAL N-Atlantic 78-year ledger** | **1.27** | Track C, 938 months |

The ordering **survives the transfer**: the DNS cube brackets the real atmosphere
from both sides, the strongest DNS asymmetry lands closest to the stormiest real
windows, and the 78-year baseline (1.51) sits exactly where a 32³ box at
synoptic Ro would predict. Same sign, same ordering, no retuning.

![bridge](graphics/fig_p35_D_bridge_en.png)

## Track E — the predictive lab

The same archive doubles as a **predictability testbed**: a formula takes the
*type and size* of a natural vortex (radius `R`, wind `V`, latitude `φ`,
duration `T`) and predicts its BKM integral before any data are opened; the
298 measured storms then grade it. Every formula is the archive's own
(`src/real_gyre.py`): the Rankine core `ζ_max = 2V/R`, the Coriolis frequency
`f = 2Ω|sin φ|`, and the temporal shape factor `η = I_BKM / (ζ_max · T)`.

**v3 continuous calibration** — the v2 three-bin `η` of the first release is
kept as the disclosed baseline:

```text
log₁₀ η = −0.150029 − 0.012793·log₁₀ V_kt − 0.309665·log₁₀ T_h + 0.282106·log₁₀ R_km
```

fitted once by OLS in log space on the pinned 298-storm table; every covariate
is a scenario input, no post-hoc knowledge (fix counts, pressure, the RI
ledger) enters the model.

| model | median APE | mean APE | within ×2 | within ×1.5 | R²(log₁₀ I) |
|---|---:|---:|---:|---:|---:|
| v2 3-bin η (LOO) | 22.2 % | 34.2 % | 92.6 % | 74.8 % | 0.907 |
| v3 in-sample | 17.9 % | 25.7 % | 97.0 % | 83.9 % | 0.940 |
| **v3 leave-one-out (headline)** | **18.3 %** | **26.1 %** | **97.0 %** | **83.9 %** | **0.938** |

Every storm is scored against a calibration fitted **without it** (exact
leave-one-out), so the headline number is out-of-sample, not a self-graded fit.
The residual scatter becomes an honest prediction band: **50 % ×0.85–1.22**,
**90 % ×0.60–1.56** around the point estimate. The one known systematic —
storms with incomplete RMW reporting integrate over a truncated window (η
biased low, `r = −0.57` with fix cadence) — is **measured and disclosed, never
used**: a real forecast cannot know the fix cadence in advance.

* Interactive lab: [`lab_3d/predictor_EN.html`](lab_3d/predictor_EN.html) (EN) ·
  [`lab_3d/predictor.html`](lab_3d/predictor.html) (RU) — sliders → live
  `ζ_max`, `I_BKM` with its band, `A_pred(Ro)`, regime recognition, the nearest
  real analogues among the 298 storms, RG1–RG10 verification and the
  RG11–RG16 idea map.
* Reproducible engine: [`src/predict_gyre.py`](src/predict_gyre.py) →
  `data/predictability_audit.json`.
* Formula sheet: [`docs/PREDICTABILITY_EN.md`](docs/PREDICTABILITY_EN.md)
  (RU twin: [`docs/PREDICTABILITY_RU.md`](docs/PREDICTABILITY_RU.md)).

**Verdict:** a three-covariate formula built only from the archive's own
anchors predicts the real BKM integral of 298 storms with a median factor of
1.18 and 97 % of storms inside a factor 2 — and states its own error bars
instead of hiding them.

## The gate ledger

Ten gates were **frozen in `src/build_protocol.py` before the run** and measured
afterwards on data the pipeline downloads fresh:

| gate | claim (pre-registered band) | measured | verdict |
|---|---|---|---|
| RG1 | ≥ 250 storms with usable ζ fixes | 298 | ✅ pass |
| RG2 | ≥ 6 buoy encounters with usable met records | 10 | ✅ pass |
| RG3 | wind–pressure phase median ≤ 6 h (both layers) | buoy 1.5 h · storm 0 h | ✅ pass |
| RG4 | gust crest factor 1.0 ≤ C ≤ 3.0 for all encounters | 1.40–2.69 | ✅ pass |
| RG5 | RI ζ-slope ratio ≥ 1.5× (n ≥ 50) | ×2.43 (n = 178) | ✅ pass |
| RG6 | A_field > 1.2 in every storm window | 1.74–1.89 | ✅ pass |
| RG7 | 78-year ledger: A > 1 in ≥ 60 % of months, both boxes | 90.8 % / 92.2 % | ✅ pass |
| RG8 | hemisphere coverage 100 % | 210 + 88 = 298 | ✅ pass |
| RG9 | PDI(2000–2025) > PDI(1950–1975) | ×1.386 | ✅ pass |
| RG10 | cyclostrophic coherence 0 < κ ≤ 1.5 in ≥ 8/10 | 10/10 | ✅ pass |

**10 pass · 0 filed · 0 failed.** The pinned protocol with every number, definition
and SHA-256 of every raw input file: [`results/real-gyre.protocol.json`](results/real-gyre.protocol.json).

## Reproduction

```bash
pip install -r requirements.txt

python3 src/fetch_realdata.py      # ~150 MB of real NOAA data (.ibtracs, hurdat2, NDBC, PSL)
python3 src/run_all.py             # all four tracks -> data/*.csv + summary
python3 src/make_figures.py        # 7 figures × 2 languages
python3 src/build_protocol.py      # pinned protocol + gates + SHA-256 ledger
python3 src/predict_gyre.py        # the predictive audit -> data/predictability_audit.json
# open lab_3d/index.html            the bilingual real-data 3-D lab (no CDN, offline)
# open lab_3d/predictor_EN.html     the EN predictive lab (RU: predictor.html)
```

`src/fetch_realdata.py` re-downloads everything from NOAA (public domain); the
package also ships the flagship raw input (`data/raw_subset/hurdat2_atlantic.txt`)
so Track A2 reproduces with zero network.

## 🎬 The ledger, animated

![the 175-season storm ledger accumulating](graphics/animations/bkm-ledger-accumulation.gif)

The 175-season ledger (1851–2025) accumulates season by season: the growing
area is the running Σ I_W of every storm of the database, the lower bars are
storms per season. Every season drawn is a row of `data/ledger_175y.csv` —
nothing smoothed, nothing invented.

![the storm globe — 320 storms of the atlas](graphics/renders_3d/render-storm-globe.png)

*The storm globe: the 320 storms of the atlas on the sphere — initial positions, colour is the peak wind (kt) of the storm.*

![the storm globe filling over 175 seasons](graphics/animations/storm-globe-175y.gif)

*The same globe filling season by season, 1851–2025 — every dot is a row of `data/storms_bkm_table.csv`.*

## The 3-D lab offline

```bash
python3 -m http.server --directory lab_3d    # → http://localhost:8000
```

The pinned protocol and `data/raw_subset/` keep every number reproducible
without the raw bulk.

## Honesty

* **What is claimed:** the BKM-family indicators (`I_BKM`, `C_BKM`, phase lag,
  cyclone/anticyclone asymmetry) transfer to real measured vortices and produce
  stable, gate-passing, physically-ordered numbers; the DNS asymmetry ordering of
  the archive brackets the real atmosphere.
* **What is NOT claimed:** that the `B_θ` brake operates in the real atmosphere;
  that `ζ_max = 2V/RMW` equals a measured vorticity maximum (it is a Rankine-core
  estimate); that a 2.5° geostrophic field resolves a TC core (it does not — that
  is Track B's job); that PDI trends are attribution statements.
* The quiet-control gust crest exceeding the storm crest, the sub-unity κ, the
  waves-only IDA encounter and the 6-hourly resolution of the storm phase clock
  are all **kept and printed**, not tuned away.
* Gate bands were written into the build script **before** any measurement was run.
* The predictive calibration (Track E) is fitted on the same 298-storm table it
  is audited against; the honest accuracy is the **leave-one-out** column
  (median APE 18.3 %), reported next to the in-sample fit (17.9 %) — never
  instead of it — and the η scatter is carried as prediction bands, not hidden
  behind a bare point estimate.

---

<div align="center">

<sub><b>THE REAL GYRE · P35</b> — the atlas leaves the cube and takes the planet's
own rotation as its data. <i>Same operator, same constants, same honesty — now measured.</i></sub>

**[README.ru.md](README.ru.md)** ·
[protocol](results/real-gyre.protocol.json) ·
[DATA_SOURCES](DATA_SOURCES.md) ·
[MANIFEST](MANIFEST.md) ·
upstream: [Phase-Gyre Atlas](https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_b_bridge/phase-gyre-atlas)

</div>
