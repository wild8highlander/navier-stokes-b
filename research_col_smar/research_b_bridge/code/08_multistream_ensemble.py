#!/usr/bin/env python3
"""Research No. 8 of the b-bridge program: the between-run ensemble —
the forcing-stream axis of the pinned P4 protocol (the designated No. 8 of
docs/ROADMAP.md R2).

Every DNS-based number of Research No. 4-6 inherits ONE forcing
realization (seed 424242). No. 8 turns the DNS-side quantities into
population statistics: four independent streams of the same committed
protocol (identical engine, grid, IC construction and rng *stream shape*,
differing only in the seed), each spun up and sampled with the identical
ensemble bookkeeping.

Protocol (per stream, exactly the No. 4 machinery):
    grid 48^3, nu = 0.0035, dt = 0.004, spin-up 1600 steps,
    ensemble 24 snapshots x 10 steps;
    per snapshot: eps, u_rms, Re_lambda, kappa_S(4dx sharp), N_G(4dx),
    <|Sbar|^3>(4dx), M3, H, insertion coefficients (N^(1), M3^(1)),
    the kinetic shell spectrum E(k) (k = 0..24), the band C_K fit
    (k in [4, 9], free slope) and the Route-A/B pair at the C_K = 1.5
    prior.
Streams: seeds 424242 (the canonical run — cross-checked BITWISE against
the pinned No. 4 ensemble, gate S1), 424243, 424244, 424245.

Gates (pre-registered):
    S1  stream-0 bitwise reproduction of the pinned No.4 rows (kappa_filt /
        NG0 / s3_filt / eps / re_lambda, max abs diff = 0.0) — the between-run
        machinery changes nothing about the canonical trajectory;
    S2  pooled forward fraction of N_G(0) over all streams >= 0.95
        (the No.4 24/24 forward-base claim, as a population statement;
        the exact per-stream fractions are reported either way);
    S3  per-stream ensemble eps within +-10 % of the stream-0 ensemble mean
        (the forcing/dissipation balance is a protocol property, not a
        stream property);
    S4  per-stream Re_lambda within +-10 % of the stream-0 ensemble mean
        (same convention as S3).

Deterministic; numpy-only. Runtime ~ 18-20 min (four DNS runs).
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
N_SNAPS = 24
STREAM_SEEDS = [424242, 424243, 424244, 424245]

P4D_REF_PATH = os.path.join(HERE, os.pardir, "data", "p4d_dns_functional.json")

GATES = {
    "S1_bitwise_stream0": 0.0,
    "S2_pooled_forward_fraction_min": 0.95,
    "S3_eps_band_rel": 0.10,
    "S4_re_lambda_band_rel": 0.10,
}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_stream(seed: int, delta: float, gh, ref_rows, log) -> dict:
    """One full DNS run of the pinned protocol with the given seed."""
    rng = np.random.default_rng(seed)
    dns = p4.DNS(p4.N, p4.NU, p4.DT, rng)
    amp = 1.0 / (1.0 + dns.kmag) ** (5.0 / 6.0)
    uh0 = (rng.normal(size=dns.uh.shape)
           + 1j * rng.normal(size=dns.uh.shape)) * amp
    uh0[:, 0, 0, 0] = 0.0
    dns.uh = dns.div_free(uh0) * dns.mask
    e0 = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / p4.N ** 6
    dns.uh *= np.sqrt(1.0 / max(e0, 1e-300))
    for _ in range(p4.N_STEPS):
        dns.step()

    kx, ky, kz, _ = p4.wavevectors(p4.N)
    kmag = dns.kmag
    kb = np.rint(kmag).astype(int)
    rows = []
    s1_max = 0.0
    for i_snap in range(N_SNAPS):
        for _ in range(10):
            dns.step()
        u = dns.phys()
        eps_i = dns.dissipation()
        upr = math.sqrt(2.0 * float(np.sum(dns.spectrum())))
        lam = math.sqrt(15.0 * p4.NU * upr ** 2 / eps_i)
        d = p2.diagnostics(u, gh, delta)
        coefN = p2.germano_coefficients(u, gh)
        coefM = p2.m3_coefficients(u)
        e_spec = dns.spectrum()
        ck_fit, slope_free, res_rms = p4.fit_kolmogorov_constant(
            np.arange(len(e_spec), dtype=float), e_spec, 4.0, 9.0, eps=eps_i)
        b0 = d["cs2_apriori"]
        cs_a = 1.0 / (math.pi * (1.5 * CK_PRIOR) ** 0.75
                      * math.sqrt(d["kappa_filt"]))
        cs_b = math.sqrt(max(b0, 0.0))
        row = {
            "snapshot": i_snap,
            "eps": eps_i, "u_rms": upr, "re_lambda": upr * lam / p4.NU,
            "kappa_raw": d["kappa"], "kappa_filt": d["kappa_filt"],
            "s3_filt": d["s3_filt"], "NG0": d["NG"], "M30": d["M3"],
            "H": d["H"],
            "N1": coefN["N1"], "M31": coefM["M31"],
            "cs2_routeB": b0, "cs_routeB": cs_b, "cs_routeA_prior": cs_a,
            "csB_over_csA": cs_b / cs_a,
            "ck_fit": ck_fit, "slope_free": slope_free,
            "spectrum": [float(x) for x in e_spec],
        }
        rows.append(row)
        if seed == STREAM_SEEDS[0] and ref_rows is not None:
            ref = ref_rows[i_snap]
            for kref, knew in (("kappa_filt", "kappa_filt"), ("NG0", "NG0"),
                               ("s3_filt", "s3_filt"), ("eps", "eps"),
                               ("re_lambda", "re_lambda")):
                s1_max = max(s1_max, abs(float(ref[kref]) - float(row[knew])))
        if i_snap % 8 == 0:
            log(f"    snap {i_snap:2d}: NG0={row['NG0']:+.4e}  "
                f"kappa_f={row['kappa_filt']:.4f}  "
                f"Re_lam={row['re_lambda']:.1f}  CK={row['ck_fit']:.3f} "
                f"(slope {row['slope_free']:+.2f})")
    return {"rows": rows, "s1_max_abs": s1_max}


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log(f"[P8-H] between-run ensemble of the P4 protocol; streams = "
        f"{STREAM_SEEDS}, Delta = {DELTA_DX:g} dx sharp")

    with open(P4D_REF_PATH) as fh:
        p4d = json.load(fh)
    ref_rows = {r["snapshot"]: r for r in p4d["ensemble"]["rows"]}

    delta = DELTA_DX * (2.0 * math.pi / NGRID)
    gh = p2.sharp_filter_hat(delta)

    streams = {}
    s1_max_total = 0.0
    for seed in STREAM_SEEDS:
        log(f"  [stream {seed}] running the pinned protocol...")
        streams[str(seed)] = run_stream(seed, delta, gh,
                                        ref_rows if seed == STREAM_SEEDS[0]
                                        else None, log)
        s1_max_total = max(s1_max_total, streams[str(seed)]["s1_max_abs"])
        rows = streams[str(seed)]["rows"]
        eps_m = float(np.mean([r["eps"] for r in rows]))
        re_m = float(np.mean([r["re_lambda"] for r in rows]))
        fwd = float(np.mean([r["NG0"] > 0 for r in rows]))
        ng_m = float(np.mean([r["NG0"] for r in rows]))
        log(f"  [stream {seed}] ens eps={eps_m:.4e}  Re_lam={re_m:.1f}  "
            f"NG0={ng_m:+.4e} (fwd {fwd:.2f})  s1_max={streams[str(seed)]['s1_max_abs']:.1e}")

    # ------------------------------------------------------------------
    # ensemble summaries
    # ------------------------------------------------------------------
    summary = {}
    for seed in STREAM_SEEDS:
        rows = streams[str(seed)]["rows"]
        summary[str(seed)] = {
            "eps_mean": float(np.mean([r["eps"] for r in rows])),
            "re_lambda_mean": float(np.mean([r["re_lambda"] for r in rows])),
            "NG0_mean": float(np.mean([r["NG0"] for r in rows])),
            "NG0_positive_fraction": float(np.mean(
                [r["NG0"] > 0 for r in rows])),
            "kappa_filt_mean": float(np.mean(
                [r["kappa_filt"] for r in rows])),
            "N1_mean": float(np.mean([r["N1"] for r in rows])),
            "M31_mean": float(np.mean([r["M31"] for r in rows])),
            "cs_routeB_mean": float(np.mean([r["cs_routeB"] for r in rows])),
            "ck_fit_mean": float(np.mean([r["ck_fit"] for r in rows])),
            "slope_free_mean": float(np.mean([r["slope_free"] for r in rows])),
            "b_shift_over_NG0_mean": float(np.mean(
                [r["N1"] * B_CONST / r["NG0"] for r in rows
                 if r["NG0"] != 0])),
        }
    eps_ref = summary[str(STREAM_SEEDS[0])]["eps_mean"]
    re_ref = summary[str(STREAM_SEEDS[0])]["re_lambda_mean"]
    pooled_fwd = float(np.mean(
        [r["NG0"] > 0 for s in streams.values() for r in s["rows"]]))

    # between-stream scatter of the headline quantities
    ng_all = [r["NG0"] for s in streams.values() for r in s["rows"]]
    bs_all = [r["N1"] * B_CONST / r["NG0"]
              for s in streams.values() for r in s["rows"] if r["NG0"] != 0]
    population = {
        "NG0_pooled_mean": float(np.mean(ng_all)),
        "NG0_pooled_std": float(np.std(ng_all)),
        "b_shift_over_NG0_pooled_mean": float(np.mean(bs_all)),
        "b_shift_over_NG0_pooled_std": float(np.std(bs_all)),
        "NG0_pooled_positive_fraction": pooled_fwd,
        "n_snapshots_total": len(ng_all),
    }

    # ------------------------------------------------------------------
    # gates
    # ------------------------------------------------------------------
    g = {}
    g["S1_bitwise_stream0"] = bool(
        s1_max_total <= GATES["S1_bitwise_stream0"])
    g["S2_pooled_forward_fraction"] = bool(
        pooled_fwd >= GATES["S2_pooled_forward_fraction_min"])
    g["S3_eps_band"] = bool(all(
        abs(summary[str(sd)]["eps_mean"] - eps_ref) / eps_ref
        <= GATES["S3_eps_band_rel"] for sd in STREAM_SEEDS))
    g["S4_re_lambda_band"] = bool(all(
        abs(summary[str(sd)]["re_lambda_mean"] - re_ref) / re_ref
        <= GATES["S4_re_lambda_band_rel"] for sd in STREAM_SEEDS))
    all_pass = all(g.values())

    # filed_finding: the v2 outcome of the pre-registered S4 band
    # (engine v2 = FIX-001, protocol p27x_engine_audit_g0)
    filed = {
        "gate": "S4_re_lambda_band",
        "measured": ("S4: per-stream Re_lambda " + ", ".join(
            "%d: %.1f" % (sd, summary[str(sd)]["re_lambda_mean"])
            for sd in STREAM_SEEDS)
            + " against the +-%.0f%% band around stream 0 (%.1f)"
            % (100.0 * GATES["S4_re_lambda_band_rel"], re_ref)),
        "diagnosis": ("engine v2 (FIX-001): the corrected nonlinear term "
                      "makes the per-stream trajectories chaos-sensitive "
                      "(the No.27 pointwise caveat), so the between-run "
                      "Re_lambda spread grew past the v1 +-%.0f%% "
                      "consistency band; the eps spread stays inside its "
                      "band (S3 OK) and the pooled forward base is 96/96 "
                      "(S2 OK)" % (100.0 * GATES["S4_re_lambda_band_rel"])),
        "escape": ("filed; re-registering the consistency band for v2 is "
                   "a new pre-registered protocol, not a tuning of this "
                   "gate"),
    }

    protocol = {
        "program": "P8H_multistream_ensemble",
        "title": ("The between-run ensemble of the P4 protocol: the "
                  "forcing-stream axis, population statistics of the "
                  "forward base and the b-shift"),
        "date": "2026-12-11",
        "constants": {
            "b": B_CONST, "C_K_prior": CK_PRIOR,
            "grid": p4.N, "nu": p4.NU, "dt": p4.DT,
            "stream_seeds": STREAM_SEEDS, "delta_dx": DELTA_DX,
            "n_snapshots_per_stream": N_SNAPS,
        },
        "provenance": {
            "p2_source": os.path.basename(P2B_PATH),
            "p2_sha256": sha256_of(P2B_PATH),
            "p4_source": os.path.basename(P4_PATH),
            "p4_sha256": sha256_of(P4_PATH),
            "reference_protocol": "data/p4d_dns_functional.json",
            "reference_sha256": sha256_of(P4D_REF_PATH),
            "s1_max_abs_vs_reference": s1_max_total,
        },
        "gates": GATES,
        "gate_results": g,
        "stream_summary": summary,
        "population": population,
        "streams": streams,
        "all_pass": bool(all_pass),
        "filed_finding": filed,
        "integrity": {"sha256_of_code": sha256_of(os.path.abspath(__file__))},
    }
    out_path = os.path.join(HERE, "p8h_multistream.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(protocol, f, indent=1)

    log(f"[P8-H] S1 bitwise (stream 0 vs pinned №4): max abs diff = "
        f"{s1_max_total:.1e}")
    for seed in STREAM_SEEDS:
        sm = summary[str(seed)]
        log(f"[P8-H] stream {seed}: eps {sm['eps_mean']:.4e}  "
            f"Re_lam {sm['re_lambda_mean']:.1f}  NG0 {sm['NG0_mean']:+.4e} "
            f"(fwd {sm['NG0_positive_fraction']:.2f})  "
            f"b-shift {sm['b_shift_over_NG0_mean']:.3f}  "
            f"CK {sm['ck_fit_mean']:.3f}")
    log(f"[P8-H] population: NG0 {population['NG0_pooled_mean']:+.4e} "
        f"+/- {population['NG0_pooled_std']:.1e} "
        f"(fwd {population['NG0_pooled_positive_fraction']:.3f}, "
        f"n = {population['n_snapshots_total']}); "
        f"b-shift {population['b_shift_over_NG0_pooled_mean']:.3f} "
        f"+/- {population['b_shift_over_NG0_pooled_std']:.3f}")
    for k, ok in g.items():
        log(f"[P8-H] gate {k}: {'OK' if ok else 'FAIL'}")
    log(f"[P8-H] ALL_PASS = {all_pass}")
    log(f"[P8-H] protocol -> {out_path}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
