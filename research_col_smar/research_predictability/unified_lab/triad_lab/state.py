# -*- coding: utf-8 -*-
"""triad_lab.state -- единый объект состояния: триада вихрей (+ дыхание)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional

import numpy as np

from . import laws


@dataclass
class TriadState:
    """Три точечных вихря: центры xy (3,2), циркуляции gamma (3,).

    Единицы произвольные, но согласованные (в TRX-13: длина a, циркуляция G1).
    level_hpa -- уровень, если триада часть вертикальной стопки."""
    xy: np.ndarray
    gamma: np.ndarray
    level_hpa: Optional[float] = None
    meta: Dict = field(default_factory=dict)

    def __post_init__(self):
        self.xy = np.asarray(self.xy, float).reshape(3, 2)
        self.gamma = np.asarray(self.gamma, float).reshape(3)

    @property
    def sides(self) -> np.ndarray:
        p = self.xy
        return np.array([np.hypot(*(p[1] - p[2])), np.hypot(*(p[2] - p[0])),
                         np.hypot(*(p[0] - p[1]))])

    @property
    def a(self) -> float:
        return float(self.sides.mean())

    @property
    def deficit(self) -> float:
        """Отклонение от равносторонности: (max-min)/mean."""
        s = self.sides
        return float((s.max() - s.min()) / s.mean())

    @property
    def gamma_tot(self) -> float:
        return float(self.gamma.sum())

    @property
    def centroid(self) -> np.ndarray:
        return self.xy.mean(axis=0)

    @property
    def area(self) -> float:
        p = self.xy
        return 0.5 * abs((p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1])
                         - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1]))

    @property
    def is_degenerate(self) -> bool:
        """Почти коллинеарная или схлопнутая триада (площадь << a^2)."""
        return self.a <= 0 or self.area < 0.05 * self.a ** 2

    @property
    def sign_pattern(self) -> str:
        npos = int((self.gamma > 0).sum())
        return {3: "+++", 2: "++-", 1: "+--", 0: "---"}[npos]

    @property
    def omega_lagrange(self) -> float:
        return laws.lagrange_omega(self.gamma_tot, self.a)


@dataclass(frozen=True)
class Breathing:
    """Параметры качки (пульсации) за цикл.

    ea  -- амплитуда дыхания размера a(t)=a0(1+ea cos phi)
    eg  -- амплитуда дыхания суммарной циркуляции
    psi -- сдвиг фазы циркуляции относительно размера
    source -- откуда взято: "declared" | "gauge" | "measured" | "none"
    ОДИН СНИМОК НЕ ДАЁТ НИ ea, НИ eg: это свойства цикла, а не мгновения."""
    ea: float = 0.0
    eg: float = 0.0
    psi: float = 0.0
    source: str = "none"

    @property
    def valid(self) -> bool:
        return abs(self.ea) < 1.0


def breathing_from_gauge(big_r: float, ell: float, eg: float = 0.0,
                         psi: float = 0.0) -> Breathing:
    """Гипотеза G: ea = eps(C), C=(R/ell)^2, где ell -- ОБЪЯВЛЕННАЯ единица длины
    калибровочного закона. Не проверена на наблюдениях."""
    c = (big_r / ell) ** 2
    return Breathing(ea=laws.gauge_amplitude(c), eg=eg, psi=psi, source="gauge")


def fit_breathing(t: np.ndarray, a: np.ndarray, gamma_tot: np.ndarray,
                  period: float) -> Breathing:
    """«measured»: качка из временного ряда снимков (>=4 точек на цикл, период известен).
    МНК по [1, cos, sin]; psi = theta_g - theta_a."""
    t = np.asarray(t, float)
    om = 2.0 * np.pi / period
    A = np.column_stack([np.ones_like(t), np.cos(om * t), np.sin(om * t)])

    def amp_phase(y):
        m, c, s = np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]
        return m, float(np.hypot(c, s) / m), float(np.arctan2(s, c))

    _, ea, th_a = amp_phase(a)
    _, eg, th_g = amp_phase(gamma_tot)
    psi = (th_g - th_a + np.pi) % (2 * np.pi) - np.pi
    return Breathing(ea=ea, eg=eg, psi=psi, source="measured")
