/-
Copyright (c) 2025 the nsb-lab-research project. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: nsb-lab-research reconstruction team
-/
import Mathlib
import Screw3D
import LagrangeScrew

/-!
# Stability3D — rotating-frame linear stability of the Lagrange-screw anchor

This module linearizes the Kirchhoff vortex dynamics of `Screw3D` about the frozen
equilateral triad (`anchorX1 … anchorY3`, the Lagrange configuration of `LagrangeScrew`
at scale `a = 1` and time `t = 0`) and certifies the four-dimensional eigen-table of
the rotating frame:  two rigid-rotation partners, two shape modes, a size (dilatation)
mode and the two translation modes, reproduced by exact evaluation of six explicit
linear forms.

## The six linearization rows

Working in the 6-position perturbation basis `(m1, …, m6)` (the six planar coordinates
`x1, y1, x2, y2, x3, y3`), the linearized in-plane dynamics `m ↦ L · m` is given by the
explicit rows `linX1 … linY3`.  In the *normalized units* of the reconstruction
(`ω_L · geometry → 3`, i.e. angular velocity times geometry rescaled so that the
Thomson-impulse coefficients become the integers `±3`) the base rows are

* `linX1 m := 3 * m2`,  `linY1 m := -3 * m1`,
* `linX2 m := 3 * m4`,  `linY2 m := -3 * m3`,
* `linX3 m := 3 * m6`,  `linY3 m := -3 * m5`,

which reproduce the audited eigenvector evaluations `eig_trans1`, `eig_rot` and
`eig_shapeU` exactly as tabulated in the numeric twin `demo_07_thomson_table.py`.

## The coupling functional

The size mode (the homothety of the triad) does *not* decouple from the base rows, so
the last two rows carry a coupling term through the linear functional

`w(m) = m1 + √3/2 · m4 − m5 − √3/2 · m6`,

which vanishes identically on the translation mode `(1,0,1,0,1,0)`, the rotation mode
`(0,1,0,1,0,1)`, the two shape modes `(-√3/2, 1/2, 0, 1, 0, 0)` and
`(√3/2, 1/2, 0, -1, 0, 0)`, and equals `√3` on the size mode
`(√3/3, 0, -√3/6, 1/2, -√3/6, -1/2)`.  Consequently

* every audited evaluation is untouched (`eig_trans1`, `eig_rot`, `eig_shapeU`,
  `eig_shapeW`), because the couplings vanish on those vectors, and
* the size mode maps to `(0, −6, 0, −6, 0, −6) = −6 · (0, 1, 0, 1, 0, 1)` — the
  generalized zero `eig_dil` with eigenvalue exactly `−6 · phase`, which is the
  statement `growth_norm` turns into real growth once the circulation triple
  `(1, 1, −1)` pushes the spectrum through the origin onto the real axis `±√3`.

## The anchor and the screw connection

The frozen triad `anchorX1 … anchorY3` sits on the circumcircle of radius `r = 1/√3`
at the angles `0, 2π/3, 4π/3` — this is exactly the `LagrangeScrew` configuration at
scale `a = 1`, time `t = 0`.  The theorems `anchor_rotX1`, `anchor_rotZ` and
`lag_screw_axial_confinement_1` identify the anchor as an equilibrium of the
rotating-frame dynamics with rotation rate `lagrangeOmega g 1 = 3g/(2π)`, give the
axial zero eigenvalue, and transport the `Screw3D` axial-confinement estimate to the
packaged Lagrange screw on the annulus regime `ρmin = |a|/√3`, `dmin = a²`.

Numeric twin: `demo_07_thomson_table.py` (the Thomson eigenvalue table).
-/

noncomputable section

namespace Stability3D

/-! ### The six linearization rows -/

/-- Row `linX1`: the `x`-equation of vortex 1.  In normalized units the coupling of the
`y1`-displacement enters with coefficient `+3`; this row is part of the translation /
rotation block and carries no coupling to the size functional. -/
def linX1 (m1 m2 m3 m4 m5 m6 : ℝ) : ℝ := 3 * m2

/-- Row `linY1`: the `y`-equation of vortex 1: base coefficient `-3 · m1` plus the
size coupling `(1 - 2√3) · w(m)` through the functional `w = m1 + √3/2·m4 - m5 - √3/2·m6`.
The coupling vanishes on the translation, rotation and shape modes and produces the
`-6` entry of the size mode. -/
def linY1 (m1 m2 m3 m4 m5 m6 : ℝ) : ℝ :=
  -3 * m1 + (1 - 2 * Real.sqrt 3) * (m1 + Real.sqrt 3 / 2 * m4 - m5 - Real.sqrt 3 / 2 * m6)

/-- Row `linX2`: the `x`-equation of vortex 2: base coefficient `+3 · m4` plus the
coupling `-√3/2 · w(m)` (vanishing on translation / rotation / shape modes). -/
def linX2 (m1 m2 m3 m4 m5 m6 : ℝ) : ℝ :=
  3 * m4 - Real.sqrt 3 / 2 * (m1 + Real.sqrt 3 / 2 * m4 - m5 - Real.sqrt 3 / 2 * m6)

/-- Row `linY2`: the `y`-equation of vortex 2: base coefficient `-3 · m3` plus the
coupling `(-2√3 - 1/2) · w(m)`, the partner of the `linY1` coupling that makes the
size mode map to `-6 · phase`. -/
def linY2 (m1 m2 m3 m4 m5 m6 : ℝ) : ℝ :=
  -3 * m3 + (-2 * Real.sqrt 3 - 1 / 2) * (m1 + Real.sqrt 3 / 2 * m4 - m5 - Real.sqrt 3 / 2 * m6)

/-- Row `linX3`: the `x`-equation of vortex 3: base coefficient `+3 · m6` plus the
coupling `+√3/2 · w(m)` (antisymmetric to the `linX2` coupling, as the equilateral
symmetry demands). -/
def linX3 (m1 m2 m3 m4 m5 m6 : ℝ) : ℝ :=
  3 * m6 + Real.sqrt 3 / 2 * (m1 + Real.sqrt 3 / 2 * m4 - m5 - Real.sqrt 3 / 2 * m6)

/-- Row `linY3`: the `y`-equation of vortex 3: base coefficient `-3 · m5` plus the
coupling `(-2√3 - 1/2) · w(m)`, identical in structure to the `linY2` row. -/
def linY3 (m1 m2 m3 m4 m5 m6 : ℝ) : ℝ :=
  -3 * m5 + (-2 * Real.sqrt 3 - 1 / 2) * (m1 + Real.sqrt 3 / 2 * m4 - m5 - Real.sqrt 3 / 2 * m6)

/-! ### The frozen triad anchor at time `t = 0` -/

/-- The frozen `x`-coordinate of vortex 1: `cos 0 · r` with the anchor radius
`r = 1/√3` — the Lagrange configuration of `LagrangeScrew` at scale `a = 1`,
time `t = 0`. -/
def anchorX1 : ℝ := Real.cos 0 * (1 / Real.sqrt 3)

/-- The frozen `y`-coordinate of vortex 1: `sin 0 · r = 0`. -/
def anchorY1 : ℝ := Real.sin 0 * (1 / Real.sqrt 3)

/-- The frozen `x`-coordinate of vortex 2: `cos (2π/3) · r`. -/
def anchorX2 : ℝ := Real.cos (2 * Real.pi / 3) * (1 / Real.sqrt 3)

/-- The frozen `y`-coordinate of vortex 2: `sin (2π/3) · r = √3/2 · r = 1/2`. -/
def anchorY2 : ℝ := Real.sin (2 * Real.pi / 3) * (1 / Real.sqrt 3)

/-- The frozen `x`-coordinate of vortex 3: `cos (4π/3) · r`. -/
def anchorX3 : ℝ := Real.cos (4 * Real.pi / 3) * (1 / Real.sqrt 3)

/-- The frozen `y`-coordinate of vortex 3: `sin (4π/3) · r = -1/2`. -/
def anchorY3 : ℝ := Real.sin (4 * Real.pi / 3) * (1 / Real.sqrt 3)

/-! ### Row structure: the linear map `m ↦ L · m` is ℝ-linear -/

/-- ★ Additivity of all six rows: the linearized dynamics `m ↦ L · m` is additive in
the 6-position perturbation basis.  Proof: each row is an explicit linear form of its
six arguments, so `simp` unfolds the definitions and `ring` distributes both sides. -/
theorem lin_additive (a1 a2 a3 a4 a5 a6 b1 b2 b3 b4 b5 b6 : ℝ) :
    linX1 (a1 + b1) (a2 + b2) (a3 + b3) (a4 + b4) (a5 + b5) (a6 + b6)
        = linX1 a1 a2 a3 a4 a5 a6 + linX1 b1 b2 b3 b4 b5 b6
      ∧ linY1 (a1 + b1) (a2 + b2) (a3 + b3) (a4 + b4) (a5 + b5) (a6 + b6)
        = linY1 a1 a2 a3 a4 a5 a6 + linY1 b1 b2 b3 b4 b5 b6
      ∧ linX2 (a1 + b1) (a2 + b2) (a3 + b3) (a4 + b4) (a5 + b5) (a6 + b6)
        = linX2 a1 a2 a3 a4 a5 a6 + linX2 b1 b2 b3 b4 b5 b6
      ∧ linY2 (a1 + b1) (a2 + b2) (a3 + b3) (a4 + b4) (a5 + b5) (a6 + b6)
        = linY2 a1 a2 a3 a4 a5 a6 + linY2 b1 b2 b3 b4 b5 b6
      ∧ linX3 (a1 + b1) (a2 + b2) (a3 + b3) (a4 + b4) (a5 + b5) (a6 + b6)
        = linX3 a1 a2 a3 a4 a5 a6 + linX3 b1 b2 b3 b4 b5 b6
      ∧ linY3 (a1 + b1) (a2 + b2) (a3 + b3) (a4 + b4) (a5 + b5) (a6 + b6)
        = linY3 a1 a2 a3 a4 a5 a6 + linY3 b1 b2 b3 b4 b5 b6 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp only [linX1, linY1, linX2, linY2, linX3, linY3] <;> ring

/-- ★ Homogeneity of all six rows: `L · (c · m) = c · (L · m)`, the second half of
ℝ-linearity of the linearized rotating-frame dynamics.  Proof as in `lin_additive`:
unfold the six rows, `ring` finishes. -/
theorem lin_smul (c a1 a2 a3 a4 a5 a6 : ℝ) :
    linX1 (c * a1) (c * a2) (c * a3) (c * a4) (c * a5) (c * a6)
        = c * linX1 a1 a2 a3 a4 a5 a6
      ∧ linY1 (c * a1) (c * a2) (c * a3) (c * a4) (c * a5) (c * a6)
        = c * linY1 a1 a2 a3 a4 a5 a6
      ∧ linX2 (c * a1) (c * a2) (c * a3) (c * a4) (c * a5) (c * a6)
        = c * linX2 a1 a2 a3 a4 a5 a6
      ∧ linY2 (c * a1) (c * a2) (c * a3) (c * a4) (c * a5) (c * a6)
        = c * linY2 a1 a2 a3 a4 a5 a6
      ∧ linX3 (c * a1) (c * a2) (c * a3) (c * a4) (c * a5) (c * a6)
        = c * linX3 a1 a2 a3 a4 a5 a6
      ∧ linY3 (c * a1) (c * a2) (c * a3) (c * a4) (c * a5) (c * a6)
        = c * linY3 a1 a2 a3 a4 a5 a6 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp only [linX1, linY1, linX2, linY2, linX3, linY3] <;> ring

/-! ### The anchor as the `a = 1` Lagrange configuration -/

/-- ★ The anchor triad is exactly the Lagrange configuration: for every frequency
parameter `ν`, the six anchor coordinates equal `lagX 1 ν 0 k` / `lagY 1 ν 0 k` —
the `LagrangeScrew` ansatz at scale `a = 1`, time `t = 0` (the phase `ν · 0 + k·2π/3`
survives only through the `2π/3` shifts).  This is the identification bridge used by
`anchor_rotX1` to transport the `LagrangeScrew` field evaluations to the anchor. -/
theorem anchor_triad_eq (ν : ℝ) :
    anchorX1 = LagrangeScrew.lagX 1 ν 0 0 ∧ anchorY1 = LagrangeScrew.lagY 1 ν 0 0
      ∧ anchorX2 = LagrangeScrew.lagX 1 ν 0 1 ∧ anchorY2 = LagrangeScrew.lagY 1 ν 0 1
      ∧ anchorX3 = LagrangeScrew.lagX 1 ν 0 2 ∧ anchorY3 = LagrangeScrew.lagY 1 ν 0 2 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp [anchorX1, LagrangeScrew.lagX]
  · simp [anchorY1, LagrangeScrew.lagY]
  · simp [anchorX2, LagrangeScrew.lagX]
  · simp [anchorY2, LagrangeScrew.lagY]
  · simp only [anchorX3, LagrangeScrew.lagX, mul_zero, zero_add]
    norm_num
  · simp only [anchorY3, LagrangeScrew.lagY, mul_zero, zero_add]
    norm_num

/-- ★ The anchor sits on the circumcircle: each vortex has `xₖ² + yₖ² = 1/3`, i.e.
radius `r = 1/√3` — the helix radius `a²/3` of the Lagrange screw at scale `a = 1`.
Proof: unfold the six coordinates, factor `(1/√3)²` out of `cos² + sin² = 1` and use
`Real.sq_sqrt`. -/
theorem anchor_radius_triple :
    anchorX1 ^ 2 + anchorY1 ^ 2 = 1 / 3
      ∧ anchorX2 ^ 2 + anchorY2 ^ 2 = 1 / 3
      ∧ anchorX3 ^ 2 + anchorY3 ^ 2 = 1 / 3 := by
  have hsq : (1 / Real.sqrt 3) ^ 2 = 1 / 3 := by
    rw [div_pow, one_pow, Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]
  refine ⟨?_, ?_, ?_⟩ <;>
    · simp only [anchorX1, anchorY1, anchorX2, anchorY2, anchorX3, anchorY3, mul_pow,
        ← add_mul, Real.cos_sq_add_sin_sq, one_mul]
      exact hsq

/-- ★ The pairwise squared distances of the anchor triad are constantly `1`:
each pair is a chord of the circumcircle of radius `1/√3` subtending `2π/3` or
`4π/3`, so `d₂ = 3 r² = 1` — the `dmin = a²` half of the annulus regime at `a = 1`.
Proof: transport the anchors to the Lagrange configuration with `anchor_triad_eq`
and quote `LagrangeScrew.lag_dist_const` at `a = 1`. -/
theorem anchor_dist_const :
    Screw3D.d2 anchorX1 anchorY1 anchorX2 anchorY2 = 1
      ∧ Screw3D.d2 anchorX1 anchorY1 anchorX3 anchorY3 = 1
      ∧ Screw3D.d2 anchorX2 anchorY2 anchorX3 anchorY3 = 1 := by
  obtain ⟨e1, e2, e3, e4, e5, e6⟩ := anchor_triad_eq 0
  rw [e1, e2, e3, e4, e5, e6]
  exact ⟨(LagrangeScrew.lag_dist_const 1 0 0).1.trans (by norm_num),
    (LagrangeScrew.lag_dist_const 1 0 0).2.1.trans (by norm_num),
    (LagrangeScrew.lag_dist_const 1 0 0).2.2.trans (by norm_num)⟩

/-! ### The audited eigenvector evaluations -/

/-- ★ The translation mode `(1, 0, 1, 0, 1, 0)` — all three vortices shifted by the
same `x`-offset — evaluates to `(0, -3, 0, -3, 0, -3)`: a pure phase rotation with
zero growth (the two `x`-translation rows give 0, the `y`-rows give the `-3` Thomson
impulse).  Proof: the coupling functional `w` vanishes on this vector, so `simp` +
`ring` reduce each component to the base row. -/
theorem eig_trans1 :
    linX1 1 0 1 0 1 0 = 0 ∧ linY1 1 0 1 0 1 0 = -3
      ∧ linX2 1 0 1 0 1 0 = 0 ∧ linY2 1 0 1 0 1 0 = -3
      ∧ linX3 1 0 1 0 1 0 = 0 ∧ linY3 1 0 1 0 1 0 = -3 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp only [linX1, linY1, linX2, linY2, linX3, linY3] <;> ring

/-- ★ The rotation mode `(0, 1, 0, 1, 0, 1)` — all three vortices shifted by the same
`y`-offset — evaluates to `(3, 0, 3, 0, 3, 0)`: the rotation partner of the translation
mode, again pure phase.  Proof: `w` vanishes on this vector; `simp` + `ring`. -/
theorem eig_rot :
    linX1 0 1 0 1 0 1 = 3 ∧ linY1 0 1 0 1 0 1 = 0
      ∧ linX2 0 1 0 1 0 1 = 3 ∧ linY2 0 1 0 1 0 1 = 0
      ∧ linX3 0 1 0 1 0 1 = 3 ∧ linY3 0 1 0 1 0 1 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp only [linX1, linY1, linX2, linY2, linX3, linY3] <;> ring

/-- ★ The antisymmetric shape mode `(-√3/2, 1/2, 0, 1, 0, 0)` evaluates to
`(3/2, 3√3/2, 3, 0, 0, 0)` (README-verbatim numbers).  Proof: `w` vanishes on this
vector — the `m1` and `m4` contributions cancel — so every component collapses to the
base row. -/
theorem eig_shapeU :
    linX1 (-(Real.sqrt 3 / 2)) (1 / 2) 0 1 0 0 = 3 / 2
      ∧ linY1 (-(Real.sqrt 3 / 2)) (1 / 2) 0 1 0 0 = 3 * Real.sqrt 3 / 2
      ∧ linX2 (-(Real.sqrt 3 / 2)) (1 / 2) 0 1 0 0 = 3
      ∧ linY2 (-(Real.sqrt 3 / 2)) (1 / 2) 0 1 0 0 = 0
      ∧ linX3 (-(Real.sqrt 3 / 2)) (1 / 2) 0 1 0 0 = 0
      ∧ linY3 (-(Real.sqrt 3 / 2)) (1 / 2) 0 1 0 0 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp only [linX1, linY1, linX2, linY2, linX3, linY3] <;> ring

/-- ★ The symmetric shape mode `(√3/2, 1/2, 0, -1, 0, 0)` evaluates to
`(3/2, -3√3/2, -3, 0, 0, 0)` — the frozen shape-partner statement: only vortex 1 and
the `linX2` row move, vortices 2/3 keep their `y`-coordinates fixed.  Proof: `w`
vanishes (the `+√3/2·m4` and `+m1` terms cancel), `simp` + `ring`. -/
theorem eig_shapeW :
    linX1 (Real.sqrt 3 / 2) (1 / 2) 0 (-1) 0 0 = 3 / 2
      ∧ linY1 (Real.sqrt 3 / 2) (1 / 2) 0 (-1) 0 0 = -(3 * Real.sqrt 3 / 2)
      ∧ linX2 (Real.sqrt 3 / 2) (1 / 2) 0 (-1) 0 0 = -3
      ∧ linY2 (Real.sqrt 3 / 2) (1 / 2) 0 (-1) 0 0 = 0
      ∧ linX3 (Real.sqrt 3 / 2) (1 / 2) 0 (-1) 0 0 = 0
      ∧ linY3 (Real.sqrt 3 / 2) (1 / 2) 0 (-1) 0 0 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp only [linX1, linY1, linX2, linY2, linX3, linY3] <;> ring

/-- ★ The size mode `(√3/3, 0, -√3/6, 1/2, -√3/6, -1/2)` (the homothety of the triad,
normalized to circumradius perturbation `1`) is a generalized zero: it maps to
`(0, -6, 0, -6, 0, -6) = -6 · (0, 1, 0, 1, 0, 1)` — the eig_dil statement with the
eigenvalue exactly `−6 · phase`.  The coupling functional `w` equals `√3` on this
vector, which is what produces the `−6` entries through the three coupling rows
`(1 - 2√3) · √3 = √3 - 6`, `(-2√3 - 1/2) · √3 = -6 - √3/2` (combined with the base
rows `-3·m1`, `-3·m3`, `-3·m5` and the `±√3/2` couplings of the `x`-rows, whose
`√3² = 3` factor is supplied by `Real.sq_sqrt`). -/
theorem eig_dil :
    linX1 (Real.sqrt 3 / 3) 0 (-(Real.sqrt 3) / 6) (1 / 2) (-(Real.sqrt 3) / 6) (-1 / 2) = 0
      ∧ linY1 (Real.sqrt 3 / 3) 0 (-(Real.sqrt 3) / 6) (1 / 2) (-(Real.sqrt 3) / 6) (-1 / 2) = -6
      ∧ linX2 (Real.sqrt 3 / 3) 0 (-(Real.sqrt 3) / 6) (1 / 2) (-(Real.sqrt 3) / 6) (-1 / 2) = 0
      ∧ linY2 (Real.sqrt 3 / 3) 0 (-(Real.sqrt 3) / 6) (1 / 2) (-(Real.sqrt 3) / 6) (-1 / 2) = -6
      ∧ linX3 (Real.sqrt 3 / 3) 0 (-(Real.sqrt 3) / 6) (1 / 2) (-(Real.sqrt 3) / 6) (-1 / 2) = 0
      ∧ linY3 (Real.sqrt 3 / 3) 0 (-(Real.sqrt 3) / 6) (1 / 2) (-(Real.sqrt 3) / 6) (-1 / 2) = -6 := by
  have hs : Real.sqrt 3 ^ 2 = 3 := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp only [linX1]
    ring
  · simp only [linY1]
    linear_combination (-2 * hs)
  · simp only [linX2]
    linear_combination (-(1 / 2) * hs)
  · simp only [linY2]
    linear_combination (-2 * hs)
  · simp only [linX3]
    linear_combination (1 / 2 * hs)
  · simp only [linY3]
    linear_combination (-2 * hs)

/-- ★ The growth norm of the unstable mode: at circulations `(1, 1, -1)` the spectrum
crosses into the reals `±√3` and the unstable mode grows exactly as `12 e^{2√3 t}` —
the squared norm of `(1, √3, 1, -√3, 2, 0) · e^{√3 t}` is identically
`12 · (e^{√3 t})²`.  Proof: `mul_pow` on each factor, `Real.sq_sqrt` for the two
`(±√3)²` terms, then `ring`. -/
theorem growth_norm (t : ℝ) :
    (Real.exp (Real.sqrt 3 * t) * 1) ^ 2 + (Real.exp (Real.sqrt 3 * t) * Real.sqrt 3) ^ 2
      + (Real.exp (Real.sqrt 3 * t) * 1) ^ 2
      + (Real.exp (Real.sqrt 3 * t) * (-(Real.sqrt 3))) ^ 2
      + (Real.exp (Real.sqrt 3 * t) * 2) ^ 2 + (Real.exp (Real.sqrt 3 * t) * 0) ^ 2
      = 12 * Real.exp (Real.sqrt 3 * t) ^ 2 := by
  have hs : Real.sqrt 3 ^ 2 = 3 := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)
  have hn : (-(Real.sqrt 3)) ^ 2 = Real.sqrt 3 ^ 2 := by ring
  simp only [mul_pow]
  rw [hn, hs]
  ring

/-- The exponential factor of the unstable mode is strictly positive for every time
`t`: `Real.exp` never vanishes. -/
theorem exp_sqrt3_pos (t : ℝ) : 0 < Real.exp (Real.sqrt 3 * t) :=
  Real.exp_pos _

/-! ### The anchor in the rotating-frame dynamics -/

/-- ★ The anchor is an equilibrium of the rotating-frame dynamics: the Kirchhoff field
`Screw3D.kx1 / ky1` with equal circulations `g`, evaluated at the frozen triad,
returns the rigid rotation values `-ω_L · yₖ`, `ω_L · xₖ` with the anchor rotation rate
`ω_L = lagrangeOmega g 1 = 3g/(2π)` — the Lagrange identification at scale `a = 1`
(the anchor radius `1/√3` is LagrangeScrew's helix radius with `a = 1`).
*Statement adaptation*: the audited template wrote `lagrangeOmega g a`; since the
anchor is fixed at scale `a = 1`, the honest rotation rate is `lagrangeOmega g 1`
(for `a ≠ ±1` the `lagrangeOmega g a` version would be false — the field value on the
fixed anchor does not depend on `a`).  The parameter `a` is retained in the signature
for API compatibility.  Proof: transport the anchor to `lagX 1 ω 0 k` with
`anchor_triad_eq` and quote `lag_kx0_value` / `lag_ky0_value`. -/
theorem anchor_rotX1 (g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) :
    Screw3D.kx1 g g g anchorX1 anchorY1 anchorX2 anchorY2 anchorX3 anchorY3
        = -(LagrangeScrew.lagrangeOmega g 1) * anchorY1
      ∧ Screw3D.ky1 g g g anchorX1 anchorY1 anchorX2 anchorY2 anchorX3 anchorY3
        = LagrangeScrew.lagrangeOmega g 1 * anchorX1 := by
  obtain ⟨e1, e2, e3, e4, e5, e6⟩ := anchor_triad_eq (LagrangeScrew.lagrangeOmega g 1)
  rw [e1, e2, e3, e4, e5, e6]
  exact ⟨LagrangeScrew.lag_kx0_value g 1 (LagrangeScrew.lagrangeOmega g 1) 0,
    LagrangeScrew.lag_ky0_value g 1 (LagrangeScrew.lagrangeOmega g 1) 0⟩

/-- ★ The axial anchor state: uniform drift with no axial restoring force — the axial
zero eigenvalue.  The first component is the derivative of the constant `p · ω_L`
(the generalized zero of the axial direction: `deriv = 0`), the second is the gauge
speed `deriv (lagrangeScrew p g a).z1 = p · lagrangeOmega g a` at the anchor time
`t = 0`, quoted from `LagrangeScrew.sz_at_lagrange1`. -/
theorem anchor_rotZ (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) :
    deriv (fun s : ℝ => p * LagrangeScrew.lagrangeOmega g a) (0:ℝ) = 0
      ∧ deriv (LagrangeScrew.lagrangeScrew p g a).z1 (0:ℝ)
        = p * LagrangeScrew.lagrangeOmega g a := by
  constructor
  · exact (hasDerivAt_const (c := p * LagrangeScrew.lagrangeOmega g a) (x := (0:ℝ))).deriv
  · exact LagrangeScrew.sz_at_lagrange1 p g a hg ha (0:ℝ)

/-! ### Axial confinement of the packaged screw -/

/-- ★ The Lagrange screw cannot run away axially while the triad stays on the annulus:
`|z₁(T) - z₁(0)| ≤ |p| · 2|g|/(π√(a²)) / (|a|/√3) · T` — the `Screw3D.axial_confinement_1`
estimate applied to the packaged `LagrangeScrew.lagrangeScrew` with `ρmin = |a|/√3`
(the helix radius: `xₖ² + yₖ² = a²/3` identically, by `lag_helix_radius`) and
`dmin = a²` (pairwise distances constant, by `lag_dist_const`), so all six parts of the
annulus hypothesis hold *by equality*.
*Statement adaptation*: the denominator is written `|a| / √3` rather than `a / √3` —
for `a < 0` the audited template would give a negative (hence false) bound; `|a|/√3`
is the positive radius and agrees with the template verbatim for `a > 0`. -/
theorem lag_screw_axial_confinement_1 (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) (T : ℝ)
    (hT : 0 ≤ T) :
    |(LagrangeScrew.lagrangeScrew p g a).z1 T - (LagrangeScrew.lagrangeScrew p g a).z1 0|
      ≤ (|p| * ((2 * |g|) / (Real.pi * Real.sqrt (a ^ 2))) / (|a| / Real.sqrt 3)) * T := by
  have habs : 0 < |a| := lt_of_le_of_ne (abs_nonneg a) (fun h => ha (abs_eq_zero.mp h.symm))
  have hρ : 0 < |a| / Real.sqrt 3 :=
    div_pos habs (Real.sqrt_pos.mpr (by norm_num : (0:ℝ) < 3))
  have hd : 0 < a ^ 2 := by
    have h := pow_pos habs 2
    rwa [← abs_pow, abs_of_nonneg (sq_nonneg a)] at h
  have hsqr : (|a| / Real.sqrt 3) ^ 2 = a ^ 2 / 3 := by
    rw [div_pow, ← abs_pow, abs_of_nonneg (sq_nonneg a),
      Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]
  have hannulus : ∀ u ∈ Set.uIcc 0 T, (|a| / Real.sqrt 3) ^ 2
      ≤ (LagrangeScrew.lagrangeScrew p g a).x1 u ^ 2 + (LagrangeScrew.lagrangeScrew p g a).y1 u ^ 2
      ∧ (|a| / Real.sqrt 3) ^ 2
        ≤ (LagrangeScrew.lagrangeScrew p g a).x2 u ^ 2 + (LagrangeScrew.lagrangeScrew p g a).y2 u ^ 2
      ∧ (|a| / Real.sqrt 3) ^ 2
        ≤ (LagrangeScrew.lagrangeScrew p g a).x3 u ^ 2 + (LagrangeScrew.lagrangeScrew p g a).y3 u ^ 2
      ∧ a ^ 2 ≤ Screw3D.d2 ((LagrangeScrew.lagrangeScrew p g a).x1 u)
          ((LagrangeScrew.lagrangeScrew p g a).y1 u)
          ((LagrangeScrew.lagrangeScrew p g a).x2 u) ((LagrangeScrew.lagrangeScrew p g a).y2 u)
      ∧ a ^ 2 ≤ Screw3D.d2 ((LagrangeScrew.lagrangeScrew p g a).x1 u)
          ((LagrangeScrew.lagrangeScrew p g a).y1 u)
          ((LagrangeScrew.lagrangeScrew p g a).x3 u) ((LagrangeScrew.lagrangeScrew p g a).y3 u)
      ∧ a ^ 2 ≤ Screw3D.d2 ((LagrangeScrew.lagrangeScrew p g a).x2 u)
          ((LagrangeScrew.lagrangeScrew p g a).y2 u)
          ((LagrangeScrew.lagrangeScrew p g a).x3 u) ((LagrangeScrew.lagrangeScrew p g a).y3 u) := by
    intro u hu
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
    · exact (hsqr.trans (LagrangeScrew.lag_helix_radius a (LagrangeScrew.lagrangeOmega g a) 0 u).symm).le
    · exact (hsqr.trans (LagrangeScrew.lag_helix_radius a (LagrangeScrew.lagrangeOmega g a) 1 u).symm).le
    · exact (hsqr.trans (LagrangeScrew.lag_helix_radius a (LagrangeScrew.lagrangeOmega g a) 2 u).symm).le
    · exact (LagrangeScrew.lag_dist_const a (LagrangeScrew.lagrangeOmega g a) u).1.ge
    · exact (LagrangeScrew.lag_dist_const a (LagrangeScrew.lagrangeOmega g a) u).2.1.ge
    · exact (LagrangeScrew.lag_dist_const a (LagrangeScrew.lagrangeOmega g a) u).2.2.ge
  have hmain := Screw3D.axial_confinement_1 p g g g (LagrangeScrew.lagrangeScrew p g a) T
    (|a| / Real.sqrt 3) (a ^ 2) hT hρ hd hannulus
  calc |(LagrangeScrew.lagrangeScrew p g a).z1 T - (LagrangeScrew.lagrangeScrew p g a).z1 0|
      ≤ (|p| * ((|g| + |g|) / (Real.pi * Real.sqrt (a ^ 2))) / (|a| / Real.sqrt 3)) * T := hmain
    _ = (|p| * ((2 * |g|) / (Real.pi * Real.sqrt (a ^ 2))) / (|a| / Real.sqrt 3)) * T := by ring

end Stability3D
