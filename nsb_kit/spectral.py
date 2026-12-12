"""A compact dealiased pseudo-spectral solver for the 3D Navier-Stokes equations.

The solver is the engineering reference implementation of the numerical
layer: Fourier pseudospectral in space, two-stage Heun (RK2) in time, the
2/3 rule for dealiasing and the Leray projection applied in every substep,
so the discrete velocity stays divergence-free to machine precision —
the property the whole b-correction program is built around.

It is deliberately small and deterministic (pure numpy, no external FFT
machinery, no GPU path) so that CI and a laptop produce identical numbers.
"""
from __future__ import annotations

import numpy as np

from nsb_kit.rotation import wavevectors


class WaveGrid:
    """The discrete wave grid: wavenumbers, 2/3 dealiasing mask, norms."""

    def __init__(self, n: int, length: float = 2.0 * np.pi) -> None:
        if n < 8:
            raise ValueError("n >= 8 required for the 2/3 dealiasing rule")
        self.n = n
        self.length = length
        self.kvec = wavevectors(n, length)
        self.k2 = np.sum(self.kvec * self.kvec, axis=0)
        i = np.fft.fftfreq(n) * n  # integer mode indices (fftfreq already scaled)
        mi = np.meshgrid(i, i, i, indexing="ij")
        cutoff = n // 3
        self.dealias = np.max(np.abs(np.stack(mi)), axis=0) < cutoff

    def to_hat(self, field: np.ndarray) -> np.ndarray:
        """Physical -> spectral space along the last three axes."""
        return np.fft.fftn(field, axes=(-3, -2, -1))

    def to_phys(self, field_hat: np.ndarray) -> np.ndarray:
        """Spectral -> physical space along the last three axes."""
        return np.fft.ifftn(field_hat, axes=(-3, -2, -1)).real


def project_solenoidal(field_hat: np.ndarray, grid: WaveGrid) -> np.ndarray:
    """Leray projection of a (3, n, n, n) spectral field onto div-free."""
    kdot = np.sum(grid.kvec * field_hat, axis=0)
    scale = np.divide(1.0, grid.k2, out=np.zeros_like(grid.k2), where=grid.k2 > 0.0)
    return np.asarray(field_hat - grid.kvec * (scale * kdot))


def curl_hat(field_hat: np.ndarray, grid: WaveGrid) -> np.ndarray:
    """Spectral curl: omega_hat = i k x u_hat."""
    kx, ky, kz = grid.kvec
    ux, uy, uz = field_hat
    return np.stack((1j * (ky * uz - kz * uy),
                     1j * (kz * ux - kx * uz),
                     1j * (kx * uy - ky * ux)))


def divergence_rms(field_hat: np.ndarray, grid: WaveGrid) -> float:
    """RMS of the physical divergence — the incompressibility gate (machine zero)."""
    div_hat = np.sum(grid.kvec * field_hat, axis=0)
    div = grid.to_phys(div_hat)
    return float(np.sqrt(np.mean(div**2)))


def taylor_green_hat(grid: WaveGrid) -> np.ndarray:
    """The classic 3D Taylor-Green vortex in spectral space (div-free)."""
    x = np.arange(grid.n) * (grid.length / grid.n)  # collocation coordinates
    x1, x2, x3 = np.meshgrid(x, x, x, indexing="ij")
    u = np.stack((np.sin(x1) * np.cos(x2) * np.cos(x3),
                  -np.cos(x1) * np.sin(x2) * np.cos(x3),
                  np.zeros_like(x1)))
    return project_solenoidal(grid.to_hat(u), grid)


def nonlinear_hat(u_hat: np.ndarray, grid: WaveGrid, dealias: bool = True) -> np.ndarray:
    """The Euler term N = P(-u x omega) in spectral space (dealiased)."""
    omega_hat = curl_hat(u_hat, grid)
    u = grid.to_phys(u_hat)
    omega = grid.to_phys(omega_hat)
    cross = np.stack((u[1] * omega[2] - u[2] * omega[1],
                      u[2] * omega[0] - u[0] * omega[2],
                      u[0] * omega[1] - u[1] * omega[0]))
    nl = project_solenoidal(-grid.to_hat(cross), grid)
    if dealias:
        nl = np.where(grid.dealias, nl, 0.0)
    return nl


def step_heun(u_hat: np.ndarray, grid: WaveGrid, dt: float, nu: float) -> np.ndarray:
    """One explicit two-stage (Heun) time step of the Navier-Stokes system."""
    def rhs(v_hat: np.ndarray) -> np.ndarray:
        nl = nonlinear_hat(v_hat, grid)
        return np.asarray(nl - nu * grid.k2 * v_hat)

    k1 = rhs(u_hat)
    k2 = rhs(u_hat + dt * k1)
    return project_solenoidal(u_hat + 0.5 * dt * (k1 + k2), grid)


def energy_density(u_hat: np.ndarray, grid: WaveGrid) -> float:
    """Kinetic energy density E = 0.5 * mean(|u(x)|^2) over the periodic cell."""
    u = grid.to_phys(u_hat)
    return float(0.5 * np.mean(np.sum(u**2, axis=0)))


def solve(u_hat: np.ndarray, grid: WaveGrid, t_end: float, dt: float,
          nu: float, record_every: int = 1) -> list[tuple[float, float]]:
    """Integrate to ``t_end`` returning (time, energy) snapshots."""
    times: list[tuple[float, float]] = []
    t = 0.0
    step_no = 0
    while t < t_end - 1e-12:
        u_hat = step_heun(u_hat, grid, dt, nu)
        t += dt
        step_no += 1
        if step_no % record_every == 0:
            times.append((t, energy_density(u_hat, grid)))
    return times
