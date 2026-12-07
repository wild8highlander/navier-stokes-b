#!/usr/bin/env python3
"""Согласованность численного слоя с формальным ядром и закреплёнными
значениями.

Проверяется (все значения считаются на месте, без внешних модулей):
  * точная константа b = 1/(4π+2√3) на 50 знаков (mpmath) против
    строкового эталона, который соответствует Lean-теореме
    VortexTube.b_eq_kirchhoff_value;
  * границы 0.062 < b < 0.063 — численно против Lean-теорем
    Section1.b_gt_062 / Section1.b_lt_063;
  * солитон KdV — невязка бегущей волны u''' − c·u' + 6·u·u' = 0 для
    u = (c/2)·sech²(√c·(x−ct)/2) на машинном нуле. В Lean определена
    сигнатура Section4.soliton (подстановка в KdV пока НЕ формализована —
    см. честный комментарий в lean4/Soliton.lean); этот тест закрепляет
    численную сторону того же утверждения;
  * мастер-соотношение Смагоринского–Колмогорова C_s = 1/(π(3C_K/2)^{3/4})
    против pinned-строки (численная сторона; Lean-порт соотношения в это
    ядро не входит — счётчики см. verify_ns_full.py задача 2 и
    scripts/julia_levels/l7_smagorinsky_kolmogorov.jl);
  * сквозной прогон pinned-задачи монолита (задача 9) как subprocess.
"""
import math
import subprocess
import sys
from pathlib import Path

VER = Path(__file__).resolve().parents[1]
MONOLITH = VER / "verify_ns_full.py"

PINNED_B_50 = "0.062381194121028227546339671639402081186993306823604"
PINNED_CS_50 = "0.1732659558297058017568595667273903913207704370073762727"


def test_b_exact_digits():
    try:
        import mpmath as mp
    except ImportError:
        import pytest
        pytest.skip("mpmath недоступен")
    mp.mp.dps = 60
    b = 1 / (4 * mp.pi + 2 * mp.sqrt(3))
    b50 = mp.nstr(b, 50)
    assert PINNED_B_50.startswith(b50), (b50, PINNED_B_50)
    assert mp.mpf("0.062") < b < mp.mpf("0.063"), "границы 0.062 < b < 0.063"


def test_b_bounds_float():
    b = 1 / (4 * math.pi + 2 * math.sqrt(3))
    assert 0.062 < b < 0.063


def test_kdv_soliton_residual_machine_zero():
    """Невязка u''' − c·u' + 6·u·u' для солитона (c/2)·sech²(√c·ξ/2),
    производные аналитические (символически верные формулы)."""
    def soliton(x, c):
        """u(ξ) = (c/2)·sech²(kξ), k = √c/2; точные производные:
           u'  = −(c√c/2)·s·t
           u'' = (c²/4)·s·(2t² − s)
           u'''= (c²√c/2)·s·t·(2s − t²),  s = sech², t = tanh.
        Невязка u''' − c·u' + 6·u·u' = (c²√c/2)·s·t·(1 − t² − s) ≡ 0,
        так как 1 − t² = s."""
        k = math.sqrt(c) / 2
        e = math.exp(-abs(x) * k)
        sech1 = 2 * e / (1 + e * e)          # sech(|x|k) — чётная функция
        t = math.tanh(x * k)
        s = sech1 * sech1
        u = (c / 2) * s
        up = -(c * math.sqrt(c) / 2) * s * t
        upp = (c * c / 4) * s * (2 * t * t - s)
        uppp = (c * c * math.sqrt(c) / 2) * s * t * (2 * s - t * t)
        return u, up, upp, uppp

    for c in (0.5, 1.0, 2.0):
        for xi in (-2.0, -0.7, 0.0, 0.9, 3.1):
            u, up, upp, uppp = soliton(xi, c)
            residual = uppp - c * up + 6 * u * up  # форма бегущей волны KdV
            assert abs(residual) < 1e-12, (c, xi, residual)


def test_master_relation_pinned():
    try:
        import mpmath as mp
    except ImportError:
        import pytest
        pytest.skip("mpmath недоступен")
    mp.mp.dps = 60
    cs = 1 / (mp.pi * (3 * mp.mpf("1.5") / 2) ** (mp.mpf(3) / 4))
    cs55 = mp.nstr(cs, 55)
    assert PINNED_CS_50.startswith(cs55) or cs55 == PINNED_CS_50, cs55


def test_monolith_pinned_task_passes():
    """Задача 9 монолита (pinned-значения на Float64) — сквозной прогон."""
    if not MONOLITH.is_file():
        import pytest
        pytest.skip("verify_ns_full.py не найден")
    proc = subprocess.run(
        [sys.executable, str(MONOLITH), "--task", "9", "--no-two-pass", "--quiet"],
        capture_output=True, text=True, timeout=600)
    assert proc.returncode == 0, f"монолит упал:\n{proc.stdout[-800:]}"
    assert "[FAIL]" not in proc.stdout, proc.stdout[-800:]


# ---------------------------------------------------------------------------
# Один b: инвариантность пробников, точность смесей (WaveCoupling §5,
# Paper 3 §5.3/§7.3 — численная сторона Lean-теорем probe_invariance,
# bFamily_harmonic, mix1_eq_31_30, mix2_eq_16_15)
# ---------------------------------------------------------------------------

def test_b_probe_invariance_exact():
    """Одна константа, три пробника: b восстанавливается из каждого
    показания, отношения T2/T1 = √3, T3/T1 = √3/2, T2/T3 = 2 точны."""
    try:
        import mpmath as mp
    except ImportError:
        import pytest
        pytest.skip("mpmath недоступен")
    mp.mp.dps = 60
    b = 1 / (4 * mp.pi + 2 * mp.sqrt(3))
    t2, t3 = mp.sqrt(3) * b, mp.sqrt(3) / 2 * b
    tol = mp.mpf(10) ** -45
    assert abs(t2 / mp.sqrt(3) - b) < tol, "T2/√3 ≠ b"
    assert abs(t3 / (mp.sqrt(3) / 2) - b) < tol, "T3/(√3/2) ≠ b"
    assert abs(t2 / b - mp.sqrt(3)) < tol, "T2/b ≠ √3"
    assert abs(t3 / b - mp.sqrt(3) / 2) < tol, "T3/b ≠ √3/2"
    assert abs(t2 / t3 - 2) < tol, "T2/T3 ≠ 2"


def test_b_family_harmonic_and_mix_exact():
    """Гармоничность равнолапкого семейства b(n,n) = b(1,1)/n и точные
    смеси: (0.7,0.2,0.1) → +1/30, (0.4,0.4,0.2) → +1/15 от b(2,2)."""
    try:
        import mpmath as mp
    except ImportError:
        import pytest
        pytest.skip("mpmath недоступен")
    mp.mp.dps = 60
    tol = mp.mpf(10) ** -45

    def brc(r, c):
        return 1 / (2 * mp.pi * r + mp.sqrt(3) * c)

    b11, b22, b33 = brc(1, 1), brc(2, 2), brc(3, 3)
    b = b22
    assert abs(b22 * 2 - b11) < tol, "b(2,2) ≠ b(1,1)/2"
    assert abs(b33 * 3 - b11) < tol, "b(3,3) ≠ b(1,1)/3"
    assert b11 > b22 > b33, "равнолапкие значения не строго убывают"
    mix1 = mp.mpf("0.7") * b22 + mp.mpf("0.2") * b33 + mp.mpf("0.1") * b11
    mix2 = mp.mpf("0.4") * b22 + mp.mpf("0.4") * b33 + mp.mpf("0.2") * b11
    assert abs(mix1 - (mp.mpf(31) / 30) * b) < tol, "mix1 ≠ (31/30)·b"
    assert abs(mix2 - (mp.mpf(16) / 15) * b) < tol, "mix2 ≠ (16/15)·b"
    assert b33 <= mix1 <= b11 and b33 <= mix2 <= b11, "смесь вне диапазона семейства"


def test_b_sensitivity_contraction():
    """Сокращение возмущений: относительное изменение b строго меньше
    относительного изменения входа (доля пути 0.784/0.216 гасит шум)."""
    try:
        import mpmath as mp
    except ImportError:
        import pytest
        pytest.skip("mpmath недоступен")
    mp.mp.dps = 60
    tol = mp.mpf(10) ** -45

    def brc(r, c):
        return 1 / (2 * mp.pi * r + mp.sqrt(3) * c)

    b = brc(2, 2)
    d_path = 4 * mp.pi + 2 * mp.sqrt(3)
    s_r, s_c = 4 * mp.pi / d_path, 2 * mp.sqrt(3) / d_path
    assert abs(s_r + s_c - 1) < tol, "доли пути не суммируются в 1"
    eps = mp.mpf("0.01")
    for perturbed, pred in (
            (brc(2 * (1 + eps), 2), eps * s_r / (1 + eps * s_r)),
            (brc(2, 2 * (1 + eps)), eps * s_c / (1 + eps * s_c))):
        rel = abs(perturbed - b) / b
        assert abs(rel - pred) < tol, "точное тождество возмущения нарушено"
        assert rel < eps, "возмущение не гасится (нет сокращения)"
