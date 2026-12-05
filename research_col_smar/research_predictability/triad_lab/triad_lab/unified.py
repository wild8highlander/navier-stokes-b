# -*- coding: utf-8 -*-
"""triad_lab.unified -- слой ЕДИНОЙ ТЕОРИИ (v1.0.0-unified).

Объединяет каркас триад (lemma D / единая поправка K), слой Дженсена (P7 M7)
и слой предсказуемости (P7 M2/M3, барьер) в одну цепочку с замкнутыми
формулами. Все законы этого модуля -- НОВЫЕ (сессия 2026-12-05); полосы
объявлены в gates.BANDS до прогона.

Цепочка единой теории (каждая стрелка -- закон с проверкой):

    снимок -> триада -> w0 (TRX-13 E3) -> K (лемма D + дыхание Г)
           -> w_eff = w0*K*(1+J) -> eps -> k* -> Pi(k) -> t_h(k) -> p* -> V*

Новые законы:

  [U1, L21]  цикл-дисперсия: CV^2 оборота за цикл -- ЗАМКНУТАЯ ФОРМА через
             семейство интегралов J_n = <(1+ea cos phi)^(-n)>:
               J_0 = (1-ea^2)^(-1/2)                    (H1)
               J_1 = (1-ea^2)^(-3/2)                    (лемма D)
               J_2 = (1+ea^2/2)(1-ea^2)^(-5/2)
               J_3 = (1+3ea^2/2)(1-ea^2)^(-7/2)
             рекурсия J_n = J_{n-1} + (ea/(n-1)) dJ_{n-1}/d(ea).
             <W> = J_1 - eg*ea*cos(psi)*(1-ea^2)^(-3/2) = K  (совпадает с L02);
             <W^2> = J_3 + 2 eg cos(psi) C_1
                     + eg^2 [ cos^2(psi) C_2 + sin^2(psi)(J_3 - C_2) ],
               C_1 = <cos phi / D^4> = (J_2 - J_3)/ea,
               C_2 = <cos^2 phi / D^4> = (J_1 - 2 J_2 + J_3)/ea^2,
               D = 1 + ea cos phi; нечётные по sin phi члены равны 0.

  [U2, L22]  точный диапазон w по циклу: стационарные точки W(phi) --
             корни ТОЧНОГО условия
               eg sin(phi-psi)(1+ea cos phi) = 2 ea sin phi (1+eg cos(phi-psi)),
             срез eg=0 -- замкнутая форма: max/min = ((1+ea)/(1-ea))^2.
             Заменяет наблюдение L16 (сетку) точным алгоритмом.

  [U3, L23]  уточнение Дженсена 2-го порядка: для шума снимка eps~N(0,sigma^2)
               E[(1+eps)^(-2)] = 1 + 3 sigma^2 + 15 sigma^4 + 105 sigma^6 - ...
             (коэффициенты (2k-1)!!; 2-й порядок = 3 sigma^2 + 15 sigma^4);
             масштабный закон bias(2*sigma)/bias(sigma) = 4.149 (не 4.0).

  [U4, L24]  мост «триада -> барьер» (замыкает ограничение 7 README v0.2):
             отождествление оборота триады с K41-оборотом на масштабе
             k_a = 2*pi/a:  eps = w_eff^3 / (C_K^(3/2) k_a^2),
               k* = C_K^(-1/8) w_eff^(3/4) nu_eff^(-3/4) k_a^(-1/2),
             nu_eff -- ОБЪЯВЛЕННАЯ единица (гипотеза, как ell в gauge);
             АЛГЕБРА моста точная, физическое отождествление -- provisional.

  [U5, L25]  замыкание цепи: снимок -> ... -> k* -> Pi(k) -> t_h(k);
             t_h(k) = Pi(k)/gamma(k); свойства: Pi(k*)=0, argmax=(8/27)k*,
             max=(4/9)k*, t_h убывает по k (горизонт сжимается к мелким
             масштабам).

  [U6, L26]  связь качка -> дисперсия -> ценность: неучтённая фаза цикла
             эквивалентна недо-разбросу с дисперсией CV^2 (U1); ось значения
             V*(alpha) (Murphy-Richardson, экономика объявлена) имеет строгий
             максимум при alpha=1 (перепроверка закона F11 на своей оси);
             проигрыш ценности от неучтённой фазы: V*(alpha_need) < V*(1).

  [U7, L27]  ансамбль фаз: истина, нарисованная из цикла, калибруется
             ФАЗОВЫМ ансамблем (Talagrand равномерен); фазово-слепой
             детерминистический прогноз -- катастрофически недо-разбросан
             (негативный контроль). Перевод ограничения 1 README в язык
             ансамблей.

  [U8, L28]  восстановление периода: сетка P объявлена до прогона, R^2-выбор
             восстанавливает истинный период из шумного ряда; негативный
             контроль (чистый шум) -- амплитуда на уровне шума.

  [U9, L29]  неравенство Поповициу: sigma <= (max-min)/2 для ЛЮБОГО
             распределения; на цикле W проверяется квадратурой; запас
             (max-min)/(2 sigma) регистрируется.

  [U10, L20] N-НЕЗАВИСИМОСТЬ поправки качки: для правильного N-угольника
             w_N = Gamma(N-1)/(4 pi R^2) ~ R^(-2) -- ТА ЖЕ структура, что у
             триады, поэтому лемма D и единая поправка K действуют БЕЗ
             ИЗМЕНЕНИЙ при всех N (2..12): K_N = K. Обобщение леммы D.

Статусы: registered (алгебра + независимая квадратура), provisional
(конструкция с объявленными единицами), plumbing (проводка на синтетике).
"""
from __future__ import annotations

import math
from typing import Tuple

import numpy as np

C_K_DEFAULT = 1.5          # константа K41 -- конвенция P6 (k_star_barrier), НЕ меняется


# ==========================================================================
# семейство интегралов J_n = <(1+e cos phi)^(-n)>, |e|<1
# ==========================================================================
def j_family(ea: float) -> Tuple[float, float, float, float]:
    """J_0..J_3 -- замкнутые формы (U1); каждая независимо проверяется
    квадратурой в гейте L21."""
    e = float(ea)
    if not abs(e) < 1.0:
        raise ValueError(f"|ea|={abs(e):.6g} >= 1: семейство J_n не определено")
    s = 1.0 - e * e
    j0 = s ** -0.5
    j1 = s ** -1.5
    j2 = (1.0 + 0.5 * e * e) * s ** -2.5
    j3 = (1.0 + 1.5 * e * e) * s ** -3.5
    return j0, j1, j2, j3


def _j_quadrature(ea: float, n: float, num: int = 1 << 16) -> float:
    """Независимая проверка: периодическая трапеция для D^(-n)."""
    phi = 2.0 * math.pi * np.arange(num) / num
    return float(np.mean((1.0 + ea * np.cos(phi)) ** (-n)))


def cycle_moments(ea: float, eg: float, psi: float) -> dict:
    """Моменты W(phi) = (1+eg cos(phi-psi))/(1+ea cos phi)^2 по циклу (U1).

    Возвращает mean (= K, единая поправка), mean_sq, cv2 (дисперсия цикла),
    std, min/max -- все в замкнутой форме; гейт L21 сверяет с квадратурой."""
    j0, j1, j2, j3 = j_family(ea)
    s = 1.0 - ea * ea
    mean = j1 * (1.0 - eg * ea * math.cos(psi))          # == laws.k_unified
    c1 = (j2 - j3) / ea if abs(ea) > 1e-8 else 0.0       # <cos phi / D^4>
    c2 = ((j1 - 2.0 * j2 + j3) / (ea * ea)) if abs(ea) > 1e-8 else 0.5
    cp, sp = math.cos(psi), math.sin(psi)
    mean_sq = (j3 + 2.0 * eg * cp * c1
               + eg * eg * (cp * cp * c2 + sp * sp * (j3 - c2)))
    var = max(mean_sq - mean * mean, 0.0)
    return {"mean": mean, "mean_sq": mean_sq, "var": var,
            "std": math.sqrt(var), "cv2": var / mean ** 2,
            "j0": j0, "j1": j1, "j2": j2, "j3": j3}


def cycle_moments_quadrature(ea: float, eg: float, psi: float,
                             n: int = 1 << 16) -> dict:
    """Независимая проверка U1: среднее/второй момент по фазе трапецией."""
    phi = 2.0 * math.pi * np.arange(n) / n
    w = (1.0 + eg * np.cos(phi - psi)) / (1.0 + ea * np.cos(phi)) ** 2
    mean = float(np.mean(w))
    mean_sq = float(np.mean(w * w))
    return {"mean": mean, "mean_sq": mean_sq, "var": max(mean_sq - mean * mean, 0.0),
            "std": math.sqrt(max(mean_sq - mean * mean, 0.0)),
            "min": float(w.min()), "max": float(w.max())}


# ==========================================================================
# U2: точный диапазон W по циклу
# ==========================================================================
def _stationary_points(ea: float, eg: float, psi: float,
                       n_scan: int = 4096) -> np.ndarray:
    """Корни ТОЧНОГО условия стационарности (U2):
    f(phi) = eg sin(phi-psi)(1+ea cos phi) - 2 ea sin phi (1+eg cos(phi-psi)) = 0.
    Сетка для БРАКЕТИРОВАНИЯ корней (полоса несёт только поиск, не значение)."""
    phi = 2.0 * math.pi * np.arange(n_scan + 1) / n_scan
    f = (eg * np.sin(phi - psi) * (1.0 + ea * np.cos(phi))
         - 2.0 * ea * np.sin(phi) * (1.0 + eg * np.cos(phi - psi)))
    roots = []
    for i in range(n_scan):
        a, b, fa, fb = phi[i], phi[i + 1], f[i], f[i + 1]
        if fa == 0.0:
            roots.append(a)
        elif fa * fb < 0.0:
            lo, hi = a, b                          # бисекция до 1e-14 рад
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                fm = (eg * math.sin(mid - psi) * (1.0 + ea * math.cos(mid))
                      - 2.0 * ea * math.sin(mid) * (1.0 + eg * math.cos(mid - psi)))
                if fm == 0.0:
                    lo = hi = mid
                    break
                if fa * fm < 0.0:
                    hi, fb = mid, fm
                else:
                    lo, fa = mid, fm
            roots.append(0.5 * (lo + hi))
    return np.array(sorted(roots))


def cycle_range(ea: float, eg: float, psi: float) -> dict:
    """Точный диапазон W(phi) (U2): значение в стационарных точках.
    При eg >= 1 знаменатель 1+eg cos(phi-psi) проходит через 0: W неограничен
    (нестационарный случай), возвращается статус ILL_POSED (гвард L22)."""
    if not abs(ea) < 1.0:
        raise ValueError("ea вне допустимой области")
    if eg >= 1.0:
        return {"status": "ILL_POSED",
                "reason": f"eg={eg:.3f} >= 1: Gamma_tot(t) меняет знак, W неограничен"}
    roots = _stationary_points(ea, eg, psi)
    w = [(1.0 + eg * math.cos(r - psi)) / (1.0 + ea * math.cos(r)) ** 2
         for r in roots]
    # концы периода проверять не нужно: W периодична, стационарные точки полны
    return {"status": "OK", "min": float(min(w)), "max": float(max(w)),
            "n_stations": len(w),
            "ratio": float(max(w) / min(w)) if min(w) > 0 else float("inf")}


# ==========================================================================
# U3: Дженсен 2-го порядка
# ==========================================================================
def jensen_bias_series(sigma: float) -> Tuple[float, float]:
    """Смещение E[(1+eps)^-2]-1: 2-й порядок (3 sigma^2 + 15 sigma^4)
    и 3-й порядок (+105 sigma^6) -- U3."""
    return (3.0 * sigma ** 2 + 15.0 * sigma ** 4,
            3.0 * sigma ** 2 + 15.0 * sigma ** 4 + 105.0 * sigma ** 6)


def jensen_bias_exact(sigma: float, n_nodes: int = 128) -> float:
    """Точное E[(1+eps)^-2]-1 для eps~N(0,sigma^2) -- Гаусс-Эрмит."""
    x, w = np.polynomial.hermite.hermgauss(n_nodes)
    eps = math.sqrt(2.0) * sigma * x
    return float(np.dot(w, (1.0 + eps) ** -2.0) / math.sqrt(math.pi) - 1.0)


def jensen_bias_mc(sigma: float, n_draws: int = 4_000_000,
                   seed: int = 20261205) -> float:
    rng = np.random.default_rng(seed)
    eps = rng.normal(0.0, sigma, n_draws)
    return float(np.mean((1.0 + eps) ** -2.0) - 1.0)


# ==========================================================================
# U4/U5: мост триада -> барьер -> Pi(k) -> t_h(k)
# ==========================================================================
def triad_to_barrier(w_eff: float, a: float, nu_eff: float,
                     c_k: float = C_K_DEFAULT) -> dict:
    """U4: отождествление оборота триады с K41-оборотом на масштабе k_a=2*pi/a.

      eps   = w_eff^3 / (C_K^1.5 * k_a^2)         (определение каскадного eps)
      k*    = (sqrt(C_K) eps^(1/3) / nu_eff)^(3/4) (барьер gamma(k*)=nu k*^2)
            = w_eff^(3/4) nu_eff^(-3/4) k_a^(-1/2)  (замкнутая форма;
              C_K ВЫПАДАЕТ: барьер из оборота триады НЕ зависит от C_K --
              инвариантность моста),

    nu_eff -- ОБЪЯВЛЕННАЯ единица (эффективная вязкость на синоптическом
    масштабе; гипотеза, роль как ell в gauge-гипотезе G). Алгебра точная."""
    if a <= 0 or w_eff <= 0 or nu_eff <= 0:
        raise ValueError("w_eff, a, nu_eff должны быть > 0")
    k_a = 2.0 * math.pi / a
    eps = w_eff ** 3 / (c_k ** 1.5 * k_a ** 2)
    kstar_closed = w_eff ** 0.75 * nu_eff ** -0.75 * k_a ** -0.5
    kstar_direct = (math.sqrt(c_k) * eps ** (1.0 / 3.0) / nu_eff) ** 0.75
    return {"k_a": k_a, "eps": eps, "kstar": kstar_closed,
            "kstar_direct": kstar_direct}


def pi_horizon_chain(k: np.ndarray, kstar: float, eps: float,
                     c_k: float = C_K_DEFAULT) -> dict:
    """U5: цепь Pi(k) -> t_h(k) на своей сетке масштабов.

    Горизонт P6 (2.3)-(2.4): t_h(k0) = int_{k0}^{k*} dk/gamma(k)
                                        = (3/sqrt(C_K)) eps^(-1/3) (k*^(1/3)-k0^(1/3)),
    гамма K41: gamma(k) = sqrt(C_K) eps^(1/3) k^(2/3);
    Pi(k) = t_h(k) gamma(k) = 3 k^(2/3) (k*^(1/3)-k^(1/3))  [M2, P7].
    Здесь t_h -- замкнутая форма P6 (2.4); численный интеграл (2.3) --
    независимая проверка в гейте L25."""
    k = np.asarray(k, float)
    gamma = math.sqrt(c_k) * eps ** (1.0 / 3.0) * k ** (2.0 / 3.0)
    pi = 3.0 * k ** (2.0 / 3.0) * (kstar ** (1.0 / 3.0) - k ** (1.0 / 3.0))
    th = (3.0 / math.sqrt(c_k)) * eps ** (-1.0 / 3.0) * (kstar ** (1.0 / 3.0) - k ** (1.0 / 3.0))
    th = np.where(k <= kstar, th, 0.0)
    return {"k": k, "gamma": gamma, "pi": pi, "t_h": th}


def horizon_numeric(k0: float, kstar: float, eps: float,
                    c_k: float = C_K_DEFAULT, n: int = 8000) -> float:
    """Независимая проверка (2.3): t_h = int_{k0}^{k*} dk/gamma(k) --
    периодическая трапеция на n узлах (Simpson-класс P6)."""
    ks = np.linspace(k0, kstar, n)
    g = math.sqrt(c_k) * eps ** (1.0 / 3.0) * ks ** (2.0 / 3.0)
    return float(np.trapezoid(1.0 / g, ks))


# ==========================================================================
# U6: ось значения V*(alpha) (Murphy-Richardson) и связь с качкой
# ==========================================================================
def value_curve(alpha_grid, n_cases: int = 400, n_members: int = 32,
                seed: int = 20261205, cost_loss_ratio: float = 0.025):
    """Ось V*(alpha) -- перерасчёт закона F11 (P7) на своей объявленной оси.

    Конструкция MERA (объявлена до прогона): n_cases случаев с климатом
    mu_j ~ U[0;3] и масштабом sigma_j ~ U[0.2;0.8]; истина y_j = mu_j +
    sigma_j*eta_j; члены ансамбля x_ij = mu_j + alpha*sigma_j*xi_ij (при
    alpha=1 ансамбль КАЛИБРОВАН: разброс членов = разброс истины).
    Событие: y_j >= q, q = 70-й процентиль y (объявлен); прогноз
    p_j = доля членов >= q; порог пуска p0 сканируется.

    Относительная ценность (Murphy 1977 / Richardson 2000) при отношении
    издержек r = C/L (конвенции P6: C=1, L=40 -> r=0.025):

      E_sys/L  = r*(VP + FP) + (1 - VP)     VP = P(пуск|событие),
                                            FP = P(пуск|без события)
      E_clim/L = min(r, s_bar)              s_bar = P(y>=q) -- климат
      E_perf/L = r*s_bar                    идеальная система
      V(p0) = (E_clim - E_sys)/(E_clim - E_perf);  V* = max_p0 V(p0).

    CRPS -- замкнутая форма поглощения на членах против истины."""
    rng = np.random.default_rng(seed)
    mu = rng.uniform(0.0, 3.0, n_cases)
    sg = rng.uniform(0.2, 0.8, n_cases)
    y = mu + sg * rng.normal(0.0, 1.0, n_cases)
    q = float(np.quantile(y, 0.70))
    s_bar = float(np.mean(y >= q))
    r = cost_loss_ratio
    p0_grid = np.linspace(0.005, 0.95, 400)
    v_star, crps = [], []
    for al in alpha_grid:
        x = mu[:, None] + al * sg[:, None] * rng.normal(0.0, 1.0, (n_cases, n_members))
        prob = np.mean(x >= q, axis=1)
        v_best = -np.inf
        for p0 in p0_grid:
            fire = prob >= p0
            vp_r = float(np.sum(fire & (y >= q)) / max(float(np.sum(y >= q)), 1.0))
            fp_r = float(np.sum(fire & (y < q)) / max(float(np.sum(y < q)), 1.0))
            e_sys = s_bar * (r * vp_r + (1.0 - vp_r)) + (1.0 - s_bar) * r * fp_r
            e_clim = min(r, s_bar)
            e_perf = r * s_bar
            v_best = max(v_best, (e_clim - e_sys) / (e_clim - e_perf))
        v_star.append(float(v_best))
        # CRPS членов против истины (замкнутая форма поглощения)
        t1 = np.mean(np.abs(x - y[:, None]), axis=1)
        t2 = (np.sum(np.abs(x[:, :, None] - x[:, None, :]), axis=(1, 2))
              / (2.0 * n_members ** 2))
        crps.append(float(np.mean(t1 - t2)))
    return {"alpha": list(alpha_grid), "v_star": v_star, "crps": crps,
            "q": q, "s_bar": s_bar}


def phase_ensemble_talagrand(ea: float, eg: float, psi: float, w0: float = 1.0,
                             n_cases: int = 2000, n_members: int = 32,
                             seed: int = 20261205, n_bins: int = 10):
    """Истина: w_i = w0*W(phi_i), phi_i ~ U[0,2pi) (n_cases «событий»).
    Ансамбль: n_members фаз из того же цикла. Ранг истины в ансамбле должен
    быть равномерен (калибровка по построению -- ЦИКЛ И ЕСТЬ АНСАМБЛЬ).
    Негативный контроль: детерминистический фазово-слепой прогноз w0*<W> --
    доля истины выше него отклоняется от 0.5 (смещённый прогноз).
    Ранг дискретен (M+1 значений); ожидание chi2 -- ТОЧНОЕ дискретное
    равномерное 1/(M+1) на КАЖДОЕ значение ранга (без биннинга)."""
    rng = np.random.default_rng(seed)
    phi_t = rng.uniform(0, 2 * math.pi, n_cases)
    w_t = w0 * (1.0 + eg * np.cos(phi_t - psi)) / (1.0 + ea * np.cos(phi_t)) ** 2
    ranks = np.zeros(n_cases)
    for i in range(n_cases):
        phi_m = rng.uniform(0, 2 * math.pi, n_members)
        w_m = w0 * (1.0 + eg * np.cos(phi_m - psi)) / (1.0 + ea * np.cos(phi_m)) ** 2
        ranks[i] = float(np.mean(w_m < w_t[i]))
    k_int = np.round(ranks * n_members).astype(int)
    obs = np.bincount(k_int, minlength=n_members + 1)
    exp = n_cases / (n_members + 1.0)
    chi2 = float(np.sum((obs - exp) ** 2 / exp) / n_members)   # k = M степеней
    mean_w = w0 * cycle_moments(ea, eg, psi)["mean"]
    det_above = float(np.mean(w_t > mean_w))
    return {"ranks": ranks, "chi2_per_k": chi2, "obs": obs.tolist(),
            "det_above": det_above}


# ==========================================================================
# U8: восстановление периода из шумного ряда
# ==========================================================================
def _harmonic_r2(t: np.ndarray, y: np.ndarray, period: float) -> float:
    """R^2 гармонического фитта y ~ m + b*cos(om t) + c*sin(om t)."""
    om = 2.0 * math.pi / period
    A = np.column_stack([np.ones_like(t), np.cos(om * t), np.sin(om * t)])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    pred = A @ coef
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    return 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0


def period_scan(t: np.ndarray, a: np.ndarray, gamma_tot: np.ndarray,
                p_grid: np.ndarray) -> dict:
    """R^2-скан по ОБЪЯВЛЕННОЙ сетке периодов (U8): лучший период по среднему
    R^2 двух рядов (a и Gamma_tot). Сама качка восстанавливается fit_breathing
    на выбранном периоде -- отдельно в гейте."""
    best = None
    for P in p_grid:
        r2 = 0.5 * _harmonic_r2(t, a, float(P)) + 0.5 * _harmonic_r2(t, gamma_tot, float(P))
        if best is None or r2 > best["r2"]:
            best = {"P": float(P), "r2": float(r2)}
    return best
