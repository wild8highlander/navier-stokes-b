<div align="center">

# P35EN · PLATE Ⅷ · THE REAL GYRE
### the field expedition — the BKM indicators on the measured atmosphere

</div>

| | |
|---|---|
| protocol | `p35x · real-gyre` → [`results/real-gyre.protocol.json`](../../../results/real-gyre.protocol.json) |
| data engine | `src/fetch_realdata.py` → `src/run_all.py` |
| forge | `src/make_figures.py` · lab: `lab_3d/index.html` |
| data | NOAA IBTrACS v04r01 · NOAA HURDAT2 1851–2025 · NDBC stdmet instruments · NCEP/NCAR Reanalysis-1 |
| upstream | Phase-Gyre Atlas plates Ⅰ–Ⅶ (studies №28–№34), constants `b = 1/(4π+2√3)`, `θ_b = 3.5765°` |
| gates | **10 pass · 0 filed · 0 failed** |
| language | English (this document) · Russian twin: [`docs/RU/P35/README.ru.md`](../../RU/P35/README.ru.md) |

---

## 1 · The expedition map

```mermaid
flowchart LR
    subgraph S["❖ SKY — the best tracks"]
        A["Track A · IBTrACS 2024–2026<br>323 storms · 298 ζ-solutions<br>I_BKM · C_BKM · Δφ"]
        A2["Track A2 · HURDAT2 1851–2025<br>1689 storms<br>PDI ledger"]
    end
    subgraph W["❖ WATER — the instruments"]
        B["Track B · NDBC buoys<br>10 usable encounters<br>ω_proxy · gust crest · κ"]
    end
    subgraph F["❖ FIELD — the gridded gyre"]
        C["Track C · NCEP/NCAR R1 SLP<br>6 event windows + 938 months<br>ζ_g · asymmetry A"]
    end
    subgraph D["❖ BRIDGE — the archive"]
        DD["Track D · pinned DNS protocols<br>№28–№34 → reality"]
    end
    A --> A2
    A --> B
    A --> C
    A2 --> DD
    B --> DD
    C --> DD
```

Every arrow carries **measured** numbers only. The four data layers are
independent: best tracks (analyses assembled from aircraft/satellite), buoy
instruments (raw field measurements), gridded reanalysis (assimilated fields),
and the archive's pinned DNS (the cube). When four independent layers agree on
sign and ordering, the result is about the planet, not about one pipeline.

## 2 · Definitions (pinned)

The full formula sheet with units and conventions lives in
[METHODOLOGY_EN.md](../../METHODOLOGY_EN.md). The five core objects:

| object | definition | units |
|---|---|---|
| `ζ_max` | `2V/RMW` — Rankine solid-body angular velocity of the TC core | s⁻¹ |
| `I_BKM` | `∫ ζ_max dt` — the real BKM integral (Beale–Kato–Majda analog) | s⁻¹·h |
| `C_BKM` | `max(ζ)/rms(ζ)` — crest factor (mirror of P34EN's `‖ω‖∞/ω_rms`) | – |
| `ω_proxy` | `V_buoy/r(t)` — angular velocity of the flow at the instrument | s⁻¹ |
| `A` | `⟨ζ⟩₊/|⟨ζ⟩₋|` — cyclone-vs-anticyclone asymmetry of a field/window | – |

The handedness of a storm is set by its hemisphere (the ζ magnitude is
sign-free by construction); the wind–pressure phase `Δφ = t(P_min) − t(V_max)`
is computed inside each storm/buoy window independently of any model.

## 3 · Track A — the storm atlas (IBTrACS 2024–2026)

323 storms, 320 with wind fixes, **298 with measurable core vorticity**
(RMW-bearing fixes). The full table: [`data/storms_bkm_table.csv`](../../../data/storms_bkm_table.csv).

**Top-15 by the real BKM integral `I_BKM = ∫ζ_max dt` (s⁻¹·h):**

| storm | season | basin | hemi | V (kt) | ζ_max (s⁻¹) | C_BKM | I_BKM |
|---|---|---|---|---|---|---|---|
| DOLPHIN | 2026 | WP | NH | 144 | 0.01422 | 2.09 | **1.935** |
| SIMON | 2026 | EP | NH | 135 | 0.01500 | 1.87 | 1.644 |
| GRANT | 2026 | SI | SH | 119 | 0.01322 | 2.81 | 1.266 |
| DUDZAI | 2026 | SI | SH | 124 | 0.01378 | 2.08 | 1.257 |
| POLO | 2026 | EP | NH | 155 | 0.00861 | 1.79 | 1.123 |
| KIKO | 2025 | EP | NH | 125 | 0.01333 | 2.55 | 1.086 |
| CHIDO | 2025 | SI | SH | 140 | 0.01556 | 2.40 | 1.049 |
| MELISSA | 2025 | NA | NH | 165 | **0.01833** | 2.76 | 1.019 |
| CHAMPI | 2026 | WP | NH | 159 | 0.01422 | 2.84 | 1.017 |
| VINCE | 2025 | SI | SH | 145 | 0.00806 | 1.94 | 1.016 |
| BERYL | 2024 | NA | NH | 145 | 0.01556 | **3.41** | 1.008 |
| NOLO | 2026 | EP | NH | 135 | 0.01167 | 5.62 | 0.984 |
| LOWELL | 2026 | EP | NH | 140 | 0.00778 | 2.31 | 0.915 |
| RAGASA | 2025 | WP | NH | 150 | 0.01667 | 2.60 | 0.899 |
| ANGGREK | 2024 | SI | SH | 115 | 0.00611 | 2.31 | 0.896 |

Findings:

1. **The integral separates storm *lives*, not storm *peaks*.** DOLPHIN wins the
   I_BKM ledger with a lower ζ_max than MELISSA — long, steady core spin beats a
   short extreme core. This is exactly the separation `I_BKM` was designed for
   in the DNS (P34EN: peak suppression ≠ integral suppression).
2. **The ζ record belongs to MELISSA 2025** — 0.018333 s⁻¹ at 165 kt. Between the
   synoptic scale (1e-4…3e-4 s⁻¹) and the eyewall-tornado scale (0.48 s⁻¹).
3. **RI is visible in the BKM slope** — ×2.43 median amplification (n = 178).
4. **The crest factor spreads 1.79–5.62** — BERYL 2024 (3.41) and NOLO 2026 (5.62)
   are the "spiky" storms: their core vorticity lives in short intense bursts,
   the DNS-P34EN regime where peak suppression matters most.
5. **Hemispheres:** |ζ_mean| SH/NH = 1.103 (210 NH / 88 SH) — southern tracks spin
   tighter on average.
6. **Phase:** at 6-hourly best-track resolution wind peak and pressure minimum
   coincide in the median (IQR 0–6 h).

## 4 · Track A2 — the 175-year ledger (HURDAT2 1851–2025)

1 689 storms. Seasonal tables: [`data/ledger_seasons.csv`](../../../data/ledger_seasons.csv).

- Seasonal PDI (kt³·h): mean 1950–1975 = 4.674×10⁸, mean 2000–2025 = 6.480×10⁸,
  **ratio ×1.386** (gate RG9, direction pre-registered).
- All-time PDI champions: IVAN 2004 (5.267×10⁸), IRMA 2017 (4.884×10⁸),
  ISABEL 2003 (4.513×10⁸), the 1899 San Ciriaco hurricane (4.341×10⁸),
  the 1932 Cuba hurricane (4.323×10⁸).
- Peak season: 2020 — 27 storms. The busiest decade by mean PDI: 2000s.
- The ledger is the real mirror of Plate Ⅴ's dissipation twins: `∫V³ dt` is the
  atmosphere's own "dissipation ledger", 175 years deep.

## 5 · Track B — natural measurements (NDBC × IBTrACS)

19 encounters found; 10 with usable instrument records. Full table:
[`data/buoy_encounters.csv`](../../../data/buoy_encounters.csv); hourly series:
`data/buoy_series/*.csv`.

| storm | yr | buoy | dist (nm) | r_min (km) | W_pk (m/s) | P_min (hPa) | ω_proxy pk (s⁻¹) | I_BKM (s⁻¹·h) | C storm | C quiet | Δφ (h) | κ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HAROLD | 2023 | 42020 | 18.1 | 34 | 16.1 | 1001.7 | 0.00048 | 0.0031 | 1.93 | 2.50 | +0 | 0.53 |
| IDALIA | 2023 | 42036 | 12.0 | 22 | 22.7 | **976.4** | **0.00102** | 0.0055 | 2.15 | 3.33 | +1 | 0.18 |
| ALBERTO | 2024 | 42055 | 5.5 | 10 | 15.2 | 997.0 | 0.00034 | 0.0051 | **2.69** | 1.54 | −1 | 0.46 |
| BERYL | 2024 | 42056 | 27.2 | 50 | **25.0** | 996.7 | 0.00050 | 0.0048 | **1.40** | 1.91 | +0 | 0.21 |
| DEBBY | 2024 | 42036 | 24.5 | 45 | 19.3 | 998.1 | 0.00043 | 0.0060 | 2.39 | 2.91 | +1 | 0.36 |
| FRANCINE | 2024 | 42055 | 39.2 | 73 | 11.5 | 1003.1 | 0.00012 | 0.0051 | 2.06 | 4.17 | −10 | 0.12 |
| HELENE | 2024 | 42056 | 14.4 | 27 | 15.4 | 992.8 | 0.00045 | **0.0064** | 1.50 | 2.00 | −11 | 0.20 |
| MILTON | 2024 | 41009 | 12.6 | 23 | 19.9 | 980.5 | 0.00079 | 0.0050 | 1.93 | 2.30 | +2 | 0.47 |
| RAFAEL | 2024 | 42001 | 73.4 | 136 | 16.7 | 1001.6 | 0.00011 | 0.0058 | 1.53 | 2.03 | −9 | 0.29 |
| CHANTAL | 2025 | 41010 | 90.2 | 167 | 12.7 | 1011.5 | 0.00007 | 0.0051 | 1.47 | 3.00 | **+20** | 0.72 |
| IDA | 2021 | 42084 | 14.2 | – | – | – | – | – | – | – | – | – |
| (7 more) | – | – | ≤98 | – | – | – | – | – | – | – | – | – |

Findings:

1. **The phase gyroscope is real and tight:** median |Δφ| = 1.5 h. The outliers
   are the physics, not the noise: FRANCINE/HELENE/RAFAEL (−9…−11 h) show the
   pressure minimum *lagging* the local wind peak at distant stations (the
   gyre passes before the core arrives), and CHANTAL's +20 h is a distant-pass
   (90 nm, wind peak from the outer circulation).
2. **ω_proxy peaks 7×10⁻⁵…1.0×10⁻³ s⁻¹** at the instruments — the same order as
   the archive's extratropical ζ anchor (1e-4…3e-4 s⁻¹), three orders below the
   best-track core estimate (as expected for a station outside the RMW).
3. **Crest factors 1.40–2.69 in storm windows** vs quiet controls 1.54–4.17
   (median 2.40): the gust factor is a *relative* instrument statistic. Kept, printed.
4. **κ < 1 everywhere** (0.12–0.72): boundary layer + finite-RMW geometry break
   pure cyclostrophy; the imbalance is reported as a measurement, not a failure.
5. **IDA×42084 is carried as waves-only** — the anemometer/barometer were out
   during the 130-kt approach. Honesty over tidiness.

## 6 · Track C — the real gyre field (NCEP/NCAR R1)

| event | storm | fields | ζ_g max (s⁻¹) | ζ_g min (s⁻¹) | A mean | A peak | skew | I_BKM field |
|---|---|---|---|---|---|---|---|---|
| IDA_2021 | IDA | 24 | 4.86e-06 | −1.53e-06 | 1.756 | 2.183 | 1.49 | 3.0e-04 |
| BERYL_2024 | BERYL | 28 | 4.00e-06 | −1.25e-06 | 1.735 | 1.543 | 1.85 | 3.6e-04 |
| HELENE_2024 | HELENE | 16 | 5.98e-06 | −1.77e-06 | **1.886** | 1.732 | 1.84 | 3.5e-04 |
| MILTON_2024 | MILTON | 16 | 5.94e-06 | **−2.71e-06** | 1.810 | 1.754 | 1.46 | 2.9e-04 |
| WINTER_ANTICYCLONE_2026 | — | 20 | 1.23e-06 | −1.04e-06 | **1.046** | 1.313 | **0.25** | 1.0e-04 |
| QUIET_CONTROL_2025 | — | 20 | 1.61e-06 | −1.23e-06 | 1.186 | 1.756 | 0.60 | 1.2e-04 |

And the 78-year ledger (938 months, monthly means 1948–2026):

| box | A mean | months above parity | 1960s | 2000s | 2015–2026 |
|---|---|---|---|---|---|
| Gulf of Mexico | **1.514** | 90.8 % | 1.548 | 1.471 | 1.480 |
| N Atlantic (MDR) | 1.275 | 92.2 % | 1.269 | 1.269 | 1.226 |

Readings: storm windows carry the cyclone asymmetry (1.74–1.89, skew 1.46–1.85);
the winter anticyclone window flattens it to parity (A = 1.046, skew 0.25); the
78-year baseline is stable across six decades. Cyclone dominance is structural.

## 7 · Track D — the bridge to the archive

| asymmetry A | value | origin |
|---|---|---|
| sQG+1, Ro = 0.1 (published anchor) | 2.18 | Hakim, Snyder & Muraki 2002 — carried in the archive's own `empirical_anchors` |
| DNS 32³ · Ro = 0.25 (`ctrl`) | 1.833 | archive cyclone lab, pinned `dns_summary.json` |
| DNS 32³ · Ro = 0.60 | 1.521 | ↑ |
| DNS 32³ · Ro = 1.50 | 1.547 | ↑ |
| REAL storm windows | 1.74–1.89 | Track C (this study) |
| REAL Gulf 78-y ledger | 1.514 | Track C (this study) |
| REAL N-Atlantic 78-y ledger | 1.275 | Track C (this study) |

The DNS bracket [1.52, 1.83] and the theory anchor 2.18 enclose the real storm
windows; the real long-baseline (1.51) lands on the DNS synoptic value. The
crest-factor bridge: DNS `C_BKM` (P34EN) 2.3–6.3 ↔ storm atlas 1.79–5.62 ↔ buoy
instruments 1.40–2.69 — one ordering, three independent layers.

## 8 · The gate ledger

Pre-registered in `src/build_protocol.py` **before** the run (see §9):

| gate | band | measured | verdict |
|---|---|---|---|
| RG1 coverage | ≥ 250 ζ-solutions | 298 | ✅ |
| RG2 encounters | ≥ 6 usable | 10 | ✅ |
| RG3 phase | median ≤ 6 h | 1.5 h / 0 h | ✅ |
| RG4 crest | all C ∈ [1.0, 3.0] | 1.40–2.69 | ✅ |
| RG5 RI coherence | ratio ≥ 1.5, n ≥ 50 | ×2.43, n = 178 | ✅ |
| RG6 field asymmetry | A > 1.2 all storm windows | 1.74–1.89 | ✅ |
| RG7 78-y ledger | A > 1 in ≥ 60 % months | 90.8 % / 92.2 % | ✅ |
| RG8 hemisphere coverage | 100 % | 298/298 | ✅ |
| RG9 PDI direction | ratio > 1 | 1.386 | ✅ |
| RG10 cyclostrophy | 0 < κ ≤ 1.5 in ≥ 8/10 | 10/10 | ✅ |

**10/10 pass.** Every raw input file is SHA-256 pinned in
[`results/real-gyre.protocol.json`](../../../results/real-gyre.protocol.json).

## 9 · Honesty — what is and is not claimed

**Claimed.** The BKM-family indicators transfer to the measured atmosphere and
produce stable, gate-passing, physically ordered numbers; the DNS asymmetry
ordering of the archive brackets the real one; RI, storms and seasons are
separated by the real `I_BKM` exactly the way the DNS separates them.

**Not claimed.** That `B_θ` operates in nature; that `ζ_max = 2V/RMW` is a
measured vorticity maximum (a Rankine estimate); that a 2.5° geostrophic field
sees a TC core (it cannot — Track B exists for that); that PDI ratios are
attribution statements about climate; that the buoy ω_proxy equals the local
vorticity at the instrument (it is the angular velocity of the flow *about the
storm centre*, measured).

**Kept and printed.** Quiet-control crest > storm crest; κ < 1 everywhere; the
waves-only IDA encounter; the 6-hourly resolution of the storm phase clock; the
8 stations without stdmet archives.

## 10 · Reproduction

```bash
pip install -r requirements.txt
python3 src/fetch_realdata.py     # ~150 MB real NOAA data
python3 src/run_all.py            # tracks A · A2 · B · C · D
python3 src/make_figures.py       # 7 figures × {en, ru}
python3 src/build_protocol.py     # p35x protocol + gates + SHA-256
```

---

<div align="center">

<sub><b>P35 · THE REAL GYRE</b> — <i>the atlas measured the cube; the cube measured up to the planet.</i></sub>

[↑ README.md](../../../README.md) · [README.ru.md](../../../README.ru.md) ·
[protocol p35x](../../../results/real-gyre.protocol.json) ·
[plate Ⅶ · P34EN (upstream)](https://github.com/wild8highlander/navier-stokes-b)

</div>
