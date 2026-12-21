<div align="center">

<img src="../../../brand/modules/studies-avatar.svg" alt="studies" width="112"/>

</div>

# S3 · The 3D Model Catalog

**Creative study · Phase·Gyre Atlas**

Every model is a full 3-D object: STL (print) + OBJ (3-D software) + renders +
a single interactive viewer `../models3d/viewer/index.html`
(works offline, meshes embedded).

| # | Model | Physics | Tris |
|---|---|---|---|
| 1 | `gyre_tubes_before` | Vortex-tube forest (5 rotlet tubes, Gaussian cores), \|ω\| isosurface, 48³ | 15,292 |
| 2 | `gyre_tubes_after_btheta` | The same field after the true B_θ(θ_b): the tube skeleton rotates, energy exact | 15,300 |
| 3 | `gyre_twist_demo_exaggerated` | The same mechanism at θ = 25° (7× θ_b) — the gyre twist, close up | 13,740 |
| 4 | `beltrami_fixed_point` | ABC Beltrami: B_θ[u] = u identically — the fixed-point sculpture | 47,642 |
| 5 | `phase_gyre_ribbon` | The Frenet ribbon: rectangular tube along a helix, 3 full phase twists | 1,756 |
| 6 | `holonomy_torus` | Torus with a (1,1) loop — the geometry of Plate VII (holonomy) | 11,960 |
| 7 | `response_surface_sculpture` | Z(µ, θ) as a sculpture (61×85, upsampled) | 10,944 |

## How it is made

- `code/meshkit.py` — marching tetrahedra (6-tet decomposition, field-gradient
  orientation), analytic meshes (helix, torus, ribbon, terrain), STL/OBJ/base64
  writers, viewer decimation.
- `code/creative_lab.py` — the whole build: fields, isosurfaces, renders
  (matplotlib, manual lighting), art, protocols, the HTML viewer.

## Printing

- Units: the [0,2π] box is normalized to ~1.7 across — scale to 80–120 mm.
- The tubes, torus and ribbon print as they are; isosurfaces are closed by
  construction (the response sculpture closes onto its base skirt).
- Suggested layer 0.12–0.2 mm; supports for the tubes when tilted.

## Honesty

Model 3 is labelled exaggerated (7×) — a mechanism visual, not a measurement.
Models 1–2 use the same field family as the audit (rotlet tubes, seed 7), but
the isosurface threshold is chosen for legibility. The scientific numbers live
in `audit/` and `studies/S1`, `S2` — not in the pictures.
