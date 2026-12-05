# -*- coding: utf-8 -*-
"""triad_lab.detect -- «снимок -> триада».

Вход: двумерное поле относительной завихренности zeta (из реанализа/модели:
vorticity_from_uv). Фотография облаков без полей скорости НЕ годится: из неё
не получить ни центров вихрей, ни циркуляций.

Алгоритм (прозрачный, без обучения): сглаживание -> локальные экстремумы |zeta|
-> подавление не-максимумов -> три сильнейших -> субъячеечное уточнение ->
циркуляция как интеграл raw-zeta по диску.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

import numpy as np

from .state import TriadState


@dataclass
class Snapshot:
    zeta: np.ndarray
    dx: float
    dy: Optional[float] = None
    level_hpa: Optional[float] = None

    def __post_init__(self):
        self.zeta = np.asarray(self.zeta, float)
        if self.dy is None:
            self.dy = self.dx


@dataclass
class DetectionResult:
    ok: bool
    state: Optional[TriadState]
    reason: str = ""
    n_candidates: int = 0


def vorticity_from_uv(u: np.ndarray, v: np.ndarray, dx: float, dy: float) -> np.ndarray:
    """zeta = dv/dx - du/dy (оси: [iy, ix])."""
    return np.gradient(v, dx, axis=1) - np.gradient(u, dy, axis=0)


def gaussian_smooth(f: np.ndarray, sigma_cells: float) -> np.ndarray:
    if sigma_cells <= 0:
        return f.copy()
    # v0.3: паддинг не может превышать размерность (reflect-режим numpy);
    # для широких ядер (band-pass эмпирики, sigma=8 при сетке 23x43) радиус
    # ограничивается половиной меньшей размерности -- честно и безопасно
    # для всех вызовов (у синтетики 160x160 прежнее поведение сохраняется).
    r_cap = max(1, min(f.shape) // 2 - 1)
    r = min(max(1, int(np.ceil(3 * sigma_cells))), r_cap)
    x = np.arange(-r, r + 1)
    w = np.exp(-0.5 * (x / sigma_cells) ** 2)
    w /= w.sum()
    out = f
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (r, r)
        p = np.pad(out, pad, mode="reflect")
        acc = np.zeros_like(out)
        n = out.shape[axis]
        for k, wk in enumerate(w):
            sl = [slice(None), slice(None)]
            sl[axis] = slice(k, k + n)
            acc += wk * p[tuple(sl)]
        out = acc
    return out


def _local_maxima(a: np.ndarray) -> np.ndarray:
    p = np.pad(a, 1, mode="constant", constant_values=-np.inf)
    c = p[1:-1, 1:-1]
    m = np.ones_like(a, dtype=bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx:
                m &= c >= p[1 + dy:1 + dy + a.shape[0], 1 + dx:1 + dx + a.shape[1]]
    return m


def _subcell(f: np.ndarray, iy: int, ix: int):
    def par(fm, f0, fp):
        d = fm - 2 * f0 + fp
        return 0.0 if d == 0 else float(np.clip(0.5 * (fm - fp) / d, -0.5, 0.5))
    oy = par(f[iy - 1, ix], f[iy, ix], f[iy + 1, ix]) if 0 < iy < f.shape[0] - 1 else 0.0
    ox = par(f[iy, ix - 1], f[iy, ix], f[iy, ix + 1]) if 0 < ix < f.shape[1] - 1 else 0.0
    return iy + oy, ix + ox


def detect_triad(snap: Snapshot, sigma_cells: float = 2.0, rel_thresh: float = 0.2,
                 min_sep_cells: float = 6.0, r_int_frac: float = 0.45) -> DetectionResult:
    zs = gaussian_smooth(snap.zeta, sigma_cells)
    mag = np.abs(zs)
    if mag.max() <= 0:
        return DetectionResult(False, None, "нулевое поле")
    cand = np.argwhere(_local_maxima(mag) & (mag >= rel_thresh * mag.max()))
    cand = sorted(map(tuple, cand), key=lambda c: -mag[c])
    keep: List[tuple] = []
    for c in cand:
        if all(np.hypot(c[0] - k[0], c[1] - k[1]) >= min_sep_cells for k in keep):
            keep.append(c)
    if len(keep) < 3:
        return DetectionResult(False, None, f"найдено {len(keep)} экстремумов, нужно 3", len(keep))
    top = keep[:3]
    cells = np.array([_subcell(mag, iy, ix) for iy, ix in top])      # (iy, ix)
    xy = np.column_stack([cells[:, 1] * snap.dx, cells[:, 0] * snap.dy])
    sep = min(np.hypot(*(xy[i] - xy[j])) for i in range(3) for j in range(i + 1, 3))
    r_int = r_int_frac * sep
    yy, xx = np.mgrid[0:snap.zeta.shape[0], 0:snap.zeta.shape[1]]
    X, Y = xx * snap.dx, yy * snap.dy
    gam = np.array([snap.zeta[(X - x) ** 2 + (Y - y) ** 2 <= r_int ** 2].sum()
                    * snap.dx * snap.dy for x, y in xy])
    st = TriadState(xy, gam, snap.level_hpa,
                    meta={"r_int": float(r_int), "n_candidates": len(keep)})
    if st.is_degenerate:
        return DetectionResult(False, st, "вырожденная (почти коллинеарная) триада", len(keep))
    return DetectionResult(True, st, "", len(keep))


def synthetic_snapshot(xy, gamma, shape=(160, 160), dx=1.0, blob=3.0,
                       level_hpa=None) -> Snapshot:
    """Гауссовы вихревые пятна: zeta = G/(pi s^2) exp(-r^2/s^2) (интеграл = G).
    СИНТЕТИКА для проверки конвейера, не физика."""
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    X, Y = xx * dx, yy * dx
    z = np.zeros(shape)
    for (x, y), g in zip(np.asarray(xy, float), np.asarray(gamma, float)):
        s = blob * dx
        z += g / (np.pi * s * s) * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (s * s))
    return Snapshot(z, dx, dx, level_hpa)
