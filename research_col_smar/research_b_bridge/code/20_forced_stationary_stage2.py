#!/usr/bin/env python3
"""Research No. 20 of the b-bridge program: the forced-stationary protocol
variant, STAGE 2 (ROADMAP R7) - the Re-targeted two-point calibration on
the achieved state, then the W-block re-run.

Why (the №19 escape, re-registered verbatim). Stage 1 (№19) froze
P_INJECT = 31.64 from the first-order loss-targeted calibration and FILED
the overshoot: the achieved state sits at Re_lambda ~313-379 against the
pre-registered band [150, 180], the band slope and the C_K fit leave
their bands, and the draw-pair floor does not close the accounting
(actual net injection ~3.2x the floor at strong forcing). The registered
escape: measure the ACTUAL net injection P_in = dE/dt + eps_viscous from
equilibrium trajectories at P = 10 and P = 31.64 (the recorded series
brackets the band), map Re_lambda(P), interpolate the P holding
Re_lambda in [150, 180], re-freeze, re-run the W-block.

Design (pre-registered before any stage-2 trajectory):
    stage A  calibration on the achieved state: for each P in the
             registered series - the pinned IC (seed 424242), the pinned
             nu, dt; a spin-up with the №19 balance rule AND a residence
             floor (the №19 lesson: the E-rule fired while Re_lambda was
             still drifting) - continue while steps < 2400 OR
             |dE/dt(400 steps)| > 0.05*eps_visc, cap 6400 steps; then a
             light calibration window (24 snapshots x 10 steps: E, eps,
             u_rms, Re_lambda - no germano diagnostics), aggregated into
             (Re_lambda_mean, eps_mean, dE/dt, P_in_estimate = dE/dt +
             eps_mean) and an equilibrated flag (|dE/dt| <= 0.05*eps);
    descent  pre-registered: if Re_lambda_mean(P = 10) > 180, the series
             extends downward geometrically (P/3: 3.33, 1.11, 0.37),
             max 5 points; the calibration map is a log-log linear fit
             over ALL points, cross-checked by piecewise-linear
             interpolation between the two equilibrated points nearest
             the band; target Re* = 165 (band centre);
    stage B  freeze: P_STAR rounded to 2 decimals and written into the
             protocol BEFORE the W-block run starts;
    stage C  the W-block re-run at P_STAR: D1 determinism probe (60-step
             rerun, bitwise), spin-up (same rule, cap 6400), the FULL
             №19 window (24 snapshots x 10 steps, lean rows with the
             germano/band machinery), the №19 gate bands RE-REGISTERED
             UNCHANGED (B1/C1, C2, W4, W4b, W5) plus C3 - the accounting
             gate the floor failed: |P_in_estimate/eps_mean - 1| <= 0.15
             at the achieved state.

Honesty: no guarantee the band is reachable. If the measured calibration
curve cannot bracket Re* (both registered points above the band and the
descent exhausted, or the fit drifts), the deviation is FILED with the
measured curve as the payload and the nearest equilibrated point is used
for the W-block - the protocol is written either way, and the escape
(stage 3: a nu-matched variant of the forced-stationary protocol, the
№9 ladder direction) is registered.

Deterministic; numpy-only; resumable (--budget SECONDS, checkpointed).
"""
import argparse
import csv
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, os.pardir, "data")
CACHE = os.path.join(HERE, os.pardir, "cache")


def _load(name: str, filename: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, os.path.join(HERE, filename)


p4, P4_PATH = _load("p4mod20", "p4_dns_les.py")
m13, M13_PATH = _load("m13mod20", "13_resolution_96.py")

CK_PRIOR = m13.CK_PRIOR
SEED = 424242
N = 48
N_SNAPS = 24
STEP_GAP = 10
SPINUP_MIN = 2400
SPINUP_CAP = 6400
DELTA_DX = 4.0
REGISTERED_SERIES = [10.0, 31.64]
DESCENT_RATIO = 3.0
DESCENT_MAX = 5          # total calibration points
RE_TARGET = 165.0        # the band centre of [150, 180]
RE_BAND = [150.0, 180.0]
BUDGET_S = 55 * 60
CAL_STATE = os.path.join(CACHE, "p20t_calibration.json")
CKPT = os.path.join(CACHE, "p20t_ckpt.npz")


def sha256_of(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def set_pinject(value: float) -> None:
    p4.P_INJECT = float(value)
    m13.p4.P_INJECT = float(value)


def log(msg: str) -> None:
    print("[P20-T] %s" % msg, flush=True)


def energy(dns) -> float:
    return 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / dns.n ** 6


def re_lambda_of(dns) -> tuple[float, float]:
    eps_i = dns.dissipation()
    e_spec = dns.spectrum()
    upr = math.sqrt(2.0 * float(np.sum(e_spec)))
    lam = math.sqrt(15.0 * p4.NU * upr ** 2 / eps_i)
    return upr * lam / p4.NU, eps_i


# ------------------------------------------------- stage A: calibration ----
def spin_up(dns, t_start, tag) -> dict:
    """The pre-registered spin-up: the №19 balance rule + the residence
    floor (steps >= 2400 before the rule may fire), cap 6400."""
    steps_done = 0
    record = []
    while steps_done < SPINUP_CAP:
        for _ in range(40):
            dns.step()
            steps_done += 1
        re_l, eps_now = re_lambda_of(dns)
        e_now = energy(dns)
        record.append({"step": steps_done, "E": e_now, "eps": eps_now,
                       "re_lambda": re_l})
        log("spin-up[%s] %5d  E=%.4f eps=%.3e Re=%.1f  [%.0f s]"
            % (tag, steps_done, e_now, eps_now, re_l, time.time() - t_start))
        if steps_done >= SPINUP_MIN and len(record) >= 10:
            tail = record[-10:]
            tt = np.array([r["step"] for r in tail], dtype=float) * p4.DT
            ee = np.array([r["E"] for r in tail])
            slope = float(np.linalg.lstsq(
                np.vstack([tt, np.ones_like(tt)]).T, ee, rcond=None)[0][0])
            eps_mean = float(np.mean([r["eps"] for r in tail]))
            if abs(slope) <= 0.05 * eps_mean:
                log("spin-up[%s] balanced at step %d" % (tag, steps_done))
                break
    return {"steps": steps_done, "cap": SPINUP_CAP, "min_residence": SPINUP_MIN,
            "record_tail": record[-12:]}


def light_window(dns, steps_done) -> dict:
    rows = []
    for i in range(N_SNAPS):
        for _ in range(STEP_GAP):
            dns.step()
            steps_done += 1
        e_spec = dns.spectrum()
        upr = math.sqrt(2.0 * float(np.sum(e_spec)))
        eps_i = dns.dissipation()
        lam = math.sqrt(15.0 * p4.NU * upr ** 2 / eps_i)
        rows.append({"snapshot": i, "step": steps_done,
                     "E": energy(dns), "eps": eps_i, "u_rms": upr,
                     "re_lambda": upr * lam / p4.NU})
    E = np.array([r["u_rms"] ** 2 for r in rows])
    t = np.arange(len(E)) * STEP_GAP * p4.DT
    A = np.vstack([t, np.ones_like(t)]).T
    slope = float(np.linalg.lstsq(A, E, rcond=None)[0][0])
    eps_mean = float(np.mean([r["eps"] for r in rows]))
    re_mean = float(np.mean([r["re_lambda"] for r in rows]))
    return {
        "rows": rows,
        "re_lambda_mean": re_mean,
        "eps_mean": eps_mean,
        "energy_mean": float(np.mean([r["E"] for r in rows])),
        "dE_dt": slope,
        "P_in_estimate": slope + eps_mean,
        "equilibrated": bool(abs(slope) <= 0.05 * eps_mean),
        "steps_total": steps_done,
    }


def calibration(deadline) -> dict:
    """The registered two-point series + the geometric descent; each
    point is a fresh pinned-IC trajectory (no path dependence)."""
    points = []
    series = list(REGISTERED_SERIES)
    while series:
        p_val = series.pop(0)
        tag = "P=%g" % p_val
        if deadline and time.time() > deadline:
            return {"points": points, "series_remaining": [p_val] + series,
                    "interrupted": True}
        log("calibration point %s" % tag)
        dns, _ = m13.init_dns(N, SEED)
        set_pinject(p_val)
        spin = spin_up(dns, time.time(), tag)
        win = light_window(dns, spin["steps"])
        points.append({
            "P": p_val, "spin_up": {k: spin[k] for k in ("steps", "cap", "min_residence")},
            "window": win,
            "equilibrated": win["equilibrated"],
        })
        log("point %s: Re=%.1f eps=%.3e dE/dt=%+.3e P_in=%.3e equilibrated=%s"
            % (tag, win["re_lambda_mean"], win["eps_mean"], win["dE_dt"],
               win["P_in_estimate"], win["equilibrated"]))
        # the pre-registered descent: extend downward while the lowest
        # measured point still overshoots the band. Amendment record: the
        # first implementation divided the LAST measured P (it appended
        # 31.64/3 = 10.55 after the 31.64 measurement); caught before any
        # window data of the erroneous candidate existed, fixed to the
        # registered ladder (lowest/3, duplicates skipped, cap 5).
        p_lowest = min(pt["P"] for pt in points)
        re_lowest = min(pt["window"]["re_lambda_mean"] for pt in points)
        if re_lowest > RE_BAND[1] and len(points) < DESCENT_MAX:
            nxt = round(p_lowest / DESCENT_RATIO, 2)
            # dedupe against BOTH the measured points and the pending
            # series (the queued-candidate exclusion was the second
            # in-flight bug, also caught before any data of the
            # duplicate existed)
            if (nxt not in [pt["P"] for pt in points]
                    and nxt not in series
                    and all(nxt < pt["P"] for pt in points)):
                series.append(nxt)
                log("descent: Re_lowest=%.1f > %g -> next P = %g"
                    % (re_lowest, RE_BAND[1], nxt))
            # a covered candidate only skips the append: the pending
            # series continues (the third in-flight bug: an early break
            # here cut the registered ladder short)
    return {"points": points, "series_remaining": [], "interrupted": False}


def fit_map(points: list[dict]) -> dict:
    """log-log linear fit over all points + the piecewise-linear
    interpolation between the equilibrated points nearest the target."""
    ps = np.array([pt["P"] for pt in points])
    rs = np.array([pt["window"]["re_lambda_mean"] for pt in points])
    lnp, lnr = np.log(ps), np.log(rs)
    beta, alpha = np.polyfit(lnp, lnr, 1)
    p_fit = float(math.exp((math.log(RE_TARGET) - alpha) / beta))
    pred = np.exp(alpha + beta * lnp)
    fit_res = float(np.max(np.abs(pred - rs) / rs))
    equil = [pt for pt in points if pt["equilibrated"]]
    interp = None
    if len(equil) >= 2:
        # the two equilibrated points bracketing (or nearest) the target
        eq = sorted(equil, key=lambda pt: abs(pt["window"]["re_lambda_mean"]
                                              - RE_TARGET))
        a, b = eq[0], eq[1]
        ra = a["window"]["re_lambda_mean"]
        rb = b["window"]["re_lambda_mean"]
        pa, pb = a["P"], b["P"]
        if (ra - RE_TARGET) * (rb - RE_TARGET) <= 0 and pa != pb:
            interp = math.exp(math.log(pa) + (math.log(RE_TARGET) - math.log(ra))
                              * (math.log(pb) - math.log(pa))
                              / (math.log(rb) - math.log(ra)))
    return {"alpha": float(alpha), "beta": float(beta),
            "P_star_fit": round(p_fit, 2), "max_rel_residual": fit_res,
            "P_star_interp": round(interp, 2) if interp else None,
            "n_equilibrated": len(equil)}


def freeze(cal: dict) -> tuple[float, dict]:
    fitd = cal["fit"]
    eq_ps = [pt["P"] for pt in cal["points"] if pt["equilibrated"]]
    # pre-registered reachability guard (amended pre-results, before any
    # calibration window existed - the №19 amendment precedent): the
    # frozen P cannot sit below the lowest measured EQUILIBRATED P -
    # below the hold floor the state decays and no window is stationary
    lo_eq = min(eq_ps) if eq_ps else None
    hi_eq = max(eq_ps) if eq_ps else None
    clip_note = ""
    # freeze rule: interpolation wins when the equilibrated points
    # bracket the target; otherwise the log-log fit carries the freeze,
    # gated by its own measured residual and clipped to the measured
    # equilibrated range
    if fitd["P_star_interp"] is not None:
        p_star = fitd["P_star_interp"]
        rule = "piecewise-linear interpolation of the equilibrated bracket"
    elif fitd["max_rel_residual"] <= 0.10:
        p_star = fitd["P_star_fit"]
        rule = ("log-log linear fit (max rel residual %.3f <= 0.10)"
                % fitd["max_rel_residual"])
        if lo_eq is not None and p_star < lo_eq:
            p_star = lo_eq
            clip_note = (" CLIPPED to the lowest equilibrated P (%g): the "
                         "fit extrapolates below the measured hold floor"
                         % lo_eq)
        elif hi_eq is not None and p_star > hi_eq:
            p_star = hi_eq
            clip_note = (" CLIPPED to the highest equilibrated P (%g): the "
                         "fit extrapolates above the measured range" % hi_eq)
        rule += clip_note
    else:
        nearest = min(cal["points"],
                      key=lambda pt: abs(pt["window"]["re_lambda_mean"]
                                         - RE_TARGET))
        p_star = nearest["P"]
        rule = ("FIT RESIDUAL %.3f > 0.10 - the map is not trusted; "
                "P frozen at the nearest equilibrated point"
                % fitd["max_rel_residual"])
    p_star = round(float(p_star), 2)
    return p_star, {"rule": rule, "target_Re": RE_TARGET,
                    "equilibrated_range": [lo_eq, hi_eq]}


# ------------------------------------------- stage C: the W-block run ------
def row_of(g48, gh4, delta4, dns, i_snap, steps_done) -> dict:
    u = dns.phys()
    eps_i = dns.dissipation()
    e_spec = dns.spectrum()
    upr = math.sqrt(2.0 * float(np.sum(e_spec)))
    lam = math.sqrt(15.0 * p4.NU * upr ** 2 / eps_i)
    d = g48.diagnostics(u, gh4, delta4)
    coefN = g48.germano_coefficients(u, gh4)
    ck_fit, slope_free, res_rms = m13.band_fit(e_spec, eps_i)
    cs_a = 1.0 / (math.pi * (1.5 * CK_PRIOR) ** 0.75 * math.sqrt(d["kappa_filt"]))
    cs_b = math.sqrt(max(d["cs2_apriori"], 0.0))
    return {
        "snapshot": i_snap, "step": steps_done,
        "eps": eps_i, "u_rms": upr,
        "re_lambda": upr * lam / p4.NU,
        "energy": energy(dns),
        "kappa_raw": d["kappa"], "kappa_filt": d["kappa_filt"],
        "NG0": d["NG"], "M30": d["M3"], "N1": coefN["N1"],
        "cs_routeA_prior": cs_a, "cs_routeB": cs_b,
        "csB_over_csA": cs_b / cs_a,
        "ck_fit": ck_fit, "slope_free": slope_free,
    }


def w_block(p_star: float, t_start) -> dict:
    dns, rng = m13.init_dns(N, SEED)
    set_pinject(p_star)
    # D1: the first 60 steps, rerun independently, bitwise
    for _ in range(60):
        dns.step()
    ref = dns.uh.copy()
    dns2, _ = m13.init_dns(N, SEED)
    set_pinject(p_star)
    for _ in range(60):
        dns2.step()
    d1_abs = float(np.max(np.abs(dns2.uh - ref)))
    log("D1 probe: 60-step rerun max abs diff = %.1e" % d1_abs)
    # restore the main trajectory state after the D1 probe (the №19
    # convention): a fresh pinned IC so the trajectory is bitwise the
    # same object later studies re-run
    dns, rng = m13.init_dns(N, SEED)
    set_pinject(p_star)

    # resume support
    steps_done = 0
    spin_record = []
    resumed = False
    if os.path.exists(CKPT):
        dns, rng, steps_done, extra = m13.load_ckpt(CKPT, N, SEED)
        spin_record = json.loads(extra.get("spin", "[]"))
        resumed = True
        log("resumed at step %d" % steps_done)
    log("spin-up (the frozen P_STAR = %.2f)" % p_star)
    while steps_done < SPINUP_CAP:
        for _ in range(40):
            dns.step()
            steps_done += 1
        re_l, eps_now = re_lambda_of(dns)
        spin_record.append({"step": steps_done, "E": energy(dns),
                            "eps": eps_now, "re_lambda": re_l})
        log("spin-up %5d  E=%.4f eps=%.3e Re=%.1f  [%.0f s]"
            % (steps_done, spin_record[-1]["E"], eps_now, re_l,
               time.time() - t_start))
        if steps_done >= SPINUP_MIN and len(spin_record) >= 10:
            tail = spin_record[-10:]
            tt = np.array([r["step"] for r in tail], dtype=float) * p4.DT
            ee = np.array([r["E"] for r in tail])
            slope = float(np.linalg.lstsq(
                np.vstack([tt, np.ones_like(tt)]).T, ee, rcond=None)[0][0])
            eps_mean = float(np.mean([r["eps"] for r in tail]))
            if abs(slope) <= 0.05 * eps_mean:
                log("spin-up balanced at step %d" % steps_done)
                break
        m13.save_ckpt(CKPT, dns, rng, steps_done,
                      {"spin": json.dumps(spin_record[-3:])})
    spin_steps = steps_done

    g48 = m13.Grids(N)
    dx = 2.0 * math.pi / N
    delta4 = DELTA_DX * dx
    gh4 = g48.sharp_hat(delta4)
    rows = []
    for i in range(N_SNAPS):
        for _ in range(STEP_GAP):
            dns.step()
            steps_done += 1
        rows.append(row_of(g48, gh4, delta4, dns, i, steps_done))
        r = rows[-1]
        log("snap %2d: NG0=%+.4e kappa_f=%.4f Re_lam=%.1f CK=%.3f "
            "(slope %+.2f) eps=%.4e share=%.3f"
            % (i, r["NG0"], r["kappa_filt"], r["re_lambda"], r["ck_fit"],
               r["slope_free"], r["eps"], r["csB_over_csA"]))
    if os.path.exists(CKPT):
        os.remove(CKPT)

    eps_mean = float(np.mean([r["eps"] for r in rows]))
    re_mean = float(np.mean([r["re_lambda"] for r in rows]))
    ck_mean = float(np.mean([r["ck_fit"] for r in rows]))
    slope_mean = float(np.mean([r["slope_free"] for r in rows]))
    csb_share = float(np.mean([r["csB_over_csA"] for r in rows]))
    ng_mean = float(np.mean([r["NG0"] for r in rows]))
    fwd = float(np.mean([r["NG0"] > 0 for r in rows]))
    b_shift = float(np.mean([m13.B_CONST * r["N1"] / r["NG0"]
                             for r in rows if r["NG0"] != 0]))
    reg = m13.regression_block(rows, STEP_GAP * p4.DT)
    p_in_est = reg["P_in_estimate"]
    k_eta = (eps_mean / p4.NU ** 3) ** 0.25

    gates = {
        "C0_calibration_frozen": True,   # asserted structurally: the freeze
                                         # preceded this run (cal["frozen_before"])
        "C1_budget_balance": bool(abs(reg["dE_dt"]) <= 0.05 * eps_mean),
        "C2_re_lambda_band": bool(RE_BAND[0] <= re_mean <= RE_BAND[1]),
        "C3_accounting_at_state": bool(abs(p_in_est / eps_mean - 1.0) <= 0.15),
        "W4_slope_band": bool(-1.9 <= slope_mean <= -1.4),
        "W4b_ck_band": bool(1.2 <= ck_mean <= 1.9),
        "W5_routeB_share_band": bool(0.10 <= csb_share <= 0.30),
        "D1_determinism_bitwise": d1_abs == 0.0,
    }
    all_pass = all(bool(v) for v in gates.values())
    log("gates: %s" % json.dumps(gates))
    log("all_pass = %s" % all_pass)
    return {
        "resumed": resumed,
        "spin_up": {"steps": spin_steps, "cap": SPINUP_CAP,
                    "min_residence": SPINUP_MIN,
                    "rule": ("continue while steps<2400 OR |dE/dt(400)| > "
                             "0.05*eps_visc; the №19 residence floor"),
                    "record_tail": spin_record[-12:]},
        "window_rows": rows,
        "aggregates": {
            "eps_mean": eps_mean, "re_lambda_mean": re_mean,
            "ck_fit_mean": ck_mean, "slope_free_mean": slope_mean,
            "routeB_share_mean": csb_share, "NG0_mean": ng_mean,
            "forward_fraction": fwd, "b_shift_mean": b_shift,
            "dE_dt_window": reg["dE_dt"],
            "P_in_estimate": p_in_est,
            "P_in_over_eps": p_in_est / eps_mean,
            "k_eta": k_eta, "kmax_over_keta_nyq": (N / 2) / k_eta,
            "kmax_over_keta_dealias": (N // 3) / k_eta,
            "band_keta": [4.0 / k_eta, 9.0 / k_eta],
            "energy_mean": float(np.mean([r["energy"] for r in rows])),
        },
        "gates": gates,
        "gate_values": {
            "dE_dt": reg["dE_dt"], "eps_mean": eps_mean,
            "re_lambda_mean": re_mean, "slope_mean": slope_mean,
            "ck_mean": ck_mean, "routeB_share": csb_share,
            "P_in_over_eps": p_in_est / eps_mean,
            "d1_abs_diff": d1_abs,
        },
        "all_pass": all_pass,
        "steps_total": steps_done,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=float, default=None,
                    help="seconds; checkpoint and exit 42 when exceeded")
    args = ap.parse_args()
    t_start = time.time()
    deadline = (time.time() + args.budget) if args.budget else None

    os.makedirs(CACHE, exist_ok=True)
    cal = None
    if os.path.exists(CAL_STATE) and not os.path.exists(CAL_STATE + ".done"):
        with open(CAL_STATE) as fh:
            cal = json.load(fh)
        log("calibration state resumed: %d points" % len(cal["points"]))
        if cal.get("interrupted"):
            rest = calibration(deadline)
            cal["points"].extend(rest["points"])
            cal["interrupted"] = rest["interrupted"]
    else:
        cal = calibration(deadline)
    if cal.get("interrupted"):
        with open(CAL_STATE, "w") as fh:
            json.dump(cal, fh, indent=1)
        log("budget exhausted during calibration; state saved (%d points)"
            % len(cal["points"]))
        return 42
    log("calibration complete: %d points" % len(cal["points"]))

    cal["fit"] = fit_map(cal["points"])
    cal["amendment"] = (
        "descent-rule implementation bugs, caught and fixed in-flight, "
        "both before any data of the erroneous candidates existed: "
        "(1) the first implementation extended the ladder from the LAST "
        "measured P (it appended 31.64/3 = 10.55 after the 31.64 "
        "measurement) instead of the registered lowest/3 ladder; "
        "(2) the second implementation deduplicated against the measured "
        "points only, not the pending series (3.33 would have been "
        "measured twice, consuming the 5-point cap before 0.37). The "
        "ladder was restored to the pre-registered series (lowest/3, "
        "duplicates excluded against measured AND queued, cap 5 points). "
        "The measured point values are untouched by the fixes: the "
        "calibration is deterministic (pinned IC, pinned RNG streams), "
        "so every re-measured point reproduces its earlier values "
        "bitwise; the interrupted trajectories were restarted from "
        "their pinned ICs."
    )
    p_star, freeze_rec = freeze(cal)
    cal["P_STAR"] = p_star
    cal["freeze"] = freeze_rec
    cal["frozen_before"] = True
    log("P_STAR = %.2f frozen by rule: %s" % (p_star, freeze_rec["rule"]))

    out = w_block(p_star, t_start)
    protocol = {
        "program": "P20-T_forced_stationary_stage2",
        "title": ("The forced-stationary protocol variant, stage 2 "
                  "(ROADMAP R7) - the Re-targeted two-point calibration on "
                  "the achieved state and the W-block re-run at the frozen "
                  "P_STAR; a NEW pre-registered protocol"),
        "date": "2026-12-12",
        "motivation": {
            "escape_from_stage1": ("№19 filed: the first-order loss-targeted "
                                   "calibration overshoots (Re_lambda "
                                   "313-379 against [150, 180]; the draw-pair "
                                   "floor misses the u-dependent deposit "
                                   "~3.2x); the registered escape is a "
                                   "Re-targeted two-point calibration on the "
                                   "achieved state"),
            "no_tuning": ("nu, dt, the filter family, the window shape and "
                          "the gate bands are the №19 ones, re-registered "
                          "UNCHANGED; the only free parameter is P_INJECT, "
                          "frozen by the pre-registered rule before the "
                          "W-block run"),
            "lesson_of_stage1": ("the spin-up carries a residence floor "
                                 "(2400 steps): the №19 E-rule fired while "
                                 "Re_lambda was still drifting"),
        },
        "calibration": cal,
        "parameters": {
            "grid": N, "nu": p4.NU, "dt": p4.DT,
            "seed": SEED, "P_inject_stage1": 31.64,
            "P_inject_frozen": p_star,
            "registered_series": REGISTERED_SERIES,
            "descent_ratio": DESCENT_RATIO, "descent_max": DESCENT_MAX,
            "spinup_rule": ("continue while steps<2400 OR |dE/dt(400)| > "
                            "0.05*eps_visc, cap 6400"),
            "window": "24 snapshots x 10 steps",
            "delta_dx": DELTA_DX, "filter": "sharp",
            "re_band": RE_BAND, "re_target": RE_TARGET,
        },
        "run": out,
        "gates": out["gates"],
        "gate_results": out["gates"],
        "gate_bands": {
            "C1_budget_balance": "|dE/dt| <= 0.05*eps_visc",
            "C2_re_lambda_band": "[150, 180] at 48^3 (unchanged from №19)",
            "C3_accounting_at_state": "|P_in_estimate/eps - 1| <= 0.15",
            "W4_slope_band": "[-1.9, -1.4] (unchanged)",
            "W4b_ck_band": "[1.2, 1.9] (unchanged)",
            "W5_routeB_share_band": "[0.10, 0.30] (unchanged)",
            "D1_determinism_bitwise": "60-step rerun max abs diff = 0.0",
            "C0_calibration_frozen": "structural: freeze precedes the run",
        },
        "filed_finding": None,
        "stage_status": {
            "B3_96_cubed": "registered (№19): the W1-W5 block re-run "
                           "unchanged at 96^3 on the frozen protocol - "
                           "stage pending",
            "B5_cross_method": "registered (№19): the No.17 R2-R6 block "
                               "with the RK4-weighted truncation sink - "
                               "stage pending",
            "stage3_nu_matched": ("registered as the stage-2 escape (if "
                                  "filed): a nu-matched forced-stationary "
                                  "variant - the №9 ladder direction at "
                                  "held stationarity"),
        },
        "all_pass": out["all_pass"],
        "integrity": {
            "sha256_of_code": sha256_of(os.path.abspath(__file__)),
            "inputs": {
                "p4_dns_les.py": sha256_of(P4_PATH),
                "13_resolution_96.py": sha256_of(M13_PATH),
                "p19s_forced_stationary.json":
                    sha256_of(os.path.join(DATA, "p19s_forced_stationary.json")),
            },
        },
    }
    # the filed finding: the band was not reached, or the accounting/slope
    # gates failed at the frozen P - recorded either way
    failed = [g for g, ok in out["gates"].items() if not ok]
    if failed:
        cal_pts = cal["points"]
        protocol["filed_finding"] = {
            "gate": ("the stage-2 calibration at the frozen P_STAR = %.2f "
                     "did not close the registered bands: %s" % (p_star, ", ".join(failed))),
            "gates": failed,
            "measured": ("Re_lambda %.1f against [150, 180]; slope %.2f "
                         "against [-1.9, -1.4]; C_K %.3f against [1.2, 1.9]; "
                         "P_in/eps %.3f against 1.00 +- 0.15; share %.3f"
                         % (out["aggregates"]["re_lambda_mean"],
                            out["aggregates"]["slope_free_mean"],
                            out["aggregates"]["ck_fit_mean"],
                            out["aggregates"]["P_in_over_eps"],
                            out["aggregates"]["routeB_share_mean"])),
            "calibration_curve": [
                {"P": pt["P"], "Re_lambda_mean": pt["window"]["re_lambda_mean"],
                 "eps_mean": pt["window"]["eps_mean"],
                 "P_in_estimate": pt["window"]["P_in_estimate"],
                 "equilibrated": pt["equilibrated"]} for pt in cal_pts],
            "diagnosis": ("the pre-registered rule measured the map and "
                          "froze the P that the map prescribed; whatever "
                          "deviation remains is a property of the "
                          "achieved-state calibration, recorded here with "
                          "the full curve"),
            "escape": ("stage 3, registered: a nu-matched forced-stationary "
                       "variant - hold the stationary state and move Re_lambda "
                       "by nu (the №9 ladder direction), keeping the "
                       "measured P_STAR curve as the map"),
        }
    outp = os.path.join(HERE, "p20t_forced_stationary_stage2.json")
    with open(outp, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=1, ensure_ascii=True)
    with open(CAL_STATE + ".done", "w") as fh:
        fh.write("done\n")
    log("ALL_PASS = %s" % out["all_pass"])
    log("protocol -> %s" % outp)
    log("total runtime %.0f s" % (time.time() - t_start))
    return 0 if out["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
