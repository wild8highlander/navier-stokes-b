# `lean4/demos/` — the formal core, replayed in Python

> **Navigation:** [repository root](../../../README.md) › [verification](../../README.md) › [lean4](../README.md) › **`demos`**

Seven self-contained scripts (numpy + matplotlib only, no other
dependencies). Each one *re-derives numerically* a fact that the Lean core
*proves mechanically* — run any of them and the printed verdict is the
theorem you just watched:

```bash
cd verification/lean4/demos
python3 demo_01_kirchhoff_triad.py     # ~10 s   each demo writes into ./out/
python3 demo_07_thomson_table.py       # < 1 s, numpy only
```

| Demo | Replayes | Lean counterpart | What it prints |
|---|---|---|---|
| [`demo_01_kirchhoff_triad.py`](demo_01_kirchhoff_triad.py) | full Kirchhoff field, RK4 from the equilateral start; the measured rotation rate | `LagrangeScrew.lag_omega_unique`, `Screw3D.kx*/ky*` | ω(RK4) = 0.1591549424 vs 3Γ/(2πa²) = 0.1591549431 — rel. err 4·10⁻⁹ |
| [`demo_02_lagrange_screw.py`](demo_02_lagrange_screw.py) | the three helices of the exact 3D choreography | `LagrangeScrew.lag_axial_speed`, `lag_helix`, `braid_axial` | axial drift U = p·ω_L exactly; radius a/√3 constant; rigid offsets |
| [`demo_03_screw_invariant.py`](demo_03_screw_invariant.py) | Chaplygin gauge ż = p·Θ̇ along a *generic* triad trajectory | `Screw3D.screw_invariant_const1/2/3` | invariant drift 8.5·10⁻¹⁴ over 10 periods |
| [`demo_04_braked_wave.py`](demo_04_braked_wave.py) | the braked screw wave field u₁(z,t), envelope measured from the data | `Weak3D.forced_decay_rate`, `braked_screw_wave_sol` | measured γ = 0.4500000057 vs forced νk² = 0.45 — rel. err 1.3·10⁻⁸ |
| [`demo_05_bkm_budget.py`](demo_05_bkm_budget.py) | accumulated vorticity vs the uniform bound | `Weak3D.wave_vorticity_bkm_bound` | ratio 0.9727 < 1 uniformly in T |
| [`demo_06_braking_protocol.py`](demo_06_braking_protocol.py) | discrete braking staircase against the exponential | `Protocol.protocol_ode_form`, `gammaEff_ratio_tendsto` | max deviation 1.1·10⁻¹⁶ — an identity, not an approximation |
| [`demo_07_thomson_table.py`](demo_07_thomson_table.py) | finite-difference 6×6 Jacobian of the rotating-frame anchor | `Stability3D.eig_*` | spectrum {±3i, ±3i, 0, 0} — the proved table, digit by digit |

The division of labour is deliberate and honest: **Lean decides, Python
illustrates.** Every number above was produced by these scripts; if a demo
ever disagrees with its theorem, the theorem is still true and the demo is
wrong — file an issue.

The heavy animated versions of the same objects live one level up, in
[`assets/`](../assets/README.md) (GIFs rendered from the same formulas).
