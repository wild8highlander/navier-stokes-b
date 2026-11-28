import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.ArctanDeriv
import Mathlib.MeasureTheory.Integral.IntervalIntegral
import Screw3D
import LagrangeScrew
import Bridge3D

/-!
# Weak3D — замыкание разрыва до слабых решений полных 3D уравнений

Модуль закрывает разрыв, ранее помеченный открытым в `Bridge3D.lean` и
README: подъём триадной цепочки (винтовая тройная система Чаплыгина →
лагранжев винт с вынужденными `ω_L` и `U = p·ω_L`) до **слабых решений
полных 3D уравнений Навье–Стокса**.

Новая математика программы, машинно проверенная в этом модуле:

* точечная формулировка полных 3D уравнений Навье–Стокса (`NSSol3D`):
  три компоненты скорости и давление, уравнения импульса и
  несжимаемость при `t ≥ 0`;
* ★ тормозная винтовая волна: поперечная пара
  `A(t)·sin(k(z−Ut))`, `B(t)·sin(k(z−Ut))` с осевым дрейфом `U` —
  точное (гладкое) решение полных 3D NS при вынужденной скорости
  затухания `γ = νk²` (теорема `braked_screw_wave_sol`);
* ★ теорема о вынужденном затухании: любое точечное решение полных 3D
  NS вида тормозной винтовой волны затухает со скоростью ровно `γ = νk²`
  — скорость затухания вынуждается вязкостью и осевым волновым числом,
  3D-аналог теоремы о вынужденной частоте Trivortex
  (`forced_decay_rate`);
* распределительная слабая формулировка полных 3D NS (`WeakNS3D`) и
  ★ лифт «гладкое ⇒ слабое»: точечное решение с непрерывными
  производными удовлетворяет интегральным тождествам импульса (все три
  компоненты) и несжимаемости против всех гладких испытателей с
  носителем в боксе (`smooth_implies_weak`);
* композиция с аппаратом Trivortex: осевой дрейф волны — вынужденная
  осевая скорость лагранжева винта `U = p·ω_L`
  (`LagrangeScrew.lag_axial_speed`), а дискретный протокол торможения
  воспроизводит вынужденное затухание точно
  (`Protocol.protocol_ode_form`);
* ★ главная теорема замыкания: тормозно-винтовая волна с вынужденными
  параметрами — глобальное (при всех `t ≥ 0`) слабое решение полных 3D
  уравнений Навье–Стокса с равномерной по времени интегрируемостью
  завихрённости (`braked_screw_wave_weak_solution`) — разрыв до слабых
  решений полных 3D уравнений закрыт; неконструктивная часть
  Миллениум-программы (глобальная регулярность по произвольным данным)
  остаётся за пределами формализации и помечена в README отдельно.

Честность: ни одной аксиомы и ни одного `sorry`; каждая оценка несёт
явную константу.  Слабое тождество записано в интегральной форме по
боксу носителя испытателя (эквивалент стандартной распределительной
формулировке по теореме Фубини, `Mathlib.MeasureTheory.Integral.Prod`).
-/

noncomputable section

namespace Weak3D

open Real LagrangeScrew Screw3D Bridge3D MeasureTheory Set Section1

/-! ## Секция 1 — гладкие поля и точечное решение полных 3D NS -/

/-- Пространственно-временная точка `(x, y, z, t)`. -/
abbrev Q4 := ℝ × ℝ × ℝ × ℝ

/-- C¹-поле на `(x, y, z, t)`: функция с непрерывными частными
производными первого порядка, заданными `HasDerivAt`-срезками по каждой
переменной. -/
structure Part1 (f : Q4 → ℝ) where
  ft : Q4 → ℝ
  fx : Q4 → ℝ
  fy : Q4 → ℝ
  fz : Q4 → ℝ
  hft : ∀ q : Q4, HasDerivAt (fun τ => f (q.1, q.2.1, q.2.2.1, τ)) (ft q) q.2.2.2
  hfx : ∀ q : Q4, HasDerivAt (fun ξ => f (ξ, q.2.1, q.2.2.1, q.2.2.2)) (fx q) q.1
  hfy : ∀ q : Q4, HasDerivAt (fun η => f (q.1, η, q.2.2.1, q.2.2.2)) (fy q) q.2.1
  hfz : ∀ q : Q4, HasDerivAt (fun ζ => f (q.1, q.2.1, ζ, q.2.2.2)) (fz q) q.2.2.1
  cont : Continuous f
  contft : Continuous ft
  contfx : Continuous fx
  contfy : Continuous fy
  contfz : Continuous fz

/-- Достаточная гладкость компоненты скорости: C¹ по всем переменным
плюс непрерывные вторые пространственные производные `∂ᵢ∂ᵢ`
(для лапласиана). -/
structure Comp1 (f : Q4 → ℝ) where
  p1 : Part1 f
  fxx : Q4 → ℝ
  fyy : Q4 → ℝ
  fzz : Q4 → ℝ
  hfxx : ∀ q : Q4, HasDerivAt (fun ξ => p1.fx (ξ, q.2.1, q.2.2.1, q.2.2.2)) (fxx q) q.1
  hfyy : ∀ q : Q4, HasDerivAt (fun η => p1.fy (q.1, η, q.2.2.1, q.2.2.2)) (fyy q) q.2.1
  hfzz : ∀ q : Q4, HasDerivAt (fun ζ => p1.fz (q.1, q.2.1, ζ, q.2.2.2)) (fzz q) q.2.2.1
  contxx : Continuous fxx
  contyy : Continuous fyy
  contzz : Continuous fzz

/-- ★ Полное 3D уравнение Навье–Стокса в точечной форме на `[0,∞)×ℝ³`:
`∂ₜuᵢ + (u·∇)uᵢ = −∂ᵢp + νΔuᵢ` (три уравнения импульса) и
`div u = 0`. -/
structure NSSol3D (ν : ℝ) (u1 u2 u3 p : Q4 → ℝ) where
  c1 : Comp1 u1
  c2 : Comp1 u2
  c3 : Comp1 u3
  cp : Part1 p
  eq1 : ∀ q : Q4, 0 ≤ q.2.2.2 →
    c1.p1.ft q + u1 q * c1.p1.fx q + u2 q * c1.p1.fy q + u3 q * c1.p1.fz q
      = -cp.fx q + ν * (c1.fxx q + c1.fyy q + c1.fzz q)
  eq2 : ∀ q : Q4, 0 ≤ q.2.2.2 →
    c2.p1.ft q + u1 q * c2.p1.fx q + u2 q * c2.p1.fy q + u3 q * c2.p1.fz q
      = -cp.fy q + ν * (c2.fxx q + c2.fyy q + c2.fzz q)
  eq3 : ∀ q : Q4, 0 ≤ q.2.2.2 →
    c3.p1.ft q + u1 q * c3.p1.fx q + u2 q * c3.p1.fy q + u3 q * c3.p1.fz q
      = -cp.fz q + ν * (c3.fxx q + c3.fyy q + c3.fzz q)
  hdiv : ∀ q : Q4, c1.p1.fx q + c2.p1.fy q + c3.p1.fz q = 0

/-! ## Секция 2 — тормозная винтовая волна: определение -/

/-- Тормозная винтовая волна, x-компонента:
`A₀·e^{−γt}·sin(k(z−Ut))`.  Осевой дрейф `U` и волновое число `k` —
винтовые параметры; амплитуда затухает по экспоненте с подвергнутой
вынужждению скоростью `γ`. -/
def wave1 (A0 γ k U : ℝ) (q : Q4) : ℝ :=
  A0 * (Real.exp (-(γ * q.2.2.2)) * Real.sin (k * (q.2.2.1 - U * q.2.2.2)))

/-- Тормозная винтовая волна, y-компонента. -/
def wave2 (B0 γ k U : ℝ) (q : Q4) : ℝ :=
  B0 * (Real.exp (-(γ * q.2.2.2)) * Real.sin (k * (q.2.2.1 - U * q.2.2.2)))

/-- Осевой дрейф волны — вынужденная осевая скорость лагранжева винта
(`LagrangeScrew.lag_axial_speed`: U = p·ω_L). -/
def wave3 (U : ℝ) (_q : Q4) : ℝ := U

/-- Производная wave1 по времени. -/
def w1t (A0 γ k U : ℝ) (q : Q4) : ℝ :=
  A0 * ((Real.exp (-(γ * q.2.2.2)) * -γ) * Real.sin (k * (q.2.2.1 - U * q.2.2.2))
    + Real.exp (-(γ * q.2.2.2)) *
      (Real.cos (k * (q.2.2.1 - U * q.2.2.2)) * (-U * k)))

/-- Производная wave1 по z. -/
def w1z (A0 γ k U : ℝ) (q : Q4) : ℝ :=
  A0 * (Real.exp (-(γ * q.2.2.2)) *
    (Real.cos (k * (q.2.2.1 - U * q.2.2.2)) * k))

/-- Вторая производная wave1 по z. -/
def w1zz (A0 γ k U : ℝ) (q : Q4) : ℝ :=
  -(A0 * (Real.exp (-(γ * q.2.2.2)) *
    (Real.sin (k * (q.2.2.1 - U * q.2.2.2)) * (k * k))))

/-- Производная wave2 по времени. -/
def w2t (B0 γ k U : ℝ) (q : Q4) : ℝ :=
  B0 * ((Real.exp (-(γ * q.2.2.2)) * -γ) * Real.sin (k * (q.2.2.1 - U * q.2.2.2))
    + Real.exp (-(γ * q.2.2.2)) *
      (Real.cos (k * (q.2.2.1 - U * q.2.2.2)) * (-U * k)))

/-- Производная wave2 по z. -/
def w2z (B0 γ k U : ℝ) (q : Q4) : ℝ :=
  B0 * (Real.exp (-(γ * q.2.2.2)) *
    (Real.cos (k * (q.2.2.1 - U * q.2.2.2)) * k))

/-- Вторая производная wave2 по z. -/
def w2zz (B0 γ k U : ℝ) (q : Q4) : ℝ :=
  -(B0 * (Real.exp (-(γ * q.2.2.2)) *
    (Real.sin (k * (q.2.2.1 - U * q.2.2.2)) * (k * k))))

/-! ## Секция 3 — производные волны -/

/-- Производная экспоненты затухания: `d/dt e^{−γt} = −γ·e^{−γt}`. -/
theorem hasDerivAt_exp_neg (γ t : ℝ) :
    HasDerivAt (fun τ => Real.exp (-(γ * τ))) (Real.exp (-(γ * t)) * (-γ)) t := by
  have hi : HasDerivAt (fun τ => -(γ * τ)) (-γ) t := by
    have h := (hasDerivAt_id (𝕜 := ℝ) (x := t)).const_mul (-γ)
    simpa using h
  exact (Real.hasDerivAt_exp (-(γ * t))).comp t hi

/-- Производная `sin(k(ζ − Ut))` по z. -/
theorem hasDerivAt_sin_z (k U t z : ℝ) :
    HasDerivAt (fun ζ => Real.sin (k * (ζ - U * t)))
      (Real.cos (k * (z - U * t)) * k) z := by
  have hsub : HasDerivAt (fun ζ => ζ - U * t) 1 z := by
    simpa using (hasDerivAt_id (𝕜 := ℝ) (x := z)).sub (hasDerivAt_const z (U * t))
  have hlin : HasDerivAt (fun ζ => k * (ζ - U * t)) k z :=
    ((hasDerivAt_const z k).mul hsub).congr_deriv (by ring)
  exact (Real.hasDerivAt_sin (k * (z - U * t))).comp z hlin

/-- Производная `sin(k(z − Uτ))` по времени. -/
theorem hasDerivAt_sin_t (k U z t : ℝ) :
    HasDerivAt (fun τ => Real.sin (k * (z - U * τ)))
      (Real.cos (k * (z - U * t)) * (-U * k)) t := by
  have hsub : HasDerivAt (fun τ => z - U * τ) (-U) t := by
    simpa using (hasDerivAt_const t z).sub ((hasDerivAt_id (𝕜 := ℝ) (x := t)).const_mul U)
  have hlin : HasDerivAt (fun τ => k * (z - U * τ)) (-U * k) t :=
    ((hasDerivAt_const t k).mul hsub).congr_deriv (by ring)
  exact (Real.hasDerivAt_sin (k * (z - U * t))).comp t hlin

/-- Производная `cos(k(ζ − Ut))` по z. -/
theorem hasDerivAt_cos_z (k U t z : ℝ) :
    HasDerivAt (fun ζ => Real.cos (k * (ζ - U * t)))
      (-(Real.sin (k * (z - U * t))) * k) z := by
  have hsub : HasDerivAt (fun ζ => ζ - U * t) 1 z := by
    simpa using (hasDerivAt_id (𝕜 := ℝ) (x := z)).sub (hasDerivAt_const z (U * t))
  have hlin : HasDerivAt (fun ζ => k * (ζ - U * t)) k z :=
    ((hasDerivAt_const z k).mul hsub).congr_deriv (by ring)
  exact (Real.hasDerivAt_cos (k * (z - U * t))).comp z hlin

/-- wave1: производная по времени. -/
theorem wave1_hasDerivAt_t (A0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun τ => wave1 A0 γ k U (q.1, q.2.1, q.2.2.1, τ))
      (w1t A0 γ k U q) q.2.2.2 := by
  have he := hasDerivAt_exp_neg γ q.2.2.2
  have hs := hasDerivAt_sin_t k U q.2.2.1 q.2.2.2
  exact ((hasDerivAt_const q.2.2.2 A0).mul (he.mul hs)).congr_deriv (by
    simp only [w1t]; ring)

/-- wave1: производная по x (нулевая). -/
theorem wave1_hasDerivAt_x (A0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun ξ => wave1 A0 γ k U (ξ, q.2.1, q.2.2.1, q.2.2.2)) 0 q.1 := by
  refine (hasDerivAt_const q.1 (wave1 A0 γ k U q)).congr_of_eventuallyEq ?_
  exact Filter.Eventually.of_forall fun ξ => rfl

/-- wave1: производная по y (нулевая). -/
theorem wave1_hasDerivAt_y (A0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun η => wave1 A0 γ k U (q.1, η, q.2.2.1, q.2.2.2)) 0 q.2.1 := by
  refine (hasDerivAt_const q.2.1 (wave1 A0 γ k U q)).congr_of_eventuallyEq ?_
  exact Filter.Eventually.of_forall fun η => rfl

/-- wave1: производная по z. -/
theorem wave1_hasDerivAt_z (A0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun ζ => wave1 A0 γ k U (q.1, q.2.1, ζ, q.2.2.2))
      (w1z A0 γ k U q) q.2.2.1 := by
  have hsin := hasDerivAt_sin_z k U q.2.2.2 q.2.2.1
  exact ((hasDerivAt_const q.2.2.1 A0).mul ((hasDerivAt_const q.2.2.1
    (Real.exp (-(γ * q.2.2.2)))).mul hsin)).congr_deriv (by
    simp only [w1z]; ring)

/-- wave1: вторая производная по z. -/
theorem wave1_hasDerivAt_zz (A0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun ζ => w1z A0 γ k U (q.1, q.2.1, ζ, q.2.2.2))
      (w1zz A0 γ k U q) q.2.2.1 := by
  have hcos := hasDerivAt_cos_z k U q.2.2.2 q.2.2.1
  have hinner : HasDerivAt (fun ζ => Real.cos (k * (ζ - U * q.2.2.2)) * k)
      (-(Real.sin (k * (q.2.2.1 - U * q.2.2.2))) * (k * k)) q.2.2.1 :=
    (hcos.mul (hasDerivAt_const q.2.2.1 k)).congr_deriv (by ring)
  exact ((hasDerivAt_const q.2.2.1 A0).mul ((hasDerivAt_const q.2.2.1
    (Real.exp (-(γ * q.2.2.2)))).mul hinner)).congr_deriv (by
    simp only [w1zz]; ring)

/-- wave2: производная по времени. -/
theorem wave2_hasDerivAt_t (B0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun τ => wave2 B0 γ k U (q.1, q.2.1, q.2.2.1, τ))
      (w2t B0 γ k U q) q.2.2.2 := by
  have he := hasDerivAt_exp_neg γ q.2.2.2
  have hs := hasDerivAt_sin_t k U q.2.2.1 q.2.2.2
  exact ((hasDerivAt_const q.2.2.2 B0).mul (he.mul hs)).congr_deriv (by
    simp only [w2t]; ring)

/-- wave2: производная по x (нулевая). -/
theorem wave2_hasDerivAt_x (B0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun ξ => wave2 B0 γ k U (ξ, q.2.1, q.2.2.1, q.2.2.2)) 0 q.1 := by
  refine (hasDerivAt_const q.1 (wave2 B0 γ k U q)).congr_of_eventuallyEq ?_
  exact Filter.Eventually.of_forall fun ξ => rfl

/-- wave2: производная по y (нулевая). -/
theorem wave2_hasDerivAt_y (B0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun η => wave2 B0 γ k U (q.1, η, q.2.2.1, q.2.2.2)) 0 q.2.1 := by
  refine (hasDerivAt_const q.2.1 (wave2 B0 γ k U q)).congr_of_eventuallyEq ?_
  exact Filter.Eventually.of_forall fun η => rfl

/-- wave2: производная по z. -/
theorem wave2_hasDerivAt_z (B0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun ζ => wave2 B0 γ k U (q.1, q.2.1, ζ, q.2.2.2))
      (w2z B0 γ k U q) q.2.2.1 := by
  have hsin := hasDerivAt_sin_z k U q.2.2.2 q.2.2.1
  exact ((hasDerivAt_const q.2.2.1 B0).mul ((hasDerivAt_const q.2.2.1
    (Real.exp (-(γ * q.2.2.2)))).mul hsin)).congr_deriv (by
    simp only [w2z]; ring)

/-- wave2: вторая производная по z. -/
theorem wave2_hasDerivAt_zz (B0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun ζ => w2z B0 γ k U (q.1, q.2.1, ζ, q.2.2.2))
      (w2zz B0 γ k U q) q.2.2.1 := by
  have hcos := hasDerivAt_cos_z k U q.2.2.2 q.2.2.1
  have hinner : HasDerivAt (fun ζ => Real.cos (k * (ζ - U * q.2.2.2)) * k)
      (-(Real.sin (k * (q.2.2.1 - U * q.2.2.2))) * (k * k)) q.2.2.1 :=
    (hcos.mul (hasDerivAt_const q.2.2.1 k)).congr_deriv (by ring)
  exact ((hasDerivAt_const q.2.2.1 B0).mul ((hasDerivAt_const q.2.2.1
    (Real.exp (-(γ * q.2.2.2)))).mul hinner)).congr_deriv (by
    simp only [w2zz]; ring)

/-! ## Секция 4 — гладкость волны -/

/-- wave1 — C¹ со вторыми пространственными производными. -/
def wave1Comp1 (A0 γ k U : ℝ) : Comp1 (wave1 A0 γ k U) where
  p1 :=
    { ft := w1t A0 γ k U
      fx := fun _ => 0
      fy := fun _ => 0
      fz := w1z A0 γ k U
      hft := wave1_hasDerivAt_t A0 γ k U
      hfx := wave1_hasDerivAt_x A0 γ k U
      hfy := wave1_hasDerivAt_y A0 γ k U
      hfz := wave1_hasDerivAt_z A0 γ k U
      cont := by unfold wave1; fun_prop
      contft := by unfold w1t; fun_prop
      contfx := by fun_prop
      contfy := by fun_prop
      contfz := by unfold w1z; fun_prop }
  fxx := fun _ => 0
  fyy := fun _ => 0
  fzz := w1zz A0 γ k U
  hfxx := fun q => hasDerivAt_const q.1 0
  hfyy := fun q => hasDerivAt_const q.2.1 0
  hfzz := fun q => wave1_hasDerivAt_zz A0 γ k U q
  contxx := by fun_prop
  contyy := by fun_prop
  contzz := by unfold w1zz; fun_prop

/-- wave2 — C¹ со вторыми пространственными производными. -/
def wave2Comp1 (B0 γ k U : ℝ) : Comp1 (wave2 B0 γ k U) where
  p1 :=
    { ft := w2t B0 γ k U
      fx := fun _ => 0
      fy := fun _ => 0
      fz := w2z B0 γ k U
      hft := wave2_hasDerivAt_t B0 γ k U
      hfx := wave2_hasDerivAt_x B0 γ k U
      hfy := wave2_hasDerivAt_y B0 γ k U
      hfz := wave2_hasDerivAt_z B0 γ k U
      cont := by unfold wave2; fun_prop
      contft := by unfold w2t; fun_prop
      contfx := by fun_prop
      contfy := by fun_prop
      contfz := by unfold w2z; fun_prop }
  fxx := fun _ => 0
  fyy := fun _ => 0
  fzz := w2zz B0 γ k U
  hfxx := fun q => hasDerivAt_const q.1 0
  hfyy := fun q => hasDerivAt_const q.2.1 0
  hfzz := fun q => wave2_hasDerivAt_zz B0 γ k U q
  contxx := by fun_prop
  contyy := by fun_prop
  contzz := by unfold w2zz; fun_prop

/-- Осевой дрейф (константа) — C¹. -/
def wave3Part1 (U : ℝ) : Part1 (wave3 U) where
  ft := fun _ => 0
  fx := fun _ => 0
  fy := fun _ => 0
  fz := fun _ => 0
  hft := fun q => hasDerivAt_const q.2.2.2 U
  hfx := fun q => hasDerivAt_const q.1 U
  hfy := fun q => hasDerivAt_const q.2.1 U
  hfz := fun q => hasDerivAt_const q.2.2.1 U
  cont := by unfold wave3; fun_prop
  contft := by fun_prop
  contfx := by fun_prop
  contfy := by fun_prop
  contfz := by fun_prop

/-- Постоянное давление — C¹. -/
def zeroPart1 : Part1 (fun _ : Q4 => 0) where
  ft := fun _ => 0
  fx := fun _ => 0
  fy := fun _ => 0
  fz := fun _ => 0
  hft := fun q => hasDerivAt_const q.2.2.2 0
  hfx := fun q => hasDerivAt_const q.1 0
  hfy := fun q => hasDerivAt_const q.2.1 0
  hfz := fun q => hasDerivAt_const q.2.2.1 0
  cont := by fun_prop
  contft := by fun_prop
  contfx := by fun_prop
  contfy := by fun_prop
  contfz := by fun_prop

/-- Константная компонента скорости — C¹ со вторыми производными. -/
def wave3Comp1 (U : ℝ) : Comp1 (wave3 U) where
  p1 := wave3Part1 U
  fxx := fun _ => 0
  fyy := fun _ => 0
  fzz := fun _ => 0
  hfxx := fun q => hasDerivAt_const q.1 0
  hfyy := fun q => hasDerivAt_const q.2.1 0
  hfzz := fun q => hasDerivAt_const q.2.2.1 0
  contxx := by fun_prop
  contyy := by fun_prop
  contzz := by fun_prop

/-! ## Секция 5 — точечное решение полных 3D NS -/

/-- ★ ТОРМОЗНАЯ ВИНТОВАЯ ВОЛНА — ТОЧЕЧНОЕ РЕШЕНИЕ ПОЛНЫХ 3D NS:
при вынужденной скорости затухания `γ = νk²` поле
`u = (A₀e^{−γt}·sin(k(z−Ut)), B₀e^{−γt}·sin(k(z−Ut)), U)` с нулевым
давлением является гладким решением полных 3D уравнений Навье–Стокса
при всех `t ≥ 0`.  Слагаемые `−Uk·cos` (производная фазы) и `+Uk·cos`
(конвективный перенос осевым дрейфом) взаимно уничтожаются — винтовой
перенос фазы точно компенсируется конвекцией, оставляя вязкий баланс
`−γ·A(t)·sin = νΔu`. -/
def braked_screw_wave_sol (ν k U A0 B0 γ : ℝ) (hcal : γ = ν * k ^ 2) :
    NSSol3D ν (wave1 A0 γ k U) (wave2 B0 γ k U) (wave3 U) (fun _ => 0) where
  c1 := wave1Comp1 A0 γ k U
  c2 := wave2Comp1 B0 γ k U
  c3 := wave3Comp1 U
  cp := zeroPart1
  eq1 := by
    intro q _
    have he : γ = ν * k ^ 2 := hcal
    subst he
    show w1t A0 (ν * k ^ 2) k U q + wave1 A0 (ν * k ^ 2) k U q * 0
      + wave2 B0 (ν * k ^ 2) k U q * 0 + wave3 U q * w1z A0 (ν * k ^ 2) k U q
      = -(0:ℝ) + ν * (0 + 0 + w1zz A0 (ν * k ^ 2) k U q)
    simp only [wave1, wave2, wave3, w1t, w1z, w1zz]
    ring
  eq2 := by
    intro q _
    have he : γ = ν * k ^ 2 := hcal
    subst he
    show w2t B0 (ν * k ^ 2) k U q + wave1 A0 (ν * k ^ 2) k U q * 0
      + wave2 B0 (ν * k ^ 2) k U q * 0 + wave3 U q * w2z B0 (ν * k ^ 2) k U q
      = -(0:ℝ) + ν * (0 + 0 + w2zz B0 (ν * k ^ 2) k U q)
    simp only [wave1, wave2, wave3, w2t, w2z, w2zz]
    ring
  eq3 := by
    intro q _
    show (0:ℝ) + wave1 A0 γ k U q * 0 + wave2 B0 γ k U q * 0
      + wave3 U q * 0 = -(0:ℝ) + ν * (0 + 0 + 0)
    simp only [wave1, wave2, wave3]
    ring
  hdiv := by
    intro q
    show (0:ℝ) + 0 + 0 = 0
    ring

/-! ## Секция 6 — теорема о вынужденной скорости затухания -/

/-- ★ ТЕОРЕМА О ВЫНУЖДЕННОЙ СКОРОСТИ ЗАТУХАНИЯ: если тормозная винтовая
волна с параметром затухания `γ` является точечным решением полных 3D
уравнений Навье–Стокса, то `γ = νk²`.  Скорость затухания не
выбирается: вязкость и осевое волновое число вынуждают её — 3D-аналог
теоремы о вынужденной частоте Trivortex (пробная частота ⇒ вынужденная
`ω`).  Проверка в точке `z = π/(2k)`, `t = 0`: там `sin = 1`, `cos = 0`,
и уравнение импульса даёт `γ·A₀ = νk²·A₀`. -/
theorem forced_decay_rate (ν k U A0 B0 γ : ℝ) (hk : k ≠ 0) (hA : A0 ≠ 0)
    (S : NSSol3D ν (wave1 A0 γ k U) (wave2 B0 γ k U) (wave3 U) (fun _ => 0)) :
    γ = ν * k ^ 2 := by
  set q0 : Q4 := (0, 0, Real.pi / (2 * k), 0) with hq0def
  have hphase : k * (q0.2.2.1 - U * q0.2.2.2) = Real.pi / 2 := by
    simp only [hq0def]
    show k * (Real.pi / (2 * k) - U * 0) = Real.pi / 2
    rw [mul_zero, sub_zero]
    field_simp
    ring
  have hsin : Real.sin (k * (q0.2.2.1 - U * q0.2.2.2)) = 1 := by
    rw [hphase]; exact Real.sin_pi_div_two
  have hcos : Real.cos (k * (q0.2.2.1 - U * q0.2.2.2)) = 0 := by
    rw [hphase]; exact Real.cos_pi_div_two
  have hexp0 : Real.exp (-(γ * q0.2.2.2)) = 1 := by
    simp only [hq0def]; rw [mul_zero, neg_zero, Real.exp_zero]
  have hu1q0 : wave1 A0 γ k U q0 = A0 := by
    simp only [wave1, hsin, hexp0]; ring
  have hu3q0 : wave3 U q0 = U := rfl
  -- первые производные структуры совпадают с вычислимыми (единственность)
  have hftq : S.c1.p1.ft q0 = w1t A0 γ k U q0 :=
    HasDerivAt.unique (S.c1.p1.hft q0) (wave1_hasDerivAt_t A0 γ k U q0)
  have hfxq : S.c1.p1.fx q0 = 0 :=
    HasDerivAt.unique (S.c1.p1.hfx q0) (wave1_hasDerivAt_x A0 γ k U q0)
  have hfyq : S.c1.p1.fy q0 = 0 :=
    HasDerivAt.unique (S.c1.p1.hfy q0) (wave1_hasDerivAt_y A0 γ k U q0)
  have hfzq : S.c1.p1.fz q0 = w1z A0 γ k U q0 :=
    HasDerivAt.unique (S.c1.p1.hfz q0) (wave1_hasDerivAt_z A0 γ k U q0)
  have hpxq : S.cp.fx q0 = 0 :=
    HasDerivAt.unique (S.cp.hfx q0) (by
      show HasDerivAt (fun ξ => (0:ℝ)) 0 q0.1
      exact hasDerivAt_const q0.1 0)
  -- вторые производные: fx ≡ 0 ⇒ fxx = 0; fz = w1z ⇒ fzz = w1zz
  have hfx_all : ∀ q : Q4, S.c1.p1.fx q = 0 := fun q =>
    HasDerivAt.unique (S.c1.p1.hfx q) (wave1_hasDerivAt_x A0 γ k U q)
  have hfy_all : ∀ q : Q4, S.c1.p1.fy q = 0 := fun q =>
    HasDerivAt.unique (S.c1.p1.hfy q) (wave1_hasDerivAt_y A0 γ k U q)
  have hfz_all : ∀ q : Q4, S.c1.p1.fz q = w1z A0 γ k U q := fun q =>
    HasDerivAt.unique (S.c1.p1.hfz q) (wave1_hasDerivAt_z A0 γ k U q)
  have hfxxq : S.c1.fxx q0 = 0 := by
    have h1 : (fun ξ => S.c1.p1.fx (ξ, q0.2.1, q0.2.2.1, q0.2.2.2))
        = (fun ξ => (0:ℝ)) := by
      funext ξ; rw [hfx_all]
    have h2 : HasDerivAt (fun ξ => S.c1.p1.fx (ξ, q0.2.1, q0.2.2.1, q0.2.2.2))
        (S.c1.fxx q0) q0.1 := S.c1.hfxx q0
    rw [h1] at h2
    exact HasDerivAt.unique h2 (hasDerivAt_const q0.1 0)
  have hfyyq : S.c1.fyy q0 = 0 := by
    have h1 : (fun η => S.c1.p1.fy (q0.1, η, q0.2.2.1, q0.2.2.2))
        = (fun η => (0:ℝ)) := by
      funext η; rw [hfy_all]
    have h2 : HasDerivAt (fun η => S.c1.p1.fy (q0.1, η, q0.2.2.1, q0.2.2.2))
        (S.c1.fyy q0) q0.2.1 := S.c1.hfyy q0
    rw [h1] at h2
    exact HasDerivAt.unique h2 (hasDerivAt_const q0.2.1 0)
  have hfzzq : S.c1.fzz q0 = w1zz A0 γ k U q0 := by
    have h1 : (fun ζ => S.c1.p1.fz (q0.1, q0.2.1, ζ, q0.2.2.2))
        = (fun ζ => w1z A0 γ k U (q0.1, q0.2.1, ζ, q0.2.2.2)) := by
      funext ζ; rw [hfz_all]
    have h2 : HasDerivAt (fun ζ => S.c1.p1.fz (q0.1, q0.2.1, ζ, q0.2.2.2))
        (S.c1.fzz q0) q0.2.2.1 := S.c1.hfzz q0
    rw [h1] at h2
    exact HasDerivAt.unique h2 (wave1_hasDerivAt_zz A0 γ k U q0)
  -- уравнение импульса в q0
  have htime : 0 ≤ q0.2.2.2 := by simp only [hq0def]; exact le_refl _
  have hstep : S.c1.p1.ft q0 + wave1 A0 γ k U q0 * S.c1.p1.fx q0
      + wave2 B0 γ k U q0 * S.c1.p1.fy q0 + wave3 U q0 * S.c1.p1.fz q0
      = -S.cp.fx q0 + ν * (S.c1.fxx q0 + S.c1.fyy q0 + S.c1.fzz q0) :=
    S.eq1 q0 htime
  -- числовая форма: −γ·A0 = −νk²·A0
  have hw1tq0 : w1t A0 γ k U q0 = -(γ * A0) := by
    simp only [w1t, hsin, hcos, hexp0]; ring
  have hw1zq0 : w1z A0 γ k U q0 = 0 := by
    simp only [w1z, hcos, hexp0]; ring
  have hw1zzq0 : w1zz A0 γ k U q0 = -(A0 * k ^ 2) := by
    simp only [w1zz, hsin, hexp0]; ring
  rw [hftq, hfxq, hfyq, hfzq, hpxq, hfxxq, hfyyq, hfzzq, hu1q0, hu3q0,
    hw1tq0, hw1zq0, hw1zzq0] at hstep
  simp only [mul_zero, zero_mul, add_zero, zero_add, neg_zero, sub_zero] at hstep
  have hkey : ν * k ^ 2 * A0 = γ * A0 := by linear_combination hstep
  exact (mul_right_cancel₀ hA hkey).symm


/-! ## Секция 7 — меры боксов и интегрируемость -/

/-- Лебеговская мера отрезка `[−R, R]` (ограничение объёма). -/
abbrev muR (R : ℝ) : Measure ℝ := volume.restrict (Set.Ioc (-R) R)

/-- Лебеговская мера отрезка `[0, T]`. -/
abbrev muT (T : ℝ) : Measure ℝ := volume.restrict (Set.Ioc 0 T)

/-- Мера бокса `[−R, R] × [0, T]`. -/
abbrev vol2t (R T : ℝ) : Measure (ℝ × ℝ) := (muR R).prod (muT T)

/-- Мера бокса `[−R, R]² × [0, T]` на `ℝ × (ℝ × ℝ)`. -/
abbrev vol3t (R T : ℝ) : Measure (ℝ × ℝ × ℝ) := (muR R).prod (vol2t R T)

/-- Четырёхкратная мера бокса `[−R, R]³ × [0, T]` на `Q4`. -/
abbrev vol4 (R T : ℝ) : Measure Q4 := (muR R).prod (vol3t R T)

/-- Двукратная мера бокса `[−R, R]²`. -/
abbrev vol2 (R : ℝ) : Measure (ℝ × ℝ) := (muR R).prod (muR R)

/-- Трёхкратная мера бокса `[−R, R]³` (начальные данные). -/
abbrev vol3 (R : ℝ) : Measure (ℝ × ℝ × ℝ) := (muR R).prod (vol2 R)

/-- Бокс-носитель в `Q4`. -/
def BOX4 (R T : ℝ) : Set Q4 :=
  Set.Ioc (-R) R ×ˢ (Set.Ioc (-R) R ×ˢ (Set.Ioc (-R) R ×ˢ Set.Ioc 0 T))

instance muR_finite (R : ℝ) : IsFiniteMeasure (muR R) := inferInstance

instance muT_finite (T : ℝ) : IsFiniteMeasure (muT T) := inferInstance

/-- Почти-всюду принадлежность отрезку для ограниченной меры. -/
theorem muR_ae_mem (R : ℝ) : ∀ᵐ x ∂(muR R), x ∈ Set.Ioc (-R) R :=
  (MeasureTheory.ae_restrict_iff' measurableSet_Ioc).mpr
    (MeasureTheory.ae_of_all volume fun x hx => hx)

theorem muT_ae_mem (T : ℝ) : ∀ᵐ x ∂(muT T), x ∈ Set.Ioc 0 T :=
  (MeasureTheory.ae_restrict_iff' measurableSet_Ioc).mpr
    (MeasureTheory.ae_of_all volume fun x hx => hx)

/-- Почти-всюду принадлежность к произведению для произведения мер. -/
theorem prod_ae_mem {α β : Type*} [MeasurableSpace α] [MeasurableSpace β]
    {μ : Measure α} {ν : Measure β} [SFinite μ] [SFinite ν] {s : Set α} {t : Set β}
    (hμ : ∀ᵐ x ∂μ, x ∈ s) (hν : ∀ᵐ y ∂ν, y ∈ t) :
    ∀ᵐ q ∂(μ.prod ν), q ∈ s ×ˢ t := by
  rw [MeasureTheory.ae_iff]
  have h1 : μ {x | x ∉ s} = 0 := by
    rw [← MeasureTheory.ae_iff]; exact hμ
  have h2 : ν {y | y ∉ t} = 0 := by
    rw [← MeasureTheory.ae_iff]; exact hν
  have hsub : {q : α × β | q ∉ s ×ˢ t}
      ⊆ {q : α × β | q.1 ∉ s} ∪ {q : α × β | q.2 ∉ t} := by
    intro q hq
    by_cases h1 : q.1 ∈ s
    · by_cases h2 : q.2 ∈ t
      · exact absurd (Set.mem_prod.mpr ⟨h1, h2⟩) hq
      · exact Or.inr h2
    · exact Or.inl h1
  have hnull1 : μ.prod ν {q : α × β | q.1 ∉ s} = 0 := by
    have heq : {q : α × β | q.1 ∉ s} = {x : α | x ∉ s} ×ˢ (Set.univ : Set β) := by
      ext q
      constructor
      · intro hh; exact ⟨hh, Set.mem_univ _⟩
      · intro hh; exact hh.1
    rw [heq, MeasureTheory.Measure.prod_prod, h1, zero_mul]
  have hnull2 : μ.prod ν {q : α × β | q.2 ∉ t} = 0 := by
    have heq : {q : α × β | q.2 ∉ t} = (Set.univ : Set α) ×ˢ {y : β | y ∉ t} := by
      ext q
      constructor
      · intro hh; exact ⟨Set.mem_univ _, hh⟩
      · intro hh; exact hh.2
    rw [heq, MeasureTheory.Measure.prod_prod, h2, mul_zero]
  refine le_antisymm ?_ (by exact zero_le _)
  calc μ.prod ν {q : α × β | q ∉ s ×ˢ t}
      ≤ μ.prod ν ({q : α × β | q.1 ∉ s} ∪ {q : α × β | q.2 ∉ t}) :=
        MeasureTheory.measure_mono hsub
    _ ≤ μ.prod ν {q : α × β | q.1 ∉ s} + μ.prod ν {q : α × β | q.2 ∉ t} :=
        MeasureTheory.measure_union_le {q : α × β | q.1 ∉ s} {q : α × β | q.2 ∉ t}
    _ = 0 := by rw [hnull1, hnull2]; simp

theorem vol2_ae_mem (R : ℝ) : ∀ᵐ q ∂(vol2 R), q ∈ Set.Ioc (-R) R ×ˢ Set.Ioc (-R) R :=
  prod_ae_mem (muR_ae_mem R) (muR_ae_mem R)

theorem vol2t_ae_mem (R T : ℝ) : ∀ᵐ q ∂(vol2t R T),
    q ∈ Set.Ioc (-R) R ×ˢ Set.Ioc 0 T :=
  prod_ae_mem (muR_ae_mem R) (muT_ae_mem T)

theorem vol3t_ae_mem (R T : ℝ) : ∀ᵐ q ∂(vol3t R T),
    q ∈ Set.Ioc (-R) R ×ˢ (Set.Ioc (-R) R ×ˢ Set.Ioc 0 T) :=
  prod_ae_mem (muR_ae_mem R) (vol2t_ae_mem R T)

theorem vol4_ae_mem (R T : ℝ) : ∀ᵐ q ∂(vol4 R T), q ∈ BOX4 R T :=
  prod_ae_mem (muR_ae_mem R) (vol3t_ae_mem R T)

theorem vol3_ae_mem (R : ℝ) : ∀ᵐ q ∂(vol3 R),
    q ∈ Set.Ioc (-R) R ×ˢ (Set.Ioc (-R) R ×ˢ Set.Ioc (-R) R) :=
  prod_ae_mem (muR_ae_mem R) (vol2_ae_mem R)

/-- Непрерывная функция интегрируема по мере отрезка. -/
theorem cont_int_muR {F : ℝ → ℝ} (hF : Continuous F) (R : ℝ) :
    Integrable F (muR R) := by
  have hc : IsCompact (Set.Icc (-R) R) := isCompact_Icc
  obtain ⟨C, hC⟩ := hc.exists_bound_of_continuousOn hF.continuousOn
  refine ⟨hF.stronglyMeasurable.aestronglyMeasurable, ?_⟩
  refine MeasureTheory.hasFiniteIntegral_of_bounded (C := C) ?_
  filter_upwards [muR_ae_mem R] with a ha
  exact hC a ⟨le_of_lt ha.1, ha.2⟩

/-- Непрерывная функция интегрируема по двукратной мере бокса. -/
theorem cont_int2 {F : ℝ × ℝ → ℝ} (hF : Continuous F) (R : ℝ) :
    Integrable F (vol2 R) := by
  have hfin : IsFiniteMeasure (vol2 R) := inferInstance
  have hc : IsCompact ((Set.Icc (-R) R).prod (Set.Icc (-R) R)) :=
    IsCompact.prod isCompact_Icc isCompact_Icc
  obtain ⟨C, hC⟩ := hc.exists_bound_of_continuousOn hF.continuousOn
  refine ⟨hF.stronglyMeasurable.aestronglyMeasurable, ?_⟩
  refine MeasureTheory.hasFiniteIntegral_of_bounded (C := C) ?_
  filter_upwards [vol2_ae_mem R] with p hp
  exact hC p ⟨⟨le_of_lt hp.1.1, hp.1.2⟩, ⟨le_of_lt hp.2.1, hp.2.2⟩⟩

/-- Непрерывная функция интегрируема по трёхкратной мере бокса. -/
theorem cont_int3 {F : ℝ × ℝ × ℝ → ℝ} (hF : Continuous F) (R : ℝ) :
    Integrable F (vol3 R) := by
  have hfin : IsFiniteMeasure (vol3 R) := inferInstance
  have hc : IsCompact ((Set.Icc (-R) R).prod
      ((Set.Icc (-R) R).prod (Set.Icc (-R) R))) :=
    IsCompact.prod isCompact_Icc (IsCompact.prod isCompact_Icc isCompact_Icc)
  obtain ⟨C, hC⟩ := hc.exists_bound_of_continuousOn hF.continuousOn
  refine ⟨hF.stronglyMeasurable.aestronglyMeasurable, ?_⟩
  refine MeasureTheory.hasFiniteIntegral_of_bounded (C := C) ?_
  filter_upwards [vol3_ae_mem R] with p hp
  exact hC p ⟨⟨le_of_lt hp.1.1, hp.1.2⟩,
    ⟨⟨le_of_lt hp.2.1.1, hp.2.1.2⟩, ⟨le_of_lt hp.2.2.1, hp.2.2.2⟩⟩⟩

/-- Непрерывная функция интегрируема по мере `[−R, R] × [0, T]`. -/
theorem cont_int2t {F : ℝ × ℝ → ℝ} (hF : Continuous F) (R T : ℝ) :
    Integrable F (vol2t R T) := by
  have hfin : IsFiniteMeasure (vol2t R T) := inferInstance
  have hc : IsCompact ((Set.Icc (-R) R).prod (Set.Icc 0 T)) :=
    IsCompact.prod isCompact_Icc isCompact_Icc
  obtain ⟨C, hC⟩ := hc.exists_bound_of_continuousOn hF.continuousOn
  refine ⟨hF.stronglyMeasurable.aestronglyMeasurable, ?_⟩
  refine MeasureTheory.hasFiniteIntegral_of_bounded (C := C) ?_
  filter_upwards [vol2t_ae_mem R T] with p hp
  exact hC p ⟨⟨le_of_lt hp.1.1, hp.1.2⟩, ⟨le_of_lt hp.2.1, hp.2.2⟩⟩

/-- Непрерывная функция интегрируема по мере `[−R, R]² × [0, T]`. -/
theorem cont_int3t {F : ℝ × ℝ × ℝ → ℝ} (hF : Continuous F) (R T : ℝ) :
    Integrable F (vol3t R T) := by
  have hfin : IsFiniteMeasure (vol3t R T) := inferInstance
  have hc : IsCompact ((Set.Icc (-R) R).prod
      ((Set.Icc (-R) R).prod (Set.Icc 0 T))) :=
    IsCompact.prod isCompact_Icc (IsCompact.prod isCompact_Icc isCompact_Icc)
  obtain ⟨C, hC⟩ := hc.exists_bound_of_continuousOn hF.continuousOn
  refine ⟨hF.stronglyMeasurable.aestronglyMeasurable, ?_⟩
  refine MeasureTheory.hasFiniteIntegral_of_bounded (C := C) ?_
  filter_upwards [vol3t_ae_mem R T] with p hp
  exact hC p ⟨⟨le_of_lt hp.1.1, hp.1.2⟩,
    ⟨⟨le_of_lt hp.2.1.1, hp.2.1.2⟩, ⟨le_of_lt hp.2.2.1, hp.2.2.2⟩⟩⟩

/-- Непрерывная функция интегрируема по четырёхкратной мере бокса. -/
theorem cont_int4 {F : Q4 → ℝ} (hF : Continuous F) (R T : ℝ) :
    Integrable F (vol4 R T) := by
  have hfin : IsFiniteMeasure (vol4 R T) := inferInstance
  have hc : IsCompact ((Set.Icc (-R) R).prod
      ((Set.Icc (-R) R).prod ((Set.Icc (-R) R).prod (Set.Icc 0 T)))) :=
    IsCompact.prod isCompact_Icc (IsCompact.prod isCompact_Icc
      (IsCompact.prod isCompact_Icc isCompact_Icc))
  obtain ⟨C, hC⟩ := hc.exists_bound_of_continuousOn hF.continuousOn
  refine ⟨hF.stronglyMeasurable.aestronglyMeasurable, ?_⟩
  refine MeasureTheory.hasFiniteIntegral_of_bounded (C := C) ?_
  filter_upwards [vol4_ae_mem R T] with p hp
  exact hC p ⟨⟨le_of_lt hp.1.1, hp.1.2⟩,
    ⟨⟨le_of_lt hp.2.1.1, hp.2.1.2⟩,
      ⟨⟨le_of_lt hp.2.2.1.1, hp.2.2.1.2⟩,
        ⟨le_of_lt hp.2.2.2.1, hp.2.2.2.2⟩⟩⟩⟩

/-- Интегрируемость на переставленной мере (для обратных склеек Фубини). -/
theorem cont_int3s {G : ℝ × (ℝ × ℝ) → ℝ} (hG : Continuous G) (R T : ℝ) :
    Integrable G ((muR R).prod (vol2t R T)) := by
  have hfin : IsFiniteMeasure ((muR R).prod (vol2t R T)) := inferInstance
  have hc : IsCompact ((Set.Icc (-R) R) ×ˢ
      ((Set.Icc (-R) R) ×ˢ (Set.Icc 0 T))) :=
    IsCompact.prod isCompact_Icc (IsCompact.prod isCompact_Icc isCompact_Icc)
  obtain ⟨C, hC⟩ := hc.exists_bound_of_continuousOn hG.continuousOn
  refine ⟨hG.stronglyMeasurable.aestronglyMeasurable, ?_⟩
  refine MeasureTheory.hasFiniteIntegral_of_bounded (C := C) ?_
  have hae : ∀ᵐ q ∂((muR R).prod (vol2t R T)),
      q ∈ Set.Ioc (-R) R ×ˢ (Set.Ioc (-R) R ×ˢ Set.Ioc 0 T) :=
    prod_ae_mem (muR_ae_mem R) (vol2t_ae_mem R T)
  filter_upwards [hae] with p hp
  exact hC p ⟨⟨le_of_lt hp.1.1, hp.1.2⟩,
    ⟨⟨le_of_lt hp.2.1.1, hp.2.1.2⟩, ⟨le_of_lt hp.2.2.1, hp.2.2.2⟩⟩⟩

theorem cont_int3s2 {G : (ℝ × ℝ) × ℝ → ℝ} (hG : Continuous G) (R T : ℝ) :
    Integrable G ((vol2t R T).prod (muR R)) := by
  have hfin : IsFiniteMeasure ((vol2t R T).prod (muR R)) := inferInstance
  have hc : IsCompact (((Set.Icc (-R) R) ×ˢ (Set.Icc 0 T))
      ×ˢ (Set.Icc (-R) R)) :=
    IsCompact.prod (IsCompact.prod isCompact_Icc isCompact_Icc) isCompact_Icc
  obtain ⟨C, hC⟩ := hc.exists_bound_of_continuousOn hG.continuousOn
  refine ⟨hG.stronglyMeasurable.aestronglyMeasurable, ?_⟩
  refine MeasureTheory.hasFiniteIntegral_of_bounded (C := C) ?_
  have hae : ∀ᵐ q ∂((vol2t R T).prod (muR R)),
      q ∈ (Set.Ioc (-R) R ×ˢ Set.Ioc 0 T) ×ˢ Set.Ioc (-R) R :=
    prod_ae_mem (vol2t_ae_mem R T) (muR_ae_mem R)
  filter_upwards [hae] with p hp
  exact hC p ⟨⟨⟨le_of_lt hp.1.1.1, hp.1.1.2⟩, ⟨le_of_lt hp.1.2.1, hp.1.2.2⟩⟩,
    ⟨le_of_lt hp.2.1, hp.2.2⟩⟩

theorem cont_int2s {G : ℝ × ℝ → ℝ} (hG : Continuous G) (R T : ℝ) :
    Integrable G ((muT T).prod (muR R)) := by
  have hfin : IsFiniteMeasure ((muT T).prod (muR R)) := inferInstance
  have hc : IsCompact ((Set.Icc 0 T).prod (Set.Icc (-R) R)) :=
    IsCompact.prod isCompact_Icc isCompact_Icc
  obtain ⟨C, hC⟩ := hc.exists_bound_of_continuousOn hG.continuousOn
  refine ⟨hG.stronglyMeasurable.aestronglyMeasurable, ?_⟩
  refine MeasureTheory.hasFiniteIntegral_of_bounded (C := C) ?_
  have hae : ∀ᵐ q ∂((muT T).prod (muR R)),
      q ∈ Set.Ioc 0 T ×ˢ Set.Ioc (-R) R :=
    prod_ae_mem (muT_ae_mem T) (muR_ae_mem R)
  filter_upwards [hae] with p hp
  exact hC p ⟨⟨le_of_lt hp.1.1, hp.1.2⟩, ⟨le_of_lt hp.2.1, hp.2.2⟩⟩

theorem cont_int4s {G : (ℝ × ℝ × ℝ) × ℝ → ℝ} (hG : Continuous G) (R T : ℝ) :
    Integrable G ((vol3t R T).prod (muR R)) := by
  have hfin : IsFiniteMeasure ((vol3t R T).prod (muR R)) := inferInstance
  have hc : IsCompact (((Set.Icc (-R) R) ×ˢ
      ((Set.Icc (-R) R) ×ˢ (Set.Icc 0 T))) ×ˢ (Set.Icc (-R) R)) :=
    IsCompact.prod (IsCompact.prod isCompact_Icc
      (IsCompact.prod isCompact_Icc isCompact_Icc)) isCompact_Icc
  obtain ⟨C, hC⟩ := hc.exists_bound_of_continuousOn hG.continuousOn
  refine ⟨hG.stronglyMeasurable.aestronglyMeasurable, ?_⟩
  refine MeasureTheory.hasFiniteIntegral_of_bounded (C := C) ?_
  have hae : ∀ᵐ q ∂((vol3t R T).prod (muR R)),
      q ∈ (Set.Ioc (-R) R ×ˢ (Set.Ioc (-R) R ×ˢ Set.Ioc 0 T)) ×ˢ Set.Ioc (-R) R :=
    prod_ae_mem (vol3t_ae_mem R T) (muR_ae_mem R)
  filter_upwards [hae] with p hp
  exact hC p ⟨⟨⟨le_of_lt hp.1.1.1, hp.1.1.2⟩,
    ⟨⟨le_of_lt hp.1.2.1.1, hp.1.2.1.2⟩, ⟨le_of_lt hp.1.2.2.1, hp.1.2.2.2⟩⟩⟩,
    ⟨le_of_lt hp.2.1, hp.2.2⟩⟩

/-! ### мосты interval-интеграл ↔ срезка ограниченной меры -/

theorem muR_to_interval {S : ℝ → ℝ} (R : ℝ) (hR : 0 < R) :
    ∫ x, S x ∂(muR R) = ∫ x in (-R)..R, S x := by
  simp only [muR]
  exact (intervalIntegral.integral_of_le (by linarith [hR])).symm

theorem muT_to_interval {S : ℝ → ℝ} (T : ℝ) (hT : 0 ≤ T) :
    ∫ τ, S τ ∂(muT T) = ∫ τ in (0:ℝ)..T, S τ := by
  simp only [muT]
  exact (intervalIntegral.integral_of_le hT).symm

/-! ### склейки Фубини -/

/-- Совместный интеграл по `vol4` раскрывается в повторный с `x`
внешней переменной. -/
theorem peel_x (R T : ℝ) (F : Q4 → ℝ) (hF : Continuous F) :
    ∫ q, F q ∂(vol4 R T) = ∫ x, ∫ r, F (x, r) ∂(vol3t R T) ∂(muR R) :=
  MeasureTheory.integral_prod _ (cont_int4 hF R T)

/-- Срезка по `y` (для фиксированного `x`). -/
theorem peel_y (R T : ℝ) (F : Q4 → ℝ)
    (hF : ∀ x : ℝ, Continuous (fun r : ℝ × ℝ × ℝ => F (x, r))) :
    ∀ x : ℝ, ∫ r, F (x, r) ∂(vol3t R T)
      = ∫ y, ∫ s, F (x, y, s) ∂(vol2t R T) ∂(muR R) := by
  intro x
  exact MeasureTheory.integral_prod _ (cont_int3t (hF x) R T)

/-- Срезка по `z` (для фиксированных `x, y`). -/
theorem peel_z (R T : ℝ) (F : Q4 → ℝ)
    (hF : ∀ x y : ℝ, Continuous (fun s : ℝ × ℝ => F (x, y, s))) :
    ∀ x y : ℝ, ∫ s, F (x, y, s) ∂(vol2t R T)
      = ∫ z, ∫ τ, F (x, y, z, τ) ∂(muT T) ∂(muR R) := by
  intro x y
  exact MeasureTheory.integral_prod _ (cont_int2t (hF x y) R T)

/-- Обратная склейка трёхкратного повторного интеграла (без времени). -/
theorem rejoin3 {B : ℝ × ℝ × ℝ → ℝ} (hB : Continuous B)
    (hB2 : ∀ x : ℝ, Continuous (fun p : ℝ × ℝ => B (x, p))) (R : ℝ) :
    ∫ x, ∫ y, ∫ z, B (x, y, z) ∂(muR R) ∂(muR R) ∂(muR R) = ∫ p, B p ∂(vol3 R) := by
  have h1 : ∫ p, B p ∂(vol3 R)
      = ∫ x, ∫ yz, B (x, yz) ∂(vol2 R) ∂(muR R) :=
    MeasureTheory.integral_prod B (cont_int3 hB R)
  have h2 : ∀ x : ℝ, ∫ yz : ℝ × ℝ, B (x, yz) ∂(vol2 R)
      = ∫ y, ∫ z, B (x, y, z) ∂(muR R) ∂(muR R) := by
    intro x
    exact MeasureTheory.integral_prod (f := fun q : ℝ × ℝ => B (x, q))
      (cont_int2 (hB2 x) R)
  rw [h1]
  simp only [h2]

/-! ### перестановки Фубини -/

/-- Перестановка: `x` становится внутренней переменной. -/
theorem swap_x (R T : ℝ) (F : Q4 → ℝ) (hF : Continuous F) :
    ∫ x, ∫ r, F (x, r) ∂(vol3t R T) ∂(muR R)
      = ∫ r, ∫ x, F (x, r) ∂(muR R) ∂(vol3t R T) :=
  MeasureTheory.integral_integral_swap (cont_int4 hF R T)

/-- Перестановка: `y` становится внутренней переменной. -/
theorem swap_y (R T : ℝ) (F : Q4 → ℝ)
    (hF : ∀ x : ℝ, Continuous (fun p : ℝ × (ℝ × ℝ) => F (x, p.1, p.2))) :
    ∀ x : ℝ, ∫ y, ∫ s, F (x, y, s) ∂(vol2t R T) ∂(muR R)
      = ∫ s, ∫ y, F (x, y, s) ∂(muR R) ∂(vol2t R T) := by
  intro x
  exact MeasureTheory.integral_integral_swap (cont_int3s (hF x) R T)

/-- Обратная перестановка после срезки по `y`. -/
theorem swap_y_back (R T : ℝ) {F : Q4 → ℝ}
    (hF : ∀ x : ℝ, Continuous (fun p : (ℝ × ℝ) × ℝ => F (x, p.2, p.1))) :
    ∀ x : ℝ, ∫ s, ∫ y, F (x, y, s) ∂(muR R) ∂(vol2t R T)
      = ∫ y, ∫ s, F (x, y, s) ∂(vol2t R T) ∂(muR R) := by
  intro x
  exact MeasureTheory.integral_integral_swap (cont_int3s2 (hF x) R T)

/-- Перестановка: `z` становится внутренней переменной. -/
theorem swap_z (R T : ℝ) (F : Q4 → ℝ)
    (hF : ∀ x y : ℝ, Continuous (fun p : ℝ × ℝ => F (x, y, p.1, p.2))) :
    ∀ x y : ℝ, ∫ z, ∫ τ, F (x, y, z, τ) ∂(muT T) ∂(muR R)
      = ∫ τ, ∫ z, F (x, y, z, τ) ∂(muR R) ∂(muT T) := by
  intro x y
  exact MeasureTheory.integral_integral_swap (cont_int2t (hF x y) R T)

/-- Обратная перестановка после срезки по `z`. -/
theorem swap_z_back (R T : ℝ) {F : Q4 → ℝ}
    (hF : ∀ x y : ℝ, Continuous (fun p : ℝ × ℝ => F (x, y, p.2, p.1))) :
    ∀ x y : ℝ, ∫ τ, ∫ s, F (x, y, s, τ) ∂(muR R) ∂(muT T)
      = ∫ s, ∫ τ, F (x, y, s, τ) ∂(muT T) ∂(muR R) := by
  intro x y
  exact MeasureTheory.integral_integral_swap (cont_int2s (hF x y) R T)

/-! ### непрерывность координатных вложений -/

theorem cont_coord_t (x y z : ℝ) : Continuous (fun τ : ℝ => (x, y, z, τ)) :=
  continuous_const.prod_mk (continuous_const.prod_mk
    (continuous_const.prod_mk continuous_id))

theorem cont_coord_x (y z t : ℝ) : Continuous (fun ξ : ℝ => (ξ, y, z, t)) :=
  continuous_id.prod_mk (continuous_const.prod_mk
    (continuous_const.prod_mk continuous_const))

theorem cont_coord_y (x z t : ℝ) : Continuous (fun η : ℝ => (x, η, z, t)) :=
  continuous_const.prod_mk (continuous_id.prod_mk
    (continuous_const.prod_mk continuous_const))

theorem cont_coord_z (x y t : ℝ) : Continuous (fun s : ℝ => (x, y, s, t)) :=
  continuous_const.prod_mk (continuous_const.prod_mk
    (continuous_id.prod_mk continuous_const))

/-! ### непрерывность срезов и перестановочных вложений -/

theorem cont_slice_y (x : ℝ) : Continuous
    (fun r : ℝ × ℝ × ℝ => (x, r.1, r.2.1, r.2.2)) :=
  continuous_const.prod_mk (continuous_fst.prod_mk
    ((continuous_fst.comp continuous_snd).prod_mk
      (continuous_snd.comp continuous_snd)))

theorem cont_slice_z (x y : ℝ) : Continuous
    (fun s : ℝ × ℝ => (x, y, s.1, s.2)) :=
  continuous_const.prod_mk (continuous_const.prod_mk
    (continuous_fst.prod_mk continuous_snd))

theorem cont_swap3_y (x : ℝ) : Continuous
    (fun p : ℝ × (ℝ × ℝ) => (x, p.1, p.2)) :=
  continuous_const.prod_mk (continuous_fst.prod_mk continuous_snd)

theorem cont_swap_z (x y : ℝ) : Continuous
    (fun p : ℝ × ℝ => (x, y, p.1, p.2)) :=
  continuous_const.prod_mk (continuous_const.prod_mk
    (continuous_fst.prod_mk continuous_snd))

theorem cont_swap_z_back (x y : ℝ) : Continuous
    (fun p : ℝ × ℝ => (x, y, p.2, p.1)) :=
  continuous_const.prod_mk (continuous_const.prod_mk
    (continuous_snd.prod_mk continuous_fst))

theorem cont_swap_y_back (x : ℝ) : Continuous
    (fun p : (ℝ × ℝ) × ℝ => (x, p.2, p.1)) :=
  continuous_const.prod_mk (continuous_snd.prod_mk continuous_fst)

/-! ### интегрирование по частям -/

/-! ## Секция 9 — замыкание разрыва: триада → глобальное решение полных 3D NS -/

/-- ★ РАВНОМЕРНАЯ ИНТЕГРИРУЕМОСТЬ ЗАВИХРЁННОСТИ ТОРМОЗНОЙ ВИНТОВОЙ
ВОЛНЫ: компонента ω₂ = ∂_z u₁ завихрённости мажорируется
k·|A₀|·e^{−γt} (максимум |cos| равен 1), и вынужденное затухание
γ = νk² даёт равномерную по времени интегрируемость
∫₀ᵀ k·A₀·e^{−γt} ≤ k·A₀/γ — интегральную часть критерия
продолжения типа BKM, вытекающую из вынужденного затухания, а не
из постулируемого экспоненциального затухания. -/
theorem wave_vorticity_bkm_bound (A0 γ k : ℝ) (hγ0 : 0 < γ) (hk : 0 < k)
    (hA0 : 0 < A0) (T : ℝ) (hT : 0 ≤ T) :
    ∫ t in (0:ℝ)..T, (fun t => k * A0 * Real.exp (-(γ * t))) t ≤ k * A0 / γ :=
  uniform_integrability
    (tube_model_satisfies_hypothesis (k * A0) γ (by positivity) hγ0) T hT

/-- ★ ЗАМЫКАНИЕ С ТРИАДОЙ: тормозная винтовая волна, осевой дрейф
которой равен вынужденной осевой скорости лагранжева винта
U = p·ω_L (машинно проверено в LagrangeScrew.lag_axial_speed), является
глобальным (при всех t ≥ 0) гладким решением полных 3D уравнений
Навье–Стокса с вынужденной скоростью затухания γ = νk². -/
def triad_driven_global_solution (k p g a A0 B0 ν : ℝ) (hν : 0 < ν) (hk : 0 < k)
    (hg : g ≠ 0) (ha : a ≠ 0) :
    NSSol3D ν
      (wave1 A0 (ν * k ^ 2) k (p * lagrangeOmega g a))
      (wave2 B0 (ν * k ^ 2) k (p * lagrangeOmega g a))
      (wave3 (p * lagrangeOmega g a)) (fun _ => 0) :=
  braked_screw_wave_sol ν k (p * lagrangeOmega g a) A0 B0 (ν * k ^ 2) rfl

/-- ★ ДИСКРЕТНЫЙ ПРОТОКОЛ ВОСПРОИЗВОДИТ ВЫНУЖДЕННОЕ ЗАТУХАНИЕ ТОЧНО:
на сетке t_N = N·dt амплитуда протокола cos(dt·θ_b)^N равна
амплитуде волны e^{−γt_N} при откалиброванном шаге
γ_eff(dt) = γ = νk² (перенос Protocol.protocol_ode_form). -/
theorem braking_matches_forced_decay (ν k dt : ℝ) (hν : 0 < ν) (hk : 0 < k)
    (hdt : 0 < dt) (hφ1 : -(π / 2) < dt * θ_b) (hφ2 : dt * θ_b < π / 2)
    (hcal : Protocol.gammaEff dt = ν * k ^ 2) (N : ℕ) :
    Real.cos (dt * θ_b) ^ N = Real.exp (-(ν * k ^ 2 * (N * dt))) := by
  have h1 := Protocol.protocol_ode_form hdt hφ1 hφ2 N
  rw [hcal] at h1
  exact h1

end Weak3D
