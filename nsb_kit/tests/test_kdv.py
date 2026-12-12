"""KdV: exact soliton gate, spectral propagation, translation identity."""
from __future__ import annotations

import numpy as np
import pytest

from nsb_kit.kdv import KdV, soliton, soliton_residual


def test_soliton_residual_machine_zero() -> None:
    x = np.linspace(-5.0, 5.0, 201)
    for c in (0.5, 1.0, 2.0):
        assert soliton_residual(x, c) < 1e-12, c


def test_soliton_rejects_nonpositive_speed() -> None:
    x = np.array([0.0, 1.0])
    with pytest.raises(ValueError, match="positive"):
        soliton(x, 0.0, 0.0)
    with pytest.raises(ValueError, match="positive"):
        soliton_residual(x, -1.0)


def test_soliton_shape_and_amplitude() -> None:
    x = np.linspace(-10.0, 10.0, 2001)
    c = 4.0
    u = soliton(x, t=0.0, c=c)
    assert abs(float(np.max(u)) - c / 2.0) < 1e-12
    # the peak sits at x0 and decays to (essentially) zero by |x-x0| = 8
    peak = float(x[int(np.argmax(u))])
    assert abs(peak) < 1e-12
    assert float(np.max(np.abs(u[np.abs(x) > 8.0]))) < 1e-5


def test_translation_identity() -> None:
    """u(x, t) == u0(x - c t): the soliton travels without change of form."""
    x = np.linspace(-10.0, 10.0, 2001)
    c, t = 2.0, 0.7
    u0 = soliton(x, 0.0, c)
    ut = soliton(x, t, c)
    shifted = soliton(x - c * t, 0.0, c)
    assert np.max(np.abs(ut - shifted)) < 1e-14
    assert np.max(np.abs(u0 - ut)) > 1e-3  # sanity: the profile did move


def test_kdv_rejects_tiny_grids() -> None:
    with pytest.raises(ValueError, match="n >= 16"):
        KdV(8)


def test_spectral_derivative_matches_analytic() -> None:
    eq = KdV(64, length=2.0 * np.pi)
    x = eq.x
    u = np.sin(3.0 * x)
    u_hat = eq.to_hat(u)
    assert np.max(np.abs(eq.derivative(u_hat, 1) - 3.0 * np.cos(3.0 * x))) < 1e-10
    assert np.max(np.abs(eq.derivative(u_hat, 3) + 27.0 * np.cos(3.0 * x))) < 1e-8


def test_soliton_propagation_spectral() -> None:
    """One amplitude unit of travel over t = 1.5 must match the exact wave.

    Setup matters as much as the solver here: the soliton sits at x0 = L/2
    of a wide (L = 50) domain so that its sech^2 tail at the periodic
    boundary (~7e-11) is far below round-off — a boundary-hugging soliton
    leaves a jump discontinuity whose aliased spectrum ruins u_xxx.
    """
    eq = KdV(256, length=50.0)
    c = 1.0
    x0 = eq.length / 2.0
    u0 = soliton(eq.x, 0.0, c, x0=x0)
    # dt below the dispersive CFL bound: dt * k_max^3 < 2.8 (RK4, imaginary axis)
    u_final = eq.to_phys(eq.solve(u0, t_end=1.5, dt=3e-4))
    u_exact = soliton(eq.x, 1.5, c, x0=x0)
    err = float(np.max(np.abs(u_final - u_exact)))
    assert err < 1e-6, err


def test_energy_conservation_invariant_form() -> None:
    """The integral of u (mass) is conserved by the periodic KdV flow."""
    eq = KdV(128, length=50.0)
    c = 1.5
    u0 = soliton(eq.x, 0.0, c, x0=eq.length / 2.0)
    dx = eq.length / eq.n
    m0 = float(np.sum(u0) * dx)
    u1 = eq.to_phys(eq.solve(u0, t_end=0.5, dt=1e-3))
    m1 = float(np.sum(u1) * dx)
    assert abs(m1 - m0) < 1e-10
