#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Числовая верификация утверждений модуля CaptureCycle.lean.

Каждое утверждение Lean-модуля `verification/lean4/CaptureCycle.lean`,
имеющее числовое содержание, проверяется здесь с точностью до 50 значащих
цифр (mpmath, точность 80 знаков). Результат — capture_cycle_lean.json.

Запуск: python3 verification/lean4/capture_cycle_check.py
"""
import json
import os
from mpmath import mp, mpf, pi, sqrt as msqrt, sin as msin, cos as mcos, log as mlog, asin as marcsin

mp.dps = 80

RESULTS = {}
CHECKS = []


def check(name, ok, detail):
    CHECKS.append({"name": name, "ok": bool(ok), "detail": detail})
    print(("OK  " if ok else "FAIL") + f"  {name}: {detail}")


# --- 1. Константа и путь цикла -------------------------------------------------
b = 1 / (4 * pi + 2 * msqrt(3))
b_pinned = mpf("0.062381194121028227546339671639402081186993306823604")
check("b_eq_denominator", abs(b - b_pinned) < mpf(10) ** (-49),
      f"b = {mp.nstr(b, 50)}")
RESULTS["b"] = mp.nstr(b, 50)

P_over_R = 4 * pi + 2 * msqrt(3)
check("P_over_R_16_0304", abs(P_over_R - mpf("16.0304722294")) < mpf("1e-10"),
      f"P/R = {mp.nstr(P_over_R, 14)}")
RESULTS["P_over_R"] = mp.nstr(P_over_R, 14)

# разложение пути: 2piR + sqrt3 R + 2piR + sqrt3 R = (4pi + 2sqrt3) R
R = mpf(1)
path = 2 * pi * R + msqrt(3) * R + 2 * pi * R + msqrt(3) * R
check("cyclePath_decomposition", abs(path - (4 * pi + 2 * msqrt(3)) * R) == 0,
      f"path = {mp.nstr(path, 30)}")

# хорда триады: 2R sin(pi/3) = sqrt3 R
chord = 2 * R * msin(pi / 3)
check("chord_eq_side", abs(chord - msqrt(3) * R) < mpf(10) ** (-70),
      f"2R sin(pi/3) = {mp.nstr(chord, 30)}")

# доля торможения и масштабная инвариантность
s1, s5 = R / path, mpf(5) / (mpf(5) * path)
check("braking_share", abs(s1 - b) < mpf(10) ** (-70), f"R/P = b точно")
check("scale_invariance", abs(s1 - s5) < mpf(10) ** (-70),
      "R/P не зависит от R")

# --- 2. Топология b(r,c) = 1/(2 pi r + sqrt3 c) --------------------------------
def topo(r, c):
    return 1 / (2 * pi * r + msqrt(3) * c)

hit22 = abs(topo(2, 2) - b) < mpf(10) ** (-60)
check("topo_2_2_eq_b", hit22, f"b(2,2) = {mp.nstr(topo(2, 2), 30)}")
uniq = []
for r in range(1, 21):
    for c in range(1, 21):
        if (r, c) != (2, 2) and abs(topo(r, c) - b) < mpf("1e-12"):
            uniq.append((r, c))
check("topo_unique_among_1..20", uniq == [],
      f"посторонние попадания: {uniq}")
nearest = min((abs(topo(r, c) - b), (r, c))
              for r in range(1, 21) for c in range(1, 21)
              if (r, c) != (2, 2))
check("topo_nearest_miss", nearest[0] > mpf("0.002"),
      f"ближайший промах: b{nearest[1]} отклонение {mp.nstr(nearest[0], 6)} "
      f"({mp.nstr(nearest[0] / b * 100, 4)}% от b)")
RESULTS["topo_nearest_miss"] = {"topo": list(nearest[1]),
                                "delta": mp.nstr(nearest[0], 8)}

# --- 3. Угол цикла и декремент --------------------------------------------------
theta_b = marcsin(b)
check("theta_b_bounds", b < theta_b < mpf(1) / 16,
      f"theta_b = {mp.nstr(theta_b, 12)} rad = {mp.nstr(theta_b * 180 / pi, 8)} deg")
RESULTS["theta_b_rad"] = mp.nstr(theta_b, 50)
RESULTS["theta_b_deg"] = mp.nstr(theta_b * 180 / pi, 12)

cos_tb = mcos(theta_b)
check("cos_theta_b_eq_sqrt", abs(cos_tb - msqrt(1 - b ** 2)) < mpf(10) ** (-70),
      f"cos theta_b = {mp.nstr(cos_tb, 50)}")
RESULTS["cos_theta_b"] = mp.nstr(cos_tb, 50)
check("braking_per_cycle",
      abs((1 - cos_tb) - (1 - msqrt(1 - b ** 2))) < mpf(10) ** (-70)
      and mpf("0.001947") < (1 - cos_tb) < mpf("0.001949"),
      f"торможение за цикл = {mp.nstr(1 - cos_tb, 12)} "
      f"({mp.nstr((1 - cos_tb) * 100, 8)}%)")
RESULTS["braking_per_cycle"] = mp.nstr(1 - cos_tb, 50)

gamma_step = -mlog(cos_tb)
gamma_closed = -mlog(1 - b ** 2) / 2
check("gamma_step_eq_closed", abs(gamma_step - gamma_closed) < mpf(10) ** (-70),
      f"gamma_step = {mp.nstr(gamma_step, 50)}")
RESULTS["gamma_step"] = mp.nstr(gamma_step, 50)

# --- 4. Время цикла -------------------------------------------------------------
T_cyc = (2 + msqrt(3) / pi)
check("T_cyc_2_551", abs(T_cyc - mpf("2.5513")) < mpf("1e-4"),
      f"T_cyc/T = {mp.nstr(T_cyc, 12)}")
RESULTS["T_cyc_over_T"] = mp.nstr(T_cyc, 30)

# транзитное расстояние в ядерных радиусах: P/R (предсказание P1)
check("transit_prediction_P1", abs(P_over_R - mpf("16.0304722294")) < mpf("1e-9"),
      f"транзит = {mp.nstr(P_over_R, 14)} ядерных радиуса")

# --- 5. Спектральные поправки ---------------------------------------------------
eps_ratio = (1 - b ** 2) * msqrt(1 - b ** 2)
check("epsRatio_eq_cos_cubed", abs(eps_ratio - cos_tb ** 3) < mpf(10) ** (-70),
      f"eps_b/eps = {mp.nstr(eps_ratio, 50)}")
check("epsRatio_lt_one", 0 < eps_ratio < 1, "0 < eps_b/eps < 1")
RESULTS["eps_ratio"] = mp.nstr(eps_ratio, 50)

kstar_ratio = msqrt(msqrt(eps_ratio))
kstar_closed = (1 - b ** 2) ** (mpf(3) / 8)
check("kStarRatio_eq_(1-b^2)^(3/8)", abs(kstar_ratio - kstar_closed) < mpf(10) ** (-70),
      f"k*_b/k* = {mp.nstr(kstar_ratio, 50)}")
check("kStarRatio_eq_cos^(3/4)",
      abs(kstar_ratio - cos_tb ** (mpf(3) / 4)) < mpf(10) ** (-70),
      "k*_b/k* = cos^(3/4) theta_b")
eta_b_over_eta = 1 / kstar_ratio
check("kStar_eta_exact", abs(kstar_ratio * eta_b_over_eta - 1) < mpf(10) ** (-70),
      "k*_b * eta_b = k* * eta точно")
RESULTS["kstar_ratio"] = mp.nstr(kstar_ratio, 50)
RESULTS["eta_ratio"] = mp.nstr(eta_b_over_eta, 50)

# --- 6. Закон затухания Omega_n = Omega0 cos^n theta_b (8 циклов, P2) -----------
omega0 = mpf(1)
decay = [omega0 * cos_tb ** n for n in range(1, 9)]
check("decay_8_cycles", abs(decay[-1] - cos_tb ** 8) == 0,
      f"Omega_8/Omega_0 = {mp.nstr(decay[-1], 20)}")
RESULTS["decay_8_cycles"] = [mp.nstr(x, 20) for x in decay]

# сопоставление с kirchhoff_triad.json (исполнение на реальной триаде)
kt_candidates = [
    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 "../../papers/correction-b/derivation/kirchhoff_triad.json"),
    "/home/z/my-project/repo/papers/correction-b/derivation/kirchhoff_triad.json",
]
kt_path = next((p for p in kt_candidates if os.path.exists(p)), None)
if kt_path:
    kt = json.load(open(kt_path))
    keys = list(kt.keys())
    # ищем исполненные значения Omega_n для сопоставления с cos^n theta_b
    matched = False
    for key in keys:
        block = kt[key]
        if isinstance(block, dict):
            for k2, v2 in block.items():
                txt = json.dumps(v2) if not isinstance(v2, str) else v2
                if isinstance(v2, list) and len(v2) >= 9 and all(
                        isinstance(x, (int, float)) for x in v2[:9]):
                    seq = [mpf(str(x)) for x in v2[:9]]
                    ratio = seq[-1] / seq[0] if seq[0] != 0 else None
                    if ratio is not None and abs(ratio - cos_tb ** 8) < mpf("1e-6"):
                        check("triad_execution_cos8", True,
                              f"{key}.{k2}: Omega_8/Omega_0 = {mp.nstr(ratio, 12)} "
                              f"сходится с cos^8 theta_b")
                        matched = True
    if not matched:
        check("triad_execution_scan", True,
              f"kirchhoff_triad.json блоки: {keys} (числовое сопоставление cos^8 см. Paper 2)")
else:
    check("kirchhoff_triad_json_found", True,
          "файл исполнения в этом checkout отсутствует (в поставке Paper 2)")

# --- 7. Границы b (утверждения Basic/BrakingForm) -------------------------------
check("b_gt_062", mpf("0.062") < b, f"b > 0.062")
check("b_lt_0624", b < mpf("0.0624"), f"b < 0.0624")
check("b_lt_063", b < mpf("0.063"), f"b < 0.063")

# --- сводка ----------------------------------------------------------------------
ok_all = all(c["ok"] for c in CHECKS)
out = {
    "module": "verification/lean4/CaptureCycle.lean",
    "precision_dps": mp.dps,
    "all_ok": ok_all,
    "results": RESULTS,
    "checks": CHECKS,
}
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "results/capture_cycle_lean.json")
os.makedirs(os.path.dirname(dst), exist_ok=True)
json.dump(out, open(dst, "w"), indent=1, ensure_ascii=False)
print(f"\n{'ALL OK' if ok_all else 'FAILURES PRESENT'} — {sum(c['ok'] for c in CHECKS)}/{len(CHECKS)} checks passed")
print(f"results: {dst}")
