#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Numerical verification of the claims of the module CaptureCycle.lean.

Every claim of the Lean module `verification/lean4/CaptureCycle.lean` that
carries numerical content is checked here at 50 significant digits (mpmath,
80-digit working precision). The result is capture_cycle_lean.json.

Audit fixes (December 2026 review):
  * the triad-execution check is REAL now: it reads the executed protocol
    series of the live Kirchhoff triad from
    `papers/correction-b/derivation/capture_cycle.json` (block
    `protocol_per_cycle`) and compares it against Omega_0 cos^n(theta_b) and
    -ln cos(theta_b) with explicit tolerances (checks triad_execution_*);
    P1 (transit 16.03) and P4 (equilateralness) are checked against the same
    artifact. No more empty OKs: if the artifact is missing the checks are
    reported as SKIPPED and excluded from the passed counter;
  * the old `kStar_eta_exact` check (x * (1/x) = 1) is replaced by the
    K41-route eta ratio (eta_b/eta = (eps/eps_b)^(1/4)) and labelled as
    DEFINITIONAL (P3 is not falsifiable by algebra);
  * the dual time convention is checked explicitly: per capture cycle
    (0.194760%) and per revolution (cos^{1/(2+sqrt3/pi)}theta_b, 0.076382%,
    e-folding time 1308.7 revolutions);
  * the chord-share disambiguation is checked: chord share 2*sqrt(3)/(4pi+2sqrt3)
    = 0.21609 = 2*sqrt(3)*b, NOT b; the alternative chord-share calibration
    would predict a 2.363% decrement per cycle (12.13x the radius-share one);
  * the hardcoded author-machine path is removed.

Run: python3 verification/lean4/capture_cycle_check.py
"""
import json
import os
import sys
from mpmath import mp, mpf, pi, sqrt as msqrt, sin as msin, cos as mcos, log as mlog, asin as marcsin, exp as mexp

mp.dps = 80

RESULTS = {}
CHECKS = []
SKIPPED = []


def check(name, ok, detail):
    CHECKS.append({"name": name, "ok": bool(ok), "detail": detail})
    print(("OK  " if ok else "FAIL") + f"  {name}: {detail}")


def skip(name, detail):
    """A check that cannot run here (artifact absent) — never counted as OK."""
    SKIPPED.append({"name": name, "detail": detail})
    print(f"SKIP  {name}: {detail}")


def repo_file(relpath):
    """Locate a file inside the repository, relative to this script or cwd."""
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(here, "../../", relpath),
        os.path.join(here, "../../../", relpath),
        os.path.join(os.getcwd(), relpath),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None

# --- 1. The constant and the cycle path -------------------------------------------------
b = 1 / (4 * pi + 2 * msqrt(3))
b_pinned = mpf("0.062381194121028227546339671639402081186993306823604")
check("b_eq_denominator", abs(b - b_pinned) < mpf(10) ** (-49),
      f"b = {mp.nstr(b, 50)}")
RESULTS["b"] = mp.nstr(b, 50)

P_over_R = 4 * pi + 2 * msqrt(3)
check("P_over_R_16_0304", abs(P_over_R - mpf("16.0304722294")) < mpf("1e-10"),
      f"P/R = {mp.nstr(P_over_R, 14)}")
RESULTS["P_over_R"] = mp.nstr(P_over_R, 14)

# path decomposition: 2piR + sqrt3 R + 2piR + sqrt3 R = (4pi + 2sqrt3) R
R = mpf(1)
path = 2 * pi * R + msqrt(3) * R + 2 * pi * R + msqrt(3) * R
check("cyclePath_decomposition", abs(path - (4 * pi + 2 * msqrt(3)) * R) == 0,
      f"path = {mp.nstr(path, 30)}")

# triad chord: 2R sin(pi/3) = sqrt3 R
chord = 2 * R * msin(pi / 3)
check("chord_eq_side", abs(chord - msqrt(3) * R) < mpf(10) ** (-70),
      f"2R sin(pi/3) = {mp.nstr(chord, 30)}")

# the RADIUS share and scale invariance
s1, s5 = R / path, mpf(5) / (mpf(5) * path)
check("braking_share_radius", abs(s1 - b) < mpf(10) ** (-70),
      "R/P = b exactly (the constant is the radius share, NOT the chord share)")
check("scale_invariance", abs(s1 - s5) < mpf(10) ** (-70),
      "R/P does not depend on R")

# --- 1b. Chord-share disambiguation (audit fix #1) ----------------------------------------
chord_share = 2 * msqrt(3) / (4 * pi + 2 * msqrt(3))
check("chord_share_0_2161", abs(chord_share - mpf("0.21609479530887568414")) < mpf("1e-18")
      and mpf("0.216") < chord_share < mpf("0.217"),
      f"chord share = 2sqrt3/(4pi+2sqrt3) = {mp.nstr(chord_share, 20)} "
      f"({mp.nstr(chord_share * 100, 12)}% of the path)")
check("chord_share_is_2sqrt3_b", abs(chord_share / b - 2 * msqrt(3)) < mpf(10) ** (-60),
      f"chord_share / b = {mp.nstr(chord_share / b, 20)} = 2*sqrt3 ≈ 3.4641 — "
      "b is NOT the chord share")
check("chord_share_ne_b", abs(chord_share - b) > mpf("0.15"),
      f"|chord_share - b| = {mp.nstr(chord_share - b, 12)}")
RESULTS["chord_share"] = mp.nstr(chord_share, 50)

# alternative (rejected) calibration: if the two chords carried the share b
theta_chord = marcsin(chord_share)
dec_chord = 1 - msqrt(1 - chord_share ** 2)
check("chord_calibration_rejected", dec_chord > mpf("0.02"),
      f"the chord-share calibration would decrement {mp.nstr(dec_chord * 100, 10)}% "
      f"per cycle (phi_c = {mp.nstr(theta_chord * 180 / pi, 10)} deg) — "
      f"{mp.nstr(dec_chord / (1 - mcos(marcsin(b))) , 8)}x the radius-share decrement; "
      "excluded by the constant")
RESULTS["chord_calibration_decrement"] = mp.nstr(dec_chord, 30)

# --- 2. Topology b(r,c) = 1/(2 pi r + sqrt3 c) --------------------------------------------
def topo(r, c):
    return 1 / (2 * pi * r + msqrt(3) * c)

hit22 = abs(topo(2, 2) - b) < mpf(10) ** (-60)
check("topo_2_2_eq_b", hit22, f"b(2,2) = {mp.nstr(topo(2, 2), 30)}")
uniq = []
for r in range(1, 21):
    for c in range(1, 21):
        if (r, c) != (2, 2) and abs(topo(r, c) - b) < mpf("1e-12"):
            uniq.append((r, c))
check("topo_unique_among_1..20", uniq == [],
      f"stray hits: {uniq} "
      "(uniqueness of the DECOMPOSITION 4pi+2sqrt3 = 2pi r + sqrt3 c; "
      "the (2,2) identification is the post-factum physical input)")
nearest = min((abs(topo(r, c) - b), (r, c))
              for r in range(1, 21) for c in range(1, 21)
              if (r, c) != (2, 2))
check("topo_nearest_miss", nearest[0] > mpf("0.002"),
      f"nearest miss: b{nearest[1]} deviation {mp.nstr(nearest[0], 6)} "
      f"({mp.nstr(nearest[0] / b * 100, 4)}% of b)")
RESULTS["topo_nearest_miss"] = {"topo": list(nearest[1]),
                                "delta": mp.nstr(nearest[0], 8)}

# --- 3. Cycle angle and per-cycle decrement ------------------------------------------------
theta_b = marcsin(b)
check("theta_b_bounds", b < theta_b < mpf(1) / 16,
      f"theta_b = {mp.nstr(theta_b, 12)} rad = {mp.nstr(theta_b * 180 / pi, 8)} deg")
RESULTS["theta_b_rad"] = mp.nstr(theta_b, 50)
RESULTS["theta_b_deg"] = mp.nstr(theta_b * 180 / pi, 12)

cos_tb = mcos(theta_b)
check("cos_theta_b_eq_sqrt", abs(cos_tb - msqrt(1 - b ** 2)) < mpf(10) ** (-70),
      f"cos theta_b = {mp.nstr(cos_tb, 50)}")
RESULTS["cos_theta_b"] = mp.nstr(cos_tb, 50)
check("braking_per_CYCLE",
      abs((1 - cos_tb) - (1 - msqrt(1 - b ** 2))) < mpf(10) ** (-70)
      and mpf("0.001947") < (1 - cos_tb) < mpf("0.001949"),
      f"braking per CAPTURE CYCLE = {mp.nstr(1 - cos_tb, 12)} "
      f"({mp.nstr((1 - cos_tb) * 100, 8)}%)")
RESULTS["braking_per_cycle"] = mp.nstr(1 - cos_tb, 50)

gamma_step = -mlog(cos_tb)
gamma_closed = -mlog(1 - b ** 2) / 2
check("gamma_step_eq_closed", abs(gamma_step - gamma_closed) < mpf(10) ** (-70),
      f"gamma_step (per cycle) = {mp.nstr(gamma_step, 50)}")
RESULTS["gamma_step"] = mp.nstr(gamma_step, 50)

# --- 4. Dual time convention (audit fix #4) -------------------------------------------------
T_cyc = (2 + msqrt(3) / pi)
check("T_cyc_2_551", abs(T_cyc - mpf("2.5513")) < mpf("1e-4"),
      f"T_cyc/T = {mp.nstr(T_cyc, 12)} turnover periods")
RESULTS["T_cyc_over_T"] = mp.nstr(T_cyc, 30)

gamma_rev = gamma_step / T_cyc
decay_per_rev = mexp(-gamma_rev)
check("gamma_per_revolution", abs(gamma_rev - gamma_step / T_cyc) < mpf(10) ** (-70)
      and mpf("7.6e-4") < gamma_rev < mpf("7.7e-4"),
      f"gamma per revolution = gamma_step/T_cyc = {mp.nstr(gamma_rev, 20)}")
check("decay_per_revolution_eq_cos^1/T",
      abs(decay_per_rev - cos_tb ** (1 / T_cyc)) < mpf(10) ** (-60),
      f"factor per revolution = cos^(1/2.5513) theta_b = {mp.nstr(decay_per_rev, 20)}")
check("braking_per_REVOLUTION",
      mpf("0.000763") < (1 - decay_per_rev) < mpf("0.000765"),
      f"braking per REVOLUTION = {mp.nstr(1 - decay_per_rev, 20)} "
      f"({mp.nstr((1 - decay_per_rev) * 100, 10)}%) — not 0.195%: that is per CYCLE")
e_fold = T_cyc / gamma_step
check("e_fold_revolutions", abs(e_fold - mpf("1308.707805223766004165741738")) < mpf("1e-6"),
      f"e-folding time = T_cyc/gamma_step = {mp.nstr(e_fold, 12)} revolutions (≈ 1309)")
eps_per_rev = mexp(-3 * gamma_rev)
kstar_per_rev = mexp(-(mpf(3) / 4) * gamma_rev)
check("eps_per_revolution", abs(eps_per_rev - cos_tb ** (3 / T_cyc)) < mpf(10) ** (-60),
      f"eps_b/eps per revolution = cos^(3/2.5513) theta_b = {mp.nstr(eps_per_rev, 20)} "
      f"(decrement {mp.nstr((1 - eps_per_rev) * 100, 10)}%)")
check("kstar_per_revolution", abs(kstar_per_rev - cos_tb ** ((mpf(3) / 4) / T_cyc)) < mpf(10) ** (-60),
      f"k*_b/k* per revolution = cos^(0.75/2.5513) theta_b = {mp.nstr(kstar_per_rev, 20)} "
      f"(decrement {mp.nstr((1 - kstar_per_rev) * 100, 10)}%)")
RESULTS["dual_time_convention"] = {
    "per_cycle": {"factor": mp.nstr(cos_tb, 50), "decrement": mp.nstr(1 - cos_tb, 50),
                  "gamma": mp.nstr(gamma_step, 50)},
    "per_revolution": {"factor": mp.nstr(decay_per_rev, 50),
                       "decrement": mp.nstr(1 - decay_per_rev, 50),
                       "gamma": mp.nstr(gamma_rev, 50),
                       "e_fold_revolutions": mp.nstr(e_fold, 30),
                       "eps_factor": mp.nstr(eps_per_rev, 30),
                       "kstar_factor": mp.nstr(kstar_per_rev, 30)},
}

# transit distance in core radii: P/R (prediction P1)
check("transit_prediction_P1", abs(P_over_R - mpf("16.0304722294")) < mpf("1e-9"),
      f"transit = {mp.nstr(P_over_R, 14)} core radii")

# --- 5. Spectral corrections ---------------------------------------------------------------
eps_ratio = (1 - b ** 2) * msqrt(1 - b ** 2)
check("epsRatio_eq_cos_cubed_PER_CYCLE", abs(eps_ratio - cos_tb ** 3) < mpf(10) ** (-70),
      f"eps_b/eps = {mp.nstr(eps_ratio, 50)} (per capture cycle)")
check("epsRatio_lt_one", 0 < eps_ratio < 1, "0 < eps_b/eps < 1")
RESULTS["eps_ratio"] = mp.nstr(eps_ratio, 50)

kstar_ratio = msqrt(msqrt(eps_ratio))
kstar_closed = (1 - b ** 2) ** (mpf(3) / 8)
check("kStarRatio_eq_(1-b^2)^(3/8)", abs(kstar_ratio - kstar_closed) < mpf(10) ** (-70),
      f"k*_b/k* = {mp.nstr(kstar_ratio, 50)} (per capture cycle)")
check("kStarRatio_eq_cos^(3/4)",
      abs(kstar_ratio - cos_tb ** (mpf(3) / 4)) < mpf(10) ** (-70),
      "k*_b/k* = cos^(3/4) theta_b (per capture cycle)")
# P3 — DEFINITIONAL, not falsifiable: eta_b/eta via the K41 exponent (eta ∝ eps^(-1/4))
eta_b_over_eta = (1 / eps_ratio) ** (mpf(1) / 4)
check("kStar_eta_product_k41_DEFINITIONAL",
      abs(eta_b_over_eta - (1 - b ** 2) ** (-mpf(3) / 8)) < mpf(10) ** (-70)
      and abs(kstar_ratio * eta_b_over_eta - 1) < mpf(10) ** (-70),
      "k*_b * eta_b = k* * eta holds by construction (P3 is definitional: "
      "any K41 calibration of eta_b makes the product 1 — not a falsifiable check)")
RESULTS["kstar_ratio"] = mp.nstr(kstar_ratio, 50)
RESULTS["eta_ratio_k41"] = mp.nstr(eta_b_over_eta, 50)

# --- 6. Decay law Omega_n = Omega0 cos^n theta_b (8 cycles, P2) ------------------------------
omega0 = mpf(1)
decay = [omega0 * cos_tb ** n for n in range(1, 9)]
check("decay_8_cycles_algebra", abs(decay[-1] - cos_tb ** 8) == 0,
      f"Omega_8/Omega_0 = {mp.nstr(decay[-1], 20)} (algebraic identity)")

# --- 6b. REAL triad-execution checks (audit fix #3) ------------------------------------------
cc_path = repo_file("papers/correction-b/derivation/capture_cycle.json")
if cc_path is None:
    skip("triad_execution_cos8",
         "papers/correction-b/derivation/capture_cycle.json not found in this checkout "
         "(produced by python3 papers/correction-b/derivation/verify_capture_cycle.py)")
    skip("triad_execution_p2_rate", "same artifact (see above)")
    skip("triad_execution_p4_equilateral", "same artifact (see above)")
else:
    cc = json.load(open(cc_path))
    pc = cc.get("protocol_per_cycle", {})
    meas = pc.get("omega_measured_per_cycle", [])
    exp = pc.get("omega_expected Omega_0 cos^n(theta_b) (n = steps applied before the cycle)", [])
    n_ok = (isinstance(meas, list) and isinstance(exp, list)
            and len(meas) >= 8 and len(exp) >= 8)
    if n_ok:
        worst = max(abs(m / e - 1) for m, e in zip(meas[:8], exp[:8]))
        check("triad_execution_cos8", worst < mpf("1e-9"),
              f"measured Omega_n vs Omega_0 cos^n(theta_b) on the LIVE triad: worst "
              f"relative residual {mp.nstr(mpf(str(worst)), 6)} over {min(len(meas), 8)} cycles "
              f"(tolerance 1e-9; artifact: {os.path.relpath(cc_path)})")
        RESULTS["triad_execution_worst_residual"] = mp.nstr(mpf(str(worst)), 12)
        # P2: the per-cycle decrement RATE against -ln cos(theta_b)
        rates = [-mlog(mpf(str(meas[i])) / mpf(str(meas[i - 1])))
                 for i in range(1, min(len(meas), 8))]
        worst_rate = max(abs(rt - gamma_step) for rt in rates)
        check("triad_execution_p2_rate", worst_rate < mpf("1e-9"),
              f"measured per-cycle decrement rate vs gamma_step = -ln cos(theta_b): "
              f"worst deviation {mp.nstr(mpf(str(worst_rate)), 6)} (tolerance 1e-9)")
        # P4: strict equilateralness under the braked run
        side_dev = pc.get("max side deviation over the run")
        if side_dev is not None:
            check("triad_execution_p4_equilateral", mpf(str(side_dev)) < mpf("1e-12"),
                  f"max side deviation over the 8-cycle braked run = {side_dev:.3e} "
                  "(tolerance 1e-12; the trunk stays equilateral)")
        else:
            skip("triad_execution_p4_equilateral", "field missing in the artifact")
        # skeleton path (P1 cross-check against the walked artifact)
        sp = cc.get("skeleton_path", {})
        if sp.get("abs residual") is not None:
            check("skeleton_path_residual", mpf(str(sp["abs residual"])) < mpf("1e-9"),
                  f"walked path {sp.get('walked path / R (numeric)'):.10f} vs exact "
                  f"{sp.get('exact 4 pi + 2 sqrt(3)'):.10f}, residual {sp['abs residual']:.3e}")
    else:
        skip("triad_execution_cos8", "protocol_per_cycle block missing or malformed")

kt_path = repo_file("papers/correction-b/derivation/kirchhoff_triad.json")
if kt_path is None:
    skip("kirchhoff_triad_step_artifacts",
         "papers/correction-b/derivation/kirchhoff_triad.json not found in this checkout "
         "(produced by python3 papers/correction-b/derivation/kirchhoff_triad.py)")
else:
    kt = json.load(open(kt_path))
    steps = kt.get("protocol_step_artifact", {}).get("steps", {})
    row1 = steps.get("dt = T/1")
    if row1:
        r = mpf(str(row1["omega_ratio_after_T"]))
        check("kirchhoff_step_artifact_per_revolution", abs(r - cos_tb) < mpf("1e-12"),
              f"step artifact dt = T/1: after one REVOLUTION ratio = {mp.nstr(r, 16)} "
              f"= cos theta_b — the artifact's time unit is the revolution; the capture "
              f"cycle is 2.5513 revolutions, so per cycle this convention would give "
              f"cos^2.5513 (NOT the mechanism's cos theta_b per cycle)")
    steps_cyc = kt.get("protocol_step_artifact_per_cycle", {}).get("steps", {})
    rowc = steps_cyc.get("dt = T_cyc/1")
    if rowc:
        rc = mpf(str(rowc["omega_ratio_after_cycle"]))
        check("kirchhoff_step_artifact_per_cycle", abs(rc - cos_tb) < mpf("1e-12"),
              f"step artifact dt = T_cyc/1: after one CAPTURE CYCLE ratio = {mp.nstr(rc, 16)} "
              f"= cos theta_b (the per-cycle convention, dual to the above)")

# --- 7. Bounds of b (claims of Basic/BrakingForm) --------------------------------------------
check("b_gt_062", mpf("0.062") < b, "b > 0.062")
check("b_lt_0624", b < mpf("0.0624"), "b < 0.0624")
check("b_lt_063", b < mpf("0.063"), "b < 0.063")

# --- summary -----------------------------------------------------------------------------------
passed = sum(1 for c in CHECKS if c["ok"])
failed = sum(1 for c in CHECKS if not c["ok"])
total = len(CHECKS)
ok_all = failed == 0
out = {
    "module": "verification/lean4/CaptureCycle.lean",
    "precision_dps": mp.dps,
    "all_ok": ok_all,
    "passed": passed,
    "failed": failed,
    "skipped": len(SKIPPED),
    "results": RESULTS,
    "checks": CHECKS,
    "skipped_checks": SKIPPED,
}
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "results/capture_cycle_lean.json")
os.makedirs(os.path.dirname(dst), exist_ok=True)
json.dump(out, open(dst, "w"), indent=1, ensure_ascii=False)
print(f"\n{'ALL OK' if ok_all else 'FAILURES PRESENT'} — "
      f"{passed}/{total} checks passed, {len(SKIPPED)} skipped (artifacts absent, not counted)")
print(f"results: {dst}")
sys.exit(0 if ok_all else 1)
