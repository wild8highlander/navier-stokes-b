"""The Smagorinsky-Kolmogorov satellite: master relation and LES closure.

The satellite constant of the repository ties the classical Smagorinsky
coefficient to the Kolmogorov constant through the master relation

    C_s = 1 / (pi * (3 C_K / 2)**(3/4)),     C_K = 3/2  =>  C_s = 0.17326...

This module implements both directions of the relation (for golden
regeneration audits), the eddy viscosity of the Smagorinsky closure, and
the spectral computation of the strain-rate magnitude that feeds it.
"""
from __future__ import annotations

import numpy as np

from nsb_kit.constants import C_KOLMOGOROV_FLOAT, C_S_FLOAT
from nsb_kit.spectral import WaveGrid


def c_s_from_c_k(c_k: float) -> float:
    """Master relation C_s = 1/(pi (3 C_K / 2)**(3/4)) in double precision."""
    if c_k <= 0.0:
        raise ValueError("the Kolmogorov constant must be positive")
    return float(1.0 / (np.pi * (3.0 * c_k / 2.0) ** 0.75))


def c_k_from_c_s(c_s: float) -> float:
    """Inverse master relation C_K = (2/3) (1/(pi C_s))**(4/3)."""
    if c_s <= 0.0:
        raise ValueError("the Smagorinsky constant must be positive")
    return float((2.0 / 3.0) * (1.0 / (np.pi * c_s)) ** (4.0 / 3.0))


def reference_constants() -> tuple[float, float]:
    """The (C_K, C_s) pair used across the repository: (3/2, 0.17326...)."""
    return C_KOLMOGOROV_FLOAT, C_S_FLOAT


def strain_rate_tensor(u: np.ndarray, grid: WaveGrid) -> np.ndarray:
    """S_ij = 0.5 (d_i u_j + d_j u_i) from a (3, n, n, n) physical field."""
    u_hat = grid.to_hat(u)
    s = np.empty((3, 3) + grid.k2.shape, dtype=complex)
    for a in range(3):
        for b in range(3):
            s[a, b] = grid.to_phys(1j * grid.kvec[a] * u_hat[b])
    s = 0.5 * (s + np.transpose(s, axes=(1, 0, 2, 3, 4)))
    return np.real(s)


def strain_magnitude(u: np.ndarray, grid: WaveGrid) -> np.ndarray:
    """|S| = sqrt(2 S_ij S_ij) pointwise."""
    s = strain_rate_tensor(u, grid)
    return np.asarray(np.sqrt(2.0 * np.sum(s * s, axis=(0, 1))))


def smagorinsky_nu(u: np.ndarray, grid: WaveGrid, delta: float,
                   c_s: float = C_S_FLOAT) -> np.ndarray:
    """Eddy viscosity nu_t = (C_s delta)^2 |S| of the Smagorinsky closure."""
    return (c_s * delta) ** 2 * strain_magnitude(u, grid)
