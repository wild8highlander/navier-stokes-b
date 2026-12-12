"""Smagorinsky-Kolmogorov satellite: master relation and LES closure."""
from __future__ import annotations

import numpy as np
import pytest

from nsb_kit.constants import C_S_FLOAT
from nsb_kit.smagorinsky import (
    c_k_from_c_s,
    c_s_from_c_k,
    reference_constants,
    smagorinsky_nu,
    strain_magnitude,
    strain_rate_tensor,
)
from nsb_kit.spectral import WaveGrid, taylor_green_hat


def test_master_relation_reference_pair() -> None:
    c_k, c_s = reference_constants()
    assert c_k == 1.5
    assert abs(c_s - 0.1732659558297058) < 1e-15


def test_master_relation_forward() -> None:
    assert abs(c_s_from_c_k(1.5) - C_S_FLOAT) < 1e-16
    assert abs(c_s_from_c_k(1.5) - 0.17326595582970580175685956672739) < 1e-25


def test_master_relation_roundtrip() -> None:
    for c_k in (1.0, 1.2, 1.5, 1.8, 2.0):
        assert abs(c_k_from_c_s(c_s_from_c_k(c_k)) - c_k) < 1e-12


def test_master_relation_monotone() -> None:
    values = [c_s_from_c_k(1.0 + 0.1 * i) for i in range(10)]
    assert all(a > b for a, b in zip(values, values[1:]))


def test_master_relation_rejects_nonpositive() -> None:
    with pytest.raises(ValueError, match="positive"):
        c_s_from_c_k(0.0)
    with pytest.raises(ValueError, match="positive"):
        c_k_from_c_s(-1.0)


def _periodic_strain_field(grid: WaveGrid, amplitude: float) -> np.ndarray:
    """u = (A sin x, 0, 0): smooth and periodic, S_xx = A cos x, all else zero."""
    x = np.arange(grid.n) * (grid.length / grid.n)
    x1, _, _ = np.meshgrid(x, x, x, indexing="ij")
    return np.asarray(np.stack((amplitude * np.sin(x1),
                                np.zeros_like(x1), np.zeros_like(x1))))


def test_strain_of_smooth_periodic_field() -> None:
    grid = WaveGrid(16)
    amplitude = 2.0
    x = np.arange(grid.n) * (grid.length / grid.n)
    expected = np.sqrt(2.0) * amplitude * np.abs(np.cos(x))  # varies along axis 0
    s_mag = strain_magnitude(_periodic_strain_field(grid, amplitude), grid)
    assert np.max(np.abs(s_mag - expected[:, None, None])) < 1e-10


def test_smagorinsky_nu_formula() -> None:
    grid = WaveGrid(16)
    delta, c_s = 0.3, C_S_FLOAT
    amplitude = 1.5
    nu = smagorinsky_nu(_periodic_strain_field(grid, amplitude), grid, delta, c_s)
    x = np.arange(grid.n) * (grid.length / grid.n)
    expected = (c_s * delta) ** 2 * np.sqrt(2.0) * amplitude * np.abs(np.cos(x))
    assert np.max(np.abs(nu - expected[:, None, None])) < 1e-14


def test_smagorinsky_nu_scales_with_delta_squared() -> None:
    grid = WaveGrid(16)
    u = taylor_green_hat(grid)
    u_phys = grid.to_phys(u)
    nu1 = smagorinsky_nu(u_phys, grid, 0.2)
    nu2 = smagorinsky_nu(u_phys, grid, 0.4)
    assert np.allclose(nu2, 4.0 * nu1, rtol=1e-12)


def test_strain_rate_tensor_symmetry() -> None:
    grid = WaveGrid(16)
    s = strain_rate_tensor(grid.to_phys(taylor_green_hat(grid)), grid)
    assert s.shape == (3, 3, grid.n, grid.n, grid.n)
    assert np.max(np.abs(s - np.transpose(s, axes=(1, 0, 2, 3, 4)))) < 1e-12
