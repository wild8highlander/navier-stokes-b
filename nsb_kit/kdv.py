"""The KdV continuation: a dealiased spectral solver with an exact soliton gate.

The repository's chapter 16 (§16.29) carries the b-correction program into
the Korteweg-de Vries equation ``u_t + 6 u u_x + u_xxx = 0``. This module
provides the engineering-side mirror: a Fourier spectral integrator in x
with an RK4 clock and the classical sech^2 soliton as the built-in exact
solution, so every regression run can assert the residual
``u_t + 6 u u_x + u_xxx = 0`` and the translation identity to tight
tolerances without any external dependency.
"""
from __future__ import annotations

import numpy as np


class KdV:
    """Periodic spectral KdV integrator (nonlinear term dealiased with 2/3)."""

    def __init__(self, n: int, length: float = 40.0) -> None:
        if n < 16:
            raise ValueError("n >= 16 required for a meaningful spectral grid")
        self.n = n
        self.length = length
        self.x = np.arange(n) * length / n
        k1d = 2.0 * np.pi * np.fft.fftfreq(n, d=length / n)
        self.k = k1d
        i = np.fft.fftfreq(n) * n  # integer mode indices (fftfreq already scaled)
        self.dealias = np.abs(i) < n / 3

    def to_hat(self, u: np.ndarray) -> np.ndarray:
        return np.fft.fft(u)

    def to_phys(self, u_hat: np.ndarray) -> np.ndarray:
        return np.fft.ifft(u_hat).real

    def derivative(self, u_hat: np.ndarray, order: int = 1) -> np.ndarray:
        """Spectral derivative of order ``order`` (physical space out)."""
        return np.fft.ifft((1j * self.k) ** order * u_hat).real

    def rhs(self, u_hat: np.ndarray) -> np.ndarray:
        """-6 u u_x - u_xxx in spectral space; the quadratic product is dealiased."""
        u = self.to_phys(u_hat)
        ux = self.to_phys(1j * self.k * u_hat)
        nl_hat = np.fft.fft(-6.0 * u * ux)
        nl_hat = np.where(self.dealias, nl_hat, 0.0)
        return np.asarray(nl_hat - (1j * self.k) ** 3 * u_hat)

    def step_rk4(self, u_hat: np.ndarray, dt: float) -> np.ndarray:
        k1 = self.rhs(u_hat)
        k2 = self.rhs(u_hat + 0.5 * dt * k1)
        k3 = self.rhs(u_hat + 0.5 * dt * k2)
        k4 = self.rhs(u_hat + dt * k3)
        return np.asarray(u_hat + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4))

    def solve(self, u0: np.ndarray, t_end: float, dt: float) -> np.ndarray:
        """Integrate ``u0`` to ``t_end`` with fixed-step RK4."""
        u_hat = self.to_hat(u0)
        t = 0.0
        while t < t_end - 1e-12:
            u_hat = self.step_rk4(u_hat, dt)
            t += dt
        return u_hat


def soliton(x: np.ndarray, t: float, c: float, x0: float = 0.0) -> np.ndarray:
    """The classical KdV soliton u = (c/2) sech^2(sqrt(c)(x - x0 - c t)/2)."""
    if c <= 0.0:
        raise ValueError("soliton speed c must be positive")
    arg = np.sqrt(c) * (x - x0 - c * t) / 2.0
    return np.asarray(0.5 * c / np.cosh(arg) ** 2)


def soliton_residual(x: np.ndarray, c: float) -> float:
    """Max |u_t + 6 u u_x + u_xxx| for the soliton, all derivatives analytic.

    The travelling wave u = (c/2) sech^2(sqrt(c)(x - c t)/2) satisfies the
    KdV identity pointwise; the derivatives below are the exact closed forms

        u'   = -(c sqrt(c)/2)  s t
        u''  =  (c^2/4)        s (2 t^2 - s)
        u''' =  (c^2 sqrt(c)/2) s t (2 s - t^2)      with s = sech^2, t = tanh

    so the residual is a pure arithmetic zero: any nonzero value is a bug,
    not a discretisation artifact (machine-zero gate, < 1e-12).
    """
    if c <= 0.0:
        raise ValueError("soliton speed c must be positive")
    k = np.sqrt(c) / 2.0
    e = np.exp(-np.abs(x) * k)
    s = (2.0 * e / (1.0 + e * e)) ** 2  # sech^2(|x|k), even in x
    t = np.tanh(x * k)
    u = 0.5 * c * s
    ux = -0.5 * c * np.sqrt(c) * s * t
    uxxx = 0.5 * c * c * np.sqrt(c) * s * t * (2.0 * s - t * t)
    return float(np.max(np.abs(-c * ux + 6.0 * u * ux + uxxx)))
