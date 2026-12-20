# pygyre.initfields — the archived initial conditions, exact ports of
# dns_solver.js `initDipole` (asymmetry_ratio = 1.22, cyclone–anticyclone
# dipole on an f-plane) and `initTaylorGreen`.
#
# Both normalise exactly as the archive:
#   dipole: fftn → dealias → Leray → rescale so that E = 0.50
#   taylor_green: fftn → dealias → Leray (no rescaling)

from __future__ import annotations

import math

import numpy as np

from .spectral import TWO_PI


def init_dipole(grid):
    """Cyclone (ζ>0) — anticyclone (ζ<0) dipole with 1.22 asymmetry."""
    N = grid.N
    xp = grid.xp
    asymmetry_ratio = 1.22
    dx0 = TWO_PI / N
    rc, ra = 0.72, 0.88
    gamma_c = 1.65 * asymmetry_ratio
    gamma_a = 1.65

    i_idx = xp.arange(N)
    x = i_idx[:, None, None] * dx0
    y = i_idx[None, :, None] * dx0
    z = i_idx[None, None, :] * dx0

    tilt_x = 0.22 * xp.sin(z)
    tilt_y = 0.16 * xp.cos(z)
    vert_env = 0.78 + 0.22 * xp.cos(z - 0.6)

    def wrap(d):
        return xp.mod(d + math.pi, TWO_PI) - math.pi

    # cyclone core (ζ>0), Northern-Hemisphere
    xc = 2.15 + tilt_x
    yc = 3.14 + tilt_y
    dxc = wrap(x - xc)
    dyc = wrap(y - yc)
    r2c = dxc * dxc + dyc * dyc
    psi_c = -gamma_c * xp.exp(-r2c / (2.0 * rc * rc))

    # anticyclone core (ζ<0)
    xa = 4.15 - 0.7 * tilt_x
    ya = 3.14 - 0.5 * tilt_y
    dxa = wrap(x - xa)
    dya = wrap(y - ya)
    r2a = dxa * dxa + dya * dya
    psi_a = gamma_a * xp.exp(-r2a / (2.0 * ra * ra))

    u = ((dyc / (rc * rc)) * psi_c + (dya / (ra * ra)) * psi_a) * vert_env
    v = (-(dxc / (rc * rc)) * psi_c - (dxa / (ra * ra)) * psi_a) * vert_env
    w = 0.42 * (xp.exp(-r2c / (2.0 * 0.85 * 0.85)) - 0.78 * xp.exp(-r2a / (2.0 * 1.05 * 1.05))) * xp.sin(z)
    u = u + 0.14 * xp.sin(2.0 * y) * xp.cos(z)
    v = v + 0.14 * xp.sin(2.0 * x) * xp.sin(z)
    w = w + 0.10 * xp.cos(2.0 * x) * xp.sin(2.0 * y)

    u_hat = xp.stack([u, v, w]).astype(grid.cdtype)
    u_hat = grid.fftn3(u_hat)
    grid.dealias_inplace(u_hat)
    grid.project_solenoidal(u_hat)

    # rescale so that E = 0.50 exactly (energy of the projected real field)
    u_r = grid.ifftn3(u_hat)
    e0 = 0.5 * float(xp.sum(u_r * u_r)) / grid.N3  # archived formula: 0.5·Σ|u|²/N³
    scale = math.sqrt(0.50 / e0)
    u_hat *= scale
    return u_hat


def init_taylor_green(grid):
    """Taylor–Green vortex u = (sinX cosY cosZ, −cosX sinY cosZ, 0)."""
    N = grid.N
    xp = grid.xp
    dx = TWO_PI / N
    i_idx = xp.arange(N)
    x = i_idx[:, None, None] * dx
    y = i_idx[None, :, None] * dx
    z = i_idx[None, None, :] * dx
    u = xp.sin(x) * xp.cos(y) * xp.cos(z)
    v = -xp.cos(x) * xp.sin(y) * xp.cos(z)
    w = xp.zeros_like(u)
    u_hat = xp.stack([u, v, w]).astype(grid.cdtype)
    u_hat = grid.fftn3(u_hat)
    grid.dealias_inplace(u_hat)
    grid.project_solenoidal(u_hat)
    return u_hat
