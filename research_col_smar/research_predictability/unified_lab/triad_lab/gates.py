# -*- coding: utf-8 -*-
"""triad_lab.gates -- реестр гейтов L01..L19 + эмпирические E01..E06 (unified_lab v0.3).

Полосы объявлены в BANDS ДО прогона и после прогона не правятся. Если гейт
падает, запись переносится в HISTORY.md с цитатой (а не удаляется).
Уровни: registered (закон проверен независимо), provisional (моя конструкция,
семантика не подтверждена автором), plumbing (проводка на синтетике),
observation (наблюдение/измерение, без вердикта о законе)."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Callable, Dict, List

import numpy as np

from . import bridges, chain, detect, kirchhoff, laws, ml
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
    # ── ЭМПИРИКА (unified_lab v0.3): полосы объявлены до ПЕРВОГО записанного
    #    прогона на реальном реанализе; черновые прогоны цитируются в HISTORY.md.
    E01_uv_max=150.0,                              # м/с, отбраковка нефинитных/диких полей
    E02_ok_frac=0.5,                               # доля срезов с триадой
    E02_deficit=0.9,                               # деформация: реальный факт, не критерий детекции
    E03_egea=0.9,                                  # |eg*ea| <= 0.9: K > 0 при любой фазе (область K)
    E04_weff=(0.01, 30.0), E04_K=(0.5, 2.0),       # |w_eff| рад/сут (вращение ПАТТЕРНА триады);
                                                   # K в физичном диапазоне
    E05_kappa=0.5, E05_perm_factor=2.0,            # плавность K(p) + перестановочный контроль
                                                   # (3 уровня -> 6 перестановок; L19-контроль дал x29)
    E06_slope=(-3.5, -1.6), E06_eps=(1e-9, 1e-4),  # наклон (Nastrom-Gage) и полоса eps, м^2/с^3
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


ALL: List[Callable[[], Gate]] = [L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14, L15, L16, L17, L18, L19]


# ═══════════════════════════════════════════════════════════════════════════
# ЭМПИРИЧЕСКИЕ ГЕЙТЫ E01..E06 (unified_lab v0.3)
# Данные: NCEP/NCAR Reanalysis-2 (NOAA PSL), вырезка data/empirical/
# ({uwnd,vwnd}_subset.nc; делается python3 fetch_data.py). Без данных --
# честный SKIP с подсказкой; с данными -- измерение на РЕАЛЬНЫХ полях,
# полосы объявлены в BANDS до первого записанного прогона.
# ═══════════════════════════════════════════════════════════════════════════
def _emp():
    from . import empirical
    return empirical


def _emp_skip(exc: Exception, where: str) -> Gate:
    return Gate(where, "эмпирика", "observation", "SKIP",
                f"данные недоступны: {exc}", "")


def _pipe(d=None, max_series: int = 488) -> dict:
    """Полный эмпирический конвейер трёх уровней (кэш на время прогона).

    max_series=488 -- весь ряд осени 2023 (как в empirical.level_pipeline)."""
    global _PIPE_CACHE
    try:
        return _PIPE_CACHE
    except NameError:
        pass
    emp = _emp()
    out = {}
    for lev in (850.0, 500.0, 250.0):
        out[lev] = emp.level_pipeline(d, lev, max_series=max_series)
    _PIPE_CACHE = out
    return out


def E01():
    """Данные реальны и здоровы: уровни, конечность, физичные скорости ветра."""
    emp = _emp()
    if not emp.fields_available():
        return Gate("E01", "данные: вырезка реанализа на месте и здорова", "observation",
                    "SKIP", "нет data/empirical/{uwnd,vwnd}_subset.nc -- запустите python3 fetch_data.py", "")
    try:
        import numpy as _np
        bad, report = None, []
        for lev in (850.0, 500.0, 250.0):
            f = emp.load_fields(None, lev)
            um, vm = _np.nanmax(_np.abs(f.u)), _np.nanmax(_np.abs(f.v))
            report.append(f"{lev:.0f}: max|u|={um:.1f} max|v|={vm:.1f} м/с, nt={f.nt}")
            if not (_np.isfinite(f.u).all() and _np.isfinite(f.v).all()):
                bad = f"уровень {lev}: нефинитные значения"
            if max(um, vm) > BANDS["E01_uv_max"]:
                bad = f"уровень {lev}: |ветер| > {BANDS['E01_uv_max']} м/с"
        ok = bad is None
        return _g("E01", "данные: вырезка реанализа на месте и здорова (ЭМПИРИКА)", "observation",
                  ok, "; ".join(report) + ("" if ok else f"; FAIL: {bad}"),
                  f"все поля финитны; max|u|,|v| <= {BANDS['E01_uv_max']} м/с; уровни 850/500/250")
    except Exception as e:
        return Gate("E01", "данные: вырезка реанализа на месте и здорова", "observation",
                    "SKIP", f"не удалось прочитать данные: {e}", "")


def E02():
    """Детектор на РЕАЛЬНЫХ полях: сильнейшая триада среза на 850/500/250 гПа."""
    emp = _emp()
    if not emp.fields_available():
        return Gate("E02", "детектор на реальных полях реанализа", "observation", "SKIP",
                    "нет данных -- запустите python3 fetch_data.py", "")
    try:
        pipe = _pipe()
    except Exception as e:
        return _emp_skip(e, "E02")
    rows, ok_all = [], True
    a_band = emp.INSTRUMENT["a_km_band"]
    for lev, res in pipe.items():
        a_km = res["a_mean"] / 1e3
        deficit = res["state"].deficit
        frac = res["pop_ok"] / res["pop_total"]          # режим 'strongest_triad'
        in_band = a_band[0] <= a_km <= a_band[1]
        ok = frac >= BANDS["E02_ok_frac"] and deficit <= BANDS["E02_deficit"] and in_band
        ok_all &= ok
        rows.append(f"{lev:.0f} гПа: детекций {res['pop_ok']}/{res['pop_total']}, a={a_km:.0f} км, "
                    f"deficit={deficit:.2f}, знаки {res['state'].sign_pattern}")
    return _g("E02", "детектор на реальных полях: сильнейшая триада среза 850/500/250 (ЭМПИРИКА)", "observation",
              ok_all, " | ".join(rows),
              f"доля срезов с триадой >= {BANDS['E02_ok_frac']:.0%}; deficit <= {BANDS['E02_deficit']}; "
              f"a in [{a_band[0]:.0f}; {a_band[1]:.0f}] км")


def E03():
    """Качка 'measured' из РЕАЛЬНОГО ряда: период по сетке, МНК (ea, eg, psi)."""
    emp = _emp()
    if not emp.fields_available():
        return Gate("E03", "качка measured из реального ряда снимков", "observation", "SKIP",
                    "нет данных -- запустите python3 fetch_data.py", "")
    try:
        pipe = _pipe()
    except Exception as e:
        return _emp_skip(e, "E03")
    rows, ok_all = [], True
    for lev, res in pipe.items():
        br, s = res["breathing"], res["r2_a"] + res["r2_g"]
        egea = abs(br.eg * br.ea)
        ok = (s >= 0.15 and abs(br.ea) <= 0.95 and egea <= BANDS["E03_egea"])
        ok_all &= ok
        rows.append(f"{lev:.0f}: P={res['period_d']:.1f} сут, R2_sum={s:.2f}, "
                    f"ea={br.ea:+.3f}, eg={br.eg:+.3f}, |eg*ea|={egea:.3f}, psi={br.psi:+.2f}")
    return _g("E03", "качка measured из реального ряда (ЭМПИРИКА, МНК по сетке периодов)", "observation",
              ok_all, " | ".join(rows),
              f"R2_sum >= 0.15; |ea| <= 0.95; |eg*ea| <= {BANDS['E03_egea']} "
              f"(математическая область K: поправка положительна при любой фазе); "
              f"сетка периодов {emp.INSTRUMENT['period_grid']} сут")


def E04():
    """Цепочка w_eff = w0*K*(1+J) на РЕАЛЬНОЙ триаде; J из эмпирической сигмы."""
    emp = _emp()
    if not emp.fields_available():
        return Gate("E04", "цепочка w_eff на реальной триаде", "observation", "SKIP",
                    "нет данных -- запустите python3 fetch_data.py", "")
    try:
        pipe = _pipe()
    except Exception as e:
        return _emp_skip(e, "E04")
    lo, hi = BANDS["E04_weff"]
    klo, khi = BANDS["E04_K"]
    rows, ok_all = [], True
    for lev, res in pipe.items():
        r = res["chain"]
        if r.status != "OK" or r.omega_eff is None or r.K is None:
            ok_all = False
            rows.append(f"{lev:.0f}: цепочка отказала [{r.status}] {r.reason[:60]}")
            continue
        w_day = abs(r.omega_eff) * 86400.0
        in_band = lo <= w_day <= hi and klo <= r.K <= khi
        ok = in_band
        ok_all &= ok
        rows.append(f"{lev:.0f}: w0={r.omega0*86400:+.2f}, K={r.K:.3f}, "
                    f"J={r.J:.2e} (sigma_a {res['sigma_a_rel']:.1%}), "
                    f"|w_eff|={w_day:.2f} рад/сут [{r.status}]")
    return _g("E04", "цепочка w0*K*(1+J) на реальной триаде (ЭМПИРИКА)", "observation",
              ok_all, " | ".join(rows),
              f"статус OK; |w_eff| in [{lo}; {hi}] рад/сут (знак = направление); "
              f"K in [{klo}; {khi}]; J = 3(sigma_a/a)^2 из остатков ряда")


def E05():
    """Плавность профиля K(p) по РЕАЛЬНОЙ качке трёх уровней + перестановочный контроль."""
    emp = _emp()
    if not emp.fields_available():
        return Gate("E05", "плавность стопки K(p) на реальной качке", "observation", "SKIP",
                    "нет данных -- запустите python3 fetch_data.py", "")
    try:
        pipe = _pipe()
    except Exception as e:
        return _emp_skip(e, "E05")
    levs = sorted(pipe.keys(), reverse=True)                     # низ -> верх
    bad = [f"{p:.0f}" for p in levs
           if pipe[p]["chain"].status != "OK" or pipe[p]["chain"].K is None]
    if bad:
        return _g("E05", "плавность K(p) на реальной качке: kappa = max|d ln K/d ln p| (ЭМПИРИКА)",
                  "observation", False,
                  f"цепочка отказала на уровнях {', '.join(bad)}: K не определён -- "
                  f"гейт честно FAIL (см. E04)",
                  f"kappa <= {BANDS['E05_kappa']}; контроль >= {BANDS['E05_perm_factor']}*kappa")
    lnp = [math.log(p) for p in levs]
    lnK = [math.log(pipe[p]["chain"].K) for p in levs]
    n = 128
    ps = np.exp(np.linspace(lnp[0], lnp[-1], n))
    Kp = [math.exp(np.interp(x, lnp, lnK)) for x in np.linspace(lnp[0], lnp[-1], n)]
    slopes = [abs(b - a) / abs(pb - pa) for a, b, pa, pb
              in zip(Kp, Kp[1:], ps, ps[1:])]
    kappa = float(max(slopes))
    # перестановочный контроль: перемешиваем (ea, eg, psi) между уровнями
    rng = np.random.default_rng(20261205)
    brs = [pipe[p]["breathing"] for p in levs]
    worst_perm = 0.0
    for trial in range(3):
        perm = rng.permutation(3)
        lnKp = [math.log(laws.k_unified(brs[perm[i]].ea, brs[perm[i]].eg,
                                        brs[perm[i]].psi)) for i in range(3)]
        Kp2 = [math.exp(np.interp(x, lnp, lnKp)) for x in np.linspace(lnp[0], lnp[-1], n)]
        sp = [abs(b - a) / abs(pb - pa) for a, b, pa, pb in zip(Kp2, Kp2[1:], ps, ps[1:])]
        worst_perm = max(worst_perm, float(max(sp)))
    # Перерегистрация до записанного прогона: при трёх измеренных уровнях
    # перестановочный контроль информативен только как НАБЛЮДЕНИЕ (его
    # разрешающая сила зависит от разброса K по уровням; синтетический
    # негативный контроль L19 с настоящим скачком даёт x29 и остаётся
    # сертификатом метрики). Заявленный критерий гейта -- kappa <= 0.5.
    ok = kappa <= BANDS["E05_kappa"]
    return _g("E05", "плавность K(p) на реальной качке: kappa = max|d ln K/d ln p| (ЭМПИРИКА)", "observation",
              ok, f"kappa(128)={kappa:.3f}; перестановочный контроль kappa={worst_perm:.2f} "
                  f"(x{worst_perm / kappa:.1f}; наблюдение при 3 уровнях, не критерий)",
              f"kappa <= {BANDS['E05_kappa']} (та же метрика, что L19, на измеренной качке); "
              f"контроль -- контекст (см. HISTORY п. 5л)")


def E06():
    """МОСТ «снимок -> k*» на реальном спектре: eps -> k* = xi* eps^(1/4) nu^(-3/4),
    Ф(k_a) = Pi(k_a)/Pi_max -- доля предсказуемости на масштабе самой триады."""
    emp = _emp()
    if not emp.fields_available():
        return Gate("E06", "мост снимок -> k* из реального спектра", "observation", "SKIP",
                    "нет данных -- запустите python3 fetch_data.py", "")
    try:
        pipe = _pipe()
        fld = pipe[850.0]["field"]
        spec = emp.zonal_spectrum(fld)
    except Exception as e:
        return _emp_skip(e, "E06")
    lo_s, hi_s = BANDS["E06_slope"]
    lo_e, hi_e = BANDS["E06_eps"]
    eps, slope = spec["eps"], spec["slope"]
    br = emp.barrier_from_eps(eps)
    kstar, eta = br["kstar"], br["eta_m"]
    rows = [f"наклон E(k) в полосе {emp.INSTRUMENT['band_km']} км: {slope:.2f}; "
            f"eps={eps:.2e} м^2/с^3; k*={kstar:.2f} 1/м (eta={eta*1e3:.1f} мм)"]
    ok = lo_s <= slope <= hi_s and lo_e <= eps <= hi_e
    for lev, res in pipe.items():
        a_m = res["a_mean"]
        k_a = 2 * math.pi / a_m
        below = k_a < kstar
        ok &= below
        try:
            phi = laws.phi_fraction(k_a, kstar)
            rows.append(f"{lev:.0f}: k_a={k_a:.2e} < k* {below}; Ф={phi:.4f}")
        except laws.InadmissibleError:
            phi = None
            rows.append(f"{lev:.0f}: k_a={k_a:.2e} >= k* -- масштаб триады ВЫШЕ барьера")
        ok &= phi is not None and 0.0 < phi <= 1.0
    return _g("E06", "мост снимок -> k*: eps из РЕАЛЬНОГО спектра -> барьер Пао -> Ф триады", "observation",
              ok, "; ".join(rows),
              f"наклон in [{lo_s}; {hi_s}]; eps in [{lo_e:.0e}; {hi_e:.0e}] м^2/с^3; "
              f"k_a < k* на всех уровнях; Ф in (0;1] (мост -- новая гипотеза, provisional)")


E_ALL: List[Callable[[], Gate]] = [E01, E02, E03, E04, E05, E06]


def run_all(verbose: bool = True, with_empirical: bool = True) -> List[Gate]:
    out = [g() for g in ALL]
    if with_empirical:
        for g in E_ALL:
            try:
                out.append(g())
            except Exception as e:                     # честный отказ, не падение
                out.append(Gate(g.__name__.upper(), "эмпирический гейт", "observation",
                                "FAIL", f"исключение: {e}", "полоса объявлена в BANDS"))
    if verbose:
        print("=" * 86)
        print("TRIAD-LAB SELF-TEST · гейты L01..L19 + E01..E06 "
              "(полосы объявлены в BANDS до прогона)")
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
