#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ════════════════════════════════════════════════════════════════════════════
#  P6 · PREDICTABILITY THEORY MODULE · engines ROST / MERA / ANTIGRAD
#  KASKAD-LAB extension · navier-stokes-b / research_col_smar
#  version 1.0.0-pred · tasks T26..T29 · gates V27..V42
# ════════════════════════════════════════════════════════════════════════════
"""Predictability theory for the b-cascade laboratory.

This module turns the laboratory's ensemble-forecast practice (engine PROGNOZ)
into an explicit, self-verifying theory of predictability, in three layers:

  ROST    — error dynamics.  Eddy-turnover rates gamma(k) = (k^3 E(k))^(1/2)
            from the laboratory's exact spectra (K41 and the Pao family),
            the Leith-Kraichnan predictability horizon
            t_h(k0) = int_{k0}^{k*} dk/gamma(k)  truncated at the viscous
            barrier gamma(k*) = nu*k*^2, atmospheric-scale tables, and a
            twin-DNS experiment (Taylor-Green, pseudo-spectral, 2/3
            dealiased, RK2-Heun with the exact viscous exponential) that
            MEASURES the finite-time Lyapunov rate and verifies the barrier
            structure against the sandbox protocol T26 anchors.

  MERA    — statistical ensemble theory.  Input sigmas DERIVED from sounding
            instrument errors through the CAPE Jacobian (linear propagation
            cross-checked against Monte Carlo), binomial confidence intervals
            (Wilson) for ensemble probabilities, the exact Murphy
            decomposition B = REL - RES + UNC, reliability diagrams, ROC/AUC,
            CRPS (empirical form verified against the definition integral),
            Talagrand rank histograms and spread-skill ratios that
            DISCRIMINATE calibrated from under-dispersive ensembles on a
            synthetic, seed-reproducible verification archive.

  ANTIGRAD — decision theory for anti-hail installations.  Cost-loss rule
            "fire iff p >= p* = C/(e*L)", value-of-forecast curves, the radar
            trigger criterion at the -6 C level (Marshall-Palmer + ISA
            levels), the seeding-dose model via beneficial competition
            (collector share kappa), the loss-reduction law
            e_loss = 1 - (1 - kappa)^4 derived from the GRAD chain
            (KE ~ D^4 because v_t ~ D^(1/2)), and a seed-reproducible
            seasonal Monte-Carlo that reports the expected seasonal savings
            of a skilled forecast.

Every numeric constant is either derived here (the derivation printed in the
`chain` lists, in the spirit of the master laboratory) or anchored to the
sandbox twin-DNS measurements recorded in Rost.DNS_ANCHORS (protocol T26:
N=32, nu=0.01, dt=0.005, T=2.0, seeds 1e-7/1e-4).  Conventions that are NOT
measurements are declared as such in the docstrings and in the gate registry.

Core is stdlib-only; NumPy accelerates the DNS gate and is detected at runtime.
Run:  python3 p6_predictability.py --self-test
      python3 p6_predictability.py --task all | fast | report
"""

import math
import random
import sys
from typing import Any, Dict, List, Optional, Tuple

try:
    import numpy as _np
except Exception:                                    # pragma: no cover
    _np = None


# ════════════════════════════════════════════════════════════════════════════
# §1  B-CASCADE CONSTANTS AND SPECTRA (mirrors VOLNA of master_col_smar.py)
# ════════════════════════════════════════════════════════════════════════════

class Bcascade:
    """The exact algebra and spectra of the laboratory.

    Seed identity:  b*(4*pi + 2*sqrt(3)) - 1 = 0,  b ~= 0.062381.
    Pao spectrum (b = 1):
        E(k) = C_K eps^(2/3) k^(-5/3) exp(-beta (k eta)^2),
        beta = (C_K Gamma(2/3))^(3/2) ~= 2.8948,
    the shape with the exact dissipation normalization
        2 nu int_0^inf k^2 E(k) dk = eps            (monograph eq. 5.5).
    Hyperdissipative family (generalized Pao, laboratory table 12.3):
        E_b(k) = C_K eps^(2/3) k^(-5/3) exp(-beta_b (k eta_b)^(2b)),
    with eta_b = s_b * eta fixed by the same dissipation-exactness requirement
    (gate V29 numerically verifies the integral for every b used here).
    """

    B_EXACT = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
    C_K = 1.5
    NU_AIR = 1.5e-5                      # m^2/s, kinematic viscosity of air

    REF_BETA = 2.8948                    # (C_K Gamma(2/3))^(3/2), b = 1
    REF_BETA_H = {1.0: 2.8948, 1.25: 1.7350, 1.5: 1.2508, 2.0: 0.8189}

    @staticmethod
    def beta_pao(C_K: float = 1.5) -> float:
        """beta = (C_K * Gamma(2/3))^(3/2) — exact dissipation normalization."""
        return (C_K * math.gamma(2.0 / 3.0)) ** 1.5

    @staticmethod
    def eta(nu: float, eps: float) -> float:
        """Kolmogorov scale eta = (nu^3/eps)^(1/4), m."""
        return (nu ** 3 / max(eps, 1e-300)) ** 0.25

    @staticmethod
    def k41(k: float, eps: float, C_K: float = 1.5) -> float:
        """E(k) = C_K eps^(2/3) k^(-5/3)."""
        return C_K * eps ** (2.0 / 3.0) * k ** (-5.0 / 3.0)

    @staticmethod
    def pao(k: float, eps: float, C_K: float = 1.5, nu: float = 1.0) -> float:
        """E(k) = C_K eps^(2/3) k^(-5/3) exp(-beta (k eta)^2)."""
        beta = Bcascade.beta_pao(C_K)
        eta = Bcascade.eta(nu, eps)
        xk = k * eta
        return C_K * eps ** (2.0 / 3.0) * k ** (-5.0 / 3.0) * math.exp(-beta * xk * xk)

    @staticmethod
    def s_hyper(b: float) -> float:
        """eta_b = s_b * eta from dissipation-exactness of the b-family.

        2 nu int k^2 E_b dk = eps requires (derivation in the theory doc,
        eq. (2.9), via u = beta_b x^(2b))
            s_b = [ C_K Gamma(2/(3b)) / (b * beta_b^(2/(3b))) ]^(3/4).
        For b = 1 with beta_1 = (C_K Gamma(2/3))^(3/2) this returns s = 1
        exactly, since beta_1^(2/3) = C_K Gamma(2/3).
        """
        C_K = Bcascade.C_K
        beta_b = Bcascade.beta_b(b)
        return (C_K * math.gamma(2.0 / (3.0 * b)) /
                (b * beta_b ** (2.0 / (3.0 * b)))) ** 0.75

    @staticmethod
    def beta_b(b: float) -> float:
        """Shape parameter beta_b of the hyperdissipative family.

        Tabulated in the monograph (table 12.3) for b in {1, 1.25, 1.5, 2};
        intermediate b interpolated in log-log (declared convention).
        """
        tab = Bcascade.REF_BETA_H
        key = round(b, 4)
        if key in tab:
            return tab[key]
        xs = sorted(tab)
        lo = max([x for x in xs if x <= b], default=xs[0])
        hi = min([x for x in xs if x >= b], default=xs[-1])
        if lo == hi:
            return tab[lo]
        w = (math.log(b) - math.log(lo)) / (math.log(hi) - math.log(lo))
        return math.exp(math.log(tab[lo]) * (1.0 - w) + math.log(tab[hi]) * w)

    @staticmethod
    def e_hyper(k: float, eps: float, nu: float, b: float = 1.0,
                C_K: float = 1.5) -> float:
        """Dissipation-exact hyperdissipative spectrum E_b(k)."""
        beta_b = Bcascade.beta_b(b)
        s = Bcascade.s_hyper(b)
        eta_b = s * Bcascade.eta(nu, eps)
        xk = k * eta_b
        return C_K * eps ** (2.0 / 3.0) * k ** (-5.0 / 3.0) * \
            math.exp(-beta_b * xk ** (2.0 * b))

    @staticmethod
    def dissipation_residual(eps: float, nu: float, b: float = 1.0,
                             n: int = 20001) -> float:
        """Relative residual of 2 nu int k^2 E_b dk = eps (Simpson, x=u^3)."""
        C_K = Bcascade.C_K
        beta_b = Bcascade.beta_b(b)
        s = Bcascade.s_hyper(b)
        eta_b = s * Bcascade.eta(nu, eps)

        # integral: 2 nu C_K eps^(2/3) int_0^inf k^(1/3) e^{-beta_b (k eta_b)^(2b)} dk
        # substitution k = u^(3/2)?  standard: let x = k*eta_b, dk = eta_b dx:
        # eps_num = 2 nu C_K eps^(2/3) eta_b^(-4/3) * int_0^inf x^(1/3) e^{-beta_b x^(2b)} dx
        def f(x: float) -> float:
            return x ** (1.0 / 3.0) * math.exp(-beta_b * x ** (2.0 * b)) \
                if x > 0 else 0.0
        # integrate over x in [0, XMAX] with the singular-substitution x = u^3
        XMAX = 3.0
        a, bb = 0.0, XMAX ** (1.0 / 3.0)
        h = (bb - a) / (n - 1)

        def g(u: float) -> float:
            x = u ** 3
            return f(x) * 3.0 * u * u

        acc = g(a) + g(bb)
        for i in range(1, n - 1):
            acc += (4 if i % 2 else 2) * g(a + i * h)
        integral = acc * h / 3.0
        eps_num = 2.0 * nu * C_K * eps ** (2.0 / 3.0) * eta_b ** (-4.0 / 3.0) * integral
        return abs(eps_num / eps - 1.0)


# ════════════════════════════════════════════════════════════════════════════
# §2  ENGINE ROST — error growth, viscous barrier, horizons, twin DNS
# ════════════════════════════════════════════════════════════════════════════

class Rost:
    """Error dynamics of predictability (Kraichnan 1970; Leith 1971).

    Model.  Error energy at shell k grows at the eddy-turnover rate
        gamma(k) = (k^3 E(k))^(1/2)                          (2.1)
    and is damped by molecular (+ subgrid) diffusion at rate nu_eff k^2.
    The net rate  lambda_net(k) = gamma(k) - nu_eff k^2  changes sign at the
    viscous barrier k*:  errors seeded above k* decay, below k* they grow and
    the contamination front propagates toward k = 0 with speed
        dk/dt = -gamma(k).                                   (2.2)
    The predictability horizon of scale k0 is the front travel time
        t_h(k0) = int_{k0}^{k*} dk / gamma(k).               (2.3)
    For K41, gamma(k) = sqrt(C_K) eps^(1/3) k^(2/3) and (2.3) has the closed
    form
        t_h(k0) = 3/sqrt(C_K) * eps^(-1/3) * (k*^(1/3) - k0^(1/3)),  (2.4)
    with the exact barrier  k* = (sqrt(C_K)/nu)^(3/4) * eps^(1/4).
    """

    # ---- sandbox twin-DNS anchors (protocol T26: N=32, nu=0.01, dt=0.005,
    #      T=2.0, divergence-free random seeds, relative amplitude 1e-7 and
    #      1e-4, band k in [2,3]; measured 2026-12-04, see docs/theory) -----
    DNS_ANCHORS = {
        "lambda_T2": 4.1097,             # mean ln-amplification rate of E_err
        "lambda_T2_tol": (3.3, 4.9),     # declared window (gate V30)
        "k_star": 4,                     # measured barrier shell
        "k_star_tol": (3, 6),
        "gamma2": 1.9425,                # gamma at shell k=2 (t=0.5 spectrum)
        "gamma2_tol": (1.5, 2.4),
        "horizon2": 5.84,                # measured-spectrum horizon t_h(2)
        "horizon2_tol": (3.5, 8.5),
        "eps_t05": 0.007914,
        "u_rms_t0": 0.5000,
    }

    # ---- turnover rates ----------------------------------------------------
    @staticmethod
    def gamma_k41(k: float, eps: float, C_K: float = 1.5) -> float:
        """gamma(k) = (k^3 E_K41)^(1/2) = sqrt(C_K) eps^(1/3) k^(2/3)."""
        return math.sqrt(C_K) * eps ** (1.0 / 3.0) * k ** (2.0 / 3.0)

    @staticmethod
    def gamma_pao(k: float, eps: float, nu: float, C_K: float = 1.5) -> float:
        """gamma(k) for the dissipation-exact Pao spectrum (b = 1)."""
        E = Bcascade.pao(k, eps, C_K, nu)
        return math.sqrt(max(k ** 3 * E, 0.0))

    @staticmethod
    def k_star_barrier(eps: float, nu: float, C_K: float = 1.5) -> float:
        """Viscous barrier (K41, exact): sqrt(C_K) eps^(1/3) k^(2/3) = nu k^2
        =>  k* = (sqrt(C_K)/nu)^(3/4) eps^(1/4)."""
        return (math.sqrt(C_K) / nu) ** 0.75 * eps ** 0.25

    @staticmethod
    def horizon_k41(k0: float, eps: float, nu: float,
                    C_K: float = 1.5) -> Dict[str, float]:
        """Closed-form K41 horizon (2.4) with the exact barrier k*."""
        kstar = Rost.k_star_barrier(eps, nu, C_K)
        k0 = max(k0, 1e-300)
        t_h = 3.0 / math.sqrt(C_K) * eps ** (-1.0 / 3.0) * \
            (kstar ** (1.0 / 3.0) - k0 ** (1.0 / 3.0))
        g0 = Rost.gamma_k41(k0, eps, C_K)
        return {"k0": k0, "k_star": kstar, "t_h_s": max(t_h, 0.0),
                "gamma_k0": g0, "turnover_s": 1.0 / max(g0, 1e-300)}

    @staticmethod
    def horizon_numeric(k0: float, eps: float, nu: float, b: float = 1.0,
                        C_K: float = 1.5, n_grid: int = 4000) -> Dict[str, float]:
        """Numeric horizon (2.3) on the dissipation-exact b-family spectrum;
        barrier solved by bisection on gamma_b(k) = nu k^2.
        Gate V29 compares the b = 1 result against the closed form (2.4)."""
        eta_b = Bcascade.s_hyper(b) * Bcascade.eta(nu, eps)
        beta_b = Bcascade.beta_b(b)

        def gamma_b(k: float) -> float:
            xk = k * eta_b
            E = C_K * eps ** (2.0 / 3.0) * k ** (-5.0 / 3.0) * \
                math.exp(-beta_b * xk ** (2.0 * b))
            return math.sqrt(max(k ** 3 * E, 0.0))

        lo, hi = max(k0, 1e-300), max(10.0 * k0, 10.0)
        while hi < 1e12 and gamma_b(hi) > nu * hi * hi:
            hi *= 2.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if gamma_b(mid) > nu * mid * mid:
                lo = mid
            else:
                hi = mid
        kstar = 0.5 * (lo + hi)
        acc = 0.0
        if kstar > k0:
            n = max(n_grid, 16)
            h = (kstar - k0) / n
            acc = 0.5 * (1.0 / gamma_b(k0) + 1.0 / max(gamma_b(kstar), 1e-300))
            for i in range(1, n):
                acc += 1.0 / max(gamma_b(k0 + i * h), 1e-300)
            acc *= h
        return {"k0": k0, "k_star": kstar, "t_h_s": max(acc, 0.0),
                "b": b, "beta_b": beta_b, "eta_b_over_eta": eta_b / Bcascade.eta(nu, eps)}

    # ---- atmosphere-scale table ---------------------------------------------
    ATMOS = {
        "eps_bl": 1.0e-2,        # m^2/s^3, convective boundary layer — DECLARED
                                 # convention (typical range 1e-3..1e-2)
        "nu_air": 1.5e-5,        # m^2/s
        "L_storm_m": 1.0e4,      # storm scale, m
        "L_grid_m": 1.0e3,       # model grid scale, m
        "tau2_days": 2.0,        # large-scale error doubling — DECLARED
                                 # (Lorenz-type estimates 1.5-2.5 days)
    }

    @staticmethod
    def atmosphere_table() -> List[Dict[str, Any]]:
        """The three time scales of atmospheric predictability, computed.

        (i)  tau_cascade — Leith-Kraichnan front from the grid scale to the
             storm scale: the kinematic contamination time (2.3);
        (ii) tau_2 — error doubling at the large scale (declared 2 days);
        (iii) t_h — the deterministic window (1/lambda) ln(e_lim/e0) with a
             declared ten-fold relative-error headroom (ln 10).
        """
        eps = Rost.ATMOS["eps_bl"]
        nu = Rost.ATMOS["nu_air"]
        k_storm = 2.0 * math.pi / Rost.ATMOS["L_storm_m"]
        k_grid = 2.0 * math.pi / Rost.ATMOS["L_grid_m"]
        h_storm = Rost.horizon_k41(k_storm, eps, nu)
        h_grid = Rost.horizon_k41(k_grid, eps, nu)
        t_front = h_storm["t_h_s"] - h_grid["t_h_s"]
        tau2 = Rost.ATMOS["tau2_days"] * 86400.0
        lam = math.log(2.0) / tau2
        window_s = math.log(10.0) / lam
        eta = Bcascade.eta(nu, eps)
        return [
            {"quantity": "epsilon (BL, declared)", "value": eps, "unit": "m^2/s^3"},
            {"quantity": "eta (Kolmogorov)", "value": eta, "unit": "m"},
            {"quantity": "k* (viscous barrier)", "value": h_storm["k_star"], "unit": "1/m"},
            {"quantity": "k_storm = 2pi/L_storm", "value": k_storm, "unit": "1/m"},
            {"quantity": "gamma(k_storm)", "value": h_storm["gamma_k0"], "unit": "1/s"},
            {"quantity": "turnover at storm scale", "value": h_storm["turnover_s"], "unit": "s"},
            {"quantity": "tau_cascade (grid->storm front)", "value": t_front, "unit": "s"},
            {"quantity": "tau_2 (large-scale doubling, declared)", "value": tau2, "unit": "s"},
            {"quantity": "lambda_1 = ln2/tau_2", "value": lam, "unit": "1/s"},
            {"quantity": "t_h window ln10/lambda_1", "value": window_s / 86400.0, "unit": "days"},
        ]

    # ---- twin DNS -------------------------------------------------------------
    @staticmethod
    def numpy_available() -> bool:
        return _np is not None

    @staticmethod
    def dns_twin(N: int = 32, nu: float = 0.01, t_end: float = 2.0,
                 dt: float = 0.005, seed_rel: float = 1e-7,
                 band: Tuple[int, int] = (2, 3), seed: int = 20260929
                 ) -> Dict[str, Any]:
        """Twin-DNS experiment (protocol T26).

        Taylor-Green, pseudo-spectral, 2/3 de-aliasing, RK2-Heun with the
        exact viscous exponential (mirrors MiniDNS of the master laboratory;
        its seed slot, 'reserved for future perturbed ensembles', is used
        here exactly as intended).  A divergence-free random seed of relative
        amplitude seed_rel * u_rms(0) is added inside the wavenumber band;
        E_err(t) = 0.5 <|u' - u|^2> is tracked; lambda(T) =
        ln sqrt(E_err(T)/E_err(0)) / T together with the shell spectrum at
        t = 0.5, the measured barrier k* and the horizon.  Requires NumPy.
        """
        if _np is None:
            return {"status": "numpy-unavailable"}
        np = _np
        k1 = np.fft.fftfreq(N, d=1.0 / N).astype(int)
        kx, ky, kz = np.meshgrid(k1, k1, k1, indexing="ij")
        kk = (kx ** 2 + ky ** 2 + kz ** 2).astype(float)
        kc = N // 3
        mask = (np.abs(kx) <= kc) & (np.abs(ky) <= kc) & (np.abs(kz) <= kc)
        xx = np.linspace(0, 2 * math.pi, N, endpoint=False)
        X, Y, Z = np.meshgrid(xx, xx, xx, indexing="ij")
        u0 = [np.sin(X) * np.cos(Y) * np.cos(Z),
              -np.cos(X) * np.sin(Y) * np.cos(Z),
              np.zeros_like(X)]
        u0h = [np.fft.fftn(f) for f in u0]
        n6 = float(N) ** 6
        u_rms = math.sqrt(sum(float(np.sum(np.abs(f) ** 2).real) for f in u0h) / n6)

        rng = np.random.default_rng(seed)
        fr = [rng.standard_normal((N, N, N)) for _ in range(3)]
        fh = [np.fft.fftn(f) for f in fr]
        kdot = kx * fh[0] + ky * fh[1] + kz * fh[2]
        denom = np.where(kk > 0, kk, 1.0)
        coef = np.where(kk > 0, kdot / denom, 0.0)
        fh = [fh[i] - c * coef for i, c in enumerate((kx, ky, kz))]
        e_unit = math.sqrt(sum(float(np.sum(np.abs(g) ** 2).real) for g in fh) / n6)
        unit = [g / e_unit for g in fh]
        band_mask = mask & (np.rint(np.sqrt(kk)).astype(int) >= band[0]) & \
            (np.rint(np.sqrt(kk)).astype(int) <= band[1])
        amp = seed_rel * u_rms
        du0 = [amp * g * band_mask for g in unit]

        expf = np.exp(-nu * kk * dt)

        def step(uh_):
            def nonlin(u):
                comps = [np.fft.ifftn(u[i]).real for i in range(3)]
                gx = (np.fft.ifftn(1j * kx * u[0]).real,
                      np.fft.ifftn(1j * ky * u[0]).real,
                      np.fft.ifftn(1j * kz * u[0]).real)
                gy = (np.fft.ifftn(1j * kx * u[1]).real,
                      np.fft.ifftn(1j * ky * u[1]).real,
                      np.fft.ifftn(1j * kz * u[1]).real)
                gz = (np.fft.ifftn(1j * kx * u[2]).real,
                      np.fft.ifftn(1j * ky * u[2]).real,
                      np.fft.ifftn(1j * kz * u[2]).real)
                return [np.fft.fftn(-(comps[0] * gx[i] + comps[1] * gy[i] +
                                      comps[2] * gz[i])) for i in range(3)]
            nl = nonlin(uh_)
            uh_p_ = [expf[i] * (uh_[i] + dt * nl[i]) for i in range(3)]
            nl_p = nonlin(uh_p_)
            return [mask[i] * expf[i] * (uh_[i] + 0.5 * dt * (nl[i] + nl_p[i]))
                    for i in range(3)]

        uh_a = [f * mask for f in u0h]
        uh_b = [u0h[i] * mask + du0[i] for i in range(3)]
        e0 = 0.5 * sum(float(np.sum(np.abs(uh_b[i] - uh_a[i]) ** 2).real)
                       for i in range(3)) / n6
        series = [{"t": 0.0, "E_err": float(e0)}]
        t = 0.0
        shell_t: Dict[int, float] = {}
        Z_half_t = 0.0
        for step_i in range(int(round(t_end / dt))):
            uh_a = step(uh_a)
            uh_b = step(uh_b)
            t += dt
            if abs(t - 0.5) < dt / 2:
                amps = [np.abs(f) ** 2 / n6 for f in uh_a]
                ks_int = np.rint(np.sqrt(kk)).astype(int)
                shell = {}
                for k_val in np.unique(ks_int):
                    shell[int(k_val)] = float(sum(np.sum(a[ks_int == k_val])
                                                  for a in amps))
                shell_t = {k: 2.0 * v for k, v in shell.items()}
                Z_half_t = 0.5 * sum(float(np.sum(kk * np.abs(f) ** 2).real)
                                     for f in uh_a) / n6
            if (step_i + 1) % 5 == 0:
                dE = 0.5 * sum(float(np.sum(np.abs(uh_b[i] - uh_a[i]) ** 2).real)
                               for i in range(3)) / n6
                series.append({"t": round(t, 6), "E_err": float(dE)})
        eT = series[-1]["E_err"]
        T = series[-1]["t"]
        lam = math.log(math.sqrt(eT / e0)) / T if eT > 0 else 0.0
        gamma = {k: math.sqrt((k ** 3) * E_k) for k, E_k in shell_t.items() if k > 0}
        net = {k: gamma[k] - nu * k * k for k in gamma}
        k_star = max([k for k in gamma if net[k] > 0], default=0)
        ks_grow = sorted(k for k in gamma if k >= band[0] and net[k] > 0)
        hor = 0.0
        if len(ks_grow) >= 2:
            for a, b in zip(ks_grow[:-1], ks_grow[1:]):
                hor += (b - a) / (0.5 * (gamma[a] + gamma[b]))
            # half-interval through the last growing shell up to the barrier
            hor += 0.5 / max(gamma[ks_grow[-1]], 1e-12)
        eps_dns = 2.0 * nu * Z_half_t
        return {"status": "ok", "N": N, "nu": nu, "T": t_end, "dt": dt,
                "seed_rel": seed_rel, "band": list(band), "seed": seed,
                "u_rms_t0": u_rms, "E_err0": e0, "E_errT": eT,
                "lambda_T": lam,
                "t_double": (math.log(2.0) / lam if lam > 0 else None),
                "eps_t05": eps_dns, "shell_spectrum_t05": shell_t,
                "gamma_k": gamma, "gamma_minus_nu_k2": net,
                "k_star": k_star, "horizon_measured": hor,
                "series": series}

    @staticmethod
    def report(dns: Optional[Dict[str, Any]] = None) -> str:
        """Printable ROST report: barrier, horizons, atmosphere table, DNS."""
        lines = ["ROST - error dynamics (Kraichnan 1970; Leith 1971)", "-" * 74]
        eps, nu = Rost.ATMOS["eps_bl"], Rost.ATMOS["nu_air"]
        ks = Rost.k_star_barrier(eps, nu)
        eta = Bcascade.eta(nu, eps)
        lines.append(f"atmosphere: eps = {eps:.1e} m2/s3 (declared), "
                     f"eta = {eta * 1e3:.2f} mm, k* = {ks:.1f} 1/m")
        for L_m, tag in ((Rost.ATMOS["L_grid_m"], "grid 1 km"),
                         (Rost.ATMOS["L_storm_m"], "storm 10 km")):
            h = Rost.horizon_k41(2 * math.pi / L_m, eps, nu)
            lines.append(f"  {tag:>12}: gamma = {h['gamma_k0']:.3e} 1/s, "
                         f"turnover {h['turnover_s']:.0f} s, "
                         f"t_h(k0) = {h['t_h_s']:.2f} s")
        lines.append("  three time scales:")
        for row in Rost.atmosphere_table():
            lines.append(f"    {row['quantity']:<44} {row['value']:.4g} {row['unit']}")
        if dns and dns.get("status") == "ok":
            a = Rost.DNS_ANCHORS
            lines.append("-" * 74)
            lines.append(f"twin DNS (N={dns['N']}, nu={dns['nu']}, T={dns['T']}, "
                         f"seed {dns['seed_rel']:.0e}, band {dns['band']}):")
            lines.append(f"  eps(0.5) = {dns['eps_t05']:.6f}   (anchor {a['eps_t05']})")
            lines.append(f"  gamma(k=2) = {dns['gamma_k'].get(2, 0):.4f}   "
                         f"(anchor {a['gamma2']})")
            lines.append(f"  barrier k* = {dns['k_star']}   (anchor {a['k_star']})")
            lines.append(f"  lambda_1(T) = {dns['lambda_T']:.4f}   "
                         f"(anchor {a['lambda_T2']:.4f}, window {a['lambda_T2_tol']})")
            if dns.get("t_double"):
                lines.append(f"  doubling time t2 = {dns['t_double']:.4f}")
            lines.append(f"  horizon t_h(2), measured spectrum = {dns['horizon_measured']:.2f}")
        return "\n".join(lines)


# ════════════════════════════════════════════════════════════════════════════
# §3  COMPACT SOUNDING / HAIL CHAIN (mirrors ZOND + GRAD, the subset needed)
# ════════════════════════════════════════════════════════════════════════════

class ZondLite:
    """Compact parcel-ascent CAPE (subset of engine ZOND, same physics).

    ISA background, Rossby LCL, Bolton pseudoadiabat, Boussinesq trapezoid
    CAPE.  The reduced input space (surface T, lapse, dew-point spread) is
    exactly what the MERA Jacobian propagates; documented difference from
    full ZOND: single profile shape, 100 m grid.
    """

    G = 9.81
    CP = 1005.0
    RD = 287.05
    RV = 461.5
    LV = 2.5e6
    EPS = 0.622
    GAMMA_D = 0.0098

    @staticmethod
    def env_p(z_m: float, t0_c: float, lapse: float = 0.0065) -> float:
        """Background pressure for a piecewise-linear T_env(z) (exact form)."""
        t0 = t0_c + 273.15
        if z_m <= 11000.0:
            te = max(t0 - lapse * z_m, 150.0)
            return 101325.0 * (te / t0) ** (ZondLite.G / (ZondLite.RD * lapse))
        tt = max(t0 - lapse * 11000.0, 150.0)
        pt = 101325.0 * (tt / t0) ** (ZondLite.G / (ZondLite.RD * lapse))
        return pt * math.exp(-ZondLite.G * (z_m - 11000.0) / (ZondLite.RD * 216.65))

    @staticmethod
    def es(t_c: float) -> float:
        """Saturation vapor pressure, Magnus-Tetens (Bolton), Pa."""
        return 611.2 * math.exp(17.67 * t_c / (t_c + 243.5))

    @staticmethod
    def cape(t0_c: float, lapse: float = 0.0072, td_spread_c: float = 4.0,
             dz: float = 100.0, z_top: float = 15000.0) -> Dict[str, float]:
        """CAPE/CIN (Boussinesq trapezoids) and the 0 C level of the profile."""
        z_lcl = 125.0 * max(td_spread_c, 0.0)
        t_par = t0_c - ZondLite.GAMMA_D * z_lcl
        cape = 0.0
        cin = 0.0
        for z in [z_lcl + i * dz for i in range(int((z_top - z_lcl) / dz))]:
            t_env = t0_c - lapse * z
            p = ZondLite.env_p(z, t0_c, lapse)
            es_par = min(ZondLite.es(t_par), 0.99 * p)
            rs = ZondLite.EPS * es_par / max(p - es_par, 1.0)
            t_k = max(t_par + 273.15, 180.0)
            num = ZondLite.G * (1.0 + ZondLite.LV * rs / (ZondLite.RD * t_k))
            den = ZondLite.CP + ZondLite.LV * ZondLite.LV * rs * ZondLite.EPS / \
                (ZondLite.RV * t_k * t_k)
            gamma_m = num / max(den, 1e-9)
            t_env1 = t0_c - lapse * (z + dz)
            t_par1 = t_par - gamma_m * dz
            buoy = ZondLite.G * (t_par - t_env) / max(t_env + 273.15, 150.0)
            buoy1 = ZondLite.G * (t_par1 - t_env1) / max(t_env1 + 273.15, 150.0)
            area = 0.5 * (buoy + buoy1) * dz
            if area > 0:
                cape += area
            else:
                cin += area
            t_par = t_par1
        z_freeze = t0_c / lapse if lapse > 0 else 0.0
        return {"cape": cape, "cin": cin, "z_freeze_m": z_freeze,
                "z_lcl_m": z_lcl}

    @staticmethod
    def isotherm_height(t_target_c: float, t0_c: float,
                        lapse: float = 0.0072) -> float:
        """Height of the T = t_target isotherm in the troposphere, m."""
        return (t0_c - t_target_c) / max(lapse, 1e-9)


class GradLite:
    """Compact hail chain (subset of engine GRAD, same formulas).

    w_eff = sqrt(2 CAPE eta_w), eta_w = 0.5;  D_growth = (w_eff/14)^2 cm
    (from v_t = 14 sqrt(D_cm)); melting: shell delta = h_bar*DT*H_eff/
    (rho_ice L_f v_t) with h_bar = Nu k_air/D, Nu = 2+0.6 Re^(1/2) Pr^(1/3)
    (Ranz-Marshall), fixed-point loop with convergence 1e-3 cm;
    damage index ~ D^4 because KE ~ D^3 v_t^2 and v_t ~ D^(1/2).
    """

    ETA_W = 0.5
    RHO_ICE = 900.0       # kg/m3
    K_AIR = 0.024         # W/(m K)
    NU_AIR = 1.5e-5       # m2/s
    PR_AIR = 0.71
    L_FUSION = 3.34e5     # J/kg

    @staticmethod
    def w_eff(cape: float, eta_w: float = ETA_W) -> float:
        return math.sqrt(max(2.0 * cape * eta_w, 0.0))

    @staticmethod
    def d_growth_cm(cape: float, eta_w: float = ETA_W) -> float:
        return (GradLite.w_eff(cape, eta_w) / 14.0) ** 2

    @staticmethod
    def melt_frac(d_cm: float, h_eff_m: float, d_t_warm: float) -> float:
        """Melt fraction 6*delta/D over the warm layer (GRAD chain)."""
        d_m = max(d_cm, 0.05) * 0.01
        v_t = 14.0 * math.sqrt(max(d_cm, 0.05))
        re = v_t * d_m / GradLite.NU_AIR
        nu_n = 2.0 + 0.6 * math.sqrt(max(re, 0.0)) * GradLite.PR_AIR ** (1.0 / 3.0)
        h_bar = nu_n * GradLite.K_AIR / d_m
        t_flight = h_eff_m / max(v_t, 1e-3)
        delta = h_bar * d_t_warm * t_flight / (GradLite.RHO_ICE * GradLite.L_FUSION)
        return 6.0 * delta / d_m

    @staticmethod
    def d_final_cm(cape: float, z_freeze_m: float, rh_pct: float = 50.0,
                   t_ground_c: float = 22.0) -> float:
        """D_final with the first-order warm-layer melting correction
        (same fixed-point structure as GRAD.predict; convergence 1e-3 cm)."""
        d_grow = GradLite.d_growth_cm(cape)
        h_eff = max(z_freeze_m * (1.0 - min(max(rh_pct, 0.0), 100.0) / 100.0), 10.0)
        dt_warm = max(t_ground_c * 0.5, 0.5)
        d = d_grow
        for _ in range(30):
            mf = min(1.0, GradLite.melt_frac(max(d, 0.05), h_eff, dt_warm))
            d_new = d_grow * (1.0 - mf)
            if abs(d_new - d) < 1e-3:
                d = d_new
                break
            d = d_new
        return d

    @staticmethod
    def kinetic_energy_index(d_cm: float) -> float:
        """Damage index ~ D^4 (KE = (pi/6) rho D^3 * v_t^2 / 2, v_t = 14 sqrt(D))."""
        return d_cm ** 4


# ════════════════════════════════════════════════════════════════════════════
# §4  ENGINE MERA — statistical theory of the ensemble
# ════════════════════════════════════════════════════════════════════════════

class Mera:
    """Statistical ensemble theory: derived sigmas, proper scores, calibration.

    4.1  DERIVED INPUT SIGMAS.  The master laboratory's PROGNOZ perturbs
    inputs with declared sigmas; here they are DERIVED instead.  The sounding
    instrument (radiosonde) errors are declared conventions
        sigma_T = 0.5 K,  sigma_spread = 1.0 K (dew-point),  sigma_lapse =
        0.2 K/km (analysis),                    (radiosonde class, declared)
    and propagate through the CAPE Jacobian
        J = (dCAPE/dT0, dCAPE/dlapse, dCAPE/dspread)   (finite differences),
        sigma_CAPE^2 = J diag(sigma^2) J^T              (4.1)
    (independent errors — declared assumption).  The GRAD chain then gives,
    to first order,
        dw/w = 0.5 dCAPE/CAPE,   dD/D = dw/w,           (4.2)
    i.e. sigma_D/D = 0.5 sigma_CAPE/CAPE.  Both linear estimates are
    cross-checked against Monte Carlo (gate V37).

    4.2  BINOMIAL UNCERTAINTY OF p-hat.  p-hat = h/N with h hits is
    Binomial(N, p)/N; the Wilson score interval (Wilson 1927) is used:
        [ p-hat + z^2/2N +- z sqrt(p-hat(1-p-hat)/N + z^2/4N^2) ] / (1 + z^2/N).

    4.3  PROPER SCORES.  Brier (Brier 1950) with the exact Murphy
    decomposition (Murphy 1973) over K probability bins:
        B = REL - RES + UNC,                            (4.3)
        REL = sum_k (n_k/N) (f_k - o_k)^2,
        RES = sum_k (n_k/N) (o_k - o_bar)^2,
        UNC = o_bar (1 - o_bar).
    ROC and AUC by the trapezoid rule; CRPS in the empirical ensemble form
        CRPS = <|X - x_o|> - 0.5 <|X - X'|>,            (4.4)
    verified numerically against the definition integral
        CRPS = int (F(x) - 1{x >= x_o})^2 dx            (gate V34).

    4.4  CALIBRATION DIAGNOSTICS.  Talagrand rank histograms
    (Talagrand & Vautard 1997) and the spread-skill ratio; the synthetic
    archive generator below embeds a tunable dispersion factor alpha so the
    diagnostics can be DEMONSTRATED to discriminate alpha = 1 (calibrated)
    from alpha < 1 (under-dispersive) — gate V35.
    """

    # ---- declared instrument conventions (radiosonde class) ---------------
    SIGMA_T0 = 0.5          # K, surface temperature
    SIGMA_SPREAD = 1.0      # K, dew-point spread
    SIGMA_LAPSE = 0.2       # K/km, lapse-rate (analysis) error

    BASE = {"t0_c": 24.0, "lapse": 0.0072, "spread": 4.0}   # convective day
    ETA_W = 0.5

    # ---- 4.1 derived sigmas -------------------------------------------------
    @staticmethod
    def cape_jacobian(base: Optional[Dict[str, float]] = None,
                      d_t0: float = 0.25, d_lapse: float = 0.001,
                      d_spread: float = 0.5) -> Dict[str, float]:
        """Finite-difference Jacobian of CAPE over the reduced input space."""
        b = base or Mera.BASE
        f = lambda t0, lapse, spread: ZondLite.cape(t0, lapse, spread)["cape"]
        c0 = f(b["t0_c"], b["lapse"], b["spread"])
        j_t0 = (f(b["t0_c"] + d_t0, b["lapse"], b["spread"]) -
                f(b["t0_c"] - d_t0, b["lapse"], b["spread"])) / (2 * d_t0)
        j_lapse = (f(b["t0_c"], b["lapse"] + d_lapse, b["spread"]) -
                   f(b["t0_c"], b["lapse"] - d_lapse, b["spread"])) / (2 * d_lapse)
        j_spread = (f(b["t0_c"], b["lapse"], b["spread"] + d_spread) -
                    f(b["t0_c"], b["lapse"], b["spread"] - d_spread)) / (2 * d_spread)
        sig2 = (j_t0 * Mera.SIGMA_T0) ** 2 + \
               (j_lapse * Mera.SIGMA_LAPSE / 1000.0) ** 2 + \
               (j_spread * Mera.SIGMA_SPREAD) ** 2
        return {"cape_base": c0, "j_t0": j_t0, "j_lapse": j_lapse,
                "j_spread": j_spread, "sigma_cape": math.sqrt(max(sig2, 0.0)),
                "chain": ["sigma^2_CAPE = J diag(sigma^2) J^T",
                          "sigma_T0 = 0.5 K, sigma_spread = 1.0 K (declared)",
                          "sigma_lapse = 0.2 K/km = 2e-4 K/m (declared)"]}

    @staticmethod
    def sigma_monte_carlo(base: Optional[Dict[str, float]] = None,
                          n: int = 400, seed: int = 20260929) -> Dict[str, float]:
        """Monte-Carlo sigmas of CAPE and D_final from the same conventions."""
        b = base or Mera.BASE
        rng = random.Random(seed)
        capes, ds = [], []
        for _ in range(n):
            t0 = b["t0_c"] + rng.gauss(0.0, Mera.SIGMA_T0)
            lapse = b["lapse"] + rng.gauss(0.0, Mera.SIGMA_LAPSE / 1000.0)
            spread = b["spread"] + rng.gauss(0.0, Mera.SIGMA_SPREAD)
            r = ZondLite.cape(t0, max(lapse, 0.004), spread)
            capes.append(r["cape"])
            ds.append(GradLite.d_final_cm(r["cape"], r["z_freeze_m"]))
        mean_c = sum(capes) / n
        var_c = sum((c - mean_c) ** 2 for c in capes) / max(n - 1, 1)
        mean_d = sum(ds) / n
        var_d = sum((d - mean_d) ** 2 for d in ds) / max(n - 1, 1)
        return {"sigma_cape_mc": math.sqrt(var_c), "mean_cape_mc": mean_c,
                "sigma_d_mc": math.sqrt(var_d), "mean_d_mc": mean_d,
                "n": n, "seed": seed}

    @staticmethod
    def derived_sigmas() -> Dict[str, Any]:
        """Linear sigmas (4.1)-(4.2) + Monte-Carlo cross-check, one call.

        sigma_D uses the FULL-chain finite-difference Jacobian of D_final
        over (T0, lapse, spread) — the compact 0.5*sigma_CAPE/CAPE form is
        reported alongside as the growth-only first-order estimate.
        """
        jac = Mera.cape_jacobian()
        mc = Mera.sigma_monte_carlo()
        b = Mera.BASE
        d = lambda t0, lapse, spread: GradLite.d_final_cm(
            ZondLite.cape(t0, max(lapse, 0.004), spread)["cape"],
            ZondLite.cape(t0, max(lapse, 0.004), spread)["z_freeze_m"])
        c0 = d(b["t0_c"], b["lapse"], b["spread"])
        d_t0 = (d(b["t0_c"] + 0.25, b["lapse"], b["spread"]) -
                d(b["t0_c"] - 0.25, b["lapse"], b["spread"])) / 0.5
        d_lapse = (d(b["t0_c"], b["lapse"] + 0.001, b["spread"]) -
                   d(b["t0_c"], b["lapse"] - 0.001, b["spread"])) / 0.002
        d_spread = (d(b["t0_c"], b["lapse"], b["spread"] + 0.5) -
                    d(b["t0_c"], b["lapse"], b["spread"] - 0.5)) / 1.0
        sig_d_lin = math.sqrt((d_t0 * Mera.SIGMA_T0) ** 2 +
                              (d_lapse * Mera.SIGMA_LAPSE / 1000.0) ** 2 +
                              (d_spread * Mera.SIGMA_SPREAD) ** 2)
        cape0 = jac["cape_base"]
        sig_d_growth_only = 0.5 * jac["sigma_cape"] / max(cape0, 1.0) * \
            GradLite.d_growth_cm(cape0)
        return {"jacobian": jac, "monte_carlo": mc,
                "sigma_cape_lin": jac["sigma_cape"],
                "sigma_cape_mc": mc["sigma_cape_mc"],
                "rel_dev_cape": abs(jac["sigma_cape"] - mc["sigma_cape_mc"]) /
                max(mc["sigma_cape_mc"], 1e-9),
                "sigma_d_lin": sig_d_lin,
                "sigma_d_growth_only": sig_d_growth_only,
                "sigma_d_mc": mc["sigma_d_mc"],
                "rel_dev_d": abs(sig_d_lin - mc["sigma_d_mc"]) /
                max(mc["sigma_d_mc"], 1e-9),
                "chain": ["sigma^2_D = J_D diag(sigma^2) J_D^T (full chain)",
                          "growth-only: sigma_D/D = 0.5 sigma_CAPE/CAPE"]}

    # ---- 4.2 Wilson interval --------------------------------------------------
    @staticmethod
    def wilson(h: int, n: int, z: float = 1.959963985) -> Tuple[float, float]:
        """Wilson score interval for a binomial proportion (z = 1.96)."""
        if n <= 0:
            return (0.0, 1.0)
        p = h / n
        den = 1.0 + z * z / n
        centre = p + z * z / (2.0 * n)
        rad = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n))
        return (max(0.0, (centre - rad) / den), min(1.0, (centre + rad) / den))

    # ---- 4.3 proper scores -----------------------------------------------------
    @staticmethod
    def murphy_decomposition(pairs: List[Tuple[float, int]], n_bins: int = 5
                             ) -> Dict[str, float]:
        """Exact Murphy decomposition (4.3).  pairs = [(f_i, o_i), ...]."""
        n = len(pairs)
        if n == 0:
            return {"brier": 0.0, "rel": 0.0, "res": 0.0, "unc": 0.0,
                    "n": 0, "n_bins": n_bins}
        o_bar = sum(o for _, o in pairs) / n
        bins: Dict[int, List[Tuple[float, int]]] = {k: [] for k in range(n_bins)}
        for f, o in pairs:
            k = min(n_bins - 1, max(0, int(f * n_bins)))
            bins[k].append((f, o))
        rel = 0.0
        res = 0.0
        for k, items in bins.items():
            if not items:
                continue
            nk = len(items)
            f_k = sum(f for f, _ in items) / nk
            o_k = sum(o for _, o in items) / nk
            rel += (nk / n) * (f_k - o_k) ** 2
            res += (nk / n) * (o_k - o_bar) ** 2
        unc = o_bar * (1.0 - o_bar)
        brier = sum((f - o) ** 2 for f, o in pairs) / n
        return {"brier": brier, "rel": rel, "res": res, "unc": unc,
                "n": n, "n_bins": n_bins,
                "identity_residual": abs(brier - (rel - res + unc))}

    @staticmethod
    def reliability_curve(pairs: List[Tuple[float, int]], n_bins: int = 5
                          ) -> List[Dict[str, float]]:
        """(f_k, o_k, n_k) per bin for the reliability diagram."""
        n = len(pairs)
        out = []
        for k in range(n_bins):
            items = [(f, o) for f, o in pairs
                     if min(n_bins - 1, max(0, int(f * n_bins))) == k]
            if items:
                out.append({
                    "f_k": sum(f for f, _ in items) / len(items),
                    "o_k": sum(o for _, o in items) / len(items),
                    "n_k": len(items) / n})
        return out

    @staticmethod
    def roc_auc(pairs: List[Tuple[float, int]]) -> Dict[str, float]:
        """ROC curve points and AUC (trapezoid), threshold sweep over p-hat."""
        if not pairs:
            return {"auc": 0.5, "points": []}
        thrs = sorted(set([f for f, _ in pairs] + [0.0, 1.0]))
        pts = []
        pos = sum(o for _, o in pairs)
        neg = len(pairs) - pos
        for thr in thrs:
            tp = sum(1 for f, o in pairs if f >= thr and o == 1)
            fp = sum(1 for f, o in pairs if f >= thr and o == 0)
            pts.append({"pod": tp / max(pos, 1), "pofd": fp / max(neg, 1)})
        auc = 0.0
        for a, b in zip(pts[:-1], pts[1:]):
            # thresholds ascending: pofd decreases along the list, so the
            # orientation factor is (a.pofd - b.pofd)
            auc += (a["pofd"] - b["pofd"]) * 0.5 * (a["pod"] + b["pod"])
        return {"auc": auc, "points": pts}

    @staticmethod
    def crps_ensemble(members: List[float], obs: float) -> Dict[str, float]:
        """Empirical CRPS (4.4) and its definition-integral verification.

        CRPS = int (F(x) - 1{x >= obs})^2 dx, F the empirical CDF — computed
        EXACTLY for the step function F (piecewise over member breakpoints),
        then compared with the double-sum form (4.4); the residual is the
        gate V34 quantity.
        """
        m = len(members)
        if m == 0:
            return {"crps": 0.0, "mae": 0.0, "spread_term": 0.0}
        mae = sum(abs(x - obs) for x in members) / m
        pair = sum(abs(a - b) for a in members for b in members) / (m * m)
        crps_emp = mae - 0.5 * pair
        xs = sorted(members)
        # EXACT definition integral for the step-function CDF: the integrand
        # is constant on every interval between the sorted breakpoints
        # (members + obs); before min(xs) it is 0 unless obs < min(xs),
        # after max(xs) it is 0 unless obs > max(xs) - both cases are
        # covered by the breakpoint list itself.
        brk = sorted(set(xs + [obs]))
        def F(x: float) -> float:
            return sum(1 for v in xs if v <= x) / m
        total = 0.0
        for a, bb in zip(brk[:-1], brk[1:]):
            mid = 0.5 * (a + bb)
            g = (F(mid) - (0.0 if obs > mid else 1.0)) ** 2
            total += g * (bb - a)
        # the half-open convention of the step function leaves the last
        # breakpoint itself unmeasured: its measure is zero (points), so the
        # total above is already the exact Riemann integral.
        return {"crps": crps_emp, "mae": mae, "spread_term": 0.5 * pair,
                "crps_definition": total,
                "definition_residual": abs(crps_emp - total)}

    # ---- 4.4 synthetic verification archive -------------------------------------
    @staticmethod
    def synthetic_archive(n_cases: int = 256, n_members: int = 32,
                          alpha: float = 1.0, seed: int = 20260929,
                          base_rate: float = 0.05
                          ) -> Dict[str, Any]:
        """Seed-reproducible verification archive (DECLARED synthetic).

        Textbook Monte-Carlo construction: for case i the TRUE atmosphere is
        drawn as truth = climate + analysis error (per-input N(0, sigma_a)),
        the analysis is truth's noise carrier and each ensemble member is
        analysis + N(0, sigma_f * alpha) with sigma_f = sigma_a the DERIVED
        instrument sigmas.  alpha = 1 is calibrated by construction (truth
        and members share the marginal offset distribution -> uniform
        Talagrand ranks); alpha < 1 is under-dispersive and MUST be detected.
        Event: D_true >= 1 cm.
        """
        rng = random.Random(seed)
        sig = {"t0": Mera.SIGMA_T0, "lapse": Mera.SIGMA_LAPSE / 1000.0,
               "spread": Mera.SIGMA_SPREAD}
        cases = []
        for _ in range(n_cases):
            climate = {"t0": 20.0 + 8.0 * rng.random(),
                       "lapse": 0.0068 + 0.0012 * rng.random(),
                       "spread": 2.0 + 5.0 * rng.random()}
            # truth = climate + analysis error; analysis = truth (the forecast
            # is centered on the analysis; the truth carries its own offset)
            truth = {k: climate[k] + rng.gauss(0.0, sig[k]) for k in sig}
            r_true = ZondLite.cape(truth["t0"], max(truth["lapse"], 0.004),
                                   truth["spread"])
            d_true = GradLite.d_final_cm(r_true["cape"], r_true["z_freeze_m"])
            members = []
            inputs_m = []
            for _m in range(n_members):
                # member = climate + N(0, sigma_f * alpha); centered on the
                # SAME climate the truth was drawn around (analysis = climate)
                mj = {k: climate[k] + rng.gauss(0.0, sig[k] * alpha)
                      for k in sig}
                rf = ZondLite.cape(mj["t0"], max(mj["lapse"], 0.004),
                                   mj["spread"])
                members.append(GradLite.d_final_cm(rf["cape"], rf["z_freeze_m"]))
                inputs_m.append(mj)
            p_hat = sum(1 for d in members if d >= 1.0) / n_members
            # Talagrand rank with RANDOMIZED tie handling: D_final has an
            # atom at 0 (melt clamp), strict '<' pins it at rank 0; the
            # standard randomized-tie convention preserves uniformity under
            # exchangeability (seeded rng keeps runs bit-reproducible)
            n_below = sum(1 for d in members if d < d_true)
            n_ties = sum(1 for d in members if d == d_true)
            rank = n_below + rng.random() * n_ties
            mean_m = sum(members) / n_members
            rms_spread = math.sqrt(sum((d - mean_m) ** 2 for d in members) /
                                   max(n_members - 1, 1))
            # continuous growth diameters (pre-melt, no atom) for the
            # moment-based spread-skill diagnostic
            members_g = [GradLite.d_growth_cm(ZondLite.cape(
                q["t0"], max(q["lapse"], 0.004), q["spread"])["cape"])
                for q in inputs_m]
            mean_g = sum(members_g) / n_members
            spread_g = math.sqrt(sum((g - mean_g) ** 2 for g in members_g) /
                                 max(n_members - 1, 1))
            d_true_g = GradLite.d_growth_cm(r_true["cape"])
            cases.append({"d_true": d_true, "p_hat": p_hat,
                          "event": 1 if d_true >= 1.0 else 0,
                          "rank": rank,
                          "ens_mean": mean_m,
                          "ens_spread": rms_spread,
                          "d_true_g": d_true_g,
                          "ens_mean_g": mean_g,
                          "ens_spread_g": spread_g,
                          "members": members})
        # rank histogram (n_members + 1 half-integer bins from mid-ranks)
        rank_hist = [0] * (n_members + 1)
        for c in cases:
            k = min(n_members, max(0, int(round(c["rank"]))))
            rank_hist[k] += 1
        return {"n_cases": n_cases, "n_members": n_members, "alpha": alpha,
                "seed": seed, "base_rate_declared": base_rate,
                "cases": cases, "rank_hist": rank_hist,
                "event_rate": sum(c["event"] for c in cases) / n_cases,
                "note": "convective-season sampled archive (event rate is "
                        "high by design); the declared base rate is used "
                        "only as the BSS reference"}

    @staticmethod
    def chi2_uniform(hist: List[int]) -> Dict[str, float]:
        """Chi-square statistic vs the uniform expectation + effect size."""
        n = sum(hist)
        k = len(hist)
        exp = n / k
        chi2 = sum((o - exp) ** 2 / exp for o in hist)
        # effect size: normalized deviation (declared metric; the exact
        # chi-square p-value needs the incomplete gamma function — honest
        # replacement: the standardized statistic chi2/k with 1 ~ uniform)
        return {"chi2": chi2, "k": k, "chi2_over_k": chi2 / k,
                "max_dev": max(abs(o - exp) for o in hist) / exp}

    @staticmethod
    def spread_skill(archive: Dict[str, Any]) -> Dict[str, float]:
        """Ratio RMS ensemble spread / RMSE of the ensemble mean.

        Computed on the CONTINUOUS growth diameter D_growth: the melt-
        censored D_final has an atom at zero (clamped melting) that biases
        the moment-based spread downward — declared and reported alongside
        for D_final.  Calibrated ensembles: ratio ~ 1; under-dispersive: < 1.
        """
        cases = archive["cases"]
        n = len(cases)
        # POOLED aggregation: sqrt of the mean of squares on both sides
        # (averaging the per-case RMS directly would bias the ratio low by
        # Jensen's inequality whenever the per-case spread varies)
        sp = math.sqrt(sum(c["ens_spread_g"] ** 2 for c in cases) / n)
        rmse = math.sqrt(sum((c["ens_mean_g"] - c["d_true_g"]) ** 2
                             for c in cases) / n)
        sp_f = math.sqrt(sum(c["ens_spread"] ** 2 for c in cases) / n)
        rmse_f = math.sqrt(sum((c["ens_mean"] - c["d_true"]) ** 2
                               for c in cases) / n)
        return {"spread_rms": sp, "rmse_mean": rmse,
                "ratio": sp / max(rmse, 1e-9),
                "ratio_d_final_censored": sp_f / max(rmse_f, 1e-9),
                "note": "moment diagnostics on the continuous D_growth; the "
                        "censored D_final ratio is reported for comparison"}

    @staticmethod
    def calibration_report(archive: Dict[str, Any]) -> Dict[str, Any]:
        """One-call verification report for an archive."""
        pairs = [(c["p_hat"], c["event"]) for c in archive["cases"]]
        mur = Mera.murphy_decomposition(pairs)
        rel_curve = Mera.reliability_curve(pairs)
        roc = Mera.roc_auc(pairs)
        ranks = Mera.chi2_uniform(archive["rank_hist"])
        ss = Mera.spread_skill(archive)
        # CRPS on a few sampled cases (cheap representative subset)
        crps_sample = [Mera.crps_ensemble(c["members"], c["d_true"])
                       for c in archive["cases"][:24]]
        crps_mean = sum(r["crps"] for r in crps_sample) / len(crps_sample)
        max_def_res = max(r["definition_residual"] for r in crps_sample)
        return {"murphy": mur, "reliability_curve": rel_curve, "roc_auc": roc["auc"],
                "roc_points": roc["points"], "ranks": ranks,
                "spread_skill": ss, "crps_mean": crps_mean,
                "crps_definition_max_residual": max_def_res,
                "bss_vs_climo": 1.0 - mur["brier"] /
                max(archive["base_rate_declared"] *
                    (1 - archive["base_rate_declared"]), 1e-12),
                "note": "archive is DECLARED synthetic; BSS conditional on the"
                        " declared base rate"}


# ════════════════════════════════════════════════════════════════════════════
# §5  ENGINE ANTIGRAD — decision theory for anti-hail installations
# ════════════════════════════════════════════════════════════════════════════

class Antigrad:
    """Operational decision theory for anti-hail installations.

    5.1  COST-LOSS RULE.  One dangerous event costs L (unprotected loss);
    one seeding operation costs C; the seeding reduces the loss by the
    factor e (0 < e < 1, the loss-reduction efficiency).  With forecast
    probability p the expected expense of firing is C + (1 - e) p L and of
    not firing is p L; firing is optimal iff
        p >= p* = C / (e * L).                          (5.1)
    With a perfectly reliable forecast the expected expense per event is
        E_f = min over the two actions, and the VALUE of the forecast
            V = (E_0 - E_f) / E_0,  E_0 = min(pL, C + (1-e)pL)  no-forecast
        relative value, computed on the p-grid (Murphy 1977; Richardson 2000).

    5.2  LOSS REDUCTION FROM THE GRAD CHAIN.  Seeding divides the growth
    material among collectors (beneficial competition, Sulakvelidze school):
    the collector share kappa of the supercooled liquid goes to the artificial
    crystals, so the largest surviving stone shrinks as
        D_seed = D * (1 - kappa)                        (5.2)
    (from D ~ w^2 of the GRAD chain with the growth-material share entering
    quadratically — first-order declared model).  The kinetic energy of one
    stone scales as KE ~ D^4 (KE ~ D^3 v_t^2 with v_t ~ D^(1/2)), hence the
    loss-reduction efficiency
        e = 1 - (1 - kappa)^4.                          (5.3)
    The installation delivery is imperfect; the EFFECTIVE share kappa_eff is
    declared (default 0.4), calibrated so that e lands inside the documented
    operational range of loss reduction (0.75..0.90):
        kappa_eff = 0.4  =>  e = 1 - 0.6^4 = 0.8704.

    5.3  RADAR TRIGGER.  The Russian-school criterion (Abshaev; declared
    convention): the cell is hail-dangerous when the reflectivity at the
    -6 C level exceeds Z_cr = 30 dBZ AND the echo top reaches the -20 C
    level.  Heights from the ISA-like profile; reflectivity from
    Marshall-Palmer Z = 200 R^1.6 (engine LUCH anchors).

    5.4  SEEDING DOSE.  Collector-share model: to divert share kappa with
    natural collector density n_nat (declared 0.02 1/L at the growth zone),
        n_seed = n_nat * kappa / (1 - kappa)            (5.4)
    effective collectors per litre.  The OPERATIONAL dose convention of the
    Russian school targets total crystal concentrations of 1..10 1/L —
    reported alongside as the declared prescription (the collector-share
    number is the minimum EFFECTIVE collector density of this first-order
    model; the two are documented side by side, not conflated).

    5.5  SEASONAL MONTE-CARLO.  A season of n_days with hail events at the
    declared base rate; per event a forecast probability is drawn from the
    calibrated archive generator (or a reliability-biased variant); the
    decision rule (5.1) with the radar gate is applied; expenses with and
    without the forecast are accumulated.  Seed-reproducible bit-for-bit.
    """

    # ---- declared economic / operational conventions -----------------------
    C_COST = 1.0            # cost of one seeding operation (units)
    L_LOSS = 40.0           # unprotected loss per event (units)
    KAPPA_EFF = 0.4         # effective collector share (declared; e = 0.8704)
    N_NAT = 0.02            # natural collector density, 1/L (declared)
    Z_CR_DBZ = 30.0         # hail-danger threshold at the -6 C level (declared)
    BASE_RATE = 0.05        # seasonal daily hail base rate (declared)

    # ---- 5.1 decision core ---------------------------------------------------
    @staticmethod
    def p_star(C: float = C_COST, e: float = None, L: float = L_LOSS) -> float:
        """(5.1): fire iff p >= C/(e*L)."""
        e = Antigrad.e_loss() if e is None else e
        if e <= 0 or L <= 0:
            return 1.0
        return C / (e * L)

    @staticmethod
    def e_loss(kappa: float = KAPPA_EFF) -> float:
        """(5.3): e = 1 - (1 - kappa)^4."""
        k = min(max(kappa, 0.0), 1.0)
        return 1.0 - (1.0 - k) ** 4

    @staticmethod
    def expected_expense(p: float, fire: bool, C: float = C_COST,
                         e: float = None, L: float = L_LOSS) -> float:
        """Expected expense of one event under the action chosen."""
        e = Antigrad.e_loss() if e is None else e
        return (C + (1.0 - e) * p * L) if fire else p * L

    @staticmethod
    def value_curve(C: float = C_COST, e: float = None, L: float = L_LOSS,
                    p_climo: float = BASE_RATE, n: int = 101
                    ) -> List[Dict[str, float]]:
        """Relative value of the PERFECT forecast on the daily-p grid.

        The forecastless decision is FIXED by the climatological rate p_c:
        fire iff p_c >= p*; the perfect forecast picks the cheaper action
        for the true daily p.  V(p) = (E0(p) - Ef(p))/E0(p).
        """
        e = Antigrad.e_loss() if e is None else e
        pstar = Antigrad.p_star(C, e, L)
        fire_clim = p_climo >= pstar
        ps = [i / (n - 1) for i in range(n)]
        out = []
        for p in ps:
            e0 = Antigrad.expected_expense(p, fire_clim, C, e, L)
            ef = min(Antigrad.expected_expense(p, True, C, e, L),
                     Antigrad.expected_expense(p, False, C, e, L))
            v = (e0 - ef) / max(e0, 1e-12)
            out.append({"p": p, "e_no_forecast": e0, "e_forecast": ef,
                        "value": max(v, 0.0)})
        return out

    @staticmethod
    def value_roc_curve(pairs: List[Tuple[float, int]],
                        C: float = C_COST, e: float = None, L: float = L_LOSS,
                        p_climo: float = BASE_RATE
                        ) -> Dict[str, Any]:
        """Murphy-Richardson value in the ROC frame (Richardson 2000).

        For a decision threshold t on the forecast probability:
            H(t) = P(f >= t | event),  F(t) = P(f >= t | no event),
            E_forecast = C [F(1-p_c) + H p_c] + L p_c [(1-H) + (1-e) H],
            E_clim = min(C + (1-e) p_c L, p_c L)          (fixed action),
            E_perfect = p_c min(C + (1-e) L, L),
            V(t) = (E_clim - E_forecast) / (E_clim - E_perfect).
        Returns the curve over thresholds, the argmax threshold and V there.
        """
        e = Antigrad.e_loss() if e is None else e
        n = len(pairs)
        pos = sum(o for _, o in pairs)
        p_c = pos / max(n, 1) if n else p_climo
        thrs = sorted(set([f for f, _ in pairs] + [0.0, 1.0]))
        curve = []
        for t in thrs:
            H = sum(1 for f, o in pairs if f >= t and o == 1) / max(pos, 1)
            F = sum(1 for f, o in pairs if f >= t and o == 0) / max(n - pos, 1)
            e_fcst = C * (F * (1 - p_c) + H * p_c) + \
                L * p_c * ((1 - H) + (1 - e) * H)
            e_clim = min(C + (1 - e) * p_c * L, p_c * L)
            e_perf = p_c * min(C + (1 - e) * L, L)
            denom = e_clim - e_perf
            v = (e_clim - e_fcst) / denom if denom > 1e-12 else 0.0
            curve.append({"threshold": t, "H": H, "F": F, "V": v})
        best = max(curve, key=lambda r: r["V"])
        return {"p_climo": p_c, "p_star": Antigrad.p_star(C, e, L),
                "curve": curve, "best_threshold": best["threshold"],
                "best_V": best["V"],
                "V_at_pstar": next((r["V"] for r in curve
                                    if abs(r["threshold"] - Antigrad.p_star(C, e, L)) < 1e-9),
                                   None)}

    @staticmethod
    def imperfect_value_curve(reliability_slope: float = 0.85,
                              C: float = C_COST, e: float = None,
                              L: float = L_LOSS, n: int = 101
                              ) -> List[Dict[str, float]]:
        """Value curve for an IMPERFECT forecast: the decision uses the
        reported probability f, whose reliability is f_true = a*f
        (documented slope model, declared); V computed on the f-grid."""
        e = Antigrad.e_loss() if e is None else e
        a = max(0.0, min(1.0, reliability_slope))
        ps = [i / (n - 1) for i in range(n)]
        pstar = Antigrad.p_star(C, e, L)
        p_c = Antigrad.p_star(C, e, L)
        fire_clim = p_c >= pstar
        out = []
        for f in ps:
            p_true = a * f
            e0 = Antigrad.expected_expense(p_true, fire_clim, C, e, L)
            fire = f >= pstar
            ef = Antigrad.expected_expense(p_true, fire, C, e, L)
            out.append({"f": f, "value": max((e0 - ef) / max(e0, 1e-12), 0.0),
                        "p_true": p_true})
        return out

    # ---- 5.3 radar trigger ------------------------------------------------------
    @staticmethod
    def marshall_palmer_dbZ(r_mm_h: float) -> float:
        """Z = 200 R^1.6 -> dBZ (Marshall-Palmer, LUCH anchors)."""
        return 10.0 * math.log10(200.0 * max(r_mm_h, 1e-9) ** 1.6)

    @staticmethod
    def radar_criterion(z_dbz_at_m6: float, echo_top_m: float,
                        t0_c: float = 24.0, lapse: float = 0.0072
                        ) -> Dict[str, Any]:
        """(5.3) trigger: Z(-6 C level) >= Z_cr AND echo top >= height(-20 C).
        Honest refusal when the -6 C level is above the tropopause."""
        h_m6 = ZondLite.isotherm_height(-6.0, t0_c, lapse)
        h_m20 = ZondLite.isotherm_height(-20.0, t0_c, lapse)
        refuse = h_m6 > 11000.0
        if refuse:
            return {"fire": False, "refusal": "-6C level above tropopause",
                    "h_m6_m": h_m6, "h_m20_m": h_m20}
        fire = (z_dbz_at_m6 >= Antigrad.Z_CR_DBZ) and (echo_top_m >= h_m20)
        return {"fire": fire, "refusal": None,
                "z_dbz_at_m6": z_dbz_at_m6, "z_cr": Antigrad.Z_CR_DBZ,
                "h_m6_m": h_m6, "h_m20_m": h_m20,
                "top_margin_m": echo_top_m - h_m20,
                "chain": ["h(-6C) = (T0 - (-6))/lapse",
                          "Z_cr = 30 dBZ (declared, Russian school)",
                          "fire iff Z >= Z_cr and top >= h(-20C)"]}

    # ---- 5.4 dose ---------------------------------------------------------------
    @staticmethod
    def seeding_dose(kappa: float = KAPPA_EFF,
                     n_nat: float = N_NAT) -> Dict[str, float]:
        """(5.4): collector-share dose + the declared operational window."""
        k = min(max(kappa, 0.0), 0.999)
        n_seed = n_nat * k / (1.0 - k)
        return {"kappa": k, "n_nat_per_L": n_nat,
                "n_seed_collectors_per_L": n_seed,
                "n_seed_collectors_per_m3": n_seed * 1000.0,
                "operational_window_per_L": (1.0, 10.0),
                "note": "collector-share model vs declared Russian-school"
                        " window are reported side by side (see docstring)"}

    # ---- 5.5 decision pipeline ------------------------------------------------------
    @staticmethod
    def decide(p_hat: float, z_dbz_at_m6: float, echo_top_m: float,
               C: float = C_COST, e: float = None, L: float = L_LOSS,
               t0_c: float = 24.0, lapse: float = 0.0072
               ) -> Dict[str, Any]:
        """Full operational decision: probability gate AND radar gate."""
        e = Antigrad.e_loss() if e is None else e
        pstar = Antigrad.p_star(C, e, L)
        radar = Antigrad.radar_criterion(z_dbz_at_m6, echo_top_m, t0_c, lapse)
        fire = (p_hat >= pstar) and radar["fire"] and not radar["refusal"]
        exp_fire = Antigrad.expected_expense(p_hat, True, C, e, L)
        exp_hold = Antigrad.expected_expense(p_hat, False, C, e, L)
        return {"p_hat": p_hat, "p_star": pstar,
                "prob_gate": p_hat >= pstar, "radar": radar, "fire": fire,
                "expected_if_fire": exp_fire, "expected_if_hold": exp_hold,
                "dose": Antigrad.seeding_dose() if fire else None,
                "chain": ["p* = C/(e*L), e = 1-(1-kappa)^4",
                          "fire iff p_hat >= p* AND radar criterion"]}

    # ---- 5.6 seasonal Monte-Carlo -----------------------------------------------
    @staticmethod
    def season(n_days: int = 120, seed: int = 20260929,
               base_rate: float = BASE_RATE, alpha: float = 1.0,
               n_members: int = 32, C: float = C_COST, e: float = None,
               L: float = L_LOSS) -> Dict[str, Any]:
        """Seed-reproducible season: events, forecasts, decisions, expenses.

        For every dangerous day a forecast probability is generated by the
        MERA synthetic-archive machinery (alpha tunes dispersion); the radar
        gate is simulated as passing with probability equal to the declared
        radar-detection skill (declared convention 0.8, independent of the
        event), so the radar gate is honest but not perfect.  Expenses are
        accumulated with and without the forecast; the seasonal value and
        the per-day decision log are returned.
        """
        e = Antigrad.e_loss() if e is None else e
        pstar = Antigrad.p_star(C, e, L)
        rng = random.Random(seed)
        radar_skill = 0.8                    # DECLARED convention
        log = []
        cost_with = 0.0
        cost_without = 0.0
        for day in range(n_days):
            is_event = rng.random() < base_rate
            # two-component climate mixture matched to the event rate:
            # dangerous convective day vs benign day (declared construction)
            if is_event:
                t0 = 20.0 + 8.0 * rng.random()
                lapse = 0.0068 + 0.0012 * rng.random()
                spread = 2.0 + 5.0 * rng.random()
            else:
                t0 = 12.0 + 8.0 * rng.random()
                lapse = 0.0062 + 0.0006 * rng.random()
                spread = 6.0 + 4.0 * rng.random()
            r_true = ZondLite.cape(t0, lapse, spread)
            d_true = GradLite.d_final_cm(r_true["cape"], r_true["z_freeze_m"])
            event = 1 if (is_event and d_true >= 1.0) else 0
            p_hits = 0
            for _m in range(n_members):
                t0f = t0 + rng.gauss(0.0, Mera.SIGMA_T0 * alpha)
                lf = max(0.004, lapse + rng.gauss(0.0, Mera.SIGMA_LAPSE / 1000.0 * alpha))
                sf = spread + rng.gauss(0.0, Mera.SIGMA_SPREAD * alpha)
                rf = ZondLite.cape(t0f, lf, sf)
                if GradLite.d_final_cm(rf["cape"], rf["z_freeze_m"]) >= 1.0:
                    p_hits += 1
            p_hat = p_hits / n_members
            radar_pass = rng.random() < radar_skill
            h_m20 = (t0 + 20.0) / max(lapse, 1e-9)
            echo_top = h_m20 + (800.0 if radar_pass else -800.0)
            z_m6_dbz = Antigrad.Z_CR_DBZ + (2.0 if radar_pass else -2.0)
            dec = Antigrad.decide(p_hat, z_m6_dbz, echo_top, C, e, L, t0, lapse)
            fired = dec["fire"]
            # expenses
            if event:
                cost_with += C + (1.0 - e) * L if fired else L
                cost_without += L
            else:
                cost_with += C if fired else 0.0
                cost_without += 0.0
            log.append({"day": day, "event": event, "p_hat": round(p_hat, 4),
                        "fired": fired})
        savings = cost_without - cost_with
        return {"n_days": n_days, "seed": seed, "base_rate": base_rate,
                "alpha": alpha, "p_star": pstar, "e_loss": e,
                "cost_with_forecast": cost_with,
                "cost_without_forecast": cost_without,
                "savings": savings,
                "value_season": savings / max(cost_without, 1e-12),
                "n_fired": sum(1 for r in log if r["fired"]),
                "n_events": sum(1 for r in log if r["event"]),
                "log": log,
                "chain": ["events ~ Bernoulli(base_rate); forecasts from the"
                          " derived-sigma ensemble",
                          "decision: p_hat >= p* AND radar gate",
                          "seed-reproducible bit-for-bit"]}


# ════════════════════════════════════════════════════════════════════════════
# §6  GATE REGISTRY V27..V42 (VERIFICA style: verdicts from the registry)
# ════════════════════════════════════════════════════════════════════════════

class Gates:
    """Self-verification gates for the predictability module.

    Every gate has an independent formula, a threshold and a source; a gate
    that cannot be computed FAILS honestly (the master-laboratory rule).
    --fast skips the DNS gate V30 with an explicit SKIP status.
    """

    @staticmethod
    def run(fast: bool = False, verbose: bool = True) -> Dict[str, Any]:
        res: List[Dict[str, Any]] = []

        def add(gid: str, title: str, value: Any, ok: bool,
                threshold: str, source: str) -> None:
            res.append({"id": gid, "title": title, "value": value,
                        "pass": bool(ok), "threshold": threshold,
                        "source": source})

        # ── V27: seed identity ────────────────────────────────────────────
        b = Bcascade.B_EXACT
        res_b = abs(b * (4 * math.pi + 2 * math.sqrt(3)) - 1.0)
        add("V27", "b-cascade seed identity", res_b, res_b < 1e-15,
            "< 1e-15", "module seed; master laboratory identity")

        # ── V28: Pao beta ──────────────────────────────────────────────────
        beta = Bcascade.beta_pao(Bcascade.C_K)
        dev = abs(beta - Bcascade.REF_BETA)
        add("V28", "Pao beta = (C_K Gamma(2/3))^(3/2)", dev, dev < 5e-4,
            "< 5e-4 vs 2.8948", "monograph eq. 5.5 / table 12.3")

        # ── V29: dissipation exactness + horizon closed form ───────────────
        res_d = max(Bcascade.dissipation_residual(1.0, 1.0, bb)
                    for bb in (1.0, 1.25, 1.5, 2.0))
        eps29, nu29 = 1.0, 0.2                    # barrier k* = 4.24 > k0 = 1
        kstar = Rost.k_star_barrier(eps29, nu29)
        k0 = 1.0
        n = 4000
        h = (kstar - k0) / n
        acc = 0.5 * (1.0 / Rost.gamma_k41(k0, eps29) + 1.0 / Rost.gamma_k41(kstar, eps29))
        for i in range(1, n):
            acc += 1.0 / Rost.gamma_k41(k0 + i * h, eps29)
        num_h = acc * h
        closed = Rost.horizon_k41(k0, eps29, nu29)["t_h_s"]
        dev_h = abs(num_h - closed) / max(closed, 1e-300)
        add("V29", "dissipation-exact b-family + horizon closed form",
            {"max_diss_residual": res_d, "horizon_rel_dev": dev_h},
            res_d < 3e-3 and dev_h < 1e-6,
            "residual < 3e-3, horizon dev < 1e-6",
            "monograph table 12.3; Leith 1971 eq. (2.4)")

        # ── V30: twin DNS (skipped in --fast) ───────────────────────────────
        if fast:
            res.append({"id": "V30", "title": "twin DNS anchors",
                        "value": None, "pass": None, "threshold": "-",
                        "source": "protocol T26", "skip": True})
            dns = None
        else:
            dns = Rost.dns_twin(N=32, t_end=2.0, seed_rel=1e-7)
            a = Rost.DNS_ANCHORS
            lo, hi = a["lambda_T2_tol"]
            ok = (dns["status"] == "ok" and lo <= dns["lambda_T"] <= hi and
                  a["k_star_tol"][0] <= dns["k_star"] <= a["k_star_tol"][1] and
                  a["gamma2_tol"][0] <= dns["gamma_k"].get(2, 0.0) <= a["gamma2_tol"][1] and
                  a["horizon2_tol"][0] <= dns["horizon_measured"] <= a["horizon2_tol"][1])
            add("V30", "twin DNS anchors (lambda, k*, gamma2, horizon)",
                {"lambda_T": round(dns["lambda_T"], 4),
                 "k_star": dns["k_star"],
                 "gamma2": round(dns["gamma_k"].get(2, 0.0), 4),
                 "horizon2": round(dns["horizon_measured"], 3)}, ok,
                f"lambda in {a['lambda_T2_tol']}, k* in {a['k_star_tol']}, "
                f"gamma2 in {a['gamma2_tol']}, horizon in {a['horizon2_tol']}",
                "protocol T26 sandbox measurements")

        # ── V31: atmosphere three time scales ───────────────────────────────
        rows = Rost.atmosphere_table()
        r = {row["quantity"]: row for row in rows}
        window_d = r["t_h window ln10/lambda_1"]["value"]
        tau_c = r["tau_cascade (grid->storm front)"]["value"]
        eta_mm = r["eta (Kolmogorov)"]["value"] * 1e3
        ok = 5.0 <= window_d <= 8.0 and tau_c < 120.0 and 0.5 <= eta_mm <= 1.5
        add("V31", "atmosphere time scales", {"window_days": window_d,
                                              "tau_cascade_s": tau_c,
                                              "eta_mm": eta_mm}, ok,
            "window in [5,8] d, tau_cascade < 120 s, eta in [0.5,1.5] mm",
            "declared conventions; derived numbers")

        # ── V32: Wilson interval ────────────────────────────────────────────
        lo32, hi32 = Mera.wilson(5, 100)
        lo128, hi128 = Mera.wilson(20, 400)
        w1 = hi32 - lo32
        w2 = hi128 - lo128
        ratio = w1 / w2
        ok = lo32 <= 0.05 <= hi32 and lo128 <= 0.05 <= hi128 and 1.8 <= ratio <= 2.2
        add("V32", "Wilson CI contains p-hat; 1/sqrt(N) width scaling",
            {"width_100": w1, "width_400": w2, "ratio": ratio}, ok,
            "contains 0.05; ratio in [1.8, 2.2]", "Wilson 1927")

        # ── V33: Murphy decomposition identity ──────────────────────────────
        # The identity is EXACT when the forecast is constant within a bin
        # (the classical operational setting); the test uses K = 5 discrete
        # forecast values.
        rng = random.Random(7)
        f_vals = (0.05, 0.25, 0.45, 0.65, 0.85)
        pairs = [(f, 1 if rng.random() < f else 0)
                 for f in (f_vals[i % 5] for i in range(500))]
        mur = Mera.murphy_decomposition(pairs, n_bins=5)
        add("V33", "Murphy identity B = REL - RES + UNC",
            mur["identity_residual"], mur["identity_residual"] < 1e-12,
            "< 1e-12 (forecast constant within bin)",
            "Murphy 1973; Wilks 2011 ch. 8")

        # ── V34: CRPS definition residual + degenerate MAE ──────────────────
        rng = random.Random(11)
        worst = 0.0
        for _ in range(8):
            mem = [rng.gauss(2.0, 1.0) for _ in range(16)]
            obs = rng.gauss(2.0, 1.0)
            r = Mera.crps_ensemble(mem, obs)
            worst = max(worst, r["definition_residual"])
        r1 = Mera.crps_ensemble([1.7], 1.2)
        dev_deg = abs(r1["crps"] - r1["mae"])
        add("V34", "CRPS empirical == definition; degenerate == MAE",
            {"max_residual": worst, "degenerate_dev": dev_deg},
            worst < 1e-9 and dev_deg < 1e-12,
            "< 1e-9 / < 1e-12", "definition integral vs (4.4)")

        # ── V35/V36/V42: calibration diagnostics discriminate ───────────────
        arc_cal = Mera.synthetic_archive(n_cases=256, n_members=32, alpha=1.0,
                                         seed=20260929)
        arc_under = Mera.synthetic_archive(n_cases=256, n_members=32,
                                           alpha=0.5, seed=20260929)
        rep_cal = Mera.calibration_report(arc_cal)
        rep_under = Mera.calibration_report(arc_under)
        chi_cal = rep_cal["ranks"]["chi2_over_k"]
        chi_under = rep_under["ranks"]["chi2_over_k"]
        add("V35", "Talagrand: calibrated uniform, under-dispersive detected",
            {"chi2_over_k_cal": chi_cal, "chi2_over_k_under": chi_under},
            chi_cal < 1.8 and chi_under > 3.0,
            "cal < 1.8, under > 3.0",
            "Talagrand & Vautard 1997; declared thresholds")
        ss_cal = rep_cal["spread_skill"]["ratio"]
        ss_under = rep_under["spread_skill"]["ratio"]
        add("V36", "spread-skill ratio", {"cal": ss_cal, "under": ss_under},
            0.8 <= ss_cal <= 1.25 and ss_under < 0.8,
            "cal in [0.8, 1.25], under < 0.8",
            "calibrated ensemble theory")
        add("V42", "ROC AUC (calibrated archive)", rep_cal["roc_auc"],
            rep_cal["roc_auc"] > 0.65, "> 0.65", "ROC/AUC trapezoid")

        # ── V37: derived sigmas vs Monte Carlo ───────────────────────────────
        ds = Mera.derived_sigmas()
        add("V37", "linear sigma vs Monte Carlo (CAPE and D)",
            {"rel_dev_cape": ds["rel_dev_cape"], "rel_dev_d": ds["rel_dev_d"]},
            ds["rel_dev_cape"] < 0.35 and ds["rel_dev_d"] < 0.35,
            "< 0.35 (declared linearization window)",
            "error propagation (4.1)-(4.2) vs MC")

        # ── V38: decision core ───────────────────────────────────────────────
        e = Antigrad.e_loss()
        ps = Antigrad.p_star()
        # finer archive for the threshold resolution (p-hat grid 1/64)
        arc_v38 = Mera.synthetic_archive(n_cases=512, n_members=64, alpha=1.0,
                                         seed=20260929)
        vr = Antigrad.value_roc_curve([(c["p_hat"], c["event"])
                                       for c in arc_v38["cases"]])
        vc = Antigrad.value_curve()
        v_zero = next(r for r in vc if r["p"] >= ps)
        ok38 = (abs(ps - Antigrad.C_COST / (e * Antigrad.L_LOSS)) < 1e-15 and
                vr["best_V"] > 0 and vr["best_threshold"] is not None and
                0.5 * ps <= vr["best_threshold"] <= 2.5 * ps and
                v_zero["value"] < 1e-9)
        add("V38", "p* = C/(eL) exact; ROC-frame value peaks near p*",
            {"p_star": round(ps, 5), "best_threshold": round(vr["best_threshold"], 4),
             "best_V": round(vr["best_V"], 4),
             "V(p>=p*) on p-grid": round(v_zero["value"], 6)}, ok38,
            "identity 1e-15; best threshold in [0.5 p*, 2.5 p*] (sampling); V(p*) = 0",
            "Murphy 1977; Richardson 2000")

        # ── V39: loss-reduction law ───────────────────────────────────────────
        e40 = Antigrad.e_loss(0.4)
        d0 = GradLite.kinetic_energy_index(2.0)
        d_seed = 2.0 * (1.0 - 0.4)
        ke_ratio = GradLite.kinetic_energy_index(d_seed) / d0
        add("V39", "e = 1-(1-kappa)^4 and the KE(D) chain",
            {"e_kappa04": e40, "ke_ratio": ke_ratio, "1-e": 1.0 - e40},
            abs(e40 - 0.8704) < 1e-12 and abs(ke_ratio - (1.0 - e40)) < 1e-12,
            "1e-12", "GRAD chain KE ~ D^4")

        # ── V40: radar criterion monotone + honest refusal ────────────────────
        h_top = ZondLite.isotherm_height(-20.0, 24.0, 0.0072)
        rc1 = Antigrad.radar_criterion(29.0, h_top + 500.0)
        rc2 = Antigrad.radar_criterion(31.0, h_top + 500.0)
        rc3 = Antigrad.radar_criterion(40.0, h_top - 500.0)
        rc4 = Antigrad.radar_criterion(40.0, h_top + 500.0, t0_c=24.0,
                                       lapse=0.0025)
        ok = (rc1["fire"] is False and rc2["fire"] is True and
              rc3["fire"] is False and bool(rc4.get("refusal")))
        add("V40", "radar criterion: monotone Z, top gate, honest refusal",
            {"z29": rc1["fire"], "z31": rc2["fire"], "low_top": rc3["fire"],
             "refusal": bool(rc4.get("refusal"))}, ok,
            "False/True/False/True", "Russian-school criterion (declared)")

        # ── V41: season reproducibility + positive value ──────────────────────
        s1 = Antigrad.season(seed=20260929)
        s2 = Antigrad.season(seed=20260929)
        bit_eq = (s1["cost_with_forecast"] == s2["cost_with_forecast"] and
                  s1["cost_without_forecast"] == s2["cost_without_forecast"] and
                  s1["n_fired"] == s2["n_fired"])
        add("V41", "season: bit-for-bit reproducible, savings > 0",
            {"savings": s1["savings"], "value_season": s1["value_season"]},
            bit_eq and s1["savings"] > 0 and 0 < s1["value_season"] < 1,
            "bit equality; 0 < V_season < 1",
            "declared synthetic season; seed 20260929")

        passed = [g for g in res if g["pass"] is True]
        failed = [g for g in res if g["pass"] is False]
        skipped = [g for g in res if g.get("skip")]
        summary = {"total": len(res), "passed": len(passed),
                   "failed": len(failed), "skipped": len(skipped),
                   "gates": res}
        if verbose:
            print("=" * 74)
            print("P6 SELF-TEST · gates V27..V42")
            print("=" * 74)
            for g in res:
                if g.get("skip"):
                    print(f"  [SKIP] {g['id']} {g['title']} (--fast)")
                    continue
                mark = "PASS" if g["pass"] else "FAIL"
                print(f"  [{mark}] {g['id']} {g['title']}")
                if not g["pass"]:
                    print(f"         value = {g['value']}")
                    print(f"         threshold = {g['threshold']}")
            print("-" * 74)
            print(f"  {summary['passed']}/{summary['total'] - summary['skipped']} PASS"
                  + (f" (+{summary['skipped']} SKIP)" if summary['skipped'] else ""))
        return summary


# ════════════════════════════════════════════════════════════════════════════
# §7  TASKS T26..T29 AND CLI
# ════════════════════════════════════════════════════════════════════════════

def task_t26(fast: bool = False) -> str:
    """T26 — ROST: error dynamics, barriers, horizons, twin DNS."""
    dns = None if fast else Rost.dns_twin(N=32, t_end=2.0, seed_rel=1e-7)
    return Rost.report(dns)


def task_t27() -> str:
    """T27 — MERA: derived sigmas, proper scores, calibration diagnostics."""
    lines = ["MERA - statistical ensemble theory", "-" * 74]
    ds = Mera.derived_sigmas()
    lines.append(f"derived sigmas: sigma_CAPE = {ds['sigma_cape_lin']:.1f} J/kg "
                 f"(MC {ds['sigma_cape_mc']:.1f}, dev {ds['rel_dev_cape']:.1%})")
    lines.append(f"                sigma_D = {ds['sigma_d_lin']:.3f} cm "
                 f"(MC {ds['sigma_d_mc']:.3f}, dev {ds['rel_dev_d']:.1%})")
    for alpha, tag in ((1.0, "calibrated alpha=1"), (0.5, "under-dispersive alpha=0.5")):
        arc = Mera.synthetic_archive(alpha=alpha)
        rep = Mera.calibration_report(arc)
        m = rep["murphy"]
        lines.append(f"{tag}: B = {m['brier']:.4f} = REL {m['rel']:.4f} - "
                     f"RES {m['res']:.4f} + UNC {m['unc']:.4f}")
        lines.append(f"   BSS(climo 0.05, declared) = {rep['bss_vs_climo']:+.3f}  "
                     f"AUC = {rep['roc_auc']:.3f}  "
                     f"CRPS = {rep['crps_mean']:.4f}")
        lines.append(f"   Talagrand chi2/k = {rep['ranks']['chi2_over_k']:.2f}  "
                     f"spread/skill = {rep['spread_skill']['ratio']:.3f}")
        if rep["reliability_curve"]:
            pts = "  ".join(f"({p['f_k']:.2f}->{p['o_k']:.2f})"
                            for p in rep["reliability_curve"])
            lines.append(f"   reliability: {pts}")
    lines.append("CRPS definition residual (max over 24 cases, calibrated): "
                 f"{Mera.calibration_report(Mera.synthetic_archive())['crps_definition_max_residual']:.2e}")
    return "\n".join(lines)


def task_t28() -> str:
    """T28 — ANTIGRAD: decisions, value, radar, dose."""
    lines = ["ANTIGRAD - decision theory for anti-hail installations", "-" * 74]
    e = Antigrad.e_loss()
    ps = Antigrad.p_star()
    lines.append(f"kappa_eff = {Antigrad.KAPPA_EFF} (declared) => e_loss = 1-(1-k)^4 = {e:.4f}")
    lines.append(f"p* = C/(e*L) = {Antigrad.C_COST}/({e:.4f}*{Antigrad.L_LOSS}) = {ps:.4f}")
    dose = Antigrad.seeding_dose()
    lines.append(f"dose: n_seed collectors = {dose['n_seed_collectors_per_L']:.4f} 1/L "
                 f"({dose['n_seed_collectors_per_m3']:.1f} 1/m^3); "
                 f"operational window 1..10 1/L (declared)")
    vc = Antigrad.value_curve()
    v_max = max(vc, key=lambda r: r["value"])
    lines.append(f"value of the perfect forecast: V_max = {v_max['value']:.3f} at p = {v_max['p']:.2f}")
    iv = Antigrad.imperfect_value_curve(reliability_slope=0.85)
    iv_max = max(iv, key=lambda r: r["value"])
    lines.append(f"value of the imperfect forecast (slope 0.85): V_max = {iv_max['value']:.3f} "
                 f"at f = {iv_max['f']:.2f}")
    h_top = ZondLite.isotherm_height(-20.0, 24.0, 0.0072)
    scen = [("marginal cell", 28.0, h_top + 200.0),
            ("dangerous cell", 38.0, h_top + 1200.0),
            ("tall but weak", 28.0, h_top + 1200.0),
            ("strong core, low top", 38.0, h_top + 100.0)]
    lines.append(f"{'scenario':<24}{'Z(-6C)':>8}{'p_hat':>7}{'fire':>6}   radar")
    for name, z, top in scen:
        dec = Antigrad.decide(ps + 0.02 if z > 30 else ps - 0.02, z, top)
        lines.append(f"{name:<24}{z:>8.1f}{dec['p_hat']:>7.2f}"
                     f"{'YES' if dec['fire'] else 'no':>6}   "
                     f"Z_cr={Antigrad.Z_CR_DBZ:.0f}, top margin "
                     f"{dec['radar'].get('top_margin_m', 0):+.0f} m")
    return "\n".join(lines)


def task_t29() -> str:
    """T29 — the operational season: end-to-end Monte-Carlo."""
    s = Antigrad.season()
    lines = ["T29 - operational season (declared synthetic, seed 20260929)", "-" * 74]
    lines.append(f"days = {s['n_days']}, base rate = {s['base_rate']}, "
                 f"events = {s['n_events']}, firings = {s['n_fired']}")
    lines.append(f"p* = {s['p_star']:.4f}   e_loss = {s['e_loss']:.4f}")
    lines.append(f"cost with forecast    = {s['cost_with_forecast']:.1f}")
    lines.append(f"cost without forecast = {s['cost_without_forecast']:.1f}")
    lines.append(f"seasonal savings      = {s['savings']:.1f}  "
                 f"(V_season = {s['value_season']:.3f})")
    return "\n".join(lines)


TASKS = {
    "26": ("ROST error dynamics", task_t26, True),
    "27": ("MERA ensemble statistics", lambda: task_t27(), False),
    "28": ("ANTIGRAD decisions", lambda: task_t28(), False),
    "29": ("operational season", lambda: task_t29(), False),
}


def main(argv: List[str]) -> int:
    fast = "--fast" in argv
    if "--self-test" in argv:
        summ = Gates.run(fast=fast, verbose=True)
        return 0 if summ["failed"] == 0 else 1
    if "--task" in argv:
        i = argv.index("--task")
        which = argv[i + 1] if i + 1 < len(argv) else "all"
        if which in ("all", "fast"):
            for tid, (title, fn, uses_fast) in TASKS.items():
                print(f"╔═ T{tid} · {title}")
                print(fn(fast if uses_fast else False) if uses_fast else fn())
                print()
        elif which in TASKS:
            title, fn, uses_fast = TASKS[which]
            print(f"╔═ T{which} · {title}")
            print(fn(fast if uses_fast else False) if uses_fast else fn())
        else:
            print(f"unknown task {which}; available: all, fast, "
                  + ", ".join(TASKS))
            return 2
        return 0
    print(__doc__)
    print("usage: p6_predictability.py --self-test | --task all|fast|26|27|28|29"
          " [--fast]")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
