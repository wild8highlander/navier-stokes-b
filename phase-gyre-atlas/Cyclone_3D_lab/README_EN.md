# Atmospheric Flow Atlas: 3D DNS of Cyclones and Anticyclones with the BKM Phase Gyroscope

A research package for 3D direct numerical simulation (DNS) of a rotating atmospheric dipole — **cyclone (`ζ > 0`) — anticyclone (`ζ < 0`)** — on an `f`-plane (Northern Hemisphere), with tests of the constant (`const_bkm`) and pulsed (`pulsed_bkm`) phase-gyroscope brake (deflection of vortex filaments away from the intermediate strain axis `e₂` and local suppression of vortex stretching).

## Key results (grid `32³`, 2/3 dealiasing, RK2 Heun)

| Regime (`Ro`, `f*`, `Re`) | Control | `Ω_peak` (Δ%) | `‖ω‖∞^peak` (Δ%) | `I_BKM` (Δ%) | Asymmetry `ζ+/|ζ−|` | Cost `R_ε` |
|---|---|---:|---:|---:|---:|---:|
| Synoptic (`0.25`, `4.00`, `800`) | `ctrl` | 3.092 (0%) | 20.272 (0%) | 65.341 (0%) | 1.833 | 1.00× |
| Synoptic (`0.25`, `4.00`, `800`) | `const_bkm` | 1.832 (−40.7%) | 12.864 (−36.5%) | 30.695 (−53.0%) | 1.509 | 11.57× |
| Synoptic (`0.25`, `4.00`, `800`) | `pulsed_bkm` | 2.035 (−34.2%) | 15.757 (−22.3%) | 45.577 (−30.3%) | 1.849 | 8.25× |
| Extratropical (`0.60`, `1.67`, `1000`) | `ctrl` | 7.926 (0%) | 29.525 (0%) | 79.323 (0%) | 1.521 | 1.00× |
| Extratropical (`0.60`, `1.67`, `1000`) | `const_bkm` | 1.832 (−76.9%) | 12.864 (−56.4%) | 34.792 (−56.1%) | 1.509 | 10.83× |
| Extratropical (`0.60`, `1.67`, `1000`) | `pulsed_bkm` | 2.696 (−66.0%) | 18.581 (−37.1%) | 52.985 (−33.2%) | 1.821 | 7.45× |
| Tropical core (`1.50`, `0.67`, `1400`) | `ctrl` | 12.694 (0%) | 34.546 (0%) | 86.252 (0%) | 1.547 | 1.00× |
| Tropical core (`1.50`, `0.67`, `1400`) | `const_bkm` | 1.832 (−85.6%) | 12.864 (−62.8%) | 35.154 (−59.2%) | 1.509 | 12.52× |
| Tropical core (`1.50`, `0.67`, `1400`) | `pulsed_bkm` | 3.956 (−68.8%) | 22.837 (−33.9%) | 53.060 (−38.5%) | 1.536 | 8.57× |

**Honest limitations:**
1. `const_bkm` suppresses `I_BKM` by 53–59%, but instantly quenches the core with `t* = 0` at the price of enormous cumulative dissipation (`R_ε = 10.8–12.5×`).
2. `pulsed_bkm` (window `t* ∈ [0.75, 2.15]`) saves ~30% of the energy expenditure (`R_ε = 7.5–8.6×`) while reducing `I_BKM` by 30–38%; however, at `Ro = 0.25` and `0.60` it slightly increases the peak cyclone-to-anticyclone asymmetry (`1.85` and `1.82`), because the cyclone manages to intensify before the gate switches on.
3. Reference empirical scales (Coriolis parameters, vortex asymmetry, wind speeds) are taken from published studies; the 3D fields are obtained by numerical simulation on a dimensionless periodic cube `[0, 2π]³`.

## 🖥 The sensor deck and the place in the program

This laboratory's gauges ([full deck](../brand/sensors/deck_cyclone_en.png)) and its ties to the atlas arc:

![Cyclone_3D_lab sensor deck](../brand/sensors/deck_cyclone_en.png)

```mermaid
flowchart LR
    A["Cyclone_3D_lab<br/>cyclone–anticyclone, f-plane<br/>I_BKM −53…−59 % (const) · −30…−38 % (pulsed)"] --> B["Pulsed_BKM_study<br/>the Re = 500/1000/1600 sweep"]
    B --> C["Plates Ⅵ–Ⅶ<br/>the brake's address (№33) and its reach (№34)"]
    C --> D["Plate Ⅷ<br/>the 100 % measured-data field test"]
    D --> A
```

## Repository structure

- `src/simulate_dns.py` — 3D pseudospectral Navier–Stokes solver with the Coriolis force and the phase gyroscope.
- `src/make_figures.py` — generation of 4 plots (`figures/*.png`).
- `src/render_video.py` — rendering of the 3D video (`cyclone_anticyclone_dns_3d.mp4`, 1280×720, 20 fps) directly from the 3D vorticity fields.
- `src/build_lab_3d.py` — generator of the self-contained offline laboratory `lab_3d/index.html` (no CDN, no build step).
- `data/` — `dns_metrics.csv`, `dns_summary.json`, `snapshots_ro06.npz`.
- `reports/cyclone_report.html` — static report (mobile-first, no JS).
- `lab_3d/index.html` — interactive 3D laboratory.
- `cyclone_anticyclone_dns_3d.mp4` — ready-made comparison video of `ctrl` vs `const_bkm`.

## Reproduction

```bash
pip install -r requirements.txt
python3 src/simulate_dns.py
python3 src/make_figures.py
python3 src/render_video.py
python3 src/build_lab_3d.py
```

## 🎬 Animation: the BKM brake race

![the BKM brake race across three regimes](figures/bkm-brake-race.gif)

The final ledger of `I_BKM` — the time integral of the vorticity supremum
(the BKM criterion) — for three regimes and three controls: the bars grow to
the values of `data/dns_metrics.csv`, the labels are the shift against the
control. The constant brake cuts the integral deepest; the pulsed one lands
in the same class of effect at a lower dissipation cost `R_ε`.
