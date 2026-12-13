# `site/js/physics/` — the mathematics that runs in the browser

Four modules, no dependencies, no data files: every number they produce is
recomputed from a closed form when the page opens.

| File | Content |
|---|---|
| `fft.js` | a radix-2 FFT with a specialised three-dimensional kernel |
| `spectral.js` | `Solver3D` — the Taylor–Green vortex with the Leray projection, the 2/3 rule and the continuous b-rotation of the pinned protocol; `Solver2D` — the forced two-dimensional cascade |
| `geometry.js` | the mathematics of the proof figures: the Klein quartic and the enumeration of `PSL(2,7)`, the Lagrange screw, the capture cycle, the proof chain, the KdV soliton and the monograph closure |
| `flows-model.js` | the dimensionless analysis of the twenty catalogue flows: Reynolds, Ekman, Rossby, Strouhal, Froude and the Kolmogorov scale |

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
