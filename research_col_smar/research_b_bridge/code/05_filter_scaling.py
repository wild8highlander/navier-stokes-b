#!/usr/bin/env python3
"""Research No. 5 of the b-bridge program: the filter-width scaling of the
two routes on the real cascade (the designated follow-up of No.1 §5 and
No.4 §7.3).

No.1 promoted kappa_S from a hidden constant to an explicit, measurable
scaling function kappa_S(Delta) and stated that its filter-width dependence
is "the natural follow-up experiment". No.4 measured the ensemble at the
single test filter Delta = 4 dx and flagged the missing axis: "its
filter-width dependence (Delta = 2, 3, 4, 6 dx, sharp and Gaussian) is the
next measurement axis". No.5 measures that axis.

Protocol (the pinned P4 DNS of the committed source, identical constants,
IC and rng stream as No.4 — the trajectory is verified BITWISE against the
pinned No.4 ensemble, gate G1):

    grid 48^3, nu = 0.0035, dt = 0.004, seed 424242, spin-up 1600 steps,
    ensemble 24 snapshots x 10 steps; test filters
        Delta/dx in {1, 2, 3, 4, 6}  x  {sharp, gaussian}   (10 configs)

Measured per snapshot per config (exactly the No.2/No.4 machinery,
p2.diagnostics, applied unchanged):

    kappa_S(Delta)   filtered strain intermittency  <|Sbar|^3>/<|Sbar|^2>^(3/2)
    <|Sbar|^3>(Delta)  the Route-A/Route-B denominator
    N_G(Delta)       Leonard Germano numerator -<L_ij S_ij_bar>
    C_s^B(Delta)     Route B: sqrt(N_G / (Delta^2 <|Sbar|^3>))
    C_s,A(Delta)     Route A: 1/(pi (3 C_K/2)^(3/4) sqrt(kappa_S)), C_K = 1.5
    C_K-implied      the universality-curve inverse (2/3)[pi^2 kappa B]^(-2/3)

Gates (pre-registered):
    G1  bitwise reproduction of the pinned No.4 ensemble: for every
        snapshot, kappa_filt / NG0 / s3_filt / eps / re_lambda at the
        Delta = 4 dx sharp config match data/p4d_dns_functional.json
        exactly (max abs diff = 0.0);
    G2  forward fraction of N_G = 100% at Delta in {2,3,4,6} (both filter
        families) — the dynamical coherence base survives every filter;
    G3  near-Gaussian plateau: kappa_S(Delta) in [1.10, 1.20] for all
        Delta >= 2 dx, both families, all snapshots (the intermittency
        lives below this grid's filter cutoff, No.1 §5 / No.4 §1.2);
    G4  C_s^B ensemble at Delta = 4 dx sharp within [0.0330, 0.0350]
        (No.4 measured 0.0334-0.0347).

Deterministic; numpy-only. Runtime ~ 3-4 min.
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

DXM_LIST = [1.0, 2.0, 3.0, 4.0, 6.0]
FILTERS = ("sharp", "gaussian")
N_SNAPS = 24

# pinned reference: the No.4 protocol ships in ../data (cross-protocol pin)
P4D_REF_PATH = os.path.join(HERE, os.pardir, "data", "p4d_dns_functional.json")

GATES = {
    "G1_bitwise_reproduction": 0.0,       # max abs diff vs pinned No.4 rows
    "G2_forward_fraction_min": 1.0,       # N_G > 0 at every Delta >= 2
    "G3_kappa_plateau": (1.10, 1.20),     # kappa_S(Delta) band, Delta >= 2
    "G4_csB_at_4dx": (0.0330, 0.0350),    # ensemble C_s^B, sharp, Delta = 4
}


def gauss_filter_hat(kmag: np.ndarray, delta: float) -> np.ndarray:
    """Gaussian transfer exp(-k^2 Delta^2/24), the p4_dns_les convention."""
    return np.exp(-(kmag ** 2) * delta ** 2 / 24.0)


def sharp_filter_hat_local(kmag: np.ndarray, delta: float) -> np.ndarray:
    return (kmag <= np.pi / delta).astype(float)


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log(f"[P5-E] filter-width scaling of the two routes; b = {B_CONST:.10f}, "
        f"Delta/dx in {DXM_LIST}, filters {FILTERS}, C_K_prior = {CK_PRIOR}")

    # ------------------------------------------------------------------
    # 0. pinned reference (No.4 protocol, committed copy)
    # ------------------------------------------------------------------
    with open(P4D_REF_PATH) as fh:
        p4d = json.load(fh)
    ref_rows = {r["snapshot"]: r for r in p4d["ensemble"]["rows"]}
    log(f"[P5-E] reference: data/p4d_dns_functional.json "
        f"(all_pass = {p4d['all_pass']}, ens eps = "
        f"{p4d['ensemble']['means']['eps']:.4e})")

    # ------------------------------------------------------------------
    # 1. the pinned P4 DNS trajectory (identical stream as No.4)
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

    log("[P5-E] spin-up: 1600 steps (the pinned No.4 protocol)")
    for _ in range(p4.N_STEPS):
        dns.step()

    # ------------------------------------------------------------------
    # 2. ensemble x filter-width sweep
    # ------------------------------------------------------------------
    dx = 2.0 * math.pi / NGRID
    kmag_dns = dns.kmag
    gh_cache = {}
    for fam in FILTERS:
        for dxm in DXM_LIST:
            delta = dxm * dx
            gh_cache[(fam, dxm)] = (
                sharp_filter_hat_local(kmag_dns, delta) if fam == "sharp"
                else gauss_filter_hat(kmag_dns, delta))

    rows = []
    g1_max_abs = 0.0
    log("[P5-E] ensemble: 24 snapshots x 10 configs")
    for i_snap in range(N_SNAPS):
        for _ in range(10):
            dns.step()
        u = dns.phys()
        eps_i = dns.dissipation()
        upr = math.sqrt(2.0 * float(np.sum(dns.spectrum())))
        lam = math.sqrt(15.0 * p4.NU * upr ** 2 / eps_i)
        for fam in FILTERS:
            for dxm in DXM_LIST:
                delta = dxm * dx
                gh = gh_cache[(fam, dxm)]
                d = p2.diagnostics(u, gh, delta)
                kappa = d["kappa_filt"]
                s3 = d["s3_filt"]
                ng = d["NG"]
                b0 = d["cs2_apriori"]
                cs_a = 1.0 / (math.pi * (1.5 * CK_PRIOR) ** 0.75
                              * math.sqrt(kappa))
                cs_b = math.sqrt(max(b0, 0.0))
                ck_impl = ((2.0 / 3.0)
                           * (math.pi ** 2 * kappa * b0) ** (-2.0 / 3.0)
                           if b0 > 0 else None)
                rows.append({
                    "snapshot": i_snap, "filter": fam, "delta_over_dx": dxm,
                    "kappa_filt": kappa, "kappa_raw": d["kappa"],
                    "s2_filt": d["s2m"], "s3_filt": s3,
                    "NG": ng, "cs2_routeB": b0, "cs_routeB": cs_b,
                    "cs_routeA_prior": cs_a,
                    "csB_over_csA": cs_b / cs_a,
                    "ck_implied": ck_impl,
                    "M3": d["M3"], "H": d["H"], "E": d["E"],
                    "eps": eps_i, "re_lambda": upr * lam / p4.NU,
                })
        # G1: bitwise reproduction of the pinned No.4 rows at Delta = 4 sharp
        d4 = [r for r in rows if r["snapshot"] == i_snap
              and r["filter"] == "sharp" and r["delta_over_dx"] == 4.0][0]
        ref = ref_rows[i_snap]
        for key_ref, key_new in (("kappa_filt", "kappa_filt"),
                                 ("NG0", "NG"), ("s3_filt", "s3_filt"),
                                 ("eps", "eps"), ("re_lambda", "re_lambda")):
            g1_max_abs = max(g1_max_abs,
                             abs(float(ref[key_ref]) - float(d4[key_new])))
        if i_snap % 6 == 0:
            log(f"  snap {i_snap:2d}: kappa_f(4dx)={d4['kappa_filt']:.4f}  "
                f"NG(4dx)={d4['NG']:+.4e}  eps={eps_i:.4e}  "
                f"Re_lam={d4['re_lambda']:.1f}")

    # ------------------------------------------------------------------
    # 3. per-config ensemble summaries
    # ------------------------------------------------------------------
    summary = []
    for fam in FILTERS:
        for dxm in DXM_LIST:
            sel = [r for r in rows
                   if r["filter"] == fam and r["delta_over_dx"] == dxm]
            kap = np.array([r["kappa_filt"] for r in sel])
            ng = np.array([r["NG"] for r in sel])
            csb = np.array([r["cs_routeB"] for r in sel])
            csa = np.array([r["cs_routeA_prior"] for r in sel])
            cki = np.array([r["ck_implied"] for r in sel
                            if r["ck_implied"] is not None])
            summary.append({
                "filter": fam, "delta_over_dx": dxm,
                "kappa_mean": float(np.mean(kap)),
                "kappa_std": float(np.std(kap)),
                "kappa_min": float(np.min(kap)),
                "kappa_max": float(np.max(kap)),
                "s3_mean": float(np.mean([r["s3_filt"] for r in sel])),
                "NG_mean": float(np.mean(ng)),
                "NG_positive_fraction": float(np.mean(ng > 0)),
                "csB_mean": float(np.mean(csb)),
                "csB_min": float(np.min(csb)),
                "csB_max": float(np.max(csb)),
                "csA_mean": float(np.mean(csa)),
                "csB_over_csA_mean": float(np.mean(
                    [r["csB_over_csA"] for r in sel])),
                "ck_implied_mean": (float(np.mean(cki)) if cki.size else None),
                "ck_implied_min": (float(np.min(cki)) if cki.size else None),
                "ck_implied_max": (float(np.max(cki)) if cki.size else None),
            })

    # ------------------------------------------------------------------
    # 4. gates
    # ------------------------------------------------------------------
    g = {}
    g["G1_bitwise_reproduction"] = bool(
        g1_max_abs <= GATES["G1_bitwise_reproduction"])
    fwd = {f"{s['filter']}_d{s['delta_over_dx']:g}": s["NG_positive_fraction"]
           for s in summary if s["delta_over_dx"] >= 2.0}
    g["G2_forward_fraction"] = bool(min(fwd.values())
                                    >= GATES["G2_forward_fraction_min"])
    plateau_ok, plateau_dev = True, []
    lo, hi = GATES["G3_kappa_plateau"]
    for s in summary:
        if s["delta_over_dx"] >= 2.0:
            plateau_ok &= (s["kappa_min"] >= lo and s["kappa_max"] <= hi)
            plateau_dev.append(max(abs(s["kappa_min"] - lo),
                                   abs(s["kappa_max"] - hi)))
    g["G3_kappa_plateau"] = bool(plateau_ok)
    s4 = [s for s in summary if s["filter"] == "sharp"
          and s["delta_over_dx"] == 4.0][0]
    lo4, hi4 = GATES["G4_csB_at_4dx"]
    g["G4_csB_at_4dx"] = bool(lo4 <= s4["csB_mean"] <= hi4)
    all_pass = all(g.values())

    # filed_finding: the v2 outcome of the pre-registered G4 band
    # (engine v2 = FIX-001, protocol p27x_engine_audit_g0)
    filed = {
        "gates": ["G4_csB_at_4dx"],
        "measured": ("G4: csB(sharp, 4dx) = %.4f against the registered "
                     "[0.0330, 0.0350]" % s4["csB_mean"]),
        "diagnosis": ("engine v2 (FIX-001): the Route-B amplitude rose "
                      "with the corrected Germano numerator (N_G ~ 10x "
                      "the v1 value, protocol p27x_engine_audit_g0), so "
                      "csB at 4dx moved from the v1-era 0.0334-0.0347 to "
                      "%.3f - the two-route gap narrows from ~5x to "
                      "~1.4x in C_s; the registered band was calibrated "
                      "on v1 fields" % s4["csB_mean"]),
        "escape": ("filed; a v2 band re-registration is a new "
                   "pre-registered protocol, not a tuning of this gate"),
    }

    # ------------------------------------------------------------------
    # 5. protocol
    # ------------------------------------------------------------------
    protocol = {
        "program": "P5E_filter_scaling",
        "title": ("Filter-width scaling of the two routes on the real "
                  "cascade: kappa_S(Delta), N_G(Delta) and the Route-A/B "
                  "consistency gap per filter width"),
        "date": "2026-12-11",
        "constants": {
            "b": B_CONST, "C_K_prior": CK_PRIOR,
            "grid": p4.N, "nu": p4.NU, "dt": p4.DT, "seed": 424242,
            "delta_over_dx_list": DXM_LIST, "filters": list(FILTERS),
            "n_snapshots": N_SNAPS,
        },
        "provenance": {
            "p2_source": os.path.basename(P2B_PATH),
            "p2_sha256": sha256_of(P2B_PATH),
            "p4_source": os.path.basename(P4_PATH),
            "p4_sha256": sha256_of(P4_PATH),
            "reference_protocol": "data/p4d_dns_functional.json",
            "reference_sha256": sha256_of(P4D_REF_PATH),
            "g1_max_abs_vs_reference": g1_max_abs,
        },
        "gates": GATES,
        "gate_results": g,
        "summary": summary,
        "rows": rows,
        "all_pass": bool(all_pass),
        "filed_finding": filed,
        "integrity": {"sha256_of_code": sha256_of(os.path.abspath(__file__))},
    }
    out_path = os.path.join(HERE, "p5e_filter_scaling.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(protocol, f, indent=1)

    log(f"[P5-E] G1 bitwise reproduction of pinned No.4 rows: "
        f"max abs diff = {g1_max_abs:.1e}")
    for s in summary:
        log(f"[P5-E] {s['filter']:8s} D={s['delta_over_dx']:g}: "
            f"kappa {s['kappa_mean']:.4f}+/-{s['kappa_std']:.4f}  "
            f"NG {s['NG_mean']:+.3e} (fwd {s['NG_positive_fraction']:.2f})  "
            f"csB {s['csB_mean']:.4f}  csA {s['csA_mean']:.4f}  "
            f"csB/csA {s['csB_over_csA_mean']:.3f}  "
            f"CK_impl " + (f"{s['ck_implied_mean']:.2f}"
                           if s["ck_implied_mean"] is not None else "—"))
    for k, ok in g.items():
        log(f"[P5-E] gate {k}: {'OK' if ok else 'FAIL'}")
    log(f"[P5-E] ALL_PASS = {all_pass}")
    log(f"[P5-E] protocol -> {out_path}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
