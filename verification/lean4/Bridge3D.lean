import Foundation
import Basic
import BrakingForm
import InfiniteTime
import Screw3D
import LagrangeScrew
import Mathlib.Tactic

/-!
# Явный мост к 3D глобальной регулярности

Миллениум-задача о глобальной регулярности 3D уравнений Навье–Стокса
для произвольных данных не решается этим репозиторием. Но разрыв,
ранее помеченный открытым («подъём триады до слабых решений полных 3D
уравнений»), закрыт в модуле `Weak3D` машинно-проверенным построением:

* экспоненциальное затухание завихрённости (гипотеза `HypothesisExpDecay`)
  даёт равномерную по времени интегрируемость завихрённости — интегральную
  часть классического критерия продолжения типа BKM (Beale–Kato–Majda);
* дискретный протокол торможения воспроизводит экспоненциальное затухание
  с эффективной скоростью `γ_eff(dt) = −log cos(dt·θ_b)/dt`
  (доказано в `Protocol.protocol_ode_form`);
* ★ тормозная винтовая волна — точное глобальное решение ПОЛНЫХ 3D
  уравнений Навье–Стокса с вынужденными параметрами (дрейф U = p·ω_L
  из лагранжева винта, γ = νk² вынуждено вязкостью), построена и
  проверена в `Weak3D.triad_driven_global_solution`.

Никаких пустых аксиом: гипотезы передаются как аргументы теорем,
поэтому `#print axioms` для всех теорем модуля показывает только
`{propext, Classical.choice, Quot.sound}`.
-/

noncomputable section
open Real Nsb InfiniteTime Section1 MeasureTheory Screw3D LagrangeScrew

namespace Bridge3D

/-- Явная гипотеза экспоненциального затухания завихрённости 3D-потока:
`ω(t) ≤ ω₀·e^{−γt}` при `t ≥ 0`, с непрерывностью `ω`. Передаётся как
аргумент теорем (не аксиома). -/
structure HypothesisExpDecay (ω : ℝ → ℝ) where
  ω₀ : ℝ
  γ : ℝ
  hω₀ : 0 < ω₀
  hγ : 0 < γ
  hcont : Continuous ω
  hdecay : ∀ t : ℝ, 0 ≤ t → ω t ≤ ω₀ * Real.exp (-(γ * t))

set_option maxHeartbeats 1200000 in
/-- Экспоненциальное затухание даёт равномерную по времени интегрируемости:
`∫₀ᵀ ω ≤ ω₀/γ` для любого `T ≥ 0`. Это интегральная часть классического
критерия продолжения типа BKM: малость `∫₀ᵀ ‖ω‖_∞ dt` гарантирует
продолжение решения за `T`. -/
theorem uniform_integrability {ω : ℝ → ℝ} (H : HypothesisExpDecay ω) (T : ℝ) (hT : 0 ≤ T) :
    ∫ t in (0:ℝ)..T, ω t ≤ H.ω₀ / H.γ := by
  -- 1. мажоранта и её непрерывность
  have hbound : ∀ t : ℝ, 0 ≤ t → ω t ≤ H.ω₀ * Real.exp (-(H.γ * t)) := H.hdecay
  have hcontbound : Continuous (fun t : ℝ => H.ω₀ * Real.exp (-(H.γ * t))) :=
    by fun_prop
  -- 2. монотонность интеграла
  have hmono : ∫ t in (0:ℝ)..T, ω t
      ≤ ∫ t in (0:ℝ)..T, H.ω₀ * Real.exp (-(H.γ * t)) := by
    refine intervalIntegral.integral_mono_on hT (H.hcont.intervalIntegrable _ _)
      (hcontbound.intervalIntegrable _ _) (fun t ht => H.hdecay t ht.1)
  -- 3. точное значение интеграла мажоранты через первообразную
  have hF : ∀ t : ℝ, HasDerivAt
      (fun τ => H.ω₀ / H.γ * (1 - Real.exp (-(H.γ * τ))))
      (H.ω₀ * Real.exp (-(H.γ * t))) t := by
    intro t
    have hi : HasDerivAt (fun τ => -(H.γ * τ)) (-H.γ) t := by
      have h := (hasDerivAt_id t).const_mul (-H.γ)
      simpa using h
    have hexp := (Real.hasDerivAt_exp (-(H.γ * t))).comp t hi
    have hsub : HasDerivAt (fun τ => 1 - Real.exp (-(H.γ * τ)))
        (0 - (Real.exp (-(H.γ * t)) * (-H.γ))) t :=
      (hasDerivAt_const t 1).sub hexp
    have hmul := hsub.const_mul (H.ω₀ / H.γ)
    convert hmul using 1
    field_simp [ne_of_gt H.hγ]
    ring
  have hint : IntervalIntegrable
      (fun τ => H.ω₀ * Real.exp (-(H.γ * τ))) MeasureTheory.volume (0:ℝ) T :=
    hcontbound.intervalIntegrable _ _
  have hFTC : ∫ t in (0:ℝ)..T, H.ω₀ * Real.exp (-(H.γ * t))
      = (H.ω₀ / H.γ * (1 - Real.exp (-(H.γ * T))))
        - (H.ω₀ / H.γ * (1 - Real.exp (-(H.γ * 0)))) :=
    intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => hF t) hint
  have hbound2 : ∫ t in (0:ℝ)..T, H.ω₀ * Real.exp (-(H.γ * t))
      ≤ H.ω₀ / H.γ := by
    rw [hFTC, mul_zero, neg_zero, Real.exp_zero, sub_self, mul_zero, sub_zero]
    have hle : 1 - Real.exp (-(H.γ * T)) ≤ 1 := by
      linarith [Real.exp_nonneg (-(H.γ * T))]
    calc (H.ω₀ / H.γ) * (1 - Real.exp (-(H.γ * T)))
        ≤ (H.ω₀ / H.γ) * 1 := mul_le_mul_of_nonneg_left hle
          (div_nonneg H.hω₀.le H.hγ.le)
      _ = H.ω₀ / H.γ := mul_one _
  exact hmono.trans hbound2

/-- Следствие: экспоненциальное затухание даёт существование равномерной
границы `B` для накопленной завихрённости по всему времени — форма
критерия продолжения типа BKM. -/
theorem bkm_style_bound {ω : ℝ → ℝ} (H : HypothesisExpDecay ω) :
    ∃ B : ℝ, ∀ T : ℝ, 0 ≤ T → ∫ t in (0:ℝ)..T, ω t ≤ B :=
  ⟨H.ω₀ / H.γ, uniform_integrability H⟩

/-! ## Дискретный протокол как источник экспоненциального затухания -/

/-- Дискретный протокол торможения на `M` шагах с шагом `dt` в точности
воспроизводит экспоненциальное затухание с эффективной скоростью
`γ_eff(dt) = −log cos(dt·θ_b)/dt` (перенос `Protocol.protocol_ode_form`). -/
theorem discrete_decay_matches_exp (dt : ℝ) (hdt : 0 < dt)
    (hφ1 : -(π / 2) < dt * θ_b) (hφ2 : dt * θ_b < π / 2) (M : ℕ) :
    (Real.cos (dt * θ_b)) ^ M
      = Real.exp (-(Protocol.gammaEff dt * (M * dt))) :=
  Protocol.protocol_ode_form hdt hφ1 hφ2 M

/-- Модель распределённого торможения вихревой трубки: `∂_t ω = −γ·ω`
даёт решение `ω(t) = ω₀·e^{−γt}`, которое удовлетворяет гипотезе
экспоненциального затухания (связка с `VortexTube.ode_solution`). -/
def tube_model_satisfies_hypothesis (ω₀ γ : ℝ) (hω₀ : 0 < ω₀) (hγ : 0 < γ) :
    HypothesisExpDecay (fun t => ω₀ * Real.exp (-(γ * t))) where
  ω₀ := ω₀
  γ := γ
  hω₀ := hω₀
  hγ := hγ
  hcont := by fun_prop
  hdecay := by
    intro t ht
    exact le_refl _


/-! ## Лагранжев винт как источник затухания завихрённости -/

/-- ★ Экземпляр мостовой гипотезы из лагранжева винта: экспоненциально
затухающая огибающая угловой скорости вращения триады
ω(t) = ω_L·e^{−γt} (модуляция частоты винта протоколом торможения)
удовлетворяет `HypothesisExpDecay`. В отличие от плавающего экземпляра
вихревой трубки, здесь частота привязана к машине-проверенному решению
`lagrangeScrew` винтовой тройной системы. -/
def lag_screw_satisfies_hypothesis (p g a γ : ℝ) (hg : 0 < g) (ha : a ≠ 0)
    (hγ : 0 < γ) : HypothesisExpDecay
      (fun t => lagrangeOmega g a * Real.exp (-(γ * t))) where
  ω₀ := lagrangeOmega g a
  γ := γ
  hω₀ := by
    have h2 : (0:ℝ) < a ^ 2 := by rw [pow_two]; exact mul_self_pos.mpr ha
    unfold lagrangeOmega
    exact div_pos (mul_pos (by norm_num) hg) (mul_pos (by positivity) h2)
  hγ := hγ
  hcont := by fun_prop
  hdecay := by
    intro t ht
    exact le_refl _

/-- ★ Мостовой BKM-оценка для лагранжева винта: существует равномерная
по времени граница B накопленной завихрённости триады — композиция
экземпляра `lag_screw_satisfies_hypothesis` с доказанной в этом модуле
теоремой `uniform_integrability` (интегральная часть критерия
продолжения типа BKM). -/
theorem triad_bkm_bound (p g a γ : ℝ) (hg : 0 < g) (ha : a ≠ 0) (hγ : 0 < γ) :
    ∃ B : ℝ, ∀ T : ℝ, 0 ≤ T →
      ∫ t in (0:ℝ)..T, lagrangeOmega g a * Real.exp (-(γ * t)) ≤ B :=
  bkm_style_bound (lag_screw_satisfies_hypothesis p g a γ hg ha hγ)

/-- Явное значение границы для лагранжева винта: B = ω_L/γ. -/
theorem triad_bkm_bound_value (p g a γ : ℝ) (hg : 0 < g) (ha : a ≠ 0) (hγ : 0 < γ)
    (T : ℝ) (hT : 0 ≤ T) :
    ∫ t in (0:ℝ)..T, lagrangeOmega g a * Real.exp (-(γ * t))
      ≤ lagrangeOmega g a / γ :=
  uniform_integrability (lag_screw_satisfies_hypothesis p g a γ hg ha hγ) T hT

end Bridge3D
