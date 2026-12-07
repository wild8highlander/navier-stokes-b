#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""derive_constants.py — the canonical constant ledger (80-digit working precision).

Every number quoted anywhere in the audit-fix documentation, in the Lean
docstrings or in the check scripts is derived HERE, once, at 80 significant
digits (mpmath), and written to runstate/artifacts/constants.json.  Downstream
steps (crosscheck_numbers.py, the formalization-map closure) verify the repo
against this ledger, so no published number can drift or be hand-typed.

Output: verification/pipeline/runstate/artifacts/constants.json
"""
import json
import os
import sys
from mpmath import mp, mpf, pi, sqrt as msqrt, sin as msin, cos as mcos, log as mlog, asin as marcsin, exp as mexp

mp.dps = 80

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, "..", "runstate", "artifacts"))

D = 4 * pi + 2 * msqrt(3)            # P/R — the cycle path in radii
b = 1 / D                            # RADIUS share of the cycle path
chord_share = 2 * msqrt(3) / D       # CHORD share of the cycle path
theta_b = marcsin(b)
cos_tb = mcos(theta_b)
sin_tb = msin(theta_b)
gamma_step = -mlog(cos_tb)           # decrement rate per CAPTURE CYCLE
T_ratio = 2 + msqrt(3) / pi          # cycle duration in turnover periods
gamma_rev = gamma_step / T_ratio     # decrement rate per REVOLUTION
decay_per_rev = mexp(-gamma_rev)
e_fold = T_ratio / gamma_step        # e-folding time in revolutions

eps_ratio = (1 - b ** 2) * msqrt(1 - b ** 2)          # = cos^3 theta_b
kstar_ratio = msqrt(msqrt(eps_ratio))                  # = cos^(3/4) theta_b
eta_ratio = eps_ratio ** (-mpf(1) / 4)                 # K41: eta ∝ eps^(-1/4)
eps_per_rev = mexp(-3 * gamma_rev)                     # = cos^(3/T_ratio)
kstar_per_rev = mexp(-(mpf(3) / 4) * gamma_rev)        # = cos^((3/4)/T_ratio)

chord_share_calib = 1 - msqrt(1 - chord_share ** 2)    # rejected calibration
dec_radius = 1 - cos_tb

# complex-plane quantities (Section 8 of CaptureCycle.lean)
w_re, w_im = -mpf(1) / 2, msqrt(3) / 2                 # omega = e^{2 i pi / 3}
normSq_wm1 = (w_re - 1) ** 2 + w_im ** 2               # |omega-1|^2 = 3
chord_mod = msqrt(normSq_wm1)                          # |omega-1| = sqrt(3)
sqrt_D2m1 = msqrt(D ** 2 - 1)
sqrt_D2m1_over_D = sqrt_D2m1 / D                       # = cos theta_b
DmSqrt_over_D = (D - sqrt_D2m1) / D                    # = 1 - cos theta_b

TABLE = [
    ("b", "1/(4*pi + 2*sqrt(3))", b, "the constant = RADIUS share of the cycle path (one radius of path per cycle)"),
    ("chord_share", "2*sqrt(3)/(4*pi + 2*sqrt(3))", chord_share, "chord share of the path = 2*sqrt(3)*b; NOT the constant"),
    ("chord_share_over_b", "chord_share / b", chord_share / b, "= 2*sqrt(3): the chord share is 2*sqrt(3) ~= 3.4641 times b"),
    ("arc_share", "4*pi/(4*pi + 2*sqrt(3))", 4 * pi / D, "the two revolutions' share of the path"),
    ("theta_b_rad", "arcsin(b)", theta_b, "the braking angle"),
    ("theta_b_deg", "arcsin(b) in degrees", theta_b * 180 / pi, "the braking angle in degrees"),
    ("cos_theta_b", "cos(arcsin(b)) = sqrt(1-b^2)", cos_tb, "vorticity factor per CAPTURE CYCLE"),
    ("sin_theta_b", "sin(arcsin(b)) = b", sin_tb, "= b exactly"),
    ("braking_per_cycle", "1 - cos(theta_b)", dec_radius, "vorticity decrement per CYCLE (fraction)"),
    ("gamma_step", "-ln cos(theta_b) = -ln(1-b^2)/2", gamma_step, "decrement RATE per cycle"),
    ("T_ratio", "2 + sqrt(3)/pi", T_ratio, "cycle duration in turnover periods"),
    ("gamma_rev", "gamma_step / T_ratio", gamma_rev, "decrement RATE per revolution"),
    ("decay_per_rev", "exp(-gamma_rev) = cos^(1/T_ratio) theta_b", decay_per_rev, "vorticity factor per REVOLUTION"),
    ("braking_per_rev", "1 - decay_per_rev", 1 - decay_per_rev, "vorticity decrement per revolution (fraction)"),
    ("e_fold_revolutions", "T_ratio / gamma_step", e_fold, "e-folding time in revolutions"),
    ("eps_ratio_cycle", "(1-b^2)^(3/2) = cos^3 theta_b", eps_ratio, "eps_b/eps per cycle"),
    ("eps_dec_cycle", "1 - eps_ratio_cycle", 1 - eps_ratio, "eps decrement per cycle (fraction)"),
    ("kstar_ratio_cycle", "(1-b^2)^(3/8) = cos^(3/4) theta_b", kstar_ratio, "k*_b/k* per cycle"),
    ("kstar_dec_cycle", "1 - kstar_ratio_cycle", 1 - kstar_ratio, "k* decrement per cycle (fraction)"),
    ("eta_ratio_k41", "(1-b^2)^(-3/8)", eta_ratio, "eta_b/eta by the K41 exponent (DEFINITIONAL)"),
    ("eps_factor_per_rev", "cos^(3/T_ratio) theta_b", eps_per_rev, "eps_b/eps per revolution"),
    ("eps_dec_per_rev", "1 - eps_factor_per_rev", 1 - eps_per_rev, "eps decrement per revolution (fraction)"),
    ("kstar_factor_per_rev", "cos^((3/4)/T_ratio) theta_b", kstar_per_rev, "k*_b/k* per revolution"),
    ("kstar_dec_per_rev", "1 - kstar_factor_per_rev", 1 - kstar_per_rev, "k* decrement per revolution (fraction)"),
    ("chord_calibration_decrement", "1 - sqrt(1 - chord_share^2)", chord_share_calib, "REJECTED: decrement if the chords carried the share"),
    ("chord_calib_vs_radius", "chord_calibration_decrement / braking_per_cycle", chord_share_calib / dec_radius, "rejection factor (~12.13x)"),
    ("D_over_R", "4*pi + 2*sqrt(3)", D, "the cycle path in radii = P/R (prediction P1 transit)"),
    ("sqrt_D2_minus_1", "sqrt(P^2 - R^2)/R", sqrt_D2m1, "the radius-free share of the path (in radii)"),
    ("sqrt_D2m1_over_D", "sqrt(D^2-1)/D", sqrt_D2m1_over_D, "= cos theta_b: real part of the braking unit"),
    ("DmSqrt_over_D", "(D - sqrt(D^2-1))/D", DmSqrt_over_D, "= 1 - cos theta_b: the radius shortfall"),
    ("chord_modulus", "|e^(2 i pi/3) - 1|", chord_mod, "= sqrt(3): the chord from the rotation alone"),
    ("normSq_omega_minus_1", "|e^(2 i pi/3) - 1|^2", normSq_wm1, "= 3"),
]

def n(x, digits=50):
    return mp.nstr(x, digits)

def main():
    os.makedirs(ART, exist_ok=True)
    out = {
        "ledger": "verification/pipeline/steps/derive_constants.py",
        "precision_dps": mp.dps,
        "note": "canonical 80-digit derivation of every published constant; "
                "generated, never hand-typed",
        "constants": [{"symbol": s, "expression": e, "value": n(v),
                       "digits": 50, "note": note} for s, e, v, note in TABLE],
    }
    dst = os.path.join(ART, "constants.json")
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    for s, e, v, note in TABLE:
        print(f"{s:28s} = {n(v, 40)}")
    # hard identities the ledger itself must satisfy
    assert abs(sqrt_D2m1_over_D - cos_tb) < mpf(10) ** (-70)
    assert abs(DmSqrt_over_D - dec_radius) < mpf(10) ** (-70)
    assert abs(chord_mod - msqrt(3)) < mpf(10) ** (-70)
    assert abs(sin_tb - b) < mpf(10) ** (-75)
    assert abs((chord_share + 4 * pi / D) - 1) < mpf(10) ** (-70)
    print(f"\nidentities OK; ledger written: {dst}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
