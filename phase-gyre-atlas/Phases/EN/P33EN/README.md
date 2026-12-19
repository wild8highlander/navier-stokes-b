# Plate VI · Projection Tomography, Regularized Null-Scan & Continuous Gyre Flow (`P33EN`)

**Module:** `B·BRIDGE` · **Atlas Target:** `Phases/EN/P33EN/`  
**RU twin:** [`Phases/RU/P33/README_ru.md`](../../RU/P33/README_ru.md)  
**Protocol:** `results/proj-lamb-delta.protocol.json`  
**Constants:**
- $b = \dfrac{1}{4\pi + 2\sqrt{3}} = 0.06238119412102824$
- $\theta_b = \arcsin b = 0.062421723636155446\;\text{rad} \approx 3.5765^\circ$
- First-order helicity probe stencil: $\theta_{\text{probe}} = 10^{-5}\;\text{rad}$

## Overview

Plate VI extends Plates I–V (`P28EN`–`P32EN`) to address open gate **`DB10`** / follow-up **`R14d`** and test the geometric origin of enstrophy shield collapse and the dynamical brake:

1. **Leray Projection Tomography ($\alpha$-interpolation):** $u_\alpha = \mathbb{P} B_\theta[u] + \alpha\,\mathbb{Q} B_\theta[u]$ for $\alpha \in \{0, 0.25, 0.5, 0.75, 1.0\}$.
2. **Smooth Norm-Preserving $\delta$-Regularization:** $\theta_{\text{eff}}(x) = \theta\,|\omega|/\sqrt{|\omega|^2 + \delta^2}$ across $\delta / \omega_{\text{rms}} \in \{0, 10^{-4}, 10^{-3}, 10^{-2}, 10^{-1}, 0.5, 1.0\}$, avoiding the $\omega = 0$ vortex-null singularity while preserving $|u(x)|^2$ to machine precision.
3. **Control Twins ($\delta = 10^{-2}\omega_{\text{rms}}$):** $B_\theta$ (around $\omega$) vs. `strain±` (intermediate principal eigenvector of $S_{ij}$), `rand±` (smooth divergence-free random axis with matched spectrum), and `tube±` ($|\omega| > 2\omega_{\text{rms}}$ mask).
4. **Full Loop $\theta \in [-\pi, \pi]$ & Continuous Gyre Flow:** Convergence of $(B_{\theta_b/N})^N$ ($N=1,2,4,8$) toward $\partial_\theta u = (\omega \times u)/|\omega|$.
5. **120-Step Dynamical Twin Evolution:** `sol±` ($\alpha=0$), `mid±` ($\alpha=0.5$), and `raw±` ($\alpha=1.0$) with shared forcing.

## Gate Summary (Sandbox `32³` Forced Isotropic DNS, `seed 424242`, `ν = 0.0035`, `Reλ ≈ 77.7`)

**Result:** **8 PASS · 2 FILED · 0 FAIL** (10/10 evaluated, runtime `33.22 s`)

| Gate | Description | Value | Status |
| :--- | :--- | :--- | :--- |
| `PL1` | Anchor `sol±` (`|F0| ~ 0` parity-symmetric forcing bound) | `3.054e-05` | PASS |
| `PL2` | Monotonicity of $|\Delta_{\mathrm{odd}} F|$ vs $\alpha$ ($R^2$) | `1.0` | PASS |
| `PL3` | **`R14d` closure:** Q-component share of Germano shift | `0.9987` (`24/24` snaps) | PASS |
| `PL4` | Exact pointwise energy conservation across all $\delta$ | `2.7e-16` | PASS |
| `PL5` | First-order helicity shield $H_1$ ($\theta_{\text{probe}} = 10^{-5}$) | `7.722e-12` | PASS |
| `PL6` | Vortex-null robustness at $\delta = 10^{-2}\omega_{\text{rms}}$ | `0.9999` | PASS |
| `PL7` | Retention at strong smoothing $\delta = 1.0\omega_{\text{rms}}$ | `0.6366` | FILED |
| `PL8` | Vortex tube selectivity ($|\omega|>2\omega_{\text{rms}}$, per unit vol.) | `1.478×` (`2.86%` vol.) | FILED |
| `PL9` | Coherence advantage $B_\theta$ vs smooth random axis | `19.456×` | PASS |
| `PL10` | 120-step twin drift (`sol±` vs `mid±` vs `raw±`) | `sol: -1.30% → -0.52%`, `mid: +3.83%`, `raw: +8.23%` | PASS |

> **Note on `PL5`:** Using the finite angle $\theta_b \approx 0.0624$ contaminates the central difference with $O(\theta_b^2) H_3 \approx 1.41\times 10^{-4}$. Probing at $\theta_{\text{probe}} = 10^{-5}$ cleanly isolates the exact first-order derivative $H_1 = 0$ down to `7.722e-12`.

## Directory Structure

```text
P33EN/
├── README.md
├── README_RU.md
├── code/
│   ├── protocolith_plate06_proj_delta.py      the engine (produces the protocol)
│   ├── visualpack_plate06_proj_delta.py       the study figure + the pack charts (EN)
│   └── animator_plate06_proj_delta.py         3 GIF animations + the 3-D renders
├── graphics/
│   ├── plate06_proj_delta_summary.png/.svg    the pinned study figure
│   ├── fig33_proj_lamb_delta.png/.svg         the RU-parity figure (EN labels)
│   ├── pack-proj-delta_enA/B.{png,svg}        the at-a-glance chart + the gate ledger
│   ├── animations/                            proj-tomography · delta-scan · twins-evolution (_en.gif)
│   └── renders/                               render-proj-geometry · render-gyre-flow
└── results/
    ├── proj-lamb-delta.protocol.json
    └── SHA256SUMS.txt
```

The RU twin lives at [`Phases/RU/P33/`](../../RU/P33/README_ru.md): the same
pinned protocol byte-identical (`p33c_proj_lamb_delta.json`), the full RU
study text (`33_proj_lamb_delta_ru.md`), the RU-labelled figure/packs/animations,
and the formatted DOCX/PDF.

## The visual suite (all drawn from the pinned protocol only)

![the gate gauge sweeping PL1–PL10](graphics/animations/gates-gauge.gif)

*The gate ledger as it is scored, gate by gate: 8 PASS · 2 FILED.*

| artifact | what it shows |
|---|---|
| `animations/proj-tomography_en.gif` | the α-decomposition P + α·Q building the \|ΔF_odd\| line |
| `animations/delta-scan_en.gif` | the marker sweeping the δ-scan; the H₁ shield pinned at 7.7·10⁻¹² |
| `animations/twins-evolution_en.gif` | sol −0.5% · mid +3.8% · raw +8.2% diverging live |
| `renders/render-proj-geometry.png` | the Rodrigues rotation geometry: u∥ fixed, the whole response in u⊥ |
| `renders/render-gyre-flow.png` | (B_{θb/N})ᴺ converging to the continuous gyre flow |
| `pack-proj-delta_enA.png` | the plate at a glance (α · δ · twins · evolution) |
| `pack-proj-delta_enB.png` | the ten-gate ledger (8 PASS · 2 FILED · 0 FAIL) |

## Reproduction & Running on Pinned `48³` P4 DNS Snapshots

### 1. Run standalone sandbox benchmark (`32³`)
```bash
python3 code/protocolith_plate06_proj_delta.py --out-dir .
```

### 2. Run on pinned `48³` DNS snapshots from `navier-stokes-b`
The loader accepts `.npz`, `.npy` (shapes `(S, 3, N, N, N)` or `(S, N, N, N, 3)`), or a directory of sorted snapshot files:
```bash
python3 code/protocolith_plate06_proj_delta.py \
  --snapshots /path/to/p4_48cubed_snapshots.npz \
  --nu 0.0035 \
  --seed 424242 \
  --h1-probe 1e-5 \
  --evolve-steps 120 \
  --out-dir .
```
Optional: pass `--forcing /path/to/forcing.npy` to match the pinned steady forcing field during the 120-step twin evolution.

## SHA-256 Checksums

- `results/proj-lamb-delta.protocol.json` — `b6a269ea9c4561f8369333f2efab20c6890bd44e12e12c0a62af23e260954af5`
- `graphics/plate06_proj_delta_summary.png` — `dc0b49b832de179baf6a6d2b484e030a8f685288da1f56ec617f1dcc65df8d50`
- `graphics/plate06_proj_delta_summary.svg` — `703eb31d4669ea385600e1d51a2b2013b7626460a3f05751ed3d0a931b3a09d9`
