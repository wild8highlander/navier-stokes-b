#!/usr/bin/env python3
"""Research No. 5 of the b-bridge program: the filtered-strain intermittency
kappa_S(Delta) as a scaling function on the P4 DNS ensemble.

Research No.1 corrected the master relation to

    C_s = 1 / (pi (3 C_K/2)^(3/4) sqrt(kappa_S)),   kappa_S(Delta) >= 1,

and stated honestly (01, sec. 5) that "the right object for the master
relation is the FILTERED moment kappa_S(Delta, Re) -- a scaling function,
not a constant" and that its filter-width measurement "is the natural
follow-up experiment".  No.4 measured one point of that function
(kappa_S(Delta = 4 dx) = 1.1385, near-Gaussian) and its docstring already
promised the Delta = 2, 3, 4, 6 dx axis.  Research No.5 executes the
measurement:

  M1  the pinned P4 DNS trajectory (48^3, seed 424242, NU = 0.0035,
      DT = 0.004, 1600-step spin-up + 24 snapshots x 10 steps -- bitwise
      the same ensemble as No.4, determinism gated against the pinned
      spin-up E-track of data/p4d_dns_functional.json);
  M2  per snapshot, for BOTH filter families (sharp and Gaussian) and
      Delta in {1, 2, 3, 4, 6, 8, 12} dx:
        kappa_S(Delta) = <|Sbar|^3> / <|Sbar|^2>^(3/2)   (repo convention
        |Sbar| = sqrt(2 S:S)),  <|Sbar|^2>(Delta),  <|Sbar|^3>(Delta),
        the cutoff k_c = pi/Delta in grid units and in Kolmogorov units
        k_c*eta (eta from the per-snapshot eps), and the Route-A constant
        C_s(Δ) = 1/(pi (3 C_K/2)^(3/4) sqrt(kappa_S(Delta))) at C_K = 1.5;
  M3  the ensemble means / ranges per (family, Delta) and the raw-field
      kappa_S (Delta -> 0 limit, the intermittency of the full field);
  M4  a power-law diagnostic  kappa_S ~ (k_c eta)^(-gamma)  over the
      resolved band k_c*eta in [0.1, 1.0] (log-log fit, per family),
      reported as a measurement with its fit residual.

Gates (pre-registered, honest):
  G1  Lyapunov: kappa_S(Delta) >= 1 - 1e-12 for every (snapshot, Delta,
      family) -- a theorem, gated;
  G2  cross-protocol: the ensemble mean kappa_S(Delta = 4 dx, sharp)
      reproduces the pinned No.4 value (data/p4d_dns_functional.json,
      ensemble means kappa_filt) to 1e-9 relative -- the two studies run
      the bitwise-same ensemble through the same diagnostics;
  G3  trajectory determinism: the spin-up E-track (steps 0..1400, every
      200) matches the pinned No.4 provenance spinup_E_track bitwise
      (<= 1e-12 absolute);
  G4  well-posedness: <|Sbar|^2>(Delta) > 0 for every (snapshot, Delta,
      family);
  G5  family consistency: |kappa_S^Gauss(Delta) - kappa_S^sharp(Delta)|
      <= 0.10 in absolute kappa_S units at every Delta of the ensemble
      mean (pre-registered generous band: the two filters probe the same
      field at nearby cutoffs, but are not the same filter).

Deterministic, numpy-only, ~6-8 min.  Writes
p5e_kappa_filter_scaling.json (same integrity pattern: constants, method,
per-snapshot rows, ensemble block, fits, gates, all_pass, SHA-256 of the
sources).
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
DATA = os.path.join(HERE, os.pardir, "data")
P4D_PATH = os.path.join(DATA, "p4d_dns_functional.json")

DELTAS_DX = (1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0)
FAMILIES = ("sharp", "gauss")
N_SNAPS = 24

GATES = {
    "G1_lyapunov_abs": 1e-12,
    "G2_cross_protocol_rel": 1e-9,
    "G3_determinism_abs": 1e-12,
    "G5_family_consistency_abs": 0.10,
}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log(f"[P5-E] kappa_S(Delta) scaling on P4 DNS; b = {B_CONST:.10f}, "
        f"Delta in {DELTAS_DX} dx, families {FAMILIES}")

    with open(P4D_PATH, "r", encoding="utf-8") as fh:
        p4d = json.load(fh)
    pinned_track = {int(k): v
                    for k, v in p4d["provenance"]["spinup_E_track"].items()}
    pinned_kappa4 = float(p4d["ensemble"]["means"]["kappa_filt"])
    log(f"[P5-E] pinned No.4 reference: kappa_S(4dx) = {pinned_kappa4:.6f}, "
        f"E-track keys {sorted(pinned_track)}")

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

    dx = 2.0 * math.pi / NGRID
    eta_grid = None

    e_track = {}
    for step in range(p4.N_STEPS):
        dns.step()
        if step % 200 == 0:
            e_track[step] = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / p4.N ** 6
    det_max = max(abs(e_track[k] - pinned_track[k]) for k in pinned_track)
    log(f"[P5-E] spin-up done; determinism vs pinned No.4 track: "
        f"max|dE| = {det_max:.1e}")

    # filter masks: sharp via the No.2 machinery, Gaussian via the DNS
    # engine's gauss_hat (both in grid units, Delta = n_dx * dx)
    gh = {}
    kc = {}
    for n_dx in DELTAS_DX:
        delta = n_dx * dx
        gh[("sharp", n_dx)] = p2.sharp_filter_hat(delta)
        gh[("gauss", n_dx)] = p4.gauss_hat(dns.kmag, delta)
        kc[n_dx] = math.pi / delta          # grid units

    # ------------------------------------------------------------------
    # 2. per-snapshot measurements
    # ------------------------------------------------------------------
    rows = []
    log("[P5-E] stationary ensemble: 24 snapshots x 10 steps")
    for i_snap in range(N_SNAPS):
        for _ in range(10):
            dns.step()
        u = dns.phys()
        eps = dns.dissipation()
        eta_grid = (p4.NU ** 3 / eps) ** 0.25     # grid units
        sm_raw = p2.strain_tensor(u)
        s2_raw = 2.0 * p2.s2_frobenius(sm_raw)    # repo convention |S|^2
        kappa_raw = p2.kappa_s_of_s2(s2_raw)
        row = {"snapshot": i_snap, "eps": eps, "eta": eta_grid,
               "k_eta": 1.0 / eta_grid, "kappa_raw": kappa_raw,
               "s2_raw": float(np.mean(s2_raw)), "re_lambda": None}
        upr = math.sqrt(2.0 * float(np.sum(dns.spectrum())))
        lam = math.sqrt(15.0 * p4.NU * upr ** 2 / eps)
        row["re_lambda"] = upr * lam / p4.NU
        for fam in FAMILIES:
            for n_dx in DELTAS_DX:
                ubar = p2.filter_field(u, gh[(fam, n_dx)])
                sm_b = p2.strain_tensor(ubar)
                s2b = 2.0 * p2.s2_frobenius(sm_b)
                kap = p2.kappa_s_of_s2(s2b)
                cs_a = 1.0 / (math.pi * (1.5 * CK_PRIOR) ** 0.75
                              * math.sqrt(kap))
                row[f"kappa_{fam}_{int(n_dx)}"] = kap
                row[f"s2_{fam}_{int(n_dx)}"] = float(np.mean(s2b))
                row[f"s3_{fam}_{int(n_dx)}"] = float(np.mean(s2b ** 1.5))
                row[f"cs_routeA_{fam}_{int(n_dx)}"] = cs_a
        rows.append(row)
        if i_snap % 6 == 0:
            log(f"  snap {i_snap:2d}: kappa_raw={kappa_raw:.4f}  "
                f"kappa_sharp_4={row['kappa_sharp_4']:.4f}  "
                f"kappa_gauss_4={row['kappa_gauss_4']:.4f}  "
                f"Re_lam={row['re_lambda']:.1f}")

    # ------------------------------------------------------------------
    # 3. ensemble block + power-law diagnostic
    # ------------------------------------------------------------------
    ens = {}
    for fam in FAMILIES:
        for n_dx in DELTAS_DX:
            kap = np.array([r[f"kappa_{fam}_{int(n_dx)}"] for r in rows])
            ens[f"{fam}_{int(n_dx)}"] = {
                "kappa_mean": float(np.mean(kap)),
                "kappa_min": float(np.min(kap)),
                "kappa_max": float(np.max(kap)),
                "s2_mean": float(np.mean(
                    [r[f"s2_{fam}_{int(n_dx)}"] for r in rows])),
                "s3_mean": float(np.mean(
                    [r[f"s3_{fam}_{int(n_dx)}"] for r in rows])),
                "kc_grid": kc[n_dx],
                "kc_eta_mean": float(kc[n_dx]
                                     * np.mean([r["eta"] for r in rows])),
                "cs_routeA_mean": float(np.mean(
                    [r[f"cs_routeA_{fam}_{int(n_dx)}"] for r in rows])),
            }
    ens["raw"] = {
        "kappa_mean": float(np.mean([r["kappa_raw"] for r in rows])),
        "re_lambda_mean": float(np.mean([r["re_lambda"] for r in rows])),
        "eta_mean": float(np.mean([r["eta"] for r in rows])),
        "k_eta_mean": float(np.mean([r["k_eta"] for r in rows])),
    }

    # kappa_S ~ (k_c eta)^(-gamma) over k_c*eta in [0.1, 1.0]
    fits = {}
    for fam in FAMILIES:
        pts = []
        for n_dx in DELTAS_DX:
            kce = ens[f"{fam}_{int(n_dx)}"]["kc_eta_mean"]
            if 0.1 <= kce <= 1.0:
                pts.append((math.log(kce),
                            math.log(ens[f"{fam}_{int(n_dx)}"]["kappa_mean"])))
        if len(pts) >= 3:
            x = np.array([p[0] for p in pts])
            y = np.array([p[1] for p in pts])
            slope, intercept = np.polyfit(x, y, 1)
            resid = y - (slope * x + intercept)
            fits[fam] = {
                "gamma": float(-slope),
                "band_kc_eta": [float(math.exp(x.min())),
                                float(math.exp(x.max()))],
                "n_points": int(len(pts)),
                "max_abs_residual": float(np.max(np.abs(resid))),
            }

    # ------------------------------------------------------------------
    # 4. gates
    # ------------------------------------------------------------------
    g = {}
    g["G1_lyapunov"] = bool(all(
        r[f"kappa_{fam}_{int(n_dx)}"] >= 1.0 - GATES["G1_lyapunov_abs"]
        for r in rows for fam in FAMILIES for n_dx in DELTAS_DX))
    kappa4_mean = ens["sharp_4"]["kappa_mean"]
    g["G2_cross_protocol"] = bool(
        abs(kappa4_mean - pinned_kappa4) / pinned_kappa4
        <= GATES["G2_cross_protocol_rel"])
    g["G3_determinism"] = bool(det_max <= GATES["G3_determinism_abs"])
    g["G4_well_posed"] = bool(all(
        r[f"s2_{fam}_{int(n_dx)}"] > 0.0
        for r in rows for fam in FAMILIES for n_dx in DELTAS_DX))
    g["G5_family_consistency"] = bool(all(
        abs(ens[f"gauss_{int(n_dx)}"]["kappa_mean"]
            - ens[f"sharp_{int(n_dx)}"]["kappa_mean"])
        <= GATES["G5_family_consistency_abs"] for n_dx in DELTAS_DX))
    all_pass = all(g.values())

    protocol = {
        "program": "P5E_kappa_filter_scaling",
        "title": ("The filtered-strain intermittency kappa_S(Delta) as a "
                  "scaling function on the P4 DNS ensemble: both filter "
                  "families, seven filter widths, the Route-A constant "
                  "per filter"),
        "date": "2026-12-11",
        "constants": {
            "b": B_CONST, "theta_b_rad": THETA_B,
            "C_K_prior": CK_PRIOR,
            "grid": p4.N, "nu": p4.NU, "dt": p4.DT, "seed": 424242,
            "deltas_dx": list(DELTAS_DX),
            "families": list(FAMILIES),
            "conventions": ("repo |Sbar| = sqrt(2 S:S); sharp cutoff "
                            "k_c = pi/Delta; Gaussian filter of the DNS "
                            "engine (p4.gauss_hat); eta = (nu^3/eps)^(1/4) "
                            "per snapshot"),
        },
        "provenance": {
            "p2_source": os.path.basename(P2B_PATH),
            "p2_sha256": sha256_of(P2B_PATH),
            "p4_source": os.path.basename(P4_PATH),
            "p4_sha256": sha256_of(P4_PATH),
            "p4d_reference": os.path.basename(P4D_PATH),
            "p4d_sha256": sha256_of(P4D_PATH),
            "pinned_kappa_filt_4dx": pinned_kappa4,
            "spinup_E_track": e_track,
            "determinism_max_abs_vs_pinned": det_max,
        },
        "rows": rows,
        "ensemble": ens,
        "power_law_fits": fits,
        "gates_thresholds": GATES,
        "gates": g,
        "all_pass": bool(all_pass),
        "integrity": {"sha256_of_code": sha256_of(os.path.abspath(__file__))},
    }
    out = os.path.join(HERE, "p5e_kappa_filter_scaling.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=1)

    for k, ok in g.items():
        log(f"[P5-E] gate {k}: {'OK' if ok else 'FAIL'}")
    log(f"[P5-E] ensemble kappa_S(Delta), sharp: "
        + ", ".join(f"{int(nd)}dx={ens[f'sharp_{int(nd)}']['kappa_mean']:.4f}"
                    for nd in DELTAS_DX))
    log(f"[P5-E] ensemble kappa_S(Delta), gauss: "
        + ", ".join(f"{int(nd)}dx={ens[f'gauss_{int(nd)}']['kappa_mean']:.4f}"
                    for nd in DELTAS_DX))
    if fits:
        for fam, f in fits.items():
            log(f"[P5-E] power law ({fam}): kappa_S ~ (kc*eta)^({-f['gamma']:+.3f})"
                f" over kc*eta {f['band_kc_eta'][0]:.2f}..{f['band_kc_eta'][1]:.2f}"
                f" (max resid {f['max_abs_residual']:.1e})")
    log(f"[P5-E] ALL_PASS = {all_pass}")
    log(f"[P5-E] protocol -> {out}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
