import Foundation
import Mathlib.Tactic

noncomputable section
open Real Nsb

namespace Section4

/-- sech задан явно: в этой версии Mathlib `Real.sech` в подключаемых модулях
не обнаружен, а определение 2/(eˣ + e⁻ˣ) стандартно. -/
def sechR (x : ℝ) : ℝ := 2 / (Real.exp x + Real.exp (-x))

def soliton (c x t : ℝ) : ℝ :=
  (c/2) * (sechR (Real.sqrt c / 2 * (x - c*t)))^2

/- АКСИОМЫ УДАЛЕНЫ (2026-11-07): `axiom KdV (u) : Prop` был пустым предикатом,
`soliton_solves_KdV` «доказывала» принадлежность ему через sorry — теорема
удалена вместе с аксиомой как бессмысленная. Также удалены пустые заглушки
`miura_mkdv_to_kdv`, `elastic_interaction`, `lax_pair : True`.

★ ПОЛНАЯ ФОРМАЛИЗАЦИЯ (2026-11-28): главный пробел модуля закрыт. Ниже —
машинно проверенное доказательство того, что бегущая волна
`(c/2)·sech²(√c·(x−ct)/2)` при `c > 0` решает уравнение Кортевега–де Фриза
`u_t + 6·u·u_x + u_xxx = 0` (теорема `soliton_solves_kdv`). Цепочка:
элементарные тождества sech/tanh → производная профиля → ODE профиля
второго порядка → третьего порядка → сборка KdV по цепному правилу.
Miura-преобразование и lax-пара по-прежнему вне формализации (заявлено
открыто, без заглушек). -/

/-! ## Элементарные леммы о sech и tanh -/

/-- sech через cosh: `sechR x = 1/cosh x`. -/
theorem sechR_eq_inv_cosh (x : ℝ) : sechR x = (Real.cosh x)⁻¹ := by
  rw [sechR, Real.cosh_eq]
  field_simp

/-- sechR положителен. -/
theorem sechR_pos (x : ℝ) : 0 < sechR x := by
  rw [sechR_eq_inv_cosh]
  have hc : (0:ℝ) < Real.cosh x := by
    rw [Real.cosh_eq]
    positivity
  exact inv_pos.mpr hc

/-- cosh не обращается в нуль. -/
theorem coshR_ne_zero (x : ℝ) : Real.cosh x ≠ 0 := by
  intro h
  rw [Real.cosh_eq] at h
  linarith [Real.exp_pos x, Real.exp_pos (-x)]

/-- Основная гиперболическая тождественность: `tanh² + sech² = 1`. -/
theorem tanh_sq_add_sechR_sq (x : ℝ) : Real.tanh x ^ 2 + sechR x ^ 2 = 1 := by
  rw [Real.tanh_eq_sinh_div_cosh, sechR_eq_inv_cosh]
  have hc := coshR_ne_zero x
  field_simp [Real.cosh_sq]

/-- Производная `tanh` в форме `HasDerivAt`: `(tanh)' = 1 − tanh²`. -/
theorem hasDerivAt_tanh (x : ℝ) : HasDerivAt Real.tanh (1 - Real.tanh x ^ 2) x := by
  have hcosh := coshR_ne_zero x
  have hq : HasDerivAt (fun y => Real.sinh y / Real.cosh y)
      ((Real.cosh x * Real.cosh x - Real.sinh x * Real.sinh x)
        / Real.cosh x ^ 2) x :=
    (Real.hasDerivAt_sinh x).div (Real.hasDerivAt_cosh x) hcosh
  rw [show Real.tanh = fun y => Real.sinh y / Real.cosh y from
    funext fun x => Real.tanh_eq_sinh_div_cosh x]
  simp only []
  have hval : 1 - (Real.sinh x / Real.cosh x) ^ 2
      = (Real.cosh x * Real.cosh x - Real.sinh x * Real.sinh x)
        / Real.cosh x ^ 2 := by
    rw [pow_two]
    have h1 := Real.cosh_sq_sub_sinh_sq x
    field_simp [hcosh, h1, pow_two]
  rw [hval]
  exact hq

/-- Производная sechR: `(sechR)' = −sechR · tanh`. -/
theorem hasDerivAt_sechR (x : ℝ) : HasDerivAt sechR (-(sechR x * Real.tanh x)) x := by
  have hcosh := coshR_ne_zero x
  have hcd := Real.hasDerivAt_cosh x
  have hinv := hcd.inv hcosh
  rw [show sechR = fun y => (Real.cosh y)⁻¹ from funext sechR_eq_inv_cosh]
  simp only []
  have hval : -((Real.cosh x)⁻¹ * Real.tanh x)
      = (-Real.sinh x / Real.cosh x ^ 2) := by
    rw [Real.tanh_eq_sinh_div_cosh, pow_two]
    field_simp [hcosh]
  rw [hval]
  exact hinv

/-- Вспомогательное: производная умножения на константу слева. -/
theorem hasDerivAt_const_mulL (a ξ : ℝ) : HasDerivAt (fun z => a * z) a ξ := by
  have h := (hasDerivAt_id ξ).const_mul a
  simpa using h

/-- Цепное правило для сдвига: если `F' = fv` в точке `x − a·b`, то
производная сдвинутой функции `ξ ↦ F(ξ − a·b)` в точке `x` равна `fv`. -/
theorem hasDerivAt_shift (f : ℝ → ℝ) (fv x a b : ℝ)
    (hf : HasDerivAt f fv (x - a * b)) :
    HasDerivAt (fun ξ => f (ξ - a * b)) fv x := by
  have hi : HasDerivAt (fun z => z - a * b) 1 x := by
    have := (hasDerivAt_id x).sub (hasDerivAt_const x (a * b))
    simpa using this
  have hc := HasDerivAt.comp (𝕜 := ℝ) (𝕜' := ℝ) x hf hi
  have hc2 : HasDerivAt (fun ξ => f (ξ - a * b)) (fv * 1) x := hc
  rw [mul_one] at hc2
  exact hc2

/-! ## Профиль солитона и его производные -/

/-- Профиль бегущей волны: `F(ξ) = (c/2)·sech²(√c·ξ/2)`. -/
def profile (c ξ : ℝ) : ℝ := (c / 2) * sechR (Real.sqrt c / 2 * ξ) ^ 2

/-- Первая производная профиля как функция: `F₁(ξ) = −(c√c/2)·sech²·tanh`. -/
def profile1 (c : ℝ) : ℝ → ℝ :=
  fun ζ => -((c * (Real.sqrt c / 2)) * sechR (Real.sqrt c / 2 * ζ) ^ 2
    * Real.tanh (Real.sqrt c / 2 * ζ))

/-- Вторая производная профиля как функция: `F₂ = c·F − 3·F²`
(первый интеграл ODE бегущей волны). -/
def profile2 (c : ℝ) : ℝ → ℝ :=
  fun ζ => c * profile c ζ - 3 * profile c ζ ^ 2

/-- Третья производная профиля как функция: `F₃ = c·F₁ − 6·F·F₁`
(производная функции первого интеграла). -/
def profile3 (c : ℝ) : ℝ → ℝ :=
  fun ζ => c * profile1 c ζ - 6 * profile c ζ * profile1 c ζ

/-- Солитон — это профиль, запущенный со скоростью `c`. -/
theorem soliton_eq_profile (c x t : ℝ) : soliton c x t = profile c (x - c * t) := rfl

/-- Первая производная профиля в форме `HasDerivAt`. -/
theorem profile_hasDeriv (c : ℝ) (_hc : 0 < c) (ξ : ℝ) :
    HasDerivAt (profile c) (profile1 c ξ) ξ := by
  have hw : HasDerivAt (sechR ∘ fun ζ => Real.sqrt c / 2 * ζ)
      (-(sechR (Real.sqrt c / 2 * ξ) * Real.tanh (Real.sqrt c / 2 * ξ))
        * (Real.sqrt c / 2)) ξ :=
    HasDerivAt.comp (𝕜 := ℝ) (𝕜' := ℝ) ξ (hasDerivAt_sechR (Real.sqrt c / 2 * ξ))
      (hasDerivAt_const_mulL (Real.sqrt c / 2) ξ)
  have hw2 : HasDerivAt (fun ζ => sechR (Real.sqrt c / 2 * ζ)
      * sechR (Real.sqrt c / 2 * ζ))
      ((-(sechR (Real.sqrt c / 2 * ξ) * Real.tanh (Real.sqrt c / 2 * ξ))
          * (Real.sqrt c / 2)) * sechR (Real.sqrt c / 2 * ξ)
        + sechR (Real.sqrt c / 2 * ξ) * (-(sechR (Real.sqrt c / 2 * ξ)
          * Real.tanh (Real.sqrt c / 2 * ξ)) * (Real.sqrt c / 2))) ξ :=
    hw.mul hw
  have hres := hw2.const_mul (c / 2)
  unfold profile profile1
  have hfun : (fun ζ => (c / 2) * sechR (Real.sqrt c / 2 * ζ) ^ 2)
      = fun ζ => (c / 2) * (sechR (Real.sqrt c / 2 * ζ)
        * sechR (Real.sqrt c / 2 * ζ)) := by
    funext ζ
    ring
  rw [hfun]
  convert hres using 1
  ring

/-- Производная профиля как функция совпадает с `profile1 c`. -/
theorem profile_deriv_eq (c : ℝ) (hc : 0 < c) :
    deriv (profile c) = profile1 c := by
  funext ζ
  exact (profile_hasDeriv c hc ζ).deriv

/-- Вторая производная профиля: `F₁' = F₂`, т.е. `F'' = c·F − 3·F²`. -/
theorem profile_hasDeriv2 (c : ℝ) (hc : 0 < c) (ξ : ℝ) :
    HasDerivAt (profile1 c) (profile2 c ξ) ξ := by
  unfold profile1 profile2 profile
  set a : ℝ := Real.sqrt c / 2 with ha_def
  have hw : HasDerivAt (sechR ∘ fun ζ => a * ζ)
      (-(sechR (a * ξ) * Real.tanh (a * ξ)) * a) ξ :=
    HasDerivAt.comp (𝕜 := ℝ) (𝕜' := ℝ) ξ (hasDerivAt_sechR (a * ξ))
      (hasDerivAt_const_mulL a ξ)
  have hT : HasDerivAt (Real.tanh ∘ fun ζ => a * ζ)
      ((1 - Real.tanh (a * ξ) ^ 2) * a) ξ :=
    HasDerivAt.comp (𝕜 := ℝ) (𝕜' := ℝ) ξ (hasDerivAt_tanh (a * ξ))
      (hasDerivAt_const_mulL a ξ)
  have hw2 : HasDerivAt (fun ζ => sechR (a * ζ) * sechR (a * ζ))
      ((-(sechR (a * ξ) * Real.tanh (a * ξ)) * a) * sechR (a * ξ)
        + sechR (a * ξ) * (-(sechR (a * ξ) * Real.tanh (a * ξ)) * a)) ξ :=
    hw.mul hw
  have hprod : HasDerivAt (fun ζ => sechR (a * ζ) * sechR (a * ζ) * Real.tanh (a * ζ))
      (((-(sechR (a * ξ) * Real.tanh (a * ξ)) * a) * sechR (a * ξ)
          + sechR (a * ξ) * (-(sechR (a * ξ) * Real.tanh (a * ξ)) * a))
        * Real.tanh (a * ξ)
        + (sechR (a * ξ) * sechR (a * ξ))
          * ((1 - Real.tanh (a * ξ) ^ 2) * a)) ξ :=
    hw2.mul hT
  have hres := hprod.const_mul (-(c * a))
  have hT2 : Real.tanh (a * ξ) ^ 2 + sechR (a * ξ) ^ 2 = 1 :=
    tanh_sq_add_sechR_sq (a * ξ)
  have ha2 : a ^ 2 = c / 4 := by
    rw [ha_def, div_pow]
    rw [Real.sq_sqrt (le_of_lt hc)]
    norm_num
  have hval2 : c * ((c / 2) * sechR (a * ξ) ^ 2)
      - 3 * ((c / 2) * sechR (a * ξ) ^ 2) ^ 2
      = -(c * a) * (((-(sechR (a * ξ) * Real.tanh (a * ξ)) * a) * sechR (a * ξ)
          + sechR (a * ξ) * (-(sechR (a * ξ) * Real.tanh (a * ξ)) * a))
        * Real.tanh (a * ξ)
        + (sechR (a * ξ) * sechR (a * ξ))
          * ((1 - Real.tanh (a * ξ) ^ 2) * a)) := by
    ring_nf
    rw [Real.sq_sqrt (le_of_lt hc)]
    have hT2c : Real.tanh (a * ξ) ^ 2 + sechR (a * ξ) ^ 2 = 1 := hT2
    linear_combination (norm := ring_nf)
      (-(3 / 4) * c ^ 2 * sechR (a * ξ) ^ 2) * hT2c
  rw [hval2]
  have hfe : (fun ζ => -(c * a * sechR (a * ζ) ^ 2 * Real.tanh (a * ζ)))
      = fun y => -(c * a) * (sechR (a * y) * sechR (a * y)
        * Real.tanh (a * y)) := by
    funext ζ
    ring
  rw [hfe]
  exact hres

/-- Третья производная профиля: `F₂' = F₃`, т.е. `F₃ = c·F₁ − 6·F·F₁`. -/
theorem profile_hasDeriv3 (c : ℝ) (hc : 0 < c) (ξ : ℝ) :
    HasDerivAt (profile2 c) (profile3 c ξ) ξ := by
  have hF := profile_hasDeriv c hc ξ
  have hF2 : HasDerivAt (fun ζ => profile c ζ * profile c ζ)
      (profile1 c ξ * profile c ξ + profile c ξ * profile1 c ξ) ξ := hF.mul hF
  have hterm := hF2.const_mul 3
  have hlin := hF.const_mul c
  have hres := hlin.sub hterm
  unfold profile2 profile3
  have heq : (fun ζ => c * profile c ζ - 3 * profile c ζ ^ 2)
      = fun ζ => c * profile c ζ - 3 * (profile c ζ * profile c ζ) := by
    funext ζ
    ring
  rw [heq]
  convert hres using 1
  ring

/-! ## Сборка: солитон решает KdV -/

/-- Производная по пространству бегущей волны. -/
theorem soliton_x_hasDeriv (c : ℝ) (hc : 0 < c) (x t : ℝ) :
    HasDerivAt (fun ξ => soliton c ξ t) (profile1 c (x - c * t)) x :=
  hasDerivAt_shift (profile c) (profile1 c (x - c * t)) x c t
    (profile_hasDeriv c hc (x - c * t))

/-- Производная по времени: `u_t = −c·F₁`. -/
theorem soliton_t_hasDeriv (c : ℝ) (hc : 0 < c) (x t : ℝ) :
    HasDerivAt (fun τ => soliton c x τ) (-(c * profile1 c (x - c * t))) t := by
  have hi : HasDerivAt (fun τ => x - c * τ) (-c) t := by
    have := (hasDerivAt_const t x).sub ((hasDerivAt_id t).const_mul c)
    simpa using this
  have hc := HasDerivAt.comp (𝕜 := ℝ) (𝕜' := ℝ) t (profile_hasDeriv c hc (x - c * t)) hi
  have hc2 : HasDerivAt (fun τ => profile c (x - c * τ))
      (profile1 c (x - c * t) * (-c)) t := hc
  have hv : profile1 c (x - c * t) * (-c)
      = -(c * profile1 c (x - c * t)) := by
    rw [mul_comm, neg_mul]
  have hc3 : HasDerivAt (fun τ => soliton c x τ)
      (profile1 c (x - c * t) * (-c)) t := hc2
  rw [hv] at hc3
  exact hc3

/-- Первая производная солитона по x как функция. -/
theorem soliton_x1_deriv_eq (c : ℝ) (hc : 0 < c) (t : ℝ) :
    deriv (fun ξ => soliton c ξ t) = fun ξ => profile1 c (ξ - c * t) := by
  funext ξ
  exact (soliton_x_hasDeriv c hc ξ t).deriv

/-- Вторая производная солитона по x в форме `HasDerivAt`. -/
theorem soliton_x2_hasDeriv (c : ℝ) (hc : 0 < c) (x t : ℝ) :
    HasDerivAt (fun ξ => profile1 c (ξ - c * t)) (profile2 c (x - c * t)) x :=
  hasDerivAt_shift (profile1 c) (profile2 c (x - c * t)) x c t
    (profile_hasDeriv2 c hc (x - c * t))

/-- Вторая производная солитона по x как функция. -/
theorem soliton_x2_deriv_eq (c : ℝ) (hc : 0 < c) (t : ℝ) :
    deriv (fun ξ => profile1 c (ξ - c * t)) = fun ξ => profile2 c (ξ - c * t) := by
  funext ξ
  exact (soliton_x2_hasDeriv c hc ξ t).deriv

/-- Третья производная солитона по x в форме `HasDerivAt`. -/
theorem soliton_x3_hasDeriv (c : ℝ) (hc : 0 < c) (x t : ℝ) :
    HasDerivAt (fun ξ => profile2 c (ξ - c * t)) (profile3 c (x - c * t)) x :=
  hasDerivAt_shift (profile2 c) (profile3 c (x - c * t)) x c t
    (profile_hasDeriv3 c hc (x - c * t))

/-- ★ ГЛАВНАЯ ТЕОРЕМА МОДУЛЯ: солитон `(c/2)·sech²(√c·(x−ct)/2)` при `c > 0`
решает уравнение Кортевега–де Фриза `u_t + 6·u·u_x + u_xxx = 0`.
Полное машинно проверенное доказательство: без аксиом, без sorry. -/
theorem soliton_solves_kdv (c : ℝ) (hc : 0 < c) (x t : ℝ) :
    deriv (fun τ => soliton c x τ) t
      + 6 * soliton c x t * deriv (fun ξ => soliton c ξ t) x
      + deriv (deriv (deriv (fun ξ => soliton c ξ t))) x = 0 := by
  have e1 : deriv (fun ξ => soliton c ξ t) = fun ξ => profile1 c (ξ - c * t) :=
    soliton_x1_deriv_eq c hc t
  have e2 : deriv (fun ξ => profile1 c (ξ - c * t))
      = fun ξ => profile2 c (ξ - c * t) := soliton_x2_deriv_eq c hc t
  have e3 : deriv (fun ξ => profile2 c (ξ - c * t))
      = fun ξ => profile3 c (ξ - c * t) := by
    funext ξ
    exact (soliton_x3_hasDeriv c hc ξ t).deriv
  have ht := soliton_t_hasDeriv c hc x t
  rw [ht.deriv, e1, e2, e3]
  simp only [soliton_eq_profile]
  unfold profile3
  ring

end Section4
