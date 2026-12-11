#!/usr/bin/env python3
"""Research No. 8 of the b-bridge program: the dynamic-procedure b-correction
Delta C_s^2 measured on the FULL P4 DNS ensemble.

Research No.4 measured the b-shift of the Germano numerator on 4 of the 24
stationary snapshots and concluded (04, sec. 7, item 1): "The measured
Delta C_s^2 = b N^(1) / (Delta^2 <|Sbar|^3>) on DNS at Delta = 4dx equals
~1.10 x the base B(0) -- an O(1) forward-signed correction that any
dynamic-Smagorinsky evaluation at coarse test filters must carry.  This is
the first DNS-level quantification of the phase-coherence channel."

Research No.8 promotes that 4-snapshot measurement to the full ensemble and
turns it into the deliverable proper:

  M1  the pinned P4 DNS trajectory (bitwise the No.4 ensemble, 24
      snapshots; determinism gated against the pinned spin-up E-track);
  M2  per snapshot at Delta = 4 dx (sharp):
        N_G(0),  kappa_S(Delta),  <|Sbar|^3>(Delta);
        the theta = 0 coefficients N^(1), N^(2), N^(3)
        (germano_coefficients -- the unified functional of No.2);
        the direct rotations at s = +-b:  N_G(+b), N_G(-b);
  M3  the dynamic-procedure bookkeeping per snapshot:
        B(0)      = N_G(0) / (Delta^2 <|Sbar|^3>);
        Delta B   = b N^(1) / (Delta^2 <|Sbar|^3>)       (the b-correction)
        B(b)      = B(0) + Delta B                        (the corrected pair)
        B(b)_dir  = N_G(b) / (Delta^2 <|Sbar|^3>(+b))     (directly measured)
        C_s^B(0) = sqrt(B(0)),  C_s^B(b) = sqrt(B(b)),  C_s^B(b)_dir;
        the relative shift ratio rho = b N^(1) / N_G(0);
  M4  ensemble statistics of rho (mean / range / fraction > 1 -- "the
      channel rivals the base"), and its Rank/Pearson correlation with
      the per-snapshot flow state (Re_lambda, eps, u_rms) -- the
      partition diagnostic of No.4 sec. 3, now with n = 24;
  M5  the odd-part consistency per snapshot:
        (N_G(+b) - N_G(-b)) / 2  vs  b N^(1)  (the cubic correction ~0.8%).

Gates (pre-registered, honest):
  G1  forward base: N_G(0) > 0 on 24/24 snapshots;
  G2  forward shift: N_G(+b) > N_G(0) on 24/24 snapshots;
  G3  odd-part consistency: |(N_G(+b) - N_G(-b))/2 - b N^(1)| / (b N^(1))
      <= 0.05 on 24/24 (the measured No.4 cubic level ~0.8%, generous
      band pre-registered);
  G4  O(1) channel: ensemble mean rho in [0.7, 1.5] (pre-registered band
      around the No.4 measured 1.076-1.134);
  G5  trajectory determinism vs the pinned No.4 E-track (<= 1e-12).

Deterministic, numpy-only, ~5-7 min.  Writes
p8h_dynamic_b_correction.json.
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
THETA_B = p2.THETA_B
NGRID = p2.NGRID
CK_PRIOR = 1.5
DELTA_DX = 4.0
DATA = os.path.join(HERE, os.pardir, "data")
P4D_PATH = os.path.join(DATA, "p4d_dns_functional.json")

N_SNAPS = 24

GATES = {
    "G3_odd_part_rel": 0.05,
    "G4_rho_band": (0.7, 1.5),
    "G5_determinism_abs": 1e-12,
}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pearson(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-300 or np.std(y) < 1e-300:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    return pearson(rx, ry)


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log(f"[P8-H] dynamic-procedure b-correction on the full P4 ensemble; "
        f"b = {B_CONST:.10f}, Delta = {DELTA_DX:g} dx")

    with open(P4D_PATH, "r", encoding="utf-8") as fh:
        p4d = json.load(fh)
    pinned_track = {int(k): v
                    for k, v in p4d["provenance"]["spinup_E_track"].items()}

    # ------------------------------------------------------------------
    # 1. spin-up: bitwise the pinned P4 trajectory
    # ------------------------------------------------------------------
    rng = np.random.default_rng(424242)
    dns = p4.DNS(p4.N, p4.NU, p4.DT, rng)
    amp = 1.0 / (1.0 + dns.kmag) ** (5.0 / 6.0)
    uh0 = (rng.normal(size=dns.uh.shape)
           + 1j * rng.normal(size=dns.uh.shape)) * amp
    uh0[:, 0, 0, 0] = 0.0
    dns.uh = dns.div_free(uh0) * dns.mask
    e0 = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / p4.N ** 6
    dns.uh *= np.sqrt(1.0 / max(e0, 1e-300))

    delta = DELTA_DX * (2.0 * math.pi / NGRID)
    gh = p2.sharp_filter_hat(delta)

    e_track = {}
    for step in range(p4.N_STEPS):
        dns.step()
        if step % 200 == 0:
            e_track[step] = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / p4.N ** 6
    det_max = max(abs(e_track[k] - pinned_track[k]) for k in pinned_track)
    log(f"[P8-H] spin-up done; determinism vs pinned No.4 track: "
        f"max|dE| = {det_max:.1e}")

    # ------------------------------------------------------------------
    # 2. per-snapshot measurement + dynamic bookkeeping
    # ------------------------------------------------------------------
    rows = []
    log("[P8-H] ensemble: 24 snapshots x 10 steps")
    for i_snap in range(N_SNAPS):
        for _ in range(10):
            dns.step()
        u = dns.phys()
        d0 = p2.diagnostics(u, gh, DELTA_DX)
        coefN = p2.germano_coefficients(u, gh)
        eps = dns.dissipation()
        upr = math.sqrt(2.0 * float(np.sum(dns.spectrum())))
        lam = math.sqrt(15.0 * p4.NU * upr ** 2 / eps)
        rel = upr * lam / p4.NU

        vb, _ = p2.b_transform(u, +B_CONST)
        db = p2.diagnostics(vb, gh, DELTA_DX)
        vmb, _ = p2.b_transform(u, -B_CONST)
        dmb = p2.diagnostics(vmb, gh, DELTA_DX)

        ng0 = d0["NG"]
        s3 = d0["s3_filt"]
        n1 = coefN["N1"]
        b0 = ng0 / (delta ** 2 * s3)
        d_b = n1 * B_CONST / (delta ** 2 * s3)
        odd_b = 0.5 * (db["NG"] - dmb["NG"])
        odd_pred = n1 * B_CONST
        rho = n1 * B_CONST / ng0 if ng0 else None

        rows.append({
            "snapshot": i_snap, "re_lambda": rel, "eps": eps,
            "NG0": ng0, "s3_filt": s3, "kappa_filt": d0["kappa_filt"],
            "N1": n1, "N2": coefN["N2"], "N3": coefN["N3"],
            "NG_at_b": db["NG"], "NG_at_minus_b": dmb["NG"],
            "s3_at_b": db["s3_filt"],
            "B0": b0, "dB": d_b, "Bb_lin": b0 + d_b,
            "Bb_direct": db["NG"] / (delta ** 2 * db["s3_filt"]),
            "csB0": math.sqrt(max(b0, 0.0)),
            "csBb_lin": math.sqrt(max(b0 + d_b, 0.0)),
            "csBb_direct": math.sqrt(max(db["NG"] / (delta ** 2
                                                       * db["s3_filt"]),
                                         0.0)),
            "rho": rho,
            "ng_odd_b": odd_b, "ng_odd_pred": odd_pred,
            "odd_ratio": odd_b / odd_pred if odd_pred else None,
        })
        if i_snap % 6 == 0:
            log(f"  snap {i_snap:2d}: NG0={ng0:+.4e}  N1={n1:+.4e}  "
                f"rho={rho:.3f}  odd/pred={rows[-1]['odd_ratio']:.4f}")

    # ------------------------------------------------------------------
    # 3. ensemble statistics
    # ------------------------------------------------------------------
    rho = np.array([r["rho"] for r in rows])
    ens = {
        "rho_mean": float(np.mean(rho)),
        "rho_min": float(np.min(rho)),
        "rho_max": float(np.max(rho)),
        "rho_gt1_fraction": float(np.mean(rho > 1.0)),
        "NG0_positive_fraction": float(np.mean(
            [r["NG0"] > 0 for r in rows])),
        "NG_shift_positive_fraction": float(np.mean(
            [r["NG_at_b"] > r["NG0"] for r in rows])),
        "B0_mean": float(np.mean([r["B0"] for r in rows])),
        "dB_mean": float(np.mean([r["dB"] for r in rows])),
        "csB0_mean": float(np.mean([r["csB0"] for r in rows])),
        "csBb_lin_mean": float(np.mean([r["csBb_lin"] for r in rows])),
        "csBb_direct_mean": float(np.mean([r["csBb_direct"] for r in rows])),
        "dB_over_B0_mean": float(np.mean([r["dB"] / r["B0"] for r in rows])),
        "odd_ratio_max_dev": float(np.max(
            [abs(r["odd_ratio"] - 1.0) for r in rows])),
        "corr_rho_relambda_pearson": pearson(
            rho, np.array([r["re_lambda"] for r in rows])),
        "corr_rho_relambda_spearman": spearman(
            rho, np.array([r["re_lambda"] for r in rows])),
        "corr_rho_eps_spearman": spearman(
            rho, np.array([r["eps"] for r in rows])),
    }

    # ------------------------------------------------------------------
    # 4. gates
    # ------------------------------------------------------------------
    g = {}
    g["G1_forward_base"] = bool(ens["NG0_positive_fraction"] == 1.0)
    g["G2_forward_shift"] = bool(ens["NG_shift_positive_fraction"] == 1.0)
    g["G3_odd_part"] = bool(ens["odd_ratio_max_dev"]
                            <= GATES["G3_odd_part_rel"])
    lo, hi = GATES["G4_rho_band"]
    g["G4_rho_O1"] = bool(lo <= ens["rho_mean"] <= hi)
    g["G5_determinism"] = bool(det_max <= GATES["G5_determinism_abs"])
    all_pass = all(g.values())

    protocol = {
        "program": "P8H_dynamic_b_correction",
        "title": ("The dynamic-procedure b-correction Delta C_s^2 = "
                  "b N^(1) / (Delta^2 <|Sbar|^3>) measured on the full "
                  "24-snapshot P4 DNS ensemble at Delta = 4 dx"),
        "date": "2026-12-11",
        "constants": {
            "b": B_CONST, "theta_b_rad": THETA_B,
            "C_K_prior": CK_PRIOR, "test_filter": "sharp, Delta = 4 dx",
            "grid": p4.N, "nu": p4.NU, "dt": p4.DT, "seed": 424242,
        },
        "provenance": {
            "p2_source": os.path.basename(P2B_PATH),
            "p2_sha256": sha256_of(P2B_PATH),
            "p4_source": os.path.basename(P4_PATH),
            "p4_sha256": sha256_of(P4_PATH),
            "p4d_reference": os.path.basename(P4D_PATH),
            "p4d_sha256": sha256_of(P4D_PATH),
            "spinup_E_track": e_track,
            "determinism_max_abs_vs_pinned": det_max,
        },
        "rows": rows,
        "ensemble": ens,
        "gates_thresholds": GATES,
        "gates": g,
        "all_pass": bool(all_pass),
        "integrity": {"sha256_of_code": sha256_of(os.path.abspath(__file__))},
    }
    out = os.path.join(HERE, "p8h_dynamic_b_correction.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=1)

    for k, ok in g.items():
        log(f"[P8-H] gate {k}: {'OK' if ok else 'FAIL'}")
    log(f"[P8-H] ensemble: rho mean {ens['rho_mean']:.3f} "
        f"[{ens['rho_min']:.3f}..{ens['rho_max']:.3f}], "
        f"rho>1 on {ens['rho_gt1_fraction']:.0%}; "
        f"C_s^B(0)={ens['csB0_mean']:.4f} -> "
        f"C_s^B(b)={ens['csBb_lin_mean']:.4f} (direct {ens['csBb_direct_mean']:.4f})")
    log(f"[P8-H] corr(rho, Re_lambda): pearson "
        f"{ens['corr_rho_relambda_pearson']:+.3f}, spearman "
        f"{ens['corr_rho_relambda_spearman']:+.3f}")
    log(f"[P8-H] ALL_PASS = {all_pass}")
    log(f"[P8-H] protocol -> {out}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
