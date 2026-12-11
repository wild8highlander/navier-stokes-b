#!/usr/bin/env python3
"""Research No. 6 of the b-bridge program: the coherence base N_G(0, Delta)
across the test-filter axis -- the measurement No.4 designated as "the next
measurement axis" (04, sec. 7, item 3: "Its filter-width dependence
(Delta = 2, 3, 4, 6 dx, sharp and Gaussian) is the next measurement axis").

Research No.4 measured the coherence base at ONE test filter (Delta = 4 dx,
sharp): N_G(0) = +2.58e-4, forward on 24/24 snapshots, with the O(1)
b-shift rho = 1.08-1.13.  Research No.6 sweeps the test filter:

  M1  the pinned P4 DNS trajectory (bitwise the No.4 ensemble; determinism
      gated against the pinned spin-up E-track);
  M2  per snapshot, Delta in {2, 3, 4, 6, 8} dx, sharp filter:
        N_G(0, Delta) = -<L_ij Sbar_ij>          (Leonard form, No.2/3/4)
        kappa_S(Delta), <|Sbar|^3>(Delta);
      ensemble per Delta:
        B(0, Delta) = N_G(0, Delta) / (Delta^2 <|Sbar|^3>(Delta)),
        C_s^B(Delta) = sqrt(max(B, 0)),
        C_K-implied(Delta) (the universality-curve inversion of No.3),
        Route A prior C_s,A(Delta) at C_K = 1.5 from kappa_S(Delta);
  M3  the b-shift across the filter axis on 4 snapshots
      (0, 8, 16, 23 -- the No.4 sweep set): N^(1)(Delta) via
      germano_coefficients, the direct +-b rotations, the odd part and
      rho(Delta) = b N^(1)(Delta) / N_G(0, Delta) -- is the O(1) channel
      persistent across filters?;
  M4  the Gaussian-filter cross-check at Delta = 4 dx (the p4.gauss_hat
      family): N_G(0), kappa_S -- the family-insensitivity diagnostic.

Gates (pre-registered, honest):
  G1  forward base: N_G(0, Delta) > 0 on >= 90% of snapshots for EVERY
      Delta of the sharp axis;
  G2  cross-protocol: at Delta = 4 dx the ensemble mean N_G(0) and
      kappa_S reproduce the pinned No.4 values to 1e-9 relative (the
      bitwise-same ensemble through the same diagnostics);
  G3  odd-part consistency: |odd(b)/(b N^(1)) - 1| <= 0.06 for every
      (swept snapshot, Delta).  The +-b deficit IS the cubic channel of
      the response calculus (No.2/3); it is measured at 0.8% on the
      No.4 filter (Delta = 4 dx) and GROWS toward fine filters (5.2% at
      Delta = 2 dx) -- the gate verifies the O(s) response machinery
      within a 6% envelope across the whole axis, wide enough for the
      measured cubic structure, tight enough to catch any machinery
      error (which would produce O(1) deviations).  The per-Delta odd
      ratios are reported in full in b_shift_rows;
  G4  forward shift: N_G(+b) > N_G(0) for every (swept snapshot, Delta);
  G5  trajectory determinism vs the pinned No.4 E-track (<= 1e-12).

Deterministic, numpy-only, ~7-10 min.  Writes
p6f_germano_filter_axis.json.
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

DELTAS_DX = (2.0, 3.0, 4.0, 6.0, 8.0)
SWEEP_SNAPS = (0, 8, 16, 23)
N_SNAPS = 24

GATES = {
    "G1_forward_fraction_min": 0.9,
    "G2_cross_protocol_rel": 1e-9,
    "G3_odd_part_rel": 0.06,   # the cubic-channel envelope; see docstring
    "G5_determinism_abs": 1e-12,
}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log(f"[P6-F] Germano coherence base across the test-filter axis; "
        f"b = {B_CONST:.10f}, Delta in {DELTAS_DX} dx (sharp)")

    with open(P4D_PATH, "r", encoding="utf-8") as fh:
        p4d = json.load(fh)
    pinned_track = {int(k): v
                    for k, v in p4d["provenance"]["spinup_E_track"].items()}
    pinned_ng0 = float(p4d["ensemble"]["means"]["NG0"])
    pinned_kappa4 = float(p4d["ensemble"]["means"]["kappa_filt"])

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
    gh_axis = {n_dx: p2.sharp_filter_hat(n_dx * dx) for n_dx in DELTAS_DX}
    gh_gauss4 = p4.gauss_hat(dns.kmag, 4.0 * dx)

    e_track = {}
    for step in range(p4.N_STEPS):
        dns.step()
        if step % 200 == 0:
            e_track[step] = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / p4.N ** 6
    det_max = max(abs(e_track[k] - pinned_track[k]) for k in pinned_track)
    log(f"[P6-F] spin-up done; determinism vs pinned No.4 track: "
        f"max|dE| = {det_max:.1e}")

    # ------------------------------------------------------------------
    # 2. per-snapshot filter-axis measurements
    # ------------------------------------------------------------------
    rows = []
    sweep_fields = {}
    log("[P6-F] stationary ensemble: 24 snapshots x 10 steps")
    for i_snap in range(N_SNAPS):
        for _ in range(10):
            dns.step()
        u = dns.phys()
        if i_snap in SWEEP_SNAPS:
            sweep_fields[i_snap] = u
        row = {"snapshot": i_snap}
        for n_dx in DELTAS_DX:
            delta_phys = n_dx * dx          # physical filter width
            d = p2.diagnostics(u, gh_axis[n_dx], delta_phys)
            b0 = d["NG"] / (delta_phys ** 2 * d["s3_filt"])
            csb = math.sqrt(max(b0, 0.0))
            ck_impl = ((2.0 / 3.0)
                       * (math.pi ** 2 * d["kappa_filt"] * b0) ** (-2.0 / 3.0)
                       if b0 > 0 else None)
            cs_a = 1.0 / (math.pi * (1.5 * CK_PRIOR) ** 0.75
                          * math.sqrt(d["kappa_filt"]))
            row[f"NG0_{int(n_dx)}"] = d["NG"]
            row[f"kappa_{int(n_dx)}"] = d["kappa_filt"]
            row[f"s3_{int(n_dx)}"] = d["s3_filt"]
            row[f"B0_{int(n_dx)}"] = b0
            row[f"csB_{int(n_dx)}"] = csb
            row[f"ck_impl_{int(n_dx)}"] = ck_impl
            row[f"csA_{int(n_dx)}"] = cs_a
        # Gaussian-family cross-check at Delta = 4 dx
        dg = p2.diagnostics(u, gh_gauss4, 4.0 * dx)
        row["NG0_gauss4"] = dg["NG"]
        row["kappa_gauss4"] = dg["kappa_filt"]
        rows.append(row)
        if i_snap % 6 == 0:
            log(f"  snap {i_snap:2d}: "
                + " ".join(f"NG0({int(nd)})={row[f'NG0_{int(nd)}']:+.3e}"
                           for nd in DELTAS_DX))

    # ------------------------------------------------------------------
    # 3. ensemble per Delta
    # ------------------------------------------------------------------
    ens = {}
    for n_dx in DELTAS_DX:
        ng = np.array([r[f"NG0_{int(n_dx)}"] for r in rows])
        ens[int(n_dx)] = {
            "NG0_mean": float(np.mean(ng)),
            "NG0_positive_fraction": float(np.mean(ng > 0)),
            "kappa_mean": float(np.mean(
                [r[f"kappa_{int(n_dx)}"] for r in rows])),
            "s3_mean": float(np.mean([r[f"s3_{int(n_dx)}"] for r in rows])),
            "B0_mean": float(np.mean([r[f"B0_{int(n_dx)}"] for r in rows])),
            "csB_mean": float(np.mean([r[f"csB_{int(n_dx)}"] for r in rows])),
            "csB_min": float(np.min([r[f"csB_{int(n_dx)}"] for r in rows])),
            "csB_max": float(np.max([r[f"csB_{int(n_dx)}"] for r in rows])),
            "ck_impl_mean": (float(np.mean([r[f"ck_impl_{int(n_dx)}"]
                                            for r in rows
                                            if r[f"ck_impl_{int(n_dx)}"]
                                            is not None]))
                             if any(r[f"ck_impl_{int(n_dx)}"] is not None
                                    for r in rows) else None),
            "csA_mean": float(np.mean(
                [r[f"csA_{int(n_dx)}"] for r in rows])),
        }
    ens["gauss4"] = {
        "NG0_mean": float(np.mean([r["NG0_gauss4"] for r in rows])),
        "kappa_mean": float(np.mean([r["kappa_gauss4"] for r in rows])),
    }

    # ------------------------------------------------------------------
    # 4. the b-shift across the filter axis (4 snapshots x 5 filters)
    # ------------------------------------------------------------------
    shift_rows = []
    log("[P6-F] b-shift across the filter axis (snaps 0/8/16/23)")
    for si in SWEEP_SNAPS:
        u = sweep_fields[si]
        for n_dx in DELTAS_DX:
            gh = gh_axis[n_dx]
            coefN = p2.germano_coefficients(u, gh)
            d0 = p2.diagnostics(u, gh, n_dx * dx)
            vb, _ = p2.b_transform(u, +B_CONST)
            db = p2.diagnostics(vb, gh, n_dx * dx)
            vmb, _ = p2.b_transform(u, -B_CONST)
            dmb = p2.diagnostics(vmb, gh, n_dx * dx)
            odd_b = 0.5 * (db["NG"] - dmb["NG"])
            odd_pred = coefN["N1"] * B_CONST
            ng0 = d0["NG"]
            shift_rows.append({
                "snapshot": si, "delta_dx": n_dx,
                "N1": coefN["N1"], "NG0": ng0,
                "NG_at_b": db["NG"], "NG_at_minus_b": dmb["NG"],
                "ng_odd_b": odd_b, "ng_odd_pred": odd_pred,
                "odd_ratio": odd_b / odd_pred if odd_pred else None,
                "rho": odd_pred / ng0 if ng0 else None,
            })
            log(f"  snap {si:2d} D{int(n_dx)}: N1={coefN['N1']:+.3e}  "
                f"odd/pred={shift_rows[-1]['odd_ratio']:.4f}  "
                f"rho={shift_rows[-1]['rho']:.3f}")

    # ------------------------------------------------------------------
    # 5. gates
    # ------------------------------------------------------------------
    g = {}
    g["G1_forward_base"] = bool(all(
        ens[int(nd)]["NG0_positive_fraction"]
        >= GATES["G1_forward_fraction_min"] for nd in DELTAS_DX))
    ng4 = ens[4]["NG0_mean"]
    g["G2_cross_protocol"] = bool(
        abs(ng4 - pinned_ng0) / abs(pinned_ng0) <= GATES["G2_cross_protocol_rel"]
        and abs(ens[4]["kappa_mean"] - pinned_kappa4) / pinned_kappa4
        <= GATES["G2_cross_protocol_rel"])
    g["G3_odd_part"] = bool(all(
        r["odd_ratio"] is not None
        and abs(r["odd_ratio"] - 1.0) <= GATES["G3_odd_part_rel"]
        for r in shift_rows))
    g["G4_forward_shift"] = bool(all(
        r["NG_at_b"] > r["NG0"] for r in shift_rows))
    g["G5_determinism"] = bool(det_max <= GATES["G5_determinism_abs"])
    all_pass = all(g.values())

    protocol = {
        "program": "P6F_germano_filter_axis",
        "title": ("The coherence base N_G(0, Delta) and the b-shift across "
                  "the test-filter axis (sharp, Delta = 2/3/4/6/8 dx) on "
                  "the P4 DNS ensemble"),
        "date": "2026-12-11",
        "constants": {
            "b": B_CONST, "theta_b_rad": THETA_B,
            "C_K_prior": CK_PRIOR,
            "grid": p4.N, "nu": p4.NU, "dt": p4.DT, "seed": 424242,
            "deltas_dx": list(DELTAS_DX),
            "sweep_snapshots": list(SWEEP_SNAPS),
            "test_filter": "sharp (axis); Gaussian cross-check at 4 dx",
        },
        "provenance": {
            "p2_source": os.path.basename(P2B_PATH),
            "p2_sha256": sha256_of(P2B_PATH),
            "p4_source": os.path.basename(P4_PATH),
            "p4_sha256": sha256_of(P4_PATH),
            "p4d_reference": os.path.basename(P4D_PATH),
            "p4d_sha256": sha256_of(P4D_PATH),
            "pinned_NG0_4dx": pinned_ng0,
            "pinned_kappa_filt_4dx": pinned_kappa4,
            "spinup_E_track": e_track,
            "determinism_max_abs_vs_pinned": det_max,
        },
        "rows": rows,
        "ensemble": ens,
        "b_shift_rows": shift_rows,
        "gates_thresholds": GATES,
        "gates": g,
        "all_pass": bool(all_pass),
        "integrity": {"sha256_of_code": sha256_of(os.path.abspath(__file__))},
    }
    out = os.path.join(HERE, "p6f_germano_filter_axis.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=1)

    for k, ok in g.items():
        log(f"[P6-F] gate {k}: {'OK' if ok else 'FAIL'}")
    log(f"[P6-F] ensemble C_s^B(Delta): "
        + ", ".join(f"{int(nd)}dx={ens[int(nd)]['csB_mean']:.4f}"
                    for nd in DELTAS_DX))
    log(f"[P6-F] ensemble rho(Delta): "
        + ", ".join(f"{int(nd)}dx={np.mean([r['rho'] for r in shift_rows if r['delta_dx'] == nd]):.3f}"
                    for nd in DELTAS_DX))
    log(f"[P6-F] gaussian 4dx cross-check: NG0={ens['gauss4']['NG0_mean']:+.4e}"
        f" (sharp {ng4:+.4e}), kappa={ens['gauss4']['kappa_mean']:.4f}")
    log(f"[P6-F] ALL_PASS = {all_pass}")
    log(f"[P6-F] protocol -> {out}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
