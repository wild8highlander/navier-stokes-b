# -*- coding: utf-8 -*-
"""triad_lab.kirchhoff -- динамический якорь: RK4 для трёх точечных вихрей
с зависящими от времени циркуляциями Gamma_i(t) (уравнения E1 из TRX-13)."""
from __future__ import annotations

from typing import Callable, Tuple

import numpy as np


def rhs(z: np.ndarray, gam: np.ndarray) -> np.ndarray:
    """dz_k/dt = (i/2pi) sum_{j!=k} Gamma_j (z_k - z_j)/|z_k - z_j|^2."""
    d = z[:, None] - z[None, :]
    np.fill_diagonal(d, 1.0)
    w = gam[None, :] * d / (np.abs(d) ** 2)
    np.fill_diagonal(w, 0.0)
    return 1j / (2.0 * np.pi) * w.sum(axis=1)


def integrate(z0: np.ndarray, gam_fun: Callable[[float], np.ndarray],
              t_end: float, dt: float) -> Tuple[np.ndarray, np.ndarray]:
    n = int(round(t_end / dt))
    z = np.asarray(z0, complex).copy()
    Z = np.empty((n + 1, 3), complex)
    Z[0] = z
    t = 0.0
    for i in range(n):
        k1 = rhs(z, gam_fun(t))
        k2 = rhs(z + 0.5 * dt * k1, gam_fun(t + 0.5 * dt))
        k3 = rhs(z + 0.5 * dt * k2, gam_fun(t + 0.5 * dt))
        k4 = rhs(z + dt * k3, gam_fun(t + dt))
        z = z + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        t += dt
        Z[i + 1] = z
    return np.arange(n + 1) * dt, Z


def equilateral(a: float = 1.0, phase: float = 0.0) -> np.ndarray:
    R = a / np.sqrt(3.0)
    return R * np.exp(1j * (phase + 2.0 * np.pi * np.arange(3) / 3.0))


def orientation_angle(Z: np.ndarray) -> np.ndarray:
    """Развёрнутый угол стороны z2-z1: не требует центра завихренности
    (он особый при Gamma_tot(t)=0)."""
    return np.unwrap(np.angle(Z[:, 1] - Z[:, 0]))


def side_deviation(Z: np.ndarray) -> float:
    s = np.stack([np.abs(Z[:, 1] - Z[:, 2]), np.abs(Z[:, 2] - Z[:, 0]),
                  np.abs(Z[:, 0] - Z[:, 1])])
    return float((s.max(axis=0) - s.min(axis=0)).max() / s.mean())
