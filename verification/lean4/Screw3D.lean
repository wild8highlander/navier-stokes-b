import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.ArctanDeriv
import Mathlib.MeasureTheory.Integral.IntervalIntegral

/-!
# Винтовая тройная система Чаплыгина (Screw3D)

Трёхмерное продолжение Кирхгоф-программы Trivortex: три точечных вихря
с кирхгофовской динамикой в плоскости (x, y) и **винтовой связью по
гейджу Чаплыгина** — осевая координата каждого вихря управляется
фазовой скоростью его плоской проекции:
  ż_k = p · (x_k·ẏ_k − y_k·ẋ_k) / (x_k² + y_k²) = p · Θ̇_k,
где p — шаг винта (pitch). Новая математика программы: осевое движение
в 3D зацеплено за вращательную фазу топологическим гейджем.

Содержание:
* законы сохранения P, Q, I, H вдоль любого решения винтовой системы;
* ★ винтовой инвариант: z_k − p·arctan(y_k/x_k) постоянно — гейдж
  Чаплыгина запирает осевую координату на фазу вращения;
* поточечная оценка осевой скорости через минимум расстояний;
* ★ аксиальное удержание: за время T осевой дрейф ограничен
  |p|·(|g2|+|g3|)·T/(π·ρ_min·√d_min) — ось не убегает, пока плоская
  конфигурация невырождена.

Честная рамка: формальный объект — винтовая тройная система; мост к
полным 3D уравнениям Навье–Стокса остаётся открытым (см. Bridge3D).
-/

noncomputable section

namespace Screw3D

/-! ## Секция 0 — плоское кирхгофовское поле -/

/-- Квадрат расстояния двух точек плоскости. -/
def d2 (x1 y1 x2 y2 : ℝ) : ℝ := (x1 - x2) ^ 2 + (y1 - y2) ^ 2

/-- Расстояние двух точек плоскости. -/
def vortexDist (x1 y1 x2 y2 : ℝ) : ℝ := Real.sqrt (d2 x1 y1 x2 y2)

/-- x-скорость вихря 1 (партнёры 2 и 3). -/
def kx1 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  -(1 / (2 * Real.pi)) * (g2 * (y1 - y2) / d2 x1 y1 x2 y2
    + g3 * (y1 - y3) / d2 x1 y1 x3 y3)

/-- y-скорость вихря 1. -/
def ky1 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  (1 / (2 * Real.pi)) * (g2 * (x1 - x2) / d2 x1 y1 x2 y2
    + g3 * (x1 - x3) / d2 x1 y1 x3 y3)

/-- x-скорость вихря 2. -/
def kx2 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  -(1 / (2 * Real.pi)) * (g1 * (y2 - y1) / d2 x1 y1 x2 y2
    + g3 * (y2 - y3) / d2 x2 y2 x3 y3)

/-- y-скорость вихря 2. -/
def ky2 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  (1 / (2 * Real.pi)) * (g1 * (x2 - x1) / d2 x1 y1 x2 y2
    + g3 * (x2 - x3) / d2 x2 y2 x3 y3)

/-- x-скорость вихря 3. -/
def kx3 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  -(1 / (2 * Real.pi)) * (g1 * (y3 - y1) / d2 x1 y1 x3 y3
    + g2 * (y3 - y2) / d2 x2 y2 x3 y3)

/-- y-скорость вихря 3. -/
def ky3 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  (1 / (2 * Real.pi)) * (g1 * (x3 - x1) / d2 x1 y1 x3 y3
    + g2 * (x3 - x2) / d2 x2 y2 x3 y3)

/-- Гамильтониан H = −(1/2π)·Σ_{i<j} ΓᵢΓⱼ·ln r_ij. -/
def Hvortex (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  -(1 / (2 * Real.pi)) * (g1 * g2 * Real.log (vortexDist x1 y1 x2 y2)
    + g1 * g3 * Real.log (vortexDist x1 y1 x3 y3)
    + g2 * g3 * Real.log (vortexDist x2 y2 x3 y3))

/-- Линейный импульс P = ΣΓx. -/
def Pvortex (g1 g2 g3 x1 x2 x3 : ℝ) : ℝ := g1 * x1 + g2 * x2 + g3 * x3

/-- Линейный импульс Q = ΣΓy. -/
def Qvortex (g1 g2 g3 y1 y2 y3 : ℝ) : ℝ := g1 * y1 + g2 * y2 + g3 * y3

/-- Угловой импульс I = ΣΓ|r|². -/
def Ivortex (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  g1 * (x1 ^ 2 + y1 ^ 2) + g2 * (x2 ^ 2 + y2 ^ 2) + g3 * (x3 ^ 2 + y3 ^ 2)

/-! ## Секция 1 — винтовая (гейдж Чаплыгина) осевая связь -/

/-- Угловая скорость плоской проекции: Θ̇ = (x·ẏ − y·ẋ)/(x² + y²). -/
def omegaPlane (x y dx dy : ℝ) : ℝ := (x * dy - y * dx) / (x ^ 2 + y ^ 2)

/-- Осевая скорость вихря 1: шаг винта p на угловую скорость плоской
проекции (гейдж Чаплыгина). -/
def sz1 (p g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  p * omegaPlane x1 y1 (kx1 g1 g2 g3 x1 y1 x2 y2 x3 y3)
    (ky1 g1 g2 g3 x1 y1 x2 y2 x3 y3)

/-- Осевая скорость вихря 2. -/
def sz2 (p g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  p * omegaPlane x2 y2 (kx2 g1 g2 g3 x1 y1 x2 y2 x3 y3)
    (ky2 g1 g2 g3 x1 y1 x2 y2 x3 y3)

/-- Осевая скорость вихря 3. -/
def sz3 (p g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  p * omegaPlane x3 y3 (kx3 g1 g2 g3 x1 y1 x2 y2 x3 y3)
    (ky3 g1 g2 g3 x1 y1 x2 y2 x3 y3)

/-! ## Секция 2 — решения винтовой системы -/

/-- Решение винтовой тройной системы: дифференцируемые траектории
(x_k, y_k, z_k), удовлетворяющие кирхгофовским уравнениям в плоскости
и винтовой связи по оси, с невырожденностью (нет коллизий и нет
совпадения с осью). -/
structure ScrewSol (p g1 g2 g3 : ℝ) where
  x1 : ℝ → ℝ
  y1 : ℝ → ℝ
  x2 : ℝ → ℝ
  y2 : ℝ → ℝ
  x3 : ℝ → ℝ
  y3 : ℝ → ℝ
  z1 : ℝ → ℝ
  z2 : ℝ → ℝ
  z3 : ℝ → ℝ
  hx1 : ∀ t, HasDerivAt (x1) (kx1 g1 g2 g3 (x1 t) (y1 t) (x2 t) (y2 t) (x3 t) (y3 t)) t
  hy1 : ∀ t, HasDerivAt (y1) (ky1 g1 g2 g3 (x1 t) (y1 t) (x2 t) (y2 t) (x3 t) (y3 t)) t
  hx2 : ∀ t, HasDerivAt (x2) (kx2 g1 g2 g3 (x1 t) (y1 t) (x2 t) (y2 t) (x3 t) (y3 t)) t
  hy2 : ∀ t, HasDerivAt (y2) (ky2 g1 g2 g3 (x1 t) (y1 t) (x2 t) (y2 t) (x3 t) (y3 t)) t
  hx3 : ∀ t, HasDerivAt (x3) (kx3 g1 g2 g3 (x1 t) (y1 t) (x2 t) (y2 t) (x3 t) (y3 t)) t
  hy3 : ∀ t, HasDerivAt (y3) (ky3 g1 g2 g3 (x1 t) (y1 t) (x2 t) (y2 t) (x3 t) (y3 t)) t
  hz1 : ∀ t, HasDerivAt (z1) (sz1 p g1 g2 g3 (x1 t) (y1 t) (x2 t) (y2 t) (x3 t) (y3 t)) t
  hz2 : ∀ t, HasDerivAt (z2) (sz2 p g1 g2 g3 (x1 t) (y1 t) (x2 t) (y2 t) (x3 t) (y3 t)) t
  hz3 : ∀ t, HasDerivAt (z3) (sz3 p g1 g2 g3 (x1 t) (y1 t) (x2 t) (y2 t) (x3 t) (y3 t)) t
  hr1 : ∀ t, x1 t ^ 2 + y1 t ^ 2 ≠ 0
  hr2 : ∀ t, x2 t ^ 2 + y2 t ^ 2 ≠ 0
  hr3 : ∀ t, x3 t ^ 2 + y3 t ^ 2 ≠ 0
  hd12 : ∀ t, d2 (x1 t) (y1 t) (x2 t) (y2 t) ≠ 0
  hd13 : ∀ t, d2 (x1 t) (y1 t) (x3 t) (y3 t) ≠ 0
  hd23 : ∀ t, d2 (x2 t) (y2 t) (x3 t) (y3 t) ≠ 0

/-! ## Секция 3 — помощники -/

private theorem deriv_mul_const_left {f : ℝ → ℝ} {f' c : ℝ} {t : ℝ}
    (h : HasDerivAt f f' t) : HasDerivAt (fun s => c * f s) (c * f') t :=
  ((hasDerivAt_const (c := c) (x := t)).mul h).congr_deriv (by simp)

private theorem deriv_congr {f g : ℝ → ℝ} {f' t : ℝ}
    (h : HasDerivAt f f' t) (heq : ∀ s, f s = g s) : HasDerivAt g f' t :=
  h.congr_of_eventuallyEq (Filter.eventually_of_forall fun s => (heq s).symm)

/-- Функция с нулевой производной всюду постоянна (основная теорема
анализа на отрезке). -/
theorem const_of_deriv_zero {f : ℝ → ℝ} (hd : ∀ t, HasDerivAt f 0 t) (s t : ℝ) :
    f s = f t := by
  have hdiff : Differentiable ℝ f := fun u => (hd u).differentiableAt
  have hint : IntervalIntegrable f MeasureTheory.volume s t :=
    hdiff.continuous.intervalIntegrable s t
  have hFTC : ∫ x in s..t, (fun _ => (0:ℝ)) x = f t - f s :=
    intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => hd u) intervalIntegrable_const
  have h0 : ∫ x in s..t, (fun _ => (0:ℝ)) x = 0 := by
    show ∫ x in s..t, (0:ℝ) = 0
    rw [intervalIntegral.integral_const, smul_zero]
  linarith

/-- Оценка приращения через равномерную оценку производной. -/
theorem abs_sub_le_of_deriv_bound {f g : ℝ → ℝ} (T B : ℝ) (hT : 0 ≤ T)
    (hd : ∀ u, HasDerivAt f (g u) u)
    (hint : IntervalIntegrable g MeasureTheory.volume 0 T)
    (hbound : ∀ u : ℝ, 0 ≤ u → u ≤ T → |g u| ≤ B) :
    |f T - f 0| ≤ B * T := by
  have hFTC := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => hd u) hint
  have h1 : |∫ x in (0:ℝ)..T, g x| ≤ B * T := by
    have h2 := intervalIntegral.norm_integral_le_of_norm_le_const
      (a := (0:ℝ)) (b := T) (C := B) (f := g)
      (fun u hu => by
        rw [Set.uIoc_of_le hT] at hu
        exact hbound u (le_of_lt hu.1) hu.2)
    rw [Real.norm_eq_abs, sub_zero, abs_of_nonneg hT] at h2
    exact h2
  rw [hFTC] at h1
  exact h1

/-- Модуль разности X-координат ограничен корнем из квадрата расстояния. -/
private theorem abs_dx_le_sqrt (a b c d : ℝ) : |a - c| ≤ Real.sqrt (d2 a b c d) := by
  rw [← Real.sqrt_sq_eq_abs]
  exact Real.sqrt_le_sqrt (by unfold d2; linarith [sq_nonneg (a - c), sq_nonneg (b - d)])

/-- Модуль разности Y-координат ограничен корнем из квадрата расстояния. -/
private theorem abs_dy_le_sqrt (a b c d : ℝ) : |b - d| ≤ Real.sqrt (d2 a b c d) := by
  rw [← Real.sqrt_sq_eq_abs]
  exact Real.sqrt_le_sqrt (by unfold d2; linarith [sq_nonneg (a - c), sq_nonneg (b - d)])

/-- Общая оценка модуля двухчленного кирхгофовского слагаемого:
|(1/2π)(aΔ₁/D₁ + bΔ₂/D₂)| ≤ (|a|+|b|)/(2π√d_min) при d_min ≤ D_i и
|Δ_i| ≤ √D_i. -/
theorem abs_kfield_le (a b Δ1 Δ2 D1 D2 dmin : ℝ)
    (hD1 : dmin ≤ D1) (hD2 : dmin ≤ D2) (hdpos : 0 < dmin)
    (hΔ1 : |Δ1| ≤ Real.sqrt D1) (hΔ2 : |Δ2| ≤ Real.sqrt D2)
    (hD1pos : 0 < D1) (hD2pos : 0 < D2) :
    |(1 / (2 * Real.pi)) * (a * Δ1 / D1 + b * Δ2 / D2)|
      ≤ (|a| + |b|) / (2 * Real.pi * Real.sqrt dmin) := by
  have hpi : (0:ℝ) < 2 * Real.pi := by positivity
  have hsqrtpos : 0 < Real.sqrt dmin := Real.sqrt_pos.mpr hdpos
  have v1 : |a * Δ1 / D1| = |a| * |Δ1| / D1 := by
    rw [abs_div, abs_mul, abs_of_pos hD1pos]
  have v2 : |b * Δ2 / D2| = |b| * |Δ2| / D2 := by
    rw [abs_div, abs_mul, abs_of_pos hD2pos]
  have h5 : |a| * |Δ1| / D1 ≤ |a| / Real.sqrt dmin := by
    rw [div_le_div_iff hD1pos hsqrtpos]
    have t1 : |Δ1| * Real.sqrt dmin ≤ D1 := by
      have e1 : |Δ1| * Real.sqrt dmin ≤ Real.sqrt D1 * Real.sqrt dmin :=
        mul_le_mul_of_nonneg_right hΔ1 (Real.sqrt_nonneg dmin)
      have e2 : Real.sqrt D1 * Real.sqrt dmin ≤ Real.sqrt D1 * Real.sqrt D1 :=
        mul_le_mul_of_nonneg_left (Real.sqrt_le_sqrt hD1) (Real.sqrt_nonneg D1)
      have e3 : Real.sqrt D1 * Real.sqrt D1 = D1 := by
        rw [show Real.sqrt D1 * Real.sqrt D1 = Real.sqrt D1 ^ 2 from by ring]
        exact Real.sq_sqrt hD1pos.le
      linarith [e1, e2, e3]
    rw [mul_assoc]
    exact mul_le_mul_of_nonneg_left t1 (abs_nonneg a)
  have h6 : |b| * |Δ2| / D2 ≤ |b| / Real.sqrt dmin := by
    rw [div_le_div_iff hD2pos hsqrtpos]
    have t1 : |Δ2| * Real.sqrt dmin ≤ D2 := by
      have e1 : |Δ2| * Real.sqrt dmin ≤ Real.sqrt D2 * Real.sqrt dmin :=
        mul_le_mul_of_nonneg_right hΔ2 (Real.sqrt_nonneg dmin)
      have e2 : Real.sqrt D2 * Real.sqrt dmin ≤ Real.sqrt D2 * Real.sqrt D2 :=
        mul_le_mul_of_nonneg_left (Real.sqrt_le_sqrt hD2) (Real.sqrt_nonneg D2)
      have e3 : Real.sqrt D2 * Real.sqrt D2 = D2 := by
        rw [show Real.sqrt D2 * Real.sqrt D2 = Real.sqrt D2 ^ 2 from by ring]
        exact Real.sq_sqrt hD2pos.le
      linarith [e1, e2, e3]
    rw [mul_assoc]
    exact mul_le_mul_of_nonneg_left t1 (abs_nonneg b)
  calc |(1 / (2 * Real.pi)) * (a * Δ1 / D1 + b * Δ2 / D2)|
      = (1 / (2 * Real.pi)) * |a * Δ1 / D1 + b * Δ2 / D2| := by
        rw [abs_mul, abs_of_pos (show 0 < 1 / (2 * Real.pi) by positivity)]
    _ ≤ (1 / (2 * Real.pi)) * (|a * Δ1 / D1| + |b * Δ2 / D2|) :=
        mul_le_mul_of_nonneg_left (abs_add _ _) (by positivity)
    _ = (1 / (2 * Real.pi)) * (|a| * |Δ1| / D1 + |b| * |Δ2| / D2) := by rw [v1, v2]
    _ ≤ (1 / (2 * Real.pi)) * (|a| / Real.sqrt dmin + |b| / Real.sqrt dmin) :=
        mul_le_mul_of_nonneg_left (add_le_add h5 h6) (by positivity)
    _ = (|a| + |b|) / (2 * Real.pi * Real.sqrt dmin) := by
        field_simp [ne_of_gt hpi, ne_of_gt hsqrtpos]

/-- Общая оценка осевой скорости: |p·Snum/D| ≤ |p|·S/ρ_min при
|Snum| ≤ ρ·S, ρ² = D, ρ_min ≤ ρ. -/
private theorem sz_core_le (p Snum D ρ ρmin S : ℝ)
    (hS : |Snum| ≤ ρ * S) (hSnn : 0 ≤ S) (hρsq : ρ ^ 2 = D)
    (hρpos : 0 < ρ) (hρminpos : 0 < ρmin) (hρmin : ρmin ≤ ρ) :
    |p * Snum / D| ≤ |p| * S / ρmin := by
  have hDpos : 0 < D := by
    rw [← hρsq]
    nlinarith [hρpos]
  have e1 : |p * Snum / D| ≤ |p| * (ρ * S) / D := by
    rw [abs_div, abs_mul, abs_of_pos hDpos]
    exact (div_le_div_iff₀ hDpos hDpos).mpr (by
      nlinarith [mul_le_mul_of_nonneg_left hS (abs_nonneg p), hDpos])
  have e2 : |p| * (ρ * S) / D = |p| * S / ρ := by
    rw [← hρsq]
    field_simp [hρpos.ne]
    ring
  have e3 : |p| * S / ρ ≤ |p| * S / ρmin := by
    rw [div_le_div_iff hρpos hρminpos]
    exact mul_le_mul_of_nonneg_left hρmin (mul_nonneg (abs_nonneg _) hSnn)
  calc |p * Snum / D| ≤ |p| * (ρ * S) / D := e1
    _ = |p| * S / ρ := e2
    _ ≤ |p| * S / ρmin := e3

/-! ## Секция 4 — винтовой инвариант (гейдж Чаплыгина запирает ось на фазу) -/

/-- Производная полярного угла arctan(y/x) на карте x ≠ 0:
d/dt arctan(y/x) = (x·ẏ − y·ẋ)/(x² + y²). -/
theorem polar_deriv {x y : ℝ → ℝ} {dx dy t : ℝ}
    (hx : HasDerivAt x dx t) (hy : HasDerivAt y dy t) (hne : x t ≠ 0) :
    HasDerivAt (fun s => Real.arctan (y s / x s))
      ((x t * dy - y t * dx) / (x t ^ 2 + y t ^ 2)) t := by
  have hq : HasDerivAt (fun s => y s / x s)
      ((x t * dy - y t * dx) / (x t ^ 2)) t := by
    refine (hy.div hx hne).congr_deriv ?_
    field_simp
    ring
  have hcomp : HasDerivAt (fun s => Real.arctan (y s / x s))
      ((1 / (1 + (y t / x t) ^ 2)) * ((x t * dy - y t * dx) / (x t ^ 2))) t :=
    (Real.hasDerivAt_arctan (y t / x t)).comp t hq
  refine hcomp.congr_deriv ?_
  have hx2ne : x t ^ 2 ≠ 0 := by
    intro h0
    exact hne (sq_eq_zero_iff.mp h0)
  field_simp
  ring

/-- ★ ВИНТОВОЙ ИНВАРИАНТ (вихрь 1): вдоль любого решения винтовой
системы величина z₁ − p·arctan(y₁/x₁) имеет нулевую производную. -/
theorem screw_invariant_deriv1 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (t : ℝ)
    (hne : sol.x1 t ≠ 0) :
    HasDerivAt (fun s => sol.z1 s - p * Real.arctan (sol.y1 s / sol.x1 s)) 0 t := by
  have hp := polar_deriv (sol.hx1 t) (sol.hy1 t) hne
  have hz := sol.hz1 t
  refine (hz.sub (deriv_mul_const_left hp (c := p))).congr_deriv ?_
  simp only [sz1, omegaPlane]
  ring

/-- ★ ВИНТОВОЙ ИНВАРИАНТ (вихрь 2). -/
theorem screw_invariant_deriv2 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (t : ℝ)
    (hne : sol.x2 t ≠ 0) :
    HasDerivAt (fun s => sol.z2 s - p * Real.arctan (sol.y2 s / sol.x2 s)) 0 t := by
  have hp := polar_deriv (sol.hx2 t) (sol.hy2 t) hne
  have hz := sol.hz2 t
  refine (hz.sub (deriv_mul_const_left hp (c := p))).congr_deriv ?_
  simp only [sz2, omegaPlane]
  ring

/-- ★ ВИНТОВОЙ ИНВАРИАНТ (вихрь 3). -/
theorem screw_invariant_deriv3 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (t : ℝ)
    (hne : sol.x3 t ≠ 0) :
    HasDerivAt (fun s => sol.z3 s - p * Real.arctan (sol.y3 s / sol.x3 s)) 0 t := by
  have hp := polar_deriv (sol.hx3 t) (sol.hy3 t) hne
  have hz := sol.hz3 t
  refine (hz.sub (deriv_mul_const_left hp (c := p))).congr_deriv ?_
  simp only [sz3, omegaPlane]
  ring

/-- Винтовой инвариант вихря 1 постоянен вдоль решения (на карте x₁ ≠ 0). -/
theorem screw_invariant_const1 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ)
    (hchart : ∀ u : ℝ, sol.x1 u ≠ 0) :
    sol.z1 s - p * Real.arctan (sol.y1 s / sol.x1 s)
      = sol.z1 t - p * Real.arctan (sol.y1 t / sol.x1 t) := by
  refine const_of_deriv_zero (fun u => screw_invariant_deriv1 p g1 g2 g3 sol u (hchart u)) s t

/-- Винтовой инвариант вихря 2 постоянен вдоль решения (на карте x₂ ≠ 0). -/
theorem screw_invariant_const2 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ)
    (hchart : ∀ u : ℝ, sol.x2 u ≠ 0) :
    sol.z2 s - p * Real.arctan (sol.y2 s / sol.x2 s)
      = sol.z2 t - p * Real.arctan (sol.y2 t / sol.x2 t) := by
  refine const_of_deriv_zero (fun u => screw_invariant_deriv2 p g1 g2 g3 sol u (hchart u)) s t

/-- Винтовой инвариант вихря 3 постоянен вдоль решения (на карте x₃ ≠ 0). -/
theorem screw_invariant_const3 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ)
    (hchart : ∀ u : ℝ, sol.x3 u ≠ 0) :
    sol.z3 s - p * Real.arctan (sol.y3 s / sol.x3 s)
      = sol.z3 t - p * Real.arctan (sol.y3 t / sol.x3 t) := by
  refine const_of_deriv_zero (fun u => screw_invariant_deriv3 p g1 g2 g3 sol u (hchart u)) s t

/-! ## Секция 5 — законы сохранения вдоль любого решения -/

/-! ### линейные импульсы P и Q сохраняются -/

theorem P_screw_deriv (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (t : ℝ) :
    HasDerivAt (fun s => Pvortex g1 g2 g3 (sol.x1 s) (sol.x2 s) (sol.x3 s)) 0 t := by
  have h1 := deriv_mul_const_left (sol.hx1 t) (c := g1)
  have h2 := deriv_mul_const_left (sol.hx2 t) (c := g2)
  have h3 := deriv_mul_const_left (sol.hx3 t) (c := g3)
  have hsum := (h1.add h2).add h3
  have hzero : g1 * kx1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
        (sol.x3 t) (sol.y3 t)
      + g2 * kx2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
        (sol.x3 t) (sol.y3 t)
      + g3 * kx3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
        (sol.x3 t) (sol.y3 t) = 0 := by
    have e12 := sol.hd12 t
    have e13 := sol.hd13 t
    have e23 := sol.hd23 t
    simp only [kx1, kx2, kx3]
    field_simp
    ring
  rw [hzero] at hsum
  exact hsum

theorem P_screw_conserved (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ) :
    Pvortex g1 g2 g3 (sol.x1 s) (sol.x2 s) (sol.x3 s)
      = Pvortex g1 g2 g3 (sol.x1 t) (sol.x2 t) (sol.x3 t) := by
  refine const_of_deriv_zero (fun u => P_screw_deriv p g1 g2 g3 sol u) s t

theorem Q_screw_deriv (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (t : ℝ) :
    HasDerivAt (fun s => Qvortex g1 g2 g3 (sol.y1 s) (sol.y2 s) (sol.y3 s)) 0 t := by
  have h1 := deriv_mul_const_left (sol.hy1 t) (c := g1)
  have h2 := deriv_mul_const_left (sol.hy2 t) (c := g2)
  have h3 := deriv_mul_const_left (sol.hy3 t) (c := g3)
  have hsum := (h1.add h2).add h3
  have hzero : g1 * ky1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
        (sol.x3 t) (sol.y3 t)
      + g2 * ky2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
        (sol.x3 t) (sol.y3 t)
      + g3 * ky3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
        (sol.x3 t) (sol.y3 t) = 0 := by
    have e12 := sol.hd12 t
    have e13 := sol.hd13 t
    have e23 := sol.hd23 t
    simp only [kx1, kx2, kx3, ky1, ky2, ky3]
    field_simp
    ring
  rw [hzero] at hsum
  exact hsum

theorem Q_screw_conserved (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ) :
    Qvortex g1 g2 g3 (sol.y1 s) (sol.y2 s) (sol.y3 s)
      = Qvortex g1 g2 g3 (sol.y1 t) (sol.y2 t) (sol.y3 t) := by
  refine const_of_deriv_zero (fun u => Q_screw_deriv p g1 g2 g3 sol u) s t

/-! ### угловой импульс I сохраняется -/

theorem I_screw_deriv (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (t : ℝ) :
    HasDerivAt (fun s => Ivortex g1 g2 g3 (sol.x1 s) (sol.y1 s)
      (sol.x2 s) (sol.y2 s) (sol.x3 s) (sol.y3 s)) 0 t := by
  have sq1 : HasDerivAt (fun s => sol.x1 s * sol.x1 s + sol.y1 s * sol.y1 s)
      (kx1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t) * sol.x1 t
        + sol.x1 t * kx1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
      + (ky1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t) * sol.y1 t
        + sol.y1 t * ky1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t)
          (sol.y3 t))) t :=
    ((sol.hx1 t).mul (sol.hx1 t)).add ((sol.hy1 t).mul (sol.hy1 t))
  have sq2 : HasDerivAt (fun s => sol.x2 s * sol.x2 s + sol.y2 s * sol.y2 s)
      (kx2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t) * sol.x2 t
        + sol.x2 t * kx2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
      + (ky2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t) * sol.y2 t
        + sol.y2 t * ky2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t)
          (sol.y3 t))) t :=
    ((sol.hx2 t).mul (sol.hx2 t)).add ((sol.hy2 t).mul (sol.hy2 t))
  have sq3 : HasDerivAt (fun s => sol.x3 s * sol.x3 s + sol.y3 s * sol.y3 s)
      (kx3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t) * sol.x3 t
        + sol.x3 t * kx3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
      + (ky3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t) * sol.y3 t
        + sol.y3 t * ky3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t)
          (sol.y3 t))) t :=
    ((sol.hx3 t).mul (sol.hx3 t)).add ((sol.hy3 t).mul (sol.hy3 t))
  have v1 := deriv_mul_const_left sq1 (c := g1)
  have v2 := deriv_mul_const_left sq2 (c := g2)
  have v3 := deriv_mul_const_left sq3 (c := g3)
  have hsum := (v1.add v2).add v3
  have hzero : g1 * (kx1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
        (sol.x3 t) (sol.y3 t) * sol.x1 t + sol.x1 t * kx1 g1 g2 g3 (sol.x1 t) (sol.y1 t)
          (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
        + (ky1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
          * sol.y1 t + sol.y1 t * ky1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
            (sol.x3 t) (sol.y3 t)))
      + g2 * (kx2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
        * sol.x2 t + sol.x2 t * kx2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
          (sol.x3 t) (sol.y3 t)
        + (ky2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
          * sol.y2 t + sol.y2 t * ky2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
            (sol.x3 t) (sol.y3 t)))
      + g3 * (kx3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
        * sol.x3 t + sol.x3 t * kx3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
          (sol.x3 t) (sol.y3 t)
        + (ky3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
          * sol.y3 t + sol.y3 t * ky3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
            (sol.x3 t) (sol.y3 t))) = 0 := by
    have e12 := sol.hd12 t
    have e13 := sol.hd13 t
    have e23 := sol.hd23 t
    simp only [kx1, kx2, kx3, ky1, ky2, ky3]
    field_simp
    ring
  rw [hzero] at hsum
  exact deriv_congr hsum fun s => by unfold Ivortex; ring

theorem I_screw_conserved (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ) :
    Ivortex g1 g2 g3 (sol.x1 s) (sol.y1 s) (sol.x2 s) (sol.y2 s) (sol.x3 s) (sol.y3 s)
      = Ivortex g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
        (sol.x3 t) (sol.y3 t) := by
  refine const_of_deriv_zero (fun u => I_screw_deriv p g1 g2 g3 sol u) s t

/-! ### гамильтониан H сохраняется -/

/-- Дифференцирование логарифма расстояния: d/dt ln r(t) =
((Δx)(Δẋ) + (Δy)(Δẏ))/r². -/
private theorem deriv_log_dist {a b c d : ℝ → ℝ} {a' b' c' d' t : ℝ}
    (ha : HasDerivAt a a' t) (hb : HasDerivAt b b' t)
    (hc : HasDerivAt c c' t) (hd : HasDerivAt d d' t)
    (hne : d2 (a t) (b t) (c t) (d t) ≠ 0) :
    HasDerivAt (fun s => Real.log (vortexDist (a s) (b s) (c s) (d s)))
      (((a t - c t) * (a' - c') + (b t - d t) * (b' - d'))
        / d2 (a t) (b t) (c t) (d t)) t := by
  have hpos : (0:ℝ) < d2 (a t) (b t) (c t) (d t) := by
    have hle : (0:ℝ) ≤ d2 (a t) (b t) (c t) (d t) := by
      unfold d2
      positivity
    rcases lt_or_eq_of_le hle with h | h
    · exact h
    · exact absurd h.symm hne
  have hsq : Real.sqrt (d2 (a t) (b t) (c t) (d t)) ≠ 0 := by
    intro h0
    exact hne (by rw [← Real.sq_sqrt hpos.le, h0]; ring)
  have hsubx := ha.sub hc
  have hsuby := hb.sub hd
  have hsqx := hsubx.mul hsubx
  have hsqy := hsuby.mul hsuby
  have hq := hsqx.add hsqy
  have hq2 : HasDerivAt (fun s => d2 (a s) (b s) (c s) (d s))
      ((a' - c') * (a t - c t) + (a t - c t) * (a' - c')
        + ((b' - d') * (b t - d t) + (b t - d t) * (b' - d'))) t :=
    deriv_congr hq fun s => by unfold d2; ring
  have hcomp : HasDerivAt (Real.log ∘ Real.sqrt)
      ((Real.sqrt (d2 (a t) (b t) (c t) (d t)))⁻¹
        * (1 / (2 * Real.sqrt (d2 (a t) (b t) (c t) (d t)))))
      (d2 (a t) (b t) (c t) (d t)) := by
    exact HasDerivAt.comp (𝕜 := ℝ) (d2 (a t) (b t) (c t) (d t))
      (Real.hasDerivAt_log hsq) (Real.hasDerivAt_sqrt hne)
  have hfinal : HasDerivAt ((Real.log ∘ Real.sqrt) ∘ fun s => d2 (a s) (b s) (c s) (d s))
      (((Real.sqrt (d2 (a t) (b t) (c t) (d t)))⁻¹
        * (1 / (2 * Real.sqrt (d2 (a t) (b t) (c t) (d t))))) *
        ((a' - c') * (a t - c t) + (a t - c t) * (a' - c')
          + ((b' - d') * (b t - d t) + (b t - d t) * (b' - d')))) t := by
    exact HasDerivAt.comp (𝕜 := ℝ) t hcomp hq2
  refine deriv_congr (hfinal.congr_deriv ?_) fun s => rfl
  have hsqD : (Real.sqrt (d2 (a t) (b t) (c t) (d t))) ^ 2
      = d2 (a t) (b t) (c t) (d t) := Real.sq_sqrt hpos.le
  field_simp [hsqD]
  linear_combination (-2) * (a' * a t - a' * c t - c' * a t + c' * c t
    + b' * b t - b' * d t - d' * b t + d' * d t) * hsqD

theorem H_screw_deriv (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (t : ℝ) :
    HasDerivAt (fun s => Hvortex g1 g2 g3 (sol.x1 s) (sol.y1 s) (sol.x2 s) (sol.y2 s)
      (sol.x3 s) (sol.y3 s)) 0 t := by
  have hA := deriv_log_dist (sol.hx1 t) (sol.hy1 t) (sol.hx2 t) (sol.hy2 t) (sol.hd12 t)
  have hB := deriv_log_dist (sol.hx1 t) (sol.hy1 t) (sol.hx3 t) (sol.hy3 t) (sol.hd13 t)
  have hC := deriv_log_dist (sol.hx2 t) (sol.hy2 t) (sol.hx3 t) (sol.hy3 t) (sol.hd23 t)
  have vA := deriv_mul_const_left hA (c := g1 * g2)
  have vB := deriv_mul_const_left hB (c := g1 * g3)
  have vC := deriv_mul_const_left hC (c := g2 * g3)
  have hInner := (vA.add vB).add vC
  have hOuter := deriv_mul_const_left hInner (c := -(1 / (2 * Real.pi)))
  have hzero : -(1 / (2 * Real.pi)) * (g1 * g2 * (((sol.x1 t - sol.x2 t)
        * (kx1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
          - kx2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t))
        + (sol.y1 t - sol.y2 t) * (ky1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
          (sol.x3 t) (sol.y3 t) - ky2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
            (sol.x3 t) (sol.y3 t)))
        / d2 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t))
      + g1 * g3 * (((sol.x1 t - sol.x3 t)
        * (kx1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
          - kx3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t))
        + (sol.y1 t - sol.y3 t) * (ky1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
          (sol.x3 t) (sol.y3 t) - ky3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
            (sol.x3 t) (sol.y3 t)))
        / d2 (sol.x1 t) (sol.y1 t) (sol.x3 t) (sol.y3 t))
      + g2 * g3 * (((sol.x2 t - sol.x3 t)
        * (kx2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
          - kx3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t))
        + (sol.y2 t - sol.y3 t) * (ky2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
          (sol.x3 t) (sol.y3 t) - ky3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
            (sol.x3 t) (sol.y3 t)))
        / d2 (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t))) = 0 := by
    have e12 := sol.hd12 t
    have e13 := sol.hd13 t
    have e23 := sol.hd23 t
    simp only [kx1, kx2, kx3, ky1, ky2, ky3]
    field_simp
    ring
  rw [hzero] at hOuter
  exact hOuter

theorem H_screw_conserved (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ) :
    Hvortex g1 g2 g3 (sol.x1 s) (sol.y1 s) (sol.x2 s) (sol.y2 s) (sol.x3 s) (sol.y3 s)
      = Hvortex g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
        (sol.x3 t) (sol.y3 t) := by
  refine const_of_deriv_zero (fun u => H_screw_deriv p g1 g2 g3 sol u) s t

/-! ### интеграл Чаплыгина: алгебраическая форма -/

/-- Алгебраическая форма интеграла Чаплыгина: с гейджем A_θ = 1/r
C_Ch = r²θ̇ − q·r. -/
theorem chaplygin_shape {r thetaDot q : ℝ} (hr : r ≠ 0) :
    r * r * (thetaDot - q * (1 / r)) = r * r * thetaDot - q * r := by
  field_simp
  ring

/-- Нормировка гейджа: (1/r)·r = 1. -/
theorem gauge_inverse {r : ℝ} (hr : r ≠ 0) : 1 / r * r = 1 := by
  field_simp

/-! ## Секция 6 — оценки кирхгофовского поля и осевой скорости -/

/-- Оценка |kx1| через минимальное расстояние. -/
theorem abs_kx1_le (g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin : ℝ)
    (hd12 : dmin ≤ d2 X1 Y1 X2 Y2) (hd13 : dmin ≤ d2 X1 Y1 X3 Y3)
    (hdpos : 0 < dmin) :
    |kx1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ (|g2| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by
  unfold kx1
  rw [neg_mul, abs_neg]
  exact abs_kfield_le g2 g3 (Y1 - Y2) (Y1 - Y3) (d2 X1 Y1 X2 Y2) (d2 X1 Y1 X3 Y3) dmin
    hd12 hd13 hdpos (abs_dy_le_sqrt X1 Y1 X2 Y2) (abs_dy_le_sqrt X1 Y1 X3 Y3)
    (lt_of_lt_of_le hdpos hd12) (lt_of_lt_of_le hdpos hd13)

/-- Оценка |ky1| через минимальное расстояние. -/
theorem abs_ky1_le (g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin : ℝ)
    (hd12 : dmin ≤ d2 X1 Y1 X2 Y2) (hd13 : dmin ≤ d2 X1 Y1 X3 Y3)
    (hdpos : 0 < dmin) :
    |ky1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ (|g2| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by
  unfold ky1
  exact abs_kfield_le g2 g3 (X1 - X2) (X1 - X3) (d2 X1 Y1 X2 Y2) (d2 X1 Y1 X3 Y3) dmin
    hd12 hd13 hdpos (abs_dx_le_sqrt X1 Y1 X2 Y2) (abs_dx_le_sqrt X1 Y1 X3 Y3)
    (lt_of_lt_of_le hdpos hd12) (lt_of_lt_of_le hdpos hd13)

/-- Оценка |kx2| через минимальное расстояние. -/
theorem abs_kx2_le (g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin : ℝ)
    (hd12 : dmin ≤ d2 X1 Y1 X2 Y2) (hd23 : dmin ≤ d2 X2 Y2 X3 Y3)
    (hdpos : 0 < dmin) :
    |kx2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ (|g1| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by
  unfold kx2
  rw [neg_mul, abs_neg]
  exact abs_kfield_le g1 g3 (Y2 - Y1) (Y2 - Y3) (d2 X1 Y1 X2 Y2) (d2 X2 Y2 X3 Y3) dmin
    hd12 hd23 hdpos
    (by have hdp := abs_dy_le_sqrt X1 Y1 X2 Y2; rw [abs_sub_comm] at hdp; exact hdp)
    (abs_dy_le_sqrt X2 Y2 X3 Y3)
    (lt_of_lt_of_le hdpos hd12) (lt_of_lt_of_le hdpos hd23)

/-- Оценка |ky2| через минимальное расстояние. -/
theorem abs_ky2_le (g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin : ℝ)
    (hd12 : dmin ≤ d2 X1 Y1 X2 Y2) (hd23 : dmin ≤ d2 X2 Y2 X3 Y3)
    (hdpos : 0 < dmin) :
    |ky2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ (|g1| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by
  unfold ky2
  exact abs_kfield_le g1 g3 (X2 - X1) (X2 - X3) (d2 X1 Y1 X2 Y2) (d2 X2 Y2 X3 Y3) dmin
    hd12 hd23 hdpos
    (by have hdp := abs_dx_le_sqrt X1 Y1 X2 Y2; rw [abs_sub_comm] at hdp; exact hdp)
    (abs_dx_le_sqrt X2 Y2 X3 Y3)
    (lt_of_lt_of_le hdpos hd12) (lt_of_lt_of_le hdpos hd23)

/-- Оценка |kx3| через минимальное расстояние. -/
theorem abs_kx3_le (g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin : ℝ)
    (hd13 : dmin ≤ d2 X1 Y1 X3 Y3) (hd23 : dmin ≤ d2 X2 Y2 X3 Y3)
    (hdpos : 0 < dmin) :
    |kx3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ (|g1| + |g2|) / (2 * Real.pi * Real.sqrt dmin) := by
  unfold kx3
  rw [neg_mul, abs_neg]
  exact abs_kfield_le g1 g2 (Y3 - Y1) (Y3 - Y2) (d2 X1 Y1 X3 Y3) (d2 X2 Y2 X3 Y3) dmin
    hd13 hd23 hdpos
    (by have hdp := abs_dy_le_sqrt X1 Y1 X3 Y3; rw [abs_sub_comm] at hdp; exact hdp)
    (by have hdp := abs_dy_le_sqrt X2 Y2 X3 Y3; rw [abs_sub_comm] at hdp; exact hdp)
    (lt_of_lt_of_le hdpos hd13) (lt_of_lt_of_le hdpos hd23)

/-- Оценка |ky3| через минимальное расстояние. -/
theorem abs_ky3_le (g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin : ℝ)
    (hd13 : dmin ≤ d2 X1 Y1 X3 Y3) (hd23 : dmin ≤ d2 X2 Y2 X3 Y3)
    (hdpos : 0 < dmin) :
    |ky3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ (|g1| + |g2|) / (2 * Real.pi * Real.sqrt dmin) := by
  unfold ky3
  exact abs_kfield_le g1 g2 (X3 - X1) (X3 - X2) (d2 X1 Y1 X3 Y3) (d2 X2 Y2 X3 Y3) dmin
    hd13 hd23 hdpos
    (by have hdp := abs_dx_le_sqrt X1 Y1 X3 Y3; rw [abs_sub_comm] at hdp; exact hdp)
    (by have hdp := abs_dx_le_sqrt X2 Y2 X3 Y3; rw [abs_sub_comm] at hdp; exact hdp)
    (lt_of_lt_of_le hdpos hd13) (lt_of_lt_of_le hdpos hd23)

/-- ★ Поточечная оценка осевой скорости вихря 1: |sz1| ≤
|p|·(|g2|+|g3|)/(π·ρ_min·√d_min) при ρ_min² ≤ x₁²+y₁² и d_min ≤ всех
попарных расстояниях. -/
theorem sz1_abs_le (p g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 ρmin dmin : ℝ)
    (hρ : ρmin ^ 2 ≤ X1 ^ 2 + Y1 ^ 2) (hρminpos : 0 < ρmin)
    (hd12 : dmin ≤ d2 X1 Y1 X2 Y2) (hd13 : dmin ≤ d2 X1 Y1 X3 Y3)
    (hd23 : dmin ≤ d2 X2 Y2 X3 Y3) (hdpos : 0 < dmin) :
    |sz1 p g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ |p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin := by
  have hsumpos : 0 < X1 ^ 2 + Y1 ^ 2 := lt_of_lt_of_le (pow_pos hρminpos 2) hρ
  have hX1 : |X1| ≤ Real.sqrt (X1 ^ 2 + Y1 ^ 2) := by
    rw [← Real.sqrt_sq_eq_abs]
    exact Real.sqrt_le_sqrt (by linarith [sq_nonneg X1, sq_nonneg Y1])
  have hY1 : |Y1| ≤ Real.sqrt (X1 ^ 2 + Y1 ^ 2) := by
    rw [← Real.sqrt_sq_eq_abs]
    exact Real.sqrt_le_sqrt (by linarith [sq_nonneg X1, sq_nonneg Y1])
  have hkx := abs_kx1_le g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin hd12 hd13 hdpos
  have hky := abs_ky1_le g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin hd12 hd13 hdpos
  have hρminle : ρmin ≤ Real.sqrt (X1 ^ 2 + Y1 ^ 2) := by
    rw [← Real.sqrt_sq hρminpos.le]
    exact Real.sqrt_le_sqrt hρ
  have hS : |X1 * ky1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y1 * kx1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ Real.sqrt (X1 ^ 2 + Y1 ^ 2)
        * (|ky1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| + |kx1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|) := by
    have t1 := abs_sub (X1 * ky1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3)
      (Y1 * kx1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3)
    rw [abs_mul, abs_mul] at t1
    have m1 : |X1| * |ky1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
        ≤ Real.sqrt (X1 ^ 2 + Y1 ^ 2) * |ky1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| :=
      mul_le_mul_of_nonneg_right hX1 (abs_nonneg _)
    have m2 : |Y1| * |kx1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
        ≤ Real.sqrt (X1 ^ 2 + Y1 ^ 2) * |kx1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| :=
      mul_le_mul_of_nonneg_right hY1 (abs_nonneg _)
    linarith [t1, m1, m2]
  have hrho : 0 < Real.sqrt (X1 ^ 2 + Y1 ^ 2) := Real.sqrt_pos.mpr hsumpos
  have hpi : (0:ℝ) < 2 * Real.pi := by positivity
  have hsd : (0:ℝ) < Real.sqrt dmin := Real.sqrt_pos.mpr hdpos
  have hSg : |ky1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| + |kx1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ (|g2| + |g3|) / (Real.pi * Real.sqrt dmin) := by
    have hfrac : (|g2| + |g3|) / (Real.pi * Real.sqrt dmin)
        = 2 * ((|g2| + |g3|) / (2 * Real.pi * Real.sqrt dmin)) := by
      field_simp [ne_of_gt hpi, ne_of_gt hsd]
      ring
    linarith [hky, hkx, hfrac]
  unfold sz1 omegaPlane
  have hcore := sz_core_le p (X1 * ky1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y1 * kx1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3) (X1 ^ 2 + Y1 ^ 2)
    (Real.sqrt (X1 ^ 2 + Y1 ^ 2)) ρmin
    ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin))
    (le_trans hS (mul_le_mul_of_nonneg_left hSg (le_of_lt hrho)))
    (div_nonneg (add_nonneg (abs_nonneg _) (abs_nonneg _)) (by positivity))
    (Real.sq_sqrt hsumpos.le) hrho hρminpos hρminle
  have hconv : |p * ((X1 * ky1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y1 * kx1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3) / (X1 ^ 2 + Y1 ^ 2))|
      = |p * (X1 * ky1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y1 * kx1 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3) / (X1 ^ 2 + Y1 ^ 2)| := by
    rw [mul_div_assoc]
  rw [hconv]
  exact hcore

/-- ★ Поточечная оценка осевой скорости вихря 2. -/
theorem sz2_abs_le (p g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 ρmin dmin : ℝ)
    (hρ : ρmin ^ 2 ≤ X2 ^ 2 + Y2 ^ 2) (hρminpos : 0 < ρmin)
    (hd12 : dmin ≤ d2 X1 Y1 X2 Y2) (hd13 : dmin ≤ d2 X1 Y1 X3 Y3)
    (hd23 : dmin ≤ d2 X2 Y2 X3 Y3) (hdpos : 0 < dmin) :
    |sz2 p g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ |p| * ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin := by
  have hsumpos : 0 < X2 ^ 2 + Y2 ^ 2 := lt_of_lt_of_le (pow_pos hρminpos 2) hρ
  have hX2 : |X2| ≤ Real.sqrt (X2 ^ 2 + Y2 ^ 2) := by
    rw [← Real.sqrt_sq_eq_abs]
    exact Real.sqrt_le_sqrt (by linarith [sq_nonneg X2, sq_nonneg Y2])
  have hY2 : |Y2| ≤ Real.sqrt (X2 ^ 2 + Y2 ^ 2) := by
    rw [← Real.sqrt_sq_eq_abs]
    exact Real.sqrt_le_sqrt (by linarith [sq_nonneg X2, sq_nonneg Y2])
  have hkx := abs_kx2_le g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin hd12 hd23 hdpos
  have hky := abs_ky2_le g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin hd12 hd23 hdpos
  have hρminle : ρmin ≤ Real.sqrt (X2 ^ 2 + Y2 ^ 2) := by
    rw [← Real.sqrt_sq hρminpos.le]
    exact Real.sqrt_le_sqrt hρ
  have hS : |X2 * ky2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y2 * kx2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ Real.sqrt (X2 ^ 2 + Y2 ^ 2)
        * (|ky2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| + |kx2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|) := by
    have t1 := abs_sub (X2 * ky2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3)
      (Y2 * kx2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3)
    rw [abs_mul, abs_mul] at t1
    have m1 : |X2| * |ky2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
        ≤ Real.sqrt (X2 ^ 2 + Y2 ^ 2) * |ky2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| :=
      mul_le_mul_of_nonneg_right hX2 (abs_nonneg _)
    have m2 : |Y2| * |kx2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
        ≤ Real.sqrt (X2 ^ 2 + Y2 ^ 2) * |kx2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| :=
      mul_le_mul_of_nonneg_right hY2 (abs_nonneg _)
    linarith [t1, m1, m2]
  have hrho : 0 < Real.sqrt (X2 ^ 2 + Y2 ^ 2) := Real.sqrt_pos.mpr hsumpos
  have hpi : (0:ℝ) < 2 * Real.pi := by positivity
  have hsd : (0:ℝ) < Real.sqrt dmin := Real.sqrt_pos.mpr hdpos
  have hSg : |ky2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| + |kx2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ (|g1| + |g3|) / (Real.pi * Real.sqrt dmin) := by
    have hfrac : (|g1| + |g3|) / (Real.pi * Real.sqrt dmin)
        = 2 * ((|g1| + |g3|) / (2 * Real.pi * Real.sqrt dmin)) := by
      field_simp [ne_of_gt hpi, ne_of_gt hsd]
      ring
    linarith [hky, hkx, hfrac]
  unfold sz2 omegaPlane
  have hcore := sz_core_le p (X2 * ky2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y2 * kx2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3) (X2 ^ 2 + Y2 ^ 2)
    (Real.sqrt (X2 ^ 2 + Y2 ^ 2)) ρmin
    ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin))
    (le_trans hS (mul_le_mul_of_nonneg_left hSg (le_of_lt hrho)))
    (div_nonneg (add_nonneg (abs_nonneg _) (abs_nonneg _)) (by positivity))
    (Real.sq_sqrt hsumpos.le) hrho hρminpos hρminle
  have hconv : |p * ((X2 * ky2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y2 * kx2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3) / (X2 ^ 2 + Y2 ^ 2))|
      = |p * (X2 * ky2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y2 * kx2 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3) / (X2 ^ 2 + Y2 ^ 2)| := by
    rw [mul_div_assoc]
  rw [hconv]
  exact hcore

/-- ★ Поточечная оценка осевой скорости вихря 3. -/
theorem sz3_abs_le (p g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 ρmin dmin : ℝ)
    (hρ : ρmin ^ 2 ≤ X3 ^ 2 + Y3 ^ 2) (hρminpos : 0 < ρmin)
    (hd12 : dmin ≤ d2 X1 Y1 X2 Y2) (hd13 : dmin ≤ d2 X1 Y1 X3 Y3)
    (hd23 : dmin ≤ d2 X2 Y2 X3 Y3) (hdpos : 0 < dmin) :
    |sz3 p g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ |p| * ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin)) / ρmin := by
  have hsumpos : 0 < X3 ^ 2 + Y3 ^ 2 := lt_of_lt_of_le (pow_pos hρminpos 2) hρ
  have hX3 : |X3| ≤ Real.sqrt (X3 ^ 2 + Y3 ^ 2) := by
    rw [← Real.sqrt_sq_eq_abs]
    exact Real.sqrt_le_sqrt (by linarith [sq_nonneg X3, sq_nonneg Y3])
  have hY3 : |Y3| ≤ Real.sqrt (X3 ^ 2 + Y3 ^ 2) := by
    rw [← Real.sqrt_sq_eq_abs]
    exact Real.sqrt_le_sqrt (by linarith [sq_nonneg X3, sq_nonneg Y3])
  have hkx := abs_kx3_le g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin hd13 hd23 hdpos
  have hky := abs_ky3_le g1 g2 g3 X1 Y1 X2 Y2 X3 Y3 dmin hd13 hd23 hdpos
  have hρminle : ρmin ≤ Real.sqrt (X3 ^ 2 + Y3 ^ 2) := by
    rw [← Real.sqrt_sq hρminpos.le]
    exact Real.sqrt_le_sqrt hρ
  have hS : |X3 * ky3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y3 * kx3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ Real.sqrt (X3 ^ 2 + Y3 ^ 2)
        * (|ky3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| + |kx3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|) := by
    have t1 := abs_sub (X3 * ky3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3)
      (Y3 * kx3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3)
    rw [abs_mul, abs_mul] at t1
    have m1 : |X3| * |ky3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
        ≤ Real.sqrt (X3 ^ 2 + Y3 ^ 2) * |ky3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| :=
      mul_le_mul_of_nonneg_right hX3 (abs_nonneg _)
    have m2 : |Y3| * |kx3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
        ≤ Real.sqrt (X3 ^ 2 + Y3 ^ 2) * |kx3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| :=
      mul_le_mul_of_nonneg_right hY3 (abs_nonneg _)
    linarith [t1, m1, m2]
  have hrho : 0 < Real.sqrt (X3 ^ 2 + Y3 ^ 2) := Real.sqrt_pos.mpr hsumpos
  have hpi : (0:ℝ) < 2 * Real.pi := by positivity
  have hsd : (0:ℝ) < Real.sqrt dmin := Real.sqrt_pos.mpr hdpos
  have hSg : |ky3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3| + |kx3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3|
      ≤ (|g1| + |g2|) / (Real.pi * Real.sqrt dmin) := by
    have hfrac : (|g1| + |g2|) / (Real.pi * Real.sqrt dmin)
        = 2 * ((|g1| + |g2|) / (2 * Real.pi * Real.sqrt dmin)) := by
      field_simp [ne_of_gt hpi, ne_of_gt hsd]
      ring
    linarith [hky, hkx, hfrac]
  unfold sz3 omegaPlane
  have hcore := sz_core_le p (X3 * ky3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y3 * kx3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3) (X3 ^ 2 + Y3 ^ 2)
    (Real.sqrt (X3 ^ 2 + Y3 ^ 2)) ρmin
    ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin))
    (le_trans hS (mul_le_mul_of_nonneg_left hSg (le_of_lt hrho)))
    (div_nonneg (add_nonneg (abs_nonneg _) (abs_nonneg _)) (by positivity))
    (Real.sq_sqrt hsumpos.le) hrho hρminpos hρminle
  have hconv : |p * ((X3 * ky3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y3 * kx3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3) / (X3 ^ 2 + Y3 ^ 2))|
      = |p * (X3 * ky3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3
      - Y3 * kx3 g1 g2 g3 X1 Y1 X2 Y2 X3 Y3) / (X3 ^ 2 + Y3 ^ 2)| := by
    rw [mul_div_assoc]
  rw [hconv]
  exact hcore

/-! ## Секция 7 — аксиальное удержание -/

/-- Непрерывность осевой скорости вихря 1 вдоль решения. -/
private theorem cont_sz1 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) :
    Continuous (fun t => sz1 p g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
      (sol.x3 t) (sol.y3 t)) := by
  have hx1d : Differentiable ℝ sol.x1 := fun u => (sol.hx1 u).differentiableAt
  have hx1c : Continuous sol.x1 := hx1d.continuous
  have hy1d : Differentiable ℝ sol.y1 := fun u => (sol.hy1 u).differentiableAt
  have hy1c : Continuous sol.y1 := hy1d.continuous
  have hx2d : Differentiable ℝ sol.x2 := fun u => (sol.hx2 u).differentiableAt
  have hx2c : Continuous sol.x2 := hx2d.continuous
  have hy2d : Differentiable ℝ sol.y2 := fun u => (sol.hy2 u).differentiableAt
  have hy2c : Continuous sol.y2 := hy2d.continuous
  have hx3d : Differentiable ℝ sol.x3 := fun u => (sol.hx3 u).differentiableAt
  have hx3c : Continuous sol.x3 := hx3d.continuous
  have hy3d : Differentiable ℝ sol.y3 := fun u => (sol.hy3 u).differentiableAt
  have hy3c : Continuous sol.y3 := hy3d.continuous
  have c12 : Continuous (fun t => d2 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)) := by
    show Continuous (fun t => (sol.x1 t - sol.x2 t) ^ 2 + (sol.y1 t - sol.y2 t) ^ 2)
    exact ((hx1c.sub hx2c).pow 2).add ((hy1c.sub hy2c).pow 2)
  have c13 : Continuous (fun t => d2 (sol.x1 t) (sol.y1 t) (sol.x3 t) (sol.y3 t)) := by
    show Continuous (fun t => (sol.x1 t - sol.x3 t) ^ 2 + (sol.y1 t - sol.y3 t) ^ 2)
    exact ((hx1c.sub hx3c).pow 2).add ((hy1c.sub hy3c).pow 2)
  have ckx1 : Continuous (fun t => kx1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t)
      (sol.y2 t) (sol.x3 t) (sol.y3 t)) := by
    show Continuous (fun t => -(1 / (2 * Real.pi)) *
      (g2 * (sol.y1 t - sol.y2 t) / d2 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
      + g3 * (sol.y1 t - sol.y3 t) / d2 (sol.x1 t) (sol.y1 t) (sol.x3 t) (sol.y3 t)))
    exact Continuous.mul continuous_const (Continuous.add
      (Continuous.div (continuous_const.mul (hy1c.sub hy2c)) c12 (fun t => sol.hd12 t))
      (Continuous.div (continuous_const.mul (hy1c.sub hy3c)) c13 (fun t => sol.hd13 t)))
  have cky1 : Continuous (fun t => ky1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t)
      (sol.y2 t) (sol.x3 t) (sol.y3 t)) := by
    show Continuous (fun t => (1 / (2 * Real.pi)) *
      (g2 * (sol.x1 t - sol.x2 t) / d2 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
      + g3 * (sol.x1 t - sol.x3 t) / d2 (sol.x1 t) (sol.y1 t) (sol.x3 t) (sol.y3 t)))
    exact Continuous.mul continuous_const (Continuous.add
      (Continuous.div (continuous_const.mul (hx1c.sub hx2c)) c12 (fun t => sol.hd12 t))
      (Continuous.div (continuous_const.mul (hx1c.sub hx3c)) c13 (fun t => sol.hd13 t)))
  show Continuous (fun t => p *
    ((sol.x1 t * ky1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
      - sol.y1 t * kx1 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t))
      / (sol.x1 t ^ 2 + sol.y1 t ^ 2)))
  exact Continuous.mul continuous_const (Continuous.div
    ((hx1c.mul cky1).sub (hy1c.mul ckx1))
    ((hx1c.pow 2).add (hy1c.pow 2))
    (fun t => sol.hr1 t))

/-- Непрерывность осевой скорости вихря 2 вдоль решения. -/
private theorem cont_sz2 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) :
    Continuous (fun t => sz2 p g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
      (sol.x3 t) (sol.y3 t)) := by
  have hx1d : Differentiable ℝ sol.x1 := fun u => (sol.hx1 u).differentiableAt
  have hx1c : Continuous sol.x1 := hx1d.continuous
  have hy1d : Differentiable ℝ sol.y1 := fun u => (sol.hy1 u).differentiableAt
  have hy1c : Continuous sol.y1 := hy1d.continuous
  have hx2d : Differentiable ℝ sol.x2 := fun u => (sol.hx2 u).differentiableAt
  have hx2c : Continuous sol.x2 := hx2d.continuous
  have hy2d : Differentiable ℝ sol.y2 := fun u => (sol.hy2 u).differentiableAt
  have hy2c : Continuous sol.y2 := hy2d.continuous
  have hx3d : Differentiable ℝ sol.x3 := fun u => (sol.hx3 u).differentiableAt
  have hx3c : Continuous sol.x3 := hx3d.continuous
  have hy3d : Differentiable ℝ sol.y3 := fun u => (sol.hy3 u).differentiableAt
  have hy3c : Continuous sol.y3 := hy3d.continuous
  have c12 : Continuous (fun t => d2 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)) := by
    show Continuous (fun t => (sol.x1 t - sol.x2 t) ^ 2 + (sol.y1 t - sol.y2 t) ^ 2)
    exact ((hx1c.sub hx2c).pow 2).add ((hy1c.sub hy2c).pow 2)
  have c23 : Continuous (fun t => d2 (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)) := by
    show Continuous (fun t => (sol.x2 t - sol.x3 t) ^ 2 + (sol.y2 t - sol.y3 t) ^ 2)
    exact ((hx2c.sub hx3c).pow 2).add ((hy2c.sub hy3c).pow 2)
  have ckx2 : Continuous (fun t => kx2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t)
      (sol.y2 t) (sol.x3 t) (sol.y3 t)) := by
    show Continuous (fun t => -(1 / (2 * Real.pi)) *
      (g1 * (sol.y2 t - sol.y1 t) / d2 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
      + g3 * (sol.y2 t - sol.y3 t) / d2 (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)))
    exact Continuous.mul continuous_const (Continuous.add
      (Continuous.div (continuous_const.mul (hy2c.sub hy1c)) c12 (fun t => sol.hd12 t))
      (Continuous.div (continuous_const.mul (hy2c.sub hy3c)) c23 (fun t => sol.hd23 t)))
  have cky2 : Continuous (fun t => ky2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t)
      (sol.y2 t) (sol.x3 t) (sol.y3 t)) := by
    show Continuous (fun t => (1 / (2 * Real.pi)) *
      (g1 * (sol.x2 t - sol.x1 t) / d2 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
      + g3 * (sol.x2 t - sol.x3 t) / d2 (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)))
    exact Continuous.mul continuous_const (Continuous.add
      (Continuous.div (continuous_const.mul (hx2c.sub hx1c)) c12 (fun t => sol.hd12 t))
      (Continuous.div (continuous_const.mul (hx2c.sub hx3c)) c23 (fun t => sol.hd23 t)))
  show Continuous (fun t => p *
    ((sol.x2 t * ky2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
      - sol.y2 t * kx2 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t))
      / (sol.x2 t ^ 2 + sol.y2 t ^ 2)))
  exact Continuous.mul continuous_const (Continuous.div
    ((hx2c.mul cky2).sub (hy2c.mul ckx2))
    ((hx2c.pow 2).add (hy2c.pow 2))
    (fun t => sol.hr2 t))

/-- Непрерывность осевой скорости вихря 3 вдоль решения. -/
private theorem cont_sz3 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) :
    Continuous (fun t => sz3 p g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t)
      (sol.x3 t) (sol.y3 t)) := by
  have hx1d : Differentiable ℝ sol.x1 := fun u => (sol.hx1 u).differentiableAt
  have hx1c : Continuous sol.x1 := hx1d.continuous
  have hy1d : Differentiable ℝ sol.y1 := fun u => (sol.hy1 u).differentiableAt
  have hy1c : Continuous sol.y1 := hy1d.continuous
  have hx2d : Differentiable ℝ sol.x2 := fun u => (sol.hx2 u).differentiableAt
  have hx2c : Continuous sol.x2 := hx2d.continuous
  have hy2d : Differentiable ℝ sol.y2 := fun u => (sol.hy2 u).differentiableAt
  have hy2c : Continuous sol.y2 := hy2d.continuous
  have hx3d : Differentiable ℝ sol.x3 := fun u => (sol.hx3 u).differentiableAt
  have hx3c : Continuous sol.x3 := hx3d.continuous
  have hy3d : Differentiable ℝ sol.y3 := fun u => (sol.hy3 u).differentiableAt
  have hy3c : Continuous sol.y3 := hy3d.continuous
  have c13 : Continuous (fun t => d2 (sol.x1 t) (sol.y1 t) (sol.x3 t) (sol.y3 t)) := by
    show Continuous (fun t => (sol.x1 t - sol.x3 t) ^ 2 + (sol.y1 t - sol.y3 t) ^ 2)
    exact ((hx1c.sub hx3c).pow 2).add ((hy1c.sub hy3c).pow 2)
  have c23 : Continuous (fun t => d2 (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)) := by
    show Continuous (fun t => (sol.x2 t - sol.x3 t) ^ 2 + (sol.y2 t - sol.y3 t) ^ 2)
    exact ((hx2c.sub hx3c).pow 2).add ((hy2c.sub hy3c).pow 2)
  have ckx3 : Continuous (fun t => kx3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t)
      (sol.y2 t) (sol.x3 t) (sol.y3 t)) := by
    show Continuous (fun t => -(1 / (2 * Real.pi)) *
      (g1 * (sol.y3 t - sol.y1 t) / d2 (sol.x1 t) (sol.y1 t) (sol.x3 t) (sol.y3 t)
      + g2 * (sol.y3 t - sol.y2 t) / d2 (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)))
    exact Continuous.mul continuous_const (Continuous.add
      (Continuous.div (continuous_const.mul (hy3c.sub hy1c)) c13 (fun t => sol.hd13 t))
      (Continuous.div (continuous_const.mul (hy3c.sub hy2c)) c23 (fun t => sol.hd23 t)))
  have cky3 : Continuous (fun t => ky3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t)
      (sol.y2 t) (sol.x3 t) (sol.y3 t)) := by
    show Continuous (fun t => (1 / (2 * Real.pi)) *
      (g1 * (sol.x3 t - sol.x1 t) / d2 (sol.x1 t) (sol.y1 t) (sol.x3 t) (sol.y3 t)
      + g2 * (sol.x3 t - sol.x2 t) / d2 (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)))
    exact Continuous.mul continuous_const (Continuous.add
      (Continuous.div (continuous_const.mul (hx3c.sub hx1c)) c13 (fun t => sol.hd13 t))
      (Continuous.div (continuous_const.mul (hx3c.sub hx2c)) c23 (fun t => sol.hd23 t)))
  show Continuous (fun t => p *
    ((sol.x3 t * ky3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t)
      - sol.y3 t * kx3 g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t))
      / (sol.x3 t ^ 2 + sol.y3 t ^ 2)))
  exact Continuous.mul continuous_const (Continuous.div
    ((hx3c.mul cky3).sub (hy3c.mul ckx3))
    ((hx3c.pow 2).add (hy3c.pow 2))
    (fun t => sol.hr3 t))

/-- ★ АКСИАЛЬНОЕ УДЕРЖАНИЕ (вихрь 1): пока плоская проекция вихря 1
остаётся вне круга радиуса ρ_min и попарные расстояния не меньше d_min,
осевой дрейф за время T ограничен:
|z₁(T) − z₁(0)| ≤ (|p|·(|g2|+|g3|)/(π·ρ_min·√d_min))·T.
Ось не может убежать, пока плоская конфигурация невырождена. -/
theorem axial_confinement_1 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (T ρmin dmin : ℝ)
    (hT : 0 ≤ T) (hρminpos : 0 < ρmin) (hdminpos : 0 < dmin)
    (hannulus : ∀ u : ℝ, 0 ≤ u → u ≤ T →
      ρmin ^ 2 ≤ sol.x1 u ^ 2 + sol.y1 u ^ 2
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)
      ∧ dmin ≤ d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    |sol.z1 T - sol.z1 0|
      ≤ (|p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin) * T := by
  have hcont := cont_sz1 p g1 g2 g3 sol
  have hint : IntervalIntegrable (fun u => sz1 p g1 g2 g3 (sol.x1 u) (sol.y1 u)
      (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) MeasureTheory.volume 0 T :=
    hcont.intervalIntegrable 0 T
  have hbound : ∀ u : ℝ, 0 ≤ u → u ≤ T → |sz1 p g1 g2 g3 (sol.x1 u) (sol.y1 u)
      (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)|
      ≤ |p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin := by
    intro u hu1 hu2
    obtain ⟨hA, hB, hC, hD⟩ := hannulus u hu1 hu2
    exact sz1_abs_le p g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
      (sol.x3 u) (sol.y3 u) ρmin dmin hA hρminpos hB hC hD hdminpos
  exact abs_sub_le_of_deriv_bound T (|p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin)
    hT sol.hz1 hint hbound

/-- ★ АКСИАЛЬНОЕ УДЕРЖАНИЕ (вихрь 2). -/
theorem axial_confinement_2 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (T ρmin dmin : ℝ)
    (hT : 0 ≤ T) (hρminpos : 0 < ρmin) (hdminpos : 0 < dmin)
    (hannulus : ∀ u : ℝ, 0 ≤ u → u ≤ T →
      ρmin ^ 2 ≤ sol.x2 u ^ 2 + sol.y2 u ^ 2
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)
      ∧ dmin ≤ d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    |sol.z2 T - sol.z2 0|
      ≤ (|p| * ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin) * T := by
  have hcont := cont_sz2 p g1 g2 g3 sol
  have hint : IntervalIntegrable (fun u => sz2 p g1 g2 g3 (sol.x1 u) (sol.y1 u)
      (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) MeasureTheory.volume 0 T :=
    hcont.intervalIntegrable 0 T
  have hbound : ∀ u : ℝ, 0 ≤ u → u ≤ T → |sz2 p g1 g2 g3 (sol.x1 u) (sol.y1 u)
      (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)|
      ≤ |p| * ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin := by
    intro u hu1 hu2
    obtain ⟨hA, hB, hC, hD⟩ := hannulus u hu1 hu2
    exact sz2_abs_le p g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
      (sol.x3 u) (sol.y3 u) ρmin dmin hA hρminpos hB hC hD hdminpos
  exact abs_sub_le_of_deriv_bound T (|p| * ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin)
    hT sol.hz2 hint hbound

/-- ★ АКСИАЛЬНОЕ УДЕРЖАНИЕ (вихрь 3). -/
theorem axial_confinement_3 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (T ρmin dmin : ℝ)
    (hT : 0 ≤ T) (hρminpos : 0 < ρmin) (hdminpos : 0 < dmin)
    (hannulus : ∀ u : ℝ, 0 ≤ u → u ≤ T →
      ρmin ^ 2 ≤ sol.x3 u ^ 2 + sol.y3 u ^ 2
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)
      ∧ dmin ≤ d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    |sol.z3 T - sol.z3 0|
      ≤ (|p| * ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin)) / ρmin) * T := by
  have hcont := cont_sz3 p g1 g2 g3 sol
  have hint : IntervalIntegrable (fun u => sz3 p g1 g2 g3 (sol.x1 u) (sol.y1 u)
      (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) MeasureTheory.volume 0 T :=
    hcont.intervalIntegrable 0 T
  have hbound : ∀ u : ℝ, 0 ≤ u → u ≤ T → |sz3 p g1 g2 g3 (sol.x1 u) (sol.y1 u)
      (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)|
      ≤ |p| * ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin)) / ρmin := by
    intro u hu1 hu2
    obtain ⟨hA, hB, hC, hD⟩ := hannulus u hu1 hu2
    exact sz3_abs_le p g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
      (sol.x3 u) (sol.y3 u) ρmin dmin hA hρminpos hB hC hD hdminpos
  exact abs_sub_le_of_deriv_bound T (|p| * ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin)) / ρmin)
    hT sol.hz3 hint hbound

end Screw3D
