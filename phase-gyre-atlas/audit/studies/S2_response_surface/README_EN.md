<div align="center">

<img src="../../../brand/modules/studies-avatar.svg" alt="studies" width="112"/>

</div>

# S2 · The Response Surface Ω(µ, θ)

**Creative study · Phase·Gyre Atlas**

## Question

What is the full two-parameter enstrophy response to B_θ over misalignment µ
**and** angle θ — not just at the canonical point θ_b?

## Device

- grid 32³; family u(µ) = √(1−µ²)·u_B + µ·u_⊥ (seed 777);
- µ: 15 points in [0, 0.95]; θ: 21 points in [−0.12, 0.12] rad;
- Z(µ, θ) = [Ω(B_θ u(µ)) − Ω(u(µ))] / Ω(u(µ)) — 315 points, 6.4 s;

## Results

- the µ = 0 row is **exactly zero** at every θ: the Beltrami fixed point
  (max |Z| = 1.1·10⁻¹⁶);
- the surface is **non-negative** everywhere except machine zero:
  Z ∈ [−1.1·10⁻¹⁶, 0.279];
- a growth ridge: the response strengthens with µ and |θ|, peaking at the
  corner (µ ≈ 0.95, θ = ±0.12);
- the energy shield holds at every grid point (the exact B_θ invariant).

Reading: B_θ is a stirrer — enstrophy can only grow (except the Beltrami
zero row), and the growth is a smooth function of both parameters.

## The sculpture

`../../models3d/response_surface_sculpture.png` (render) and
`response_surface_sculpture.{stl,obj}` — Z(µ, θ) as a printable sculpture
(bicubic upsampling 61×85, base skirt). The same surface is in the
interactive viewer and on the creative poster.

## Files

- `response-surface.protocol.json` — protocol with gates R1–R3;
- code: `../code/creative_lab.py` (`response_surface_sweep`);
- data: `../../audit/results/response_surface.json`.
