"""Figure helpers (matplotlib, Agg-safe): spectra, enstrophy curves, grids.

Every function returns an unstyled-clean ``Figure`` so callers decide
between interactive display and file output; the module never calls
``plt.show`` and never touches the global pyplot state, which keeps CI
headless runs deterministic.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # deterministic headless backend, set before pyplot import

import matplotlib.pyplot as plt  # noqa: E402  (backend must be set first)
import numpy as np  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402


def energy_spectrum_figure(k: np.ndarray, e_spec: np.ndarray,
                           title: str = "Energy spectrum E(k)") -> Figure:
    """Log-log spectrum plot with the reference -5/3 Kolmogorov slope."""
    fig = plt.figure(figsize=(6.0, 4.0), constrained_layout=True)
    ax = fig.add_subplot(111)
    ax.loglog(k, np.maximum(e_spec, 1e-30), marker=".", lw=0.8, label="E(k)")
    k_ref = np.array([k.min(), k.max()])
    ax.loglog(k_ref, k_ref ** (-5.0 / 3.0), "--", lw=1.0, label="k^-5/3")
    ax.set_xlabel("k")
    ax.set_ylabel("E(k)")
    ax.set_title(title)
    ax.legend(loc="best")
    ax.grid(True, which="both", alpha=0.3)
    return fig


def enstrophy_curve_figure(times: np.ndarray, values: np.ndarray,
                           title: str = "Enstrophy vs time") -> Figure:
    """Linear enstrophy/palinstrophy history curve."""
    fig = plt.figure(figsize=(6.0, 3.5), constrained_layout=True)
    ax = fig.add_subplot(111)
    ax.plot(times, values, lw=1.2)
    ax.set_xlabel("t")
    ax.set_ylabel("Omega")
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    return fig


def rotation_grid_figure(matrix: np.ndarray, title: str = "Rotation matrix") -> Figure:
    """A compact heat-map of a 3x3 rotation matrix with annotated entries."""
    fig = plt.figure(figsize=(4.0, 3.2), constrained_layout=True)
    ax = fig.add_subplot(111)
    ax.imshow(matrix, cmap="coolwarm", vmin=-1.0, vmax=1.0)
    for i in range(3):
        for j in range(3):
            ax.text(j, i, f"{matrix[i, j]:+.3f}", ha="center", va="center", fontsize=8)
    ax.set_xticks(range(3))
    ax.set_yticks(range(3))
    ax.set_title(title)
    return fig
