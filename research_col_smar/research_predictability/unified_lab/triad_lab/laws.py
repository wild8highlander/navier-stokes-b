# -*- coding: utf-8 -*-
"""
triad_lab.laws -- цепочка законов лаборатории триад.

Что здесь «заверено» чужими архивами, а что моё:

  [polyvortex, лемма D]  <w_kin> = w_N (1-eps^2)^(-3/2)           -> k_pulsation
  [polyvortex, теор. B]  допустимость: eps<1  <=>  C_Ch > pi ln 2   -> is_admissible
  [polyvortex, H1]       eps = 1/(e^(C/pi)-1), w = (2pi/T) e^(C/pi) -> gauge_*
  [polyvortex, W7]       T_comp(N,C) (D1)                          -> t_comp
  [TRX-13, E3]           w = Gamma_tot/(2 pi a^2), точно при любых Gamma_i(t)
  [P7, M2/M3]            Pi(k)=3k^(2/3)(k*^(1/3)-k^(1/3))          -> pi_spectrum
  [P7, M7]               E[f]-f(x0) = 1/2 Tr(H Sigma)              -> jensen_gap

  [МОЁ, не из архивов]   k_unified: поправка при одновременном дыхании
        размера a(t)=a0(1+ea cos phi) и циркуляции G(t)=G0(1+eg cos(phi-psi)):
            K = (1-ea^2)^(-3/2) (1 - eg*ea*cos psi)
        Вывод: <1/(1+e cos)^2> = (1-e^2)^(-3/2),
               <cos/(1+e cos)^2> = -e (1-e^2)^(-3/2)  (производная по e от
               <1/(1+e cos)> = (1-e^2)^(-1/2)), <sin/(...)^2> = 0 по симметрии.
        Это КИНЕМАТИЧЕСКИЙ закон (лемма C: симметрично пульсирующий
        многоугольник не орбита Кирхгофа). Динамически проверяется только
        срез ea = 0 (см. kirchhoff.py, гейт L06).
"""
from __future__ import annotations

import math
from typing import Callable, Sequence, Tuple

import numpy as np

C_STAR = math.pi * math.log(2.0)          # порог допустимости polyvortex


class InadmissibleError(ValueError):
    """Закон определён только при |eps| < 1 (иначе радиус проходит через 0)."""


# --------------------------------------------------------------------------
# Жёсткое вращение (Лагранж / Кирхгоф)
# --------------------------------------------------------------------------
def lagrange_omega(gamma_tot: float, a: float) -> float:
    """w = Gamma_tot / (2 pi a^2): равносторонняя триада со стороной a."""
    return gamma_tot / (2.0 * math.pi * a * a)


def ngon_omega(gamma: float, big_r: float, n: int) -> float:
    """w_N = Gamma (N-1) / (4 pi R^2): правильный N-угольник, равные вихри."""
    return gamma * (n - 1) / (4.0 * math.pi * big_r * big_r)


# --------------------------------------------------------------------------
# Калибровочный закон H1 и допустимость
# --------------------------------------------------------------------------
def gauge_amplitude(c_ch: float) -> float:
    return 1.0 / (math.exp(c_ch / math.pi) - 1.0)


def gauge_frequency(c_ch: float, t_period: float) -> float:
    return (2.0 * math.pi / t_period) * math.exp(c_ch / math.pi)


def is_admissible(c_ch: float) -> bool:
    return c_ch > C_STAR


# --------------------------------------------------------------------------
# Поправка на качку (пульсацию)
# --------------------------------------------------------------------------
def k_pulsation(ea: float) -> float:
    """Лемма D: (1-ea^2)^(-3/2). Определена только при |ea|<1."""
    if not abs(ea) < 1.0:
        raise InadmissibleError(f"|ea|={abs(ea):.6g} >= 1: поправка не определена")
    return (1.0 - ea * ea) ** -1.5


def k_unified(ea: float, eg: float = 0.0, psi: float = 0.0) -> float:
    """Единая поправка: дыхание размера (ea) + дыхание циркуляции (eg, сдвиг psi)."""
    return k_pulsation(ea) * (1.0 - eg * ea * math.cos(psi))


def k_quadrature(ea: float, eg: float = 0.0, psi: float = 0.0,
                 n: int = 1 << 16) -> float:
    """Независимая проверка: среднее по фазе (периодическая трапеция)."""
    phi = 2.0 * math.pi * np.arange(n) / n
    return float(np.mean((1.0 + eg * np.cos(phi - psi)) / (1.0 + ea * np.cos(phi)) ** 2))


def gamma_breathing(gammas: Sequence[float], eps_b: float,
                    lags_rad: Sequence[float]) -> Tuple[float, float]:
    """Эффективное (eg, psi) суммарной циркуляции при Gamma_i(t)=G_i(1+eps_b cos(phi-lag_i)).

    Gamma_tot(t) = G_tot [1 + eg cos(phi - psi)];  eg МОЖЕТ быть > 1 (тогда
    Gamma_tot(t) кратковременно меняет знак -- так в пресете TRX-13)."""
    g = np.asarray(gammas, float)
    z = np.sum(g * np.exp(-1j * np.asarray(lags_rad, float)))
    return float(eps_b * abs(z) / g.sum()), float(-np.angle(z))


def t_comp(n: int, c_ch: float, gamma: float = 1.0) -> float:
    """D1 (polyvortex W7): T_comp = 2pi e^(C/pi) 4pi C (1-eps^2)^(3/2) / (Gamma (N-1))."""
    eps = gauge_amplitude(c_ch)
    k_pulsation(eps)                      # бросит InadmissibleError вне области
    return (2.0 * math.pi * math.exp(c_ch / math.pi) * 4.0 * math.pi * c_ch
            * (1.0 - eps * eps) ** 1.5 / (gamma * (n - 1)))


# --------------------------------------------------------------------------
# Поправка Дженсена (P7, M7): неточность снимка смещает производную величину
# --------------------------------------------------------------------------
def jensen_gap(f: Callable[[np.ndarray], float], x0: Sequence[float],
               cov: np.ndarray, rel_step: float = 1e-3) -> float:
    """1/2 Tr(H Sigma), гессиан -- конечными разностями."""
    x0 = np.asarray(x0, float)
    n = len(x0)
    h = rel_step * np.maximum(np.abs(x0), 1e-12)
    hess = np.zeros((n, n))
    f0 = f(x0)
    for i in range(n):
        ei = np.zeros(n); ei[i] = h[i]
        hess[i, i] = (f(x0 + ei) - 2.0 * f0 + f(x0 - ei)) / h[i] ** 2
        for j in range(i + 1, n):
            ej = np.zeros(n); ej[j] = h[j]
            v = (f(x0 + ei + ej) - f(x0 + ei - ej)
                 - f(x0 - ei + ej) + f(x0 - ei - ej)) / (4.0 * h[i] * h[j])
            hess[i, j] = hess[j, i] = v
    return 0.5 * float(np.trace(hess @ np.asarray(cov, float)))


def omega_jensen_rel(sigma_a_rel: float) -> float:
    """Относительное смещение w=G/(2 pi a^2) при шуме стороны (G и a независимы):
    E[w]/w(x0) - 1 = 3 (sigma_a/a)^2 + O(sigma^4)."""
    return 3.0 * sigma_a_rel ** 2


# --------------------------------------------------------------------------
# Спектр предсказуемости (P7, M2/M3) -- k* задаётся ИЗВНЕ
# --------------------------------------------------------------------------
def pi_spectrum(k: np.ndarray, kstar: float) -> np.ndarray:
    k = np.asarray(k, float)
    return 3.0 * k ** (2.0 / 3.0) * (kstar ** (1.0 / 3.0) - k ** (1.0 / 3.0))


def pi_argmax(kstar: float) -> float:
    return 8.0 / 27.0 * kstar


def pi_max(kstar: float) -> float:
    return 4.0 / 9.0 * kstar


# --------------------------------------------------------------------------
# ОБЪЕДИНЕНИЕ (unified_lab, v0.3) -- мост «снимок -> k*» и доля Ф
# [P7, F01]              k* = xi* eps^(1/4) nu^(-3/4), xi* = 0.5945025
# [P7, M2/M3]            Pi(k), argmax, Pi_max
# [МОЁ, provisional]     Ф(k_a) = Pi(k_a)/Pi_max in [0;1] -- доля максимальной
#                        «покупаемой» предсказуемости на СОБСТВЕННОМ масштабе
#                        триады k_a = 2 pi / a. Это замыкает ограничение 7 из
#                        README triad_lab (мост снимок -> k* отсутствовал).
# --------------------------------------------------------------------------
XI_STAR = 0.5945025              # универсальная константа барьера Пао (P7 V45)


def pao_barrier(eps: float, nu: float) -> float:
    """Барьер предсказуемости k* = xi* eps^(1/4) nu^(-3/4) [1/м].
    При nu = nu_воздух это колмогоровская позиция барьера (k* ~ 1/eta)."""
    return XI_STAR * eps ** 0.25 * nu ** (-0.75)


def kolmogorov_scale(eps: float, nu: float) -> float:
    """eta = (nu^3 / eps)^(1/4) [м] -- колмогоровский масштаб диссипации."""
    return (nu ** 3 / eps) ** 0.25


def phi_fraction(k_a: float, kstar: float) -> float:
    """Ф(k_a) = Pi(k_a)/Pi_max in [0;1]: какую долю максимальной предсказуемости
    даёт собственный масштаб триады. Определён при 0 < k_a <= k*."""
    if not 0.0 < k_a <= kstar:
        raise InadmissibleError(f"k_a={k_a:.3g} вне (0; k*={kstar:.3g}]: масштаб триады выше барьера")
    return float(laws_pi_frac(k_a, kstar))


def laws_pi_frac(k_a: float, kstar: float) -> float:
    return (3.0 * k_a ** (2.0 / 3.0) * (kstar ** (1.0 / 3.0) - k_a ** (1.0 / 3.0))) / pi_max(kstar)
