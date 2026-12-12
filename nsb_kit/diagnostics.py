"""Vorticity diagnostics: enstrophy, palinstrophy, BKM blow-up integral, spectra.

All diagnostics take a spectral velocity field (3, n, n, n) plus the
:class:`nsb_kit.spectral.WaveGrid` that produced it, and return physical,
cell-averaged quantities consistent with :func:`nsb_kit.spectral.energy_density`:

* energy        E      = 0.5 * mean(|u|^2)
* enstrophy     Omega  = 0.5 * mean(|omega|^2)
* palinstrophy  P      = 0.5 * mean(|grad omega|^2)
* vorticity L-inf norm  max |omega|          (the BKM integrand)
"""
from __future__ import annotations

import numpy as np

from nsb_kit.spectral import WaveGrid, curl_hat


def enstrophy(u_hat: np.ndarray, grid: WaveGrid) -> float:
    """Enstrophy Omega = 0.5 * mean(|curl u|^2)."""
    omega = grid.to_phys(curl_hat(u_hat, grid))
    return float(0.5 * np.mean(np.sum(omega**2, axis=0)))


def palinstrophy(u_hat: np.ndarray, grid: WaveGrid) -> float:
    """Palinstrophy P = 0.5 * mean(|grad omega|^2), spectral gradients."""
    omega_hat = curl_hat(u_hat, grid)
    grad_sq = np.zeros(grid.k2.shape)
    for comp in omega_hat:
        grad_sq += np.sum(np.abs(grid.kvec * comp) ** 2, axis=0)
    # Parseval: mean over grid of |grad omega|^2 = (1/n^6) * sum_k |ik omega_k|^2
    return float(0.5 * np.sum(grad_sq) / grid.n**6)


def vorticity_linf(u_hat: np.ndarray, grid: WaveGrid) -> float:
    """The BKM integrand: the pointwise maximum of |omega|."""
    omega = grid.to_phys(curl_hat(u_hat, grid))
    return float(np.sqrt(np.max(np.sum(omega**2, axis=0))))


def bkm_integral(times: np.ndarray, omega_linf: np.ndarray) -> float:
    """The Beale-Kato-Majda integral int omega_Linf dt (trapezoid rule).

    Blow-up in the 3D Euler / Navier-Stokes sense is characterised by this
    integral diverging; the repository's b-protocol drives it down, and this
    routine is the numerical side of that criterion.
    """
    times = np.asarray(times, dtype=float)
    omega_linf = np.asarray(omega_linf, dtype=float)
    if times.size != omega_linf.size or times.size < 2:
        raise ValueError("bkm_integral needs matching non-degenerate time series")
    return float(np.trapezoid(omega_linf, times))


def energy_spectrum(u_hat: np.ndarray, grid: WaveGrid) -> tuple[np.ndarray, np.ndarray]:
    """Shell-summed energy spectrum E(k) with sum(E) = total energy density.

    ``E(k)`` accumulates 0.5 * |u_k|^2 over every wavevector shell; the
    Parseval-consistent normalisation makes sum(E) equal the physical energy
    density (within quadrature error), which the test suite asserts.
    """
    u_sq = np.sum(np.abs(u_hat) ** 2, axis=0) / grid.n**6  # per-mode energy*2
    kmag = np.sqrt(grid.k2)
    kmax = float(np.max(kmag))
    nbins = max(2, int(np.ceil(kmax)))
    bins = np.linspace(0.0, kmax + 1e-9, nbins + 1)
    e_spec, _ = np.histogram(kmag, bins=bins, weights=0.5 * u_sq)
    centers = 0.5 * (bins[:-1] + bins[1:])
    return centers, e_spec


def kolmogorov_slope(k: np.ndarray, e_spec: np.ndarray,
                      k1: float, k2: float) -> float:
    """Least-squares log-log slope of E(k) over [k1, k2] (inertial-range fit).

    For a Kolmogorov cascade the slope approaches -5/3; the b-program uses
    the same diagnostic to compare corrected and uncorrected spectra.
    """
    mask = (k >= k1) & (k <= k2) & (e_spec > 0.0)
    if int(np.count_nonzero(mask)) < 2:
        raise ValueError("inertial range contains too few occupied shells")
    lk = np.log(k[mask])
    le = np.log(e_spec[mask])
    slope = float(np.polyfit(lk, le, 1)[0])
    return slope
