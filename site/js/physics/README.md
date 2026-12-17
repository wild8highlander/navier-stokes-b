# `site/js/physics/` — the mathematics that runs in the browser

Twelve modules, no dependencies, no data files: every number they produce is
recomputed from a closed form — or integrated by a real solver — when the
page opens.

| File | Content |
|---|---|
| `fft.js` | a radix-2 FFT with a specialised three-dimensional kernel |
| `spectral.js` | `Solver3D` — the Taylor–Green vortex with the Leray projection, the 2/3 rule and the continuous b-rotation of the pinned protocol; `Solver2D` — the forced two-dimensional cascade |
| `geometry.js` | the mathematics of the proof figures: the Klein quartic and the enumeration of `PSL(2,7)`, the Lagrange screw, the capture cycle, the proof chain, the KdV soliton and the monograph closure |
| `flows-model.js` | the dimensionless analysis of the twenty catalogue flows: Reynolds, Ekman, Rossby, Strouhal, Froude and the Kolmogorov scale |

## Wave-and-flow extensions (2026-12)

| module | what it really computes |
|---|---|
| `karman.js` | 2D pseudo-spectral NS, volume penalization (Kadoch–Schneider): cylinder and bridge-pier masks, Strouhal/lift/drag from the penalization force. Validated: St ≈ 0.195 at Re = 100. |
| `benard3d.js` | 3D spectral Boussinesq convection of a closed periodic cell: the full temperature field is transported — plumes mix the stratification and it decays (honest transient, no maintained-gradient runaway). |
| `channel.js` | Spalding-buffer/log-law mean + divergence-free Synthetic Eddy Method, calibrated per height bin to Moser–Kim–Mansour (Re_τ = 180) rms fits. |
| `kdv.js` | pseudo-spectral KdV (Zabusky–Kruskal), RK4, 2/3 rule; exact soliton profile width √c/2 verified against the analytic residual. |
| `ocean.js` | JONSWAP (Komen peak law) → Gerstner components; FFT capillary–gravity ripple field with the exact dispersion ω² = gk + (σ/ρ)k³; Saint-Venant beach run-up (Rusanov + Audusse hydrostatic reconstruction, wet/dry). |
| `splash.js` | Cossali K = We·Oh⁻⁰·⁴ vs K_c = 2100 + 5880(h/D)^1.44; crown kinematics (Yarin–Weiss), RT cusps, Worthington jet, capillary rings. |
| `bridgeflow.js` | the B·Bridge LES: pier penalization + Smagorinsky ν_t = (C_sΔ)²\|S̄\| with the master-relation C_s(κ_S), and Route B — the per-step b-rotation dt·θ_b with Leray re-projection (protocol l5). |

## The b-rotation

The rotation follows the protocol of the repository: the axis is the
low-pass filtered vorticity, the angle of the step is `dt·θ_b` weighted by
`(|ω|/max|ω|)²`, the form is the exact Rodrigues decomposition, and the
state is projected back onto the divergence-free subspace after every
rotation. The energy of the rotation is neutral to machine precision.

## Honest boundary

The browser solver runs on a smaller grid than the pinned protocol of
section L5 (`N = 48³`). It reproduces the qualitative behaviour of the
pinned run, not its digits — the pinned values stay the authority.

---

Navigation: [site root](../../README.md) · [JavaScript](../README.md) · [threefx](../threefx/README.md)
