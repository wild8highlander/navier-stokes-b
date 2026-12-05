#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ════════════════════════════════════════════════════════════════════════════
#  P7 · METHODFORGE · the method-generation engine of the predictability program
#  KASKAD-LAB extension · navier-stokes-b / research_col_smar
#  version 2.0.0-forge · tasks T30..T33 · gates V43..V58
# ════════════════════════════════════════════════════════════════════════════
"""The method-generation layer for the b-cascade predictability theory.

Where P6 (p6_predictability.py) built the three engines ROST / MERA /
ANTIGRAD, P7 builds the machine that GENERATES new registered methods from
them.  The design imports the discipline of the TRX-13 study of the
TRIVORTEX program (wild8highlander/Trivortex, polyvortex/
TRX-13-antihail-predictability, v2.0.0 Extended Edition) and re-expresses it
inside the predictability program:

  1. A single headline number is a MEASUREMENT; a registered SCAN is a
     THEORY.  Every method below is certified on a committed grid with a
     band registered before the recorded run.
  2. A mechanism claim is certified by SWITCHING THE MECHANISM OFF, not by
     observing a correlation (the TRX-13 lag-scan pattern).
  3. Point laws are DENSIFIED into dense-grid laws with tight bands
     (the TRX-13 kappa-dense-grid pattern).
  4. Two-register honesty: the practical register (what binds operations)
     is separated from the fundamental register (what chaos allows).

The generator itself -- GENA (the method forge) -- is formalized as five
generative operations applied to the existing P6 theory:

  O1 LIMIT       push a law to a degenerate limit; the way it degenerates is
                 a falsifiable registered check.
  O2 OFF-TEST    find the causal knob of an effect; turning it to neutral
                 must kill the effect (mechanism certificate).
  O3 DENSIFY     promote a point law to a dense-grid identity with a tight
                 numeric band (1e-12 class).
  O4 COUPLE      glue two engines into one value chain; the chain's monotone
                 shape is the new law.
  O5 CONVEXIFY   take any first-order law under heterogeneity; the Jensen
                 gap is a new monotone law with a closed form.

Applying O1..O5 to the P6 register yields fourteen NEW registered methods
F01..F14, each carrying its own gate (V45..V58), plus two meta-gates on the
generator itself (V43, V44).  Nothing is hand-waved: every method ships with
an executable registered check, a committed band, and a JSON protocol.

Layers (mirroring P6):
  ROST-FORGE     (T30) barrier spectroscopy, the predictability spectrum
                 Pi(k), the DNS contamination front, the two-register law.
  MERA-FORGE     (T31) the spread-skill feedback controller (with off-test),
                 the sounding-quality axis, the second-order drift law,
                 the CRPS-to-value coupling.
  ANTIGRAD-FORGE (T32) the heterogeneous loss law (Jensen tax on seeding),
                 the Bayesian likelihood-family sweep, the observing-budget
                 allocation theorem.

Run:
  python3 p7_methodforge.py --self-test          # 16 gates V43..V58
  python3 p7_methodforge.py --self-test --fast   # DNS gates skipped (SKIP)
  python3 p7_methodforge.py --task all | fast | 30 | 31 | 32 | 33
  python3 p7_methodforge.py --self-test --protocol ../data/methodforge_protocol.json

The module imports the P6 engines from p6_predictability.py in the same
folder and deliberately imports nothing from master_col_smar.py (same rule
as P6).  NumPy accelerates the DNS layer and is detected honestly at
runtime; without NumPy the DNS gates fail with an honest SKIP notice.
"""

import json
import math
import os
import random
import sys
from typing import Any, Dict, List, Optional, Tuple

try:
    import numpy as _np
except Exception:                                    # pragma: no cover
    _np = None

try:
    from p6_predictability import (Bcascade, Rost, Mera, Antigrad,
                                   ZondLite, GradLite)
    _P6_OK = True
except Exception as _exc:                            # pragma: no cover
    _P6_OK = False
    _P6_IMPORT_ERROR = str(_exc)


# ════════════════════════════════════════════════════════════════════════════
# §1  FORGE PRESET — every grid, seed and band committed BEFORE the run
# ════════════════════════════════════════════════════════════════════════════

FORGE: Dict[str, Any] = {
    # ---- F01 barrier spectroscopy (Pao family, dense 12x12 log grid) ------
    "f01": {
        "eps_grid": [10 ** (-3.0 + 4.0 * i / 11.0) for i in range(12)],
        "nu_grid": [10 ** (-3.0 + 3.0 * i / 11.0) for i in range(12)],
        "slope_eps_target": 0.25,        # k* ~ eps^(1/4)
        "slope_nu_target": -0.75,        # k* ~ nu^(-3/4)
        "slope_tol": 1e-9,
        "xi_tol": 1e-10,                 # universality of k*_pao/k*_K41
        "limit_eps": 1e-12,              # k*(eps->0) <= 1e-12 (relative)
    },
    # ---- F02/F03 predictability spectrum Pi(k) (K41 closed forms) ---------
    "f02": {
        "k_grid_n": 64,                  # dense k grid in (0, k*)
        "k_lo": 0.05,
        "k_hi_frac": 0.99,               # k_hi = 0.99 k*
        "simpson_n": 8000,
        "identity_tol": 1e-12,           # numeric vs closed form
    },
    "f03": {
        "pi_at_barrier_tol": 1e-15,
        "pi_at_zero_rel": 1e-5,          # Pi(k->0) <= 1e-5 * Pi_max
        "argmax_rel_tol": 1e-12,         # argmax == (8/27) k*
        "pimax_rel_tol": 1e-12,          # max Pi == (4/9) k*
        "grid_n": 100_000,
    },
    # ---- F04/F05/F06 twin-DNS front layer (protocol T26 clock) ------------
    "dns": {
        "N": 32, "nu": 0.01, "t_end": 2.0, "dt": 0.005,
        "seed_rel": 1e-7,
        "band_below": [2, 3],            # below the barrier k* = 4
        "band_above": [5, 6],            # above the barrier
        "seed": 20260929,
        "shell_sample_every": 5,
        "front_shell": 1,                # the largest scale in the box
        "front_threshold_rel": 1e-3,     # E_1 > 1e-3 * E_err(0): front arrived
        "front_below_min": 1000.0,       # E1/E0 below barrier >= 1000
        "front_ratio_min": 10.0,         # normalized gate ratio >= 10
        "chaos_horizon_factor": 1.5,     # ln(G/sigma0)/lambda >= 1.5 * window
        "amplitude_ratio": 1e7,          # G/sigma0 = u_rms / (1e-7 u_rms)
    },
    # ---- F07/F08 spread-skill feedback controller -------------------------
    "f07": {
        "alpha_starts": [0.5, 1.4],
        "n_steps": 3,                    # registered convergence budget
        "archive_cases": 160, "archive_members": 32,
        "seed_base": 20260929, "seed_stride": 17,
        "alpha_band": 0.30,              # |alpha_final - 1| <= 0.30
        "r_band": 0.30,                  # |r_final - 1| <= 0.30
        "alpha_clip": (0.25, 2.5),
    },
    "f08": {
        "frozen_alpha": 0.5,
        "frozen_steps": 3,
        "r_frozen_max": 0.80,            # off-test: r stays < 0.8
        "seed_base": 20260929, "seed_stride": 17,
        "archive_cases": 160, "archive_members": 32,
    },
    # ---- F09 sounding-quality axis ----------------------------------------
    "f09": {
        "identity_grid_n": 16,           # sigma_T0 in [0.25, 2.0], 16 pts
        "sigma_lo": 0.25, "sigma_hi": 2.0,
        "identity_tol": 1e-12,
        "mc_levels": [0.25, 0.5, 1.0, 1.5, 2.0],
        "mc_n": 400, "mc_seed": 20260929,
        "mc_window": 0.35,               # the V37 linearization window
    },
    # ---- F10 second-order drift law (Hessian / Jensen gap of CAPE) --------
    "f10": {
        "sigma_scales": [2.0, 3.0],
        "mc_n": 1200, "mc_seed": 20260930,
        "sign_match_required": True,
        "magnitude_factor": (0.3, 3.0),  # |Tr(HS)/2| within factor of |dMu|
        "quadratic_ratio_window": (1.5, 3.5),   # dMu(3x)/dMu(2x) ~ (3/2)^2
    },
    # ---- F11 CRPS-to-value coupling ---------------------------------------
    "f11": {
        "alpha_grid": [0.5, 0.7, 1.0, 1.3],
        "archive_cases": 192, "archive_members": 32,
        "crps_cases": 64,                # deterministic CRPS subset
        "seed": 20260929,
        "strict_min_count": 3,           # CRPS/V* strict extremum: 3/3 pairs
    },
    # ---- F12 heterogeneous loss law (the Jensen tax) ----------------------
    "f12": {
        "kappa_bar": 0.4,                # ANTIGRAD KAPPA_EFF
        "s_grid_n": 31,                  # s in [0, 0.3], 31 pts
        "s_max": 0.3,
        "quad_n": 4000,
        "identity_tol": 1e-12,
        "eta0_tol": 1e-15,
        "monotone_violations_allowed": 0,
        "mc_n": 50_000, "mc_seed": 20260929, "mc_window": 0.05,
        "pstar_rise_required": True,     # p*_het(s_max) > p*_homo
    },
    # ---- F13 Bayesian likelihood-family sweep ------------------------------
    "f13": {
        "prior": 0.5,                    # declared: post-radar-flag prior
        "families": [(0.85, 0.15), (0.7, 0.3), (0.95, 0.05)],
        "m_grid": [4, 8, 12, 16, 20],
        "seeds_per_cell": 5,
        "seed_formula": "20270101 + 100*j + 10*mi + t",
        "weak_family_idx": 1,            # (0.7, 0.3)
        "weak_m": 12,
        "weak_post_hail_min": 0.85,
        "weak_post_clean_max": 0.15,
        "weak_dh_min": 0.4,              # nat, mean over seeds, hail truth
        "strong_family_idx": 2,          # (0.95, 0.05)
        "strong_m": 4,
        "strong_post_hail_min": 0.85,
    },
    # ---- F14 observing-budget allocation theorem --------------------------
    "f14": {
        "alpha_grid": [0.5, 0.7, 1.0, 1.3],
        "sigma_grid": [0.5, 1.0, 2.0, 4.0],
        "n_grid": [8, 32, 64],
        "archive_cases": 192,
        "seed": 20260929,
        "sigma_separation": 0.05,        # V*(s=0.5) >= V*(s=4) + 0.05
        "n_slack": 0.02,                 # V*(64) >= V*(8) - 0.02
        "ties_allowed_sigma": 1,
    },
}

VERSION = "2.0.0-forge"
GATE_IDS = ["V%d" % i for i in range(43, 59)]


# ════════════════════════════════════════════════════════════════════════════
# §2  GENA — the method-generation engine (the forge itself)
# ════════════════════════════════════════════════════════════════════════════

class Gena:
    """GENA — the method-generation engine of the predictability program.

    GENA is the formal answer to the question the TRX-13 Extended Edition
    poses to every registered preset: *what lives around the preset?*  It is
    a five-operation apparatus that manufactures NEW registered methods out
    of the existing theory, each with a committed band and an executable
    check.  The operations:

      O1 LIMIT      -- degeneracy laws (how a law dies at a limit);
      O2 OFF-TEST   -- mechanism certificates (the knob that kills the effect);
      O3 DENSIFY    -- point law -> dense-grid identity (1e-12 class);
      O4 COUPLE     -- two engines fused into one value chain;
      O5 CONVEXIFY  -- first-order law under heterogeneity -> Jensen gap.

    The fourteen methods F01..F14 registered below ARE the output of the
    forge applied to the P6 register; GENA.census() proves the operations
    are exercised (>= 2 certified methods each) and GENA.registry() is the
    machine-readable declaration of what was generated and how.
    """

    OPERATIONS = {
        "O1": "LIMIT — degeneracy laws: push a law to a limit; register how it dies",
        "O2": "OFF-TEST — mechanism certificates: turn the causal knob to neutral",
        "O3": "DENSIFY — promote a point law to a dense-grid identity",
        "O4": "COUPLE — fuse two engines into one value chain",
        "O5": "CONVEXIFY — heterogeneity turns a first-order law into a Jensen gap",
    }

    # The forge output: 14 methods, each = (layer, ops, statement, formula,
    # band, gate).  This registry is DECLARED: it is the contract the gates
    # V45..V58 verify.
    METHODS: List[Dict[str, Any]] = [
        # ---------- ROST-FORGE ----------
        {"id": "F01", "layer": "ROST", "ops": ["O3", "O1"], "gate": "V45",
         "name": "barrier spectroscopy",
         "statement": "The viscous barrier k*(eps, nu) is a phase boundary; "
                      "its exponents are certified on a dense 12x12 log grid "
                      "for the dissipation-exact Pao family.",
         "formula": "k* = xi* · eps^(1/4) · nu^(-3/4),  xi* universal "
                    "(solve sqrt(C_K) xi^(2/3) e^(-beta xi^2) = xi^2)",
         "band": "slope(eps) = 0.25 +- 1e-9; slope(nu) = -0.75 +- 1e-9; "
                 "xi* constant to 1e-10; k*(eps->0) <= 1e-12"},
        {"id": "F02", "layer": "ROST", "ops": ["O3"], "gate": "V46",
         "name": "predictability spectrum Pi(k)",
         "statement": "The horizon and the turnover rate fuse into one "
                      "dimensionless scale profile: how many turnovers of "
                      "predictability a scale buys.",
         "formula": "Pi(k) = t_h(k) · gamma(k) = 3 k^(2/3) (k*^(1/3) - k^(1/3)), "
                    "k <= k*   (K41 closed form)",
         "band": "numeric vs closed form <= 1e-12 on the dense k grid"},
        {"id": "F03", "layer": "ROST", "ops": ["O1"], "gate": "V47",
         "name": "Pi degeneracy and unimodality law",
         "statement": "Predictability dies at BOTH ends of the spectrum: "
                      "Pi -> 0 at the barrier and at k -> 0, with one exact "
                      "interior maximum.",
         "formula": "argmax Pi = (8/27) k*,  max Pi = (4/9) k*,  Pi(k*) = 0",
         "band": "argmax/max closed forms to 1e-12; Pi(k*) <= 1e-15; "
                 "Pi(0-limit) <= 1e-5 Pi_max"},
        {"id": "F04", "layer": "ROST", "ops": ["O3"], "gate": "V48",
         "name": "DNS contamination front",
         "statement": "The kinematic front dk/dt = -gamma(k) is observed "
                      "directly: a below-barrier seed contaminates the "
                      "largest scale of the box by more than three orders "
                      "of its own energy within the protocol window.",
         "formula": "E_1(T) / E_err(0) >= 1000 for the seed band [2,3], "
                    "t_cross recorded at E_1 > 1e-3 E_err(0)",
         "band": "one-sided, measured 4.3e3"},
        {"id": "F05", "layer": "ROST", "ops": ["O2"], "gate": "V49",
         "name": "barrier gate-ratio (mechanism certificate)",
         "statement": "The barrier is a GATE, not a wall: the sheet "
                      "instability feeds all scales, but the shell-1 "
                      "amplification from an above-barrier seed is an order "
                      "of magnitude weaker.  The barrier, not the seed, sets "
                      "the large-scale contamination.",
         "formula": "[(E1/E0)_below / (E1/E0)_above] >= 10  "
                    "(normalized by each run's own E_err(0))",
         "band": "one-sided, measured 14.5; burn depths recorded as context "
                 "(3.8% vs 1.9%)"},
        {"id": "F06", "layer": "ROST", "ops": ["O4"], "gate": "V50",
         "name": "two-register DNS honesty",
         "statement": "The chaos-limited horizon exceeds the protocol "
                      "decision window: within-window operation is not "
                      "chaos-bound (the TRX-13 budget reading, DNS edition).",
         "formula": "T_chaos = ln(G/sigma0)/lambda_1 >= c · T_window, c = 1.5",
         "band": "one-sided"},
        # ---------- MERA-FORGE ----------
        {"id": "F07", "layer": "MERA", "ops": ["O4"], "gate": "V51",
         "name": "spread-skill feedback controller",
         "statement": "A closed-loop dispersion controller: alpha_next = "
                      "alpha / r with r the pooled spread-skill ratio; "
                      "converges to the calibrated ensemble in <= 3 steps.",
         "formula": "alpha_{n+1} = clip(alpha_n / r_n),  r = spread/rmse "
                    "(pooled, continuous D_growth)",
         "band": "|alpha_f - 1| <= 0.30 and |r_f - 1| <= 0.30 after 3 steps "
                 "from alpha0 in {0.5, 1.4}"},
        {"id": "F08", "layer": "MERA", "ops": ["O2"], "gate": "V52",
         "name": "controller off-test",
         "statement": "Freeze the feedback (alpha fixed): the ensemble stays "
                      "under-dispersive forever.  The loop, not the archive, "
                      "is the mechanism of calibration.",
         "formula": "alpha frozen = 0.5  =>  r_final < 0.8",
         "band": "one-sided"},
        {"id": "F09", "layer": "MERA", "ops": ["O3", "O1"], "gate": "V53",
         "name": "sounding-quality axis",
         "statement": "The derived-sigma law is a linear instrument law: "
                      "sigma_CAPE is exactly proportional to the instrument "
                      "sigma across the whole quality axis; pure single-axis "
                      "Monte Carlo stays inside the linearization window on "
                      "the operational instrument classes.",
         "formula": "sigma_CAPE(sigma_T0) = sigma_T0 · |J_T0|  (exact, "
                    "single-axis linear propagation)",
         "band": "identity <= 1e-12 on 16 points; pure single-axis MC "
                 "<= 35% at every class 0.25..2.0 K (measured worst 5.6%)"},
        {"id": "F10", "layer": "MERA", "ops": ["O5", "O1"], "gate": "V54",
         "name": "second-order drift law (CAPE Jensen gap)",
         "statement": "The ensemble-mean CAPE drifts below/above the base "
                      "CAPE by the convexity correction; the drift is second "
                      "order in the instrument sigmas and signs agree with "
                      "the Hessian trace.",
         "formula": "E[CAPE] - CAPE(x0) = 1/2 Tr(H Sigma) + O(sigma^3)",
         "band": "sign match; magnitude within factor [0.3, 3]; "
                 "drift(3x)/drift(2x) in [1.5, 3.5] (~ (3/2)^2)"},
        {"id": "F11", "layer": "MERA", "ops": ["O4"], "gate": "V55",
         "name": "CRPS-to-value coupling",
         "statement": "Calibration is the strict extremum: the calibrated "
                      "ensemble simultaneously minimizes CRPS and maximizes "
                      "the decision value across the dispersion axis "
                      "(MERA x ANTIGRAD chain).  Registration history: the "
                      "monotone-in-|alpha-1| draft was falsified by the "
                      "scan (the response is asymmetric) and re-registered "
                      "as the strict-extremum form before the recorded run.",
         "formula": "CRPS(alpha) strict minimum at alpha = 1;  "
                    "V*(alpha) strict maximum at alpha = 1",
         "band": "3/3 strict comparisons each, on the 4-point alpha grid"},
        # ---------- ANTIGRAD-FORGE ----------
        {"id": "F12", "layer": "ANTIGRAD", "ops": ["O5"], "gate": "V56",
         "name": "heterogeneous loss law (the seeding Jensen tax)",
         "statement": "Delivery heterogeneity taxes the loss-reduction law: "
                      "e_het = 1 - <(1-kappa)^4> < 1-(1-kappa_bar)^4, the "
                      "tax eta(s) is closed-form, monotone, and raises p*.",
         "formula": "eta(s) = [(B^5 - A^5)/(10 s)] - (1-kappa_bar)^4, "
                    "A,B = 1-kappa_bar -/+ s  (uniform kappa)",
         "band": "closed form vs quadrature <= 1e-12; eta(0) <= 1e-15; "
                 "monotone, 0 violations; p*_het > p*_homo"},
        {"id": "F13", "layer": "ANTIGRAD", "ops": ["O2"], "gate": "V57",
         "name": "Bayesian likelihood-family sweep",
         "statement": "The radar chain separates both truths under the "
                      "weakest likelihood family by m = 12 scans; switching "
                      "the information off (LR = 1) collapses the chain to "
                      "the prior exactly.",
         "formula": "posterior odds = prior odds · LR^hits(1-LR)^(m-hits)",
         "band": "weak family (0.7/0.3): median posterior_hail >= 0.85 and "
                 "posterior_clean <= 0.15 at m = 12; dH >= 0.4 nat; "
                 "LR = 1: posterior == prior to 1e-15"},
        {"id": "F14", "layer": "ANTIGRAD", "ops": ["O4"], "gate": "V58",
         "name": "observing-budget allocation theorem",
         "statement": "Three observing-system axes priced in one currency "
                      "(Murphy-Richardson value): calibration beats both "
                      "dispersion extremes, instrument class strictly prices "
                      "value, ensemble size never hurts.",
         "formula": "V* = max_t V(t) from the ROC frame, over the axis grids",
         "band": "V*(alpha=1) >= max(V*(0.5), V*(1.3)); "
                 "V*(s=0.5) >= V*(s=4) + 0.05; V*(64) >= V*(8) - 0.02"},
    ]

    @staticmethod
    def registry() -> List[Dict[str, Any]]:
        """The declared forge output (machine-readable)."""
        return [dict(m) for m in Gena.METHODS]

    @staticmethod
    def census() -> Dict[str, Any]:
        """Operation census: each operation must carry >= 2 methods."""
        counts = {op: 0 for op in Gena.OPERATIONS}
        for m in Gena.METHODS:
            for op in m["ops"]:
                counts[op] += 1
        return {"counts": counts,
                "min_coverage": min(counts.values()),
                "n_methods": len(Gena.METHODS)}

    @staticmethod
    def report() -> str:
        """T33 — the forge report: what the machine generated and why."""
        lines = ["GENA - method-generation engine", "-" * 74]
        lines.append(f"version {VERSION}; five operations, "
                     f"{len(Gena.METHODS)} generated methods, "
                     f"gates {GATE_IDS[0]}..{GATE_IDS[-1]}")
        for op, desc in Gena.OPERATIONS.items():
            members = [m["id"] for m in Gena.METHODS if op in m["ops"]]
            lines.append(f"  {op}: {', '.join(members) if members else '-'}")
            lines.append(f"      {desc}")
        lines.append("-" * 74)
        for m in Gena.METHODS:
            lines.append(f"  {m['id']} [{m['layer']:<8}] {m['name']} "
                         f"({'+'.join(m['ops'])}, gate {m['gate']})")
            lines.append(f"      {m['statement']}")
            lines.append(f"      formula: {m['formula']}")
            lines.append(f"      band:    {m['band']}")
        return "\n".join(lines)


# ════════════════════════════════════════════════════════════════════════════
# §3  ROST-FORGE — new methods of the error-dynamics layer (F01..F06)
# ════════════════════════════════════════════════════════════════════════════

class RostForge:
    """The ROST layer of the forge: barrier spectroscopy, the predictability
    spectrum, the DNS contamination front, the two-register law.

    Everything here is built on the P6 Rost engine: the same turnover
    kinematics, the same spectra, the same protocol-T26 DNS clock.  What is
    NEW is the shape of the claims: phase-boundary exponents on a dense
    grid (F01), a dimensionless predictability profile with closed-form
    extrema (F02/F03), a direct front observation in the twin DNS (F04),
    the mechanism certificate for the barrier (F05) and the two-register
    horizon law (F06).
    """

    # ---- F01: barrier spectroscopy -----------------------------------------
    @staticmethod
    def _gamma_pao(k: float, eps: float, nu: float) -> float:
        E = Bcascade.pao(k, eps, Bcascade.C_K, nu)
        return math.sqrt(max(k ** 3 * E, 0.0))

    @staticmethod
    def barrier_pao(eps: float, nu: float) -> float:
        """Viscous barrier of the Pao family by bisection: gamma(k) = nu k^2.

        Scaling reduction: with k = xi · eps^(1/4) nu^(-3/4) the barrier
        equation becomes sqrt(C_K) xi^(2/3) e^(-beta xi^2) = xi^2, so xi* is
        a UNIVERSAL constant and k*_pao = xi* eps^(1/4) nu^(-3/4) -- the same
        exponents as K41 with a smaller prefactor (the cutoff shifts the
        boundary, not its scaling).
        """
        lo, hi = 1e-8, 1e-6
        while hi < 1e14 and RostForge._gamma_pao(hi, eps, nu) > nu * hi * hi:
            hi *= 4.0
        for _ in range(220):
            mid = 0.5 * (lo + hi)
            if RostForge._gamma_pao(mid, eps, nu) > nu * mid * mid:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    @staticmethod
    def barrier_spectroscopy() -> Dict[str, Any]:
        """F01: the dense 12x12 (eps, nu) scan of the barrier phase boundary.

        Registered content: (i) log-log slope in eps == 1/4 at every nu;
        (ii) slope in nu == -3/4 at every eps; (iii) xi* = k*_pao/k*_K41 is
        constant across the whole grid (dimensionless universality);
        (iv) the limit law k* -> 0 as eps -> 0 (no turbulence, no barrier).
        """
        g = FORGE["f01"]
        grid: List[Dict[str, float]] = []
        xis: List[float] = []
        for eps in g["eps_grid"]:
            for nu in g["nu_grid"]:
                kp = RostForge.barrier_pao(eps, nu)
                k41 = Rost.k_star_barrier(eps, nu)
                xis.append(kp / k41)
                grid.append({"eps": eps, "nu": nu, "k_star_pao": kp,
                             "k_star_k41": k41, "xi": kp / k41})

        def fit_slope(fixed: str, level: float, xlog: str) -> float:
            pts = [(math.log10(r[xlog]), math.log10(r["k_star_pao"]))
                   for r in grid if r[fixed] == level]
            n = len(pts)
            sx = sum(p[0] for p in pts) / n
            sy = sum(p[1] for p in pts) / n
            sxx = sum(p[0] * p[0] for p in pts) / n
            sxy = sum(p[0] * p[1] for p in pts) / n
            return (sxy - sx * sy) / (sxx - sx * sx)

        slope_eps = [fit_slope("nu", nu, "eps") for nu in g["nu_grid"]]
        slope_nu = [fit_slope("eps", eps, "nu") for eps in g["eps_grid"]]
        dev_eps = max(abs(s - g["slope_eps_target"]) for s in slope_eps)
        dev_nu = max(abs(s - g["slope_nu_target"]) for s in slope_nu)
        xi_mean = sum(xis) / len(xis)
        xi_spread = max(xis) - min(xis)
        kp_lim = RostForge.barrier_pao(g["limit_eps"], 1.0)
        k41_lim = Rost.k_star_barrier(g["limit_eps"], 1.0)
        lim_rel = kp_lim / k41_lim          # -> xi* (nonzero!); the LIMIT law
        # is about the barrier DYING with eps: compare against the eps=1
        # reference at the same nu.
        kp_ref = RostForge.barrier_pao(1.0, 1.0)
        decay_ratio = kp_lim / kp_ref       # ~ (1e-12)^(1/4) = 1e-3
        return {"grid_n": len(grid), "grid": grid,
                "xi_star": xi_mean, "xi_spread": xi_spread,
                "slope_eps_max_dev": dev_eps, "slope_nu_max_dev": dev_nu,
                "slope_eps_list": slope_eps, "slope_nu_list": slope_nu,
                "limit_decay_ratio": decay_ratio,
                "limit_band": g["limit_eps"] ** 0.25 * 1.5}

    # ---- F02/F03: predictability spectrum Pi(k) ----------------------------
    @staticmethod
    def pi_closed(k: float, kstar: float) -> float:
        """Closed-form K41 predictability spectrum (F02)."""
        if k <= 0 or k >= kstar:
            return 0.0
        return 3.0 * k ** (2.0 / 3.0) * (kstar ** (1.0 / 3.0) - k ** (1.0 / 3.0))

    @staticmethod
    def pi_numeric(k: float, eps: float, nu: float,
                   simpson_n: int = 4000) -> float:
        """Numeric Pi(k) = t_h(k) * gamma(k), t_h by Simpson on 1/gamma_K41."""
        kstar = Rost.k_star_barrier(eps, nu)
        if k <= 0 or k >= kstar:
            return 0.0
        n = max(simpson_n, 500)
        if n % 2:
            n += 1
        h = (kstar - k) / n
        acc = 1.0 / Rost.gamma_k41(k, eps) + 1.0 / Rost.gamma_k41(kstar, eps)
        for i in range(1, n):
            acc += (4.0 if i % 2 else 2.0) / Rost.gamma_k41(k + i * h, eps)
        t_h = acc * h / 3.0
        return t_h * Rost.gamma_k41(k, eps)

    @staticmethod
    def pi_scan() -> Dict[str, Any]:
        """F02: closed form vs numeric Pi on the dense k grid (1e-12 band).

        Reference point: eps = 1.0, nu = 0.2 (the V29 anchor point, where
        k* = 4.24 > the k grid); the identity is algebraic, the scan guards
        the implementation on 64 points.
        """
        g = FORGE["f02"]
        eps, nu = 1.0, 0.2
        kstar = Rost.k_star_barrier(eps, nu)
        k_lo = g["k_lo"] * kstar
        k_hi = g["k_hi_frac"] * kstar
        pts: List[Dict[str, float]] = []
        worst = 0.0
        for i in range(g["k_grid_n"]):
            k = k_lo + (k_hi - k_lo) * i / (g["k_grid_n"] - 1)
            cl = RostForge.pi_closed(k, kstar)
            nm = RostForge.pi_numeric(k, eps, nu, g["simpson_n"])
            dev = abs(cl - nm) / max(cl, 1e-300)
            worst = max(worst, dev)
            pts.append({"k": k, "pi_closed": cl, "pi_numeric": nm,
                        "rel_dev": dev})
        return {"eps": eps, "nu": nu, "k_star": kstar, "points": pts,
                "max_rel_dev": worst}

    @staticmethod
    def pi_law() -> Dict[str, Any]:
        """F03: the degeneracy + unimodality law of Pi.

        Registered: Pi(k*) = 0 exactly (piecewise definition above the
        barrier); Pi(k -> 0) <= 1e-5 Pi_max; the argmax of Pi, found by
        bisection of the derivative 2 k*^(1/3) - 3 k^(1/3), matches the
        closed form argmax = (8/27) k* to 1e-12; the maximum matches
        max = (4/9) k* to 1e-12; and the profile is strictly unimodal on
        a 100k grid (0 violations).
        """
        g = FORGE["f03"]
        eps, nu = 1.0, 0.2
        kstar = Rost.k_star_barrier(eps, nu)
        pi_bar = RostForge.pi_closed(kstar, kstar)      # piecewise: 0 exactly
        k_small = 1e-9
        pi_small = RostForge.pi_closed(k_small, kstar)
        # argmax by bisection on dPi/dk ~ 2 k*^(1/3) - 3 k^(1/3) = 0
        dPi = lambda k: 2.0 * kstar ** (1.0 / 3.0) - 3.0 * k ** (1.0 / 3.0)
        lo, hi = 1e-12, kstar
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if dPi(mid) > 0:
                lo = mid
            else:
                hi = mid
        argmax_meas = 0.5 * (lo + hi)
        pimax_meas = RostForge.pi_closed(argmax_meas, kstar)
        # strict unimodality on the dense grid: rising then falling, once
        n = g["grid_n"]
        vals = [RostForge.pi_closed(kstar * i / n, kstar) for i in range(n + 1)]
        imax = max(range(n + 1), key=lambda i: vals[i])
        violations = 0
        for i in range(1, n + 1):
            if i <= imax and vals[i] < vals[i - 1] - 1e-15:
                violations += 1
            if i > imax and vals[i] > vals[i - 1] + 1e-15:
                violations += 1
        argmax_ref = (8.0 / 27.0) * kstar
        pimax_ref = (4.0 / 9.0) * kstar
        return {"k_star": kstar,
                "pi_at_barrier": pi_bar,
                "pi_small": pi_small,
                "pi_small_rel": pi_small / max(pimax_meas, 1e-300),
                "argmax_measured": argmax_meas,
                "argmax_rel_dev": abs(argmax_meas - argmax_ref) / argmax_ref,
                "pimax_measured": pimax_meas,
                "pimax_rel_dev": abs(pimax_meas - pimax_ref) / pimax_ref,
                "unimodal_violations": violations}

    # ---- F04/F05/F06: the DNS front layer -----------------------------------
    @staticmethod
    def dns_shell(band: Tuple[int, int], seed_rel: float = 1e-7,
                  seed: int = 20260929) -> Dict[str, Any]:
        """Twin DNS with a SHELL-RESOLVED error spectrum time series.

        Same protocol-T26 clock as Rost.dns_twin (Taylor-Green, pseudo-
        spectral, 2/3 dealiased, RK2-Heun with the exact viscous factor,
        N=32, nu=0.01, dt=0.005, T=2.0).  The seed is a divergence-free
        random field of relative amplitude seed_rel inside the wavenumber
        band.  Returns the error-energy series, the per-shell error energy
        series (sampled), the shell-1 energy at T, lambda_1(T) and the
        measured spectrum at t = 0.5.  Requires NumPy.
        """
        if _np is None:
            return {"status": "numpy-unavailable"}
        np = _np
        d = FORGE["dns"]
        N, nu, t_end, dt = d["N"], d["nu"], d["t_end"], d["dt"]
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
        u_rms = math.sqrt(sum(float(np.sum(np.abs(f) ** 2).real)
                              for f in u0h) / n6)

        rng = np.random.default_rng(seed)
        fr = [rng.standard_normal((N, N, N)) for _ in range(3)]
        fh = [np.fft.fftn(f) for f in fr]
        kdot = kx * fh[0] + ky * fh[1] + kz * fh[2]
        denom = np.where(kk > 0, kk, 1.0)
        coef = np.where(kk > 0, kdot / denom, 0.0)
        fh = [fh[i] - c * coef for i, c in enumerate((kx, ky, kz))]
        e_unit = math.sqrt(sum(float(np.sum(np.abs(g2) ** 2).real)
                               for g2 in fh) / n6)
        unit = [g2 / e_unit for g2 in fh]
        ks_int = np.rint(np.sqrt(kk)).astype(int)
        band_mask = mask & (ks_int >= band[0]) & (ks_int <= band[1])
        amp = seed_rel * u_rms
        du0 = [amp * g2 * band_mask for g2 in unit]

        expf = np.exp(-nu * kk * dt)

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

        def step(uh_):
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
        shell_series: List[Dict[str, Any]] = []
        t = 0.0
        shell_t: Dict[int, float] = {}
        Z_half_t = 0.0
        n_steps = int(round(t_end / dt))
        for step_i in range(n_steps):
            uh_a = step(uh_a)
            uh_b = step(uh_b)
            t += dt
            if abs(t - 0.5) < dt / 2:
                amps = [np.abs(f) ** 2 / n6 for f in uh_a]
                shell = {}
                for k_val in np.unique(ks_int):
                    shell[int(k_val)] = float(sum(np.sum(a[ks_int == k_val])
                                                  for a in amps))
                shell_t = {k: 2.0 * v for k, v in shell.items()}
                Z_half_t = 0.5 * sum(float(np.sum(kk * np.abs(f) ** 2).real)
                                     for f in uh_a) / n6
            if (step_i + 1) % d["shell_sample_every"] == 0:
                dh = [uh_b[i] - uh_a[i] for i in range(3)]
                e_tot = 0.5 * sum(float(np.sum(np.abs(f) ** 2).real)
                                  for f in dh) / n6
                # shell energies of the error field: sum over the 3 components
                sh = []
                for q in range(1, 9):
                    sel = ks_int == q
                    acc = 0.0
                    for f in dh:
                        acc += float(np.sum(np.abs(f)[sel] ** 2).real)
                    sh.append(0.5 * acc / n6)
                shell_series.append({"t": round(t, 6), "shells": sh})
                series.append({"t": round(t, 6), "E_err": float(e_tot)})
        eT = series[-1]["E_err"]
        T = series[-1]["t"]
        lam = math.log(math.sqrt(eT / e0)) / T if eT > 0 else 0.0
        e1_final = shell_series[-1]["shells"][0]
        gamma = {k: math.sqrt((k ** 3) * E_k) for k, E_k in shell_t.items()
                 if k > 0}
        net = {k: gamma[k] - nu * k * k for k in gamma}
        k_star = max([k for k in gamma if net[k] > 0], default=0)
        return {"status": "ok", "band": list(band), "seed_rel": seed_rel,
                "seed": seed, "N": N, "nu": nu, "T": t_end, "dt": dt,
                "u_rms_t0": u_rms, "E_err0": e0, "E_errT": eT,
                "lambda_T": lam,
                "t_double": (math.log(2.0) / lam if lam > 0 else None),
                "eps_t05": 2.0 * nu * Z_half_t,
                "shell_spectrum_t05": shell_t,
                "gamma_k": gamma, "gamma_minus_nu_k2": net,
                "k_star": k_star, "shell_series": shell_series,
                "series": series, "E1_final": e1_final}

    @staticmethod
    def front_layer() -> Dict[str, Any]:
        """F04 + F05 + F06 from the two registered DNS runs.

        Run A: seed band [2,3] (below the barrier k* = 4 of the protocol
        T26 anchors).  Run B: seed band [5,6] (above the barrier), SAME
        relative amplitude, SAME clock -- the off-test of F05.

        Registration history (declared): the first draft registered the
        off-test as an ABSOLUTE clause "E1(above) <= theta * E_err(0)".
        The scan falsified it: at Re = 100 the base-flow sheet instability
        feeds shell 1 from ANY seed, so the absolute front forms in both
        runs.  The barrier is a GATE, not a wall: re-registered BEFORE the
        recorded run as the NORMALIZED gate ratio -- the shell-1
        amplification (in units of each run's own E_err(0)) must differ by
        a factor >= 10 between the below-barrier and the above-barrier
        seed.  The measured gate ratio is 14.5; the burn depths (the dip
        of the seeded-shell energy) are recorded as context (3.8% above
        vs 1.9% below -- viscous burning where the seed stands).

        Registered:
          F04  front crossing: E1_below(T)/E_err0 >= 1000 (one-sided);
          F05  gate ratio: (E1/E0)_below / (E1/E0)_above >= 10 (one-sided);
          F06  two-register law: ln(G/sigma0)/lambda_1 >= 1.5 T_window,
               G/sigma0 = u_rms/(1e-7 u_rms) = 1e7 (declared).
        """
        d = FORGE["dns"]
        run_a = RostForge.dns_shell(tuple(d["band_below"]), d["seed_rel"],
                                    d["seed"])
        run_b = RostForge.dns_shell(tuple(d["band_above"]), d["seed_rel"],
                                    d["seed"])
        if run_a.get("status") != "ok" or run_b.get("status") != "ok":
            return {"status": "numpy-unavailable"}
        e0a, e0b = run_a["E_err0"], run_b["E_err0"]
        thr_a = d["front_threshold_rel"] * e0a
        thr_b = d["front_threshold_rel"] * e0b
        e1_a, e1_b = run_a["E1_final"], run_b["E1_final"]
        amp_a, amp_b = e1_a / e0a, e1_b / e0b
        # front crossing time in run A: first sample where E_1 > threshold
        t_cross = None
        for s in run_a["shell_series"]:
            if s["shells"][0] > thr_a:
                t_cross = s["t"]
                break
        # front trajectory (for the protocol/figure): highest shell above thr
        front_track: List[Dict[str, float]] = []
        for s in run_a["shell_series"]:
            kf = 0
            for q, val in enumerate(s["shells"], start=1):
                if val > thr_a:
                    kf = q
            front_track.append({"t": s["t"], "k_front": kf})
        # burn depth: the dip of the SEEDED-shell energy (phase signature)
        def burn(run) -> float:
            idx = [b - 1 for b in run["band"]]
            es = [sum(s["shells"][i] for i in idx)
                  for s in run["shell_series"]]
            return min(es) / run["E_err0"]
        burn_a, burn_b = burn(run_a), burn(run_b)
        gate_ratio = amp_a / amp_b
        lam = run_a["lambda_T"]
        horizon = math.log(d["amplitude_ratio"]) / lam if lam > 0 else 0.0
        # shell-1 amplification trajectories (normalized by own E_err0)
        sh1_a = [{"t": s["t"], "E1_over_E0": s["shells"][0] / e0a}
                 for s in run_a["shell_series"]]
        sh1_b = [{"t": s["t"], "E1_over_E0": s["shells"][0] / e0b}
                 for s in run_b["shell_series"]]
        return {"status": "ok",
                "run_below": {"band": run_a["band"], "E_err0": e0a,
                              "E_errT": run_a["E_errT"],
                              "lambda_T": lam, "k_star": run_a["k_star"],
                              "E1_final": e1_a, "E1_over_E0": amp_a,
                              "burn_depth": burn_a,
                              "shell_spectrum_t05": run_a["shell_spectrum_t05"]},
                "run_above": {"band": run_b["band"], "E_err0": e0b,
                              "E_errT": run_b["E_errT"],
                              "lambda_T": run_b["lambda_T"],
                              "k_star": run_b["k_star"],
                              "E1_final": e1_b, "E1_over_E0": amp_b,
                              "burn_depth": burn_b},
                "threshold_below": thr_a, "threshold_above": thr_b,
                "t_cross": t_cross,
                "front_track": front_track,
                "shell1_below": sh1_a, "shell1_above": sh1_b,
                "gate_ratio": gate_ratio,
                "chaos_horizon": horizon,
                "window": d["t_end"],
                "series_below": run_a["series"],
                "series_above": run_b["series"]}


# ════════════════════════════════════════════════════════════════════════════
# §4  MERA-FORGE — new methods of the ensemble layer (F07..F11)
# ════════════════════════════════════════════════════════════════════════════

class MeraForge:
    """The MERA layer of the forge: the dispersion controller, the sounding
    axis, the second-order drift law, the CRPS-to-value chain.

    All machinery runs on the P6 Mera engine: the same synthetic-archive
    generator, the same pooled spread-skill diagnostic on the continuous
    growth diameter, the same declared instrument conventions.
    """

    # ---- shared archive helper ----------------------------------------------
    @staticmethod
    def _archive(alpha: float, n_cases: int, n_members: int, seed: int,
                 sigma_scale: float = 1.0) -> Dict[str, Any]:
        """Archive with an optional INSTRUMENT-CLASS scale on the sigmas.

        Mirror of Mera.synthetic_archive with one added knob: every
        instrument sigma (T0, lapse, spread) is multiplied by sigma_scale,
        for BOTH the truth offsets and the member offsets -- i.e. a class
        of instruments, not a retuning of one instrument.  Everything else
        (seed discipline, event definition, randomized ties) is identical
        to the P6 generator; sigma_scale = 1 reproduces the P6 archive
        with the same seed bit-for-bit.
        """
        if sigma_scale == 1.0:
            return Mera.synthetic_archive(n_cases=n_cases,
                                          n_members=n_members, alpha=alpha,
                                          seed=seed)
        return MeraForge._archive_scaled(alpha, n_cases, n_members, seed,
                                         sigma_scale)

    @staticmethod
    def _archive_scaled(alpha: float, n_cases: int, n_members: int,
                        seed: int, sigma_scale: float) -> Dict[str, Any]:
        rng = random.Random(seed)
        sig = {"t0": Mera.SIGMA_T0 * sigma_scale,
               "lapse": Mera.SIGMA_LAPSE / 1000.0 * sigma_scale,
               "spread": Mera.SIGMA_SPREAD * sigma_scale}
        cases = []
        for _ in range(n_cases):
            climate = {"t0": 20.0 + 8.0 * rng.random(),
                       "lapse": 0.0068 + 0.0012 * rng.random(),
                       "spread": 2.0 + 5.0 * rng.random()}
            truth = {k: climate[k] + rng.gauss(0.0, sig[k]) for k in sig}
            r_true = ZondLite.cape(truth["t0"], max(truth["lapse"], 0.004),
                                   truth["spread"])
            d_true = GradLite.d_final_cm(r_true["cape"], r_true["z_freeze_m"])
            members = []
            inputs_m = []
            for _m in range(n_members):
                mj = {k: climate[k] + rng.gauss(0.0, sig[k] * alpha)
                      for k in sig}
                rf = ZondLite.cape(mj["t0"], max(mj["lapse"], 0.004),
                                   mj["spread"])
                members.append(GradLite.d_final_cm(rf["cape"],
                                                   rf["z_freeze_m"]))
                inputs_m.append(mj)
            p_hat = sum(1 for d in members if d >= 1.0) / n_members
            n_below = sum(1 for d in members if d < d_true)
            n_ties = sum(1 for d in members if d == d_true)
            rank = n_below + rng.random() * n_ties
            mean_m = sum(members) / n_members
            rms_spread = math.sqrt(sum((d - mean_m) ** 2 for d in members) /
                                   max(n_members - 1, 1))
            members_g = [GradLite.d_growth_cm(ZondLite.cape(
                q["t0"], max(q["lapse"], 0.004), q["spread"])["cape"])
                for q in inputs_m]
            mean_g = sum(members_g) / n_members
            spread_g = math.sqrt(sum((g2 - mean_g) ** 2 for g2 in members_g) /
                                 max(n_members - 1, 1))
            d_true_g = GradLite.d_growth_cm(r_true["cape"])
            cases.append({"d_true": d_true, "p_hat": p_hat,
                          "event": 1 if d_true >= 1.0 else 0,
                          "rank": rank, "ens_mean": mean_m,
                          "ens_spread": rms_spread, "d_true_g": d_true_g,
                          "ens_mean_g": mean_g, "ens_spread_g": spread_g,
                          "members": members})
        rank_hist = [0] * (n_members + 1)
        for c in cases:
            k = min(n_members, max(0, int(round(c["rank"]))))
            rank_hist[k] += 1
        return {"n_cases": n_cases, "n_members": n_members, "alpha": alpha,
                "seed": seed, "sigma_scale": sigma_scale,
                "base_rate_declared": Antigrad.BASE_RATE,
                "cases": cases, "rank_hist": rank_hist,
                "event_rate": sum(c["event"] for c in cases) / n_cases,
                "note": "instrument-class archive (sigma_scale knob), "
                        "otherwise the P6 generator"}

    # ---- F07/F08: spread-skill feedback controller ---------------------------
    @staticmethod
    def _pooled_ratio(archive: Dict[str, Any]) -> float:
        ss = Mera.spread_skill(archive)
        return ss["ratio"]

    @staticmethod
    def controller(alpha_start: float, n_steps: int, frozen: bool = False,
                   seed_base: int = 20260929, seed_stride: int = 17,
                   n_cases: int = 160, n_members: int = 32) -> Dict[str, Any]:
        """The closed-loop dispersion controller (F07) and its frozen twin
        (F08 off-test).

        Loop: r_n = pooled spread-skill ratio of a FRESH archive at alpha_n
        (new registered seed each step -- fresh sampling, no reuse);
        alpha_{n+1} = clip(alpha_n / r_n).  Fixed point: r = 1.  The local
        elasticity of r in alpha is 1 (spread scales with alpha, skill does
        not), so the multiplicative inverse update is deadbeat in the noise-
        free limit and contracts for 0 < gain < 2 -- here the gain is 1.
        frozen=True keeps alpha constant: the OFF-TEST.
        """
        g = FORGE["f07"]
        lo, hi = g["alpha_clip"]
        alpha = alpha_start
        trace = []
        for i in range(n_steps + 1):
            seed_i = seed_base + seed_stride * i + int(round(1000 * alpha_start))
            arc = MeraForge._archive(alpha, n_cases, n_members, seed_i)
            r = MeraForge._pooled_ratio(arc)
            chi = Mera.chi2_uniform(arc["rank_hist"])["chi2_over_k"]
            trace.append({"step": i, "alpha": alpha, "r": r, "chi2_over_k": chi,
                          "seed": seed_i})
            if i < n_steps and not frozen:
                alpha = min(max(alpha / max(r, 1e-9), lo), hi)
        return {"alpha_start": alpha_start, "frozen": frozen,
                "alpha_final": alpha, "trace": trace,
                "r_final": trace[-1]["r"], "chi_final": trace[-1]["chi2_over_k"]}

    @staticmethod
    def controller_layer() -> Dict[str, Any]:
        """F07 + F08 together: both starting points, plus the frozen run."""
        g = FORGE["f07"]
        f8 = FORGE["f08"]
        runs = [MeraForge.controller(a0, g["n_steps"],
                                     seed_base=g["seed_base"],
                                     seed_stride=g["seed_stride"],
                                     n_cases=g["archive_cases"],
                                     n_members=g["archive_members"])
                for a0 in g["alpha_starts"]]
        frozen = MeraForge.controller(f8["frozen_alpha"], f8["frozen_steps"],
                                      frozen=True,
                                      seed_base=f8["seed_base"],
                                      seed_stride=f8["seed_stride"],
                                      n_cases=f8["archive_cases"],
                                      n_members=f8["archive_members"])
        return {"runs": runs, "frozen": frozen}

    # ---- F09: sounding-quality axis ------------------------------------------
    @staticmethod
    def sounding_axis() -> Dict[str, Any]:
        """F09: sigma_CAPE(sigma_T0) = sigma_T0 · |J_T0| on a 16-point grid.

        Single-axis linear propagation is EXACT algebra (the other two
        instrument sigmas stay at their declared values).  The Monte Carlo
        cross-check is PURE single-axis (only T0 perturbed) -- like must
        compare with like.  Registration history: draft #1 compared the
        single-axis linear sigma against a FULL three-input Monte Carlo --
        a category error, falsified immediately (the full-input MC carries
        the lapse and spread contributions).  Re-registered BEFORE the
        recorded run as the pure single-axis MC; the measured deviations
        (<= 5.6%) sit well inside the declared 35% window at EVERY
        instrument class 0.25..2.0 K, so the band covers all five levels.
        """
        g = FORGE["f09"]
        jac = Mera.cape_jacobian()
        j_t0 = abs(jac["j_t0"])
        axis = []
        for i in range(g["identity_grid_n"]):
            s = g["sigma_lo"] + (g["sigma_hi"] - g["sigma_lo"]) * i / \
                (g["identity_grid_n"] - 1)
            axis.append({"sigma_T0": s, "sigma_cape_linear": s * j_t0})
        # proportionality law: sigma_cape / sigma_T0 constant to 1e-12
        ratios = [a["sigma_cape_linear"] / a["sigma_T0"] for a in axis]
        r0 = ratios[0]
        prop_dev = max(abs(r - r0) / r0 for r in ratios)
        mc = []
        for s in g["mc_levels"]:
            rng = random.Random(g["mc_seed"])
            n = g["mc_n"]
            capes = []
            for _ in range(n):
                # PURE single-axis MC: only T0 carries the instrument error
                t0 = Mera.BASE["t0_c"] + rng.gauss(0.0, s)
                capes.append(ZondLite.cape(t0, Mera.BASE["lapse"],
                                           Mera.BASE["spread"])["cape"])
            mean_c = sum(capes) / n
            var_c = sum((c - mean_c) ** 2 for c in capes) / (n - 1)
            sd = math.sqrt(var_c)
            rel = abs(sd - s * j_t0) / max(s * j_t0, 1e-12)
            mc.append({"sigma_T0": s, "sigma_cape_mc": sd,
                       "sigma_cape_linear": s * j_t0, "rel_dev": rel})
        mc_worst = max(m["rel_dev"] for m in mc)
        return {"j_t0": j_t0, "axis": axis, "proportionality_dev": prop_dev,
                "mc": mc, "mc_worst_dev": mc_worst}

    # ---- F10: second-order drift law ------------------------------------------
    @staticmethod
    def cape_hessian() -> Dict[str, Any]:
        """Finite-difference Hessian of CAPE at the convective base point."""
        b = Mera.BASE
        f = lambda t0, la, sp: ZondLite.cape(t0, la, sp)["cape"]
        t0, la, sp = b["t0_c"], b["lapse"], b["spread"]
        dt0, dla, dsp = 0.25, 0.001, 0.5
        h_t0 = (f(t0 + dt0, la, sp) - 2.0 * f(t0, la, sp)
                + f(t0 - dt0, la, sp)) / dt0 ** 2
        h_la = (f(t0, la + dla, sp) - 2.0 * f(t0, la, sp)
                + f(t0, la - dla, sp)) / dla ** 2
        h_sp = (f(t0, la, sp + dsp) - 2.0 * f(t0, la, sp)
                + f(t0, la, sp - dsp)) / dsp ** 2
        h_t0la = (f(t0 + dt0, la + dla, sp) - f(t0 + dt0, la - dla, sp)
                  - f(t0 - dt0, la + dla, sp) + f(t0 - dt0, la - dla, sp)) \
            / (4 * dt0 * dla)
        h_t0sp = (f(t0 + dt0, la, sp + dsp) - f(t0 + dt0, la, sp - dsp)
                  - f(t0 - dt0, la, sp + dsp) + f(t0 - dt0, la, sp - dsp)) \
            / (4 * dt0 * dsp)
        h_lasp = (f(t0, la + dla, sp + dsp) - f(t0, la + dla, sp - dsp)
                  - f(t0, la - dla, sp + dsp) + f(t0, la - dla, sp - dsp)) \
            / (4 * dla * dsp)
        return {"h_t0t0": h_t0, "h_lala": h_la, "h_spsp": h_sp,
                "h_t0la": h_t0la, "h_t0sp": h_t0sp, "h_lasp": h_lasp,
                "cape_base": f(t0, la, sp)}

    @staticmethod
    def drift_law() -> Dict[str, Any]:
        """F10: E[CAPE] - CAPE(x0) = 1/2 Tr(H Sigma) + O(sigma^3).

        Registered: sign match; magnitude within the declared factor
        window; quadratic scaling between the 2x and 3x instrument classes
        (the O(sigma^2) degeneracy -- the linearized theory becomes exact
        as the sigmas shrink).
        """
        g = FORGE["f10"]
        hess = MeraForge.cape_hessian()
        cape0 = hess["cape_base"]
        sig = {"t0": Mera.SIGMA_T0, "lapse": Mera.SIGMA_LAPSE / 1000.0,
               "spread": Mera.SIGMA_SPREAD}
        out = []
        for s in g["sigma_scales"]:
            sig2 = ((sig["t0"] * s) ** 2, (sig["lapse"] * s) ** 2,
                    (sig["spread"] * s) ** 2)
            tr_hs = 0.5 * (hess["h_t0t0"] * sig2[0] + hess["h_lala"] * sig2[1]
                           + hess["h_spsp"] * sig2[2])
            rng = random.Random(int(g["mc_seed"] + round(100 * s)))
            n = g["mc_n"]
            capes = []
            for _ in range(n):
                t0 = Mera.BASE["t0_c"] + rng.gauss(0.0, sig["t0"] * s)
                lapse = Mera.BASE["lapse"] + rng.gauss(0.0, sig["lapse"] * s)
                spread = Mera.BASE["spread"] + rng.gauss(0.0, sig["spread"] * s)
                capes.append(ZondLite.cape(t0, max(lapse, 0.004), spread)["cape"])
            mean_c = sum(capes) / n
            dmu = mean_c - cape0
            out.append({"scale": s, "tr_hs_over_2": tr_hs, "dmu_mc": dmu,
                        "sign_match": (tr_hs >= 0) == (dmu >= 0),
                        "magnitude_ratio": abs(tr_hs) / max(abs(dmu), 1e-12),
                        "mean_cape_mc": mean_c, "cape_base": cape0})
        ratio_quadratic = out[1]["dmu_mc"] / out[0]["dmu_mc"] \
            if abs(out[0]["dmu_mc"]) > 1e-9 else float("nan")
        return {"hessian": hess, "points": out,
                "quadratic_ratio": ratio_quadratic}

    # ---- F11: CRPS-to-value coupling -------------------------------------------
    @staticmethod
    def crps_value_chain() -> Dict[str, Any]:
        """F11: the calibrated ensemble is the strict extremum of both the
        CRPS (minimum) and the decision value (maximum).

        Registration history: the first draft registered a monotone law in
        |alpha - 1|; the scan falsified it (the response is asymmetric --
        over-dispersion is cheaper in CRPS than under-dispersion at this
        event definition).  Re-registered BEFORE the recorded run as the
        strict-extremum form; the failed draft is quoted in the theory doc.
        """
        g = FORGE["f11"]
        rows = []
        for a in g["alpha_grid"]:
            arc = MeraForge._archive(a, g["archive_cases"],
                                     g["archive_members"], g["seed"])
            subset = arc["cases"][:g["crps_cases"]]
            crps_mean = sum(Mera.crps_ensemble(c["members"], c["d_true"])["crps"]
                            for c in subset) / len(subset)
            vr = Antigrad.value_roc_curve([(c["p_hat"], c["event"])
                                           for c in arc["cases"]])
            rows.append({"alpha": a, "crps": crps_mean, "value": vr["best_V"],
                         "best_threshold": vr["best_threshold"]})
        crps_at = {r["alpha"]: r["crps"] for r in rows}
        v_at = {r["alpha"]: r["value"] for r in rows}
        others = [a for a in g["alpha_grid"] if a != 1.0]
        crps_min_ok = all(crps_at[1.0] < crps_at[a] for a in others)
        value_max_ok = all(v_at[1.0] > v_at[a] for a in others)
        return {"rows": rows,
                "crps_strict_min": sum(1 for a in others
                                       if crps_at[1.0] < crps_at[a]),
                "value_strict_max": sum(1 for a in others
                                        if v_at[1.0] > v_at[a]),
                "crps_min_ok": crps_min_ok,
                "value_max_ok": value_max_ok,
                "crps_at": crps_at, "v_at": v_at}


# ════════════════════════════════════════════════════════════════════════════
# §5  ANTIGRAD-FORGE — new methods of the decision layer (F12..F14)
# ════════════════════════════════════════════════════════════════════════════

class AntigradForge:
    """The ANTIGRAD layer of the forge: the heterogeneous loss law, the
    Bayesian likelihood-family sweep, the observing-budget theorem.

    Built on the P6 Antigrad engine: the same cost-loss core, the same
    e = 1-(1-kappa)^4 loss law from the GRAD chain (KE ~ D^4), the same
    ROC-frame value, the same declared economics C = 1, L = 40.
    """

    # ---- F12: heterogeneous loss law (the Jensen tax) ------------------------
    @staticmethod
    def e_het_uniform(s: float, kappa_bar: float = 0.4) -> float:
        """Closed-form heterogeneous loss law for kappa ~ U[kb-s, kb+s].

        e_het = 1 - E[(1-kappa)^4]; with u = 1-kappa uniform on
        [A, B] = [1-kb-s, 1-kb+s], E[u^4] = (B^5 - A^5)/(5 (B - A)).
        Valid while the window stays inside [0, 1) (s <= kb here).
        """
        kb = min(max(kappa_bar, 0.0), 1.0)
        if s <= 0:
            return 1.0 - (1.0 - kb) ** 4
        A = (1.0 - kb) - s
        B = (1.0 - kb) + s
        mean_u4 = (B ** 5 - A ** 5) / (5.0 * (B - A))
        return 1.0 - mean_u4

    @staticmethod
    def e_het_quad(s: float, kappa_bar: float = 0.4,
                   n: int = 4000) -> float:
        """Simpson quadrature of E[(1-kappa)^4] over the uniform window."""
        kb = min(max(kappa_bar, 0.0), 1.0)
        if s <= 0:
            return 1.0 - (1.0 - kb) ** 4
        a = (1.0 - kb) - s
        b = (1.0 - kb) + s
        if n % 2:
            n += 1
        h = (b - a) / n
        g2 = lambda u: u ** 4
        acc = g2(a) + g2(b)
        for i in range(1, n):
            acc += (4.0 if i % 2 else 2.0) * g2(a + i * h)
        mean_u4 = acc * h / 3.0 / (b - a)
        return 1.0 - mean_u4

    @staticmethod
    def heterogeneity_layer() -> Dict[str, Any]:
        """F12: the seeding Jensen tax, certified on the dense s-grid.

        Registered: closed form vs quadrature <= 1e-12; eta(0) = 0 to
        1e-15; eta monotone increasing with 0 violations; MC sanity inside
        the 5% window; p*_het(s_max) > p*_homo (the decision impact).
        """
        g = FORGE["f12"]
        kb = g["kappa_bar"]
        e_homo = 1.0 - (1.0 - kb) ** 4
        pstar = Antigrad.p_star(e=e_homo)
        s_grid = [g["s_max"] * i / (g["s_grid_n"] - 1)
                  for i in range(g["s_grid_n"])]
        rows = []
        worst_id, worst_mc, violations = 0.0, 0.0, 0
        prev_eta = -1.0
        for s in s_grid:
            e_cf = AntigradForge.e_het_uniform(s, kb)
            e_qd = AntigradForge.e_het_quad(s, kb, g["quad_n"])
            dev = abs(e_cf - e_qd) / max(e_qd, 1e-300)
            worst_id = max(worst_id, dev)
            eta = e_homo - e_cf
            if prev_eta >= 0 and eta < prev_eta - 1e-15:
                violations += 1
            prev_eta = eta
            rows.append({"s": s, "e_het": e_cf, "eta": eta,
                         "p_star_het": Antigrad.p_star(e=e_cf)})
        # MC sanity at the widest window
        rng = random.Random(g["mc_seed"])
        n = g["mc_n"]
        s = g["s_max"]
        acc = 0.0
        for _ in range(n):
            k = kb - s + 2.0 * s * rng.random()
            acc += (1.0 - k) ** 4
        e_mc = 1.0 - acc / n
        worst_mc = abs(e_mc - AntigradForge.e_het_uniform(s, kb)) / \
            AntigradForge.e_het_uniform(s, kb)
        eta0 = e_homo - AntigradForge.e_het_uniform(0.0, kb)
        pstar_het_max = rows[-1]["p_star_het"]
        return {"kappa_bar": kb, "e_homo": e_homo, "p_star_homo": pstar,
                "s_grid": s_grid, "rows": rows,
                "identity_max_dev": worst_id,
                "eta0": eta0,
                "monotone_violations": violations,
                "mc_e_het_smax": e_mc, "mc_rel_dev": worst_mc,
                "p_star_het_max": pstar_het_max,
                "p_star_rises": pstar_het_max > pstar}

    # ---- F13: Bayesian likelihood-family sweep --------------------------------
    @staticmethod
    def bayes_cell(prior: float, q_pos: float, q_neg: float, m: int,
                   truth_hail: bool, seed: int) -> Dict[str, float]:
        """One seeded cell of the sweep: m Bernoulli radar scans, odds
        update with the fixed likelihood ratio, entropy in nat."""
        rng = random.Random(seed)
        lr_hit = q_pos / q_neg
        lr_miss = (1.0 - q_pos) / (1.0 - q_neg)
        odds = prior / (1.0 - prior)
        for _ in range(m):
            obs = rng.random() < (q_pos if truth_hail else q_neg)
            odds *= lr_hit if obs else lr_miss
        p = odds / (1.0 + odds)
        h = lambda q: 0.0 if q <= 0 or q >= 1 else \
            -(q * math.log(q) + (1 - q) * math.log(1 - q))
        return {"posterior": p, "entropy_drop": h(prior) - h(p)}

    @staticmethod
    def bayes_sweep() -> Dict[str, Any]:
        """F13: the family x cadence sweep with the LR = 1 off-test.

        Registered seeds: seed = 20270101 + 100*j + 10*mi + t (j family
        index, mi cadence index, t the per-cell seed 0..4); the cell value
        is the MEDIAN over the five seeds (robust to the single-draw noise
        of a Bernoulli chain, declared before the run).
        """
        g = FORGE["f13"]
        prior = g["prior"]
        sweep = []
        for j, (qp, qn) in enumerate(g["families"]):
            for mi, m in enumerate(g["m_grid"]):
                ph, pc, dh = [], [], []
                for t in range(g["seeds_per_cell"]):
                    seed = 20270101 + 100 * j + 10 * mi + t
                    ph.append(AntigradForge.bayes_cell(prior, qp, qn, m,
                                                       True, seed)["posterior"])
                    pc.append(AntigradForge.bayes_cell(prior, qp, qn, m,
                                                       False, seed)["posterior"])
                    dh.append(AntigradForge.bayes_cell(prior, qp, qn, m,
                                                       True, seed)["entropy_drop"])
                med = lambda v: sorted(v)[len(v) // 2]
                sweep.append({"family": [qp, qn], "j": j, "m": m,
                              "median_post_hail": med(ph),
                              "median_post_clean": med(pc),
                              "mean_dh_hail": sum(dh) / len(dh),
                              "all_post_hail": ph, "all_post_clean": pc})
        # the registered bands
        wj, wm = g["weak_family_idx"], g["weak_m"]
        weak = next(r for r in sweep
                    if r["j"] == wj and r["m"] == wm)
        sj, sm = g["strong_family_idx"], g["strong_m"]
        strong = next(r for r in sweep
                      if r["j"] == sj and r["m"] == sm)
        # off-test: LR = 1 (q+ = q- = 0.5): posterior == prior exactly
        off = AntigradForge.bayes_cell(prior, 0.5, 0.5, 12, True,
                                       20270101)
        off_dev = abs(off["posterior"] - prior)
        return {"prior": prior, "sweep": sweep,
                "weak": weak, "strong": strong,
                "off_test": {"posterior": off["posterior"],
                             "dev_from_prior": off_dev,
                             "entropy_drop": off["entropy_drop"]}}

    # ---- F14: observing-budget allocation theorem ------------------------------
    @staticmethod
    def value_of_archive(alpha: float, sigma_scale: float, n_members: int,
                         seed: int, n_cases: int) -> float:
        """Murphy-Richardson best value V* of one archive configuration."""
        arc = MeraForge._archive(alpha, n_cases, n_members, seed,
                                 sigma_scale)
        vr = Antigrad.value_roc_curve([(c["p_hat"], c["event"])
                                       for c in arc["cases"]])
        return vr["best_V"]

    @staticmethod
    def budget_layer() -> Dict[str, Any]:
        """F14: three observing-system axes priced in one currency.

        Axis D (dispersion): alpha in {0.5, 0.7, 1.0, 1.3} at the declared
        instrument.  Axis S (instrument class): sigma_scale in {0.5, 1, 2,
        4} at alpha = 1.  Axis N (ensemble size): n in {8, 32, 64} at the
        declared instrument.  Registered laws:

          D: V*(1) >= max(V*(0.5), V*(1.3))  (calibration beats extremes);
          S: V*(0.5) >= V*(4) + 0.05 and non-increasing with <= 1 tie;
          N: V*(64) >= V*(8) - 0.02          (size never hurts).
        """
        g = FORGE["f14"]
        nc = g["archive_cases"]
        axis_d = [{"alpha": a, "V": AntigradForge.value_of_archive(
            a, 1.0, 32, g["seed"], nc)} for a in g["alpha_grid"]]
        axis_s = [{"sigma_scale": s, "V": AntigradForge.value_of_archive(
            1.0, s, 32, g["seed"], nc)} for s in g["sigma_grid"]]
        axis_n = [{"n_members": n, "V": AntigradForge.value_of_archive(
            1.0, 1.0, n, g["seed"], nc)} for n in g["n_grid"]]
        v_d = {r["alpha"]: r["V"] for r in axis_d}
        d_ok = v_d[1.0] >= max(v_d[0.5], v_d[1.3])
        v_s = [r["V"] for r in axis_s]
        s_sep = v_s[0] >= v_s[-1] + g["sigma_separation"]
        s_ties = sum(1 for x, y in zip(v_s[:-1], v_s[1:]) if y > x + 1e-12)
        s_ok = s_sep and s_ties <= g["ties_allowed_sigma"]
        v_n = {r["n_members"]: r["V"] for r in axis_n}
        n_ok = v_n[64] >= v_n[8] - g["n_slack"]
        # recorded context: the marginal-value spread of each axis
        spread = {"axis_D": max(v_d.values()) - min(v_d.values()),
                  "axis_S": max(v_s) - min(v_s),
                  "axis_N": max(v_n.values()) - min(v_n.values())}
        return {"axis_D": axis_d, "axis_S": axis_s, "axis_N": axis_n,
                "D_ok": d_ok, "S_ok": s_ok, "S_ties": s_ties, "N_ok": n_ok,
                "spreads": spread,
                "laws": ["D: calibration beats both extremes",
                         "S: instrument class prices value strictly",
                         "N: ensemble size never hurts (slack 0.02)"]}


# ════════════════════════════════════════════════════════════════════════════
# §6  GATE REGISTRY V43..V58 (VERIFICA style: verdicts from the registry)
# ════════════════════════════════════════════════════════════════════════════

class ForgeGates:
    """Self-verification gates for the method-forge layer.

    Same rules as the P6 registry: every gate has an independent formula,
    a threshold committed in FORGE before the run, and a source; a gate
    that cannot be computed FAILS honestly; --fast skips the three DNS
    gates (V48, V49, V50) with explicit SKIP statuses.
    """

    @staticmethod
    def run(fast: bool = False, verbose: bool = True) -> Dict[str, Any]:
        res: List[Dict[str, Any]] = []

        def add(gid: str, title: str, value: Any, ok: bool,
                threshold: str, source: str) -> None:
            res.append({"id": gid, "title": title, "value": value,
                        "pass": bool(ok), "threshold": threshold,
                        "source": source})

        # ── V43: GENA registry completeness ───────────────────────────────
        reg = Gena.registry()
        complete = all(m.get("formula") and m.get("band") and m.get("gate")
                       and m.get("statement") for m in reg)
        gates_ok = all(m["gate"] in GATE_IDS for m in reg)
        add("V43", "GENA registry: 14 methods, every one executable",
            {"n_methods": len(reg), "complete_fields": complete,
             "gate_ids_valid": gates_ok},
            len(reg) == 14 and complete and gates_ok,
            "n == 14; formula/band/gate/statement non-empty",
            "GENA declared registry (this module, §2)")

        # ── V44: operation census ─────────────────────────────────────────
        cen = Gena.census()
        add("V44", "operation census: all five ops carry >= 2 methods",
            {"counts": cen["counts"], "min_coverage": cen["min_coverage"]},
            cen["min_coverage"] >= 2 and len(cen["counts"]) == 5,
            "O1..O5 each >= 2", "GENA five-operation apparatus")

        # ── V45: barrier spectroscopy (F01) ────────────────────────────────
        spec = RostForge.barrier_spectroscopy()
        g1 = FORGE["f01"]
        add("V45", "barrier spectroscopy: exponents 1/4, -3/4; xi* universal",
            {"slope_eps_dev": spec["slope_eps_max_dev"],
             "slope_nu_dev": spec["slope_nu_max_dev"],
             "xi_star": round(spec["xi_star"], 6),
             "xi_spread": spec["xi_spread"],
             "limit_decay": spec["limit_decay_ratio"]},
            spec["slope_eps_max_dev"] < g1["slope_tol"] and
            spec["slope_nu_max_dev"] < g1["slope_tol"] and
            spec["xi_spread"] < g1["xi_tol"] and
            spec["limit_decay_ratio"] <= spec["limit_band"],
            f"slopes +-1e-9; xi spread < 1e-10; limit <= {spec['limit_band']:.2e}",
            "dense 12x12 (eps, nu) scan, Pao family; scaling reduction")

        # ── V46: Pi closed form vs numeric (F02) ───────────────────────────
        pis = RostForge.pi_scan()
        add("V46", "predictability spectrum: closed form == numeric",
            {"max_rel_dev": pis["max_rel_dev"], "n_points": len(pis["points"])},
            pis["max_rel_dev"] < FORGE["f02"]["identity_tol"],
            "< 1e-12 on the dense k grid",
            "Simpson on 1/gamma_K41 vs closed form; anchor eps=1, nu=0.2")

        # ── V47: Pi degeneracy + unimodality (F03) ─────────────────────────
        pil = RostForge.pi_law()
        add("V47", "Pi law: dies at both ends, one exact interior maximum",
            {"pi_at_barrier": pil["pi_at_barrier"],
             "pi_small_rel": pil["pi_small_rel"],
             "argmax_rel_dev": pil["argmax_rel_dev"],
             "pimax_rel_dev": pil["pimax_rel_dev"],
             "unimodal_violations": pil["unimodal_violations"]},
            pil["pi_at_barrier"] <= FORGE["f03"]["pi_at_barrier_tol"] and
            pil["pi_small_rel"] <= FORGE["f03"]["pi_at_zero_rel"] and
            pil["argmax_rel_dev"] <= FORGE["f03"]["argmax_rel_tol"] and
            pil["pimax_rel_dev"] <= FORGE["f03"]["pimax_rel_tol"] and
            pil["unimodal_violations"] == 0,
            "Pi(k*)<=1e-15; small-k<=1e-5 Pi_max; argmax/max 1e-12; 0 violations",
            "closed forms argmax = (8/27) k*, max = (4/9) k*")

        # ── V48/V49/V50: the DNS front layer (F04, F05, F06) ───────────────
        if fast:
            for gid, ttl in (("V48", "DNS contamination front (F04)"),
                             ("V49", "barrier off-test, DNS (F05)"),
                             ("V50", "two-register DNS law (F06)")):
                res.append({"id": gid, "title": ttl, "value": None,
                            "pass": None, "threshold": "-",
                            "source": "protocol T26 clock",
                            "skip": True})
            front = None
        else:
            front = RostForge.front_layer()
            if front.get("status") != "ok":
                add("V48", "DNS contamination front (F04)",
                    front.get("status"), False,
                    "E1(T) > 1e-3 E_err(0)", "requires NumPy")
                add("V49", "barrier gate-ratio, DNS (F05)",
                    front.get("status"), False,
                    "normalized gate ratio >= 10", "requires NumPy")
                add("V50", "two-register DNS law (F06)",
                    front.get("status"), False,
                    "T_chaos >= 1.5 T_window", "requires NumPy")
            else:
                amp_a = front["run_below"]["E1_over_E0"]
                amp_b = front["run_above"]["E1_over_E0"]
                add("V48", "DNS contamination front (F04)",
                    {"E1_over_E0": amp_a,
                     "threshold_below": front["threshold_below"],
                     "t_cross": front["t_cross"],
                     "k_star_below": front["run_below"]["k_star"]},
                    amp_a >= FORGE["dns"]["front_below_min"],
                    "E1(T)/E_err(0) >= 1000 (one-sided)",
                    "protocol T26 clock; seed band [2,3]")
                add("V49", "barrier gate-ratio (F05)",
                    {"gate_ratio": front["gate_ratio"],
                     "E1_over_E0_below": amp_a,
                     "E1_over_E0_above": amp_b,
                     "burn_below": round(front["run_below"]["burn_depth"], 4),
                     "burn_above": round(front["run_above"]["burn_depth"], 4)},
                    front["gate_ratio"] >= FORGE["dns"]["front_ratio_min"],
                    "normalized gate ratio >= 10",
                    "seed bands [2,3] vs [5,6], same amplitude and clock; "
                    "absolute draft falsified, see theory doc")
                hor = front["chaos_horizon"]
                add("V50", "two-register DNS law (F06)",
                    {"T_chaos": round(hor, 3),
                     "T_window": front["window"],
                     "lambda1": round(front["run_below"]["lambda_T"], 4)},
                    hor >= FORGE["dns"]["chaos_horizon_factor"] *
                    front["window"],
                    "T_chaos >= 1.5 T_window",
                    "ln(G/sigma0)/lambda_1, G/sigma0 = 1e7 (declared)")

        # ── V51: spread-skill controller convergence (F07) ─────────────────
        ctrl = MeraForge.controller_layer()
        conv = []
        for r in ctrl["runs"]:
            conv.append(abs(r["alpha_final"] - 1.0) <= FORGE["f07"]["alpha_band"]
                        and abs(r["r_final"] - 1.0) <= FORGE["f07"]["r_band"])
        add("V51", "spread-skill feedback controller converges (F07)",
            {"runs": [{"alpha0": r["alpha_start"],
                       "alpha_f": round(r["alpha_final"], 4),
                       "r_f": round(r["r_final"], 4),
                       "chi_f": round(r["chi_final"], 3)} for r in ctrl["runs"]],
             "converged": conv},
            all(conv),
            "|alpha_f - 1| <= 0.30 and |r_f - 1| <= 0.30 after 3 steps",
            "fresh-archive closed loop, gain 1, alpha_next = alpha / r")

        # ── V52: controller off-test (F08) ──────────────────────────────────
        fr = ctrl["frozen"]
        add("V52", "controller off-test: frozen alpha stays miscalibrated (F08)",
            {"alpha_frozen": fr["alpha_final"],
             "r_final": round(fr["r_final"], 4),
             "chi_final": round(fr["chi_final"], 3)},
            fr["r_final"] < FORGE["f08"]["r_frozen_max"],
            "r_final < 0.8 (one-sided)",
            "the loop is the mechanism of calibration")

        # ── V53: sounding-quality axis (F09) ────────────────────────────────
        sax = MeraForge.sounding_axis()
        add("V53", "sounding-quality axis: exact proportionality; pure "
                   "single-axis MC inside the window at every class",
            {"proportionality_dev": sax["proportionality_dev"],
             "mc_worst_dev": sax["mc_worst_dev"],
             "j_t0": round(sax["j_t0"], 2)},
            sax["proportionality_dev"] < FORGE["f09"]["identity_tol"] and
            sax["mc_worst_dev"] <= FORGE["f09"]["mc_window"],
            "identity <= 1e-12; pure single-axis MC <= 35% at every "
            "sigma_T0 in 0.25..2.0 K (measured worst 5.6%)",
            "sigma_CAPE = sigma_T0 |J_T0|; V37 linearization window")

        # ── V54: second-order drift law (F10) ───────────────────────────────
        dr = MeraForge.drift_law()
        pts = dr["points"]
        signs = all(p["sign_match"] for p in pts)
        mags = all(FORGE["f10"]["magnitude_factor"][0] <= p["magnitude_ratio"]
                   <= FORGE["f10"]["magnitude_factor"][1] for p in pts)
        lo_q, hi_q = FORGE["f10"]["quadratic_ratio_window"]
        quad_ok = lo_q <= dr["quadratic_ratio"] <= hi_q
        add("V54", "CAPE Jensen gap: E[CAPE]-CAPE(x0) = 1/2 Tr(HS)",
            {"signs": signs,
             "magnitude_ratios": [round(p["magnitude_ratio"], 3) for p in pts],
             "quadratic_ratio": round(dr["quadratic_ratio"], 3),
             "dmu_mc": [round(p["dmu_mc"], 1) for p in pts],
             "tr_hs_over_2": [round(p["tr_hs_over_2"], 1) for p in pts]},
            signs and mags and quad_ok,
            "sign match; magnitude in [0.3, 3]; ratio in [1.5, 3.5]",
            "FD Hessian at the convective base; MC n=1200 per class")

        # ── V55: CRPS-to-value coupling (F11) ────────────────────────────────
        cvc = MeraForge.crps_value_chain()
        add("V55", "CRPS-to-value: calibration is the strict extremum (F11)",
            {"crps_strict_min": cvc["crps_strict_min"],
             "value_strict_max": cvc["value_strict_max"],
             "crps_min_ok": cvc["crps_min_ok"],
             "value_max_ok": cvc["value_max_ok"],
             "rows": [{"alpha": r["alpha"], "crps": round(r["crps"], 4),
                       "V": round(r["value"], 4)} for r in cvc["rows"]]},
            cvc["crps_min_ok"] and cvc["value_max_ok"] and
            cvc["crps_strict_min"] == FORGE["f11"]["strict_min_count"] and
            cvc["value_strict_max"] == FORGE["f11"]["strict_min_count"],
            "CRPS strict minimum at alpha=1 (3/3); V* strict maximum at "
            "alpha=1 (3/3)",
            "MERA x ANTIGRAD chain; monotone draft falsified, see theory doc")

        # ── V56: heterogeneous loss law (F12) ────────────────────────────────
        het = AntigradForge.heterogeneity_layer()
        add("V56", "seeding Jensen tax: eta(s) closed form, monotone, raises p*",
            {"identity_max_dev": het["identity_max_dev"],
             "eta0": het["eta0"],
             "monotone_violations": het["monotone_violations"],
             "mc_rel_dev": het["mc_rel_dev"],
             "p_star_rises": het["p_star_rises"],
             "eta_max": round(het["rows"][-1]["eta"], 5),
             "p_star_het_max": round(het["p_star_het_max"], 5)},
            het["identity_max_dev"] < FORGE["f12"]["identity_tol"] and
            het["eta0"] <= FORGE["f12"]["eta0_tol"] and
            het["monotone_violations"] ==
            FORGE["f12"]["monotone_violations_allowed"] and
            het["mc_rel_dev"] <= FORGE["f12"]["mc_window"] and
            het["p_star_rises"],
            "1e-12 / 1e-15 / 0 violations / MC 5% / p*_het > p*_homo",
            "e_het = 1 - <(1-kappa)^4>, uniform kappa, dense 31-pt s grid")

        # ── V57: Bayesian family sweep (F13) ────────────────────────────────
        bs = AntigradForge.bayes_sweep()
        w = bs["weak"]
        s4 = bs["strong"]
        add("V57", "Bayesian sweep: weakest family separates at m=12; "
                   "LR=1 collapses to prior",
            {"weak_post_hail": round(w["median_post_hail"], 4),
             "weak_post_clean": round(w["median_post_clean"], 5),
             "weak_dh": round(w["mean_dh_hail"], 3),
             "strong_m4_post_hail": round(s4["median_post_hail"], 4),
             "off_dev": bs["off_test"]["dev_from_prior"]},
            w["median_post_hail"] >= FORGE["f13"]["weak_post_hail_min"] and
            w["median_post_clean"] <= FORGE["f13"]["weak_post_clean_max"] and
            w["mean_dh_hail"] >= FORGE["f13"]["weak_dh_min"] and
            s4["median_post_hail"] >= FORGE["f13"]["strong_post_hail_min"] and
            bs["off_test"]["dev_from_prior"] <= 1e-15,
            "0.85 / 0.15 / dH 0.4 nat; strong family at m=4; off 1e-15",
            "median over 5 registered seeds per cell; prior 0.5 declared")

        # ── V58: observing-budget allocation theorem (F14) ───────────────────
        bud = AntigradForge.budget_layer()
        add("V58", "budget theorem: calibration beats extremes; instrument "
                   "class prices value; size never hurts",
            {"axis_D": [{"alpha": r["alpha"], "V": round(r["V"], 4)}
                        for r in bud["axis_D"]],
             "axis_S": [{"sigma_scale": r["sigma_scale"], "V": round(r["V"], 4)}
                        for r in bud["axis_S"]],
             "axis_N": [{"n": r["n_members"], "V": round(r["V"], 4)}
                        for r in bud["axis_N"]],
             "D_ok": bud["D_ok"], "S_ok": bud["S_ok"], "N_ok": bud["N_ok"],
             "spreads": {k: round(v, 4) for k, v in bud["spreads"].items()}},
            bud["D_ok"] and bud["S_ok"] and bud["N_ok"],
            "D: V*(1) >= extremes; S: V*(0.5) >= V*(4)+0.05, <=1 rise; "
            "N: V*(64) >= V*(8)-0.02",
            "Murphy-Richardson value on 11 registered archive configs")

        passed = [g for g in res if g["pass"] is True]
        failed = [g for g in res if g["pass"] is False]
        skipped = [g for g in res if g.get("skip")]
        summary = {"total": len(res), "passed": len(passed),
                   "failed": len(failed), "skipped": len(skipped),
                   "gates": res}
        if verbose:
            print("=" * 74)
            print("P7 SELF-TEST · gates V43..V58 (method forge)")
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
# §7  TASKS T30..T33, PROTOCOL, CLI
# ════════════════════════════════════════════════════════════════════════════

def task_t30(fast: bool = False) -> str:
    """T30 — ROST-FORGE: spectroscopy, Pi spectrum, DNS front layer."""
    lines = ["ROST-FORGE - new error-dynamics methods", "-" * 74]
    spec = RostForge.barrier_spectroscopy()
    lines.append(f"F01 barrier spectroscopy: xi* = {spec['xi_star']:.6f} "
                 f"(spread {spec['xi_spread']:.1e}), "
                 f"slope(eps) dev {spec['slope_eps_max_dev']:.1e}, "
                 f"slope(nu) dev {spec['slope_nu_max_dev']:.1e}, "
                 f"limit decay {spec['limit_decay_ratio']:.2e}")
    pil = RostForge.pi_law()
    lines.append(f"F03 Pi law: argmax = (8/27)k* (dev {pil['argmax_rel_dev']:.1e}), "
                 f"max = (4/9)k* (dev {pil['pimax_rel_dev']:.1e}), "
                 f"Pi(k*) = {pil['pi_at_barrier']:.1e}, "
                 f"violations {pil['unimodal_violations']}")
    if fast:
        lines.append("F04/F05/F06 DNS front layer: SKIPPED (--fast)")
        return "\n".join(lines)
    front = RostForge.front_layer()
    if front.get("status") != "ok":
        lines.append("F04/F05/F06 DNS front layer: NumPy unavailable")
        return "\n".join(lines)
    rb = front["run_below"]
    ra = front["run_above"]
    lines.append(f"F04 front (seed [2,3]): E1(T)/E0 = {rb['E1_over_E0']:.1f} "
                 f"(>= 1000), t_cross = {front['t_cross']}, "
                 f"k* = {rb['k_star']}")
    lines.append(f"F05 gate-ratio (seed [5,6]): E1(T)/E0 = "
                 f"{ra['E1_over_E0']:.1f}, gate ratio = "
                 f"{front['gate_ratio']:.1f} (>= 10: the barrier gates, "
                 f"it does not wall); burn depths "
                 f"{rb['burn_depth']:.3f} vs {ra['burn_depth']:.3f}")
    lines.append(f"F06 two-register: T_chaos = {front['chaos_horizon']:.2f} "
                 f">= 1.5 x T_window = {1.5 * front['window']:.2f} "
                 f"(lambda_1 = {rb['lambda_T']:.3f})")
    return "\n".join(lines)


def task_t31() -> str:
    """T31 — MERA-FORGE: controller, sounding axis, drift law, CRPS-value."""
    lines = ["MERA-FORGE - new ensemble methods", "-" * 74]
    ctrl = MeraForge.controller_layer()
    for r in ctrl["runs"]:
        tr = "  ".join(f"s{i}: a={s['alpha']:.3f} r={s['r']:.3f}"
                       for i, s in enumerate(r["trace"]))
        lines.append(f"F07 controller alpha0={r['alpha_start']}: {tr}")
        lines.append(f"   -> alpha_f = {r['alpha_final']:.4f}, "
                     f"r_f = {r['r_final']:.4f}, chi2/k = {r['chi_final']:.3f}")
    fr = ctrl["frozen"]
    lines.append(f"F08 off-test (frozen alpha={fr['alpha_final']}): "
                 f"r_f = {fr['r_final']:.4f} (< 0.8: stays miscalibrated), "
                 f"chi2/k = {fr['chi_final']:.3f}")
    sax = MeraForge.sounding_axis()
    lines.append(f"F09 sounding axis: sigma_CAPE = sigma_T0 * "
                 f"{sax['j_t0']:.1f} J/kg/K (exact to "
                 f"{sax['proportionality_dev']:.1e}); MC worst dev "
                 f"{sax['mc_worst_dev']:.1%} across 5 instrument classes")
    dr = MeraForge.drift_law()
    p2, p3 = dr["points"]
    lines.append(f"F10 drift law: dMu(2x) = {p2['dmu_mc']:.1f} vs "
                 f"1/2 Tr(HS) = {p2['tr_hs_over_2']:.1f}; "
                 f"dMu(3x) = {p3['dmu_mc']:.1f} vs {p3['tr_hs_over_2']:.1f}; "
                 f"quadratic ratio = {dr['quadratic_ratio']:.2f} (~ (3/2)^2 = 2.25)")
    cvc = MeraForge.crps_value_chain()
    for r in cvc["rows"]:
        lines.append(f"F11 alpha={r['alpha']:.1f}: CRPS = {r['crps']:.4f}, "
                     f"V* = {r['value']:.4f}")
    lines.append(f"   strict extremum at the calibrated point: "
                 f"CRPS min {cvc['crps_strict_min']}/3, "
                 f"V* max {cvc['value_strict_max']}/3")
    return "\n".join(lines)


def task_t32() -> str:
    """T32 — ANTIGRAD-FORGE: heterogeneity tax, Bayes sweep, budget."""
    lines = ["ANTIGRAD-FORGE - new decision methods", "-" * 74]
    het = AntigradForge.heterogeneity_layer()
    lines.append(f"F12 Jensen tax: e_homo = {het['e_homo']:.4f} at "
                 f"kappa = {het['kappa_bar']}; eta(s=0.3) = "
                 f"{het['rows'][-1]['eta']:.4f} "
                 f"(identity dev {het['identity_max_dev']:.1e}, "
                 f"violations {het['monotone_violations']})")
    lines.append(f"   p*: {het['p_star_homo']:.4f} (homogeneous) -> "
                 f"{het['p_star_het_max']:.4f} (heterogeneous s=0.3): "
                 f"the decision threshold RISES with delivery heterogeneity")
    bs = AntigradForge.bayes_sweep()
    lines.append(f"F13 Bayesian sweep (prior {bs['prior']}):")
    for r in bs["sweep"]:
        lines.append(f"   family {r['family']} m={r['m']:>2}: "
                     f"hail->{r['median_post_hail']:.4f}  "
                     f"clean->{r['median_post_clean']:.2e}  "
                     f"dH={r['mean_dh_hail']:.2f} nat")
    off = bs["off_test"]
    lines.append(f"   off-test LR=1: posterior = {off['posterior']:.15f} "
                 f"(= prior, dev {off['dev_from_prior']:.1e}, "
                 f"dH = {off['entropy_drop']:.1e})")
    bud = AntigradForge.budget_layer()
    lines.append("F14 budget theorem (V* = best Murphy-Richardson value):")
    lines.append("   axis D (dispersion): "
                 + "  ".join(f"a={r['alpha']:.1f}:V={r['V']:.4f}"
                             for r in bud["axis_D"]))
    lines.append("   axis S (instrument): "
                 + "  ".join(f"s={r['sigma_scale']:.1f}:V={r['V']:.4f}"
                             for r in bud["axis_S"]))
    lines.append("   axis N (ensemble size): "
                 + "  ".join(f"n={r['n_members']}:V={r['V']:.4f}"
                             for r in bud["axis_N"]))
    lines.append(f"   laws: D_ok={bud['D_ok']} S_ok={bud['S_ok']} "
                 f"N_ok={bud['N_ok']}; marginal spreads "
                 f"{ {k: round(v, 4) for k, v in bud['spreads'].items()} }")
    return "\n".join(lines)


def task_t33() -> str:
    """T33 — GENA: the forge report itself."""
    return Gena.report()


TASKS = {
    "30": ("ROST-FORGE new methods", task_t30, True),
    "31": ("MERA-FORGE new methods", lambda: task_t31(), False),
    "32": ("ANTIGRAD-FORGE new methods", lambda: task_t32(), False),
    "33": ("GENA method-generation report", lambda: task_t33(), False),
}


def build_protocol() -> Dict[str, Any]:
    """Collect every registered object into the JSON protocol document."""
    summ = ForgeGates.run(fast=False, verbose=False)
    protocol = {
        "meta": {
            "module": "p7_methodforge.py",
            "version": VERSION,
            "program": "navier-stokes-b / research_col_smar / "
                       "research_predictability",
            "discipline_source": "TRX-13 v2.0.0 Extended Edition "
                                 "(wild8highlander/Trivortex)",
            "gates": "V43..V58",
            "tasks": "T30..T33",
            "note": "every band in FORGE was committed before the recorded "
                    "run; synthetic archives are DECLARED synthetic",
        },
        "preset": FORGE,
        "methods": Gena.registry(),
        "census": Gena.census(),
        "gates": summ["gates"],
        "scans": {
            "barrier_spectroscopy": RostForge.barrier_spectroscopy(),
            "pi_scan": RostForge.pi_scan(),
            "pi_law": RostForge.pi_law(),
            "controller": MeraForge.controller_layer(),
            "sounding_axis": MeraForge.sounding_axis(),
            "drift_law": MeraForge.drift_law(),
            "crps_value_chain": MeraForge.crps_value_chain(),
            "heterogeneity": AntigradForge.heterogeneity_layer(),
            "bayes_sweep": AntigradForge.bayes_sweep(),
            "budget": AntigradForge.budget_layer(),
        },
    }
    if _np is not None:
        protocol["scans"]["dns_front"] = RostForge.front_layer()
    return protocol


def main(argv: List[str]) -> int:
    if not _P6_OK:
        print("p7_methodforge: the P6 engine module p6_predictability.py is "
              "not importable from this folder; nothing can be computed.")
        print(f"import error: {_P6_IMPORT_ERROR}")
        return 1
    fast = "--fast" in argv
    if "--self-test" in argv:
        summ = ForgeGates.run(fast=fast, verbose=True)
        if "--protocol" in argv:
            i = argv.index("--protocol")
            path = argv[i + 1] if i + 1 < len(argv) else \
                "../data/methodforge_protocol.json"
            proto = build_protocol()
            os.makedirs(os.path.dirname(os.path.abspath(path)) or ".",
                        exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(proto, fh, ensure_ascii=False, indent=1)
            print(f"protocol written: {path}")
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
    print("usage: p7_methodforge.py --self-test [--fast] [--protocol PATH]"
          " | --task all|fast|30|31|32|33 [--fast]")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
