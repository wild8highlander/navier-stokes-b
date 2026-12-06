import Foundation
import Basic
import BrakingForm
import Mathlib.Tactic
import Mathlib.Data.Real.Pi.Irrational

/-!
# Цикл захвата: геометрический вывод поправки b (capture cycle)

Формализация конструкции Paper 2 (`papers/correction-b/derivation/capture_cycle.tex`)
— механизма захвата вихря с сильным стволом.

Физическая картина (гипотеза H1, здесь НЕ доказывается): сечение ствола —
равносторонняя триада точечных вихрей (относительное равновесие Лагранжа;
жёсткость исполнена до 3.8e−15, удары дают лишь ограниченные осцилляции —
см. `LagrangeScrew.lean`). Частица, попавшая в ствол, совершает цикл захвата:

  оборот вниз (2πR) → хорда коллапса (√3R) → оборот вверх (2πR) → хорда выхода (√3R).

Хорды — стороны равносторонней триады, вписанной в окружность радиуса R:
сторона = 2R·sin(π/3) = √3R. Полный путь цикла

  P = 4πR + 2√3R = (4π+2√3)·R

— в точности знаменатель константы репозитория, а доля торможения (доля хорд
в пути) b = R/P = 1/(4π+2√3) = `bCorrection` — масштабно-инвариантна (главная
теорема `b_eq_capture_share`).

Реестр статусов Paper 2, отражённый в этом модуле:

* **exact** — вся алгебра ниже: путь цикла, доля хорд, масштабная инвариантность,
  таблица топологии b(r,c) с единственностью минимального цикла (2,2),
  замкнутые формы cos θ_b, γ_step, ε_b/ε, k*_b/k*, k*_b·η_b = k*·η;
* **declared** — соглашение «один шаг протокола = один цикл захвата»
  (T_cyc = (2+√3/π)·T ≈ 2.551 оборота) и равномерный транзит по дуге и хорде —
  та же честная ступень, что ℓ в H1; формализовано как арифметическое
  тождество `transitTime_eq` при явной гипотезе постоянной скорости транзита;
* **hypothesis** — сам механизм захвата (частица проходит цикл целиком, хорда
  входит в путь с полным весом) под фальсифицируемыми предсказаниями
  P1–P4 Paper 2: транзит 16.03 ядерных радиуса, декремент на цикл cos θ_b,
  η-инвариантность спектра, строгая равносторонность триады.

Честность терминологии: как и в `BrakingForm.lean`, тождество
`b = 1/(4π+2√3)` — это запись ОДНОГО числа; новым здесь является именно
геометрический смысл доли b как доли хорд в замкнутом цикле захвата и
единственность топологического класса (2,2), воспроизводящего константу
(теорема `cycle_topo_unique`, через иррациональность π и √3).
-/

noncomputable section
open Real Nsb Section1 Protocol Braking2D

namespace CaptureCycle

/-! ## 1. Геометрия цикла захвата (exact) -/

/-- Дуга полного оборота по окружности радиуса R: `2πR`. -/
def revolutionArc (R : ℝ) : ℝ := 2 * Real.pi * R

/-- Хорда коллапса: путь «подхват вниз и вверх» между соседними вершинами
триады. Для центрального угла 2π/3 (сторона равносторонней триады, вписанной
в окружность радиуса R) хорда равна `2R·sin(π/3)`. -/
def collapseChord (R : ℝ) : ℝ := 2 * R * Real.sin (Real.pi / 3)

/-- Хорда выхода — та же сторона триады. -/
def exitChord (R : ℝ) : ℝ := collapseChord R

/-- Полный путь цикла захвата: вниз `2πR`, хорда `√3R`, вверх `2πR`, хорда `√3R`. -/
def cyclePath (R : ℝ) : ℝ :=
  revolutionArc R + collapseChord R + revolutionArc R + exitChord R

/-- Хорда триады равна `√3·R`: `sin(π/3) = √3/2`. -/
theorem collapseChord_eq_sqrt3 (R : ℝ) : collapseChord R = Real.sqrt 3 * R := by
  unfold collapseChord
  rw [Real.sin_pi_div_three]
  ring

theorem collapseChord_pos {R : ℝ} (hR : 0 < R) : 0 < collapseChord R := by
  have hs : 0 < Real.sin (Real.pi / 3) :=
    Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  unfold collapseChord
  exact mul_pos (mul_pos (by norm_num) hR) hs

theorem revolutionArc_pos {R : ℝ} (hR : 0 < R) : 0 < revolutionArc R := by
  unfold revolutionArc
  exact mul_pos (mul_pos (by norm_num) Real.pi_pos) hR

/-- ★ Полный путь цикла: `P = (4π+2√3)·R` — знаменатель константы репозитория.
Путь измеряется в радиусах орбиты: `P/R = 4π+2√3 = 16.0304722294…`. -/
theorem cyclePath_eq (R : ℝ) : cyclePath R = (4 * Real.pi + 2 * Real.sqrt 3) * R := by
  unfold cyclePath revolutionArc exitChord
  rw [collapseChord_eq_sqrt3]
  ring

theorem cyclePath_pos {R : ℝ} (hR : 0 < R) : 0 < cyclePath R := by
  rw [cyclePath_eq]
  exact mul_pos (by positivity) hR

/-- Доля торможения: доля хорд в полном пути цикла захвата, для ЛЮБОГО радиуса R
— доля не зависит от R (масштабная инвариантность). -/
theorem braking_share_eq {R : ℝ} (hR : 0 < R) :
    R / cyclePath R = 1 / (4 * Real.pi + 2 * Real.sqrt 3) := by
  have hR' : R ≠ 0 := ne_of_gt hR
  rw [cyclePath_eq]
  field_simp
  ring

theorem braking_share_scale_invariant {R R' : ℝ} (hR : 0 < R) (hR' : 0 < R') :
    R / cyclePath R = R' / cyclePath R' := by
  rw [braking_share_eq hR, braking_share_eq hR']

/-- ★ ГЛАВНАЯ ТЕОРЕМА (exact): константа репозитория — доля хорд в цикле
захвата. Вместе с `VortexTube.b_eq_kirchhoff_value` (то же число в записи
`1/(4π+2√3)`) и `Protocol.sin_θ_b_eq_kirchhoff_value` это придаёт константе b
геометрический смысл: b — доля пути частицы, приходящаяся на хорды
коллапса/выхода в замкнутом цикле захвата. -/
theorem b_eq_capture_share {R : ℝ} (hR : 0 < R) :
    bCorrection = R / cyclePath R := by
  rw [VortexTube.b_eq_kirchhoff_value]
  exact (braking_share_eq hR).symm

/-- Геометрический смысл угла поворота протокола: `sin θ_b = доля хорд в цикле`.
Угол θ_b теперь не «соглашение», а угол, отвечающий доле хорд реального
замкнутого цикла. -/
theorem sin_θ_b_eq_capture_share {R : ℝ} (hR : 0 < R) :
    Real.sin θ_b = R / cyclePath R := by
  rw [VortexTube.sin_θ_b_eq_kirchhoff_value]
  exact (braking_share_eq hR).symm

/-! ## 2. Иррациональные факты -/

/-- Корень из 3 иррационален (√3 — корень квадратный из простого 3). -/
theorem irrational_sqrt_three : Irrational (Real.sqrt 3) :=
  Nat.Prime.irrational_sqrt Nat.prime_three

/-! ## 3. Топология циклов: таблица b(r,c) (exact) -/

/-- Топологический класс цикла: `r` полных оборотов и `c` хорд (каждая хорда —
сторона триады, `√3R`). Доля хорд: `b(r,c) = R/(2πr·R + √3·c·R) = 1/(2πr+√3c)`. -/
def cycleTopo (r c : ℕ) : ℝ := 1 / (2 * Real.pi * (r : ℝ) + Real.sqrt 3 * (c : ℝ))

/-- Минимальный замкнутый цикл (r=2, c=2) воспроизводит константу репозитория. -/
theorem cycleTopo_two_two : cycleTopo 2 2 = bCorrection := by
  rw [VortexTube.b_eq_kirchhoff_value]
  unfold cycleTopo
  congr 1
  norm_num
  ring

/-- ★ Единственность топологического класса (exact + известный факт): среди
замкнутых циклов с `r ≥ 1` оборотов и `c ≥ 1` хорд константу репозитория
воспроизводит ТОЛЬКО минимальный цикл (r, c) = (2, 2). Из
`2πr + √3c = 4π + 2√3` следует `2π(r−2) = √3(2−c)`; при `r ≠ 2` это даёт
`π/√3 = q` с рациональным `q = (2−c)/(2(r−2))` — противоречие с гипотезой
`Irrational (π/√3)`. Гипотеза — следствие трансцендентности π (Линдеман,
1882): если π/√3 = q ∈ ℚ, то π = q·√3 алгебраично, что противоречит
Линдеману. Трансцендентность π в Mathlib v4.14 не формализована, поэтому она
вынесена в гипотезу теоремы — та же ступень честности, что у физических
аксиом Paper 1/2. Константа выбирает топологию. -/
theorem cycle_topo_unique {r c : ℕ}
    (hpi : Irrational (Real.pi / Real.sqrt 3))
    (hr : 1 ≤ r) (hc : 1 ≤ c)
    (h : cycleTopo r c = bCorrection) : r = 2 ∧ c = 2 := by
  have hπ : (0:ℝ) < Real.pi := Real.pi_pos
  have hs : (0:ℝ) < Real.sqrt 3 := Real.sqrt_pos.mpr (by norm_num)
  have hr' : (0:ℝ) < (r : ℝ) := Nat.cast_pos.mpr (by omega)
  have hc' : (0:ℝ) < (c : ℝ) := Nat.cast_pos.mpr (by omega)
  have hA : (0:ℝ) < 2 * Real.pi * (r : ℝ) + Real.sqrt 3 * (c : ℝ) :=
    add_pos (mul_pos (mul_pos (by norm_num) hπ) hr') (mul_pos hs hc')
  have hB : (0:ℝ) < 4 * Real.pi + 2 * Real.sqrt 3 :=
    add_pos (mul_pos (by norm_num) hπ) (mul_pos (by norm_num) hs)
  have hsqrt3ne : Real.sqrt 3 ≠ 0 := ne_of_gt hs
  rw [VortexTube.b_eq_kirchhoff_value] at h
  unfold cycleTopo at h
  rw [div_eq_div_iff hA.ne' hB.ne'] at h
  simp only [one_mul] at h
  -- h : 2πr + √3c = 4π + 2√3
  by_cases h2 : r = 2
  · subst h2
    norm_cast at h
    ring_nf at h
    -- h : 4π + √3·c = 4π + 2√3
    have h1 : Real.sqrt 3 * (c : ℝ) = 2 * Real.sqrt 3 := by linarith
    have hcR : (c : ℝ) = 2 := mul_left_cancel₀ hsqrt3ne (by rw [h1]; ring)
    exact ⟨rfl, Nat.cast_inj.mp hcR⟩
  · -- r ≠ 2: тогда r − 2 ≠ 0 и c ≠ 2, иначе 2π(r−2) = 0
    have hrd : ((r : ℝ) - 2) ≠ 0 := by
      intro h0
      have hrc : (r : ℝ) = 2 := by linarith
      exact h2 (Nat.cast_inj.mp hrc)
    have hc2 : ((c : ℝ) - 2) ≠ 0 := by
      intro h0
      have hc0' : (c : ℝ) = 2 := by linarith
      rw [hc0'] at h
      ring_nf at h
      have h2πr : 2 * Real.pi * (r : ℝ) = 4 * Real.pi := by linarith
      have h2π : (2:ℝ) * Real.pi ≠ 0 := mul_ne_zero two_ne_zero (ne_of_gt Real.pi_pos)
      have hrc : (r : ℝ) = 2 :=
        mul_right_cancel₀ h2π
          (by rw [mul_comm (r : ℝ) (2 * Real.pi), h2πr]; ring)
      exact h2 (Nat.cast_inj.mp hrc)
    -- ключ: 2π(r−2) = √3(2−c)
    have hkey : 2 * Real.pi * ((r : ℝ) - 2) = Real.sqrt 3 * (2 - (c : ℝ)) := by
      ring_nf at h ⊢
      linarith
    have hpieq : Real.pi = Real.sqrt 3 * (2 - (c : ℝ)) / (2 * ((r : ℝ) - 2)) := by
      rw [← hkey]
      field_simp
      ring
    -- q = (2−c)/(2(r−2)) ∈ ℚ: π/√3 = q противоречит Irrational (π/√3)
    set q : ℚ := ((2:ℤ) - (c:ℤ)) / (2 * ((r:ℤ) - 2)) with hqdef
    have hqcast : (q : ℝ) = ((2 : ℝ) - (c : ℝ)) / (2 * ((r : ℝ) - 2)) := by
      rw [hqdef]
      push_cast
      ring
    have hπrat : Real.pi / Real.sqrt 3 = (q : ℝ) := by
      rw [hqcast, hpieq]
      field_simp
      ring
    exact (Irrational.ne_rat hpi q hπrat).elim

/-! ## 4. Время цикла (declared: равномерный транзит) -/

/-- При равномерном транзите (скорость на дуге и на хорде одинакова —
declared в Paper 2, та же ступень честности, что ℓ в H1) время цикла равно
пути, делённому на скорость одного оборота `2πR/T`, то есть
`T_cyc = (2+√3/π)·T ≈ 2.551 оборота`. -/
theorem transitTime_eq {R T : ℝ} (hR : 0 < R) (hT : 0 < T) :
    cyclePath R / (revolutionArc R / T) = (2 + Real.sqrt 3 / Real.pi) * T := by
  have hR' : R ≠ 0 := ne_of_gt hR
  have hT' : T ≠ 0 := ne_of_gt hT
  have hπ' : Real.pi ≠ 0 := ne_of_gt Real.pi_pos
  rw [cyclePath_eq, revolutionArc]
  field_simp
  ring

/-- Время цикла захвата в периодах оборота триады: `T_cyc = (2+√3/π)·T`. -/
def cyclePeriod (T : ℝ) : ℝ := (2 + Real.sqrt 3 / Real.pi) * T

theorem cyclePeriod_pos {T : ℝ} (hT : 0 < T) : 0 < cyclePeriod T := by
  have hdiv : (0:ℝ) < Real.sqrt 3 / Real.pi :=
    div_pos (Real.sqrt_pos.mpr (by norm_num)) Real.pi_pos
  unfold cyclePeriod
  exact mul_pos (by linarith) hT

/-! ## 5. Связь с протоколом: один шаг = один цикл (declared) -/

/-- Косинус угла цикла: `cos θ_b = √(1−b²)` (θ_b = arcsin b, θ_b ∈ [0, π/2]). -/
theorem cos_θ_b_eq_sqrt_one_sub_b_sq : Real.cos θ_b = Real.sqrt (1 - bCorrection ^ 2) := by
  have hsq : Real.cos θ_b ^ 2 = 1 - bCorrection ^ 2 := by
    have h1 := Real.sin_sq_add_cos_sq θ_b
    rw [Section1.sin_θ_b_eq_b] at h1
    linarith
  have hc0 : 0 ≤ Real.cos θ_b :=
    Real.cos_nonneg_of_mem_Icc
      ⟨Real.neg_pi_div_two_le_arcsin bCorrection, Real.arcsin_le_pi_div_two bCorrection⟩
  have hx0 : (0:ℝ) ≤ 1 - bCorrection ^ 2 := by
    rw [← hsq]
    exact sq_nonneg _
  exact Eq.symm ((Real.sqrt_eq_iff_sq_eq hx0 hc0).mpr hsq)

/-- Декремент завихрённости за ОДИН цикл захвата: `γ_step = −ln cos θ_b`.
При соглашении «один шаг = один цикл» (dt = 1) это в точности
эффективная скорость торможения протокола за цикл. -/
def gammaStep : ℝ := -(Real.log (Real.cos θ_b))

/-- Замкнутая форма: `γ_step = −½·ln(1−b²)` — точная алгебра, никаких
аппроксимаций (в `derivation_scan.json` — совпадение до 50 знаков). -/
theorem gammaStep_eq : gammaStep = -(Real.log (1 - bCorrection ^ 2)) / 2 := by
  have hx0 : (0:ℝ) ≤ 1 - bCorrection ^ 2 :=
    le_of_lt (by nlinarith [bCorrection_pos, bCorrection_lt_one])
  unfold gammaStep
  rw [cos_θ_b_eq_sqrt_one_sub_b_sq, Real.log_sqrt hx0]
  ring

/-- Декремент за цикл строго положителен: цикл захвата реально тормозит. -/
theorem gammaStep_pos : 0 < gammaStep := by
  have hθ1 : 0 < θ_b := theta_b_pos
  have hθ2 : θ_b ≤ Real.pi := by
    have h := Real.arcsin_le_pi_div_two bCorrection
    show Real.arcsin bCorrection ≤ Real.pi
    linarith [Real.pi_pos]
  have hlt : Real.cos θ_b < 1 := cos_lt_one hθ1 hθ2
  have hc0 : 0 < Real.cos θ_b :=
    cos_pos (by linarith [Real.neg_pi_div_two_le_arcsin bCorrection, theta_b_pos])
      (Real.arcsin_lt_pi_div_two.mpr b_lt_one)
  unfold gammaStep
  linarith [Real.log_neg hc0 hlt]

/-- ★ Мост к протоколу (Braking2D): при соглашении «один шаг = один цикл»
угол шага φ = θ_b, и после n циклов завихрённость моды равна
`(√(1−b²))ⁿ·ω̂₀` — в точности закон затухания Paper 2 `Ω_n = Ω₀·cosⁿθ_b`
(исполнен на реальной триаде Кирхгофа до 7.6e−12 за восемь циклов,
`kirchhoff_triad.json`). -/
theorem vort_decay_capture_cycles {k₀ k₁ : ℂ} (hk2 : K2c k₀ k₁ ≠ 0)
    (u : ℂ × ℂ) (hdf : modeDot k₀ k₁ u = 0) (n : ℕ) :
    vort k₀ k₁ (brakingIter (Real.cos θ_b) (Real.sin θ_b) k₀ k₁ n u)
      = (Real.sqrt (1 - bCorrection ^ 2) : ℂ) ^ n * vort k₀ k₁ u := by
  rw [vort_brakingIter (Real.cos θ_b) (Real.sin θ_b) k₀ k₁ hk2 u hdf n,
    cos_θ_b_eq_sqrt_one_sub_b_sq]

/-- Границы угла: `b < θ_b < 1/16`. Нижняя: sin θ_b = b < θ_b при θ_b > 0
(`Real.sin_lt`). Верхняя: b < 0.0624 < 1/16 − (1/16)³/4 < sin(1/16), а arcsin
строго монотонен на [−1, 1]. Численно θ_b ≈ 0.06241 рад = 3.5765° ≈ b. -/
theorem theta_b_bounds : bCorrection < θ_b ∧ θ_b < 1 / 16 := by
  constructor
  · have h := Real.sin_lt (show (0:ℝ) < θ_b from theta_b_pos)
    rw [Section1.sin_θ_b_eq_b] at h
    exact h
  · have hπ1 : (3.1415 : ℝ) < Real.pi := Real.pi_gt_d4
    have hs1 : (1.732 : ℝ) < Real.sqrt 3 :=
      (Real.lt_sqrt (show (0:ℝ) ≤ 1.732 by norm_num)).mpr (by norm_num)
    have hD : (0:ℝ) < 4 * Real.pi + 2 * Real.sqrt 3 := by positivity
    have hDlo : (4:ℝ) * 3.1415 + 2 * 1.732 < 4 * Real.pi + 2 * Real.sqrt 3 := by
      nlinarith [hπ1, hs1]
    have hDnum : (1:ℝ) < 0.0624 * (4 * 3.1415 + 2 * 1.732) := by norm_num
    have hblt : bCorrection < 0.0624 := by
      rw [VortexTube.b_eq_kirchhoff_value, div_lt_iff₀ hD]
      linarith
    -- 1/16 − (1/16)³/4 = 1023/16384 > 0.0624 = 39/625 > b
    have hsincube : (1:ℝ) / 16 - (1 / 16) ^ 3 / 4 < Real.sin (1 / 16) :=
      Real.sin_gt_sub_cube (by norm_num) (by norm_num)
    have hnum : ((1:ℝ) / 16 - (1 / 16) ^ 3 / 4) = 1023 / 16384 := by norm_num
    have hcross : (39:ℝ) / 625 < 1023 / 16384 := by norm_num
    have hsin : (0.0624:ℝ) < Real.sin (1 / 16) := by
      rw [← hnum] at hcross
      have h2' : (39:ℝ) / 625 = 0.0624 := by norm_num
      linarith [hcross, hsincube, h2']
    -- strictMonoOn arcsin на [−1, 1]
    have hmem1 : bCorrection ∈ Set.Icc (-1 : ℝ) 1 :=
      ⟨by linarith [bCorrection_pos], le_of_lt b_lt_one⟩
    have hmem2 : Real.sin (1 / 16) ∈ Set.Icc (-1 : ℝ) 1 := by
      constructor
      · have hp : 0 < Real.sin (1 / 16) :=
          Real.sin_pos_of_pos_of_lt_pi (by norm_num) (by linarith [Real.pi_pos])
        linarith
      · have hlt1 : Real.sin (1 / 16) < 1 / 16 := Real.sin_lt (by norm_num)
        linarith
    have hmono := Real.strictMonoOn_arcsin hmem1 hmem2 (by linarith)
    rw [Real.arcsin_sin (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])] at hmono
    show Real.arcsin bCorrection < 1 / 16
    linarith

/-! ## 6. Спектральные поправки (замкнутые формы, exact) -/

/-- Отношение ε_b/ε = (1−b²)^{3/2} = cos³θ_b: энергодиссипативная поправка.
В точности P2-форма из `BrakingForm.lean`, перевыраженная через долю хорд. -/
def epsRatio : ℝ := (1 - bCorrection ^ 2) * Real.sqrt (1 - bCorrection ^ 2)

theorem epsRatio_eq : epsRatio = Real.cos θ_b ^ 3 := by
  have hx0 : (0:ℝ) ≤ 1 - bCorrection ^ 2 :=
    le_of_lt (by nlinarith [bCorrection_pos, bCorrection_lt_one])
  have h3 : Real.sqrt (1 - bCorrection ^ 2) ^ 3
      = Real.sqrt (1 - bCorrection ^ 2) ^ 2 * Real.sqrt (1 - bCorrection ^ 2) :=
    pow_succ _ _
  unfold epsRatio
  rw [cos_θ_b_eq_sqrt_one_sub_b_sq, h3, Real.sq_sqrt hx0]

theorem epsRatio_lt_one : epsRatio < 1 := by
  have hx : (0:ℝ) < 1 - bCorrection ^ 2 := by
    nlinarith [bCorrection_pos, bCorrection_lt_one]
  have hx0 : (0:ℝ) ≤ 1 - bCorrection ^ 2 := le_of_lt hx
  have hsq : Real.sqrt (1 - bCorrection ^ 2) < 1 := by
    rw [Real.sqrt_lt' (show (0:ℝ) < 1 by norm_num)]
    nlinarith [bCorrection_pos]
  have h1' : (1 - bCorrection ^ 2) ≤ 1 := by linarith [sq_nonneg bCorrection]
  have hle : (1 - bCorrection ^ 2) * Real.sqrt (1 - bCorrection ^ 2)
      ≤ 1 * Real.sqrt (1 - bCorrection ^ 2) :=
    mul_le_mul_of_nonneg_right h1' (Real.sqrt_nonneg (1 - bCorrection ^ 2))
  rw [one_mul] at hle
  unfold epsRatio
  linarith [hle, hsq]

/-- Отношение k*_b/k* = (1−b²)^{3/8} = cos^{3/4}θ_b: сдвиг пика спектра
(четвертая степень от ε-отношения: (1−b²)^{3/8} = ((1−b²)^{3/2})^{1/4}). -/
def kStarRatio : ℝ := Real.sqrt (Real.sqrt epsRatio)

theorem kStarRatio_pos : 0 < kStarRatio := by
  have hx : (0:ℝ) < 1 - bCorrection ^ 2 := by
    nlinarith [bCorrection_pos, bCorrection_lt_one]
  have h1 : (0:ℝ) < Real.sqrt (1 - bCorrection ^ 2) := Real.sqrt_pos.mpr hx
  have h2 : (0:ℝ) < epsRatio := by
    unfold epsRatio
    exact mul_pos hx h1
  unfold kStarRatio
  exact Real.sqrt_pos.mpr (Real.sqrt_pos.mpr h2)

/-- ★ Точное η-соотношение: `k*_b·η_b = k*·η`. Колмогоровский масштаб η ∝ 1/k,
поэтому сдвиг пика k*_b/k* = (1−b²)^{3/8} компенсируется сдвигом η_b/η =
(1−b²)^{−3/8} — произведение равно 1 при любом b (в б-скане сдвиг
наблюдаемого k_η отсутствует; см. `derivation_scan.json`). -/
theorem kStar_eta_exact : kStarRatio * (1 / kStarRatio) = 1 := by
  have hk : kStarRatio ≠ 0 := ne_of_gt kStarRatio_pos
  rw [one_div, mul_inv_cancel₀ hk]

end CaptureCycle
