"""The spectral solver: divergence-free, energy-consistent, deterministic."""
from __future__ import annotations

import numpy as np
import pytest

from nsb_kit.spectral import (
    WaveGrid,
    curl_hat,
    divergence_rms,
    energy_density,
    nonlinear_hat,
    project_solenoidal,
    solve,
    step_heun,
    taylor_green_hat,
)


def test_wave_grid_rejects_tiny_grids() -> None:
    with pytest.raises(ValueError, match="n >= 8"):
        WaveGrid(4)


def test_taylor_green_energy_is_analytic() -> None:
    grid = WaveGrid(16)
    u_hat = taylor_green_hat(grid)
    # mean(sin^2 x cos^2 y cos^2 z) = 1/8 per component; two active components
    assert abs(energy_density(u_hat, grid) - 0.125) < 1e-10


def test_taylor_green_is_divergence_free() -> None:
    grid = WaveGrid(16)
    assert divergence_rms(taylor_green_hat(grid), grid) < 1e-13


def test_projection_drives_divergence_to_machine_zero() -> None:
    grid = WaveGrid(16)
    rng = np.random.default_rng(1)
    field = rng.standard_normal((3,) + grid.k2.shape)
    field_hat = grid.to_hat(field)
    assert divergence_rms(field_hat, grid) > 1.0  # sanity: noise diverges
    assert divergence_rms(project_solenoidal(field_hat, grid), grid) < 1e-13


def test_energy_conserved_without_viscosity() -> None:
    grid = WaveGrid(16)
    u_hat = taylor_green_hat(grid)
    e0 = energy_density(u_hat, grid)
    for _ in range(10):
        u_hat = step_heun(u_hat, grid, dt=1e-3, nu=0.0)
    assert abs(energy_density(u_hat, grid) - e0) < 1e-10


def test_energy_decays_with_viscosity() -> None:
    grid = WaveGrid(16)
    u_hat = taylor_green_hat(grid)
    e0 = energy_density(u_hat, grid)
    history = solve(u_hat, grid, t_end=0.05, dt=1e-3, nu=0.05, record_every=5)
    assert history, "solve returned no snapshots"
    assert history[-1][1] < e0
    assert all(t2 >= t1 for (t1, _), (t2, _) in zip(history, history[1:]))


def test_divergence_stays_machine_zero_through_steps() -> None:
    grid = WaveGrid(24)
    u_hat = taylor_green_hat(grid)
    for _ in range(6):
        u_hat = step_heun(u_hat, grid, dt=5e-4, nu=0.01)
    assert divergence_rms(u_hat, grid) < 1e-13


def test_curl_hat_matches_spectral_definition() -> None:
    grid = WaveGrid(16)
    u_hat = taylor_green_hat(grid)
    omega_hat = curl_hat(u_hat, grid)
    # div omega == 0 for any curl
    assert divergence_rms(omega_hat, grid) < 1e-13
    # omega reproduces the analytic TG vorticity:
    #   omega_x = -cos x sin y sin z,  omega_y = -sin x cos y sin z,
    #   omega_z =  2 sin x sin y cos z
    x = np.arange(grid.n) * (grid.length / grid.n)
    x1, x2, x3 = np.meshgrid(x, x, x, indexing="ij")
    omega = grid.to_phys(omega_hat)
    assert np.max(np.abs(omega[0] - (-np.cos(x1) * np.sin(x2) * np.sin(x3)))) < 1e-12
    assert np.max(np.abs(omega[1] - (-np.sin(x1) * np.cos(x2) * np.sin(x3)))) < 1e-12
    assert np.max(np.abs(omega[2] - 2.0 * np.sin(x1) * np.sin(x2) * np.cos(x3))) < 1e-12


def test_nonlinear_term_is_dealiased_and_divergence_free() -> None:
    grid = WaveGrid(24)
    u_hat = taylor_green_hat(grid)
    nl_hat = nonlinear_hat(u_hat, grid)
    assert np.array_equal(nl_hat, np.where(grid.dealias, nl_hat, 0.0))
    assert divergence_rms(nl_hat, grid) < 1e-12


def test_determinism_same_seed_same_trajectory() -> None:
    grid = WaveGrid(16)
    a = taylor_green_hat(grid)
    b = taylor_green_hat(grid)
    for _ in range(3):
        a = step_heun(a, grid, 1e-3, 0.01)
        b = step_heun(b, grid, 1e-3, 0.01)
    assert np.array_equal(a, b)
