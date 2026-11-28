# `lean4/assets/` — figures generated from the formalized model

> **Navigation:** [repository root](../../../README.md) › [verification](../../README.md) › [lean4](../README.md) › **`assets`**

Every figure in this directory is rendered from the same constants and
formulas that the Lean sources check — nothing is hand-drawn. The GIFs
animate the exact machine-checked objects; the PNGs plot the proved
identities. **22 files: 10 animations + 12 charts.**

## 3D program (the Chaplygin screw triad and the closure)

| File | Kind | Shows | Provenance |
|---|---|---|---|
| [`lagrange_screw.gif`](lagrange_screw.gif) | GIF | the exact 3D choreography: three vortices braided on helices of radius `a/√3`, rigid phase offsets `2π/3`, axial drift `ż = p·ω_L` | `LagrangeScrew.lagrangeScrew`, `lag_helix`, `braid_axial` |
| [`kirchhoff_triad.gif`](kirchhoff_triad.gif) | GIF | the triad rotating rigidly (RK4 on the full Kirchhoff field); the title compares the measured rate with the proved `3Γ/(2πa²)` | `LagrangeScrew.lag_omega_unique`, `Screw3D.kx*/ky*` |
| [`screw_wave_3d.gif`](screw_wave_3d.gif) | GIF | the braked screw wave as a screw: helical strands on a cylinder, amplitude collapsing at `γ = νk²` | `Weak3D.forced_decay_rate` |
| [`braked_screw_wave.gif`](braked_screw_wave.gif) | GIF | `u₁ = A₀e^{−γt}·sin(k(z−Ut))` with the decaying envelope — a smooth global solution of the full 3D Navier–Stokes system | `Weak3D.braked_screw_wave_sol` |
| [`screw_symmetry.png`](screw_symmetry.png) | PNG | screw symmetry: over one period `T = 2π/ω_L` the braid returns shifted by exactly `2πp` | `LagrangeScrew.lag_screw_period` |
| [`invariants_live.png`](invariants_live.png) | PNG | P, Q, I, H and the screw invariant along an RK4 trajectory: flat to `5·10⁻¹⁴` — the conservation theorems, watched live | `Screw3D.*_screw_conserved`, `screw_invariant_const*` |
| [`forced_decay.png`](forced_decay.png) | PNG | the decay rate is forced: at the calibrated step the protocol amplitude `cos(dt·θ_b)^N` lies exactly on `e^{−νk²t}` | `Weak3D.braking_matches_forced_decay`, `Protocol.protocol_ode_form` |
| [`decay_rates.png`](decay_rates.png) | PNG | the family `e^{−νk²t}` and the forced rate line `γ = νk²` | `Weak3D.forced_decay_rate` |
| [`bkm_bound.png`](bkm_bound.png) | PNG | accumulated vorticity `∫₀ᵀω` saturating the uniform bound `kA₀/γ` | `Weak3D.wave_vorticity_bkm_bound` |
| [`bkm_cascade.gif`](bkm_cascade.gif) | GIF | the braked spectrum `E(k,t) = E₀e^{−2νk²t}`: high wavenumbers die at the `γ = νk²` front | `Weak3D.wave_vorticity_bkm_bound` |

## Stability program

| File | Kind | Shows | Provenance |
|---|---|---|---|
| [`thomson_ring.gif`](thomson_ring.gif) | GIF | the perturbed triad breathing in the neutral shape mode — oscillation without growth | `Stability3D.eig_shapeU/W` |
| [`thomson_modes.png`](thomson_modes.png) | PNG | the proved linear spectrum: neutral pairs `±3i`, phase/size zero block, and the `±√3` real pair | `Stability3D.eig_*` |
| [`eigenvalue_plane.png`](eigenvalue_plane.png) | PNG | every proved eigenvalue in one complex plane, with the generalized zero and the bifurcation pair marked | `Stability3D.eig_*`, `growth_norm` |
| [`bifurcation_growth.png`](bifurcation_growth.png) | PNG | the exact unstable-norm identity `\|m(t)\|² = 12·e^{2√3·t}` on a log scale | `Stability3D.growth_norm` |
| [`phase_portrait.png`](phase_portrait.png) | PNG | saddle (`±√3`, mixed-sign circulations) versus neutral center (`±3i`, equal signs) | `Stability3D.growth_norm`, `eig_*` |

## 2D program (the b-correction core)

| File | Kind | Shows | Provenance |
|---|---|---|---|
| [`braking_heatmap.gif`](braking_heatmap.gif) | GIF | the braking protocol on 2D vorticity modes: every mode brakes at `cos^n(dt·θ_b)`, energy ratio printed per frame | `Braking2D.vort_brakingIter` |
| [`braking_protocol.gif`](braking_protocol.gif) | GIF | the braking protocol on a divergence-free Fourier mode, amplitude factor `cos^n(dt·θ_b)` per step | `Braking2D.vort_brakingIter`, `InfiniteTime.vort_tendsto_zero` |
| [`gamma_eff_limits.png`](gamma_eff_limits.png) | PNG | the proved limits: `γ_eff(dt) → 0` and `γ_eff/dt → θ_b²/2` — drawn honestly, nothing smoothed | `Protocol.gammaEff_ratio_tendsto` |
| [`kdv_soliton.gif`](kdv_soliton.gif) | GIF | the sech² traveling wave solving `u_t + 6·u·u_x + u_xxx = 0` | `Section4.soliton_solves_kdv` |
| [`infinite_horizon.gif`](infinite_horizon.gif) | GIF | antitone convergent energy of iterations; vorticity decay to zero | `InfiniteTime.energy_iter_tendsto`, `protocol_global_2d` |

## Meta

| File | Kind | Shows |
|---|---|---|
| [`audit_dashboard.png`](audit_dashboard.png) | PNG | theorem census per module + distribution over the four programs + audit-print count |
| [`module_matrix.png`](module_matrix.png) | PNG | theorem/line/docstring/import census per module — every cell re-derived by the pytest suite |

## Regeneration

The 2D animations come from [`verification/scripts/make_animations.py`](../../scripts/make_animations.py).
The 3D figure set and the new charts are regenerated by the same
matplotlib stack (numpy + PIL; each GIF is frame-thinned and
palette-quantized to keep the repository weight reasonable — the whole
directory is ~4.8 MB). The numeric companions of these figures live in
[`demos/`](../demos/README.md): run any demo and the printed `MATCH` line
ties the picture back to the theorem.
