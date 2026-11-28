import Foundation
import Basic
import BrakingForm
import Mathlib.Tactic

/-!
# Бесконечный горизонт протокола торможения

Модуль замыкает поведение b-протокола на бесконечном числе шагов:
* геометрическое затухание степеней косинуса (`cos^n φ → 0` при `n → ∞`);
* затухание завихрённости одной моды и конечной суперпозиции мод
  до нуля на бесконечном горизонте;
* монотонность и сходимость энергии итераций;
* ★ глобальная теорема протокола в 2D-модели: при любом числе шагов
  протокол (a) сохраняет бездивергентность каждой моды, (b) не инжектирует
  энергию (для мод с вещественным волновым вектором — см. честное
  замечание ниже), (c) затухает суммарную завихрённость до нуля при `n → ∞`.

Честное замечание: лерэ-проекция `leray` с знаменателем `K2c = k₀² + k₁²`
является ортогональной проекцией (и потому не наращивает энергию) только
для вещественных волновых векторов: для комплексного `k` формула
`u − (k·u/K2)·k` не является ортогональной проекцией, и энергия может
возрастать (численная проверка: `k₀ = 1, k₁ = 2i, u = (1,1)` даёт рост
`2 → 25/9`). Поэтому часть (b) глобальной теоремы сформулирована с явной
гипотезой вещественности волновых векторов — без попыток выдать желаемое
за доказанное.
-/

noncomputable section
open Real Complex Braking2D Protocol Section1 Nsb Filter

namespace InfiniteTime

/-! ## Вспомогательные леммы о вещественных комплексных числах -/

/-- Комплексное число с нулевой мнимой частью равно вещественной части. -/
theorem ofReal_eq_of_im_zero (z : ℂ) (hz : z.im = 0) : z = (z.re : ℂ) :=
  Complex.ext_iff.mpr ⟨rfl, hz⟩

/-- K2c вещественных комплексных чисел — вещественное число. -/
theorem K2c_ofReal (r₁ r₂ : ℝ) : K2c (r₁ : ℂ) (r₂ : ℂ) = ((r₁ * r₁ + r₂ * r₂ : ℝ) : ℂ) := by
  rw [K2c]
  push_cast
  ring

/-! ## Геометрическое затухание степеней косинуса -/

/-- Для угла из диапазона протокола `0 < φ < π/2` последовательность
`cos^n φ` стремится к нулю при `n → ∞`. -/
theorem cos_pow_tendsto_zero {φ : ℝ} (h1 : 0 < φ) (h2 : φ < π / 2) :
    Tendsto (fun n : ℕ => (Real.cos φ) ^ n) atTop (nhds 0) :=
  tendsto_pow_atTop_nhds_zero_of_lt_one (le_of_lt (cos_pos (by linarith [Real.pi_pos]) h2))
    (cos_lt_one h1 (by linarith [h2, Real.pi_pos]))

/-! ## Затухание завихрённости одной моды -/

/-- Модуль-равенство: завихрённость после `n` шагов равна `cos^n φ · ω̂₀`,
по модулю — `cos^n φ · |ω̂₀|`. -/
theorem vort_abs_eq (φ k₀ k₁ : ℝ) (u : ℂ × ℂ)
    (hk2 : K2c (k₀ : ℂ) (k₁ : ℂ) ≠ 0) (hdf : modeDot (k₀ : ℂ) (k₁ : ℂ) u = 0)
    (h1 : 0 < φ) (h2 : φ < π / 2) (n : ℕ) :
    Complex.abs (vort (k₀ : ℂ) (k₁ : ℂ)
        (brakingIter (Real.cos φ) (Real.sin φ) (k₀ : ℂ) (k₁ : ℂ) n u))
      = (Real.cos φ) ^ n * Complex.abs (vort (k₀ : ℂ) (k₁ : ℂ) u) := by
  rw [vort_brakingIter (Real.cos φ) (Real.sin φ) (k₀ : ℂ) (k₁ : ℂ) hk2 u hdf n,
    map_mul, map_pow, Complex.abs_ofReal,
    _root_.abs_of_nonneg (le_of_lt (cos_pos (by linarith [Real.pi_pos]) h2))]

/-- ★ ЗАТУХАНИЕ НА БЕСКОНЕЧНОМ ГОРИЗОНТЕ (одна мода): завихрённость
бездивергентной моды после `n` шагов протокола стремится к нулю при `n → ∞`. -/
theorem vort_tendsto_zero (φ k₀ k₁ : ℝ) (u : ℂ × ℂ)
    (hk2 : K2c (k₀ : ℂ) (k₁ : ℂ) ≠ 0) (hdf : modeDot (k₀ : ℂ) (k₁ : ℂ) u = 0)
    (h1 : 0 < φ) (h2 : φ < π / 2) :
    Tendsto (fun n : ℕ => vort (k₀ : ℂ) (k₁ : ℂ)
        (brakingIter (Real.cos φ) (Real.sin φ) (k₀ : ℂ) (k₁ : ℂ) n u))
      atTop (nhds 0) := by
  rw [tendsto_zero_iff_norm_tendsto_zero]
  have habs : ∀ n : ℕ,
      ‖vort (k₀ : ℂ) (k₁ : ℂ)
        (brakingIter (Real.cos φ) (Real.sin φ) (k₀ : ℂ) (k₁ : ℂ) n u)‖
      = (Real.cos φ) ^ n * ‖vort (k₀ : ℂ) (k₁ : ℂ) u‖ := by
    intro n
    rw [Complex.norm_eq_abs (vort (k₀ : ℂ) (k₁ : ℂ)
        (brakingIter (Real.cos φ) (Real.sin φ) (k₀ : ℂ) (k₁ : ℂ) n u)),
      Complex.norm_eq_abs (vort (k₀ : ℂ) (k₁ : ℂ) u),
      vort_abs_eq φ k₀ k₁ u hk2 hdf h1 h2 n]
  simp only [habs]
  simpa using (cos_pow_tendsto_zero h1 h2).mul tendsto_const_nhds

/-! ## Затухание завихрённости суперпозиции мод -/

/-- ★ СУПЕРПОЗИЦИЯ: суммарная завихрённость конечной суперпозиции
бездивергентных мод стремится к нулю при числе шагов `m → ∞`
(для любого угла поворота с `0 < c < 1`). -/
theorem totalVort_tendsto_zero (c s : ℝ) (h1 : 0 < c) (h2 : c < 1)
    {n : ℕ} (S : ModeSuperpos n) :
    Tendsto (fun m : ℕ => totalVort (iterSuperpos c s m S)) atTop (nhds 0) := by
  rw [tendsto_zero_iff_norm_tendsto_zero]
  have habs : ∀ m : ℕ, ‖totalVort (iterSuperpos c s m S)‖
      = c ^ m * ‖totalVort S‖ := by
    intro m
    rw [Complex.norm_eq_abs (totalVort (iterSuperpos c s m S)),
      Complex.norm_eq_abs (totalVort S), vort_brakingIter_superpos c s S m,
      map_mul, map_pow, Complex.abs_ofReal, _root_.abs_of_nonneg (le_of_lt h1)]
  simp only [habs]
  simpa using (tendsto_pow_atTop_nhds_zero_of_lt_one (le_of_lt h1) h2).mul
    tendsto_const_nhds

/-! ## Энергия итераций: монотонность и сходимость -/

/-- Энергия моды после `n` шагов протокола не превосходит начальную
(для любого `n`). -/
theorem energy_iter_le (c s k₀ k₁ : ℝ) (hcs : c ^ 2 + s ^ 2 = 1)
    (hK2 : k₀ * k₀ + k₁ * k₁ ≠ 0) (u : ℂ × ℂ) (n : ℕ) :
    energy (brakingIter c s (k₀ : ℂ) (k₁ : ℂ) n u) ≤ energy u := by
  induction n with
  | zero => exact le_refl _
  | succ n ih =>
    exact (brakingStep_energy_le c s k₀ k₁ hcs hK2
      (brakingIter c s (k₀ : ℂ) (k₁ : ℂ) n u)).trans ih

/-- Композиция итераций: `n + k` шагов = `k` шагов поверх `n` шагов. -/
theorem brakingIter_add (c s : ℝ) (k₀ k₁ : ℂ) (u : ℂ × ℂ) (n k : ℕ) :
    brakingIter c s k₀ k₁ (n + k) u
      = brakingIter c s k₀ k₁ k (brakingIter c s k₀ k₁ n u) := by
  induction k with
  | zero => simp [brakingIter]
  | succ k ih =>
    rw [Nat.add_succ, brakingIter, ih]
    rfl

/-- Энергия итераций анти-монотонна (не возрастает с номером шага). -/
theorem energy_iter_antitone (c s k₀ k₁ : ℝ) (hcs : c ^ 2 + s ^ 2 = 1)
    (hK2 : k₀ * k₀ + k₁ * k₁ ≠ 0) (u : ℂ × ℂ) :
    Antitone (fun n : ℕ => energy (brakingIter c s (k₀ : ℂ) (k₁ : ℂ) n u)) := by
  intro n m hnm
  have hsplit : brakingIter c s (k₀ : ℂ) (k₁ : ℂ) m u
      = brakingIter c s (k₀ : ℂ) (k₁ : ℂ) (m - n)
        (brakingIter c s (k₀ : ℂ) (k₁ : ℂ) n u) := by
    have hkey : n + (m - n) = m := by omega
    rw [← brakingIter_add c s (k₀ : ℂ) (k₁ : ℂ) u n (m - n), hkey]
  show energy (brakingIter c s (k₀ : ℂ) (k₁ : ℂ) m u)
    ≤ energy (brakingIter c s (k₀ : ℂ) (k₁ : ℂ) n u)
  rw [hsplit]
  exact energy_iter_le c s k₀ k₁ hcs hK2 _ (m - n)

/-- ★ ЭНЕРГИЯ НА БЕСКОНЕЧНОМ ГОРИЗОНТЕ: последовательность энергий итераций
анти-монотонна и ограничена снизу нулём, поэтому сходится к некоторому
пределу `Einf` (энергию протокол не наращивает и не обнуляет мгновенно). -/
theorem energy_iter_tendsto (c s k₀ k₁ : ℝ) (hcs : c ^ 2 + s ^ 2 = 1)
    (hK2 : k₀ * k₀ + k₁ * k₁ ≠ 0) (u : ℂ × ℂ) :
    ∃ Einf : ℝ, Tendsto (fun n : ℕ => energy (brakingIter c s (k₀ : ℂ) (k₁ : ℂ) n u))
      atTop (nhds Einf) := by
  rcases tendsto_of_antitone (energy_iter_antitone c s k₀ k₁ hcs hK2 u) with hbot | ⟨L, hL⟩
  · exfalso
    have hnonneg : ∀ n : ℕ, 0 ≤ energy (brakingIter c s (k₀ : ℂ) (k₁ : ℂ) n u) := by
      intro n
      unfold energy
      exact add_nonneg (Complex.normSq_nonneg _) (Complex.normSq_nonneg _)
    have hev := hbot.eventually_lt_atBot (-1)
    obtain ⟨n, hn⟩ := hev.exists
    have h0 := hnonneg n
    linarith
  · exact ⟨L, hL⟩


/-- Поле волновых векторов суперпозиции сохраняется при итерациях. -/
theorem iterSuperpos_k (c s : ℝ) {n : ℕ} (S : ModeSuperpos n) (m : ℕ) (j : Fin n) :
    (iterSuperpos c s m S).k j = S.k j := by
  induction m with
  | zero => rfl
  | succ m ih =>
    simp only [iterSuperpos, stepSuperpos]
    exact ih

/-! ## ★ Глобальная теорема протокола (2D-модель) -/

/-- ★ ГЛОБАЛЬНАЯ ТЕОРЕМА ПРОТОКОЛА (2D-модель, бесконечный горизонт):
для конечной суперпозиции бездивергентных мод с вещественными волновыми
векторами протокол торможения при ЛЮБОМ числе шагов:
(a) сохраняет бездивергентность каждой моды;
(b) не инжектирует энергию (суммарная энергия не превосходит начальную);
(c) на бесконечном горизонте затухает суммарную завихрённость до нуля.
Гипотеза вещественности волновых векторов существенна: лерэ-проекция
`leray` со знаменателем `K2c = k₀² + k₁²` является ортогональной проекцией
(и не наращивает энергию) только при вещественном `k` — см. честное
замечание в начале модуля. -/
theorem protocol_global_2d (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1)
    (h1 : 0 < c) (h2 : c < 1) {n : ℕ} (S : ModeSuperpos n)
    (hreal : ∀ j, (S.k j).1.im = 0 ∧ (S.k j).2.im = 0) :
    (∀ j (m : ℕ), modeDot (S.k j).1 (S.k j).2
        ((iterSuperpos c s m S).u j) = 0)
      ∧ (∀ m : ℕ, (∑ j, energy ((iterSuperpos c s m S).u j))
          ≤ ∑ j, energy (S.u j))
      ∧ Tendsto (fun m : ℕ => totalVort (iterSuperpos c s m S))
          atTop (nhds 0) := by
  refine ⟨?_, ?_, ?_⟩
  · intro j m
    induction m with
    | zero => exact S.hdf j
    | succ m ih =>
      have hstep := brakingStep_div_free c s (S.k j).1 (S.k j).2
        (S.hk2 j) ((iterSuperpos c s m S).u j)
      simp only [iterSuperpos, stepSuperpos]
      rw [iterSuperpos_k c s S m j]
      exact hstep
  · intro m
    induction m with
    | zero => exact le_refl _
    | succ m ih =>
      have hstep : ∀ j, energy ((iterSuperpos c s (m + 1) S).u j)
          ≤ energy ((iterSuperpos c s m S).u j) := by
        intro j
        have hcast1 : (S.k j).1 = ((S.k j).1.re : ℂ) :=
          ofReal_eq_of_im_zero _ (hreal j).1
        have hcast2 : (S.k j).2 = ((S.k j).2.re : ℂ) :=
          ofReal_eq_of_im_zero _ (hreal j).2
        have hcastm1 : ((iterSuperpos c s m S).k j).1 = ((S.k j).1.re : ℂ) := by
          rw [iterSuperpos_k c s S m j]
          exact hcast1
        have hcastm2 : ((iterSuperpos c s m S).k j).2 = ((S.k j).2.re : ℂ) := by
          rw [iterSuperpos_k c s S m j]
          exact hcast2
        have hK2re : (S.k j).1.re * (S.k j).1.re
            + (S.k j).2.re * (S.k j).2.re ≠ 0 := by
          intro h0
          apply S.hk2 j
          rw [hcast1, hcast2, K2c_ofReal, h0]
          simp
        have hstep' := brakingStep_energy_le c s (S.k j).1.re (S.k j).2.re
          hcs hK2re ((iterSuperpos c s m S).u j)
        rw [← hcastm1, ← hcastm2] at hstep'
        exact hstep'
      have hsum := Finset.sum_le_sum (s := (Finset.univ : Finset (Fin n))) (fun j _ => hstep j)
      exact hsum.trans ih
  · exact totalVort_tendsto_zero c s h1 h2 S

set_option maxHeartbeats 1200000 in
/-- Следствие для угла протокола `φ = dt·θ_b` (как в скриптах):
глобальные оценки 2D-модели выполнены для любого шага дискретизации `dt > 0`. -/
theorem protocol_global_2d_angle (dt : ℝ) (hdt : 0 < dt) (hφ2 : dt * θ_b < π / 2)
    {n : ℕ} (S : ModeSuperpos n)
    (hreal : ∀ j, (S.k j).1.im = 0 ∧ (S.k j).2.im = 0) :
    (∀ j (m : ℕ), modeDot (S.k j).1 (S.k j).2
        ((iterSuperpos (Real.cos (dt * θ_b)) (Real.sin (dt * θ_b)) m S).u j) = 0)
      ∧ (∀ m : ℕ, (∑ j, energy
          ((iterSuperpos (Real.cos (dt * θ_b)) (Real.sin (dt * θ_b)) m S).u j))
          ≤ ∑ j, energy (S.u j))
      ∧ Tendsto (fun m : ℕ => totalVort
          (iterSuperpos (Real.cos (dt * θ_b)) (Real.sin (dt * θ_b)) m S))
          atTop (nhds 0) := by
  have hphi : 0 < dt * θ_b := mul_pos hdt theta_b_pos
  have h1 : 0 < Real.cos (dt * θ_b) :=
    cos_pos (by linarith [hphi, Real.pi_pos]) hφ2
  have hcs : Real.cos (dt * θ_b) ^ 2 + Real.sin (dt * θ_b) ^ 2 = 1 := by
    rw [add_comm]
    exact Real.sin_sq_add_cos_sq _
  have h2 : Real.cos (dt * θ_b) < 1 := cos_lt_one hphi (by linarith [hφ2, Real.pi_pos])
  exact protocol_global_2d (Real.cos (dt * θ_b)) (Real.sin (dt * θ_b)) hcs h1 h2 S hreal

end InfiniteTime
