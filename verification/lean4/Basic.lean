import Foundation
import Mathlib.Data.Matrix.Basic
import Mathlib.Data.Real.Pi.Bounds
import Mathlib.Tactic

noncomputable section
open Matrix Real Nsb

namespace Section1

def bReference : ℝ := 0.0785
def θ_b : ℝ := Real.arcsin bCorrection

theorem b_pos : 0 < bCorrection := bCorrection_pos
theorem b_lt_one : bCorrection < 1 := bCorrection_lt_one

/-- Точные границы константы: b = 1/(4π+2√3) ≈ 0.06239.
    (Прежний пункт ledger `b_gt_007 : 0.07 < b` был ЛОЖЕН — 0.0785 это
    устаревшее значение b из v1; у v3/скриптов b ≈ 0.0624.) -/
theorem b_gt_062 : (0.062 : ℝ) < bCorrection := by
  unfold bCorrection
  have hπ1 : (3.1415 : ℝ) < Real.pi := Real.pi_gt_d4
  have hπ2 : Real.pi < 3.1416 := Real.pi_lt_d4
  have hs1 : (1.732 : ℝ) < Real.sqrt 3 :=
    (Real.lt_sqrt (show (0:ℝ) ≤ 1.732 by norm_num)).mpr (by norm_num)
  have hs2 : Real.sqrt 3 < 1.7321 :=
    (Real.sqrt_lt' (show (0:ℝ) < 1.7321 by norm_num)).mpr (by norm_num)
  have hp2 : Real.pi * Real.pi < 3.1416 * 3.1416 := by nlinarith [hπ1, hπ2]
  have hps : Real.pi * Real.sqrt 3 < 3.1416 * 1.7321 :=
    lt_of_le_of_lt (mul_le_mul_of_nonneg_right hπ2.le (Real.sqrt_nonneg 3))
      (mul_lt_mul_of_pos_left hs2 (by norm_num : (0:ℝ) < 3.1416))
  rw [lt_div_iff₀ (show (0:ℝ) < 4 * Real.pi^2 + 2 * Real.pi * Real.sqrt 3 by positivity)]
  nlinarith [hp2, hps, hπ1]

theorem b_lt_063 : bCorrection < 0.063 := by
  unfold bCorrection
  have hπ1 : (3.1415 : ℝ) < Real.pi := Real.pi_gt_d4
  have hπ2 : Real.pi < 3.1416 := Real.pi_lt_d4
  have hs1 : (1.732 : ℝ) < Real.sqrt 3 :=
    (Real.lt_sqrt (show (0:ℝ) ≤ 1.732 by norm_num)).mpr (by norm_num)
  have hp2 : 3.1415 * 3.1415 < Real.pi * Real.pi := by nlinarith [hπ1]
  have hps : 3.1415 * 1.732 < Real.pi * Real.sqrt 3 :=
    lt_of_le_of_lt (mul_le_mul_of_nonneg_left hs1.le (by norm_num : (0:ℝ) ≤ 3.1415))
      (mul_lt_mul_of_pos_right hπ1 (Real.sqrt_pos.mpr (by norm_num : (0:ℝ) < 3)))
  rw [div_lt_iff₀ (show (0:ℝ) < 4 * Real.pi^2 + 2 * Real.pi * Real.sqrt 3 by positivity)]
  nlinarith [hp2, hps, hπ2]

theorem sin_θ_b_eq_b : Real.sin θ_b = bCorrection := by
  unfold θ_b
  exact Real.sin_arcsin (by linarith [bCorrection_pos]) (le_of_lt b_lt_one)

def eZ : Fin 3 → ℝ := ![0, 0, 1]

theorem eZ_unit : ‖eZ‖ = 1 := by
  have hle : ‖eZ‖ ≤ 1 := by
    rw [Pi.norm_def]
    exact_mod_cast Finset.sup_le (fun b _ => by
      fin_cases b <;> simp [eZ] <;> norm_num)
  have hge : (1:ℝ) ≤ ‖eZ‖ := by
    have h2 : ‖eZ (2 : Fin 3)‖₊ ≤ Finset.univ.sup (fun b => ‖eZ b‖₊) :=
      Finset.le_sup (f := fun b : Fin 3 => ‖eZ b‖₊) (Finset.mem_univ (2 : Fin 3))
    have h2' : (1:NNReal) ≤ Finset.univ.sup (fun b => ‖eZ b‖₊) := by
      simpa [eZ] using h2
    exact_mod_cast h2'
  exact le_antisymm hle hge

def crossMatrix (n : Fin 3 → ℝ) : Matrix (Fin 3) (Fin 3) ℝ :=
  !![0, -n 2, n 1; n 2, 0, -n 0; -n 1, n 0, 0]

def rodriguesRotation (θ : ℝ) (n : Fin 3 → ℝ) : Matrix (Fin 3) (Fin 3) ℝ :=
  1 + Real.sin θ • crossMatrix n + (1 - Real.cos θ) • (crossMatrix n * crossMatrix n)

def R_b : Matrix (Fin 3) (Fin 3) ℝ := rodriguesRotation θ_b eZ

theorem rodrigues_zero (n : Fin 3 → ℝ) : rodriguesRotation 0 n = 1 := by
  simp [rodriguesRotation, Real.sin_zero, Real.cos_zero]

theorem eZ_euclid : dotProduct eZ eZ = 1 := by
  simp [eZ, dotProduct, Fin.sum_univ_three]

theorem crossMatrix_transpose (n : Fin 3 → ℝ) : (crossMatrix n)ᵀ = -crossMatrix n := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [crossMatrix, Matrix.transpose_apply] <;> ring

/-- K² = n nᵀ − (n·n)·I в явном виде (без гипотез). -/
theorem crossMatrix_mul_self (n : Fin 3 → ℝ) :
    crossMatrix n * crossMatrix n
      = Matrix.of ![![-(n 1 * n 1 + n 2 * n 2), n 0 * n 1, n 0 * n 2],
                   ![n 0 * n 1, -(n 0 * n 0 + n 2 * n 2), n 1 * n 2],
                   ![n 0 * n 2, n 1 * n 2, -(n 0 * n 0 + n 1 * n 1)]] := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [crossMatrix, Matrix.mul_apply, Fin.sum_univ_three] <;> ring

/-- K⁴ = −(n·n)·K² — общий случай тождества K³ = −(n·n)·K (при n·n = 1 это K³ = −K). -/
theorem crossMatrix_pow_four (n : Fin 3 → ℝ) :
    crossMatrix n * (crossMatrix n * (crossMatrix n * crossMatrix n))
      = -(dotProduct n n) • (crossMatrix n * crossMatrix n) := by
  rw [← Matrix.mul_assoc]
  rw [crossMatrix_mul_self n]
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [crossMatrix, Matrix.mul_apply, Fin.sum_univ_three, dotProduct] <;> ring

/-- Ортогональность вращения Родрига для ЕВКЛИДОВА единичного n.
    ВАЖНО: прежняя формулировка с гипотезой `‖n‖ = 1` была ЛОЖНА —
    `‖·‖` на `Fin 3 → ℝ` в Mathlib это sup-норма, а нужна сумма квадратов. -/
theorem rodrigues_orthogonal (θ : ℝ) (n : Fin 3 → ℝ) (hnn : dotProduct n n = 1)
    (hcs : Real.sin θ ^ 2 + Real.cos θ ^ 2 = 1) :
    (rodriguesRotation θ n)ᵀ * rodriguesRotation θ n = 1 := by
  have hKT : (crossMatrix n)ᵀ = -crossMatrix n := crossMatrix_transpose n
  have hK2T : ((crossMatrix n * crossMatrix n))ᵀ = crossMatrix n * crossMatrix n := by
    rw [Matrix.transpose_mul, hKT]; simp
  have hK4 : crossMatrix n * (crossMatrix n * (crossMatrix n * crossMatrix n))
      = -(dotProduct n n) • (crossMatrix n * crossMatrix n) := crossMatrix_pow_four n
  have hcoef : ((2 * (1 - Real.cos θ) - Real.sin θ ^ 2) + -(1 - Real.cos θ) ^ 2 : ℝ) = 0 := by
    have h : ((2 * (1 - Real.cos θ) - Real.sin θ ^ 2) + -(1 - Real.cos θ) ^ 2
        = 1 - Real.sin θ ^ 2 - Real.cos θ ^ 2) := by ring
    rw [h]; linarith [hcs]
  unfold rodriguesRotation
  simp only [Matrix.transpose_add, Matrix.transpose_smul, hKT, hK2T,
    Matrix.transpose_one, smul_neg]
  have hmain : (1 + -(Real.sin θ • crossMatrix n)
        + (1 - Real.cos θ) • (crossMatrix n * crossMatrix n))
      * (1 + Real.sin θ • crossMatrix n + (1 - Real.cos θ) • (crossMatrix n * crossMatrix n))
      = 1 + ((2 * (1 - Real.cos θ) - Real.sin θ ^ 2) • (crossMatrix n * crossMatrix n)
        + (1 - Real.cos θ) ^ 2 • (crossMatrix n * (crossMatrix n * (crossMatrix n * crossMatrix n)))) := by
    simp only [Matrix.mul_add, Matrix.add_mul, Matrix.one_mul, Matrix.mul_one,
      Matrix.mul_smul, Matrix.smul_mul, neg_mul, smul_neg, smul_smul, smul_add,
      Matrix.mul_assoc]
    module
  rw [hmain, hK4, hnn]
  simp only [smul_smul, mul_neg_one, ← add_smul]
  rw [hcoef, zero_smul, add_zero]

theorem R_b_orthogonal : R_bᵀ * R_b = 1 :=
  rodrigues_orthogonal θ_b eZ eZ_euclid (Real.sin_sq_add_cos_sq θ_b)

/-- Технические леммы о нулевой строке литеральной матрицы: при обращении
к элементам нижней строки через `vecHead ∘ vecTail` остаётся «ленивая»
конс-структура. Корректные скалярная и строчная формы (прежде лемма
`vecHead_vecTail_zero_row` применяла `Matrix.vecHead` к скаляру и не
проходила проверку типов — исправлено 2026-11-28). -/
theorem vecHead_vecTail_zero_scalar :
    Matrix.vecHead (Matrix.vecTail (fun _ : Fin 3 => (0:ℝ))) = 0 := rfl

theorem vecHead_vecTail_zero_row :
    Matrix.vecHead (Matrix.vecTail (fun _ : Fin 2 => (fun _ : Fin 3 => (0:ℝ))))
      = (fun _ : Fin 3 => (0:ℝ)) := rfl

/-- Явная форма кососимметрической матрицы на оси z. -/
theorem crossMatrix_eZ : crossMatrix eZ = Matrix.of !![0, -1, 0; 1, 0, 0; 0, 0, 0] := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [crossMatrix, eZ, vecHead_vecTail_zero_scalar, vecHead_vecTail_zero_row]

/-- Явный вид K² для оси z: через общую лемму `crossMatrix_mul_self`
с подстановкой явных значений `eZ`. -/
theorem crossMatrix_eZ_mul_self : crossMatrix eZ * crossMatrix eZ
    = Matrix.of !![-1, 0, 0; 0, -1, 0; 0, 0, 0] := by
  rw [crossMatrix_mul_self eZ]
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [eZ, vecHead_vecTail_zero_scalar, vecHead_vecTail_zero_row]

/-- Квадрат детерминанта вращения Родрига вокруг единичной оси равен 1:
из ортогональности `RᵀR = 1` следует `det R · det R = 1`. -/
theorem rodrigues_det_sq (θ : ℝ) :
    ((rodriguesRotation θ eZ).det) ^ 2 = 1 := by
  have h1 := rodrigues_orthogonal θ eZ eZ_euclid (Real.sin_sq_add_cos_sq θ)
  have h2 : ((rodriguesRotation θ eZ)ᵀ * rodriguesRotation θ eZ).det = 1 := by
    rw [h1]; simp
  rw [Matrix.det_mul, Matrix.det_transpose] at h2
  rw [pow_two]
  exact h2

/-- Непрерывность детерминанта вращения Родрига по углу θ:
матрица зависит от θ через непрерывные sin и cos, детерминант непрерывен. -/
theorem rodrigues_det_continuous :
    Continuous (fun t : ℝ => (rodriguesRotation t eZ).det) := by
  have hM : Continuous (fun t : ℝ => (1 : Matrix (Fin 3) (Fin 3) ℝ)
      + Real.sin t • crossMatrix eZ
      + (1 - Real.cos t) • (crossMatrix eZ * crossMatrix eZ)) := by
    have hsin : Continuous (fun t : ℝ => Real.sin t • crossMatrix eZ) :=
      Real.continuous_sin.smul continuous_const
    have hcos : Continuous (fun t : ℝ => (1 - Real.cos t) • (crossMatrix eZ * crossMatrix eZ)) :=
      (continuous_const.sub Real.continuous_cos).smul continuous_const
    exact (continuous_const.add hsin).add hcos
  simpa only [rodriguesRotation] using hM.matrix_det

/-- det вращения Родрига вокруг единичной оси z равен 1 для ЛЮБОГО угла θ:
`det² = 1` (ортогональность), детерминант непрерывен по θ и `det 1 = 1` при
θ = 0 (`rodrigues_zero`); по промежуточному значению на связном ℝ отклонение
к −1 невозможно. Это усиление прежней теоремы `R_b_det_one` (2026-11-28),
которая не компилировалась: docstring перед `set_option ... in` не парсится
в Lean 4.14, лемма `vecHead_vecTail_zero_row` была некорректна по типам,
а `nlinarith` по нередуцированной цели не завершался. -/
theorem rodrigues_eZ_det (θ : ℝ) : (rodriguesRotation θ eZ).det = 1 := by
  have hval : ∀ t : ℝ, (rodriguesRotation t eZ).det = 1 ∨ (rodriguesRotation t eZ).det = -1 :=
    fun t => sq_eq_one_iff.mp (rodrigues_det_sq t)
  by_contra hne
  have hθ : (rodriguesRotation θ eZ).det = -1 := by
    rcases hval θ with h | h
    · exact absurd h hne
    · exact h
  have hf0 : (rodriguesRotation 0 eZ).det = 1 := by
    rw [rodrigues_zero]; simp
  have hmem : (0:ℝ) ∈ Set.range (fun t => (rodriguesRotation t eZ).det) :=
    mem_range_of_exists_le_of_exists_ge rodrigues_det_continuous
      ⟨θ, by rw [hθ]; norm_num⟩ ⟨0, by rw [hf0]; norm_num⟩
  obtain ⟨t, ht⟩ := hmem
  have ht' : (rodriguesRotation t eZ).det = 0 := ht
  rcases hval t with h | h
  · rw [ht'] at h; simp at h
  · rw [ht'] at h; simp at h

/-- det R_b = 1: частный случай `rodrigues_eZ_det` для угла θ_b. -/
theorem R_b_det_one : R_b.det = 1 := rodrigues_eZ_det θ_b
def sqNorm (u : Fin 3 → ℝ) : ℝ := dotProduct u u

theorem R_b_preserves_norm (u : Fin 3 → ℝ) :
    sqNorm (R_b *ᵥ u) = sqNorm u := by
  unfold sqNorm
  rw [Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, Matrix.mulVec_mulVec,
    R_b_orthogonal, Matrix.one_mulVec]

end Section1
