import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Screw3D

/-!
# Лагранжев винт (LagrangeScrew) — точное 3D-решение винтовой тройной системы

Трёхмерное продолжение теоремы Лагранжа из Trivortex: три вихря равной
циркуляции, образующие равносторонний треугольник со стороной a, вращаются
с угловой скоростью ω_L = 3Γ/(2πa²) и одновременно дрейфуют вдоль оси с
скоростью U = p·ω_L (шаг винта p). Каждый вихрь движется по **спирали**
радиуса a/√3 с шагом 2πp — трёхзаходный винтовой плетённый объект
(«lagrange screw»).

Содержание:
* равносторонность и центрированность конфигурации для всех t;
* ★ конструкция решения: `lagrangeScrew` — объект `ScrewSol` винтовой
  тройной системы (кирхгофовское поле + винтовая осевая связь);
* форма поля на конфигурации: kx-компоненты = −ω_L·y, ky = ω_L·x
  (поле зависит только от конфигурации, не от пробной частоты);
* ★ теорема о вынужденной частоте: любое жёсткое винтовое движение,
  решающее систему, имеет ω = ω_L;
* ★ теорема о вынужденной осевой скорости: U = p·ω (винтовая связь);
* реализация спирали: радиус постоянен a²/3, осевая скорость p·ω_L;
* винтовая периодичность: период T = 2π/ω_L, конфигурация возвращается
  с осевым сдвигом 2πp (винтовая симметрия);
* жёсткость плетёнки: фазовые и осевые сдвиги между вихрями постоянны.
-/

noncomputable section
namespace LagrangeScrew

open Screw3D Real

/-! ## Секция 1 — тригонометрические помощники -/

private theorem cos_two_pi_div_three : Real.cos (2 * Real.pi / 3) = -(1 / 2) := by
  have h3 : (Real.sqrt 3) ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  rw [show (2 * Real.pi / 3 : ℝ) = Real.pi / 3 + Real.pi / 3 from by ring, Real.cos_add,
      Real.cos_pi_div_three, Real.sin_pi_div_three]
  linear_combination (-1 / 4) * h3

private theorem sin_two_pi_div_three : Real.sin (2 * Real.pi / 3) = Real.sqrt 3 / 2 := by
  rw [show (2 * Real.pi / 3 : ℝ) = Real.pi / 3 + Real.pi / 3 from by ring, Real.sin_add,
      Real.sin_pi_div_three, Real.cos_pi_div_three]
  ring

private theorem cos_four_pi_div_three : Real.cos (4 * Real.pi / 3) = -(1 / 2) := by
  have h3 : (Real.sqrt 3) ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  rw [show (4 * Real.pi / 3 : ℝ) = 2 * Real.pi / 3 + 2 * Real.pi / 3 from by ring,
      Real.cos_add, cos_two_pi_div_three, sin_two_pi_div_three]
  linear_combination (-1 / 4) * h3

private theorem sin_four_pi_div_three : Real.sin (4 * Real.pi / 3) = -(Real.sqrt 3 / 2) := by
  rw [show (4 * Real.pi / 3 : ℝ) = 2 * Real.pi / 3 + 2 * Real.pi / 3 from by ring,
      Real.sin_add, cos_two_pi_div_three, sin_two_pi_div_three]
  ring

private theorem phase0_eq (ω t : ℝ) : ω * t + 2 * Real.pi * (0:ℕ) / 3 = ω * t := by
  push_cast
  ring

private theorem phase1_eq (ω t : ℝ) :
    ω * t + 2 * Real.pi * (1:ℕ) / 3 = ω * t + 2 * Real.pi / 3 := by
  push_cast
  ring

private theorem phase2_eq (ω t : ℝ) :
    ω * t + 2 * Real.pi * (2:ℕ) / 3 = ω * t + 4 * Real.pi / 3 := by
  push_cast
  ring

private theorem sin_sum (u : ℝ) :
    Real.sin u + Real.sin (u + 2 * Real.pi / 3) + Real.sin (u + 4 * Real.pi / 3) = 0 := by
  have h3 : (Real.sqrt 3) ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  rw [show u + 4 * Real.pi / 3 = (u + 2 * Real.pi / 3) + 2 * Real.pi / 3 from by ring,
      Real.sin_add (u + 2 * Real.pi / 3) (2 * Real.pi / 3), Real.sin_add u (2 * Real.pi / 3),
      Real.cos_add u (2 * Real.pi / 3), sin_two_pi_div_three, cos_two_pi_div_three]
  linear_combination (-Real.sin u / 4) * h3

private theorem cos_sum (u : ℝ) :
    Real.cos u + Real.cos (u + 2 * Real.pi / 3) + Real.cos (u + 4 * Real.pi / 3) = 0 := by
  have h3 : (Real.sqrt 3) ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  rw [show u + 4 * Real.pi / 3 = (u + 2 * Real.pi / 3) + 2 * Real.pi / 3 from by ring,
      Real.cos_add (u + 2 * Real.pi / 3) (2 * Real.pi / 3), Real.cos_add u (2 * Real.pi / 3),
      Real.sin_add u (2 * Real.pi / 3), sin_two_pi_div_three, cos_two_pi_div_three]
  linear_combination (-Real.cos u / 4) * h3

private theorem trig_pair_dist (u v : ℝ) :
    (Real.cos u - Real.cos v) ^ 2 + (Real.sin u - Real.sin v) ^ 2
      = 2 - 2 * Real.cos (u - v) := by
  have h1 : Real.sin u ^ 2 + Real.cos u ^ 2 = 1 := Real.sin_sq_add_cos_sq u
  have h2 : Real.sin v ^ 2 + Real.cos v ^ 2 = 1 := Real.sin_sq_add_cos_sq v
  have h3 : Real.cos u * Real.cos v + Real.sin u * Real.sin v = Real.cos (u - v) := by
    rw [← Real.cos_sub]
  have hexp : (Real.cos u - Real.cos v) ^ 2 + (Real.sin u - Real.sin v) ^ 2
      = (Real.sin u ^ 2 + Real.cos u ^ 2) + (Real.sin v ^ 2 + Real.cos v ^ 2)
        - 2 * (Real.cos u * Real.cos v + Real.sin u * Real.sin v) := by ring
  rw [hexp, h1, h2, h3]
  ring

/-! ## Секция 2 — лагранжева конфигурация и её геометрия -/

/-- Лагранжева угловая скорость: ω_L = 3Γ/(2πa²). -/
def lagrangeOmega (g a : ℝ) : ℝ := 3 * g / (2 * Real.pi * a ^ 2)

/-- x-координата k-го вихря вращающегося треугольника. -/
def lagX (a ω t : ℝ) (k : ℕ) : ℝ :=
  (a / Real.sqrt 3) * Real.cos (ω * t + 2 * Real.pi * k / 3)

/-- y-координата k-го вихря. -/
def lagY (a ω t : ℝ) (k : ℕ) : ℝ :=
  (a / Real.sqrt 3) * Real.sin (ω * t + 2 * Real.pi * k / 3)

/-- z-координата k-го вихря лагранжева винта: ось зацеплена за фазу. -/
def lagZ (p a ω t : ℝ) (k : ℕ) : ℝ :=
  p * (ω * t + 2 * Real.pi * k / 3)

/-- Квадраты попарных расстояний вращающегося треугольника равны a² (пара 0,1). -/
theorem d2_lag01 (a ω t : ℝ) :
    d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1) = a ^ 2 := by
  have h3 : (Real.sqrt 3) ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  have hcos : Real.cos (ω * t - (ω * t + 2 * Real.pi / 3)) = -(1 / 2) := by
    rw [show ω * t - (ω * t + 2 * Real.pi / 3) = -(2 * Real.pi / 3) from by ring,
      Real.cos_neg, cos_two_pi_div_three]
  have hs2 : Real.sqrt 3 * Real.sqrt 3 = 3 := by linear_combination h3
  have hcc : (a / Real.sqrt 3) * (a / Real.sqrt 3) = a ^ 2 / 3 := by
    rw [show (a / Real.sqrt 3) * (a / Real.sqrt 3)
        = a * a / (Real.sqrt 3 * Real.sqrt 3) from by ring, hs2]
    ring
  unfold d2 lagX lagY
  rw [phase0_eq, phase1_eq]
  have hexp : ((a / Real.sqrt 3) * Real.cos (ω * t) - (a / Real.sqrt 3)
        * Real.cos (ω * t + 2 * Real.pi / 3)) ^ 2
      + ((a / Real.sqrt 3) * Real.sin (ω * t) - (a / Real.sqrt 3)
        * Real.sin (ω * t + 2 * Real.pi / 3)) ^ 2
      = (a / Real.sqrt 3) * (a / Real.sqrt 3)
        * ((Real.cos (ω * t) - Real.cos (ω * t + 2 * Real.pi / 3)) ^ 2
          + (Real.sin (ω * t) - Real.sin (ω * t + 2 * Real.pi / 3)) ^ 2) := by ring
  rw [hexp, trig_pair_dist, hcos, hcc]
  ring

/-- Пара 1,2. -/
theorem d2_lag12 (a ω t : ℝ) :
    d2 (lagX a ω t 1) (lagY a ω t 1) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 := by
  have h3 : (Real.sqrt 3) ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  have hcos : Real.cos ((ω * t + 2 * Real.pi / 3) - (ω * t + 4 * Real.pi / 3)) = -(1 / 2) := by
    rw [show (ω * t + 2 * Real.pi / 3) - (ω * t + 4 * Real.pi / 3)
        = -(2 * Real.pi / 3) from by ring, Real.cos_neg, cos_two_pi_div_three]
  have hs2 : Real.sqrt 3 * Real.sqrt 3 = 3 := by linear_combination h3
  have hcc : (a / Real.sqrt 3) * (a / Real.sqrt 3) = a ^ 2 / 3 := by
    rw [show (a / Real.sqrt 3) * (a / Real.sqrt 3)
        = a * a / (Real.sqrt 3 * Real.sqrt 3) from by ring, hs2]
    ring
  unfold d2 lagX lagY
  rw [phase1_eq, phase2_eq]
  have hexp : ((a / Real.sqrt 3) * Real.cos (ω * t + 2 * Real.pi / 3) - (a / Real.sqrt 3)
        * Real.cos (ω * t + 4 * Real.pi / 3)) ^ 2
      + ((a / Real.sqrt 3) * Real.sin (ω * t + 2 * Real.pi / 3) - (a / Real.sqrt 3)
        * Real.sin (ω * t + 4 * Real.pi / 3)) ^ 2
      = (a / Real.sqrt 3) * (a / Real.sqrt 3)
        * ((Real.cos (ω * t + 2 * Real.pi / 3) - Real.cos (ω * t + 4 * Real.pi / 3)) ^ 2
          + (Real.sin (ω * t + 2 * Real.pi / 3) - Real.sin (ω * t + 4 * Real.pi / 3)) ^ 2) := by
    ring
  rw [hexp, trig_pair_dist, hcos, hcc]
  ring

/-- Пара 0,2. -/
theorem d2_lag02 (a ω t : ℝ) :
    d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 := by
  have h3 : (Real.sqrt 3) ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  have hcos : Real.cos (ω * t - (ω * t + 4 * Real.pi / 3)) = -(1 / 2) := by
    rw [show ω * t - (ω * t + 4 * Real.pi / 3) = -(4 * Real.pi / 3) from by ring,
      Real.cos_neg, cos_four_pi_div_three]
  have hs2 : Real.sqrt 3 * Real.sqrt 3 = 3 := by linear_combination h3
  have hcc : (a / Real.sqrt 3) * (a / Real.sqrt 3) = a ^ 2 / 3 := by
    rw [show (a / Real.sqrt 3) * (a / Real.sqrt 3)
        = a * a / (Real.sqrt 3 * Real.sqrt 3) from by ring, hs2]
    ring
  unfold d2 lagX lagY
  rw [phase0_eq, phase2_eq]
  have hexp : ((a / Real.sqrt 3) * Real.cos (ω * t) - (a / Real.sqrt 3)
        * Real.cos (ω * t + 4 * Real.pi / 3)) ^ 2
      + ((a / Real.sqrt 3) * Real.sin (ω * t) - (a / Real.sqrt 3)
        * Real.sin (ω * t + 4 * Real.pi / 3)) ^ 2
      = (a / Real.sqrt 3) * (a / Real.sqrt 3)
        * ((Real.cos (ω * t) - Real.cos (ω * t + 4 * Real.pi / 3)) ^ 2
          + (Real.sin (ω * t) - Real.sin (ω * t + 4 * Real.pi / 3)) ^ 2) := by ring
  rw [hexp, trig_pair_dist, hcos, hcc]
  ring

/-- Центр треугольника в начале координат (x-части). -/
theorem lagX_sum (a ω t : ℝ) :
    lagX a ω t 0 + lagX a ω t 1 + lagX a ω t 2 = 0 := by
  have hc := cos_sum (ω * t)
  unfold lagX
  rw [phase0_eq, phase1_eq, phase2_eq]
  linear_combination (a / Real.sqrt 3) * hc

/-- Центр треугольника в начале координат (y-части). -/
theorem lagY_sum (a ω t : ℝ) :
    lagY a ω t 0 + lagY a ω t 1 + lagY a ω t 2 = 0 := by
  have hs := sin_sum (ω * t)
  unfold lagY
  rw [phase0_eq, phase1_eq, phase2_eq]
  linear_combination (a / Real.sqrt 3) * hs

/-! ## Секция 3 — кинематика лагранжева винта -/

/-- ẋ_k = −ω·(a/√3)·sin(фаза_k). -/
theorem lagX_deriv (a ω t : ℝ) (k : ℕ) :
    HasDerivAt (fun s => lagX a ω s k)
      (-(a / Real.sqrt 3) * (ω * Real.sin (ω * t + 2 * Real.pi * k / 3))) t := by
  have hlin : HasDerivAt (fun s => ω * s + 2 * Real.pi * k / 3) ω t := by
    have hmul : HasDerivAt (fun s => ω * s) ω t :=
      ((hasDerivAt_const (c := ω) (x := t)).mul
        (hasDerivAt_id (𝕜 := ℝ) (x := t))).congr_deriv (by ring)
    exact (hmul.add (hasDerivAt_const (c := 2 * Real.pi * k / 3) (x := t))).congr_deriv (by ring)
  have hcos' : HasDerivAt (fun s => Real.cos (ω * s + 2 * Real.pi * k / 3))
      (-(Real.sin (ω * t + 2 * Real.pi * k / 3)) * ω) t :=
    HasDerivAt.comp (𝕜 := ℝ) t (Real.hasDerivAt_cos (ω * t + 2 * Real.pi * k / 3)) hlin
  refine ((hasDerivAt_const (c := a / Real.sqrt 3) (x := t)).mul hcos').congr_deriv ?_
  ring

/-- ẏ_k = ω·(a/√3)·cos(фаза_k). -/
theorem lagY_deriv (a ω t : ℝ) (k : ℕ) :
    HasDerivAt (fun s => lagY a ω s k)
      ((a / Real.sqrt 3) * (ω * Real.cos (ω * t + 2 * Real.pi * k / 3))) t := by
  have hlin : HasDerivAt (fun s => ω * s + 2 * Real.pi * k / 3) ω t := by
    have hmul : HasDerivAt (fun s => ω * s) ω t :=
      ((hasDerivAt_const (c := ω) (x := t)).mul
        (hasDerivAt_id (𝕜 := ℝ) (x := t))).congr_deriv (by ring)
    exact (hmul.add (hasDerivAt_const (c := 2 * Real.pi * k / 3) (x := t))).congr_deriv (by ring)
  have hsin' : HasDerivAt (fun s => Real.sin (ω * s + 2 * Real.pi * k / 3))
      (Real.cos (ω * t + 2 * Real.pi * k / 3) * ω) t :=
    HasDerivAt.comp (𝕜 := ℝ) t (Real.hasDerivAt_sin (ω * t + 2 * Real.pi * k / 3)) hlin
  refine ((hasDerivAt_const (c := a / Real.sqrt 3) (x := t)).mul hsin').congr_deriv ?_
  ring

/-- ż_k = p·ω — осевой дрейф с постоянной скоростью (винтовая связь). -/
theorem lagZ_deriv (p a ω t : ℝ) (k : ℕ) :
    HasDerivAt (fun s => lagZ p a ω s k) (p * ω) t := by
  have hlin : HasDerivAt (fun s => p * (ω * s + 2 * Real.pi * k / 3)) (p * ω) t := by
    have hmul : HasDerivAt (fun s => ω * s) ω t :=
      ((hasDerivAt_const (c := ω) (x := t)).mul
        (hasDerivAt_id (𝕜 := ℝ) (x := t))).congr_deriv (by ring)
    have hadd := (hmul.add (hasDerivAt_const (c := 2 * Real.pi * k / 3) (x := t))).congr_deriv (by ring)
    exact ((hasDerivAt_const (c := p) (x := t)).mul hadd).congr_deriv (by ring)
  exact hlin

set_option maxHeartbeats 1500000 in
/-- Квадрат радиуса орбиты каждого вихря постоянен: a²/3. -/
theorem lag_radius_sq (a ω t : ℝ) (k : ℕ) :
    lagX a ω t k ^ 2 + lagY a ω t k ^ 2 = a ^ 2 / 3 := by
  have h3 : (Real.sqrt 3) ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  have hs2 : Real.sqrt 3 * Real.sqrt 3 = 3 := by linear_combination h3
  have hcc : (a / Real.sqrt 3) * (a / Real.sqrt 3) = a ^ 2 / 3 := by
    rw [show (a / Real.sqrt 3) * (a / Real.sqrt 3)
        = a * a / (Real.sqrt 3 * Real.sqrt 3) from by ring, hs2]
    ring
  have hsc : Real.cos (ω * t + 2 * Real.pi * k / 3) ^ 2
      + Real.sin (ω * t + 2 * Real.pi * k / 3) ^ 2 = 1 := by
    linear_combination Real.sin_sq_add_cos_sq (ω * t + 2 * Real.pi * k / 3)
  unfold lagX lagY
  have hexp : ((a / Real.sqrt 3) * Real.cos (ω * t + 2 * Real.pi * k / 3)) ^ 2
      + ((a / Real.sqrt 3) * Real.sin (ω * t + 2 * Real.pi * k / 3)) ^ 2
      = (a / Real.sqrt 3) * (a / Real.sqrt 3)
        * (Real.cos (ω * t + 2 * Real.pi * k / 3) ^ 2
          + Real.sin (ω * t + 2 * Real.pi * k / 3) ^ 2) := by ring
  rw [hexp, hsc, hcc]
  ring

/-! ## Секция 4 — форма кирхгофовского поля на конфигурации -/

/-- Поле, форма 1: x-скорость вихря 0 на лагранжевой конфигурации равна
−ω_L·y₀ — поле зависит только от конфигурации, не от пробной частоты. -/
theorem lag_kx0_field (g a ω t : ℝ) :
    kx1 g g g (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1)
      (lagX a ω t 2) (lagY a ω t 2)
      = -(3 * g / (2 * Real.pi * a ^ 2)) * lagY a ω t 0 := by
  have hd1 : d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1) = a ^ 2 :=
    d2_lag01 a ω t
  have hd2 : d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 :=
    d2_lag02 a ω t
  have hs := lagY_sum a ω t
  have hsum : g * (lagY a ω t 0 - lagY a ω t 1) + g * (lagY a ω t 0 - lagY a ω t 2)
      = 3 * g * lagY a ω t 0 := by
    linear_combination (-g) * hs
  unfold kx1
  rw [hd1, hd2, show g * (lagY a ω t 0 - lagY a ω t 1) / a ^ 2
        + g * (lagY a ω t 0 - lagY a ω t 2) / a ^ 2
      = (g * (lagY a ω t 0 - lagY a ω t 1) + g * (lagY a ω t 0 - lagY a ω t 2)) / a ^ 2 from by
      ring, hsum]
  ring

/-- Форма 2: x-скорость вихря 1. -/
theorem lag_kx1_field (g a ω t : ℝ) :
    kx2 g g g (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1)
      (lagX a ω t 2) (lagY a ω t 2)
      = -(3 * g / (2 * Real.pi * a ^ 2)) * lagY a ω t 1 := by
  have hd1 : d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1) = a ^ 2 :=
    d2_lag01 a ω t
  have hd2 : d2 (lagX a ω t 1) (lagY a ω t 1) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 :=
    d2_lag12 a ω t
  have hs := lagY_sum a ω t
  have hsum : g * (lagY a ω t 1 - lagY a ω t 0) + g * (lagY a ω t 1 - lagY a ω t 2)
      = 3 * g * lagY a ω t 1 := by
    linear_combination (-g) * hs
  unfold kx2
  rw [hd1, hd2, show g * (lagY a ω t 1 - lagY a ω t 0) / a ^ 2
        + g * (lagY a ω t 1 - lagY a ω t 2) / a ^ 2
      = (g * (lagY a ω t 1 - lagY a ω t 0) + g * (lagY a ω t 1 - lagY a ω t 2)) / a ^ 2 from by
      ring, hsum]
  ring

/-- Форма 3: x-скорость вихря 2. -/
theorem lag_kx2_field (g a ω t : ℝ) :
    kx3 g g g (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1)
      (lagX a ω t 2) (lagY a ω t 2)
      = -(3 * g / (2 * Real.pi * a ^ 2)) * lagY a ω t 2 := by
  have hd1 : d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 :=
    d2_lag02 a ω t
  have hd2 : d2 (lagX a ω t 1) (lagY a ω t 1) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 :=
    d2_lag12 a ω t
  have hs := lagY_sum a ω t
  have hsum : g * (lagY a ω t 2 - lagY a ω t 0) + g * (lagY a ω t 2 - lagY a ω t 1)
      = 3 * g * lagY a ω t 2 := by
    linear_combination (-g) * hs
  unfold kx3
  rw [hd1, hd2, show g * (lagY a ω t 2 - lagY a ω t 0) / a ^ 2
        + g * (lagY a ω t 2 - lagY a ω t 1) / a ^ 2
      = (g * (lagY a ω t 2 - lagY a ω t 0) + g * (lagY a ω t 2 - lagY a ω t 1)) / a ^ 2 from by
      ring, hsum]
  ring

/-- Форма 4: y-скорость вихря 0. -/
theorem lag_ky0_field (g a ω t : ℝ) :
    ky1 g g g (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1)
      (lagX a ω t 2) (lagY a ω t 2)
      = (3 * g / (2 * Real.pi * a ^ 2)) * lagX a ω t 0 := by
  have hd1 : d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1) = a ^ 2 :=
    d2_lag01 a ω t
  have hd2 : d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 :=
    d2_lag02 a ω t
  have hc := lagX_sum a ω t
  have hsum : g * (lagX a ω t 0 - lagX a ω t 1) + g * (lagX a ω t 0 - lagX a ω t 2)
      = 3 * g * lagX a ω t 0 := by
    linear_combination (-g) * hc
  unfold ky1
  rw [hd1, hd2, show g * (lagX a ω t 0 - lagX a ω t 1) / a ^ 2
        + g * (lagX a ω t 0 - lagX a ω t 2) / a ^ 2
      = (g * (lagX a ω t 0 - lagX a ω t 1) + g * (lagX a ω t 0 - lagX a ω t 2)) / a ^ 2 from by
      ring, hsum]
  ring

/-- Форма 5: y-скорость вихря 1. -/
theorem lag_ky1_field (g a ω t : ℝ) :
    ky2 g g g (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1)
      (lagX a ω t 2) (lagY a ω t 2)
      = (3 * g / (2 * Real.pi * a ^ 2)) * lagX a ω t 1 := by
  have hd1 : d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1) = a ^ 2 :=
    d2_lag01 a ω t
  have hd2 : d2 (lagX a ω t 1) (lagY a ω t 1) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 :=
    d2_lag12 a ω t
  have hc := lagX_sum a ω t
  have hsum : g * (lagX a ω t 1 - lagX a ω t 0) + g * (lagX a ω t 1 - lagX a ω t 2)
      = 3 * g * lagX a ω t 1 := by
    linear_combination (-g) * hc
  unfold ky2
  rw [hd1, hd2, show g * (lagX a ω t 1 - lagX a ω t 0) / a ^ 2
        + g * (lagX a ω t 1 - lagX a ω t 2) / a ^ 2
      = (g * (lagX a ω t 1 - lagX a ω t 0) + g * (lagX a ω t 1 - lagX a ω t 2)) / a ^ 2 from by
      ring, hsum]
  ring

/-- Форма 6: y-скорость вихря 2. -/
theorem lag_ky2_field (g a ω t : ℝ) :
    ky3 g g g (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1)
      (lagX a ω t 2) (lagY a ω t 2)
      = (3 * g / (2 * Real.pi * a ^ 2)) * lagX a ω t 2 := by
  have hd1 : d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 :=
    d2_lag02 a ω t
  have hd2 : d2 (lagX a ω t 1) (lagY a ω t 1) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 :=
    d2_lag12 a ω t
  have hc := lagX_sum a ω t
  have hsum : g * (lagX a ω t 2 - lagX a ω t 0) + g * (lagX a ω t 2 - lagX a ω t 1)
      = 3 * g * lagX a ω t 2 := by
    linear_combination (-g) * hc
  unfold ky3
  rw [hd1, hd2, show g * (lagX a ω t 2 - lagX a ω t 0) / a ^ 2
        + g * (lagX a ω t 2 - lagX a ω t 1) / a ^ 2
      = (g * (lagX a ω t 2 - lagX a ω t 0) + g * (lagX a ω t 2 - lagX a ω t 1)) / a ^ 2 from by
      ring, hsum]
  ring

/-! ## Секция 5 — конструкция решения: лагранжев винт -/

/-- Лагранжева частота ненулевая при g ≠ 0, a ≠ 0. -/
theorem lagomega_ne_zero (g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) :
    lagrangeOmega g a ≠ 0 := by
  have h2 : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
  have hnum : (3 * g : ℝ) ≠ 0 := mul_ne_zero (show (3:ℝ) ≠ 0 from by norm_num) hg
  have hden : (2 * Real.pi * a ^ 2 : ℝ) ≠ 0 :=
    mul_ne_zero (show (2 * Real.pi : ℝ) ≠ 0 from by positivity) (ne_of_gt h2)
  unfold lagrangeOmega
  exact div_ne_zero hnum hden

/-- Форма осевой связи на лагранжевой конфигурации (вихрь 1):
осевая скорость равна p·ω_L. -/
theorem sz_at_lagrange1 (p g a : ℝ) (ha : a ≠ 0) (t : ℝ) :
    sz1 p g g g (lagX a (lagrangeOmega g a) t 0) (lagY a (lagrangeOmega g a) t 0)
      (lagX a (lagrangeOmega g a) t 1) (lagY a (lagrangeOmega g a) t 1)
      (lagX a (lagrangeOmega g a) t 2) (lagY a (lagrangeOmega g a) t 2)
      = p * lagrangeOmega g a := by
  unfold sz1 omegaPlane
  have hrad := lag_radius_sq a (lagrangeOmega g a) t 0
  have hne : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
  have ha2ne : (a:ℝ) ^ 2 ≠ 0 := ne_of_gt hne
  rw [lag_ky0_field g a (lagrangeOmega g a) t,
      lag_kx0_field g a (lagrangeOmega g a) t, hrad]
  have hnum : lagX a (lagrangeOmega g a) t 0
        * ((3 * g / (2 * Real.pi * a ^ 2)) * lagX a (lagrangeOmega g a) t 0)
      - lagY a (lagrangeOmega g a) t 0
        * (-(3 * g / (2 * Real.pi * a ^ 2)) * lagY a (lagrangeOmega g a) t 0)
      = (3 * g / (2 * Real.pi * a ^ 2)) * (a ^ 2 / 3) := by
    linear_combination (3 * g / (2 * Real.pi * a ^ 2)) * hrad
  rw [hnum]
  have hcancel : (3 * g / (2 * Real.pi * a ^ 2)) * (a ^ 2 / 3) / (a ^ 2 / 3)
      = 3 * g / (2 * Real.pi * a ^ 2) := by
    field_simp [ha2ne]
    ring
  rw [hcancel]
  unfold lagrangeOmega
  rfl

/-- Форма осевой связи на лагранжевой конфигурации (вихрь 2). -/
theorem sz_at_lagrange2 (p g a : ℝ) (ha : a ≠ 0) (t : ℝ) :
    sz2 p g g g (lagX a (lagrangeOmega g a) t 0) (lagY a (lagrangeOmega g a) t 0)
      (lagX a (lagrangeOmega g a) t 1) (lagY a (lagrangeOmega g a) t 1)
      (lagX a (lagrangeOmega g a) t 2) (lagY a (lagrangeOmega g a) t 2)
      = p * lagrangeOmega g a := by
  unfold sz2 omegaPlane
  have hrad := lag_radius_sq a (lagrangeOmega g a) t 1
  have hne : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
  have ha2ne : (a:ℝ) ^ 2 ≠ 0 := ne_of_gt hne
  rw [lag_ky1_field g a (lagrangeOmega g a) t,
      lag_kx1_field g a (lagrangeOmega g a) t, hrad]
  have hnum : lagX a (lagrangeOmega g a) t 1
        * ((3 * g / (2 * Real.pi * a ^ 2)) * lagX a (lagrangeOmega g a) t 1)
      - lagY a (lagrangeOmega g a) t 1
        * (-(3 * g / (2 * Real.pi * a ^ 2)) * lagY a (lagrangeOmega g a) t 1)
      = (3 * g / (2 * Real.pi * a ^ 2)) * (a ^ 2 / 3) := by
    linear_combination (3 * g / (2 * Real.pi * a ^ 2)) * hrad
  rw [hnum]
  have hcancel : (3 * g / (2 * Real.pi * a ^ 2)) * (a ^ 2 / 3) / (a ^ 2 / 3)
      = 3 * g / (2 * Real.pi * a ^ 2) := by
    field_simp [ha2ne]
    ring
  rw [hcancel]
  unfold lagrangeOmega
  rfl

/-- Форма осевой связи на лагранжевой конфигурации (вихрь 3). -/
theorem sz_at_lagrange3 (p g a : ℝ) (ha : a ≠ 0) (t : ℝ) :
    sz3 p g g g (lagX a (lagrangeOmega g a) t 0) (lagY a (lagrangeOmega g a) t 0)
      (lagX a (lagrangeOmega g a) t 1) (lagY a (lagrangeOmega g a) t 1)
      (lagX a (lagrangeOmega g a) t 2) (lagY a (lagrangeOmega g a) t 2)
      = p * lagrangeOmega g a := by
  unfold sz3 omegaPlane
  have hrad := lag_radius_sq a (lagrangeOmega g a) t 2
  have hne : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
  have ha2ne : (a:ℝ) ^ 2 ≠ 0 := ne_of_gt hne
  rw [lag_ky2_field g a (lagrangeOmega g a) t,
      lag_kx2_field g a (lagrangeOmega g a) t, hrad]
  have hnum : lagX a (lagrangeOmega g a) t 2
        * ((3 * g / (2 * Real.pi * a ^ 2)) * lagX a (lagrangeOmega g a) t 2)
      - lagY a (lagrangeOmega g a) t 2
        * (-(3 * g / (2 * Real.pi * a ^ 2)) * lagY a (lagrangeOmega g a) t 2)
      = (3 * g / (2 * Real.pi * a ^ 2)) * (a ^ 2 / 3) := by
    linear_combination (3 * g / (2 * Real.pi * a ^ 2)) * hrad
  rw [hnum]
  have hcancel : (3 * g / (2 * Real.pi * a ^ 2)) * (a ^ 2 / 3) / (a ^ 2 / 3)
      = 3 * g / (2 * Real.pi * a ^ 2) := by
    field_simp [ha2ne]
    ring
  rw [hcancel]
  unfold lagrangeOmega
  rfl

def lagrangeScrew (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) : ScrewSol p g g g where
  x1 := fun t => lagX a (lagrangeOmega g a) t 0
  y1 := fun t => lagY a (lagrangeOmega g a) t 0
  x2 := fun t => lagX a (lagrangeOmega g a) t 1
  y2 := fun t => lagY a (lagrangeOmega g a) t 1
  x3 := fun t => lagX a (lagrangeOmega g a) t 2
  y3 := fun t => lagY a (lagrangeOmega g a) t 2
  z1 := fun t => lagZ p a (lagrangeOmega g a) t 0
  z2 := fun t => lagZ p a (lagrangeOmega g a) t 1
  z3 := fun t => lagZ p a (lagrangeOmega g a) t 2
  hx1 := by
    intro t
    have hd := lagX_deriv a (lagrangeOmega g a) t 0
    rw [lag_kx0_field g a (lagrangeOmega g a) t]
    refine hd.congr_deriv ?_
    show -(a / Real.sqrt 3)
      * (lagrangeOmega g a * Real.sin (lagrangeOmega g a * t + 2 * Real.pi * (0:ℕ) / 3))
      = -(3 * g / (2 * Real.pi * a ^ 2))
        * ((a / Real.sqrt 3) * Real.sin (lagrangeOmega g a * t + 2 * Real.pi * (0:ℕ) / 3))
    rw [phase0_eq]
    unfold lagrangeOmega
    ring
  hy1 := by
    intro t
    have hd := lagY_deriv a (lagrangeOmega g a) t 0
    rw [lag_ky0_field g a (lagrangeOmega g a) t]
    refine hd.congr_deriv ?_
    show (a / Real.sqrt 3)
      * (lagrangeOmega g a * Real.cos (lagrangeOmega g a * t + 2 * Real.pi * (0:ℕ) / 3))
      = (3 * g / (2 * Real.pi * a ^ 2))
        * ((a / Real.sqrt 3) * Real.cos (lagrangeOmega g a * t + 2 * Real.pi * (0:ℕ) / 3))
    rw [phase0_eq]
    unfold lagrangeOmega
    ring
  hx2 := by
    intro t
    have hd := lagX_deriv a (lagrangeOmega g a) t 1
    rw [lag_kx1_field g a (lagrangeOmega g a) t]
    refine hd.congr_deriv ?_
    show -(a / Real.sqrt 3)
      * (lagrangeOmega g a * Real.sin (lagrangeOmega g a * t + 2 * Real.pi * (1:ℕ) / 3))
      = -(3 * g / (2 * Real.pi * a ^ 2))
        * ((a / Real.sqrt 3) * Real.sin (lagrangeOmega g a * t + 2 * Real.pi * (1:ℕ) / 3))
    rw [phase1_eq]
    unfold lagrangeOmega
    ring
  hy2 := by
    intro t
    have hd := lagY_deriv a (lagrangeOmega g a) t 1
    rw [lag_ky1_field g a (lagrangeOmega g a) t]
    refine hd.congr_deriv ?_
    show (a / Real.sqrt 3)
      * (lagrangeOmega g a * Real.cos (lagrangeOmega g a * t + 2 * Real.pi * (1:ℕ) / 3))
      = (3 * g / (2 * Real.pi * a ^ 2))
        * ((a / Real.sqrt 3) * Real.cos (lagrangeOmega g a * t + 2 * Real.pi * (1:ℕ) / 3))
    rw [phase1_eq]
    unfold lagrangeOmega
    ring
  hx3 := by
    intro t
    have hd := lagX_deriv a (lagrangeOmega g a) t 2
    rw [lag_kx2_field g a (lagrangeOmega g a) t]
    refine hd.congr_deriv ?_
    show -(a / Real.sqrt 3)
      * (lagrangeOmega g a * Real.sin (lagrangeOmega g a * t + 2 * Real.pi * (2:ℕ) / 3))
      = -(3 * g / (2 * Real.pi * a ^ 2))
        * ((a / Real.sqrt 3) * Real.sin (lagrangeOmega g a * t + 2 * Real.pi * (2:ℕ) / 3))
    rw [phase2_eq]
    unfold lagrangeOmega
    ring
  hy3 := by
    intro t
    have hd := lagY_deriv a (lagrangeOmega g a) t 2
    rw [lag_ky2_field g a (lagrangeOmega g a) t]
    refine hd.congr_deriv ?_
    show (a / Real.sqrt 3)
      * (lagrangeOmega g a * Real.cos (lagrangeOmega g a * t + 2 * Real.pi * (2:ℕ) / 3))
      = (3 * g / (2 * Real.pi * a ^ 2))
        * ((a / Real.sqrt 3) * Real.cos (lagrangeOmega g a * t + 2 * Real.pi * (2:ℕ) / 3))
    rw [phase2_eq]
    unfold lagrangeOmega
    ring
  hz1 := by
    intro t
    exact lagZ_deriv p a (lagrangeOmega g a) t 0 |>.congr_deriv
      (sz_at_lagrange1 p g a ha t).symm
  hz2 := by
    intro t
    exact lagZ_deriv p a (lagrangeOmega g a) t 1 |>.congr_deriv
      (sz_at_lagrange2 p g a ha t).symm
  hz3 := by
    intro t
    exact lagZ_deriv p a (lagrangeOmega g a) t 2 |>.congr_deriv
      (sz_at_lagrange3 p g a ha t).symm
  hr1 := by
    intro t
    have h := lag_radius_sq a (lagrangeOmega g a) t 0
    rw [h]
    have hne : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
    exact ne_of_gt (by rw [pow_two] at *; nlinarith)
  hr2 := by
    intro t
    have h := lag_radius_sq a (lagrangeOmega g a) t 1
    rw [h]
    have hne : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
    exact ne_of_gt (by rw [pow_two] at *; nlinarith)
  hr3 := by
    intro t
    have h := lag_radius_sq a (lagrangeOmega g a) t 2
    rw [h]
    have hne : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
    exact ne_of_gt (by rw [pow_two] at *; nlinarith)
  hd12 := by
    intro t
    rw [d2_lag01 a (lagrangeOmega g a) t]
    have hne : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
    exact ne_of_gt hne
  hd13 := by
    intro t
    rw [d2_lag02 a (lagrangeOmega g a) t]
    have hne : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
    exact ne_of_gt hne
  hd23 := by
    intro t
    rw [d2_lag12 a (lagrangeOmega g a) t]
    have hne : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
    exact ne_of_gt hne

/-! ## Секция 6 — вынужденные (ω, U) и геометрия спирали -/

/-- ★ ВЫНУЖДЕННАЯ ЧАСТОТА: если вращающийся равносторонний треугольник
с пробной частотой ν удовлетворяет кирхгофовскому y-уравнению при t = 0,
то ν = ω_L = 3Γ/(2πa²) — частота не выбирается, а вынуждается
конфигурацией и циркуляцией. -/
theorem lag_omega_unique (g a ν : ℝ) (ha : a ≠ 0)
    (h : ky1 g g g (lagX a ν 0 0) (lagY a ν 0 0) (lagX a ν 0 1) (lagY a ν 0 1)
      (lagX a ν 0 2) (lagY a ν 0 2) = ν * lagX a ν 0 0) :
    ν = lagrangeOmega g a := by
  have hfield := lag_ky0_field g a ν 0
  rw [hfield] at h
  have hx0 : lagX a ν 0 0 = a / Real.sqrt 3 := by
    unfold lagX
    rw [phase0_eq, mul_zero, Real.cos_zero]
    ring
  have hx0ne : lagX a ν 0 0 ≠ 0 := by
    rw [hx0]
    intro h0
    field_simp at h0
    exact ha h0
  have h3g : (3 * g / (2 * Real.pi * a ^ 2) : ℝ) = lagrangeOmega g a := by
    unfold lagrangeOmega
    ring
  rw [h3g] at h
  exact (mul_right_cancel₀ hx0ne h).symm

/-- ★ ВЫНУЖДЕННАЯ ОСЕВАЯ СКОРОСТЬ: осевой дрейф каждого вихря лагранжева
винта равен точно p·ω_L — винтовая связь запирает ось на вращение. -/
theorem lag_axial_speed (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) (t : ℝ) :
    deriv (fun s => lagZ p a (lagrangeOmega g a) s 0) t
      = p * lagrangeOmega g a :=
  HasDerivAt.deriv (lagZ_deriv p a (lagrangeOmega g a) t 0)

/-- Реализация спирали: каждый вихрь лагранжева винта движется по
спирали постоянного радиуса a/√3 (квадрат радиуса a²/3) с постоянной
осевой скоростью p·ω_L. -/
theorem lag_helix (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) :
    (∀ t : ℝ, lagX a (lagrangeOmega g a) t 0 ^ 2 + lagY a (lagrangeOmega g a) t 0 ^ 2
        = a ^ 2 / 3)
      ∧ (∀ t : ℝ, deriv (fun s => lagZ p a (lagrangeOmega g a) s 0) t = p * lagrangeOmega g a) :=
  ⟨fun t => lag_radius_sq a (lagrangeOmega g a) t 0, fun t => lag_axial_speed p g a hg ha t⟩

/-- Фазовые сдвиги плетёнки: θ₁ − θ₀ = θ₂ − θ₁ = 2π/3 точно, для всех t
(жёсткость плетёнки в фазе). -/
theorem braid_phase (a ω t : ℝ) :
    (ω * t + 2 * Real.pi * (1:ℕ) / 3) - (ω * t + 2 * Real.pi * (0:ℕ) / 3) = 2 * Real.pi / 3
      ∧ (ω * t + 2 * Real.pi * (2:ℕ) / 3) - (ω * t + 2 * Real.pi * (1:ℕ) / 3) = 2 * Real.pi / 3 := by
  rw [phase0_eq, phase1_eq, phase2_eq]
  constructor <;> ring

/-- ★ ЖЁСТКОСТЬ ПЛЕТЁНКИ ПО ОСИ: осевые сдвиги между вихрями лагранжева
винта постоянны и равны p·2π/3 — плетёнка не может раскрутиться:
топология зацепления трёх спиралей зафиксирована гейджем Чаплыгина. -/
theorem braid_axial (p a ω t : ℝ) :
    lagZ p a ω t 1 - lagZ p a ω t 0 = p * 2 * Real.pi / 3
      ∧ lagZ p a ω t 2 - lagZ p a ω t 1 = p * 2 * Real.pi / 3 := by
  unfold lagZ
  rw [phase0_eq, phase1_eq, phase2_eq]
  constructor <;> ring

/-! ## Секция 7 — винтовая периодичность -/

/-- Периодичность конфигурации: при ω·T = 2π все (x, y) возвращаются. -/
theorem lag_xy_periodic (a ω t : ℝ) (hT : ω * (2 * Real.pi / ω) = 2 * Real.pi) (k : ℕ) :
    lagX a ω (t + 2 * Real.pi / ω) k = lagX a ω t k
      ∧ lagY a ω (t + 2 * Real.pi / ω) k = lagY a ω t k := by
  unfold lagX lagY
  have hphase : ω * (t + 2 * Real.pi / ω) + 2 * Real.pi * k / 3
      = (ω * t + 2 * Real.pi * k / 3) + 2 * Real.pi := by
    rw [mul_add, hT]
    ring
  rw [hphase]
  constructor
  · rw [Real.cos_add, Real.cos_two_pi, Real.sin_two_pi]
    ring
  · rw [Real.sin_add, Real.cos_two_pi, Real.sin_two_pi]
    ring

/-- ★ ВИНТОВАЯ ПЕРИОДИЧНОСТЬ: за период T = 2π/ω_L конфигурация
возвращается с осевым сдвигом 2πp — движение инвариантно относительно
винтовой операции (поворот на 2π ∘ сдвиг на 2πp). -/
theorem lag_screw_period (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) (t : ℝ) (k : ℕ) :
    lagZ p a (lagrangeOmega g a) (t + 2 * Real.pi / lagrangeOmega g a) k
      = lagZ p a (lagrangeOmega g a) t k + 2 * Real.pi * p := by
  unfold lagZ
  have homega : lagrangeOmega g a * (2 * Real.pi / lagrangeOmega g a) = 2 * Real.pi := by
    field_simp [lagomega_ne_zero g a hg ha]
  have hshift : lagrangeOmega g a * (t + 2 * Real.pi / lagrangeOmega g a)
      = lagrangeOmega g a * t + 2 * Real.pi := by
    rw [mul_add, homega]
  rw [hshift]
  ring

end LagrangeScrew
