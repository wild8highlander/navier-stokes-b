# -*- coding: utf-8 -*-
"""triad_lab.ml -- место под ML. Физика = базовая линия, ML учит только ОСТАТОК.

Правила честности (в духе реестра автора):
  * у набора данных обязательно поле provenance ("synthetic" | "real");
    для "synthetic" все метрики печатаются с пометкой SYNTHETIC -- это проверка
    проводки, а не умение;
  * реальных меток (тип циклона, стадия жизни, интенсивность) в архивах НЕТ --
    их нужно добавить (например, треки IBTrACS / каталог циклонов по реанализу);
  * классификатор подключается любой sklearn-совместимой моделью:
    ClassifierSlot(estimator).fit(features, labels).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Sequence

import numpy as np

from . import chain
from .state import Breathing, TriadState

FEATURE_NAMES = ["ln_a", "gamma_tot", "deficit", "ea", "eg", "cos_psi", "sin_psi",
                 "ln_K", "ln_abs_omega_eff", "valid"]


def features(state: TriadState, br: Breathing, sigma_a_rel: float = 0.0) -> np.ndarray:
    r = chain.evaluate(state, br, sigma_a_rel)
    ok = r.status == "OK"
    return np.array([math.log(state.a), state.gamma_tot, state.deficit, br.ea, br.eg,
                     math.cos(br.psi), math.sin(br.psi),
                     math.log(r.K) if ok else 0.0,
                     math.log(abs(r.omega_eff)) if ok and r.omega_eff else 0.0,
                     1.0 if ok else 0.0])


@dataclass
class Dataset:
    X: np.ndarray
    y_true: np.ndarray
    y_phys: np.ndarray
    provenance: str                      # "synthetic" | "real"

    def __post_init__(self):
        if self.provenance not in ("synthetic", "real"):
            raise ValueError("provenance должно быть 'synthetic' или 'real'")

    def tag(self) -> str:
        return "SYNTHETIC (проверка проводки, не умение)" if self.provenance == "synthetic" else "real"


def physics_rotation(state: TriadState, br: Breathing, horizon: float,
                     sigma_a_rel: float = 0.0) -> Optional[float]:
    """Базовая линия: угол поворота триады за горизонт = w_eff * horizon."""
    r = chain.evaluate(state, br, sigma_a_rel)
    return None if r.omega_eff is None else r.omega_eff * horizon


class ResidualRidge:
    """y_true ~ y_phys + w . standardized(X). Только numpy."""

    def __init__(self, alpha: float = 1e-6):
        self.alpha = alpha
        self.w = None

    def fit(self, ds: Dataset) -> "ResidualRidge":
        self.mu = ds.X.mean(0)
        self.sd = ds.X.std(0)
        self.sd[self.sd == 0] = 1.0
        Z = np.column_stack([(ds.X - self.mu) / self.sd, np.ones(len(ds.X))])
        res = ds.y_true - ds.y_phys
        A = Z.T @ Z + self.alpha * np.eye(Z.shape[1])
        self.w = np.linalg.solve(A, Z.T @ res)
        return self

    def predict(self, X: np.ndarray, y_phys: np.ndarray) -> np.ndarray:
        Z = np.column_stack([(X - self.mu) / self.sd, np.ones(len(X))])
        return y_phys + Z @ self.w


def rmse(a, b) -> float:
    return float(np.sqrt(np.mean((np.asarray(a) - np.asarray(b)) ** 2)))


class ClassifierSlot:
    """Обёртка под классификацию типа/стадии. Метки даёт пользователь."""

    def __init__(self, estimator):
        self.est = estimator

    def fit(self, X: np.ndarray, labels: Sequence[str]):
        self.est.fit(X, labels)
        return self

    def predict(self, X: np.ndarray):
        return self.est.predict(X)
