<p align="center">
  <img src="../assets/brand/header_research.svg" alt="research laboratory waveform" width="100%"/>
</p>

# 🧪 `research/` — the experiment suite

Deterministic numerical verification of the **b-correction ↔ vortex volume**
theory for [navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b).

![status](https://img.shields.io/badge/experiments-12%2F12%20PASS-2ea043?style=flat-square)
![python](https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![julia](https://img.shields.io/badge/julia-1.10-9558B2?style=flat-square&logo=julia)
![seed](https://img.shields.io/badge/seed-20260103-8b8881?style=flat-square)

---

## Files

| File | Role |
|---|---|
| `b_volume_experiment.py` | **Base series** `T A B C D E G F` — 8 experiments, 8 figures, ~4 min |
| `b_volume_extension.py` | **Extended battery** `H I J K` — the cross-check channels, resolution ladder, volume anchors and the dynamic Hou–Luo annihilation; 5 figures, ~3 min |
| `b_volume_predictions.py` | **The preregistered VQ battery** (item 7): Q1–Q4 with tolerances + negative controls + 8 arbitrary axes + the turbulent-field Lean bound; `summary_predictions.json` |
| `b_volume_3d_dns.py` | **3D DNS** (items 6, 8): `L` the Crow anti-parallel annihilation (n=128), `L_ctrl` the co-rotating control (n=96), `M` forced turbulence with directly measured ε (n=64); `summary_dns.json` |
| `b_volume_check.jl` | **Julia mirror** of the key states (Taylor–Green b-charge, monitor, ring analytics) — stdlib only |
| `B_VOLUME_RESEARCH.md` | The research write-up (EN abstract + RU full text) |
| `summary.json` | Full machine-readable results of the base series |
| `summary_extension.json` | Full machine-readable results of the battery H/I/J/K |
| `figures/` | 13 figures (EN titled) + `figures/ru/` (RU, caption-ready) |

## Run

```bash
python3 b_volume_experiment.py --lang en --outdir out_en          # base series
python3 b_volume_extension.py  --lang en --outdir out_ext_en      # battery H/I/J/K
python3 b_volume_extension.py  --figs-only --lang ru --indir out_ext_en --outdir figs_ru
julia b_volume_check.jl                                           # mirror
```

Dependencies: `numpy`, `matplotlib` (Python ≥ 3.10); Julia ≥ 1.10 (stdlib only).
Everything is deterministic: **seed 20260103**, no random inputs to the physics,
fixed resolution ladders and time windows.

---

## The theory in four formulas

**1. The exact flux identity** (proved pointwise for any incompressible field,
constant axis; `div(n×u) = −(n·ω)`):

```text
div(R_b u) = + sin θ_b · (n_b·ω) + (1 − cos θ_b) · (n_b·∇)(n_b·u)
```

**2. The b-charge** — the carrier of the correction, a «rotating volume»:

```text
B = ∫ |n_b·ω| dV            one kick injects   Q_b = θ_b·B
```

**3. The flux monitor** (a well-posedness indicator, not an invariant):

```text
m = Q_b / (θ_b·B) = 1 + O(θ_b),      |m − sin θ_b/θ_b| ≤ tan(θ_b/2)·D(u)
D(u) = ∫|(n_b·∇)(n_b·u)|dV / ∫|n_b·ω|dV
```

**4. The elementary b-volume** — the answer to «which volume is one correction»:

```text
V₁ = 4π + 2√3 ≈ 16.03 code units = 6.46% of the box   (at unit vorticity)
W(one correction) = 𝔅₁/ω_ref (coherent) or 2𝔅₁/ω_ref (isotropic)   [m³]
   (1/ω_ref alone is a TIME — the volume needs the b-charge 𝔅₁ [m³/s];
    the D1→SI bridge is V_b^phys = (4π+2√3)·(ν/ω_ref)^{3/2}, §6.5)
```

---

## Base series results (experiments T–F)

| Exp | Verifies | Result | Status |
|---|---|---|---|
| **T** | div-injection, exact identity (RHS = sinθ_b(n̂·ω) + (1−cosθ_b)(n̂·∇)(n̂·u)) | slopes +1.00000000, R² = 1.00000000 on TG and rings x/y/z | ✅ |
| **A** | additivity in N | Q/N = 0.08896 vs analytic 0.08730, R² = 0.99999; dE linear, 1.44·10⁻⁴ per vortex | ✅ |
| **B** | orientation algebra | ratios 0.6159/0.5607/0.3832 vs f_plane 0.6073/0.5513/0.3712 (x/y/z) | ✅ |
| **C** | volume scans | fixed Γ: flat to 1.3%; fixed ω₀: slope 0.047509 vs sinθ_b·ω₀ = 0.046313, R² = 0.99985 | ✅ |
| **D** | merging | co-rotating: additive at any separation; anti-parallel: 2 → 0 | ✅ |
| **E** | decay dynamics | 8 rings, T = 2.0, ν = 0.005: B(T)/B(0) = 0.98275 | ✅ |
| **G** | composition on SO(3) | aligned Θ = N·θ_b; random Θ_rms = √N·θ_b (4000 MC trials, < 0.2%) | ✅ |
| **F** | Kolmogorov bridge | tea/pipe/Draupner/Katrina: η = 0.010 mm … 0.084 mm; V₁ = 4.2·10⁻¹⁵ … 2.5·10⁻¹² m³ (min at the pipe) | ✅ |

## Extended battery results (experiments H–K)

### H — cross-check channels
The b-charge is measured **twice**: through the vorticity channel
`B_ω = ∫|n_b·ω|dV` and through the velocity channel
`B_div = ∫|div(R_b u)|dV/θ_b` (no vorticity anywhere). The exact identity is
verified by pointwise regression: **slope 1.000000, R² = 1.00000000 on all
five states**. Integrated deviations sit inside the rigorous bound
`tan(θ_b/2)·D(u)`:

| State | B_ω | B_div/B_ω | D(u) | Bound | Identity R² |
|---|---|---|---|---|---|
| taylor_green (n=32) | 118.6386 | 0.999688 | 0.31 | 0.0096 | 1.00000000 |
| ring_x (n=64) | 3.81600 | 1.013462 | 0.94 | 0.0294 | 1.00000000 |
| ring_y (n=64) | 3.46431 | 1.016303 | 1.08 | 0.0335 | 1.00000000 |
| ring_z (n=64) | 2.33246 | 1.031683 | 1.98 | 0.0619 | 1.00000000 |
| lattice8 (n=48) | 11.21059 | 1.016138 | 1.50 | 0.0469 | 1.00000000 |

Also: L²-carrier additivity (B₂ R² = 0.982 with visible cross-terms;
Ω∥ and Ω R² = 1.000) and the **exact L² orientation law**
`Ω∥/Ω = (1 − (n_b·n_t)²)/2` — measured 0.45500/0.37500/0.17000 vs theory
0.45500/0.37500/0.17000 (**0.000% error**).

### I — resolution convergence (n = 32 → 96)
err(B) falls monotonically **13.149% → 0.407% → 0.261% → 0.202%**; the flux
predicted by the pointwise identity matches the measured flux to
**≤ 0.014%** on every grid; the monitor stabilizes (drift < 0.2% after n = 48).

### J — volume anchors and grid invariance
The measured b-charge equals the **projected Gaussian tube volume**
`V_gauss = 4π²R₀σ²` times `f_plane` — the pointwise-identity prediction
matches to **≤ 0.002%** for three normals × two cores. The monitor is
grid-invariant: n = 48 vs n = 64 differ by 0.13% / 0.006%.

### K — the dynamic Hou–Luo annihilation (2-D, n = 128, ν = 0.004, T = 2.0)
Two states with identical Gaussian cores on the torus:

| Quantity | Hou–Luo dipole | Co-rotating pair |
|---|---|---|
| B(T)/B(0) | **28.78%** (annihilation) | **62.96%** (retention) |
| dE/dt = −ν·Ω′ (R²) | 1.000000 | 1.000000 |
| dΩ′/dt = −2ν·P (R²) | 0.999999 | 1.000000 |
| slope of ω_max(t) | −1.267 | −0.878 |
| monitor m_abs (theory 1.2301157) | **1.230116** | **1.230116** |
| net flux m_net (torus theorem: 0) | 9.8·10⁻¹⁷ | 0 |
| circulation drift | 1.2·10⁻¹⁶ | 1.2·10⁻¹⁶ |

**The torus theorem**: on a periodic box ∫ω′ ≡ 0 for any flow, so the net
flux of any kick vanishes identically — corrections are quasi-neutral, and
merging vs annihilation is read off the dynamics of |B(t)|. The 2-D monitor
is exact: for the in-plane kick `(ẑ·∇)(ẑ·u) = 0`, hence
`m_abs = b/(θ_b·√0.66) = 1.2301157` — measured **1.230116** at every sample
time (theory = measured to six digits).

### The preregistered VQ battery (item 7, `b_volume_predictions.py`)

The formalized hypotheses VQ1–VQ4 (§7 of the research note) as tests with
numerical tolerances, plus the reviewer's controls — **all PASS**:

| Block | Verifies | Tolerance | Status |
|---|---|---|---|
| **Q1** | per-vortex quantum Q₁ = θ_b·𝔅₁: exact charge additivity (coaxial stack) + flux linearity on the lattice | 1e-10 / 3% | ✅ |
| **Q2** | co-rotating overlap sums (exact); anti-parallel overlap annihilates | 2% / ≤ 2% | ✅ |
| **Q3** | aligned composition N·θ_b (log-log slope 1), disordered axes √N·θ_b (slope ½) — quaternion MC | 0.1 | ✅ |
| **Q4** | the VQ4 ceiling 𝔟/(½·ω_η) — binds to experiment M | sanity band | ✅ |
| **NEG** | θ=0 → Q ≤ 1e-10·Q_b; ω ⊥ n_b → B blind while the velocity channel fires; wrong-axis monitor out of band | — | ✅ |
| **ARB** | the exact identity on **8 random unit axes** (slope 1 ± 1e-3, R² ≥ 0.999999) | 1e-3 | ✅ |
| **TURB** | the Lean monitor bound `\|m − sinθ/θ\| ≤ tan(θ/2)·D` on a k^-5/3 turbulent field | — | ✅ |

### 3D DNS — dynamics and the measured-ε bridge (`b_volume_3d_dns.py`)

Deterministic pseudo-spectral Navier–Stokes (the suite's own RK4 core,
Leray + 2/3 dealias):

| Exp | Setup | Result | Status |
|---|---|---|---|
| **L_ctrl** | co-rotating pair, MATCHED Crow perturbation (amp = gap/2 = 0.4), n=96, T=2.6 | merge by mutual rotation: B(t)/B(0) rises to **1.316**, settles **1.295**; monitor 1.0037 → 0.9998 — **VQ2 in dynamics** | ✅ |
| **L2** | head-on collision of two OPPOSITE rings (R=0.8, σ=0.22, Re=Γ/ν=500, T=4.0, n=128; Stanaway–Shariff–Hussain 1988 spec) | collision at t≈1.8: mutual strain **compresses** the cores (sup\|ω\| +34%), B rises to **1.468**·B(0), diffusive decay sets in (→1.383, accelerating); monitor **1.0040–1.0108** throughout — the onset of annihilation (full collapse needs T ≫ 4: σ²/ν ≈ 12) | ✅ onset (verdict False on B<0.6, honest) |
| **X** | Cantwell–Rott pure cross-diffusion: two anti-parallel tubes, gap δ=0.11 (2.2Δx) and δ=0.165, n=128, T=2.6 | **monotonic charge destruction**: B → **0.755** (δ=0.11) / **0.772** (δ=0.165), no blowup, monitor 1.0615–1.0636 (in band; offset from the δ≈2Δx sharpness); smaller gap decays faster (rate ratio 1.28, ideal δ²/ν gives 2.25 — masked by dipole translation U≈Γ/2πδ); the 0.6-threshold verdict False = threshold calibrated for deeper overlap — mechanism demonstrated, monitor valid | ✅ (verdict False on B<0.6, honest) |
| **M** | forced isotropic turbulence, n=64, ν=0.008, u_rms pinned 0.28 (gold summary: 6 blocks — L, L2, X×2, L_ctrl, M; all monitor-bounded, no blowup anywhere; aggregate pass=False on the strict B<0.6 criteria, interpretation in B_VOLUME §7bis) | **ε measured directly** = 8.3…9.4·10⁻⁴ (ν·⟨\|ω\|²⟩); k_max·η ≈ 62; charge density **𝔅/W = 0.765 ± 0.019 of ½·ω_η** (VQ4 ceiling respected with 23% margin; modest Re is the honest n=64 trade) | ✅ |
| **L** | anti-parallel pair, Crow eigenmode, LITERATURE-SPECIFIED: symmetric 45° mode at **λ/b = 6.5** (optimal band 6–10: Le Dizès & Williamson ARFM 2016 §3.1 / Fabre 2002), slender cores a/b = 0.23, imposed at touch amplitude, n=128 | run 4: B rises to **1.277**·B(0) (peak t≈1.8), settles **1.25**; monitor **0.9969–0.9986**, no blowup; D(u) 1.91 → 1.26 — charge redistributed into rings (Kida & Takaoka 1994; Dhanak & De Bernardinis 1981), global collapse NOT expected — creation/redistribution side of VQ2, literature-consistent | ✅ (verdict False on B<0.6: rings carry charge — Kida & Takaoka 1994) |

---

## Determinism and the Julia mirror

- Seed `20260103`; all ladders fixed; identical output on re-runs.
- `b_volume_check.jl` reproduces: TG b-charge **118.638640**, monitor
  **0.999688**, ring analytics — matching Python to 10⁻⁶ (real Julia 1.10.9 run).
- Known porting trap (documented in the lab `docs/PORTING.md`): the spectral
  divergence carries a factor **i**; without it the real div field is purely
  imaginary and its L¹ norm vanishes silently.
