# METHODOLOGY (EN) · P35 · THE REAL GYRE — the formula sheet

**Pinned constants (upstream, unchanged):**
`b = 1/(4π + 2√3) = 0.06238119412102824`,
`θ_b = arcsin b = 0.062421723636155446 rad = 3.5765013142837216°`.

**Unit conventions:** wind `V` in m/s unless stated "kt"; distance `r`, `RMW` in
metres internally (input nm × 1852); time in hours for integrals; pressure in hPa
for display, Pa for vorticity. ζ magnitudes are sign-free; the cyclonic handedness
comes from the hemisphere.

## 1 · Data layers

| layer | file | what it is | licence |
|---|---|---|---|
| IBTrACS v04r01 | `ibtracs.last3years.list.v04r01.csv` | best-track fixes (6-hourly): position, V, p, RMW | NOAA, public domain |
| HURDAT2 | `hurdat2-1851-2025-092326.txt` | Atlantic best tracks 1851–2025, 6-hourly | NOAA, public domain |
| NDBC stdmet | `<station>h<year>.txt.gz`, `<station>_realtime2.txt` | buoy instrument records: WSPD, GST, PRES, PTDY | NOAA, public domain |
| NCEP/NCAR R1 | `slp.<year>.nc`, `slp.mon.mean.nc` | SLP analyses 4×daily / monthly means 1948–2026 | NOAA, public domain |

## 2 · Track A — storm atlas (IBTrACS)

For every best-track fix with `V > 0` and `RMW > 0`:

```
ζ_max(t) = 2·V(t) / RMW(t)                       # Rankine solid-body angular velocity, s⁻¹
I_BKM(storm) = Σ_k ζ_max,k · Δt_k                # trapezoid over fixes, s⁻¹·h
C_BKM(storm) = max ζ_max / rms(ζ_max)            # crest factor over the storm's fixes
Δφ(storm)    = t(P_min) − t(V_max)               # within the storm's own fixes, h
```

* Justification of `ζ_max = 2V/RMW`: inside the RMW a TC core is close to solid
  body (Rankine/vortex model standard practice); `2V/RMW` is then the core angular
  velocity. It is an *estimate of the core spin*, not a measured vorticity maximum.
* Rapid-intensification (RI) episode: `ΔV ≥ 30 kt per 24 h` (operational NHC
  definition). The RI gate statistic compares the mean |dζ/dt| inside RI steps
  with the mean outside, per storm, median over storms.
* Hemisphere: from the fix latitude at the wind peak; ratio statistics use
  `|ζ_mean|` of each hemisphere.

## 3 · Track A2 — 175-year ledger (HURDAT2)

```
I_W(storm) = ∫ V dt                              # kt·h, fixes with status TS/HU
PDI(season) = Σ_storms ∫ V³ dt                   # kt³·h (Emanuel PDI analog)
```

Only tropical/subtropical-status fixes (`TS`, `HU`) count; storms with < 4 valid
fixes are dropped. The kt³·h convention (not m³s⁻³) is stated everywhere.

## 4 · Track B — buoy encounters (NDBC × IBTrACS geometry)

For each encounter (storm × buoy, window `±72 h` around the closest fix):

```
r(t)       = haversine(buoy, storm centre)       # from IBTrACS fixes, nearest in time
ω_proxy(t) = V_buoy(t) / r(t)                    # s⁻¹, angular velocity of the flow about the centre
I_BKM(buoy) = ∫ ω_proxy dt                       # gaps linearly interpolated, s⁻¹·h
C_BKM(buoy) = max(GST/WSPD)                      # instrument gust crest factor
κ = ρ·V²/r ÷ (Δp/r)                              # cyclostrophic imbalance at peak wind
    (Δp = P_buoy − P_center, ρ = 1.15 kg/m³)
```

* Missing-value protocol: NDBC sentinels (WSPD 99.0, PRES 9999.0, GST 99.0) are
  dropped; an hour is valid only with a live reading; `I_BKM` integrates the
  linearly gap-filled ω_proxy (left/right zero outside coverage).
* Quiet control: the same crest statistic over days `7–14` before/after the
  encounter, same station, same instrument.
* Status vocabulary: `ok` (usable), `wind_missing` (station alive, wind down —
  IDA×42084), `no_met_archive` (no stdmet file for that station/year).

## 5 · Track C — the gyre field (NCEP/NCAR R1 SLP)

```
ζ_g = (1/(ρ f)) ∇²p                              # geostrophic relative vorticity, s⁻¹
∇²p = spherical Laplacian on the 2.5° grid:
      (∂²p/∂φ² − tanφ·∂p/∂φ + (1/cos²φ)·∂²p/∂λ²) / R⊕²
f   = 2Ω⊕ sinφ,  Ω⊕ = 7.292115e-5 s⁻¹,  R⊕ = 6.371e6 m,  ρ = 1.15 kg/m³
A(window)  = mean(ζ|ζ>0) / |mean(ζ|ζ<0)|         # cyclone-vs-anticyclone asymmetry
I_BKM(field) = Σ_t max(|ζ_g max|, |ζ_g min|)·Δt  # over the window, s⁻¹·h
```

* Boxes: GULF `16–31°N, 97–79°W`; NATL (MDR) `5–35°N, 85–30°W`.
* The 2.5° field resolves synoptic gyres, not TC cores — that is exactly why the
  storm-core measurement lives in Track B. The two tracks measure different layers
  of the same cascade.
* Monthly ledger: same boxes, 938 months (1948–2026), annual means reported.

## 6 · Track D — the bridge

The archive's pinned protocols are carried byte-identically in
`data/archive_anchor/` and quoted verbatim in the bridge table. No archive number
is recomputed. The bridge claims **ordering**, not equality: DNS bracket
[1.52, 1.83] + theory anchor 2.18 vs real storm windows 1.74–1.89 and the 78-year
baseline 1.51.

## 7 · The gates (pre-registered)

The ten gate bands (RG1–RG10) were written into `src/build_protocol.py` and into
this document **before** `run_all.py` was executed. Bands were not tuned after
results were seen. Verdict vocabulary: `pass` / `fail` (nothing was "filed" this
expedition; the vocabulary is kept from the atlas for continuity).

## 8 · Reproducibility contract

1. `src/fetch_realdata.py` — deterministic URL list, UA-tagged, saves every raw
   file verbatim; re-running refreshes data and is safe.
2. Every raw input consumed is SHA-256 pinned in `results/real-gyre.protocol.json`
   (`data_integrity`).
3. The flagship raw input (HURDAT2) ships in `data/raw_subset/` so Track A2 runs
   offline; the SHA-256 there must match `data_integrity`.
4. All randomness: none. All arithmetic: numpy float64. `I_BKM` uses
   `np.trapezoid`. No threshold depends on the data.
