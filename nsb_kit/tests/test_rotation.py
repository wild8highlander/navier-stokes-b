"""Rotation algebra: Rodrigues, the b-rotation, Leray neutrality/commutation."""
from __future__ import annotations

import numpy as np
import pytest

from nsb_kit.rotation import (
    b_rotation_matrix,
    energy_neutrality_residual,
    project_solenoidal,
    projection_decomposition_residual,
    rodrigues_matrix,
    rotate_field,
    wavevectors,
)
from nsb_kit.spectral import WaveGrid, taylor_green_hat


def test_rodrigues_orthogonality_and_determinant() -> None:
    for theta in (0.0, 0.3, np.pi / 2, np.pi, 3.576501314283721):
        r = rodrigues_matrix(theta, (0.3, -0.5, np.sqrt(1.0 - 0.3**2 - 0.5**2)))
        assert np.allclose(r @ r.T, np.eye(3), atol=1e-14)
        assert abs(np.linalg.det(r) - 1.0) < 1e-14


def test_rodrigues_trace_and_axis_fixed() -> None:
    axis = np.array([1.0, 2.0, -0.5])
    r = rodrigues_matrix(0.7, tuple(axis))
    assert abs(np.trace(r) - (1.0 + 2.0 * np.cos(0.7))) < 1e-14
    unit = axis / np.linalg.norm(axis)
    assert np.allclose(r @ unit, unit, atol=1e-13)  # the axis maps to itself


def test_rodrigues_rejects_zero_axis() -> None:
    with pytest.raises(ValueError, match="non-zero"):
        rodrigues_matrix(0.1, (0.0, 0.0, 0.0))


def test_b_rotation_angle_matches_constant() -> None:
    from nsb_kit.constants import THETA_B_RAD_FLOAT
    r = b_rotation_matrix()
    assert abs(np.arccos((np.trace(r) - 1.0) / 2.0) - THETA_B_RAD_FLOAT) < 1e-14


def test_b_rotation_is_special_orthogonal() -> None:
    r = b_rotation_matrix(axis=(0.3, -0.5, np.sqrt(0.66)))
    assert np.allclose(r.T @ r, np.eye(3), atol=1e-14)
    assert abs(np.linalg.det(r) - 1.0) < 1e-14


def test_rotate_field_vector_and_grid() -> None:
    r = b_rotation_matrix()
    rng = np.random.default_rng(7)
    v = rng.standard_normal(3)
    assert abs(np.linalg.norm(rotate_field(v, r)) - np.linalg.norm(v)) < 1e-14
    grid = rng.standard_normal((3, 4, 5, 6))
    rotated = rotate_field(grid, r)
    assert rotated.shape == grid.shape
    assert abs(np.linalg.norm(rotated) - np.linalg.norm(grid)) < 1e-10


def test_energy_neutrality_residual_machine_zero() -> None:
    rng = np.random.default_rng(11)
    field = rng.standard_normal((3, 12, 12, 12))
    residual = energy_neutrality_residual(field, b_rotation_matrix())
    assert residual < 1e-9


def test_projection_decomposition_residual_machine_zero() -> None:
    """The Leray split is Parseval-exact: solenoidal + gradient = total energy."""
    grid_n = 16
    kvec = wavevectors(grid_n)
    rng = np.random.default_rng(3)
    field_hat = rng.standard_normal((3, grid_n, grid_n, grid_n))
    residual = projection_decomposition_residual(field_hat, kvec)
    assert residual < 1e-9


def test_rotated_field_projected_is_divergence_free() -> None:
    """The b-protocol P(R u) leaves the incompressible manifold by construction."""
    from nsb_kit.spectral import divergence_rms as spec_div
    grid = WaveGrid(16)
    kvec = wavevectors(16)
    u_hat = taylor_green_hat(grid)  # div-free
    rotated = rotate_field(u_hat, b_rotation_matrix())
    back_on_manifold = project_solenoidal(rotated, kvec)
    assert spec_div(back_on_manifold, grid) < 1e-13


def test_rotation_preserves_energy_of_div_free_field() -> None:
    """E(R u) = E(u) on a spectral field (orthogonality, machine zero)."""
    from nsb_kit.spectral import energy_density
    grid = WaveGrid(16)
    u_hat = taylor_green_hat(grid)
    rotated = rotate_field(u_hat, b_rotation_matrix())
    assert abs(energy_density(rotated, grid) - energy_density(u_hat, grid)) < 1e-12


def test_project_solenoidal_zero_mode_and_idempotence() -> None:
    n = 16
    kvec = wavevectors(n)
    rng = np.random.default_rng(5)
    field_hat = rng.standard_normal((3, n, n, n))
    projected = project_solenoidal(field_hat, kvec)
    # the k=0 mode must pass through unchanged
    assert np.array_equal(projected[:, 0, 0, 0], field_hat[:, 0, 0, 0])
    # P is idempotent: P P u = P u
    twice = project_solenoidal(projected, kvec)
    assert np.max(np.abs(twice - projected)) < 1e-12


def test_wavevectors_match_numpy_fftfreq() -> None:
    n = 16
    kvec = wavevectors(n, length=2.0 * np.pi)
    k1d = 2.0 * np.pi * np.fft.fftfreq(n, d=2.0 * np.pi / n)
    assert np.allclose(kvec[0][:, 0, 0], k1d)
    assert kvec.shape == (3, n, n, n)
