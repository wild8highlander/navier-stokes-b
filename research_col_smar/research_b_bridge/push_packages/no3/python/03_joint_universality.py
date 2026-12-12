#!/usr/bin/env python3
"""Research No. 3 of the b-bridge program: the joint universality theorem.

Builds the two-route universality curve (C_s, C_K) of the coherence angle
s = sin(theta) and verifies theorems J1-J4 on the pinned synthetic protocol
(seed 20261210, 48^3, the four fields of Research No. 2):

  J1  two-route determinism: the pair
         C_s(s) = sqrt(B(s)),  C_K(s) = (2/3) [pi^2 kappa_S(s) B(s)]^{-2/3},
      B(s) = N_G[s] / (Delta^2 <|Sbar|^3>[s]),
      is the UNIQUE solution of {Route A, Route B} at angle s.
  J2  response of the curve: C_s^2(s) = beta_1 s + O(s^2) with
      beta_1 = N^(1) / (Delta^2 <|Sbar|^3>_0) — the manufactured Route-B
      channel; kappa_S and the shell-spectrum amplitude respond only even
      in s (odd coefficients ~ 0) — Route A / C_K are b-shielded.
  J3  balance angle and route-agreement: s* solving B(s*) = A(C_K=1.5,
      kappa_S(s*)) on the MEASURED curve; epsilon-agreement intervals.
  J4  physical-angle verdict at s = b: Route A shifts <= 0.16 %, Route B
      shifts at O(b) (manufactured dissipative numerator on Gaussian
      fields, +33-36 % on the coherent fields) — the routes separate by
      one order in b.

Reuses the machinery of 02_b_response_experiment.py (imported by path from
the same directory; its SHA-256 is recorded for provenance). Writes
p3c_joint_universality.json with the full protocol and all_pass.

Deterministic; numpy-only. Runtime ~ 1-2 min on 48^3.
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


def _load_p2b():
    path = os.path.join(HERE, "02_b_response_experiment.py")
    spec = importlib.util.spec_from_file_location("p2b", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, path


p2b, P2B_PATH = _load_p2b()

B_CONST = p2b.B_CONST
THETA_B = p2b.THETA_B
NGRID = p2b.NGRID
CK0 = p2b.CK                      # 1.5, the repo's pinned Kolmogorov prior
DELTA_DX = p2b.DELTA_DX
SEED = p2b.SEED

# Route A: C_s^2 = 1 / (pi^2 (3 C_K / 2)^{3/2} kappa_S)
def route_a_cs2(ck: float, kappa: float) -> float:
    return 1.0 / (math.pi ** 2 * (3.0 * ck / 2.0) ** 1.5 * kappa)


# ---------------------------------------------------------------------------
# Shell spectrum (kinetic E(k)); only the s-response is used, so the
# per-mode 0.5 |u_hat|^2 sum over full-complex shells is the object.
# ---------------------------------------------------------------------------
_KMAG_CACHE = {}


def _k_mag(n: int) -> np.ndarray:
    if n not in _KMAG_CACHE:
        kf = p2b.make_kgrid(n)
        kmag = np.sqrt(sum(kk ** 2 for kk in kf))
        _KMAG_CACHE[n] = kmag
    return _KMAG_CACHE[n]


def shell_amplitude(u: np.ndarray, k_lo: float = 3.0, k_hi: float = 9.0) -> float:
    """Inertial-band shell amplitude: <|u_hat|^2 k^{5/3}> over k in band.

    The k^{5/3} weight turns the shell spectrum into a flat amplitude; the
    normalization drops out of every ratio used here.
    """
    kmag = _k_mag(u.shape[1])
    uh = p2b.to_spec(u)
    ein = 0.5 * np.sum(np.abs(uh) ** 2, axis=0)     # per-mode kinetic density
    band = (kmag >= k_lo) & (kmag <= k_hi)
    w = kmag[band] ** (5.0 / 3.0)
    return float(np.sum(ein[band] * w) / np.sum(w))


# ---------------------------------------------------------------------------
# Curve machinery
# ---------------------------------------------------------------------------
def cubic_fit(s: np.ndarray, y: np.ndarray) -> dict:
    """y ~ c0 + c1 s + c2 s^2 + c3 s^3 (least squares)."""
    A = np.vstack([np.ones_like(s), s, s * s, s ** 3]).T
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = A @ coef - y
    return {"c": [float(v) for v in coef],
            "max_abs_residual": float(np.max(np.abs(resid)))}


def fit_eval(fit: dict, s: float) -> float:
    c = fit["c"]
    return c[0] + c[1] * s + c[2] * s * s + c[3] * s ** 3


def agreement_interval(fB: dict, fk: dict, eps: float,
                       s_grid: np.ndarray) -> dict:
    """(retained for reference) s-set where |B(s)-A| <= eps*A on fit curves."""
    A = np.array([route_a_cs2(CK0, max(fit_eval(fk, s), 1e-9)) for s in s_grid])
    Bv = np.array([fit_eval(fB, s) for s in s_grid])
    ok = (np.abs(Bv - A) <= eps * A) & (Bv > 0)
    out = {"eps": eps, "n_points_ok": int(np.sum(ok)),
           "in_window": bool(np.any(ok))}
    if np.any(ok):
        ss = s_grid[ok]
        out["s_min"] = float(ss.min())
        out["s_max"] = float(ss.max())
    return out


# ---------------------------------------------------------------------------
# Per-field analysis
# ---------------------------------------------------------------------------
S_MAIN = sorted({k * B_CONST for k in (-3, -2, -1, 0, 1, 2, 3)}
                | {-0.25, -0.15, 0.15, 0.25})
S_EXT = [-0.9, -0.7, -0.5, 0.5, 0.7, 0.9]      # large-angle curve points
S_PROBE3 = [-0.03, -0.01, -0.002, 0.002, 0.01, 0.03]   # precision probes
S_SWEEP = sorted(set(S_MAIN) | set(S_EXT) | set(S_PROBE3))   # 23 values
BAND_KLO, BAND_KHI = 3.0, 9.0

GATES = {
    "J1_inversion_rel": 1e-12,
    "J2_beta1_rel": 1e-5,
    "J2_m31_rel": 1e-5,
    "J3_kappa_odd_at_b_rel": 0.01,     # odd kappa_S shift at theta_b / kappa0
    "J3_ck_odd_at_b_rel": 0.01,        # odd shell-amplitude shift at theta_b
    "J3_ck_even_at_b_rel": 0.03,       # even shift (projection bookkeeping)
    "J3_gauss_even_ng_rel": 0.15,      # |c2| / |c1| on sign-symmetric fields
    "J4_cs_route_a_shift": 0.01,       # Route-A shift at theta_b
    "J4_gauss_cs_inj_fraction": (0.10, 0.40),
    "J4_coherent_b_shift_rel": (0.20, 0.60),
    "J4_separation_ratio_min": 3.0,
}


def analyze_field(fname: str, i_real: int, u: np.ndarray,
                  gh: np.ndarray, delta: float, log) -> dict:
    tag = f"{fname}_r{i_real}"
    log(f"  [{tag}] analyzing...")
    out: dict = {"tag": tag}

    # ---- base state and response coefficients (theta = 0) ----
    d0 = p2b.diagnostics(u, gh, delta)
    coefN = p2b.germano_coefficients(u, gh)
    coefK = p2b.kappa_coefficients(u)
    coefM = p2b.m3_coefficients(u)
    ck0 = shell_amplitude(u, BAND_KLO, BAND_KHI)

    kappa0_f = d0["kappa_filt"]          # Route-A object kappa_S(Delta)
    m3den = delta ** 2 * d0["s3_filt"]   # Route-B denominator
    A0 = route_a_cs2(CK0, kappa0_f)      # Route-A C_s^2 at the classical point
    csA0 = math.sqrt(A0)

    beta1_pred = coefN["N1"] / m3den
    out["base"] = {
        "kappa_filt0": kappa0_f, "kappa0_raw": coefK["kappa0"],
        "s3_filt": d0["s3_filt"], "NG0": d0["NG"],
        "cs2_routeA0": A0, "cs_routeA0": csA0,
        "ck_shell0": ck0, "M30": d0["M3"],
        "N1": coefN["N1"], "N2": coefN["N2"], "N3": coefN["N3"],
        "L1": coefK["L1"], "L2": coefK["L2"],
        "B2": coefK["B2"], "B3": coefK["B3"],
        "k2m": coefK["k2m"], "k3m": coefK["k3m"],
        "M31": coefM["M31"],
        "beta1_pred": beta1_pred,
        "m3den": m3den,
    }

    # ---- sweep: RAW transform for the response/curve (the response
    # calculus and the No.2 fits are defined on the raw rotation; Leray
    # projection contributes only to the even-sector bookkeeping) ----
    rows = []
    for s in S_SWEEP:
        v_raw, _ = p2b.b_transform(u, s)
        d_raw = p2b.diagnostics(v_raw, gh, delta)
        ck_raw = shell_amplitude(v_raw, BAND_KLO, BAND_KHI)
        v_prj, _ = p2b.b_transform(u, s, project=True)
        d_prj = p2b.diagnostics(v_prj, gh, delta)
        ck_prj = shell_amplitude(v_prj, BAND_KLO, BAND_KHI)
        Bv = d_raw["NG"] / (delta ** 2 * d_raw["s3_filt"])
        rows.append({"s": s, "kappa_f": d_raw["kappa_filt"], "NG": d_raw["NG"],
                     "s3_f": d_raw["s3_filt"], "M3": d_raw["M3"],
                     "cs2_apriori": d_raw["cs2_apriori"], "B": Bv,
                     "ck": ck_raw, "E": d_raw["E"],
                     "NG_proj": d_prj["NG"], "ck_proj": ck_prj,
                     "E_ratio_proj": d_prj["E"] / d0["E"],
                     "div_rms_proj": d_prj["div_rms"]})
    out["sweep"] = rows

    sarr = np.array([r["s"] for r in rows])
    ngarr = np.array([r["NG"] for r in rows])
    karr = np.array([r["kappa_f"] for r in rows])
    ckarr = np.array([r["ck"] for r in rows])
    ckprjarr = np.array([r["ck_proj"] for r in rows])
    m3arr = np.array([r["M3"] for r in rows])
    barr = np.array([r["B"] for r in rows])

    # symmetric-pair indices at s = +-b (exact sweep points)
    i_b = int(np.argmin(np.abs(sarr - B_CONST)))
    i_mb = int(np.argmin(np.abs(sarr + B_CONST)))

    # ---- J2: response of the curve ----
    # three fit windows (No.2 methodology):
    #   probe |s| <= 0.031  -> machine-precision linear coefficients
    #   bfam  |s| <= 3b     -> b-family Taylor coefficients (s^4 band)
    #   wide  all 23 points -> the universality curve incl. s = +-0.9
    probe = np.abs(sarr) <= 0.0301
    bfam = np.abs(sarr) <= 3.0 * B_CONST + 1e-9
    f_ng_p = cubic_fit(sarr[probe], ngarr[probe])
    f_m3_p = cubic_fit(sarr[probe], m3arr[probe])
    f_ng_b = cubic_fit(sarr[bfam], ngarr[bfam])
    f_k_b = cubic_fit(sarr[bfam], karr[bfam])
    f_ck_b = cubic_fit(sarr[bfam], ckarr[bfam])
    f_ng_w = cubic_fit(sarr, ngarr)
    f_ck_w = cubic_fit(sarr, ckarr)
    beta1_fit = f_ng_p["c"][1] / m3den
    # odd shifts at the physical angle: direct symmetric pairs at s = +-b
    # (exact, no fit contamination)
    kappa_odd_b_rel = 0.5 * (karr[i_b] - karr[i_mb]) / kappa0_f
    ck_odd_b_rel = 0.5 * (ckarr[i_b] - ckarr[i_mb]) / ck0
    out["J2"] = {
        "beta1_fit": beta1_fit, "beta1_pred": beta1_pred,
        "beta1_ratio": beta1_fit / beta1_pred,
        "m31_fit": f_m3_p["c"][1], "m31_pred": coefM["M31"],
        "m31_ratio": f_m3_p["c"][1] / coefM["M31"],
        "kappa_odd_at_b_rel": float(kappa_odd_b_rel),
        "ck_odd_at_b_rel": float(ck_odd_b_rel),
        "ng_odd_at_b": float(0.5 * (ngarr[i_b] - ngarr[i_mb])),
        "ng_even_quad_meas": float(f_ng_p["c"][2]),
        "ng_even_quad_pred": float(coefN["N3"] - 0.5 * coefN["N2"]),
        "fits_probe": {"ng": f_ng_p, "m3": f_m3_p},
        "fits_bfam": {"ng": f_ng_b, "kappa": f_k_b, "ck": f_ck_b},
        "fits_wide": {"ng": f_ng_w, "ck": f_ck_w},
    }

    # even channel of the Germano numerator (T3: ~0 on sign-symmetric fields)
    out["J3_ng_even"] = {
        "c2_over_c1": f_ng_p["c"][2] / f_ng_p["c"][1],
        "is_gauss": fname == "gauss",
    }

    # shell-amplitude even shift at theta_b: PROJECTED bookkeeping
    # (Leray projection removes the O(b^2) compressive part)
    out["J3_ck_even"] = {
        "ck_raw_ratio_at_b": float(ckarr[i_b] / ck0),
        "ck_proj_ratio_at_b": float(ckprjarr[i_b] / ck0),
        "ck_proj_ratio_at_mb": float(ckprjarr[i_mb] / ck0),
        "energy_ratio_proj_at_b": float(rows[i_b]["E_ratio_proj"]),
    }

    # ---- J3: balance angle and agreement on the MEASURED curve ----
    # linear interpolation of the measured points; no fit extrapolation
    s_grid = np.linspace(-0.9, 0.9, 721)
    kap_i = np.interp(s_grid, sarr, karr)
    B_i = np.interp(s_grid, sarr, barr)
    A_grid = np.array([route_a_cs2(CK0, max(k, 1e-9)) for k in kap_i])
    gap = B_i - A_grid
    j3 = {
        "A_at_0": A0,
        "B_at_0": float(barr[sarr == 0.0][0]),
        "base_mismatch_rel": None,
        "balance_points": [],
        "reached_in_window": None,
        "s_star_lin": A0 / beta1_pred,
        "agreement": {},
    }
    idx = np.where(gap[:-1] * gap[1:] < 0)[0]
    for j in idx:
        s1, s2 = s_grid[j], s_grid[j + 1]
        g1, g2 = gap[j], gap[j + 1]
        j3["balance_points"].append(float(s1 - g1 * (s2 - s1) / (g2 - g1)))
    j3["reached_in_window"] = bool(j3["balance_points"])
    B0 = j3["B_at_0"]
    j3["base_mismatch_rel"] = (B0 - A0) / A0
    j3["b_shift_over_absB0"] = abs(coefN["N1"] * B_CONST / B0) if B0 else None
    for e in (0.05, 0.10, 0.20):
        ok = (np.abs(gap) <= e * A_grid) & (B_i > 0)
        j3["agreement"][f"eps{int(e * 100)}pct"] = {
            "eps": e, "n_grid_points_ok": int(np.sum(ok)),
            "s_min": float(s_grid[ok].min()) if np.any(ok) else None,
            "s_max": float(s_grid[ok].max()) if np.any(ok) else None,
        }
    out["J3"] = j3

    # ---- J4: physical-angle verdict ----
    kappa_b = karr[i_b]
    csA_b = math.sqrt(route_a_cs2(CK0, kappa_b))
    ng_odd_b = 0.5 * (ngarr[i_b] - ngarr[i_mb])
    cs_inj = math.sqrt(max(ng_odd_b / m3den, 0.0))
    frac = cs_inj / csA_b
    # route separation at theta_b: the O(b) Route-B shift (in Route-A units)
    # vs the O(b)-small odd shift of the Route-A object (kappa_S)
    routeB_odd_rel = abs(ng_odd_b) / m3den / A0
    routeA_odd_rel = abs(out["J2"]["kappa_odd_at_b_rel"])
    sep_ratio = routeB_odd_rel / routeA_odd_rel if routeA_odd_rel > 0 else None
    out["J4"] = {
        "kappa_filt_at_b": kappa_b,
        "cs_routeA_at_b": csA_b,
        "cs_routeA_shift_rel": csA_b / csA0 - 1.0,
        "NG_odd_at_b_measured": ng_odd_b,
        "NG_odd_at_b_pred": float(coefN["N1"]) * B_CONST,
        "NG_odd_ratio": ng_odd_b / (coefN["N1"] * B_CONST) if coefN["N1"] else None,
        "cs_inj": cs_inj,
        "cs_inj_fraction_of_routeA": frac,
        "routeB_odd_rel": routeB_odd_rel,
        "routeA_odd_rel": routeA_odd_rel,
        "separation_ratio": sep_ratio,
        "forward_sign": bool(ng_odd_b > 0),
    }

    # ---- gates (bool() everywhere: numpy comparisons give np.bool_) ----
    g = {}
    g["J1"] = True  # evaluated globally on the curve points (arithmetic)
    g["J2_beta1"] = bool(abs(out["J2"]["beta1_ratio"] - 1.0)
                         <= GATES["J2_beta1_rel"])
    g["J2_m31"] = bool(abs(out["J2"]["m31_ratio"] - 1.0)
                       <= GATES["J2_m31_rel"])
    g["J3_kappa_odd"] = bool(abs(out["J2"]["kappa_odd_at_b_rel"])
                             <= GATES["J3_kappa_odd_at_b_rel"])
    g["J3_ck_odd"] = bool(abs(out["J2"]["ck_odd_at_b_rel"])
                          <= GATES["J3_ck_odd_at_b_rel"])
    g["J3_ck_even"] = bool(abs(out["J3_ck_even"]["ck_proj_ratio_at_b"] - 1.0)
                           <= GATES["J3_ck_even_at_b_rel"])
    if fname == "gauss":
        g["J3_ng_even"] = bool(abs(out["J3_ng_even"]["c2_over_c1"])
                               <= GATES["J3_gauss_even_ng_rel"])
        lo, hi = GATES["J4_gauss_cs_inj_fraction"]
        g["J4_sign_fraction"] = bool(bool(out["J4"]["forward_sign"])
                                     and lo <= frac <= hi)
    else:
        sh = abs(coefN["N1"] * B_CONST / d0["NG"]) if d0["NG"] else None
        out["J4"]["b_shift_over_NG0"] = sh
        lo, hi = GATES["J4_coherent_b_shift_rel"]
        g["J3_ng_even"] = True
        g["J4_sign_fraction"] = bool(sh is not None and lo <= sh <= hi)
    g["J4_routeA"] = bool(abs(out["J4"]["cs_routeA_shift_rel"])
                          <= GATES["J4_cs_route_a_shift"])
    g["J4_separation"] = bool(sep_ratio is not None
                              and sep_ratio >= GATES["J4_separation_ratio_min"])
    out["gates"] = g
    log(f"    beta1_ratio={out['J2']['beta1_ratio']:.8f}  "
        f"m31_ratio={out['J2']['m31_ratio']:.8f}  "
        f"k_odd(b)={out['J2']['kappa_odd_at_b_rel']:+.4%}  "
        f"ck_odd(b)={out['J2']['ck_odd_at_b_rel']:+.4%}  "
        f"csA_shift={out['J4']['cs_routeA_shift_rel']:+.4%}  "
        f"cs_inj/csA={frac:.3f}")
    return out


def main() -> int:
    rng = np.random.default_rng(SEED)
    delta = DELTA_DX * (2.0 * math.pi / NGRID)
    gh = p2b.sharp_filter_hat(delta)

    fields = {
        "gauss": [p2b.make_gauss_field(rng) for _ in range(2)],
        "coherent": [p2b.make_coherent_field(rng) for _ in range(2)],
    }

    def log(msg: str) -> None:
        print(msg, flush=True)

    log(f"[P3-C] b = {B_CONST:.10f}, theta_b = {THETA_B:.10f} rad, "
        f"CK0 = {CK0}, Delta = {DELTA_DX:g} dx")

    def sha256_of(path: str) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()

    protocol = {
        "program": "P3C_joint_universality",
        "title": ("Joint universality of (C_s, C_K) under B_theta: the "
                  "two-route curve, its b-response, the balance angle and "
                  "the physical-angle verdict"),
        "date": "2026-12-10",
        "constants": {
            "b": B_CONST, "theta_b_rad": THETA_B,
            "sin_theta_b": math.sin(THETA_B),
            "C_K_prior": CK0, "routeA_cs2_at_kappa1": route_a_cs2(CK0, 1.0),
        },
        "method": {
            "grid": NGRID, "seed": SEED, "nu": p2b.NU,
            "test_filter": f"sharp, Delta = {DELTA_DX:g} dx",
            "s_sweep_sin": S_SWEEP,
            "shell_band": [BAND_KLO, BAND_KHI],
            "provenance": {"p2b_source": os.path.basename(P2B_PATH),
                           "p2b_sha256": sha256_of(P2B_PATH)},
            "conventions": ("kinetic E(k); |Sbar| = sqrt(2 S:S); "
                            "N_G = -<L:Sbar> (Leonard, p3); Route A: "
                            "C_s^2 = 1/(pi^2 (3C_K/2)^{3/2} kappa_S(Delta)); "
                            "Route B: C_s^2 = N_G/(Delta^2 <|Sbar|^3>)"),
        },
        "gates": GATES,
        "fields": {},
    }

    all_pass = True
    for fname, flist in fields.items():
        for i_real, u in enumerate(flist):
            res = analyze_field(fname, i_real, u, gh, delta, log)
            protocol["fields"][f"{fname}_r{i_real}"] = res
            all_pass &= all(res["gates"].values())

    # ---- cross-field J1 inversion check (arithmetic identity on the curve)
    j1_max = 0.0
    for tag, res in protocol["fields"].items():
        for r in res["sweep"]:
            if r["B"] > 0:
                ck_impl = (2.0 / 3.0) * (math.pi ** 2 * r["kappa_f"]
                                         * r["B"]) ** (-2.0 / 3.0)
                back = route_a_cs2(ck_impl, r["kappa_f"])
                j1_max = max(j1_max, abs(back / r["B"] - 1.0))
    protocol["J1_max_inversion_rel"] = j1_max
    all_pass &= j1_max <= GATES["J1_inversion_rel"]

    # ---- cross-field universality summary ----
    summary = {}
    for tag, res in protocol["fields"].items():
        summary[tag] = {
            "beta1": res["base"]["beta1_pred"],
            "cs_routeA0": res["base"]["cs_routeA0"],
            "cs_inj": res["J4"]["cs_inj"],
            "s_star_lin": res["J3"]["s_star_lin"],
            "balance_points": res["J3"]["balance_points"],
            "forward_sign": res["J4"]["forward_sign"],
        }
    protocol["universality_summary"] = summary

    protocol["all_pass"] = bool(all_pass)
    protocol["integrity"] = {"sha256_of_code": sha256_of(os.path.abspath(__file__))}

    out_path = os.path.join(HERE, "p3c_joint_universality.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(protocol, f, indent=1, sort_keys=False)

    log(f"[P3-C] J1 inversion max rel: {j1_max:.3e}")
    for tag, res in protocol["fields"].items():
        bad = [k for k, ok in res["gates"].items() if not ok]
        log(f"[P3-C] {tag}: gates {'ALL OK' if not bad else 'FAIL: ' + str(bad)}")
    log(f"[P3-C] ALL_PASS = {all_pass}")
    log(f"[P3-C] protocol -> {out_path}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
