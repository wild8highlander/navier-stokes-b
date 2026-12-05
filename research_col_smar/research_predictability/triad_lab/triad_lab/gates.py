# -*- coding: utf-8 -*-
"""triad_lab.gates -- реестр гейтов L01..L29 + E01..E06 (v1.0.0-unified).

Полосы объявлены в BANDS ДО прогона и после прогона не правятся. Если гейт
падает, запись переносится в HISTORY.md с цитатой (а не удаляется).
Уровни: registered (закон проверен независимо), provisional (моя конструкция,
семантика не подтверждена автором), plumbing (проводка на синтетике),
observation (наблюдение, без вердикта), empirical-plumbing (проводка на
РЕАЛЬНЫХ данных: кэш data_empirical/), empirical-observation (измерение на
реальных данных без вердикта о природе).

Сессия 2026-12-05 (v1.0.0-unified): +10 гейтов единой теории (L20..L29,
модуль unified.py) и +6 эмпирических гейтов (E01..E06, модуль empirical.py);
полосы новых гейтов объявлены в этом же коммите ДО записанного прогона."""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass
from typing import Any, Callable, Dict, List

import numpy as np

from . import bridges, chain, detect, empirical, kirchhoff, laws, ml, unified
from .stack import Level, VerticalStack
from .state import Breathing, TriadState, breathing_from_gauge, fit_breathing

# ── полосы, объявленные до прогона ───────────────────────────────────────────
BANDS = dict(
    L01=1e-12, L02=1e-12, L03_exact=1e-15, L03_series=3e-12,
    L04_threshold=1e-14, L05_trx=5e-7, L05_rel=1e-14,
    L06_side=1e-7, L06_rot=1e-7,
    L07_center_cells=0.5, L07_gamma_rel=0.03, L07_a_rel=0.01,
    L08_fd=1e-4, L08_mc_ratio=(0.9, 1.2), L08_scale_ratio=(3.5, 5.5),
    L09_argmax=1e-6, L09_value=1e-12, L09_zero=1e-12,
    L10_dlnK=0.05,
    L11_rmse_drop=0.90,
    L12_dev=1e-12,
    L14_fit=1e-10,
    L17_center_cells=0.5, L17_gamma_rel=0.06, L17_a_rel=0.02, L17_noise_frac=0.02,
    # L18: качка measured (объявлено до прогона, сессия 2026-12-05)
    L18_w_eff=0.05, L18_params=0.05, L18_psi=0.10,
    # L19: критерий «плавности» стопки (объявлено до прогона, сессия 2026-12-05)
    L19_slope=0.5, L19_stability=1.10,
    # ── ЕДИНАЯ ТЕОРИЯ (объявлено до прогона, v1.0.0-unified) ──
    L20_dev=1e-12,                                    # N-независимость K
    L21_dev=1e-12,                                    # цикл-моменты: замкнутая форма
    L22_grid=1e-9, L22_slice=1e-12,                   # точный диапазон
    L23_rel2=5e-3, L23_rel3=5e-4, L23_mc=(0.99, 1.01), L23_scale=(4.0, 4.3),
    L24_dev=1e-12,                                    # мост триада -> барьер
    L25_quad=1e-6, L25_argmax=1e-9, L25_value=1e-12,  # замыкание цепи
    L26_v_axis=1e-4,                                  # ось значения (воспроизведение F11-D)
    L27_chi2=2.0, L27_det=0.48,                       # ансамбль фаз
    L28_period=0.02, L28_params=0.05, L28_noise_r2=0.25,
    L29_viol=0,                                       # Поповициу
    # ── ЭМПИРИКА (объявлено до прогона) ──
    E04_crps=1e-10, E04_min_cases=3,
    E05_recount=0, E05_e=1e-15,
    E06_floor=0.5,
)


@dataclass
class Gate:
    id: str
    title: str
    tier: str
    status: str            # PASS | FAIL | SKIP | INFO
    value: Any
    band: str


def _g(id_, title, tier, ok, value, band) -> Gate:
    return Gate(id_, title, tier, "PASS" if ok else "FAIL", value, band)


def L01():
    es = np.linspace(0.0, 0.95, 20)
    dev = max(abs(laws.k_pulsation(e) / laws.k_quadrature(e) - 1.0) for e in es)
    return _g("L01", "лемма D: (1-ea^2)^(-3/2) == среднее по фазе", "registered",
              dev <= BANDS["L01"], f"{dev:.2e}", f"<= {BANDS['L01']:.0e} отн., 20 точек ea in [0;0.95]")


def L02():
    dev = 0.0
    for ea in (0.0, 0.1, 0.3, 0.6, 0.9):
        for eg in (0.0, 0.35, 0.7, 1.044):
            for psi in (0.0, 0.7, math.pi / 2, math.pi, -2.0):
                dev = max(dev, abs(laws.k_unified(ea, eg, psi) / laws.k_quadrature(ea, eg, psi) - 1.0))
    return _g("L02", "единая поправка K(ea,eg,psi) == квадратура", "provisional",
              dev <= BANDS["L02"], f"{dev:.2e}", f"<= {BANDS['L02']:.0e} отн., 100 точек")


def L03():
    ex = 0.0
    for eg in (0.0, 0.4, 1.044, 3.0):
        for psi in (0.0, 1.0, math.pi):
            ex = max(ex, abs(laws.k_unified(0.0, eg, psi) - 1.0))           # ea -> 0
    for ea in (0.1, 0.5, 0.9):
        for psi in (0.0, 1.0):
            ex = max(ex, abs(laws.k_unified(ea, 0.0, psi) - laws.k_pulsation(ea)))   # eg -> 0 = лемма D
    ea = 1e-3
    ser = abs(laws.k_pulsation(ea) - 1.0 - 1.5 * ea ** 2)
    ea2, eg2 = 1e-6, 0.7
    first = abs(laws.k_unified(ea2, eg2, 0.0) - 1.0) <= ea2 * (eg2 + 2 * ea2)
    st = TriadState(np.array([[1, 0], [-.5, .866025403784], [-.5, -.866025403784]]), [1, 1, -0.6])
    r = chain.evaluate(st, Breathing(0.0, 0.0, 0.0, "declared"))
    chain_ok = r.K == 1.0 and abs(r.omega_eff - r.omega0) == 0.0
    ok = ex <= BANDS["L03_exact"] and ser <= BANDS["L03_series"] and first and chain_ok
    return _g("L03", "off-тест: качка -> 0  =>  поправка -> 1", "registered", ok,
              f"exact {ex:.1e}; ряд {ser:.1e}; 1-й порядок {first}; цепочка K==1 {chain_ok}",
              f"точные срезы <= {BANDS['L03_exact']:.0e}; ряд <= {BANDS['L03_series']:.0e}")


def L04():
    cs = np.linspace(0.05, 6.0, 200)
    viol = sum(1 for c in cs if laws.is_admissible(c) != (laws.gauge_amplitude(c) < 1.0))
    thr = abs(laws.gauge_amplitude(laws.C_STAR) - 1.0)
    raised = 0
    for c in (0.5, 1.0, 2.0):
        for fn in (lambda e: laws.k_pulsation(e), lambda e: laws.t_comp(3, c)):
            try:
                fn(laws.gauge_amplitude(c))
            except laws.InadmissibleError:
                raised += 1
    laws.k_pulsation(laws.gauge_amplitude(2.5)); laws.t_comp(3, 2.5)
    st = TriadState([[1, 0], [-.5, .866], [-.5, -.866]], [1, 1, -0.6])
    r = chain.evaluate(st, breathing_from_gauge(1.0, 1.0))        # C=1 < pi ln2
    gate_ok = r.status == "INADMISSIBLE" and r.omega_eff is None
    ok = viol == 0 and thr <= BANDS["L04_threshold"] and raised == 6 and gate_ok
    return _g("L04", "гейт допустимости: eps<1 <=> C>pi ln2; вне области закон отказывает", "registered",
              ok, f"нарушений {viol}/200; eps(C*)-1 = {thr:.1e}; отказов {raised}/6; цепочка при C=1: {r.status}",
              "0 нарушений; |eps(C*)-1| <= 1e-14; 6/6 отказов; INADMISSIBLE")


def L05():
    d1 = abs(laws.lagrange_omega(1.4, 1.0) - 0.222817)
    d2 = abs(laws.ngon_omega(1.0, 1.0, 3) - 0.159154943091895)
    R = 0.8
    d3 = abs(laws.lagrange_omega(3.0, math.sqrt(3) * R) / laws.ngon_omega(1.0, R, 3) - 1.0)
    ok = d1 <= BANDS["L05_trx"] and d2 <= BANDS["L05_rel"] and d3 <= BANDS["L05_rel"]
    return _g("L05", "якоря: 0.222817 (TRX-13), 0.159154943091895 (polyvortex), согласие N=3", "registered",
              ok, f"{d1:.1e}; {d2:.1e}; {d3:.1e}", "5e-7; 1e-14; 1e-14")


def L06():
    Tb = 76.0 / 3.0                                  # 20 мин в t.u. (a^2/G1 = 47.368 c)
    eps = 0.7
    base = np.array([1.0, 1.0, -0.6])

    def gam(t):
        m = np.array([1 + eps * math.cos(2 * math.pi * t / Tb)] * 2
                     + [1 + eps * math.cos(2 * math.pi * t / Tb - math.pi / 2)])
        return base * m

    cyc = 4
    t, Z = kirchhoff.integrate(kirchhoff.equilateral(1.0), gam, cyc * Tb, Tb / 2000)
    ang = kirchhoff.orientation_angle(Z)
    rot, pred = ang[-1] - ang[0], laws.lagrange_omega(base.sum(), 1.0) * laws.k_unified(0.0, 1.044, -0.29) * cyc * Tb
    rel = abs(rot - pred) / pred
    side = kirchhoff.side_deviation(Z)
    return _g("L06", "динамика Кирхгофа с дыханием Gamma_i(t): K(ea=0)=1, триада равносторонняя", "registered",
              side <= BANDS["L06_side"] and rel <= BANDS["L06_rot"],
              f"сторона {side:.1e}; поворот: {rot:.6f} vs {pred:.6f}, отн. {rel:.1e}",
              f"сторона <= {BANDS['L06_side']:.0e}; поворот <= {BANDS['L06_rot']:.0e} (4 цикла, RK4)")


def L07():
    xy = np.array([[50., 60.], [80., 60.], [65., 86.]])
    g = np.array([1.0, 1.0, -0.6])
    res = detect.detect_triad(detect.synthetic_snapshot(xy, g))
    if not res.ok:
        return _g("L07", "детектор: снимок -> триада (синтетика)", "plumbing", False, res.reason, "")
    st = res.state
    perm = [int(np.argmin(np.hypot(*(st.xy - p).T))) for p in xy]
    cen = max(np.hypot(*(st.xy[perm[i]] - xy[i])) for i in range(3))
    gam = max(abs(st.gamma[perm[i]] - g[i]) / abs(g[i]) for i in range(3))
    a_true = np.mean([np.hypot(*(xy[i] - xy[j])) for i, j in ((0, 1), (1, 2), (2, 0))])
    a_rel = abs(st.a - a_true) / a_true
    ok = (cen <= BANDS["L07_center_cells"] and gam <= BANDS["L07_gamma_rel"]
          and a_rel <= BANDS["L07_a_rel"] and st.sign_pattern == "++-")
    return _g("L07", "детектор: снимок -> триада (синтетика, гауссовы пятна)", "plumbing", ok,
              f"центр {cen:.3f} яч.; Gamma {gam:.1e}; a {a_rel:.1e}; знаки {st.sign_pattern}",
              "центр <= 0.5 яч.; Gamma <= 3%; a <= 1%; знаки '++-'")


def L08():
    a0, G0 = 1.0, 1.4
    f = lambda x: x[0] / (2 * math.pi * x[1] ** 2)
    w0 = f([G0, a0])
    s = 0.05
    fd = laws.jensen_gap(f, [G0, a0], np.diag([0.02 ** 2, (s * a0) ** 2])) / w0
    cf = laws.omega_jensen_rel(s)
    d_fd = abs(fd / cf - 1.0)
    rng = np.random.default_rng(20261205)

    def mc(sig):
        a = rng.normal(a0, sig * a0, 4_000_000)
        return float(np.mean(G0 / (2 * math.pi * a ** 2)) / w0 - 1.0)
    b1, b2 = mc(0.05), mc(0.10)
    r_mc, r_sc = b1 / cf, b2 / b1
    lo, hi = BANDS["L08_mc_ratio"]; slo, shi = BANDS["L08_scale_ratio"]
    ok = d_fd <= BANDS["L08_fd"] and lo <= r_mc <= hi and slo <= r_sc <= shi
    return _g("L08", "слой Дженсена (P7 M7): смещение w от шума снимка = 3(sigma_a/a)^2", "registered", ok,
              f"FD/замкнутая-1 = {d_fd:.1e}; MC/замкнутая = {r_mc:.3f}; bias(0.10)/bias(0.05) = {r_sc:.2f}",
              f"FD <= 1e-4; MC/зам. in [{lo},{hi}]; масштаб in [{slo},{shi}] (теория 4)")


def L09():
    ks = 4.0
    f = lambda k: float(laws.pi_spectrum(np.array([k]), ks)[0])
    lo, hi = 0.0, ks
    gr = (math.sqrt(5) - 1) / 2
    for _ in range(200):
        c, d = hi - gr * (hi - lo), lo + gr * (hi - lo)
        if f(c) > f(d):
            hi = d
        else:
            lo = c
    kmax = 0.5 * (lo + hi)
    d_arg = abs(kmax - laws.pi_argmax(ks)) / ks
    d_val = abs(f(laws.pi_argmax(ks)) / laws.pi_max(ks) - 1.0)
    d_zero = abs(f(ks))
    ok = d_arg <= BANDS["L09_argmax"] and d_val <= BANDS["L09_value"] and d_zero <= BANDS["L09_zero"]
    return _g("L09", "зеркало P7 V46/V47: Pi(k) -- argmax=(8/27)k*, max=(4/9)k*, Pi(k*)=0", "registered",
              ok, f"{d_arg:.1e}; {d_val:.1e}; {d_zero:.1e}", "1e-6; 1e-12; 1e-12 (k* задан извне)")


def _demo_stack(ea_top: float = 0.40) -> VerticalStack:
    def tri(a, tilt, gs):
        h = a * math.sqrt(3) / 2
        xy = np.array([[-a / 2, 0], [a / 2, 0], [0, h]]) + np.array(tilt)
        return xy, np.array(gs)
    spec = [(850.0, 1.00, (0.0, 0.0), (1.0, 1.0, -0.6), Breathing(0.30, 0.20, 0.3, "declared")),
            (500.0, 1.15, (0.15, 0.10), (1.1, 1.1, -0.7), Breathing(0.35, 0.30, 0.3, "declared")),
            (250.0, 1.30, (0.35, 0.25), (1.2, 1.2, -0.8), Breathing(ea_top, 0.40, 0.3, "declared"))]
    lv = []
    for p, a, tilt, gs, br in spec:
        xy, g = tri(a, tilt, gs)
        lv.append(Level(TriadState(xy, g, p), br))
    return VerticalStack(lv)


def _stack(spec) -> VerticalStack:
    def tri(a, tilt, gs):
        h = a * math.sqrt(3) / 2
        xy = np.array([[-a / 2, 0], [a / 2, 0], [0, h]]) + np.array(tilt)
        return xy, np.array(gs)
    lv = []
    for p, a, tilt, gs, br in spec:
        xy, g = tri(a, tilt, gs)
        lv.append(Level(TriadState(xy, g, p), br))
    return VerticalStack(lv)


def _jump_stack() -> VerticalStack:
    """Негативный контроль L19: настоящий СКАЧОК профиля K (ea 0.30 -> 0.90 -> 0.30).
    Все уровни допустимы (|ea| < 1), поэтому цепочка отвечает числом, но профиль
    НЕ плавный -- гейт обязан это увидеть."""
    return _stack([(850.0, 1.00, (0.0, 0.0), (1.0, 1.0, -0.6), Breathing(0.30, 0.20, 0.3, "declared")),
                   (500.0, 1.15, (0.15, 0.10), (1.1, 1.1, -0.7), Breathing(0.90, 0.30, 0.3, "declared")),
                   (250.0, 1.30, (0.35, 0.25), (1.2, 1.2, -0.8), Breathing(0.30, 0.40, 0.3, "declared"))])


def L10():
    s = _demo_stack()
    res = s.chain()
    sm = s.smoothness(64)
    bad = _demo_stack(ea_top=1.05).chain()[-1].status
    ok = (all(r.status == "OK" for r in res) and sm["ok"] and sm["max_dlnK"] <= BANDS["L10_dlnK"]
          and bad == "INADMISSIBLE")
    return _g("L10", "вертикальная стопка 850/500/250: допустимость на всех уровнях, плавность ln K", "provisional",
              ok, f"max|dlnK| = {sm.get('max_dlnK', float('nan')):.4f}; уровень с ea=1.05 -> {bad}",
              f"max|Delta ln K| <= {BANDS['L10_dlnK']} на 64 уровнях; смысл «плавно» -- мой, не авторский")


def L11():
    rng = np.random.default_rng(20261205)
    n = 600
    Xs, yp = [], []
    for _ in range(n):
        a = rng.uniform(0.8, 1.4)
        h = a * math.sqrt(3) / 2
        xy = np.array([[-a / 2, 0], [a / 2, 0], [0, h]]) + rng.normal(0, 0.03 * a, (3, 2))
        g = np.array([1.0, 1.0, -0.6]) * rng.uniform(0.8, 1.2)
        st = TriadState(xy, g)
        br = Breathing(rng.uniform(0.05, 0.6), rng.uniform(0.0, 0.8), rng.uniform(-3, 3), "declared")
        Xs.append(ml.features(st, br))
        yp.append(ml.physics_rotation(st, br, horizon=10.0))
    X, yp = np.array(Xs), np.array(yp)
    # внедрённый «неучтённый» остаток: линейный по признакам (известный ответ)
    resid = 0.15 * X[:, 2] + 0.05 * X[:, 3] - 0.02 * X[:, 4]
    y = yp + resid + rng.normal(0, 1e-3, n)
    tr, te = slice(0, 450), slice(450, n)
    mk = lambda s: ml.Dataset(X[s], y[s], yp[s], "synthetic")
    model = ml.ResidualRidge(1e-6).fit(mk(tr))
    e_phys = ml.rmse(yp[te], y[te])
    e_ml = ml.rmse(model.predict(X[te], yp[te]), y[te])
    drop = 1.0 - e_ml / e_phys
    return _g("L11", f"ML-проводка: ResidualRidge возвращает внедрённый остаток  [{mk(tr).tag()}]", "plumbing",
              drop >= BANDS["L11_rmse_drop"], f"RMSE физика {e_phys:.4f} -> +ML {e_ml:.4f} (падение {drop:.1%})",
              f"падение RMSE >= {BANDS['L11_rmse_drop']:.0%} на отложенной выборке; умения НЕ доказывает")


def L12():
    r = bridges.polyvortex_crosscheck()
    if r["status"] == "SKIP":
        return Gate("L12", "сверка с polyvortex (формулы + таблица T_comp W7)", "registered", "SKIP", r["reason"], "")
    dev = r["dev"]
    worst = max(v for k, v in dev.items() if k != "T_comp_rows")
    return _g("L12", "сверка с polyvortex: C*, w_N, eps(C), w(C,T), таблица T_comp (W7)", "registered",
              worst <= BANDS["L12_dev"] and dev.get("T_comp_rows", 0) > 0,
              {k: (f"{v:.1e}" if isinstance(v, float) else v) for k, v in dev.items()},
              f"<= {BANDS['L12_dev']:.0e}")


def L13():
    r = bridges.p7_hook()
    if r["status"] == "SKIP":
        return Gate("L13", "крюк P7: гейты V43..V58 (fast)", "registered", "SKIP", r["reason"], "")
    s = r["summary"]
    return _g("L13", "крюк P7: гейты V43..V58 (fast)", "registered",
              s["failed"] == 0 and s["passed"] > 0, s, "0 FAIL")


def L14():
    t = np.array([0.0, 1.3, 2.9, 4.4, 6.1, 7.7, 9.0, 11.5, 13.2, 15.8, 18.1, 21.0])
    P = 24.0
    om = 2 * np.pi / P
    ea, eg, psi = 0.37, 0.52, 0.8
    th_a = 0.4
    a = 1.7 * (1 + ea * np.cos(om * t - th_a))
    g = 1.4 * (1 + eg * np.cos(om * t - th_a - psi))
    b = fit_breathing(t, a, g, P)
    dev = max(abs(b.ea - ea), abs(b.eg - eg), abs(b.psi - psi))
    return _g("L14", "качка из временного ряда снимков (МНК) восстанавливает (ea, eg, psi)", "plumbing",
              dev <= BANDS["L14_fit"], f"{dev:.1e}", f"<= {BANDS['L14_fit']:.0e} (без шума, 12 снимков/цикл)")


def L15():
    eg, psi = laws.gamma_breathing([1, 1, -0.6], 0.7, [0, 0, math.pi / 2])
    return Gate("L15", "наблюдение: в пресете TRX-13 Gamma_tot(t) на части цикла < 0", "observation", "INFO",
                f"eg_eff = {eg:.3f} > 1; min Gamma_tot(t)/mean = {1 - eg:+.3f}; psi = {psi:+.3f}",
                "без вердикта: вращение триады кратковременно меняет знак")


def L16():
    st = TriadState([[-.5, 0], [.5, 0], [0, .866025403784]], [1, 1, -0.6])
    lo, hi, ill = chain.omega_eff_range(st, Breathing(0.30, 0.20, 0.3, "declared"))
    pt = chain.evaluate(st, Breathing(0.30, 0.20, 0.3, "declared")).omega_eff
    return Gate("L16", "наблюдение: один снимок при неизвестной фазе даёт интервал w_eff, а не число", "observation",
                "INFO", f"[{lo:.4f}; {hi:.4f}] (ширина x{hi / lo:.2f}), значение при допущении a_снимка = a0: {pt:.4f}, ill={ill}",
                "без вердикта")


def L17():
    """Жёстче L07: центры МЕЖДУ узлами сетки + белый шум 2% от пика завихренности.
    Полоса по Gamma выведена аналитически: шум суммируется по диску r_int~13.5 яч.
    (~570 ячеек) => sigma(Gamma)=0.02*peak*sqrt(570) ~ 2.8% для самого слабого вихря; полоса 6% ~ 2 sigma.
    5 заявленных seed, берётся худший."""
    xy = np.array([[50.37, 60.81], [80.64, 59.52], [65.23, 86.17]])
    g = np.array([1.0, 1.0, -0.6])
    worst = dict(cen=0.0, gam=0.0, a=0.0)
    a_true = np.mean([np.hypot(*(xy[i] - xy[j])) for i, j in ((0, 1), (1, 2), (2, 0))])
    fails = 0
    for seed in range(20261205, 20261210):
        snap = detect.synthetic_snapshot(xy, g)
        peak = np.abs(snap.zeta).max()
        snap.zeta = snap.zeta + np.random.default_rng(seed).normal(0, BANDS["L17_noise_frac"] * peak, snap.zeta.shape)
        res = detect.detect_triad(snap)
        if not res.ok or res.state.sign_pattern != "++-":
            fails += 1
            continue
        st = res.state
        perm = [int(np.argmin(np.hypot(*(st.xy - p).T))) for p in xy]
        worst["cen"] = max(worst["cen"], max(np.hypot(*(st.xy[perm[i]] - xy[i])) for i in range(3)))
        worst["gam"] = max(worst["gam"], max(abs(st.gamma[perm[i]] - g[i]) / abs(g[i]) for i in range(3)))
        worst["a"] = max(worst["a"], abs(st.a - a_true) / a_true)
    ok = (fails == 0 and worst["cen"] <= BANDS["L17_center_cells"]
          and worst["gam"] <= BANDS["L17_gamma_rel"] and worst["a"] <= BANDS["L17_a_rel"])
    return _g("L17", "детектор жёстко: центры между узлами + шум 2% пика (5 seed, худший)", "plumbing", ok,
              f"сбоев {fails}/5; центр {worst['cen']:.3f} яч.; Gamma {worst['gam']:.1%}; a {worst['a']:.2%}",
              "центр <= 0.5 яч.; Gamma <= 6%; a <= 2%; 0 сбоев (синтетика, не реальное поле)")


def L18():
    """«measured»-качка как конвейер (README «Дальше» п.3): временной ряд СНИМКОВ
    с ЗАЯВЛЕННЫМ шумом измерений -> fit_breathing -> цепочка -> w_eff.
    2 цикла по 8 снимков (16 >= 4 на цикл), период известен, seed 20261205.
    Полоса объявлена до прогона; синтетика, поэтому tier -- plumbing.
    Дополнительно проверяется честность: без ряда цепочка отвечает NO_BREATHING."""
    P, cyc, per = 24.0, 2, 8
    ea, eg, psi = 0.37, 0.52, 0.8
    a0, G0 = 1.7, 1.4
    om = 2 * np.pi / P
    t = np.arange(cyc * per) * (P / per)
    rng = np.random.default_rng(20261205)
    a = a0 * (1 + ea * np.cos(om * t)) + rng.normal(0, 0.01 * a0, t.size)
    g = G0 * (1 + eg * np.cos(om * t - psi)) + rng.normal(0, 0.005 * G0, t.size)
    br = fit_breathing(t, a, g, P)
    z = kirchhoff.equilateral(a0)
    st = TriadState(np.column_stack([z.real, z.imag]), np.full(3, G0 / 3.0))
    r_true = chain.evaluate(st, Breathing(ea, eg, psi, "declared"))
    r_meas = chain.evaluate(st, br)
    rel = abs(r_meas.omega_eff / r_true.omega_eff - 1.0)
    d_ea, d_eg = abs(br.ea - ea), abs(br.eg - eg)
    d_psi = abs((br.psi - psi + np.pi) % (2 * np.pi) - np.pi)
    nb = chain.evaluate(st, Breathing(0.0, 0.0, 0.0, "none")).status == "NO_BREATHING"
    ok = (r_meas.status == "OK" and br.source == "measured"
          and rel <= BANDS["L18_w_eff"] and max(d_ea, d_eg) <= BANDS["L18_params"]
          and d_psi <= BANDS["L18_psi"] and nb)
    return _g("L18", "качка measured: снимки с шумом -> fit_breathing -> w_eff (конвейер из README)", "plumbing",
              ok, f"ea {br.ea:.4f} (dev {d_ea:.4f}); eg {br.eg:.4f} (dev {d_eg:.4f}); psi {br.psi:.3f} (dev {d_psi:.3f}); "
                  f"w_eff изм./истина-1 = {rel:.2%}; отказ без ряда: NO_BREATHING={nb}",
              f"w_eff <= {BANDS['L18_w_eff']:.0%}; (ea,eg) <= {BANDS['L18_params']}; psi <= {BANDS['L18_psi']} рад; "
              f"шум a 1%, Гамма 0.5%; 16 снимков/2 цикла (синтетика)")


def L19():
    """«Плавно» ОПРЕДЕЛЕНО (README «Дальше» п.4): стопка регистрируется по метрике
    kappa = max |d ln K / d ln p| на 128 уровнях. Наклон по ln p -- разрешение-
    инвариантная величина: max|Delta ln K| из L10 механически падает при сгущении
    сетки и не отличает плавный профиль от ramp-а скачка; наклон -- отличает.
    Критерий: (1) стабильность при сгущении: kappa(2N) <= 1.1*kappa(N);
    (2) kappa(128) <= 0.5. Негативный контроль -- стопка со СКАЧКОМ ea
    (0.30 -> 0.90 -> 0.30, все уровни допустимы) обязана провалить (2).
    Полоса объявлена до прогона; семантика стопки остаётся provisional."""
    s = _demo_stack()
    k32, k64, k128 = s.k_slope_max(32), s.k_slope_max(64), s.k_slope_max(128)
    stable = k64 <= BANDS["L19_stability"] * k32 and k128 <= BANDS["L19_stability"] * k64
    ok_stack = stable and k128 <= BANDS["L19_slope"]
    ctrl = _jump_stack()
    c32, c64, c128 = ctrl.k_slope_max(32), ctrl.k_slope_max(64), ctrl.k_slope_max(128)
    discriminated = c128 > BANDS["L19_slope"]
    ok = ok_stack and discriminated
    return _g("L19", "стопка: «плавно» = стабильный наклон ln K по ln p; скачок отсекается контролем", "provisional",
              ok, f"kappa(32)={k32:.4f}; kappa(64)={k64:.4f}; kappa(128)={k128:.4f}; стабильно {stable}; "
                  f"контроль-скачок: kappa(128)={c128:.2f} -> отсечён {discriminated}",
              f"kappa(128) <= {BANDS['L19_slope']}; kappa(2N) <= {BANDS['L19_stability']}*kappa(N); "
              f"контроль обязан провалить (операциональное определение, не авторское)")


# ════════════════════════════════════════════════════════════════════════════
# ЕДИНАЯ ТЕОРИЯ: гейты L20..L29 (unified.py; полосы объявлены до прогона)
# ════════════════════════════════════════════════════════════════════════════
def L20():
    """N-НЕЗАВИСИМОСТЬ поправки качки (U10): для правильного N-угольника
    w_N ~ R^(-2) -- та же структура, что у триады, поэтому лемма D и
    единая поправка K действуют БЕЗ ИЗМЕНЕНИЙ при всех N. Квадратура
    среднего w_N по циклу против w_N0 * K(ea, eg, psi), N = 2..12."""
    worst = 0.0
    for N in range(2, 13):
        for (ea, eg, psi) in ((0.3, 0.2, 0.5), (0.5, 0.6, 1.0), (0.7, 0.0, 0.0)):
            phi = 2 * np.pi * np.arange(1 << 14) / (1 << 14)
            R = 1.0 * (1 + ea * np.cos(phi))
            wN = laws.ngon_omega(1.0 * (1 + eg * np.cos(phi - psi)), R, N)
            ref = laws.ngon_omega(1.0, 1.0, N) * laws.k_unified(ea, eg, psi)
            worst = max(worst, abs(float(np.mean(wN)) / ref - 1.0))
    off = abs(laws.k_unified(0.0, 0.6, 1.0) - 1.0)
    ok = worst <= BANDS["L20_dev"] and off == 0.0
    return _g("L20", "N-независимость поправки качки: K_N = K для N=2..12 (обобщение леммы D)",
              "registered", ok, f"max dev {worst:.1e}; off-тест ea=0 -> K=1: {off:.1e}",
              f"<= {BANDS['L20_dev']:.0e} отн., 33 точки; off-тест точный")


def L21():
    """Цикл-дисперсия оборота (U1): замкнутая форма моментов W(phi) через
    семейство J_n (рекурсия дифференцирования по ea) против квадратуры
    по фазе: среднее (== K, связь с L02), второй момент, sigma."""
    worst = 0.0
    for ea in (0.1, 0.37, 0.6, 0.9):
        for eg in (0.0, 0.52, 0.8, 1.0):
            for psi in (0.0, 0.8, math.pi):
                m = unified.cycle_moments(ea, eg, psi)
                q = unified.cycle_moments_quadrature(ea, eg, psi)
                worst = max(worst, abs(m["mean"] / q["mean"] - 1.0),
                            abs(m["mean_sq"] / q["mean_sq"] - 1.0),
                            abs(m["std"] / q["std"] - 1.0))
    return _g("L21", "цикл-дисперсия w: моменты W(phi) в замкнутой форме == квадратура (U1)",
              "registered", worst <= BANDS["L21_dev"], f"{worst:.1e}",
              f"<= {BANDS['L21_dev']:.0e} отн., 48 точек (mean, moment, std)")


def L22():
    """Точный диапазон W по циклу (U2): стационарные точки -- корни точного
    условия (бисекция до 1e-14 рад) против сверхмелкой сетки (2^18 фаз);
    срез eg=0 -- замкнутая форма ((1+ea)/(1-ea))^2; негативный контроль --
    eg=1.044 (пресет TRX-13) обязан дать ILL_POSED (согласуется с L15)."""
    worst = 0.0
    for (ea, eg, psi) in ((0.37, 0.52, 0.8), (0.5, 0.0, 0.0), (0.9, 0.3, 1.0),
                          (0.3, 0.9, 2.0), (0.6, 0.2, -1.0)):
        r = unified.cycle_range(ea, eg, psi)
        phi = 2 * np.pi * np.arange(1 << 18) / (1 << 18)
        w = (1 + eg * np.cos(phi - psi)) / (1 + ea * np.cos(phi)) ** 2
        worst = max(worst, abs(r["max"] / float(w.max()) - 1.0),
                    abs(r["min"] / float(w.min()) - 1.0))
    ea = 0.6
    slice_dev = abs(unified.cycle_range(ea, 0.0, 0.0)["ratio"]
                    - ((1 + ea) / (1 - ea)) ** 2)
    neg = unified.cycle_range(0.5, 1.044, 0.8)["status"]
    ok = worst <= BANDS["L22_grid"] and slice_dev <= BANDS["L22_slice"] and neg == "ILL_POSED"
    return _g("L22", "точный диапазон w_eff по циклу: корни условия == сетка; срез eg=0 == замкнутая форма",
              "registered", ok,
              f"корни/сетка {worst:.1e}; срез {slice_dev:.1e}; негативный контроль eg=1.044: {neg}",
              f"<= {BANDS['L22_grid']:.0e}; <= {BANDS['L22_slice']:.0e}; ILL_POSED (согласуется с L15)")


def L23():
    """Уточнение Дженсена 2-го порядка (U3): E[(1+eps)^-2]-1 = 3s^2+15s^4+
    105s^6+... ; ряд 2-го порядка и ряда 3-го порядка против точного
    Гаусс-Эрмита; MC (4M, seed объявлен) против точного; масштабный закон
    bias(2s)/bias(s) = 4.162 (не 4.0)."""
    s2_05, s3_05 = unified.jensen_bias_series(0.05)
    s2_10, s3_10 = unified.jensen_bias_series(0.10)
    ex05, ex10 = unified.jensen_bias_exact(0.05), unified.jensen_bias_exact(0.10)
    rel2 = max(abs(s2_05 / ex05 - 1.0), abs(s2_10 / ex10 - 1.0))
    rel3 = max(abs(s3_05 / ex05 - 1.0), abs(s3_10 / ex10 - 1.0))
    mc05, mc10 = unified.jensen_bias_mc(0.05), unified.jensen_bias_mc(0.10)
    lo, hi = BANDS["L23_mc"]
    slo, shi = BANDS["L23_scale"]
    mc_dev = max(abs(mc05 / ex05 - 1.0), abs(mc10 / ex10 - 1.0))
    mc_scale = mc10 / mc05
    scale_dev = abs(ex10 / ex05 - 4.162457564794418)
    ok = (rel2 <= BANDS["L23_rel2"] and rel3 <= BANDS["L23_rel3"]
          and lo <= mc05 / ex05 <= hi and lo <= mc10 / ex10 <= hi
          and slo <= mc_scale <= shi and scale_dev <= 1e-12)
    return _g("L23", "Дженсен 2-го порядка: 3s^2+15s^4 (+105s^6) против точного и MC",
              "registered", ok,
              f"ряд2 {rel2:.1e}; ряд3 {rel3:.1e}; MC/точн {mc05 / ex05:.4f}/{mc10 / ex10:.4f}; "
              f"MC масштаб {mc_scale:.3f}; GH-масштаб dev {scale_dev:.1e}",
              f"ряд2 <= {BANDS['L23_rel2']}; ряд3 <= {BANDS['L23_rel3']}; MC in [{lo},{hi}]; "
              f"масштаб in [{slo},{shi}]; GH vs замкнутая 1e-12")


def L24():
    """Мост «триада -> барьер» (U4, замыкает ограничение 7 README v0.2):
    eps = w_eff^3/(C_K^1.5 k_a^2); k* = w_eff^(3/4) nu_eff^(-3/4) k_a^(-1/2)
    (C_K выпадает). Проверки: замыкание (gamma(k_a) == w_eff), совпадение
    замкнутой формы с прямым барьером, масштабный закон w_eff x2 -> k* x 2^(3/4),
    негативный контроль nu_eff <= 0 -> отказ. nu_eff -- ОБЪЯВЛЕННАЯ единица
    (гипотеза, как ell в gauge), поэтому tier -- provisional."""
    w_eff = 0.2228 * laws.k_unified(0.30, 0.20, 0.3)
    t = unified.triad_to_barrier(w_eff, 1.0, 1e-4)
    gamma_back = math.sqrt(unified.C_K_DEFAULT) * t["eps"] ** (1 / 3) * t["k_a"] ** (2 / 3)
    d_round = abs(gamma_back / w_eff - 1.0)
    d_closed = abs(t["kstar"] / t["kstar_direct"] - 1.0)
    t2 = unified.triad_to_barrier(2 * w_eff, 1.0, 1e-4)
    d_scale = abs(t2["kstar"] / t["kstar"] - 2 ** 0.75)
    raised = False
    try:
        unified.triad_to_barrier(w_eff, 1.0, 0.0)
    except ValueError:
        raised = True
    ok = (d_round <= BANDS["L24_dev"] and d_closed <= BANDS["L24_dev"]
          and d_scale <= BANDS["L24_dev"] and raised)
    return _g("L24", "мост «триада -> барьер»: k* = w_eff^(3/4) nu^(-3/4) k_a^(-1/2), C_K выпадает",
              "provisional", ok,
              f"замыкание {d_round:.1e}; закрытая/прямая {d_closed:.1e}; масштаб 2^(3/4) {d_scale:.1e}; "
              f"отказ nu=0: {raised}",
              f"все <= {BANDS['L24_dev']:.0e}; nu_eff=1e-4 ОБЪЯВЛЕНА (гипотеза отождествления оборота)")


def L25():
    """Замыкание цепи (U5): снимок -> K -> w_eff -> eps -> k* -> Pi(k) -> t_h(k).
    Горизонт P6 (2.4) против численного интеграла (2.3); законы Pi (M3)
    через золотое сечение; t_h(k*)=0; монотонность t_h по k."""
    w_eff = 0.2228 * laws.k_unified(0.30, 0.20, 0.3)
    t = unified.triad_to_barrier(w_eff, 1.0, 1e-4)
    ks = t["kstar"]
    k = np.linspace(0.05, 0.99, 128) * ks
    ch = unified.pi_horizon_chain(k, ks, t["eps"])
    hn = unified.horizon_numeric(0.05 * ks, ks, t["eps"])
    d_quad = abs(ch["t_h"][0] / hn - 1.0)
    # золотое сечение по Pi (замкнутая форма)
    f = lambda x: 3.0 * x ** (2 / 3) * (ks ** (1 / 3) - x ** (1 / 3))
    gr = (math.sqrt(5) - 1) / 2
    lo, hi = 0.0, ks
    for _ in range(200):
        c, d = hi - gr * (hi - lo), lo + gr * (hi - lo)
        if f(c) > f(d):
            hi = d
        else:
            lo = c
    d_arg = abs(0.5 * (lo + hi) / ks - 8 / 27)
    d_val = abs(f(8 / 27 * ks) / (4 / 9 * ks) - 1.0)
    d_zero = abs(unified.pi_horizon_chain(np.array([ks]), ks, t["eps"])["t_h"][0])
    mono = bool(np.all(np.diff(ch["t_h"]) <= 1e-15))
    ok = (d_quad <= BANDS["L25_quad"] and d_arg <= BANDS["L25_argmax"]
          and d_val <= BANDS["L25_value"] and d_zero <= BANDS["L25_value"] and mono)
    return _g("L25", "замыкание цепи: снимок -> ... -> k* -> Pi -> t_h; горизонт (2.4) == интеграл (2.3)",
              "provisional", ok,
              f"горизонт {d_quad:.1e}; argmax {d_arg:.1e}; max {d_val:.1e}; t_h(k*) {d_zero:.1e}; "
              f"монотонность {mono}",
              f"интеграл <= {BANDS['L25_quad']:.0e}; argmax <= {BANDS['L25_argmax']:.0e}; "
              f"значения <= {BANDS['L25_value']:.0e}; t_h убывает")


def L26():
    """Связь «качка -> дисперсия -> ценность» (U6): (1) воспроизведение
    ЗАРЕГИСТРИРОВАННОГО закона F11-D (P7) на объявленной конфигурации P7
    (seed 20260929, 192x32): V*(1) >= max(V*(0.5), V*(1.3)); (2) CRPS --
    строгий минимум при alpha=1 на своей объявленной оси (4/4);
    (3) сцепка: неучтённая фаза цикла (ea, eg, psi)=(0.37, 0.52, 0.8) даёт
    alpha_need = sqrt(1+CV^2) = 1.080 -> V*(alpha_need) < V*(1) -- ценность,
    теряемая от неучтённой фазы."""
    sys.path.insert(0, bridges.find_p7())
    sys.path.insert(0, os.path.join(os.path.dirname(bridges.find_p7()), "..", "code"))
    import p7_methodforge as p7                                     # noqa
    g = p7.FORGE["f14"]
    vals = {}
    for a in g["alpha_grid"]:
        arc = p7.MeraForge._archive(a, g["archive_cases"], 32, g["seed"])
        vr = p7.Antigrad.value_roc_curve([(c["p_hat"], c["event"]) for c in arc["cases"]])
        vals[a] = vr["best_V"]
    registered = {0.5: 0.2728, 0.7: 0.3248, 1.0: 0.4271, 1.3: 0.3646}
    d_reg = max(abs(vals[a] - registered[a]) for a in vals)
    law_d = vals[1.0] >= max(vals[0.5], vals[1.3])
    vc = unified.value_curve([0.6, 0.8, 1.0, 1.2, 1.4])
    crps_strict = (vc["crps"][2] < min(vc["crps"][0], vc["crps"][1])
                   and vc["crps"][2] < min(vc["crps"][3], vc["crps"][4]))
    cv2 = unified.cycle_moments(0.37, 0.52, 0.8)["cv2"]
    a_need = math.sqrt(1.0 + cv2)
    lo = max(x for x in vals if x <= a_need)
    hi = min(x for x in vals if x >= a_need)
    v_need = vals[lo] + (vals[hi] - vals[lo]) * (a_need - lo) / (hi - lo)
    coupled = v_need <= vals[1.0]
    ok = d_reg <= BANDS["L26_v_axis"] and law_d and crps_strict and coupled
    return _g("L26", "качка -> дисперсия -> ценность: F11-D воспроизведён; CRPS min; alpha_need=1.080",
              "provisional", ok,
              f"F11-D dev {d_reg:.1e}; закон {law_d}; CRPS min при 1: {crps_strict}; "
              f"V*(1)={vals[1.0]:.4f} -> V*(alpha_need)={v_need:.4f} ({(1 - v_need / vals[1.0]):.1%})",
              f"ось P7 <= {BANDS['L26_v_axis']}; alpha_need = sqrt(1+CV^2) -- МОЯ сцепка (declared); "
              f"контекст: на широкой оси V*(1.4) > V*(1) -- зарегистрированная полоса закона уже")


def L27():
    """Ансамбль фаз (U7): истина из цикла калибруется ФАЗОВЫМ ансамблем --
    Talagrand против ТОЧНОГО дискретно-равномерного ожидания (без биннинга);
    негативный контроль: фазово-слепой детерминистический прогноз w0*<W>
    смещён (доля истины выше < 0.5 -- правый хвост распределения)."""
    r = unified.phase_ensemble_talagrand(0.37, 0.52, 0.8)
    ok = r["chi2_per_k"] <= BANDS["L27_chi2"] and r["det_above"] <= BANDS["L27_det"]
    return _g("L27", "ансамбль фаз: цикл = калиброванный ансамбль; фазово-слепой прогноз смещён",
              "plumbing", ok,
              f"chi2/k = {r['chi2_per_k']:.3f}; доля истины выше <W> = {r['det_above']:.3f} (< 0.5)",
              f"chi2/k <= {BANDS['L27_chi2']}; det <= {BANDS['L27_det']} "
              f"(2000 случаев x 32 члена, seed 20261205)")


def L28():
    """Восстановление периода (U8): R^2-скан по ОБЪЯВЛЕННОЙ сетке
    (3..60 сут, шаг 0.5) восстанавливает истинный период из шумного ряда
    (шум a 1%, Гамма 0.5%, 30 снимков с шагом 0.5 сут); негативный
    контроль: чистый шум -> R^2 на уровне шума (полоса 0.25 обоснована
    смещением 3 параметров на 30 точках)."""
    rng = np.random.default_rng(20261205)
    P_true, n = 12.0, 30
    om = 2 * np.pi / P_true
    t = np.arange(n) * 0.5
    ea, eg, psi = 0.4, 0.5, 0.9
    a0, G0 = 1.7, 1.4
    a = a0 * (1 + ea * np.cos(om * t)) + rng.normal(0, 0.01 * a0, n)
    g = G0 * (1 + eg * np.cos(om * t - psi)) + rng.normal(0, 0.005 * G0, n)
    grid = np.arange(3.0, 60.25, 0.5)
    scan = unified.period_scan(t, a, g, grid)
    br = fit_breathing(t, a, g, scan["P"])
    d_P = abs(scan["P"] - P_true) / P_true
    d_ea, d_eg = abs(br.ea - ea), abs(br.eg - eg)
    a_n = a0 * (1 + rng.normal(0, 0.01, n))
    g_n = G0 * (1 + rng.normal(0, 0.005, n))
    scan_n = unified.period_scan(t, a_n, g_n, grid)
    ok = (d_P <= BANDS["L28_period"] and max(d_ea, d_eg) <= BANDS["L28_params"]
          and scan_n["r2"] <= BANDS["L28_noise_r2"])
    return _g("L28", "восстановление периода качки из шумного ряда: R^2-скан по объявленной сетке",
              "plumbing", ok,
              f"P {scan['P']:.2f} (истина {P_true}); dev {d_P:.1e}; ea/eg dev {d_ea:.3f}/{d_eg:.3f}; "
              f"шум-контроль R^2 {scan_n['r2']:.2f}",
              f"P <= {BANDS['L28_period']:.0%}; (ea,eg) <= {BANDS['L28_params']}; шум R^2 <= {BANDS['L28_noise_r2']}")


def L29():
    """Неравенство Поповициу (U9): sigma <= (max-min)/2 для ЛЮБОГО
    распределения; на цикле W -- 90 точек (ea, eg, psi) квадратурой;
    нарушений 0; запас (max-min)/(2 sigma) >= 1 регистрируется."""
    worst = 0.0
    margin_min = math.inf
    for ea in np.linspace(0.05, 0.9, 10):
        for eg in (0.0, 0.3, 0.7):
            for psi in (0.0, 1.0, 2.5):
                q = unified.cycle_moments_quadrature(ea, eg, psi)
                half = (q["max"] - q["min"]) / 2
                worst = max(worst, max(0.0, q["std"] - half))
                margin_min = min(margin_min, half / max(q["std"], 1e-12))
    ok = worst <= BANDS["L29_viol"] and margin_min >= 1.0
    return _g("L29", "Поповициу на цикле w: sigma <= (max-min)/2, 0 нарушений",
              "registered", ok,
              f"нарушений {worst:.1e}; минимальный запас {margin_min:.3f}",
              f"нарушений <= {BANDS['L29_viol']}; запас >= 1 (теорема, 90 точек квадратуры)")


# ════════════════════════════════════════════════════════════════════════════
# ЭМПИРИКА: гейты E01..E06 (empirical.py; кэш data_empirical/, PROVENANCE.md)
# ════════════════════════════════════════════════════════════════════════════
def E01():
    """РЕАЛЬНАЯ триада на 500 гПа (NCEP/NCAR R1, 2025): выбор стартовой даты
    с самым долгим треком среди 14 дат от 2025-01-15 (правило объявлено до
    прогона). РЕГИСТРИРУЮТСЯ ИЗМЕРЕНИЯ: a, Gamma_tot, omega0 в физических
    единицах (км, м^2/с, c^-1). Полосы нет -- это измерение, не проверка."""
    r = empirical.select_real_triad()
    if r["status"] == "SKIP":
        return Gate("E01", "реальная триада 500 гПа (NCEP R1 2025)", "empirical-plumbing",
                    "SKIP", r["reason"], "")
    st = r["res"].state
    return _g("E01", "реальная триада 500 гПа (NCEP R1 2025): детекция лаборатории на реальном поле",
              "empirical-plumbing", True,
              f"дата {r['date']} (сдвиг {r['scan_offset_days']} дн); a = {st.a / 1000:.0f} км; "
              f"Gamma_tot = {st.gamma_tot:.2e} м2/с; omega0 = {st.omega_lagrange:.2e} c^-1; "
              f"знаки {st.sign_pattern}; трек {r['tr']['n_days']} дн",
              "полосы нет: РЕАЛЬНЫЕ измерения (бокс 30-80N 20W-70E, метрика объявлена)")


def E02():
    """РЕАЛЬНАЯ вертикальная стопка 850/500/250 на дате E01: детекция на
    каждом уровне, сопоставление к 500-му (минимум смещения при совпадении
    знаков), кручение tau = d ln omega0 / d ln p и наклоны центроидов."""
    r = empirical.real_vertical_stack()
    if r["status"] == "SKIP":
        return Gate("E02", "реальная стопка 850/500/250 (NCEP R1 2025)", "empirical-plumbing",
                    "SKIP", r["reason"], "")
    ok_levels = all(row.get("ok") for row in r["rows"])
    om = {row["level"]: row["omega0_s"] for row in r["rows"] if row.get("ok")}
    return _g("E02", "реальная стопка 850/500/250 (NCEP R1 2025): цепочка на трёх уровнях",
              "empirical-plumbing", ok_levels,
              f"дата {r['date']}; omega0: 850 {om.get(850.0, float('nan')):.2e}, "
              f"500 {om.get(500.0, float('nan')):.2e}, 250 {om.get(250.0, float('nan')):.2e} c^-1; "
              f"кручение dln w/dln p = {r['twist_dln_omega_dlnp']}; "
              f"наклон 850-500 = {r['tilt_850_500_km']:.0f} км, 500-250 = {r['tilt_500_250_km']:.0f} км",
              "полосы нет: РЕАЛЬНЫЕ измерения; кручение/наклон -- наблюдение")


def E03():
    """РЕАЛЬНАЯ качка measured (закрывает «L18/L19 ждут данные» из v0.2):
    трек жизни синоптической тройки (правило объявлено: секвенциальный,
    допуск 2500 км/сут, знаки стабильны); ряд a(t), Gamma(t);
    R^2-скан по объявленной сетке периодов; fit_breathing -> source=measured
    -> цепочка w_eff. R^2 и параметры РЕАЛЬНОГО ряда -- наблюдение, не полоса."""
    r = empirical.real_breathing()
    if r["status"] == "SKIP":
        return Gate("E03", "реальная качка measured (трек жизни, NCEP R1 2025)",
                    "empirical-plumbing", "SKIP", r["reason"], "")
    ok = r["valid"] and r["source"] == "measured"
    return _g("E03", "реальная качка measured: трек жизни -> fit_breathing -> цепочка w_eff",
              "empirical-plumbing", ok,
              f"трек {r['n_days']} дн от {r['date_ref']}; P* = {r['P_days']:.1f} сут (R^2 = "
              f"{r['r2']:.2f}, наблюдение); ea = {r['ea']:.3f}; eg = {r['eg']:.3f}; "
              f"psi = {r['psi']:.2f}; K = {r['K']:.4f}; "
              f"w_eff = {r['w_eff_s']:.2e} c^-1 (omega0 = {r['omega0_s']:.2e})",
              "полосы нет: РЕАЛЬНЫЙ ряд; гармоническая модель на ряде жизни -- НАБЛЮДЕНИЕ")


def E04():
    """РЕАЛЬНЫЙ ансамбль ICON-EPS (39 членов) против истины ERA5: разброс/
    мастерство, Talagrand-ранги, CRPS двумя ТОЧНЫМИ способами (кусочно-точный
    интеграл определения == замкнутая форма поглощения, полоса 1e-10 --
    проверка ФОРМУЛ на реальных данных), шаги контроллера alpha."""
    r = empirical.real_ensemble_stats()
    if r["status"] == "SKIP":
        return Gate("E04", "реальный ансамбль ICON-EPS vs ERA5", "empirical-plumbing",
                    "SKIP", r["reason"], "")
    ok = (r["crps_piecewise_vs_absorption_max_rel_dev"] <= BANDS["E04_crps"]
          and r["n_cases"] >= BANDS["E04_min_cases"])
    return _g("E04", "реальный ансамбль ICON-EPS vs ERA5: разброс/мастерство, Talagrand, CRPS",
              "empirical-plumbing", ok,
              f"случаев {r['n_cases']} x {r['n_members']} членов; spread {r['spread_mean_C']:.2f} C, "
              f"RMSE {r['rmse_mean_C']:.2f} C, ratio {r['spread_skill_ratio']:.3f}; "
              f"Talagrand obs {r['talagrand_obs']} (chi2/k = {r['talagrand_chi2_per_k']:.2f}, наблюдение); "
              f"CRPS def==abs: {r['crps_piecewise_vs_absorption_max_rel_dev']:.1e}; "
              f"CRPS {r['crps_mean_C']:.3f} C; контроллер alpha: {['%.2f' % a for a in r['controller_alphas']]}",
              f"CRPS-тождество <= {BANDS['E04_crps']:.0e}; случаев >= {BANDS['E04_min_cases']}; "
              f"ранги/контроллер -- наблюдения")


def E05():
    """РЕАЛЬНАЯ климатология (IBTrACS v04r00, Мексиканский залив, сезоны
    2022-2024): базовая ставка p_clim (циклонов/сезон) против порога пуска
    p* = C/(eL) (конвенции P6 неизменны); пересчёт двумя способами;
    p*/p_clim -- «цена информации» решения о пуске на реальной климатологии."""
    r = empirical.real_climatology()
    if r["status"] == "SKIP":
        return Gate("E05", "реальная климатология IBTrACS -> порог пуска", "empirical-plumbing",
                    "SKIP", r["reason"], "")
    ok = (r["recount_dev"] == BANDS["E05_recount"] and r["e_check"] <= BANDS["E05_e"]
          and abs(r["p_star"] - 1.0 / (0.8704 * 40.0)) <= 1e-15)
    return _g("E05", "реальная климатология IBTrACS -> базовая ставка против порога пуска p*",
              "empirical-plumbing", ok,
              f"циклонов в боксе за сезон: {r['counts_per_season']} -> p_clim = "
              f"{r['p_clim_per_season']:.2f}/сезон; e = {r['e_loss']:.4f} (проверка {r['e_check']:.1e}); "
              f"p* = {r['p_star']:.5f}; p*/p_clim = {r['p_star_over_p_clim']:.4f}",
              f"пересчёт {BANDS['E05_recount']} расхождений; e-тождество <= {BANDS['E05_e']:.0e}; "
              f"значения -- РЕАЛЬНАЯ климатология")


def E06():
    """РЕАЛЬНЫЕ метки (IBTrACS USA_STATUS: TD/TS/HU): признаки трека ->
    ml.ClassifierSlot(EmpiricalCentroid), разрез ПО ШТОРМАМ (SID, seed
    20261205, 70/30). Порог 0.5 -- ПОРОГ ПРОВОДКИ, не заявка умения;
    базовая линия большинства печатается рядом; provenance = real."""
    r = empirical.real_labels_pipeline()
    if r["status"] == "SKIP":
        return Gate("E06", "реальные метки IBTrACS -> ClassifierSlot", "empirical-plumbing",
                    "SKIP", r["reason"], "")
    ok = r["test_accuracy"] >= BANDS["E06_floor"]
    return _g("E06", "реальные метки IBTrACS (TD/TS/HU) -> ClassifierSlot, разрез по штормам",
              "empirical-plumbing", ok,
              f"точек {r['n_points']} / штормов {r['n_storms']} (train {r['n_train']} / test "
              f"{r['n_test']}); классы {r['classes']} {r['class_counts']}; точность теста = "
              f"{r['test_accuracy']:.3f} против большинства {r['majority_baseline']:.3f}; provenance: real",
              f"порог проводки >= {BANDS['E06_floor']}; заявка умения НЕ регистрируется "
              f"(синтетика-гейт L11 проверяет проводку отдельно)")


ALL: List[Callable[[], Gate]] = [L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14, L15, L16, L17, L18, L19,
                                L20, L21, L22, L23, L24, L25, L26, L27, L28, L29,
                                E01, E02, E03, E04, E05, E06]


def run_all(verbose: bool = True) -> List[Gate]:
    out = [g() for g in ALL]
    if verbose:
        print("=" * 86)
        print("TRIAD-LAB SELF-TEST · гейты L01..L29 + E01..E06 (полосы объявлены в BANDS до прогона)")
        print("=" * 86)
        for g in out:
            print(f"  [{g.status:4}] {g.id} ({g.tier}) {g.title}")
            print(f"           значение: {g.value}")
            if g.band:
                print(f"           полоса:   {g.band}")
        npass = sum(g.status == "PASS" for g in out); nfail = sum(g.status == "FAIL" for g in out)
        nskip = sum(g.status == "SKIP" for g in out); ninfo = sum(g.status == "INFO" for g in out)
        print("-" * 86)
        print(f"  PASS {npass} · FAIL {nfail} · SKIP {nskip} · INFO {ninfo}")
    return out
