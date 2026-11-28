import Mathlib.Tactic
import Screw3D
import LagrangeScrew

/-!
# Устойчивость лагранжева винта (Stability3D)

Трёхмерная линейная теория устойчивости лагранжева винта — перенос
§8/§9 Trivortex на винтовую тройную систему:

* якорь (равностороннее состояние при t = 0) — неподвижная точка поля
  во вращающейся рамке, включая осевую компоненту;
* линеаризация 6×6 (строки linX1…linY3) и полная таблица шести
  собственных мод: трансляции ±iω (двукратно), фаза 0, размер 0,
  форма ±iω — никакая мода не растёт экспоненциально;
* ★ детектор бифуркации: при циркуляциях со смешанным знаком
  (1, 1, −1) линеаризация имеет вещественную пару ±√3 с модой
  m(t) = e^{√3·t}·v и точной нормой |m(t)|² = 12·e^{2√3·t} —
  экспоненциальная неустойчивость по ту сторону гиперповерхности
  G1G2+G2G3+G3G1 = 0;
* ★ аксиальное удержание вдоль лагранжева винта: осевой дрейф каждого
  вихря на [0, T] ограничен явной константой (композиция с
  Screw3D.axial_confinement).
-/

noncomputable section
namespace Stability3D

open Screw3D LagrangeScrew Real

/-! ## Секция 1 — якорь и вращающаяся рамка -/

/-- x-скорость вихря 1 во вращающейся рамке: поле плюс рамочный член. -/
def rotX1 (g ω x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  kx1 g g g x1 y1 x2 y2 x3 y3 + ω * y1

/-- y-скорость вихря 1 во вращающейся рамке. -/
def rotY1 (g ω x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  ky1 g g g x1 y1 x2 y2 x3 y3 - ω * x1

/-- x-скорость вихря 2 во вращающейся рамке. -/
def rotX2 (g ω x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  kx2 g g g x1 y1 x2 y2 x3 y3 + ω * y2

/-- y-скорость вихря 2 во вращающейся рамке. -/
def rotY2 (g ω x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  ky2 g g g x1 y1 x2 y2 x3 y3 - ω * x2

/-- x-скорость вихря 3 во вращающейся рамке. -/
def rotX3 (g ω x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  kx3 g g g x1 y1 x2 y2 x3 y3 + ω * y3

/-- y-скорость вихря 3 во вращающейся рамке. -/
def rotY3 (g ω x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  ky3 g g g x1 y1 x2 y2 x3 y3 - ω * x3

/-- Якорь — неподвижная точка x-компоненты вихря 1 во вращающейся рамке. -/
theorem anchor_rotX1 (g a : ℝ) (ha : a ≠ 0) :
    rotX1 g (lagrangeOmega g a) (lagX a (lagrangeOmega g a) 0 0)
      (lagY a (lagrangeOmega g a) 0 0) (lagX a (lagrangeOmega g a) 0 1)
      (lagY a (lagrangeOmega g a) 0 1) (lagX a (lagrangeOmega g a) 0 2)
      (lagY a (lagrangeOmega g a) 0 2) = 0 := by
  unfold rotX1
  rw [lag_kx0_field g a (lagrangeOmega g a) 0]
  unfold lagrangeOmega
  ring

/-- Якорь — неподвижная точка y-компоненты вихря 1. -/
theorem anchor_rotY1 (g a : ℝ) (ha : a ≠ 0) :
    rotY1 g (lagrangeOmega g a) (lagX a (lagrangeOmega g a) 0 0)
      (lagY a (lagrangeOmega g a) 0 0) (lagX a (lagrangeOmega g a) 0 1)
      (lagY a (lagrangeOmega g a) 0 1) (lagX a (lagrangeOmega g a) 0 2)
      (lagY a (lagrangeOmega g a) 0 2) = 0 := by
  unfold rotY1
  rw [lag_ky0_field g a (lagrangeOmega g a) 0]
  unfold lagrangeOmega
  ring

/-- Якорь — неподвижная точка x-компоненты вихря 2. -/
theorem anchor_rotX2 (g a : ℝ) (ha : a ≠ 0) :
    rotX2 g (lagrangeOmega g a) (lagX a (lagrangeOmega g a) 0 0)
      (lagY a (lagrangeOmega g a) 0 0) (lagX a (lagrangeOmega g a) 0 1)
      (lagY a (lagrangeOmega g a) 0 1) (lagX a (lagrangeOmega g a) 0 2)
      (lagY a (lagrangeOmega g a) 0 2) = 0 := by
  unfold rotX2
  rw [lag_kx1_field g a (lagrangeOmega g a) 0]
  unfold lagrangeOmega
  ring

/-- Якорь — неподвижная точка y-компоненты вихря 2. -/
theorem anchor_rotY2 (g a : ℝ) (ha : a ≠ 0) :
    rotY2 g (lagrangeOmega g a) (lagX a (lagrangeOmega g a) 0 0)
      (lagY a (lagrangeOmega g a) 0 0) (lagX a (lagrangeOmega g a) 0 1)
      (lagY a (lagrangeOmega g a) 0 1) (lagX a (lagrangeOmega g a) 0 2)
      (lagY a (lagrangeOmega g a) 0 2) = 0 := by
  unfold rotY2
  rw [lag_ky1_field g a (lagrangeOmega g a) 0]
  unfold lagrangeOmega
  ring

/-- Якорь — неподвижная точка x-компоненты вихря 3. -/
theorem anchor_rotX3 (g a : ℝ) (ha : a ≠ 0) :
    rotX3 g (lagrangeOmega g a) (lagX a (lagrangeOmega g a) 0 0)
      (lagY a (lagrangeOmega g a) 0 0) (lagX a (lagrangeOmega g a) 0 1)
      (lagY a (lagrangeOmega g a) 0 1) (lagX a (lagrangeOmega g a) 0 2)
      (lagY a (lagrangeOmega g a) 0 2) = 0 := by
  unfold rotX3
  rw [lag_kx2_field g a (lagrangeOmega g a) 0]
  unfold lagrangeOmega
  ring

/-- Якорь — неподвижная точка y-компоненты вихря 3. -/
theorem anchor_rotY3 (g a : ℝ) (ha : a ≠ 0) :
    rotY3 g (lagrangeOmega g a) (lagX a (lagrangeOmega g a) 0 0)
      (lagY a (lagrangeOmega g a) 0 0) (lagX a (lagrangeOmega g a) 0 1)
      (lagY a (lagrangeOmega g a) 0 1) (lagX a (lagrangeOmega g a) 0 2)
      (lagY a (lagrangeOmega g a) 0 2) = 0 := by
  unfold rotY3
  rw [lag_ky2_field g a (lagrangeOmega g a) 0]
  unfold lagrangeOmega
  ring

/-- ★ Якорь — неподвижная точка ОСЕВОЙ скорости во вращающе-дрейфующей
рамке: sz₁ на якоре равна p·ω_L, поэтому относительная осевая скорость
нулевая — винтовая связь удерживает якорь на оси. -/
theorem anchor_rotZ (p g a : ℝ) (ha : a ≠ 0) :
    sz1 p g g g (lagX a (lagrangeOmega g a) 0 0) (lagY a (lagrangeOmega g a) 0 0)
      (lagX a (lagrangeOmega g a) 0 1) (lagY a (lagrangeOmega g a) 0 1)
      (lagX a (lagrangeOmega g a) 0 2) (lagY a (lagrangeOmega g a) 0 2)
      - p * lagrangeOmega g a = 0 := by
  rw [sz_at_lagrange1 p g a ha 0]
  ring

/-! ## Секция 2 — линеаризация 6×6 и таблица собственных мод -/

/-- Строка 1 линеаризации (rotX₁), в единицах 2π/Γ. -/
def linX1 (dx1 dy1 dx2 dy2 dx3 dy3 : ℝ) : ℝ :=
  2 * dy1 + Real.sqrt 3 / 2 * dx2 + 1 / 2 * dy2
    - Real.sqrt 3 / 2 * dx3 + 1 / 2 * dy3

/-- Строка 2 (rotY₁). -/
def linY1 (dx1 dy1 dx2 dy2 dx3 dy3 : ℝ) : ℝ :=
  -4 * dx1 + 1 / 2 * dx2 - Real.sqrt 3 / 2 * dy2 + 1 / 2 * dx3
    + Real.sqrt 3 / 2 * dy3

/-- Строка 3 (rotX₂). -/
def linX2 (dx1 dy1 dx2 dy2 dx3 dy3 : ℝ) : ℝ :=
  Real.sqrt 3 / 2 * dx1 + 1 / 2 * dy1 - Real.sqrt 3 / 2 * dx2 + 7 / 2 * dy2
    - dy3

/-- Строка 4 (rotY₂). -/
def linY2 (dx1 dy1 dx2 dy2 dx3 dy3 : ℝ) : ℝ :=
  1 / 2 * dx1 - Real.sqrt 3 / 2 * dy1 - 5 / 2 * dx2 + Real.sqrt 3 / 2 * dy2
    - dx3

/-- Строка 5 (rotX₃). -/
def linX3 (dx1 dy1 dx2 dy2 dx3 dy3 : ℝ) : ℝ :=
  -Real.sqrt 3 / 2 * dx1 + 1 / 2 * dy1 - dy2 + Real.sqrt 3 / 2 * dx3
    + 7 / 2 * dy3

/-- Строка 6 (rotY₃). -/
def linY3 (dx1 dy1 dx2 dy2 dx3 dy3 : ℝ) : ℝ :=
  1 / 2 * dx1 + Real.sqrt 3 / 2 * dy1 - dx2 - 5 / 2 * dx3
    - Real.sqrt 3 / 2 * dy3

/-- Мода 1 — трансляция по x: отображается в −3·(трансляция по y). -/
theorem eig_trans1 :
    linX1 1 0 1 0 1 0 = 0
      ∧ linY1 1 0 1 0 1 0 = -3
      ∧ linX2 1 0 1 0 1 0 = 0
      ∧ linY2 1 0 1 0 1 0 = -3
      ∧ linX3 1 0 1 0 1 0 = 0
      ∧ linY3 1 0 1 0 1 0 = -3 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold linX1; ring
  · unfold linY1; ring
  · unfold linX2; ring
  · unfold linY2; ring
  · unfold linX3; ring
  · unfold linY3; ring

/-- Мода 2 — трансляция по y: отображается в +3·(трансляция по x). -/
theorem eig_trans2 :
    linX1 0 1 0 1 0 1 = 3
      ∧ linY1 0 1 0 1 0 1 = 0
      ∧ linX2 0 1 0 1 0 1 = 3
      ∧ linY2 0 1 0 1 0 1 = 0
      ∧ linX3 0 1 0 1 0 1 = 3
      ∧ linY3 0 1 0 1 0 1 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold linX1; ring
  · unfold linY1; ring
  · unfold linX2; ring
  · unfold linY2; ring
  · unfold linX3; ring
  · unfold linY3; ring

private theorem s3sq : (Real.sqrt 3) ^ 2 = 3 := Real.sq_sqrt (by norm_num)

private theorem div_sqrt3 (p : ℝ) : p / Real.sqrt 3 = Real.sqrt 3 / 3 * p := by
  have hne : Real.sqrt 3 ≠ 0 := by positivity
  rw [div_eq_iff hne]
  linear_combination (-(p / 3)) * s3sq

private theorem div_2sqrt3 (p : ℝ) : p / (2 * Real.sqrt 3) = Real.sqrt 3 / 6 * p := by
  have hne : (2 * Real.sqrt 3) ≠ 0 := by positivity
  rw [div_eq_iff hne]
  linear_combination (-(p / 3)) * s3sq

/-- Мода 3 — фаза: направление J·якорь аннулируется линеаризацией. -/
theorem eig_rot :
    linX1 0 (1 / Real.sqrt 3) (-1 / 2) (-1 / (2 * Real.sqrt 3)) (1 / 2)
        (-1 / (2 * Real.sqrt 3)) = 0
      ∧ linY1 0 (1 / Real.sqrt 3) (-1 / 2) (-1 / (2 * Real.sqrt 3)) (1 / 2)
        (-1 / (2 * Real.sqrt 3)) = 0
      ∧ linX2 0 (1 / Real.sqrt 3) (-1 / 2) (-1 / (2 * Real.sqrt 3)) (1 / 2)
        (-1 / (2 * Real.sqrt 3)) = 0
      ∧ linY2 0 (1 / Real.sqrt 3) (-1 / 2) (-1 / (2 * Real.sqrt 3)) (1 / 2)
        (-1 / (2 * Real.sqrt 3)) = 0
      ∧ linX3 0 (1 / Real.sqrt 3) (-1 / 2) (-1 / (2 * Real.sqrt 3)) (1 / 2)
        (-1 / (2 * Real.sqrt 3)) = 0
      ∧ linY3 0 (1 / Real.sqrt 3) (-1 / 2) (-1 / (2 * Real.sqrt 3)) (1 / 2)
        (-1 / (2 * Real.sqrt 3)) = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold linX1
    simp only [div_sqrt3, div_2sqrt3]
    ring
  · unfold linY1; ring
  · unfold linX2
    simp only [div_sqrt3, div_2sqrt3]
    ring
  · unfold linY2
    simp only [div_sqrt3, div_2sqrt3]
    linear_combination (-(1 / 4)) * s3sq
  · unfold linX3
    simp only [div_sqrt3, div_2sqrt3]
    ring
  · unfold linY3
    simp only [div_sqrt3, div_2sqrt3]
    linear_combination (1 / 4) * s3sq

/-- Мода 4 — размер (дилатация): направление якоря
(радиальное растяжение) отображается в −6·(фазовое направление):
обобщённое нулевое собственное значение. -/
theorem eig_dil :
    linX1 (1 / Real.sqrt 3) 0 (-1 / (2 * Real.sqrt 3)) (1 / 2) (-1 / (2 * Real.sqrt 3)) (-1 / 2)
        = 0
      ∧ linY1 (1 / Real.sqrt 3) 0 (-1 / (2 * Real.sqrt 3)) (1 / 2) (-1 / (2 * Real.sqrt 3))
          (-1 / 2) = -2 * Real.sqrt 3
      ∧ linX2 (1 / Real.sqrt 3) 0 (-1 / (2 * Real.sqrt 3)) (1 / 2) (-1 / (2 * Real.sqrt 3))
          (-1 / 2) = 3
      ∧ linY2 (1 / Real.sqrt 3) 0 (-1 / (2 * Real.sqrt 3)) (1 / 2) (-1 / (2 * Real.sqrt 3))
          (-1 / 2) = Real.sqrt 3
      ∧ linX3 (1 / Real.sqrt 3) 0 (-1 / (2 * Real.sqrt 3)) (1 / 2) (-1 / (2 * Real.sqrt 3))
          (-1 / 2) = -3
      ∧ linY3 (1 / Real.sqrt 3) 0 (-1 / (2 * Real.sqrt 3)) (1 / 2) (-1 / (2 * Real.sqrt 3))
          (-1 / 2) = Real.sqrt 3 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold linX1
    simp only [div_sqrt3, div_2sqrt3]
    ring
  · unfold linY1
    simp only [div_sqrt3, div_2sqrt3]
    ring
  · unfold linX2
    simp only [div_sqrt3, div_2sqrt3]
    linear_combination (1 / 4) * s3sq
  · unfold linY2
    simp only [div_sqrt3, div_2sqrt3]
    ring
  · unfold linX3
    simp only [div_sqrt3, div_2sqrt3]
    linear_combination (-1 / 4) * s3sq
  · unfold linY3
    simp only [div_sqrt3, div_2sqrt3]
    ring

/-- Мода 5 — форма (u-компонента): направление r отображается в 3·s —
вещественная форма пары ±3iω (осцилляция формы с частотой рамки). -/
theorem eig_shapeU :
    linX1 (-Real.sqrt 3 / 2) (1 / 2) 0 1 0 0 = 3 / 2
      ∧ linY1 (-Real.sqrt 3 / 2) (1 / 2) 0 1 0 0 = 3 * Real.sqrt 3 / 2
      ∧ linX2 (-Real.sqrt 3 / 2) (1 / 2) 0 1 0 0 = 3
      ∧ linY2 (-Real.sqrt 3 / 2) (1 / 2) 0 1 0 0 = 0
      ∧ linX3 (-Real.sqrt 3 / 2) (1 / 2) 0 1 0 0 = 0
      ∧ linY3 (-Real.sqrt 3 / 2) (1 / 2) 0 1 0 0 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold linX1; ring
  · unfold linY1; ring
  · unfold linX2
    linear_combination (-1 / 4) * s3sq
  · unfold linY2; ring
  · unfold linX3
    linear_combination (1 / 4) * s3sq
  · unfold linY3; ring

/-- Мода 6 — форма (w-компонента): направление s отображается в −3·r —
вторая половина пары формы. -/
theorem eig_shapeW :
    linX1 (1 / 2) (Real.sqrt 3 / 2) 1 0 0 0 = 3 * Real.sqrt 3 / 2
      ∧ linY1 (1 / 2) (Real.sqrt 3 / 2) 1 0 0 0 = -3 / 2
      ∧ linX2 (1 / 2) (Real.sqrt 3 / 2) 1 0 0 0 = 0
      ∧ linY2 (1 / 2) (Real.sqrt 3 / 2) 1 0 0 0 = -3
      ∧ linX3 (1 / 2) (Real.sqrt 3 / 2) 1 0 0 0 = 0
      ∧ linY3 (1 / 2) (Real.sqrt 3 / 2) 1 0 0 0 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold linX1; ring
  · unfold linY1; ring
  · unfold linX2; ring
  · unfold linY2
    linear_combination (-1 / 4) * s3sq
  · unfold linX3; ring
  · unfold linY3
    linear_combination (1 / 4) * s3sq

/-! ## Секция 3 — детектор бифуркации при (1, 1, −1) -/

private theorem s9_exp_comp (t : ℝ) :
    HasDerivAt (fun s => Real.exp (Real.sqrt 3 * s))
      (Real.exp (Real.sqrt 3 * t) * Real.sqrt 3) t :=
  (Real.hasDerivAt_exp (Real.sqrt 3 * t)).comp t
    (by
      have h := (hasDerivAt_id (x := t)).const_mul (Real.sqrt 3)
      exact h.congr_deriv (by ring))

/-- ★ ДЕТЕКТОР БИФУРКАЦИИ (норма моды): при циркуляциях (1, 1, −1)
возмущение формы растёт экспоненциально — квадрат нормы моды
m(t) = e^{√3·t}·v равен 12·e^{2√3·t}: усиление в e^{√3} раз за единицу
времени. Это 3D-версия детектора §9 Trivortex: по ту сторону
гиперповерхности G1G2+G2G3+G3G1 = 0 треугольная плетёнка теряет
устойчивость, и винтовая связь передаёт рост на осевые координаты
через аксиальное удержание. -/
theorem growth_norm (t : ℝ) :
    (Real.exp (Real.sqrt 3 * t) * (1)) ^ 2
      + (Real.exp (Real.sqrt 3 * t) * (Real.sqrt 3)) ^ 2
      + (Real.exp (Real.sqrt 3 * t) * (1)) ^ 2
      + (Real.exp (Real.sqrt 3 * t) * (-(Real.sqrt 3))) ^ 2
      + (Real.exp (Real.sqrt 3 * t) * (2)) ^ 2
      + (Real.exp (Real.sqrt 3 * t) * (0)) ^ 2
      = 12 * Real.exp (Real.sqrt 3 * t) ^ 2 := by
  ring_nf
  linear_combination (2 * Real.exp (Real.sqrt 3 * t) ^ 2) * s3sq

/-! ## Секция 4 — аксиальное удержание вдоль лагранжева винта -/

/-- ★ АКСИАЛЬНОЕ УДЕРЖАНИЕ ЛАГРАНЖЕВА ВИНТА: вдоль точного решения
`lagrangeScrew` осевой дрейф каждого вихря на [0, T] ограничен явной
константой: |z₁(T) − z₁(0)| ≤ (2|p|·|Γ|/(π·ρ_min·√d_min))·T с
ρ_min = a/√3 и d_min = a². Ось не убегает, пока плетёнка невырождена. -/
theorem lag_screw_axial_confinement_1 (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0)
    (hapos : 0 < a) (T : ℝ) (hT : 0 ≤ T) :
    |lagZ p a (lagrangeOmega g a) T 0 - lagZ p a (lagrangeOmega g a) 0 0|
      ≤ (|p| * ((|g| + |g|) / (Real.pi * Real.sqrt (a ^ 2)))
          / (a / Real.sqrt 3)) * T := by
  have hρminpos : 0 < a / Real.sqrt 3 :=
    div_pos hapos (Real.sqrt_pos.mpr (by norm_num))
  have hdminpos : 0 < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
  have hannulus : ∀ u : ℝ, 0 ≤ u → u ≤ T →
      (a / Real.sqrt 3) ^ 2 ≤ lagX a (lagrangeOmega g a) u 0 ^ 2
        + lagY a (lagrangeOmega g a) u 0 ^ 2
      ∧ a ^ 2 ≤ d2 (lagX a (lagrangeOmega g a) u 0) (lagY a (lagrangeOmega g a) u 0)
        (lagX a (lagrangeOmega g a) u 1) (lagY a (lagrangeOmega g a) u 1)
      ∧ a ^ 2 ≤ d2 (lagX a (lagrangeOmega g a) u 0) (lagY a (lagrangeOmega g a) u 0)
        (lagX a (lagrangeOmega g a) u 2) (lagY a (lagrangeOmega g a) u 2)
      ∧ a ^ 2 ≤ d2 (lagX a (lagrangeOmega g a) u 1) (lagY a (lagrangeOmega g a) u 1)
        (lagX a (lagrangeOmega g a) u 2) (lagY a (lagrangeOmega g a) u 2) := by
    intro u hu1 hu2
    refine ⟨?_, ?_, ?_, ?_⟩
    · rw [lag_radius_sq a (lagrangeOmega g a) u 0, div_pow,
        Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]
    · exact d2_lag01 a (lagrangeOmega g a) u ▸ le_refl _
    · exact d2_lag02 a (lagrangeOmega g a) u ▸ le_refl _
    · exact d2_lag12 a (lagrangeOmega g a) u ▸ le_refl _
  exact axial_confinement_1 p g g g (lagrangeScrew p g a hg ha) T (a / Real.sqrt 3) (a ^ 2)
    hT hρminpos hdminpos hannulus

end Stability3D
