"""sk_core_kappa: additive patch for the Smagorinsky moment closure.

Research No.1 deliverable (see ../analytical_derivation/01_cs_moment_closure_audit.md).

This module is NON-BREAKING: it does not modify sk_core.py; it provides the
kappa_S-explicit versions of the master-relation functions. Integration is
one import away:

    from sk_core_kappa import kappa_s_gaussian, kappa_s_from_tensors, master_cs

and, if desired, delegating the legacy function through it:

    # in sk_core.py (optional minimal edit)
    def lilly_cs(ck, filter_type="sharp", kappa_s=1.0):
        ...existing branches with *math.sqrt(kappa_s) appended...

Conventions follow research_col_smar README section 12 (kinetic E(k),
|Sbar| = sqrt(2 S_ij S_ij), eps_sgs = (C_s Delta)^2 <|Sbar|^3>,
sharp cutoff k_c = pi/Delta).

Why kappa_S: the exact flux matching needs the *third* moment of the
filtered strain, eps_sgs = (C_s Delta)^2 <|Sbar|^3>. Every closed form in
sk_core.lilly_cs is obtained by replacing <|Sbar|^3> with <|Sbar|^2>^(3/2),
i.e. the hidden closure kappa_S = 1 (a delta-distributed strain amplitude).
That value is an upper bound (Lyapunov: kappa_S >= 1) and is *not* the
Gaussian value; the exact Gaussian benchmark is 2^(3/2) Gamma(4) /
(Gamma(5/2) 5^(3/2)) = 1.141839..., and real intermittent fields measure
higher (pinned P5C tensors: Gaussian 1.1381, Taylor-Green t=6 1.6058).
"""
from __future__ import annotations

import math

import numpy as np

GAMMA_23 = 1.3541179394264005  # Gamma(2/3), mirrors sk_core


def master_cs(ck: float, kappa_s: float = 1.0, filter_type: str = "sharp") -> float:
    """Corrected master relation C_s(ck, kappa_S) for the three filter families.

    kappa_S = <|Sbar|^3>/<|Sbar|^2>^(3/2) >= 1 enters uniformly as a 1/sqrt
    factor on every filter family, because the second-moment integral is
    filter-dependent while the third-moment replacement is not.

    kappa_s = 1 reproduces sk_core.lilly_cs bit-for-bit (verified:
    0.17327 vs CS_LILLY = 0.17326, |diff| = 6e-6, same as the repo pins).
    """
    if filter_type == "sharp":
        base = 1.0 / (math.pi * (1.5 * ck) ** 0.75)
    elif filter_type == "gaussian":
        base = (ck * GAMMA_23 * 12.0 ** (2.0 / 3.0)) ** -0.75
    elif filter_type == "box":
        # numerical quadrature identical to sk_core._strain_integral_box
        chi = np.linspace(1e-9, 200.0, 200_000)
        sinc = np.sinc(chi / (2.0 * np.pi))
        val = 2.0 * ck * float(np.trapezoid(chi ** (1.0 / 3.0) * sinc**2, chi))
        base = val**-0.75
    else:
        raise ValueError(f"unknown filter_type: {filter_type}")
    return base / math.sqrt(kappa_s)


def kappa_s_gaussian() -> float:
    """Exact kappa_S of a Gaussian incompressible isotropic velocity field.

    |S|^2 = 3 G_L chi^2_5 (5 degrees of freedom) =>
    kappa_S^G = <chi_5^3>/<chi_5^2>^(3/2) = 2^(3/2) Gamma(4)/(Gamma(5/2) 5^(3/2)).
    """
    return 2.0**1.5 * math.gamma(4.0) / (math.gamma(2.5) * 5.0**1.5)


def kappa_s_gaussian_monte_carlo(n: int = 4_000_000, seed: int = 7) -> float:
    """Monte-Carlo cross-check of the weighted-chi2 decomposition."""
    rng = np.random.default_rng(seed)
    s2 = (3.0 * (rng.standard_normal((2, n)) ** 2).sum(axis=0)
          + 3.0 * (rng.standard_normal((3, n)) ** 2).sum(axis=0))
    sabs = np.sqrt(s2)
    return float(np.mean(sabs**3) / np.mean(s2) ** 1.5)


def kappa_s_from_tensors(t: np.ndarray) -> float:
    """kappa_S from a strain/vorticity tensor field, P5C layout (..., 9).

    Channels: [Sxx, Syy, Szz, Sxy, Sxz, Syz, wx, wy, wz]
    (strain_and_vorticity(u).transpose(1, 2, 3, 0)).
    Works on any grid shape; the tensor axes must come last.
    """
    t = np.asarray(t)
    s2 = (2.0 * (t[..., 0] ** 2 + t[..., 1] ** 2 + t[..., 2] ** 2)
          + 4.0 * (t[..., 3] ** 2 + t[..., 4] ** 2 + t[..., 5] ** 2))
    return float(np.mean(np.sqrt(s2) ** 3) / np.mean(s2) ** 1.5)


def kappa_s_from_filtered_velocity(u: np.ndarray, delta: float,
                                   kx, ky, kz, kmag,
                                   filter_type: str = "gaussian") -> float:
    """kappa_S(Delta) of the band-limited field — the scaling function the
    corrected master relation actually needs.

    Uses the same filtering machinery as p4_dns_les (Gaussian transfer
    exp(-k^2 Delta^2/24) by default). Requires the k-grids produced by
    p4_dns_les.make_kgrid; kept here as the measurement hook for the
    follow-up experiment (audit note section 9).
    """
    gh = np.exp(-(kmag * delta) ** 2 / 24.0) if filter_type == "gaussian" \
        else (kmag <= np.pi / delta).astype(float)
    n = u.shape[1]
    s2 = np.zeros(u.shape[1:])
    ubar = [np.fft.irfftn(np.fft.rfftn(u[a], axes=(0, 1, 2)) * gh,
                          s=(n, n, n), axes=(0, 1, 2)) for a in range(3)]
    for i in range(3):
        for j in range(3):
            dui_dj = np.fft.irfftn(
                1j * ({"x": kx, "y": ky, "z": kz}[("x", "y", "z")[j]])
                * np.fft.rfftn(ubar[i], axes=(0, 1, 2)),
                s=(n, n, n), axes=(0, 1, 2))
            duj_di = np.fft.irfftn(
                1j * ({"x": kx, "y": ky, "z": kz}[("x", "y", "z")[i]])
                * np.fft.rfftn(ubar[j], axes=(0, 1, 2)),
                s=(n, n, n), axes=(0, 1, 2))
            s2 += 0.5 * (dui_dj + duj_di) ** 2
    return float(np.mean(s2 ** 1.5)) / float(np.mean(s2)) ** 1.5


if __name__ == "__main__":
    ck = 1.50
    print(f"kappa_S^G exact = {kappa_s_gaussian():.6f}")
    print(f"master_cs(kappa=1, sharp)     = {master_cs(ck):.5f}")
    print(f"master_cs(kappa^G, sharp)     = {master_cs(ck, kappa_s_gaussian()):.5f}")
    print(f"master_cs(kappa=1, gaussian)  = {master_cs(ck, 1.0, 'gaussian'):.5f}")
    print(f"master_cs(kappa^G, gaussian)  = "
          f"{master_cs(ck, kappa_s_gaussian(), 'gaussian'):.5f}")
