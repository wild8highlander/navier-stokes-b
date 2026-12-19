# 📜 MANIFEST — the carry-over ledger of P35 · THE REAL GYRE

### Every input accounted for. Nothing invented, nothing silently edited, no synthetic field.

**The package** — the field expedition: four real-data tracks (A · A2 · B · C)
+ the bridge (D) + the predictive lab (E) + the pinned protocol + the bilingual
3-D lab. Built on top of the
[Phase-Gyre Atlas](https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_b_bridge/phase-gyre-atlas)
(plates Ⅰ–Ⅶ, studies №28–№34).

## 1 · What this package is

The continuation plate of the Phase-Gyre Atlas: the same operator family
(`b = 1/(4π+2√3)`, the BKM-family indicators `I_BKM` / `C_BKM` of P34EN), the same
gate discipline — applied to **measured atmosphere**: NOAA best tracks, NDBC buoy
instruments, NCEP/NCAR reanalysis. No scientific line of the archive is recomputed;
the archive's pinned protocols ride along byte-identically in `data/archive_anchor/`.

## 2 · Directory map

```text
phase-gyre-atlas-real-gyre/
├── README.md / README_RU.md          front pages (EN / RU twins)
├── DATA_SOURCES.md                    every dataset, URL, licence (EN+RU)
├── MANIFEST.md                        this ledger
├── LICENSE.md                         licence note
├── Makefile                           fetch / run / figures / protocol / lab / zip
├── requirements.txt · .gitignore
├── docs/
│   ├── METHODOLOGY_EN.md / METHODOLOGY_RU.md   the pinned formula sheets
│   ├── PREDICTABILITY_EN.md / PREDICTABILITY_RU.md   the predictive formula sheet (EN canonical)
│   ├── EN/P35EN/README.md             the study (EN)
│   └── RU/P35/README_ru.md            the study (RU twin)
├── src/
│   ├── fetch_realdata.py              raw-data fetcher (NOAA, deterministic URLs)
│   ├── real_gyre.py                   the core library (all definitions)
│   ├── run_all.py                     tracks A · A2 · B · C · D
│   ├── predict_gyre.py                the predictive engine (v3 calibrated η, LOO audit)
│   ├── make_figures.py                7 figures × {en, ru}
│   └── build_protocol.py              p35x protocol + gates + SHA-256 ledger
├── data/
│   ├── storms_bkm_table.csv           298 storms × BKM indicators
│   ├── predictability_audit.json      the pinned v3 calibration + LOO ledger
│   ├── ledger_175y.csv / ledger_seasons.csv    HURDAT2 1851–2025
│   ├── buoy_encounters.csv            19 encounters, statuses + indicators
│   ├── buoy_series/*.csv              hourly instrument series, 10 encounters
│   ├── field_events.csv / field_peak_*.csv     6 SLP windows + peak ζ_g grids
│   ├── ledger_78y.csv                 938 months of asymmetry
│   ├── real_gyre_summary.json         all headline numbers
│   ├── archive_anchor/                pinned archive protocols (byte-identical)
│   └── raw_subset/                    flagship raw inputs (HURDAT2 + encounters)
├── results/
│   ├── real-gyre.protocol.json        the pinned protocol p35x
│   └── SHA256SUMS.txt                 integrity of everything shipped
├── graphics/                          7 figures × {en, ru} = 14 PNG + ledger GIF + 3 3-D renders
└── lab_3d/
    ├── index.html                     the bilingual offline 3-D lab (real data)
    ├── predictor_EN.html              the predictive lab (EN, canonical)
    └── predictor.html                 the predictive lab (RU twin)
```

## 3 · Provenance table

| object | origin | status |
|---|---|---|
| constants `b`, `θ_b` | Phase-Gyre Atlas (№28) | ✅ carried, unchanged |
| `I_BKM`, `C_BKM` conventions | P34EN `compute_bkm_metrics` | ✅ carried, mirrored to real units |
| gate discipline (pre-registration, honesty furniture) | atlas plates Ⅰ–Ⅴ | ✅ carried |
| `data/archive_anchor/*.json` | P33EN / P34EN / v2-pulsed / cyclone lab | ✅ byte-identical copies |
| cyclone-lab DNS numbers quoted in Track D | archive `dns_summary.json` | ✅ quoted verbatim |
| published anchors (Hakim 2002, WMO, PNAS) | archive `empirical_anchors` | ✅ quoted verbatim with citation |
| all Track A/A2/B/C numbers | this package's pipelines on NOAA data | ✨ new, computed |
| v3 η-calibration coefficients | OLS on this package's pinned 298-storm table (`storms_bkm_table.csv`), validated by leave-one-out | ✨ new, deterministic, re-derived at every run |
| v2 3-bin η baseline | first release of the predictive module | ✅ kept as the disclosed baseline |
| figures, lab, protocol | this package | ✨ new |
| RU/EN twins | this package | ✨ new, one layout |

## 4 · Honesty furniture (carried in full)

* the pre-registered gate bands (frozen in `src/build_protocol.py` before the run);
* the explicit "what is and is not claimed" block (README §Honesty, study §9);
* the kept-and-printed anomalies: quiet-control crest > storm crest, κ < 1,
  the waves-only IDA×42084 encounter, the 6-hourly phase resolution;
* the resolution-limited statement of the storm phase clock;
* the PDI convention note (kt³·h, not m³s⁻³).

**No threshold was moved after seeing a result.**

## 5 · Integrity

| item | how pinned |
|---|---|
| every raw input consumed | SHA-256 in `results/real-gyre.protocol.json` → `data_integrity` |
| every file shipped | SHA-256 in `results/SHA256SUMS.txt` |
| archive anchors | byte-identical copies (compare with the upstream zips) |
| processed tables | re-generated deterministically by `src/run_all.py` from the pinned raws |

## 6 · The package in numbers

| quantity | value |
|---|---|
| storms in the atlas (Track A) | 323 |
| the 175-season ledger (Track A2) | 1 689 storms, 1851–2025 |
| buoy encounters (Track B) | 10 |
| the field SLP ledger (Track C) | 938 months, 1948–2025 |
| gates | `p35x` — 10/10 PASS, 100 % measured data |
| predictive lab (Track E, v3 LOO) | median APE 18.3 % · mean 26.1 % · within ×2 97.0 % · R²(log₁₀ I) 0.938 (v2 bins baseline: 22.2 % / 34.2 % / 92.6 % / 0.907) |
