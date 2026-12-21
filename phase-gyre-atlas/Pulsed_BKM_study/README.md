<div align="center">

<img src="../brand/modules/pulsed-avatar.svg" alt="pulsed" width="112"/>
<img src="figures/bkm-pulse-sweep.gif" alt="The pulsed window: I_BKM(t) at Re = 500/1000/1600" width="72%"/>

# 🧲 Pulsed_BKM_study — Expanded BKM Study and 3D Lab

### **The Reynolds sweep `Re = 500/1000/1600` on Taylor–Green `32³`: the adaptive Bθ brake cuts the enstrophy peaks by `−13.2…−19.6 %` and keeps the BKM integral almost for free**

**12 DNS runs · t ∈ [0, 10] · explicit Beale–Kato–Majda diagnostics · interactive 3D lab with sliders**

[![Sweep](https://img.shields.io/badge/DNS_sweep-12_runs_·_32³-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-key-results-of-the-multi-parameter-sweep-32³-t--in--0-10)
[![Peak 500](https://img.shields.io/badge/Ω_peak_Re500-−19.6%25-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-key-results-of-the-multi-parameter-sweep-32³-t--in--0-10)
[![Peak 1600](https://img.shields.io/badge/Ω_peak_Re1600-−15.8%25-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-key-results-of-the-multi-parameter-sweep-32³-t--in--0-10)
[![BKM](https://img.shields.io/badge/I_BKM(10)_Re500-−2.0%25_free-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-key-results-of-the-multi-parameter-sweep-32³-t--in--0-10)
[![Lab](https://img.shields.io/badge/3D_lab-offline_·_no_CDN-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](lab_3d/index_EN.html)
[![Refs](https://img.shields.io/badge/anchors-ETH_·_vanRees_·_JHTDB-013243?style=for-the-badge&labelColor=0B0F1A)](#-verified-external-references-and-sources)
[![RU](https://img.shields.io/badge/RU_twin-README.ru.md-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](README.ru.md)

[⬆ Atlas](../README.md) · [🌀 Cyclone_3D_lab](../Cyclone_3D_lab/README.md) · [📚 Plates Ⅵ–Ⅶ](../Phases/README.md) · [🛰 Plate Ⅷ](../GYRE_Research/README.md) · [🎨 Brand decks](../brand/README.md)

</div>

---

> **TL;DR** — A self-contained research package: the archived protocols **`P33EN`/`P34EN`** (the `B·BRIDGE` module, the phase-gyre operator `B_θ[u]` at `b = 0.062381`, `θ_b = 3.5765°`) + explicit diagnostics of the **Beale–Kato–Majda (BKM) criterion** + a multi-parameter 3D Taylor–Green DNS run (`Re = 500, 1000, 1600`) + an **interactive 3D lab with a slider panel**. At `Re = 500` the adaptive brake reduces both the peaks and the integral `I_BKM(10)` simultaneously (`−19.6 %` / `−2.0 %`); at `Re = 1000–1600` the peaks drop by −13…−16 % while the accumulated integral costs only +1.8…+2.0 %.

| | |
|---|---|
| **Engine** | [`src/run_bkm_sweep.py`](src/README.md) — the multi-parameter sweep, 12 runs (`32³`, `t ∈ [0, 10]`) |
| **Archive engine** | [`src/protocolith_plate07_creative_atlas.py`](src/README.md) — the spectral solver and the `B_θ` operator (P34EN) |
| **Data** | [`data/bkm_multiparam_sweep.json`](data/README.md) (full trajectories) · [`data/bkm_taylor_green_timeseries.csv`](data/README.md) (`Ω`, `‖ω‖∞`, `C_BKM`, `I_BKM`) · [`data/v2_pulsed_summary.csv`](data/README.md) (sensor-deck source) · [`data/forecast_dataset.json`](data/README.md) (the forecast schema) |
| **Figures** | [`figures/`](figures/README.md) — `I_BKM` sweep comparisons, enstrophy/peaks, Ashurst+`Re_λ`, invariants `(Q,R)` + spectrum `E(k)` + the ledger-race GIF |
| **3D lab** | [`lab_3d/index.html`](lab_3d/README.md) — the live 32³ DNS in the browser on the shared WebGL2 engine, with the archive-backed forecast panel |
| **Video** | [`video/vortex_gyre_dns_3d.mp4`](video/README.md) — 1280×720, 20 fps, from the `\|ω\|` fields of a live run |
| **Anchors** | Lüthi 2005 (ETH) · van Rees 2011 · JHTDB · Kholmyansky 2001 |

**Contents**

- [The sensor deck and the ties](#-the-sensor-deck-and-the-ties)
- [Key results of the sweep](#-key-results-of-the-multi-parameter-sweep-32³-t--in--0-10)
- [Running the 3D lab](#-running-the-3d-lab)
- [The 3D video](#-the-3d-video-rendered-from-real-dns-data)
- [Reproduction](#️-reproducing-the-python-computations)
- [References](#-verified-external-references-and-sources)

---

## 🖥 The sensor deck and the ties

![Pulsed_BKM_study sensor deck](../brand/sensors/deck_bkm_en.png)

Every number on the deck comes from the pinned `data/v2_pulsed_summary.csv`; the full deck set — [`../brand/sensors/README.md`](../brand/sensors/README.md).

```mermaid
flowchart LR
    A["Cyclone_3D_lab<br/>the f-plane dipole<br/>9 runs"] --> B["Pulsed_BKM_study<br/>the Re = 500/1000/1600 sweep<br/>peaks −13…−20 %"]
    B --> C["P33EN/P34EN<br/>the brake's address and its reach"]
    C --> D["Plate Ⅷ · GYRE_Research<br/>the measured-data field test"]
    B -.->|"protocol archive"| C
    style B fill:#16324F,stroke:#7B2FF7,color:#fff
    style D fill:#8A4B08,stroke:#F7B733,color:#fff
```

The extended study builds on the `P33EN`/`P34EN` archive and hands the baton to the RU twins of the plates [`../Phases/RU/P33/README.ru.md`](../Phases/RU/P33/README.ru.md) and [`../Phases/RU/P34/README.ru.md`](../Phases/RU/P34/README.ru.md).

## 📊 Key results of the multi-parameter sweep (`32³`, $t \in [0, 10]$)

| Re | Mode | Kicks | $\Omega_{\text{peak}}$ ($\Delta$) | $\|\omega\|_\infty^{\text{peak}}$ ($\Delta$) | $I_{\text{BKM}}(10)$ ($\Delta$) | $\langle\lvert\hat\omega\cdot e_2\rvert\rangle$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 500 | `ctrl` (`g=0.0`) | 0 | 3.077 (0.0%) | 15.39 (0.0%) | 65.33 (0.0%) | 0.5323 |
| 500 | `bkm` (`g=0.5`) | 22 | 2.800 (−9.0%) | 14.86 (−3.5%) | 65.03 (−0.5%) | 0.5519 |
| 500 | 🟥 **`bkm` (`g=1.0`)** | 23 | **2.474 (−19.6%)** | **13.88 (−9.8%)** | **64.05 (−2.0%)** | 0.5485 |
| 1000 | `ctrl` (`g=0.0`) | 0 | 4.518 (0.0%) | 18.22 (0.0%) | 74.07 (0.0%) | 0.5131 |
| 1000 | 🟧 **`bkm` (`g=1.0`)** | 25 | **3.919 (−13.2%)** | **16.79 (−7.9%)** | 75.41 (+1.8%) | 0.5334 |
| 1600 | `ctrl` (`g=0.0`) | 0 | 6.237 (0.0%) | 19.15 (0.0%) | 78.76 (0.0%) | 0.5385 |
| 1600 | 🟧 **`bkm` (`g=1.0`)** | 25 | **5.254 (−15.8%)** | **18.10 (−5.5%)** | 80.29 (+2.0%) | 0.5305 |

> **The physics behind it.** At `Re = 500` the adaptive brake reduces both the peaks and the integral $I_{\text{BKM}}(10)$ — a free win. At `Re = 1000` and `1600` the enstrophy and peak-vorticity maxima drop sharply (−13.2…−15.8 % and −5.5…−7.9 %), but the broader post-peak shoulder slightly raises the accumulated integral (+1.8…+2.0 %): the brake reshapes the curve `I_BKM(t)` rather than simply clipping it.

![the BKM ledger race](figures/bkm-ledger-race.gif)

*The BKM ledger race: `I_BKM(t)` at Re 500 (control vs the adaptive brake) and at Re 1600 (control vs the BKM brake), drawn frame by frame from `data/bkm_taylor_green_timeseries.csv` — the same curves as the table above.*

## 🎮 Running the 3D lab

The file `lab_3d/index.html` is fully self-contained (works offline, with no external CDNs or bundlers). The full guide — [`lab_3d/README.md`](lab_3d/README.md).

1. **Quick way:** simply open `lab_3d/index.html` with a double click in your browser.
2. **Via a local server (recommended):**

```bash
python3 -m http.server 8000 --directory lab_3d
# Open http://localhost:8000
```

The laboratory was rebuilt on the **same WebGL2 engine** as the
cyclone–anticyclone one: the **archived Taylor–Green solver runs live in the
browser** (a faithful JavaScript port of `src/run_bkm_sweep.py` — RK4, 2/3
dealiasing, the `B_θ` rotation about the local vorticity axis), and its
vorticity field is rendered by the volume raymarcher with PBR isosurfaces.
Inside: the Reynolds number (500 / 1000 / 1600), the brake protocol (control,
BKM × 0.5, BKM × 1.0, enstrophy × 0.5), the visualisation layers, the camera,
the live metrics (`Ω`, `‖ω‖∞`, `I_BKM`, `C_BKM`, the alignment off `e₂`,
the number of `B_θ` kicks) and the **forecast panel**.

## 🔮 The forecast layer

`data/forecast_dataset.json` is the compact artefact that turns this archive
into a prediction. It carries every archived run (inputs, targets, the full
trajectory), the fitted scaling laws, the Q–R envelopes **with the protocol
they were measured with**, the applicability bounds and the train/test split.
Three engines read it:

```bash
python3 src/build_forecast_dataset.py   # rebuild the artefact
python3 src/backtest_forecast.py        # the backtest (MAE / RMSE)
node    src/backtest_forecast.js        # the same table, through the client code
node    src/verify_tg_lab.js            # the browser solver vs the 12 archived runs
```

| mode | what it predicts | the archive behind it |
|---|---|---|
| **surrogate** | the nearest-regime `Ω(t)` inside one protocol family, with the honest band of the two bracketing runs | the 12 Taylor–Green + 9 dipole archived runs |
| **scaling** | `Ω_peak ~ a·x^p` (Taylor–Green in `Re`, the dipole in `Ro`) | the fitted laws of the same artefact |
| **Q–R guard** | whether the live state stays inside the archived attractor | the Q–R envelopes, compared with the archive's own protocol and normalisation |

The backtest is explicit about what works and what does not: inside a protocol
family the surrogate reproduces a held-out run to 2–7 % (and 30–46 % at the
edges of the corridor, where it clamps), the scaling law transfers across
protocols with a 7.5 % mean error on the peak, the local drift beats
persistence at every horizon of the online window, and the Q–R guard raises
**0 false alarms** on the twelve archived reference states.

## 📺 The 3D video rendered from real DNS data

The file [`video/vortex_gyre_dns_3d.mp4`](video/vortex_gyre_dns_3d.mp4) (`1280×720`, 20 fps, H.264) was rendered directly from the saved 3D fields `|ω(x,y,z,t)|` of a live Taylor–Green `32³` run at `Re = 1600` — control on the left vs the pulsed `B_θ` brake on the right. Copy in the [atlas media library](../media/vortex_gyre_dns_3d.mp4). The plot of the invariants $(Q, R)$ and the energy spectrum $E(k)$ — [`figures/fig4_v2_qr_and_spectrum.png`](figures/README.md).

![The pulsed window: `I_BKM(t)` at Re = 500/1000/1600](figures/bkm-pulse-sweep.gif)

*The growth of the BKM integral `I_BKM(t)` for `ctrl` / `const_bkm` / `pulsed_bkm` at three Reynolds numbers — data of `data/bkm_taylor_green_timeseries.csv`; the pulsed brake keeps the integral below the control at almost no energy cost.*

## ⚙️ Reproducing the Python computations

```bash
pip install -r requirements.txt
python3 src/run_bkm_sweep.py        # the multi-parameter sweep, 12 runs
python3 src/generate_figures.py     # the plots into figures/
python3 src/render_v2_video_and_fig.py   # the video + the (Q,R)/E(k) v2 outputs
```

<details>
<summary><b>🗂 The full package structure</b></summary>

```text
Pulsed_BKM_study/
├── README.md / README.ru.md               🇬🇧/🇷🇺 documentation
├── requirements.txt                       Python dependencies
├── .gitignore                             Git exclusions
├── lab_3d/index.html                      the standalone 3D lab: live DNS + forecast (no build step, no CDN)
├── reports/bkm-phase-gyre-report.html     the compact static report (+ _EN)
├── figures/                               4 PNG + two GIFs
├── data/                                  9 files: sweep, time series, (Q,R)/E(k), anchors, the forecast dataset
├── src/                                   solver, sweep, figures, the P34EN archive engine, the forecast layer
└── video/vortex_gyre_dns_3d.mp4           the video from the 3D vorticity fields
```

| 🧩 section | 📖 README | contents |
|---|---|---|
| [`src/`](src/README.md) | [→](src/README.md) | `protocolith_plate07_creative_atlas.py` (solver + `B_θ`) · `run_bkm_sweep.py` (12 runs) · `run_bkm_empirical_study.py` · `run_v2_pulsed_qr_spectrum.py` · `render_v2_video_and_fig.py` · `generate_figures.py` · `build_forecast_dataset.py` · `backtest_forecast.py/.js` · `verify_tg_lab.js` |
| [`data/`](data/README.md) | [→](data/README.md) | `bkm_multiparam_sweep.json/.csv` · `bkm_taylor_green_timeseries.csv` · `bkm_unified_results.json` · `bkm_re_scaling_unified.csv` · `v2_pulsed_qr_spectrum.json` · `v2_pulsed_summary.csv` · `forecast_dataset.json` · `forecast_backtest.json` |
| [`figures/`](figures/README.md) | [→](figures/README.md) | the `I_BKM` sweep · enstrophy/peaks · Ashurst+`Re_λ` · `(Q,R)`+`E(k)` · the pulsed-sweep and ledger-race GIFs |
| [`lab_3d/`](lab_3d/README.md) | [→](lab_3d/README.md) | the interactive lab: the live Taylor–Green DNS + the forecast panel |
| [`reports/`](reports/README.md) | [→](reports/README.md) | static reports EN/RU |
| [`video/`](video/README.md) | [→](video/README.md) | the 3D video from the `\|ω\|` fields |

</details>

## 📚 Verified external references and sources

| source | what it provides |
|---|---|
| Lüthi, Tsinober & Kinzelbach (2005), ETH Zurich | 3D-PTV experiment, $Re_\lambda \approx 50$ — alignment in a real flow |
| van Rees et al. (2011) | the reference Taylor–Green DNS at $Re = 1600$: $\varepsilon_{\max} = 0.0124 \pm 0.0001$ at $t^* \approx 9$ |
| JHTDB `isotropic1024coarse` | $Re_\lambda \approx 433$, $\nu = 1.85 \times 10^{-4}$, $\eta_K \approx 0.00287$ |
| Kholmyansky, Tsinober & Yorish (2001) | full-scale atmospheric measurements, $Re_\lambda \sim 10^4$ |

---

<div align="center">

**The atlas arc:** [Cyclone_3D_lab](../Cyclone_3D_lab/README.md) → [Pulsed_BKM_study · you are here] → [Plates Ⅵ–Ⅶ](../Phases/README.md) → [Plate Ⅷ — real field data](../GYRE_Research/README.md)

[⬆ Root README](../README.md) · [🇬🇧 EN](README.md) · [🇷🇺 RU](README.ru.md)

</div>
