#!/usr/bin/env python3
"""Research No. 7 of the b-bridge program: ensemble robustness of the
coherence response (the statistical follow-up to No.2/No.3).

No.2/No.3 pinned the response calculus on FOUR protocol fields (2 gaussian
+ 2 coherent realizations, seed 20261210). Two of their findings are
realization-level quantities that a 4-field protocol can only hint at:

  * the w^3-turnover coefficient c3 ~= -0.46 of the Route-B curve
    (No.3 §3.2/§5.5: "the same coefficient on all four fields — itself a
    universality candidate worth measuring on an ensemble");
  * the even s^2-channel of the Germano numerator, reproduced only at the
    25-65 % level on the fixed fields (No.2 §3.1 / No.3 §2.1 caveat).

No.7 turns both into ensemble statistics: 16 fresh realizations (8 gaussian
+ 8 coherent, seed 20261211, same K41-Pao protocol and machinery as No.2)
with the full response measurement per realization.

Protocol per realization (the No.2 machinery, unchanged):
    base state (NG0, kappa0, s3_filt, cs_routeA0, M30, H, shell amplitude),
    insertion coefficients (N1, N2, N3, L1, L2, M31),
    sweep s in {0, +-b, +-2b, +-3b} u {+-0.15, +-0.25} u probes
        {+-0.002, +-0.01, +-0.03}   (17 points, raw rotation),
    probe-window cubic fits (machine-precision linearity checks),
    odd/even decomposition fits over the b-family and the mid window,
    the physical-angle verdict at s = +-b (NG odd part, cs_inj, fraction).

Ensemble deliverables:
    E1  the distribution of the manufactured constant c_s^inj across 16
        realizations (does the 21-22 % band of No.3 hold?);
    E2  the distribution of the odd cubic coefficient c3 of the Route-B
        curve (the universality candidate);
    E3  the realization spread of the even s^2-channel (the 25-65 % caveat,
        quantified on an ensemble);
    E4  the partition ratio N1/M31 per class (No.4 found it field-class
        dependent; more realizations sharpen the statement).

Gates (pre-registered):
    G1  probe linearity of NG: |c1/N1 - 1| <= 1e-5 on all 16 realizations
        (the No.2 tolerance; measured 3e-8 there);
    G2  probe linearity of M3: |c1/M31 - 1| <= 1e-5 on all 16;
    G3  forward sign at theta_b on all 16 realizations (N_G^{odd}(b) > 0);
    G4  c_s^{inj}/C_s,A in [0.15, 0.30] on >= 14 of 16 realizations
        (No.3 measured 0.209-0.224 on 4 fields);
    G5  even-channel subdominance on the sign-symmetric class: median
        |c2/c1| of the Germano numerator over the 8 gaussian realizations
        <= 0.15 (the No.3 J3_gauss_even_ng_rel convention); the
        measured/predicted ratio of the even channel itself (the No.2
        25-65 % caveat) is reported as an ensemble diagnostic, not gated.

Deterministic; numpy-only. Runtime ~ 5-7 min.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, os.path.join(HERE, filename)


p2, P2B_PATH = _load("p2b", "02_b_response_experiment.py")

B_CONST = p2.B_CONST
NGRID = p2.NGRID
CK0 = p2.CK
DELTA_DX = p2.DELTA_DX
SEED = 20261211
N_GAUSS = 8
N_COHERENT = 8

S_MAIN = [0.0] + [k * B_CONST for k in (-3, -2, -1, 1, 2, 3)] \
    + [-0.25, -0.15, 0.15, 0.25]
S_PROBE = [-0.03, -0.01, -0.002, 0.002, 0.01, 0.03]
S_SWEEP = S_MAIN + S_PROBE

GATES = {
    "G1_ng_probe_linearity": 1e-5,
    "G2_m3_probe_linearity": 1e-5,
    "G3_forward_sign_all": True,
    "G4_cs_inj_band": (0.15, 0.30),
    "G4_cs_inj_min_fraction": 14 / 16,
    "G5_even_median_abs": 0.15,
}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cubic_fit3(ss: np.ndarray, dx: np.ndarray) -> np.ndarray:
    """dx = c1 s + c2 s^2 + c3 s^3 (probe window)."""
    A = np.stack([ss, ss ** 2, ss ** 3], axis=1)
    sol, *_ = np.linalg.lstsq(A, dx, rcond=None)
    return sol


def odd_fit2(s_pos: np.ndarray, odd: np.ndarray) -> tuple[float, float]:
    """odd(s) = c1 s + c3 s^3 over the symmetric-pair levels."""
    A = np.stack([s_pos, s_pos ** 3], axis=1)
    (c1, c3), *_ = np.linalg.lstsq(A, odd, rcond=None)
    return float(c1), float(c3)


def analyze_realization(tag: str, u: np.ndarray, gh: np.ndarray,
                        delta: float) -> dict:
    out = {"tag": tag}
    d0 = p2.diagnostics(u, gh, delta)
    coefN = p2.germano_coefficients(u, gh)
    coefK = p2.kappa_coefficients(u)
    coefM = p2.m3_coefficients(u)
    m3den = delta ** 2 * d0["s3_filt"]
    A0 = 1.0 / (math.pi ** 2 * (3.0 * CK0 / 2.0) ** 1.5 * d0["kappa_filt"])
    out["base"] = {
        "NG0": d0["NG"], "kappa0": d0["kappa"], "kappa_filt0":
        d0["kappa_filt"],
        "s3_filt": d0["s3_filt"], "M30": d0["M3"], "H0": d0["H"],
        "cs_routeA0": math.sqrt(A0), "beta1_pred": coefN["N1"] / m3den,
        "m3den": m3den,
        "N1": coefN["N1"], "N2": coefN["N2"], "N3": coefN["N3"],
        "L1": coefK["L1"], "L2": coefK["L2"], "M31": coefM["M31"],
    }
    rows = []
    for s in S_SWEEP:
        v, _ = p2.b_transform(u, s)
        dv = p2.diagnostics(v, gh, delta)
        rows.append({"s": s, "probe": s in S_PROBE, "NG": dv["NG"],
                     "kappa_filt": dv["kappa_filt"], "s3_filt": dv["s3_filt"],
                     "M3": dv["M3"]})
    out["sweep"] = rows

    sarr = np.array([r["s"] for r in rows])
    ngarr = np.array([r["NG"] for r in rows])
    m3arr = np.array([r["M3"] for r in rows])
    ng0 = ngarr[sarr == 0.0][0]
    m30 = m3arr[sarr == 0.0][0]

    # probe-window cubic fits (machine-precision linearity checks)
    pmask = np.array([r["probe"] for r in rows])
    s_p = sarr[pmask]
    sol_ng = cubic_fit3(s_p, ngarr[pmask] - ng0)
    sol_m3 = cubic_fit3(s_p, m3arr[pmask] - m30)
    out["probe_fits"] = {
        "NG": {"c1": float(sol_ng[0]), "c2": float(sol_ng[1]),
               "c3": float(sol_ng[2]),
               "c1_ratio": float(sol_ng[0] / coefN["N1"])},
        "M3": {"c1": float(sol_m3[0]), "c2": float(sol_m3[1]),
               "c3": float(sol_m3[2]),
               "c1_ratio": float(sol_m3[0] / coefM["M31"])},
    }

    # odd/even decomposition over the symmetric-pair levels
    levels = sorted({round(abs(s), 9) for s in sarr if s > 0})
    odd_ng, even_ng, odd_m3, lv = [], [], [], []
    for sv in levels:
        ip = int(np.argmin(np.abs(sarr - sv)))
        im = int(np.argmin(np.abs(sarr + sv)))
        lv.append(sv)
        odd_ng.append(0.5 * (ngarr[ip] - ngarr[im]))
        even_ng.append(0.5 * (ngarr[ip] + ngarr[im]) - ng0)
        odd_m3.append(0.5 * (m3arr[ip] - m3arr[im]))
    lv = np.array(lv)
    odd_ng = np.array(odd_ng)
    even_ng = np.array(even_ng)
    odd_m3 = np.array(odd_m3)
    # b-family fit (|s| <= 3b) and mid-window fit (|s| <= 0.25)
    bfam = lv <= 3.0 * B_CONST + 1e-9
    mid = lv <= 0.25 + 1e-9
    c1_b, c3_b = odd_fit2(lv[bfam], odd_ng[bfam])
    c1_mid, c3_mid = odd_fit2(lv[mid], odd_ng[mid])
    c1_m3_b, c3_m3_b = odd_fit2(lv[bfam], odd_m3[bfam])
    # even channel: quadratic fit over |s| <= 2b (No.2 methodology)
    emask = lv <= 2.0 * B_CONST + 1e-9
    A_e = np.stack([np.ones(emask.sum()), lv[emask] ** 2], axis=1)
    (e0, e2), *_ = np.linalg.lstsq(A_e, even_ng[emask], rcond=None)
    even_pred = coefN["N3"] - 0.5 * coefN["N2"]
    out["fits"] = {
        "c1_bfam": c1_b, "c3_bfam": c3_b,
        "c1_mid": c1_mid, "c3_mid": c3_mid,
        "c1_m3_bfam": c1_m3_b, "c3_m3_bfam": c3_m3_b,
        "even_const": float(e0), "even_quad": float(e2),
        "even_quad_pred": float(even_pred),
        "even_quad_ratio": (float(e2 / even_pred)
                            if abs(even_pred) > 1e-300 else None),
        "even_c1_ratio": (float(e2 / sol_ng[0])
                          if abs(sol_ng[0]) > 1e-300 else None),
        "even_over_odd_at_b": float(abs(even_ng[0])
                                    / max(abs(odd_ng[0]), 1e-300)),
    }

    # physical-angle verdict
    i_b = int(np.argmin(np.abs(sarr - B_CONST)))
    i_mb = int(np.argmin(np.abs(sarr + B_CONST)))
    ng_odd_b = 0.5 * (ngarr[i_b] - ngarr[i_mb])
    cs_inj = math.sqrt(max(ng_odd_b / m3den, 0.0))
    out["verdict"] = {
        "ng_odd_b": float(ng_odd_b),
        "ng_odd_pred": float(coefN["N1"] * B_CONST),
        "ng_odd_ratio": float(ng_odd_b / (coefN["N1"] * B_CONST)),
        "cs_inj": cs_inj,
        "cs_inj_fraction": cs_inj / math.sqrt(A0),
        "forward_sign": bool(ng_odd_b > 0),
        "kappa_odd_at_b_rel": float(
            0.5 * (rows[i_b]["kappa_filt"] - rows[i_mb]["kappa_filt"])
            / d0["kappa_filt"]),
    }
    return out


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log(f"[P7-G] ensemble robustness of the coherence response; "
        f"b = {B_CONST:.10f}, seed {SEED}, "
        f"{N_GAUSS} gauss + {N_COHERENT} coherent realizations")

    rng = np.random.default_rng(SEED)
    delta = DELTA_DX * (2.0 * math.pi / NGRID)
    gh = p2.sharp_filter_hat(delta)

    realizations = {}
    for i in range(N_GAUSS):
        u = p2.make_gauss_field(rng)
        realizations[f"gauss_r{i}"] = ("gauss", u)
    for i in range(N_COHERENT):
        u = p2.make_coherent_field(rng)
        realizations[f"coherent_r{i}"] = ("coherent", u)

    results = {}
    for idx, (tag, (fam, u)) in enumerate(realizations.items()):
        log(f"  [{tag}] ({idx + 1}/{len(realizations)}) analyzing...")
        results[tag] = analyze_realization(tag, u, gh, delta)
        v = results[tag]["verdict"]
        pf = results[tag]["probe_fits"]
        log(f"    N1={results[tag]['base']['N1']:+.4e}  "
            f"NG c1/N1={pf['NG']['c1_ratio']:.8f}  "
            f"M3 c1/M31={pf['M3']['c1_ratio']:.8f}  "
            f"cs_inj/csA={v['cs_inj_fraction']:.3f}  "
            f"fwd={v['forward_sign']}  "
            f"c3_mid={results[tag]['fits']['c3_mid']:+.3f}")

    # ------------------------------------------------------------------
    # ensemble statistics
    # ------------------------------------------------------------------
    def collect(key_fn):
        vals = {}
        for fam in ("gauss", "coherent"):
            xs = [key_fn(results[t]) for t, (f, _) in realizations.items()
                  if f == fam]
            vals[fam] = {"mean": float(np.mean(xs)),
                         "std": float(np.std(xs)),
                         "median": float(np.median(xs)),
                         "min": float(np.min(xs)),
                         "max": float(np.max(xs)),
                         "n": len(xs),
                         "values": [float(x) for x in xs]}
        xs = [key_fn(results[t]) for t in realizations]
        vals["pooled"] = {"mean": float(np.mean(xs)),
                          "std": float(np.std(xs)),
                          "median": float(np.median(xs)),
                          "min": float(np.min(xs)),
                          "max": float(np.max(xs)),
                          "n": len(xs)}
        return vals

    ensemble = {
        "cs_inj_fraction": collect(
            lambda r: r["verdict"]["cs_inj_fraction"]),
        "c3_mid": collect(lambda r: r["fits"]["c3_mid"]),
        "N1": collect(lambda r: r["base"]["N1"]),
        "beta1_pred": collect(lambda r: r["base"]["beta1_pred"]),
        "even_quad_ratio_gauss": collect(
            lambda r: r["fits"]["even_quad_ratio"]
            if r["fits"]["even_quad_ratio"] is not None else float("nan")),
        "N1_over_M31": collect(
            lambda r: r["base"]["N1"] / r["base"]["M31"]),
        "kappa_odd_at_b_rel": collect(
            lambda r: r["verdict"]["kappa_odd_at_b_rel"]),
    }

    # ------------------------------------------------------------------
    # gates
    # ------------------------------------------------------------------
    g = {}
    r1 = [results[t]["probe_fits"]["NG"]["c1_ratio"] for t in realizations]
    g["G1_ng_probe_linearity"] = bool(
        max(abs(x - 1.0) for x in r1) <= GATES["G1_ng_probe_linearity"])
    r2 = [results[t]["probe_fits"]["M3"]["c1_ratio"] for t in realizations]
    g["G2_m3_probe_linearity"] = bool(
        max(abs(x - 1.0) for x in r2) <= GATES["G2_m3_probe_linearity"])
    fwd = [results[t]["verdict"]["forward_sign"] for t in realizations]
    g["G3_forward_sign_all"] = bool(all(fwd)
                                    if GATES["G3_forward_sign_all"] else True)
    fr = [results[t]["verdict"]["cs_inj_fraction"] for t in realizations]
    lo, hi = GATES["G4_cs_inj_band"]
    n_in = sum(1 for x in fr if lo <= x <= hi)
    g["G4_cs_inj_band"] = bool(
        n_in / len(fr) >= GATES["G4_cs_inj_min_fraction"])
    ev_g = [abs(results[t]["fits"]["even_c1_ratio"])
            for t, (f, _) in realizations.items()
            if f == "gauss"
            and results[t]["fits"]["even_c1_ratio"] is not None]
    g["G5_even_median_abs"] = bool(
        float(np.median(ev_g)) <= GATES["G5_even_median_abs"])
    all_pass = all(g.values())

    # ------------------------------------------------------------------
    # protocol
    # ------------------------------------------------------------------
    protocol = {
        "program": "P7G_ensemble_robustness",
        "title": ("Ensemble robustness of the coherence response: 16 "
                  "realizations, the distribution of the manufactured "
                  "constant, the w3-turnover coefficient and the "
                  "even-channel spread"),
        "date": "2026-12-11",
        "constants": {
            "b": B_CONST, "theta_b_rad": p2.THETA_B,
            "grid": NGRID, "C_K": CK0, "nu": p2.NU, "seed": SEED,
            "test_filter": f"sharp, Delta = {DELTA_DX:g} dx",
            "n_gauss": N_GAUSS, "n_coherent": N_COHERENT,
            "s_sweep_sin": S_SWEEP,
            "stream_note": ("one rng stream (seed 20261211): 8 gaussian "
                            "realizations first, then 8 coherent — "
                            "deterministic replay order"),
        },
        "provenance": {
            "p2_source": os.path.basename(P2B_PATH),
            "p2_sha256": sha256_of(P2B_PATH),
        },
        "gates": GATES,
        "gate_results": g,
        "ensemble": ensemble,
        "realizations": results,
        "all_pass": bool(all_pass),
        "integrity": {"sha256_of_code": sha256_of(os.path.abspath(__file__))},
    }
    out_path = os.path.join(HERE, "p7g_ensemble_robustness.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(protocol, f, indent=1)

    for key in ("cs_inj_fraction", "c3_mid", "N1_over_M31",
                "kappa_odd_at_b_rel"):
        e = ensemble[key]
        log(f"[P7-G] {key}: gauss {e['gauss']['mean']:+.4f} "
            f"+/- {e['gauss']['std']:.4f} "
            f"[{e['gauss']['min']:+.4f}, {e['gauss']['max']:+.4f}]  "
            f"coherent {e['coherent']['mean']:+.4f} "
            f"+/- {e['coherent']['std']:.4f}")
    evq = ensemble["even_quad_ratio_gauss"]["gauss"]["values"]
    log(f"[P7-G] even_quad_ratio gauss: median "
        f"{float(np.median(evq)):.3f}  spread "
        f"[{min(evq):.3f}, {max(evq):.3f}]")
    log(f"[P7-G] cs_inj band hits: {n_in}/16 (band {lo}-{hi}); "
        f"forward sign: {sum(fwd)}/16")
    for k, ok in g.items():
        log(f"[P7-G] gate {k}: {'OK' if ok else 'FAIL'}")
    log(f"[P7-G] ALL_PASS = {all_pass}")
    log(f"[P7-G] protocol -> {out_path}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
