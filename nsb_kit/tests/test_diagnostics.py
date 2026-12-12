"""Diagnostics: analytic field checks, BKM integral, Parseval spectra."""
from __future__ import annotations

import numpy as np
import pytest

from nsb_kit.diagnostics import (
    bkm_integral,
    energy_spectrum,
    enstrophy,
    kolmogorov_slope,
    palinstrophy,
    vorticity_linf,
)
from nsb_kit.spectral import WaveGrid, curl_hat, energy_density, taylor_green_hat


def _planar_vortex_hat(grid: WaveGrid, amplitude: float = 1.0) -> np.ndarray:
    """u = A (sin x cos y, -cos x sin y, 0) — div-free, z-uniform, analytic.

    Analytic facts used by the tests below (exact on the collocation grid):
        omega_z        = 2 A sin x sin y
        enstrophy      = A^2 / 2
        energy density = A^2 / 4
        max |omega|    = 2 A
    """
    x = np.arange(grid.n) * (grid.length / grid.n)
    x1, x2, _ = np.meshgrid(x, x, x, indexing="ij")
    u = np.stack((amplitude * np.sin(x1) * np.cos(x2),
                  -amplitude * np.cos(x1) * np.sin(x2),
                  np.zeros_like(x1)))
    return grid.to_hat(u)


def test_enstrophy_single_mode_analytic() -> None:
    grid = WaveGrid(16)
    u_hat = _planar_vortex_hat(grid, amplitude=1.0)
    assert abs(enstrophy(u_hat, grid) - 0.5) < 1e-10


def test_energy_density_analytic() -> None:
    grid = WaveGrid(16)
    u_hat = _planar_vortex_hat(grid, amplitude=1.0)
    assert abs(energy_density(u_hat, grid) - 0.25) < 1e-10


def test_enstrophy_scales_quadratically() -> None:
    grid = WaveGrid(16)
    o1 = enstrophy(_planar_vortex_hat(grid, 1.0), grid)
    o3 = enstrophy(_planar_vortex_hat(grid, 3.0), grid)
    assert abs(o3 - 9.0 * o1) < 1e-10


def test_vorticity_linf_analytic() -> None:
    grid = WaveGrid(16)
    u_hat = _planar_vortex_hat(grid, amplitude=1.0)
    # sin(pi/2) = 1 exactly at grid index n/4, so max |omega| = 2A exactly
    assert abs(vorticity_linf(u_hat, grid) - 2.0) < 1e-10


def test_curl_matches_analytic_vorticity() -> None:
    grid = WaveGrid(16)
    u_hat = _planar_vortex_hat(grid, amplitude=1.0)
    omega = grid.to_phys(curl_hat(u_hat, grid))
    x = np.arange(grid.n) * (grid.length / grid.n)
    x1, x2, _ = np.meshgrid(x, x, x, indexing="ij")
    assert np.max(np.abs(omega[2] - 2.0 * np.sin(x1) * np.sin(x2))) < 1e-12


def test_bkm_integral_trapezoid() -> None:
    # trapezoid is exact for linear integrands
    times = np.linspace(0.0, 1.0, 11)
    assert abs(bkm_integral(times, 2.0 * times) - 1.0) < 1e-12
    # quadratic integrand: O(h^2) trapezoid error, h = 1/10
    assert abs(bkm_integral(times, times**2) - 1.0 / 3.0) < 2.5e-3
    # ...and the error vanishes as the grid is refined (h^2 convergence)
    fine = np.linspace(0.0, 1.0, 2001)
    assert abs(bkm_integral(fine, fine**2) - 1.0 / 3.0) < 2.5e-7


def test_bkm_integral_rejects_degenerate_input() -> None:
    with pytest.raises(ValueError, match="non-degenerate"):
        bkm_integral(np.array([0.0]), np.array([1.0]))
    with pytest.raises(ValueError):
        bkm_integral(np.array([0.0, 1.0]), np.array([1.0]))


def test_palinstrophy_positive_and_energy_consistent() -> None:
    grid = WaveGrid(16)
    u_hat = taylor_green_hat(grid)
    assert palinstrophy(u_hat, grid) > 0.0
    assert enstrophy(u_hat, grid) > 0.0
    assert energy_density(u_hat, grid) > 0.0


def test_palinstrophy_scales_with_wavenumber_squared() -> None:
    """For a field whose modes all sit at k^2 = 2: palinstrophy = 2 * enstrophy."""
    grid = WaveGrid(16)
    u_hat = _planar_vortex_hat(grid, amplitude=1.0)
    # the planar vortex omega_z = 2 sin x sin y lives on modes (±1, ±1, 0),
    # i.e. every occupied mode carries k^2 = 2
    p = palinstrophy(u_hat, grid)
    o = enstrophy(u_hat, grid)
    assert abs(p - 2.0 * o) < 1e-10


def test_energy_spectrum_parseval_consistent() -> None:
    grid = WaveGrid(16)
    u_hat = taylor_green_hat(grid)
    k, e_spec = energy_spectrum(u_hat, grid)
    total = float(np.sum(e_spec))
    assert abs(total - energy_density(u_hat, grid)) < 1e-10
    assert k.shape == e_spec.shape
    assert np.all(np.diff(k) > 0)


def test_spectrum_peak_at_low_modes_for_tg() -> None:
    grid = WaveGrid(16)
    u_hat = taylor_green_hat(grid)
    k, e_spec = energy_spectrum(u_hat, grid)
    assert k[int(np.argmax(e_spec))] < 3.0  # energy concentrated at low k


def test_kolmogorov_slope_recovers_synthetic_cascade() -> None:
    k = np.logspace(0.5, 3.0, 40)
    e_spec = k ** (-5.0 / 3.0)
    slope = kolmogorov_slope(k, e_spec, k1=4.0, k2=100.0)
    assert abs(slope + 5.0 / 3.0) < 1e-3


def test_kolmogorov_slope_rejects_empty_range() -> None:
    k = np.array([1.0, 2.0])
    e_spec = np.array([1.0, 1.0])
    with pytest.raises(ValueError, match="too few"):
        kolmogorov_slope(k, e_spec, k1=10.0, k2=20.0)
