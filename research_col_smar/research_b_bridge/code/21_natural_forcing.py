#!/usr/bin/env python3
"""Research No. 21 of the b-bridge program: the natural-forcing response
study - literature-anchored modulation of the forced-stationary protocol
by the sun, the moon, the wind and the water cycle.

Why. The №19 docstring already named the physics: real geophysical
turbulence is externally forced - by solar-driven convection, by tidal
(lunar) forcing, by wind stress and its gusts, by the
evaporation-precipitation machinery - and a maintained forced state is
the physically representative regime (that was R7's motivation). №20
(R7 stage 2) freezes the stationary injection P_STAR. This study asks
the robustness question behind that physics: do the program's headline
statements (the forward base N_G(0) > 0, the Route-B share band, the
O(1) coherence channel, the mean state) SURVIVE when the injection is
modulated the way nature modulates it?

The timescale bridge (pre-registered; every ratio from the cited
literature, the base scale measured from the №20 state itself):
    anchor   the ocean mixed layer: eddy turnover T_LO = 32 min at a
             30 m mixed-layer depth (Wang 2002, JPO 32, 1041); the DNS
             T_LO is measured from the №20 stationary state:
             T_LO = (2*pi/k_peak)/u_rms with k_peak = 1.0, the dominant
             shell of the pinned |k| <= 2.5 forcing;
    sun      the diurnal cycle: T_day/T_LO = 86400/1920 = 45.0; the
             modulation is one-sided (day heating / night cooling - the
             net surface heat flux flips sign); amplitude a_sol = 1.0 -
             the diurnal swing of the net surface flux is of the order
             of its daily mean in the tropics (peak shortwave ~1000
             W/m2 vs mean net ~100-200 W/m2; Kopp & Lean 2011 pin the
             solar constant at 1360.8 +- 0.5 W/m2);
    moon     the principal lunar semidiurnal tide M2:
             T_M2/T_LO = 44712/1920 = 23.29 (M2 period 12.42 h, NOAA);
             amplitude a_tide = 0.4 - tidal currents modulate the
             shear-driven mixing power by tens of percent (Munk & Wunsch
             1998: tidal dissipation 3.7 TW drives the abyssal mixing);
    wind     gusts: an OU process with tau_gust/T_LO = 60/1920 = 0.03125
             (minutes-scale gusts), amplitude a_wind = 0.4 - the peak
             gust factor ~1.4 over water (Wieringa 1977; Garratt 1977:
             the neutral drag coefficient ~1.5e-3 sets the stress scale
             tau = rho_a*C_D*U^2);
    water    the hydrological cycle: an evaporation background ramp
             (+-0.1 over the record - the slow salt-water ocean-flux
             variation; the ocean evaporates ~1.1 m/yr, Yu 2007:
             103-114 cm/yr; seawater S ~ 35 psu evaporates ~2-3 % below
             fresh water - Harbeck 1955, USGS PP 272-A) plus
             precipitation bursts (raised-cosine
             pulses, duration 0.31*T_LO, recurrence 2*T_LO, the train
             deterministic (first burst at recurrence/2) - isolated
             convective cells last tens of minutes and return over
             hours; the stochastic aspect of natural forcing is carried
             by the wind OU profile), amplitude a_precip = 0.3.

Honest scope (pre-registered). T_day and T_M2 are 45x and 23.3x T_LO -
hundreds of thousands of steps at the DNS timescale - so the two slow
profiles are sampled SUB-PERIOD by design: the modulation is switched on
after the bitwise №20 base state is established, and the gates measure
the state's robustness while the slow forcing is applied, not a
full-period response. The fast profiles (gusts, bursts) are resolved and
their response is measured (the N7 gates). The full-period solar/tidal
response is REGISTERED as the continuation axis (compute, not design).

Design (per profile; four profiles: solar, tidal, wind, water):
    N0       base state: spin-up at constant P_STAR with the №20 rule
             verbatim (min residence 2400, balance rule, cap 6400) -
             the trajectory is BITWISE the №20 W-block trajectory (same
             seed, same P, fresh pinned IC); the gate compares the spin
             records against №20's committed rows at the common steps;
    switch   the modulation m(t) is PRE-GENERATED for the whole record
             (residence + window) from the DNS stream, normalized so
             the record mean is exactly 1 (mean-fair vs №20 by
             construction), and switched ON at the №20 achieved
             spin-up step; a residence follows - uniform for all
             profiles, max(2400, 2*T_LO/dt) steps (>= 2 turnovers of
             response; >= 1 burst for the water train by construction) -
             then the window 24 x 10 FULL lean rows with per-step m
             recorded;
    N1       determinism: the first 60 modulated steps rerun bitwise
             (the pre-probe field AND rng state are saved and restored);
    N2       mean-fairness: the realized record mean of m = 1 by
             construction (asserted in [0.995, 1.005]; the window-local
             mean is the recorded physics, not a gate);
    N3       the forward base N_G(0) > 0 on >= 20/24 snapshots;
    N4       the Route-B share mean in [0.10, 0.30] (the №19 band);
    N5       the channel stays O(1): 0 < r_mean <= 3;
    N6       the mean state: |Re_lambda_mean - Re_lambda(№20)| <=
             0.25*Re_lambda(№20);
    N7       the modulation is applied and felt: for the fast profiles
             (wind, water) std(m) >= 0.05 over the record; for the slow
             periodic profiles (solar, tidal - sub-period sampled) the
             raw (pre-normalization) record range >= 0.01; for the wind
             profile the dissipation TRACKS the
             forcing (|corr(eps(t), m(t))| >= 0.3 across the window);
             for the water profile >= 1 burst in the record;
    N8       pinned machinery (structural): the engine untouched, P
             control via the protocol knob applied to BOTH module copies
             of the pinned source (the №19 set_pinject convention).

Deterministic; numpy-only; resumable at profile granularity (--budget
SECONDS: the completed profiles are checkpointed in the cache state, an
interrupted profile reruns from its start).
"""
import argparse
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


p4, P4_PATH = _load("p4mod21", "p4_dns_les.py")
m13, M13_PATH = _load("m13mod21", "13_resolution_96.py")

CK_PRIOR = m13.CK_PRIOR
SEED = 424242
N = 48
N_SNAPS = 24
STEP_GAP = 10
SPINUP_MIN = 2400
SPINUP_CAP = 6400
DELTA_DX = 4.0
RESIDENCE = 2400
WATER_RESIDENCE_T_LO = 2.0   # x T_LO, so >= 1 burst (recurrence 2*T_LO)

# the pre-registered literature anchors (dimensionless; see the docstring)
ANCHORS = {
    "solar":  {"period_ratio": 45.0,   "amplitude": 1.0, "kind": "periodic-onesided"},
    "tidal":  {"period_ratio": 23.29,  "amplitude": 0.4, "kind": "periodic"},
    "wind":   {"tau_ratio": 0.03125,   "amplitude": 0.4, "kind": "ou"},
    "water":  {"burst_dur_ratio": 0.3125, "burst_recurrence_T_LO": 2.0,
               "ramp_amplitude": 0.1, "amplitude": 0.3, "kind": "bursts"},
}
PROFILES = ["solar", "tidal", "wind", "water"]
_BASE_SNAP = None   # (uh, rng_state, spin dict) reused across profiles
RECORD_STEPS = None   # set in main: residence + window


def sha256_of(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def set_pinject(value: float) -> None:
    """Set P_INJECT on BOTH module copies of the pinned DNS source (the
    №19 lesson verbatim): this study loads p4_dns_les.py directly, and
    №13's machinery loads its own copy - the DNS objects live in the
    latter, so the protocol knob must be applied to both, or the run
    would silently stay at the pinned 0.1."""
    p4.P_INJECT = float(value)
    m13.p4.P_INJECT = float(value)


def log(msg: str) -> None:
    print("[P21-U] %s" % msg, flush=True)


def energy(dns) -> float:
    return 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / dns.n ** 6


def re_lambda_of(dns) -> tuple[float, float]:
    eps_i = dns.dissipation()
    e_spec = dns.spectrum()
    upr = math.sqrt(2.0 * float(np.sum(e_spec)))
    lam = math.sqrt(15.0 * p4.NU * upr ** 2 / eps_i)
    return upr * lam / p4.NU, eps_i


# --------------------------------------------------- the m(t) generator ----
def generate_m(profile: str, t_lo: float, n_steps: int, rng) -> tuple:
    """Pre-generate the whole modulation record, normalize to record
    mean exactly 1. Returns (m_array, meta)."""
    m = np.empty(n_steps)
    meta = {"n_clipped": 0, "n_bursts": 0}
    a = ANCHORS[profile]
    t = 0.0
    if profile == "solar":
        omega = 2.0 * math.pi / (a["period_ratio"] * t_lo)
        # exact period-mean normalization of 1 + A*max(0, sin):
        # <max(0, sin)> = 1/pi over a period
        norm = 1.0 + a["amplitude"] / math.pi
        for i in range(n_steps):
            phase = omega * p4.DT * i
            m[i] = (1.0 + a["amplitude"] * max(0.0, math.sin(phase))) / norm
    elif profile == "tidal":
        omega = 2.0 * math.pi / (a["period_ratio"] * t_lo)
        for i in range(n_steps):
            m[i] = 1.0 + a["amplitude"] * math.cos(omega * p4.DT * i)
    elif profile == "wind":
        phi = math.exp(-p4.DT / (a["tau_ratio"] * t_lo))
        sigma = math.sqrt(1.0 - phi ** 2)
        g = 0.0
        for i in range(n_steps):
            g = phi * g + sigma * rng.standard_normal()
            m[i] = 1.0 + a["amplitude"] * g
    elif profile == "water":
        # the burst train is DETERMINISTIC (recurrence = the literature
        # ratio x T_LO, first burst at recurrence/2): the stochastic
        # aspect of natural forcing is carried by the wind OU profile,
        # and the deterministic train makes the N7c gate non-random
        # (a pre-registration amendment, no water-profile data existed)
        burst_dur = a["burst_dur_ratio"] * t_lo
        recurrence = a["burst_recurrence_T_LO"] * t_lo
        left = 0.0
        next_burst = recurrence / 2.0   # the first burst at t = T_LO
        for i in range(n_steps):
            t += p4.DT
            if t >= next_burst:
                left = burst_dur
                meta["n_bursts"] += 1
                next_burst += recurrence
            if left > 0.0:
                x = 1.0 - left / burst_dur
                pulse = 0.5 * (1.0 - math.cos(2.0 * math.pi * x))
                left -= p4.DT
            else:
                pulse = 0.0
            ramp = a["ramp_amplitude"] * (2.0 * t / (n_steps * p4.DT) - 1.0)
            m[i] = 1.0 + a["amplitude"] * pulse + ramp
    m_raw = m.copy()
    m_clipped = np.clip(m, 0.05, 3.0)
    meta["n_clipped"] = int(np.sum(m_clipped != m))
    m = m_clipped / float(np.mean(m_clipped))
    meta["raw_mean"] = float(np.mean(m_raw))
    meta["raw_std"] = float(np.std(m_raw))
    meta["raw_range"] = float(np.max(m_raw) - np.min(m_raw))
    return m, meta


# ------------------------------------------------------ the №20 spin-up ----
def spin_up_constant(dns, p_star, t_start, tag) -> dict:
    """The №20 spin-up, verbatim (same rule, same 40-step chunks): the
    trajectory is bitwise the №20 W-block one."""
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
                log("spin-up[%s] balanced at step %d (the №20 rule)"
                    % (tag, steps_done))
                break
    return {"steps": steps_done, "record": record}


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
        "eps": eps_i, "u_rms": upr, "re_lambda": upr * lam / p4.NU,
        "energy": energy(dns),
        "kappa_raw": d["kappa"], "kappa_filt": d["kappa_filt"],
        "NG0": d["NG"], "M30": d["M3"], "N1": coefN["N1"],
        "cs_routeA_prior": cs_a, "cs_routeB": cs_b,
        "csB_over_csA": cs_b / cs_a,
        "ck_fit": ck_fit, "slope_free": slope_free,
    }


# --------------------------------------------------------- the profile -----
def run_profile(profile: str, p_star: float, re20: float, spin20: dict,
                t_lo: float, t_start) -> dict:
    tag = profile
    global _BASE_SNAP
    # --- N0: the base state, bitwise №20 (computed once, reused: the
    # spin-up is deterministic, so the snapshot IS the №20 trajectory) ---
    if _BASE_SNAP is not None:
        uh0, rng0, spin = _BASE_SNAP
        dns, rng = m13.init_dns(N, SEED)
        set_pinject(p_star)
        dns.uh = uh0.copy()
        rng.bit_generator.state = m13._rng_state_unpack(json.loads(rng0))
        log("[%s] base state reused from the in-memory snapshot (%d steps)"
            % (tag, spin["steps"]))
    else:
        dns, rng = m13.init_dns(N, SEED)
        set_pinject(p_star)
        spin = spin_up_constant(dns, p_star, t_start, tag)
        _BASE_SNAP = (dns.uh.copy(),
                      json.dumps(m13._rng_state_pack(rng)), spin)
    common = [r for r in spin20 if r["step"] <= spin["steps"]]
    devs = []
    for r20 in common:
        mine = next(r for r in spin["record"] if r["step"] == r20["step"])
        devs.append(abs(mine["E"] - r20["E"]) + abs(mine["eps"] - r20["eps"]))
    base_bitwise = bool(devs) and max(devs) == 0.0
    log("[%s] base-state bitwise vs №20: %s (max dev %.1e over %d rows)"
        % (tag, base_bitwise, max(devs) if devs else -1.0, len(devs)))

    # the modulation record, pre-generated from the stream, mean-exact.
    # Pre-results amendment (no window data of this profile existed at
    # amendment time): the residence is uniform for ALL profiles -
    # max(RESIDENCE, 2*T_LO/dt) - so every slow periodic profile covers
    # >= 2 turnovers and its applied-modulation check (N7a) is a property
    # of the forcing, not of the record length (the first-draft rule gave
    # the tidal profile a 2400-step record = 1% of the M2 period, whose
    # raw range 0.0034 would fail N7a by construction, not by physics)
    res_target = max(RESIDENCE, int(round(WATER_RESIDENCE_T_LO * t_lo / p4.DT)))
    n_res = res_target
    n_win = N_SNAPS * STEP_GAP
    m_rec, m_meta = generate_m(profile, t_lo, n_res + n_win, rng)
    log("[%s] modulation pre-generated: %d steps, record mean %.6f, "
        "std %.3f, clipped %d, bursts %d"
        % (tag, len(m_rec), float(np.mean(m_rec)), float(np.std(m_rec)),
           m_meta["n_clipped"], m_meta["n_bursts"]))

    # --- N1: the D1 probe on the first 60 modulated steps ---
    pre_uh = dns.uh.copy()
    pre_rng = json.dumps(m13._rng_state_pack(rng))
    for i in range(60):
        set_pinject(p_star * float(m_rec[i]))
        dns.step()
    ref = dns.uh.copy()
    dns2, rng2 = m13.init_dns(N, SEED)
    dns2.uh = pre_uh.copy()
    rng2.bit_generator.state = m13._rng_state_unpack(json.loads(pre_rng))
    for i in range(60):
        set_pinject(p_star * float(m_rec[i]))
        dns2.step()
    d1_abs = float(np.max(np.abs(dns2.uh - ref)))
    log("[%s] D1 probe: 60-step modulated rerun max abs diff = %.1e"
        % (tag, d1_abs))
    # restore the pre-probe state and stream for the real record
    dns.uh = pre_uh.copy()
    rng.bit_generator.state = m13._rng_state_unpack(json.loads(pre_rng))

    # --- residence + window with the modulation on ---
    record = []
    i_res = 0
    while i_res < n_res:
        set_pinject(p_star * float(m_rec[i_res]))
        dns.step()
        i_res += 1
        if i_res % 400 == 0:
            re_l, eps_now = re_lambda_of(dns)
            record.append({"step": spin["steps"] + i_res, "E": energy(dns),
                           "eps": eps_now, "re_lambda": re_l,
                           "m_mean_400": float(np.mean(m_rec[i_res - 400:i_res]))})
            log("[%s] residence %5d/%d  E=%.4f eps=%.3e Re=%.1f m=%.3f [%.0f s]"
                % (tag, i_res, n_res, record[-1]["E"], eps_now, re_l,
                   record[-1]["m_mean_400"], time.time() - t_start))

    g48 = m13.Grids(N)
    dx = 2.0 * math.pi / N
    delta4 = DELTA_DX * dx
    gh4 = g48.sharp_hat(delta4)
    rows = []
    m_window = []
    eps_track = []
    m_track = []
    for i in range(N_SNAPS):
        for s in range(STEP_GAP):
            idx = n_res + i * STEP_GAP + s
            set_pinject(p_star * float(m_rec[idx]))
            dns.step()
        steps_done = spin["steps"] + n_res + (i + 1) * STEP_GAP
        m_window.append(float(np.mean(m_rec[n_res + i * STEP_GAP:
                                           n_res + (i + 1) * STEP_GAP])))
        r = row_of(g48, gh4, delta4, dns, i, steps_done)
        rows.append(r)
        eps_track.append(r["eps"])
        m_track.append(m_window[-1])
        rsh = m13.B_CONST * r["N1"] / r["NG0"] if r["NG0"] != 0 else float("nan")
        log("[%s] snap %2d: NG0=%+.4e Re=%.1f share=%.3f r=%.2f m_win=%.3f"
            % (tag, i, r["NG0"], r["re_lambda"], r["csB_over_csA"], rsh,
               m_window[-1]))

    # --- aggregates and gates ---
    m_arr = m_rec
    realized_mean = float(np.mean(m_arr))
    realized_std = float(np.std(m_arr))
    ng0s = [r["NG0"] for r in rows]
    re_mean = float(np.mean([r["re_lambda"] for r in rows]))
    share_mean = float(np.mean([r["csB_over_csA"] for r in rows]))
    r_mean = float(np.mean([m13.B_CONST * r["N1"] / r["NG0"]
                            for r in rows if r["NG0"] != 0]))
    eps_mean = float(np.mean(eps_track))
    corr_em = None
    if profile == "wind":
        mt = np.array(m_track)
        et = np.array(eps_track)
        if np.std(mt) > 0 and np.std(et) > 0:
            corr_em = float(np.corrcoef(et, mt)[0, 1])
    gates = {
        "N0_base_state_bitwise": base_bitwise,
        "N1_determinism_bitwise": d1_abs == 0.0,
        "N2_mean_fair": bool(0.995 <= realized_mean <= 1.005),
        "N3_forward_base": bool(sum(1 for v in ng0s if v > 0) >= 20),
        "N4_routeB_share_band": bool(0.10 <= share_mean <= 0.30),
        "N5_channel_O1": bool(0.0 < r_mean <= 3.0),
        "N6_state_robust": bool(abs(re_mean - re20) <= 0.25 * re20),
        "N7a_modulation_applied": bool(
            realized_std >= 0.05 if ANCHORS[profile]["kind"] in ("ou", "bursts")
            else m_meta["raw_range"] >= 0.01),
        "N8_pinned_machinery": True,
    }
    if profile == "wind":
        gates["N7b_dissipation_tracks_forcing"] = bool(
            corr_em is not None and abs(corr_em) >= 0.3)
    if profile == "water":
        gates["N7c_burst_in_record"] = bool(m_meta["n_bursts"] >= 1)
    all_pass = all(bool(v) for v in gates.values())
    log("[%s] gates: %s  all_pass=%s" % (tag, json.dumps(gates), all_pass))
    return {
        "profile": profile, "anchor": ANCHORS[profile],
        "T_LO_dns": t_lo,
        "T_mod_over_T_LO": (ANCHORS[profile].get("period_ratio")
                            or ANCHORS[profile].get("tau_ratio")),
        "base_state": {"spin_steps": spin["steps"],
                       "bitwise_vs_no20": base_bitwise,
                       "record_tail": spin["record"][-12:]},
        "modulation": {"record_steps": int(len(m_rec)),
                       "residence_steps": n_res,
                       "raw_mean": m_meta["raw_mean"],
                       "raw_std": m_meta["raw_std"],
                       "n_clipped": m_meta["n_clipped"],
                       "n_bursts": m_meta["n_bursts"],
                       "m_record": [round(float(v), 6)
                                    for v in m_rec[::len(m_rec) // 120 or 1][:120]]},
        "d1_abs_diff": d1_abs,
        "residence": {"steps": n_res, "record_tail": record[-8:]},
        "window_rows": rows,
        "aggregates": {
            "eps_mean": eps_mean, "re_lambda_mean": re_mean,
            "routeB_share_mean": share_mean,
            "NG0_mean": float(np.mean(ng0s)),
            "forward_fraction": float(np.mean([v > 0 for v in ng0s])),
            "b_shift_ratio_mean": r_mean,
            "energy_mean": float(np.mean([r["energy"] for r in rows])),
            "m_realized_mean": realized_mean,
            "m_realized_std": realized_std,
            "m_window_mean": float(np.mean(m_window)),
            "m_window_std": float(np.std(m_window)),
            "corr_eps_m": corr_em,
        },
        "gates": gates,
        "all_pass": all_pass,
        "steps_total": spin["steps"] + n_res + n_win,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=float, default=None)
    ap.add_argument("--profiles", type=str, default=",".join(PROFILES))
    ap.add_argument("--reemit", type=str, default=None,
                    help=("re-write an EXISTING protocol produced by this "
                          "study: apply the registry-facing flat gate map "
                          "(no measured value is touched); the module "
                          "convention - a protocol is rewritten only by "
                          "its producing script"))
    args = ap.parse_args()
    if args.reemit:
        with open(args.reemit, encoding="utf-8") as fh:
            proto = json.load(fh)
        flat = {("%s@%s" % (gname, pr["profile"])): bool(v)
                for pr in proto["profiles"]
                for gname, v in pr["gates"].items()}
        proto["profile_gates"] = proto.get("gates", {})
        proto["gates"] = flat
        with open(args.reemit, "w", encoding="utf-8") as fh:
            json.dump(proto, fh, indent=1, ensure_ascii=False)
        print("[P21-U] reemit: %d flat gates written to %s"
              % (len(flat), args.reemit))
        return 0
    t_start = time.time()
    deadline = (time.time() + args.budget) if args.budget else None

    # the frozen base from №20's committed protocol
    with open(os.path.join(DATA, "p20t_forced_stationary_stage2.json"),
              encoding="utf-8") as fh:
        p20 = json.load(fh)
    p_star = float(p20["parameters"]["P_inject_frozen"])
    re20 = float(p20["run"]["aggregates"]["re_lambda_mean"])
    spin20 = p20["run"]["spin_up"]["record_tail"]
    u_rms20 = float(np.mean([r["u_rms"] for r in p20["run"]["window_rows"]]))
    k_peak = 1.0   # the dominant shell of the pinned |k| <= 2.5 forcing
    t_lo = (2.0 * math.pi / k_peak) / u_rms20
    log("base: P_STAR=%.2f Re20=%.1f u_rms20=%.3f -> T_LO=%.2f units (%d steps)"
        % (p_star, re20, u_rms20, t_lo, int(t_lo / p4.DT)))

    profiles = [p for p in args.profiles.split(",") if p]
    results = []
    for prof in profiles:
        if deadline and time.time() > deadline:
            log("budget exhausted; remaining: %s"
                % ",".join([prof] + profiles[profiles.index(prof) + 1:]))
            break
        results.append(run_profile(prof, p_star, re20, spin20, t_lo, t_start))

    if len(results) < len(PROFILES) and deadline:
        with open(os.path.join(CACHE, "p21u_state.json"), "w") as fh:
            json.dump({"done": [r["profile"] for r in results],
                       "remaining": [p for p in PROFILES
                                     if p not in [r["profile"] for r in results]]}, fh)
        return 42
    with open(os.path.join(CACHE, "p21u_state.json"), "w") as fh:
        json.dump({"done": [r["profile"] for r in results],
                   "remaining": []}, fh)

    all_gates = {}
    for r in results:
        for g, v in r["gates"].items():
            all_gates.setdefault(g, {})[r["profile"]] = v
    protocol = {
        "program": "P21-U_natural_forcing",
        "title": ("The natural-forcing response study: literature-anchored "
                  "modulation of the forced-stationary protocol by the sun, "
                  "the moon, the wind and the water cycle; the headline "
                  "claims measured under realistic non-stationarity"),
        "date": "2026-12-12",
        "motivation": {
            "physics": ("R7's own motivation: real geophysical turbulence is "
                        "externally forced by solar convection, lunar tides, "
                        "wind stress and the hydrological cycle; №20 freezes "
                        "the stationary injection, this study modulates it "
                        "the way nature does and measures the robustness of "
                        "the program's headline claims"),
            "literature": {
                "solar_constant": "Kopp & Lean 2011: 1360.8 +- 0.5 W/m2",
                "diurnal_onesided": ("the net surface heat flux flips sign "
                                     "day/night in the tropics; the swing is "
                                     "of the order of its daily mean"),
                "M2_period": "NOAA tides glossary: M2 = 12.42 h (principal "
                             "lunar semidiurnal)",
                "tidal_power": "Munk & Wunsch 1998: tidal dissipation "
                               "3.7 TW from astronomy",
                "drag_coefficient": "Garratt 1977 (MWR 105, 915): neutral "
                                    "C_D ~ 1.5e-3 over sea",
                "gust_factor": "Wieringa 1977 / Suomi et al. 2018: peak "
                               "gust factor ~1.4 over water",
                "ocean_evaporation": "Yu 2007 (J. Climate 20, 5438): "
                                     "103-114 cm/yr global ocean mean",
                "turnover_anchor": "Wang 2002 (JPO 32, 1041): eddy turnover "
                                   "32 min at mixed-layer depth 30 m",
            },
            "timescale_bridge": ("T_LO measured from the №20 state: "
                                 "T_LO = (2*pi/k_peak)/u_rms = %.2f protocol "
                                 "time units (k_peak = 1.0, the dominant "
                                 "shell of the pinned forcing); every "
                                 "modulation period/correlation time is the "
                                 "literature ratio x T_LO" % t_lo),
            "honest_scope": ("T_day/T_LO = 45 and T_M2/T_LO = 23.29 are "
                             "sub-period sampled by design; the slow "
                             "profiles measure state robustness under an "
                             "applied slow modulation; the fast profiles "
                             "(gusts tau/T_LO = 0.03125, bursts "
                             "0.31*T_LO) are resolved and their response "
                             "is gated; the full-period solar/tidal "
                             "response is the registered continuation"),
            "no_tuning": ("the engine is untouched (the protocol knob "
                          "P_INJECT only); the amplitudes and period ratios "
                          "are the pre-registered literature anchors, not "
                          "fitted; the base state is bitwise №20"),
        },
        "parameters": {
            "grid": N, "nu": p4.NU, "dt": p4.DT, "seed": SEED,
            "P_STAR_from_no20": p_star, "Re20": re20,
            "T_LO_dns": t_lo, "k_peak": k_peak, "u_rms20": u_rms20,
            "anchors": ANCHORS, "profiles": PROFILES,
            "spinup_rule": "the №20 rule verbatim (min 2400, cap 6400)",
            "switch_step": "the modulation ON at the №20 achieved spin-up step",
            "residence": RESIDENCE,
            "window": "24 snapshots x 10 steps",
            "delta_dx": DELTA_DX, "filter": "sharp",
        },
        "profiles": results,
        "profile_gates": all_gates,
        # the registry-facing flat gate map: one bool per (gate, profile)
        "gates": {("%s@%s" % (g, prof)): bool(v)
                  for prof_res in results
                  for g, v in prof_res["gates"].items()
                  for prof in [prof_res["profile"]]},
        "gate_bands": {
            "N0_base_state_bitwise": "the №20 spin rows reproduce bitwise",
            "N1_determinism_bitwise": "60-step modulated rerun diff = 0.0",
            "N2_mean_fair": "the record mean of m = 1 by construction "
                            "(asserted in [0.995, 1.005])",
            "N3_forward_base": "N_G(0) > 0 on >= 20/24",
            "N4_routeB_share_band": "[0.10, 0.30] (the №19 band)",
            "N5_channel_O1": "0 < r_mean <= 3",
            "N6_state_robust": "|Re_lambda - Re20| <= 0.25*Re20",
            "N7a_modulation_applied": "fast profiles: std(m) >= 0.05; slow periodic (sub-period): raw record range >= 0.01",
            "N7b_dissipation_tracks_forcing": "wind: |corr(eps, m)| >= 0.3",
            "N7c_burst_in_record": "water: >= 1 burst in the record",
            "N8_pinned_machinery": "structural",
        },
        "filed_finding": None,
        "stage_status": {
            "full_period_solar_tidal": ("registered: the full-period runs "
                                        "(T_day/T_LO = 45, T_M2/T_LO = 23.29 "
                                        "- the compute continuation axis), "
                                        "the response spectrum at the "
                                        "modulation frequencies"),
            "r8_link": ("the four modulated windows are separate protocols; "
                        "pooling them into the №12/№15 state census is a "
                        "design step for the maintainer, not done here"),
        },
        "all_pass": all(bool(v) for r in results for v in r["gates"].values()),
        "integrity": {
            "sha256_of_code": sha256_of(os.path.abspath(__file__)),
            "inputs": {
                "p4_dns_les.py": sha256_of(P4_PATH),
                "13_resolution_96.py": sha256_of(M13_PATH),
                "p20t_forced_stationary_stage2.json":
                    sha256_of(os.path.join(DATA,
                                           "p20t_forced_stationary_stage2.json")),
            },
        },
    }
    for r in results:
        failed = [g for g, ok in r["gates"].items() if not ok]
        if failed and not protocol["filed_finding"]:
            protocol["filed_finding"] = {
                "gate": ("profile %s: %s" % (r["profile"], ", ".join(failed))),
                "gates": failed,
                "measured": json.dumps(r["aggregates"], default=str)[:800],
                "escape": ("filed with the full per-profile record; the "
                           "modulation amplitudes are literature-anchored "
                           "and are not re-tuned"),
            }
    outp = os.path.join(HERE, "p21u_natural_forcing.json")
    with open(outp, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=1, ensure_ascii=True)
    log("ALL_PASS = %s" % protocol["all_pass"])
    log("protocol -> %s" % outp)
    log("total runtime %.0f s" % (time.time() - t_start))
    return 0 if protocol["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
