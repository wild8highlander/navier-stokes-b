# Phase Gyre Atlas — Expanded BKM Study and 3D Lab (`P33EN–P34EN`)

A self-contained repository for publication on GitHub. It combines the archived protocols **`P33EN`** and **`P34EN`** (the `B·BRIDGE` module, the phase-gyre operator $B_\theta[u]$ at $b = \frac{1}{4\pi + 2\sqrt{3}} = 0.062381$, $\theta_b = \arcsin b = 3.5765^\circ$) with explicit diagnostics of the **Beale–Kato–Majda (BKM) criterion**, a multi-parameter 3D Taylor–Green DNS run ($Re = 500, 1000, 1600$) and an **interactive 3D lab with a slider panel**.

## 🖥 The sensor deck and the ties

![Pulsed_BKM_study sensor deck](../brand/sensors/deck_bkm_en.png)

Every number on the deck comes from the pinned `data/v2_pulsed_summary.csv`; the full deck set lives in [`../brand/sensors/`](../brand/sensors/).
The extended study builds on the `P33EN/P34EN` archive and hands the baton to the RU twins of the plates
[`../Phases/RU/P33/README_ru.md`](../Phases/RU/P33/README_ru.md) and [`../Phases/RU/P34/README_ru.md`](../Phases/RU/P34/README_ru.md).

## Repository structure

```text
phase-gyre-atlas-expanded-3d-lab/
├── README.md                              # Documentation and GitHub instructions
├── requirements.txt                       # Python dependencies
├── .gitignore                             # Git exclusions
├── lab_3d/
│   └── index.html                         # Standalone 3D lab (no build step, no CDN)
├── reports/
│   └── bkm-phase-gyre-report.html         # Compact static report (Luminous)
├── figures/
│   ├── fig1_bkm_sweep_comparison.png      # BKM integral I_BKM(t) at Re = 500, 1000, 1600
│   ├── fig2_enstrophy_and_peak_reduction.png # Enstrophy Ω(t) and peak reduction
│   └── fig3_ashurst_alignment_and_re_scaling.png # Ashurst alignment and Re_λ scaling
├── data/
│   ├── bkm_multiparam_sweep.json          # Full trajectories of 12 DNS runs (32³)
│   ├── bkm_multiparam_sweep.csv           # Sweep summary table
│   ├── bkm_unified_results.json           # Unified P33EN/P34EN registry + references
│   ├── bkm_taylor_green_timeseries.csv    # Time series of Ω, ‖ω‖∞, C_BKM, I_BKM
│   └── bkm_re_scaling_unified.csv         # Scaling in Re_λ
├── src/
│   ├── protocolith_plate07_creative_atlas.py # Spectral solver and the B_θ operator
│   ├── run_bkm_empirical_study.py         # Base BKM unification and Re=1600
│   ├── run_bkm_sweep.py                   # Multi-parameter sweep (12 runs)
│   └── generate_figures.py                # Figure generator
└── archive_original/                      # Original README and P33EN/P34EN JSON protocols
```

## Key results of the multi-parameter sweep (`32³`, $t \in [0, 10]$)

| Re | Mode | Kicks | $\Omega_{\text{peak}}$ ($\Delta$) | $\|\omega\|_\infty^{\text{peak}}$ ($\Delta$) | $I_{\text{BKM}}(10)$ ($\Delta$) | $\langle|\hat\omega\cdot e_2|\rangle$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 500 | `ctrl` (`g=0.0`) | 0 | 3.077 (0.0%) | 15.39 (0.0%) | 65.33 (0.0%) | 0.5323 |
| 500 | `bkm` (`g=0.5`) | 22 | 2.800 (−9.0%) | 14.86 (−3.5%) | 65.03 (−0.5%) | 0.5519 |
| 500 | **`bkm` (`g=1.0`)** | 23 | **2.474 (−19.6%)** | **13.88 (−9.8%)** | **64.05 (−2.0%)** | 0.5485 |
| 1000 | `ctrl` (`g=0.0`) | 0 | 4.518 (0.0%) | 18.22 (0.0%) | 74.07 (0.0%) | 0.5131 |
| 1000 | `bkm` (`g=1.0`) | 25 | 3.919 (−13.2%) | 16.79 (−7.9%) | 75.41 (+1.8%) | 0.5334 |
| 1600 | `ctrl` (`g=0.0`) | 0 | 6.237 (0.0%) | 19.15 (0.0%) | 78.76 (0.0%) | 0.5385 |
| 1600 | **`bkm` (`g=1.0`)** | 25 | **5.254 (−15.8%)** | **18.10 (−5.5%)** | 80.29 (+2.0%) | 0.5305 |

At **Re = 500** the adaptive brake reduces both the peaks and the integral $I_{\text{BKM}}(10)$ simultaneously. At **Re = 1000** and **1600** the enstrophy and peak-vorticity maxima drop sharply (−13.2%..−15.8% and −5.5%..−7.9%), but the broader post-peak shoulder slightly raises the accumulated integral (+1.8%..+2.0%).

## Running the 3D lab

The file `lab_3d/index.html` is fully self-contained (works offline, with no external CDNs or bundlers):
1. **Quick way:** simply open `lab_3d/index.html` with a double click in your browser.
2. **Via a local server (recommended):**
   ```bash
   python3 -m http.server 8000 --directory lab_3d
   # Open http://localhost:8000
   ```

Inside, sliders are available for `Re` (500 / 1000 / 1600), the brake coefficient `g`, the deviation angle from the $e_2$ axis, the alarm threshold $C_{\text{BKM}}$, the time scrubber $t^*$, speed, visualization layers (vortex tubes, particles, the $e_2$ axis, comparison with `ctrl`) and camera presets.

## Reproducing the Python computations

```bash
pip install -r requirements.txt
python3 src/run_bkm_sweep.py
python3 src/generate_figures.py
```

## Publishing to your own GitHub repository

```bash
git init
git add .
git commit -m "Add expanded BKM study (Re=500..1600) and interactive 3D lab"
git branch -M main
git remote add origin https://github.com/<USERNAME>/<REPO>.git
git push -u origin main
```

## Verified external references and sources

- Lüthi, B., Tsinober, A., & Kinzelbach, W. (2005) — 3D-PTV experiment (ETH Zurich, $Re_\lambda \approx 50$).
- van Rees et al. (2011) — reference Taylor–Green DNS at $Re = 1600$ ($\varepsilon_{\max} = 0.0124 \pm 0.0001$ at $t^* \approx 9$).
- JHTDB `isotropic1024coarse` — $Re_\lambda \approx 433$, $\nu = 1.85 \times 10^{-4}$, $\eta_K \approx 0.00287$.
- Kholmyansky, M., Tsinober, A., & Yorish, S. (2001) — full-scale atmospheric measurements ($Re_\lambda \sim 10^4$).

## v2 update: pulsed Bθ brake, invariants (Q, R), spectrum E(k) and 3D video

In `data/v2_pulsed_qr_spectrum.json` and `data/v2_pulsed_summary.csv` the time-window hypothesis was tested (the pulsed brake is switched on only during peak vortex stretching):
- **Re = 500** (`t ∈ [4.8, 7.6]`, 8 kicks): `Ω_peak` **−6.80%**, `‖ω‖∞` **+0.63%**, `I_BKM` **+2.16%**, `R_ε = 0.998` (vs `const_bkm`: −19.60%, −9.78%, −1.95%, `R_ε = 1.103`).
- **Re = 1000** (`t ∈ [4.4, 7.2]`, 9 kicks): `Ω_peak` **−4.32%**, `‖ω‖∞` **+0.75%**, `I_BKM` **+3.96%**, `R_ε = 1.010`.
- **Re = 1600** (`t ∈ [4.2, 7.0]`, 9 kicks): `Ω_peak` **−3.79%**, `‖ω‖∞` **+0.14%**, `I_BKM` **+6.11%**, `R_ε = 1.033` (vs `const_bkm`: −15.77%, −5.47%, +1.95%, `R_ε = 1.325`).

**Conclusion:** the pulsed mode keeps the dissipation balance close to the exact NSE (`R_ε ≈ 1.00–1.03`) but is **inferior** to the constant brake: early kicks before the vortex tubes form are necessary for peak reduction, while late kicks within a narrow window merely redistribute the vorticity (at `Re = 1600, t = 8.0`: `Q_p99` grows from `4.35` to `5.30`).

## 3D video rendered from real DNS data

The file `video/vortex_gyre_dns_3d.mp4` (`1280×720`, 20 fps, H.264) was rendered directly from the saved 3D fields $|\omega(x,y,z,t)|$ of a live Taylor–Green `32³` run at `Re = 1600` (control on the left vs the pulsed $B_\theta$ brake on the right). The plot of the invariants $(Q, R)$ and the energy spectrum $E(k)$ is in `figures/fig4_v2_qr_and_spectrum.png`.
