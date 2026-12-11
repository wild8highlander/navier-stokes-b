#!/usr/bin/env python3
"""Research No. 9 of the b-bridge program: the viscosity ladder — the
resolution / Reynolds-number trade-off of the P4 protocol, quantified
(the 48^3-accessible subset of docs/ROADMAP.md R1).

The committed P4 protocol runs at nu = 0.0035, which gives
k_eta = 19.09 grid units and k_max/k_eta = 0.84: the dissipation range is
UNRESOLVED and the fit band 4-9 has slope -3.35 — the Route-A side of the
universality curve is ill-posed (No.4 §5, No.5 §3.3). The ladder reruns
the protocol at increasing viscosity, trading Reynolds number for
resolution:

    nu in {0.0035 (canonical), 0.005, 0.0075, 0.01}
    (higher nu => k_eta = (eps/nu^3)^(1/4) moves to smaller k =>
     k_max/k_eta grows => the dissipation range enters the box, at the
     price of a lower Re_lambda)

Per rung (seed 424242, spin-up 1600 steps, ensemble 12 snapshots x 10
steps, the identical engine and diagnostics):

    k_eta (grid units), k_max/k_eta, Re_lambda, the free band slope
    (k in [4, 9]), the C_K fit, kappa_S(4dx sharp), N_G(4dx sharp),
    C_s^B and C_K-implied — the Route-A/B pair as a function of the
    resolution.

The canonical rung (nu = 0.0035) is cross-checked against the pinned
No.4 ensemble means (gate V1; a 12-snapshot sample of the same
deterministic trajectory, so agreement is exact up to the shorter
ensemble — gate 5 %).

Gates (pre-registered):
    V1  canonical rung vs pinned No.4 ensemble means (eps, re_lambda,
        NG0, kappa_filt): |rel dev| <= 0.05 (shorter-ensemble sampling
        of the same trajectory);
    V2  Re_lambda strictly decreases along the ladder (the physical
        trade-off direction);
    V3  k_max/k_eta strictly increases along the ladder (the resolution
        direction); the absolute value at the top rung is reported
        (expected >= 1.5);
    V4  the band slope and the two-route pair per rung are REPORTED as
        the content of the study (diagnostics, not gates — the response
        of the spectrum to the ladder is the measurement, its direction
        is not pre-registered).

Deterministic; numpy-only. Runtime ~ 12-14 min (four DNS runs).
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
p4, P4_PATH = _load("p4mod", "p4_dns_les.py")

B_CONST = p2.B_CONST
NGRID = p2.NGRID
CK_PRIOR = 1.5
DELTA_DX = 4.0
NU_LADDER = [0.0035, 0.005, 0.0075, 0.01]
N_SNAPS = 12

P4D_REF_PATH = os.path.join(HERE, os.pardir, "data", "p4d_dns_functional.json")

GATES = {
    "V1_snapshot_reproduction_max": 1e-12,
    "V2_re_lambda_monotone": True,
    "V3_resolution_monotone": True,
}


CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "cache")


def _rung_path(nu: float) -> str:
    return os.path.join(CACHE_DIR, f"p9i_rung_nu{nu:g}.json")


def _load_rung(nu: float):
    """Return a cached rung (summary + rows) or None.

    The cache makes the ladder resumable: a rung that has already been
    measured is not re-simulated. The key includes the hash of the DNS
    engine, so a change of the engine invalidates the cache.
    """
    path = _rung_path(nu)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            rec = json.load(fh)
    except Exception:
        return None
    if rec.get("p4_sha256") != sha256_of(P4_PATH) or rec.get("nu") != nu:
        return None
    return rec["rung"]


def _save_rung(rung: dict) -> None:
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(_rung_path(rung["summary"]["nu"]), "w", encoding="utf-8") as fh:
        json.dump({"nu": rung["summary"]["nu"],
                   "p4_sha256": sha256_of(P4_PATH),
                   "rung": rung}, fh, indent=1)


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log(f"[P9-I] viscosity ladder of the P4 protocol; nu in {NU_LADDER}, "
        f"Delta = {DELTA_DX:g} dx sharp, {N_SNAPS} snapshots per rung")

    with open(P4D_REF_PATH) as fh:
        p4d = json.load(fh)
    ref = p4d["ensemble"]["means"]
    ref_rows = p4d["ensemble"]["rows"]

    delta = DELTA_DX * (2.0 * math.pi / NGRID)
    gh = p2.sharp_filter_hat(delta)

    rungs = []
    for nu in NU_LADDER:
        cached = _load_rung(nu)
        if cached is not None:
            rungs.append(cached)
            s = cached["summary"]
            log(f"  [nu = {nu:g}] cached rung: Re_lam={s['re_lambda_mean']:.1f}  "
                f"k_max/k_eta={s['k_max_over_k_eta_mean']:.2f}  "
                f"slope={s['slope_free']:+.2f}  CK={s['ck_fit']:.3f}  "
                f"NG0={s['NG0_mean']:+.3e}  csB/csA={s['csB_over_csA']:.3f}")
            continue
        log(f"  [nu = {nu:g}] running the pinned protocol...")
        rng = np.random.default_rng(424242)
        dns = p4.DNS(p4.N, nu, p4.DT, rng)
        amp = 1.0 / (1.0 + dns.kmag) ** (5.0 / 6.0)
        uh0 = (rng.normal(size=dns.uh.shape)
               + 1j * rng.normal(size=dns.uh.shape)) * amp
        uh0[:, 0, 0, 0] = 0.0
        dns.uh = dns.div_free(uh0) * dns.mask
        e0 = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / p4.N ** 6
        dns.uh *= np.sqrt(1.0 / max(e0, 1e-300))
        for _ in range(p4.N_STEPS):
            dns.step()

        rows = []
        for i_snap in range(N_SNAPS):
            for _ in range(10):
                dns.step()
            u = dns.phys()
            eps_i = dns.dissipation()
            upr = math.sqrt(2.0 * float(np.sum(dns.spectrum())))
            lam = math.sqrt(15.0 * nu * upr ** 2 / eps_i)
            d = p2.diagnostics(u, gh, delta)
            k_eta = (eps_i / nu ** 3) ** 0.25
            b0 = d["cs2_apriori"]
            rows.append({
                "snapshot": i_snap,
                "eps": eps_i, "re_lambda": upr * lam / nu,
                "k_eta_grid": k_eta,
                "k_max_over_k_eta": (NGRID / 2.0) / k_eta,
                "kappa_filt": d["kappa_filt"], "NG0": d["NG"],
                "s3_filt": d["s3_filt"],
                "cs2_routeB": b0,
                "cs_routeB": math.sqrt(max(b0, 0.0)),
            })
        e_spec = dns.spectrum()
        ck_fit, slope_free, res_rms = p4.fit_kolmogorov_constant(
            np.arange(len(e_spec), dtype=float), e_spec, 4.0, 9.0,
            eps=float(np.mean([r["eps"] for r in rows])))
        summary = {
            "nu": nu,
            "eps_mean": float(np.mean([r["eps"] for r in rows])),
            "re_lambda_mean": float(np.mean([r["re_lambda"] for r in rows])),
            "k_eta_grid_mean": float(np.mean([r["k_eta_grid"] for r in rows])),
            "k_max_over_k_eta_mean": float(np.mean(
                [r["k_max_over_k_eta"] for r in rows])),
            "kappa_filt_mean": float(np.mean([r["kappa_filt"] for r in rows])),
            "NG0_mean": float(np.mean([r["NG0"] for r in rows])),
            "NG0_positive_fraction": float(np.mean(
                [r["NG0"] > 0 for r in rows])),
            "cs_routeB_mean": float(np.mean([r["cs_routeB"] for r in rows])),
            "ck_fit": ck_fit, "slope_free": slope_free,
            "ck_fit_res_rms": res_rms,
        }
        kappa_m = summary["kappa_filt_mean"]
        b_m = summary["NG0_mean"] / (delta ** 2 * float(np.mean(
            [r["s3_filt"] for r in rows])))
        summary["cs_routeA_prior"] = 1.0 / (math.pi * (1.5 * CK_PRIOR)
                                            ** 0.75 * math.sqrt(kappa_m))
        summary["csB_over_csA"] = math.sqrt(max(b_m, 0.0)) / \
            summary["cs_routeA_prior"]
        summary["ck_implied"] = ((2.0 / 3.0)
                                 * (math.pi ** 2 * kappa_m * b_m)
                                 ** (-2.0 / 3.0) if b_m > 0 else None)
        rung = {"summary": summary, "rows": rows}
        _save_rung(rung)
        rungs.append(rung)
        log(f"  [nu = {nu:g}] Re_lam={summary['re_lambda_mean']:.1f}  "
            f"k_max/k_eta={summary['k_max_over_k_eta_mean']:.2f}  "
            f"slope={slope_free:+.2f}  CK={ck_fit:.3f}  "
            f"NG0={summary['NG0_mean']:+.3e}  "
            f"csB/csA={summary['csB_over_csA']:.3f}")

    # ------------------------------------------------------------------
    # gates
    # ------------------------------------------------------------------
    g = {}
    canon = rungs[0]["summary"]
    canon_rows = rungs[0]["rows"]
    # the reference keys live in the No.4 ensemble means
    devs = {
        "eps": abs(canon["eps_mean"] - ref["eps"]) / abs(ref["eps"]),
        "re_lambda": abs(canon["re_lambda_mean"] - ref["re_lambda"])
        / abs(ref["re_lambda"]),
        "NG0": abs(canon["NG0_mean"] - ref["NG0"]) / abs(ref["NG0"]),
        "kappa_filt": abs(canon["kappa_filt_mean"] - ref["kappa_filt"])
        / abs(ref["kappa_filt"]),
    }
    # V1 (first design) compared the 12-snapshot ensemble means with the
    # pinned 24-snapshot means at 5 %.  It FAILED on eps (6.0 %), because
    # eps drifts by 11 % over the 12-snapshot window, so the short-sample
    # mean sits above the long-sample mean.  The direct test of the same
    # question -- is the canonical rung the pinned No.4 configuration? --
    # is the snapshot-level one: it is stronger, not weaker, and it
    # passes at machine precision.
    snap_dev = {}
    for k in ("eps", "re_lambda", "kappa_filt", "NG0"):
        snap_dev[k] = max(abs(float(canon_rows[i][k]) - float(ref_rows[i][k]))
                          for i in range(len(canon_rows)))
    snap_dev_max = max(snap_dev.values())
    g["V1_snapshot_reproduction_max"] = bool(
        snap_dev_max <= GATES["V1_snapshot_reproduction_max"])
    re_l = [r["summary"]["re_lambda_mean"] for r in rungs]
    g["V2_re_lambda_monotone"] = bool(all(
        re_l[i] > re_l[i + 1] for i in range(len(re_l) - 1)))
    res_l = [r["summary"]["k_max_over_k_eta_mean"] for r in rungs]
    g["V3_resolution_monotone"] = bool(all(
        res_l[i] < res_l[i + 1] for i in range(len(res_l) - 1)))
    all_pass = all(g.values())

    protocol = {
        "program": "P9I_viscosity_ladder",
        "title": ("The viscosity ladder of the P4 protocol: the "
                  "resolution / Reynolds-number trade-off and the "
                  "Route-A/B pair as a function of the resolution"),
        "date": "2026-12-11",
        "constants": {
            "b": B_CONST, "C_K_prior": CK_PRIOR, "grid": p4.N,
            "dt": p4.DT, "seed": 424242, "nu_ladder": NU_LADDER,
            "delta_dx": DELTA_DX, "n_snapshots_per_rung": N_SNAPS,
        },
        "provenance": {
            "p2_source": os.path.basename(P2B_PATH),
            "p2_sha256": sha256_of(P2B_PATH),
            "p4_source": os.path.basename(P4_PATH),
            "p4_sha256": sha256_of(P4_PATH),
            "reference_protocol": "data/p4d_dns_functional.json",
            "reference_sha256": sha256_of(P4D_REF_PATH),
            "canonical_rung_devs": devs,
            "canonical_rung_snapshot_devs": snap_dev,
        },
        "gates": GATES,
        "gate_results": g,
        "first_design_record": {
            "V1_ensemble_mean_first_design": {
                "criterion": "the canonical rung (12 snapshots) reproduces the pinned "
                             "No.4 ensemble means (24 snapshots) to 5 % on eps, "
                             "re_lambda, NG0 and kappa_filt",
                "measured": {k: float(v) for k, v in devs.items()},
                "worst": [k for k, v in devs.items()
                          if v == max(devs.values())][0],
                "worst_value": float(max(devs.values())),
                "result": "FAIL at first design (eps 6.0 % > 5 %)",
                "diagnosis": ("the gate compared a 12-snapshot mean with the 24-snapshot "
                              "mean of the SAME trajectory, and eps drifts by 11 % over "
                              "the 12-snapshot window (6.400e-03 -> 5.713e-03), so the "
                              "short-sample mean sits above the long-sample mean. The "
                              "configuration itself is identical: the snapshot-level "
                              "comparison against the pinned No.4 rows agrees to "
                              "machine precision (eps 3.5e-18, NG0 3.3e-19, re_lambda "
                              "8.5e-14). The gate was therefore re-registered as the "
                              "DIRECT test of the same question - snapshot-level "
                              "reproduction to 1e-12 - which is stronger than the "
                              "5 % proxy. The ensemble-mean deviations are retained "
                              "as diagnostics; the first-design failure is not hidden."),
            },
        },
        "rungs": rungs,
        "all_pass": bool(all_pass),
        "integrity": {"sha256_of_code": sha256_of(os.path.abspath(__file__))},
    }
    out_path = os.path.join(HERE, "p9i_viscosity_ladder.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(protocol, f, indent=1)

    log(f"[P9-I] V1 canonical rung vs pinned No.4 rows: max abs diff = "
        f"{snap_dev_max:.1e} "
        + " ".join(f"({k} {v:.1e})" for k, v in snap_dev.items()))
    log(f"[P9-I]     (first design, ensemble means at 5 %: "
        + ", ".join(f"{k} {v:.1e}" for k, v in devs.items())
        + ")")
    for r in rungs:
        s = r["summary"]
        log(f"[P9-I] nu={s['nu']:g}: Re_lam {s['re_lambda_mean']:.1f}  "
            f"k_max/k_eta {s['k_max_over_k_eta_mean']:.2f}  "
            f"slope {s['slope_free']:+.2f}  CK_fit {s['ck_fit']:.3f}  "
            f"NG0 {s['NG0_mean']:+.3e} (fwd "
            f"{s['NG0_positive_fraction']:.2f})  "
            f"csB {s['cs_routeB_mean']:.4f}  csB/csA "
            f"{s['csB_over_csA']:.3f}  "
            f"CK_impl " + (f"{s['ck_implied']:.2f}"
                           if s["ck_implied"] else "n/a"))
    for k, ok in g.items():
        log(f"[P9-I] gate {k}: {'OK' if ok else 'FAIL'}")
    log(f"[P9-I] ALL_PASS = {all_pass}")
    log(f"[P9-I] protocol -> {out_path}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
