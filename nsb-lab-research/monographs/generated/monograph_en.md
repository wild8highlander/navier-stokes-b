# The b-Correction and the Vortex Volume — a data-built monograph

Built by `scripts/generate_monograph.py` from the JSON protocols; every number traces to its key. The three epistemic levels are separated explicitly.

## Level 1 — PROVED (Lean, machine-checked)

- Core: **15 modules, 352 theorems** (0 `sorry`, 0 project axioms); the axiom audit prints 128 dependencies, base `propext / Classical.choice / Quot.sound` — `lean_census.json`.
- The exact flux identity is proved at the Jacobian level (`FluxIdentity.flux_identity`): `div(R(θ,n)u) = cosθ·div u + (1−cosθ)(n·∇)(n·u) − sinθ(n·ω)`; here R(θ,n) is the verification-chain matrix `+sinθ[n]×`; the research matrix R_b = rodrigues(−θ) flips the sign of the (n·ω) term to `+sinθ_b(n̂·ω)` — the two statements are one theorem in the two conventions. The monitor bound `|m − sinθ/θ| ≤ tan(θ/2)·D` is the theorem `FluxIdentity.monitor_bound`.

## Level 2 — NUMERICALLY CONFIRMED (deterministic experiments)

Constants (mpmath, 50 digits): b = 0.062381194121028, θ_b = arcsin(b) = 0.062421723636155, axis n_b = (0.3, −0.5, √0.66).

**Flux identity (exp H, pointwise):** the regression of div(R_b u) on the full right-hand side +sinθ(n·ω) + (1−cosθ)(n·∇)(n·u) gives slope 1.0 ± 0.000000 over 5 states, min R² = 1.00000000; every state sits inside the monitor bound (True). The +sin θ_b sign is pinned by the dedicated S_sign test below. (Key `H_crosschecks.states`.)
- **VQ1 (exp A, key `nscan`):** per-vortex Q = 0.088961 vs analytic 0.087355, R² = 0.999987; additivity: True.
- **VQ2/VQ3 (exp D, key `merging`):** co-rotating additive: True; anti-parallel overlap annihilates: True.
- **exp E (free decay):** B(T)/B(0) = 0.982752 over T = 2.0 (viscosity is the only charge carrier).
- **S_sign (the sign):** slope of div on +(n_b·ω) = 0.062381194121028 (expected +sin θ_b = 0.062381194121028); the flipped convention gives -0.062381 — the sign is pinned by a test, not only by prose.
- **exp K (the 2D monitor):** m_abs = 1.230116 — theory 1.230116 (six-digit agreement; key `K_houluo.kicks[0]`).
**The preregistered VQ tests (review item 7):** Q1=PASS, Q2=PASS, Q3=PASS, Q4=PASS, NEG=PASS, ARB=PASS, TURB=PASS
- Negative controls: θ=0 gives Q ≤ 1e-10·Q_b (True); a field with n_b·ω ≡ 0 — the vorticity channel is blind (B = 1.02e-13) while the velocity channel still fires via (n·∇)(n·u) (3.44e-01); the monitor is axis-specific (m_true = 1.020436, m_wrong = 0.843268).
- Arbitrary axes: the identity holds on 8 random axes with slope 1 ± 1e-3 (min R² = 1.000000000).
- Turbulent field (k^-5/3, synthetic): the bound |m − sinθ/θ| ≤ tan(θ/2)·D holds with slack 1.17e-02 (m = 0.998976, D = 0.388293) — the Lean theorem `FluxIdentity.monitor_bound`, numerically.
- **exp L (3D, Crow λ/b=6.5, touch, n=128):** B rises to 1.277·B(0) (peak t≈1.8) and settles at 1.246: the charge is REDISTRIBUTED by reconnection into rings (Kida & Takaoka 1994), no global collapse — literature-consistent; the monitor stays bounded: True.
- **exp L2 (head-on rings, T=4.0, Stanaway–Shariff–Hussain spec):** the collision compresses the cores (sup|ω| +34%), B rises to 1.469·B(0), then decays diffusively to 1.383 — the onset of annihilation (full collapse needs T≫4: σ²/ν≈12); monitor: True.
- **exp X (Cantwell–Rott cross-diffusion, n=128):** B decays monotonically → 0.755 (δ=0.11) / → 0.772 (δ=0.165); the smaller gap is destroyed faster — the charge-destruction mechanism demonstrated at fixed resolution; monitor: True.
- **L_ctrl (control):** the co-rotating pair keeps its charge: B(t)/B(0) = 1.295141 — the annihilation is specific to the anti-parallel geometry.
- **exp M (forced turbulence, n=64, ε measured directly):** 𝔅/W = 0.136999 against ½·ω_η = 0.171151; the ratio 0.765216 ± 0.018513 (keys `ratio_mean/ratio_std`; VQ4).

## Level 3 — THE WATER HYPOTHESIS (neither proved nor refuted)

The Kolmogorov bridge: one b-correction per quantum vortex V₁ = (4π/3)η³. At ε = 0.02 (stirred tea) η = 84 µm and V₁ = 2.5 µL; at ε = 100 (a tap pipe) η = 10 µm and V₁ = 4.2·10⁻¹⁵ m³. This is the ε ~ U³/L engineering estimate; review item 8 replaces it by the measured ε (experiment M above). The charge density saturating at ½·ω_η (VQ4) is a HYPOTHESIS — measured with its scatter, not proved. The dimensional bridge V_b^phys = (4π+2√3)·(ν/ω_ref)^{3/2} — §6.5 of the research note.

f_plane (z-axis) = 0.371210 — the exact |n_b·e_phi| mean for an axisymmetric ring.

## How to reproduce

```bash
python3 research/b_volume_experiment.py --lang en --outdir /tmp/o1
python3 research/b_volume_extension.py  --lang en --outdir /tmp/o2
python3 research/b_volume_predictions.py --outdir /tmp/o3
python3 research/b_volume_3d_dns.py --exp all --outdir /tmp/o4
python3 lab-monitor/b_monitor.py --selftest
```
