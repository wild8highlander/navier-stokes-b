# -*- coding: utf-8 -*-
"""triad_lab.chain -- цепочка законов: состояние -> w0 -> K (качка) -> J (снимок) -> w_eff.

  w0     = Gamma_tot / (2 pi a^2)                     [TRX-13, E3]
  K      = (1-ea^2)^(-3/2) (1 - eg ea cos psi)        [лемма D + моё расширение]
  J      = 3 (sigma_a/a)^2                            [P7 M7, 2-й порядок]
  w_eff  = w0 * K * (1 + J)

Два допущения, которые нельзя скрывать:
 (1) снимок содержит a(t_снимка), а закон -- про a0 (среднее за цикл). Если фаза
     цикла неизвестна, честный ответ -- ИНТЕРВАЛ (omega_eff_range), а не число;
 (2) ea, eg, psi из одного снимка не извлекаются (см. state.Breathing).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from . import laws
from .state import Breathing, TriadState


@dataclass
class ChainResult:
    status: str                    # "OK" | "INADMISSIBLE" | "NO_BREATHING"
    omega0: float
    K: Optional[float]
    J: float
    omega_eff: Optional[float]
    reason: str = ""
    breathing_source: str = "none"


def evaluate(state: TriadState, br: Breathing, sigma_a_rel: float = 0.0) -> ChainResult:
    w0 = state.omega_lagrange
    J = laws.omega_jensen_rel(sigma_a_rel)
    if br.source == "none":
        return ChainResult("NO_BREATHING", w0, None, J, None,
                           "качка не задана: нужен временной ряд, gauge-гипотеза или декларация",
                           br.source)
    if not br.valid:
        return ChainResult("INADMISSIBLE", w0, None, J, None,
                           f"|ea|={abs(br.ea):.4g} >= 1: радиус проходит через ноль, поправка не определена",
                           br.source)
    K = laws.k_unified(br.ea, br.eg, br.psi)
    return ChainResult("OK", w0, K, J, w0 * K * (1.0 + J), "", br.source)


def omega_eff_range(state: TriadState, br: Breathing, n_phase: int = 3600,
                    guard: float = 0.05) -> Tuple[float, float, bool]:
    """Диапазон w_eff, если фаза цикла в момент снимка НЕИЗВЕСТНА.

    a_снимка = a0 (1 + ea cos phi), G_снимка = G0 (1 + eg cos(phi - psi)) ->
    w_eff(phi) = G_s (1+ea cos phi)^2 / (2 pi a_s^2 (1+eg cos(phi-psi))) * K.
    Возвращает (min, max, ill_conditioned); ill_conditioned=True, если знаменатель
    подходит к нулю (при eg>=1 снимок мог попасть на Gamma_tot ~ 0)."""
    if not br.valid:
        raise laws.InadmissibleError("ea вне допустимой области")
    phi = 2 * np.pi * np.arange(n_phase) / n_phase
    den = 1.0 + br.eg * np.cos(phi - br.psi)
    ill = bool(np.min(np.abs(den)) < guard)
    ok = np.abs(den) >= guard
    K = laws.k_unified(br.ea, br.eg, br.psi)
    w = (state.gamma_tot * (1 + br.ea * np.cos(phi)) ** 2
         / (2 * np.pi * state.a ** 2 * den))[ok] * K
    return float(w.min()), float(w.max()), ill


def regime_label(state: TriadState, br: Breathing, deficit_tol: float = 0.15) -> str:
    """Правило, а не обучение: служит каркасом признаков и базовой линией для ML."""
    if state.is_degenerate:
        return "degenerate"
    shape = "equilateral" if state.deficit <= deficit_tol else "deformed"
    if br.source == "none":
        adm = "breathing-unknown"
    else:
        adm = "pulsation-admissible" if br.valid else "pulsation-inadmissible"
    return f"{state.sign_pattern}/{shape}/{adm}"
