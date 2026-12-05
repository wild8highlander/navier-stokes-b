# -*- coding: utf-8 -*-
"""triad_lab.stack -- стопка триад по уровням высоты («плавно вверх»).

ДОПУЩЕНИЕ (не подтверждено автором): «восходящие вверх треугольники» = триады
на нескольких уровнях давления. Параметры между уровнями интерполируются линейно
по ln p. Вертикальная связь -- ТОЛЬКО то, что выводится из цепочки:
  * кручение (twist)  tau = d w_eff / d ln p  -- разность скоростей вращения
    соседних уровней (наклон столба растёт с этой скоростью);
  * наклон (tilt)     смещение центроидов соседних уровней.
Статус: PROVISIONAL, не зарегистрировано.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass
from typing import List

import numpy as np

from . import chain, laws
from .state import Breathing, TriadState


@dataclass
class Level:
    state: TriadState
    breathing: Breathing


def _match(ref: TriadState, st: TriadState) -> TriadState:
    """Переставляет вихри st под ref: минимум суммарного смещения при совпадении знаков."""
    best, best_cost = None, math.inf
    for perm in itertools.permutations(range(3)):
        if np.any(np.sign(st.gamma[list(perm)]) != np.sign(ref.gamma)):
            continue
        cost = float(np.sum((st.xy[list(perm)] - ref.xy) ** 2))
        if cost < best_cost:
            best, best_cost = perm, cost
    if best is None:
        raise ValueError("не удалось сопоставить вихри между уровнями: разные знаки циркуляций")
    p = list(best)
    return TriadState(st.xy[p], st.gamma[p], st.level_hpa, st.meta)


class VerticalStack:
    def __init__(self, levels: List[Level]):
        if len(levels) < 2:
            raise ValueError("стопка требует >= 2 уровней")
        lv = sorted(levels, key=lambda L: -L.state.level_hpa)       # низ -> верх
        ref = lv[0].state
        self.levels = [lv[0]] + [Level(_match(ref, L.state), L.breathing) for L in lv[1:]]
        self.p = np.array([L.state.level_hpa for L in self.levels])
        self.lnp = np.log(self.p)

    # -- интерполяция по ln p ------------------------------------------------
    def at(self, p_hpa: float) -> Level:
        x = math.log(p_hpa)
        order = np.argsort(self.lnp)
        xs = self.lnp[order]
        def lerp(arrs):
            a = np.asarray(arrs)[order]
            flat = a.reshape(len(xs), -1)
            out = np.array([np.interp(x, xs, flat[:, j]) for j in range(flat.shape[1])])
            return out.reshape(a.shape[1:])
        xy = lerp([L.state.xy for L in self.levels])
        g = lerp([L.state.gamma for L in self.levels])
        b = [L.breathing for L in self.levels]
        br = Breathing(float(lerp([[q.ea] for q in b])[0]), float(lerp([[q.eg] for q in b])[0]),
                       float(lerp([[q.psi] for q in b])[0]),
                       b[0].source if len({q.source for q in b}) == 1 else "mixed")
        return Level(TriadState(xy, g, p_hpa), br)

    def fine(self, n: int = 64) -> List[Level]:
        ps = np.exp(np.linspace(self.lnp.max(), self.lnp.min(), n))
        return [self.at(float(p)) for p in ps]

    # -- цепочка по уровням ----------------------------------------------------
    def chain(self, sigma_a_rel: float = 0.0):
        return [chain.evaluate(L.state, L.breathing, sigma_a_rel) for L in self.levels]

    def twist_and_tilt(self, sigma_a_rel: float = 0.0):
        rows = []
        res = self.chain(sigma_a_rel)
        for i in range(len(self.levels) - 1):
            a, b = self.levels[i], self.levels[i + 1]
            ra, rb = res[i], res[i + 1]
            dln = self.lnp[i + 1] - self.lnp[i]                    # < 0 вверх
            tau = None
            if ra.omega_eff is not None and rb.omega_eff is not None:
                tau = (rb.omega_eff - ra.omega_eff) / dln
            tilt = b.state.centroid - a.state.centroid
            rows.append({"from_hpa": float(self.p[i]), "to_hpa": float(self.p[i + 1]),
                         "twist_dw_dlnp": tau, "tilt_xy": tilt.tolist(),
                         "tilt_len": float(np.hypot(*tilt))})
        return rows

    def smoothness(self, n: int = 64) -> dict:
        """max |Delta ln K| и max |Delta ln w_eff| на мелкой сетке уровней."""
        lv = self.fine(n)
        lnK, lnW = [], []
        for L in lv:
            r = chain.evaluate(L.state, L.breathing)
            if r.status != "OK":
                return {"ok": False, "reason": f"{r.status} на p={L.state.level_hpa:.0f} гПа"}
            lnK.append(math.log(r.K)); lnW.append(math.log(abs(r.omega_eff)))
        return {"ok": True, "max_dlnK": float(np.max(np.abs(np.diff(lnK)))),
                "max_dlnW": float(np.max(np.abs(np.diff(lnW)))), "n": n}

    def k_slope_max(self, n: int = 128) -> float:
        """max |d ln K / d ln p| на сетке из n уровней.

        Метрика «плавности» L19: в отличие от max|Delta ln K| (который
        механически падает при сгущении сетки и потому не различает плавный
        профиль и ramp от скачка), наклон по ln p -- разрешение-инвариантная
        величина: у настоящего скачка она велика на любом разрешении.
        Требует допустимости на всех уровнях (иначе ValueError)."""
        lv = self.fine(n)
        lnK, lnp = [], []
        for L in lv:
            r = chain.evaluate(L.state, L.breathing)
            if r.status != "OK" or r.K is None or r.K <= 0:
                raise ValueError(f"K не определён на p={L.state.level_hpa:.0f} гПа ({r.status})")
            lnK.append(math.log(r.K))
            lnp.append(math.log(float(L.state.level_hpa)))
        slopes = [abs(b - a) / abs(pb - pa)
                  for a, b, pa, pb in zip(lnK, lnK[1:], lnp, lnp[1:])]
        return float(max(slopes))
