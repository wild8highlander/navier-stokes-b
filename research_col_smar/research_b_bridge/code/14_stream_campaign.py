#!/usr/bin/env python3
"""Research No. 14 of the b-bridge program: the forcing-stream campaign -
closing and narrowing the N_G(0) interval at k = 16 (S11-S16).

No. 12 closed the magnitude interval at k = 10 (hierarchical t(9):
[+0.80e-4, +2.93e-4]) and filed the X2 finding: one draw in ten is a full
backscatter state. The review's next axis (ROADMAP R5, extended): MORE
INDEPENDENT FORCING DRAWS. No. 14 runs six fresh streams of the pinned
protocol (S11-S16, seeds 424252-424257; the No.8 engine, constants and
diagnostics applied unchanged), pools S1-S16 (k = 16, 384 snapshots) and
re-derives the intervals with the No.10 machinery imported unchanged.

The machinery is the No.12 pattern applied at k = 16:
    two_stage_conservative   the pinned No.10 estimator (reported);
    two_stage_hierarchical   SE = sqrt(Var(stream mean)/k) - the closure
                             criterion (gate Y3) at df = k - 1 = 15;
    cluster / naive_iid      the No.10 bootstraps at k = 16.

Pre-registered projection (first_design_record, from the pinned k = 10
protocol only): the hierarchical SE at k = 10 was 4.71e-5, so IF the
between-stream variance stays at the k = 10 level, the SE at k = 16 is
4.71e-5 x sqrt(10/16) = 3.72e-5 and the half-width t(15) x SE ~ 7.9e-5 -
closure holds for any pooled mean above 7.9e-5 (the pinned point is
1.86e-4). The alternative scenario (one more S5-like backscatter draw
among the six new streams) is pre-registered as well: the between-stream
variance grows and the interval must WIDEN - both outcomes are decided by
the measurement, neither is tuned.

Gates:
    Y0  checkpoint round-trip is bitwise (the resumability machinery);
    Y0t the t-quantile implementation vs the pinned t(0.975; 1,2,3);
    Y1  pool reproduction: the pinned S1-S10 rows pooled through the same
        machinery reproduce the No.12 point estimates (<= 1e-12);
    Y2  every new stream forwards on >= 95 % of its snapshots (the X2
        convention; a backscatter draw among S11-S16 is a FILED finding,
        not a hidden failure);
    Y3  interval closure: the hierarchical two-stage t(15) interval on
        N_G(0) excludes zero;
    Y4  bootstrap determinism/robustness: the alt-seed CI width differs
        by <= 5 %;
    Y5  LOO stability: dropping any single stream keeps the pooled
        b-shift ratio positive (filed if the state mixture breaks it).

Resumable: `--budget SECONDS` checkpoints each stream (field + PCG64 rng
+ rows) into ../cache/ and exits 42; re-invoking continues bitwise.
Deterministic; numpy-only. Runtime ~30 min (six DNS streams of 1840 steps).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, os.pardir, "data")
CACHE = os.path.join(HERE, os.pardir, "cache")

P12L_PATH = os.path.join(DATA, "p12l_stream_extension.json")

NEW_SEEDS = [424252, 424253, 424254, 424255, 424256, 424257]   # S11-S16
K_TOTAL = 16

T975 = {1: 12.706204736432095, 2: 4.302652729911275, 3: 3.182446305284263}

GATES = {
    "Y0_checkpoint_roundtrip": 0.0,
    "Y0t_t_quantile_implementation": True,
    "Y1_pool_reproduction": 1e-12,
    "Y2_new_stream_forward": 0.95,
    "Y3_interval_closure": True,
    "Y4_bootstrap_seed_robust": 0.05,
    "Y5_loo_stability": True,
}

CKPT_FMT = os.path.join(CACHE, "p14n_stream_%d.npz")
ROWS_FMT = os.path.join(CACHE, "p14n_rows_%d.json")
CKPT_PROBE = os.path.join(CACHE, "p14n_probe.npz")


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, os.path.join(HERE, filename)


p2, P2B_PATH = _load("p2b", "02_b_response_experiment.py")
p4, P4_PATH = _load("p4mod", "p4_dns_les.py")
m8, M8_PATH = _load("m08", "08_multistream_ensemble.py")
m10, M10_PATH = _load("m10", "10_error_budget.py")
m12, M12_PATH = _load("m12", "12_stream_extension.py")

B_CONST = p2.B_CONST
CK_PRIOR = m8.CK_PRIOR
NU = p4.NU
N = p4.N
DELTA_DX = m8.DELTA_DX
DELTA = DELTA_DX * (2.0 * math.pi / N)
GH = p2.sharp_filter_hat(DELTA)
SPINUP = 1600
N_SNAPS = 24
STEP_GAP = 10


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _rng_pack(rng: np.random.Generator) -> str:
    st = rng.bit_generator.state
    return json.dumps({
        "state_hi": int(st["state"]["state"] >> 64),
        "state_lo": int(st["state"]["state"] & ((1 << 64) - 1)),
        "inc_hi": int(st["state"]["inc"] >> 64),
        "inc_lo": int(st["state"]["inc"] & ((1 << 64) - 1)),
        "has_uint32": int(st["has_uint32"]),
        "uinteger": int(st["uinteger"]),
    })


def _rng_unpack(s: str) -> dict:
    d = json.loads(s)
    return {
        "bit_generator": "PCG64",
        "state": {
            "state": (int(d["state_hi"]) << 64) | int(d["state_lo"]),
            "inc": (int(d["inc_hi"]) << 64) | int(d["inc_lo"]),
        },
        "has_uint32": int(d["has_uint32"]),
        "uinteger": int(d["uinteger"]),
    }


def init_dns(seed: int):
    rng = np.random.default_rng(seed)
    dns = p4.DNS(N, NU, p4.DT, rng)
    amp = 1.0 / (1.0 + dns.kmag) ** (5.0 / 6.0)
    uh0 = (rng.normal(size=dns.uh.shape)
           + 1j * rng.normal(size=dns.uh.shape)) * amp
    uh0[:, 0, 0, 0] = 0.0
    dns.uh = dns.div_free(uh0) * dns.mask
    e0 = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / N ** 6
    dns.uh *= np.sqrt(1.0 / max(e0, 1e-300))
    return dns, rng


def save_ckpt(seed: int, dns, rng, steps_done: int) -> None:
    os.makedirs(CACHE, exist_ok=True)
    tmp = CKPT_FMT % seed + ".tmp.npz"
    np.savez_compressed(tmp, uh=dns.uh, steps_done=steps_done,
                        rng=np.array([_rng_pack(rng)]))
    os.replace(tmp, CKPT_FMT % seed)


def load_ckpt(seed: int):
    z = np.load(CKPT_FMT % seed, allow_pickle=False)
    dns, rng = init_dns(seed)
    rng.bit_generator.state = _rng_unpack(str(z["rng"][0]))
    dns.uh = z["uh"]
    return dns, rng, int(z["steps_done"])


def y0_roundtrip(log) -> float:
    dns, rng = init_dns(999002)
    for _ in range(30):
        dns.step()
    np.savez_compressed(CKPT_PROBE, uh=dns.uh, steps_done=30,
                        rng=np.array([_rng_pack(rng)]))
    for _ in range(30):
        dns.step()
    ref = dns.uh.copy()
    z = np.load(CKPT_PROBE, allow_pickle=False)
    dns2, rng2 = init_dns(999002)
    rng2.bit_generator.state = _rng_unpack(str(z["rng"][0]))
    dns2.uh = z["uh"]
    for _ in range(30):
        dns2.step()
    dev = float(np.max(np.abs(dns2.uh - ref)))
    os.remove(CKPT_PROBE)
    log("[P14-N] Y0 checkpoint roundtrip: max abs dev = %.3e" % dev)
    return dev


def standard_row(dns, u, e_spec, i_snap) -> dict:
    """The exact No.8 run_stream row block (bitwise-identical formulas)."""
    eps_i = dns.dissipation()
    upr = math.sqrt(2.0 * float(np.sum(e_spec)))
    lam = math.sqrt(15.0 * NU * upr ** 2 / eps_i)
    d = p2.diagnostics(u, GH, DELTA)
    coefN = p2.germano_coefficients(u, GH)
    coefM = p2.m3_coefficients(u)
    ck_fit, slope_free, res_rms = p4.fit_kolmogorov_constant(
        np.arange(len(e_spec), dtype=float), e_spec, 4.0, 9.0, eps=eps_i)
    b0 = d["cs2_apriori"]
    cs_a = 1.0 / (math.pi * (1.5 * CK_PRIOR) ** 0.75
                  * math.sqrt(d["kappa_filt"]))
    cs_b = math.sqrt(max(b0, 0.0))
    return {
        "snapshot": i_snap,
        "eps": eps_i, "u_rms": upr, "re_lambda": upr * lam / NU,
        "kappa_raw": d["kappa"], "kappa_filt": d["kappa_filt"],
        "s3_filt": d["s3_filt"], "NG0": d["NG"], "M30": d["M3"],
        "H": d["H"], "N1": coefN["N1"], "M31": coefM["M31"],
        "cs2_routeB": b0, "cs_routeB": cs_b, "cs_routeA_prior": cs_a,
        "csB_over_csA": cs_b / cs_a,
        "ck_fit": ck_fit, "slope_free": slope_free,
        "spectrum": [float(x) for x in e_spec],
    }


def run_stream(seed: int, log, deadline) -> int:
    rows = []
    if os.path.exists(ROWS_FMT % seed):
        with open(ROWS_FMT % seed) as fh:
            rows = json.load(fh)
    if os.path.exists(CKPT_FMT % seed):
        dns, rng, steps_done = load_ckpt(seed)
        log("[P14-N] stream %d resumed at step %d (%d rows)"
            % (seed, steps_done, len(rows)))
    else:
        dns, rng = init_dns(seed)
        steps_done = 0
        log("[P14-N] stream %d: fresh start" % seed)

    def oob() -> bool:
        return deadline is not None and time.time() > deadline

    def save():
        save_ckpt(seed, dns, rng, steps_done)
        with open(ROWS_FMT % seed, "w") as fh:
            json.dump(rows, fh)

    while steps_done < SPINUP:
        t0 = time.time()
        for _ in range(40):
            dns.step()
            steps_done += 1
        log("[P14-N]   stream %d step %5d (%.0f ms/step)"
            % (seed, steps_done, 1000 * (time.time() - t0) / 40))
        save()
        if oob():
            log("[P14-N] BUDGET_EXHAUSTED seed=%d step=%d"
                % (seed, steps_done))
            return 42
    for i in range(len(rows), N_SNAPS):
        t0 = time.time()
        for _ in range(STEP_GAP):
            dns.step()
            steps_done += 1
        u = dns.phys()
        e_spec = dns.spectrum()
        rows.append(standard_row(dns, u, e_spec, i))
        save()
        log("[P14-N]   stream %d snap %2d: NG0=%+.4e kappa_f=%.4f "
            "Re_lam=%.1f  [%.1f s]"
            % (seed, i, rows[-1]["NG0"], rows[-1]["kappa_filt"],
               rows[-1]["re_lambda"], time.time() - t0))
        if oob():
            save()
            log("[P14-N] BUDGET_EXHAUSTED seed=%d snap=%d" % (seed, i))
            return 42
    return 0


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    budget = None
    args = sys.argv[1:]
    if "--budget" in args:
        budget = float(args[args.index("--budget") + 1])
    os.makedirs(CACHE, exist_ok=True)
    log("[P14-N] Research No.14: the forcing-stream campaign S11-S16, "
        "pool k = 16; b = %.10f" % B_CONST)

    y0 = y0_roundtrip(log)
    tq_dev = max(abs(m12.t_quantile_two_sided_95(d) - T975[d]) for d in T975)
    tq15 = m12.t_quantile_two_sided_95(K_TOTAL - 1)
    log("[P14-N] t-quantile: max dev %.3e; t(0.975, 15) = %.12f"
        % (tq_dev, tq15))

    deadline = (time.time() + budget) if budget else None
    new_streams = {}
    for seed in NEW_SEEDS:
        code = run_stream(seed, log, deadline)
        if code == 42:
            return 42
        with open(ROWS_FMT % seed) as fh:
            new_streams[str(seed)] = {"rows": json.load(fh), "pinned": False}

    # ---- pool S1-S16 (the pinned rows are read-only, from No.12)
    with open(P12L_PATH) as fh:
        p12 = json.load(fh)
    combined = {s: {"rows": blk["rows"], "pinned": True}
                for s, blk in p12["streams"].items()}
    combined.update(new_streams)

    # ---- Y1: the pinned S1-S10 through the same machinery
    pinned_qv = [m10.quantity_values(rows)
                 for rows in m10.stack_streams(p12)]
    pinned_pooled = {q: np.concatenate([s[q] for s in pinned_qv])
                     for q in pinned_qv[0]}
    x1_devs = {q: abs(float(np.mean(pinned_pooled[q]))
                      - float(p12["intervals"][q]["point"]))
               / max(abs(float(p12["intervals"][q]["point"])), 1e-300)
               for q in ("NG0", "N1", "b_shift_ratio")}
    y1_max = max(x1_devs.values())
    log("[P14-N] Y1 pool reproduction (S1-S10): max rel dev = %.3e" % y1_max)

    # ---- the pooled k = 16 machinery (No.10 code, unchanged)
    stream_qv = [m10.quantity_values(rows)
                 for rows in m10.stack_streams({"streams": combined})]
    k, n = len(stream_qv), len(stream_qv[0])
    assert k == K_TOTAL, (k, K_TOTAL)
    pooled = {q: np.concatenate([s[q] for s in stream_qv])
              for q in stream_qv[0]}
    point = {q: float(np.mean(v)) for q, v in pooled.items()}
    log("[P14-N] pooled k = %d (%d rows): N_G(0) = %+.6e  b-shift = %.4f"
        % (k, k * n, point["NG0"], point["b_shift_ratio"]))

    dec = m10.decompose(stream_qv)
    boot = m10.cluster_bootstrap(stream_qv, m10.N_BOOT, m10.SEED)
    boot_alt = m10.cluster_bootstrap(stream_qv, m10.N_BOOT, m10.SEED_ALT)
    naive = m10.iid_bootstrap(stream_qv, m10.N_BOOT, m10.SEED + 1)

    intervals = {}
    for q in ["NG0", "N1", "b_shift_ratio", "kappa_filt", "cs_routeB",
              "csB_over_csA", "eps", "re_lambda"]:
        d = dec[q]
        tcrit = tq15
        se_cons = math.sqrt(d["s2_between"] / n + d["s2_within"] / (k * n))
        se_hier = math.sqrt(d["s2_between"] / (n * k) + d["s2_within"] / (n * k))
        cons = m10.two_stage_interval(point[q], se_cons, k - 1, tcrit)
        hier = m10.two_stage_interval(point[q], se_hier, k - 1, tcrit)
        ci_c = m10.ci(boot[q])
        ci_n = m10.ci(naive[q])
        ci_a = m10.ci(boot_alt[q])
        seed_rel = (abs(ci_a["width"] - ci_c["width"]) / ci_c["width"]
                    if ci_c["width"] > 0 else 0.0)
        intervals[q] = {
            "point": point[q],
            "two_stage_conservative": cons,
            "two_stage_hierarchical": dict(hier,
                                           half_width=abs(hier["hi"]
                                                          - hier["lo"]) / 2.0),
            "cluster_k16": ci_c,
            "naive_iid": ci_n,
            "cluster_alt_seed": ci_a,
            "alt_seed_width_rel_dev": seed_rel,
        }
        log("[P14-N]   %-16s point %+.5e  hier CI [%+.4e, %+.4e] t=%.2f "
            "excl0=%s"
            % (q, point[q], hier["lo"], hier["hi"], hier["t_stat"],
               hier["excludes_zero"]))

    # ---- per-stream summary and the state census
    stream_summary = {}
    for seed in sorted(combined.keys()):
        rows = combined[seed]["rows"]
        ng = np.array([float(r["NG0"]) for r in rows])
        stream_summary[seed] = {
            "NG0_mean": float(np.mean(ng)),
            "NG0_positive_fraction": float(np.mean(ng > 0.0)),
            "b_shift_ratio_mean": float(np.mean(
                [float(r["N1"]) * B_CONST / float(r["NG0"])
                 for r in rows if float(r["NG0"]) != 0])),
            "pinned": seed in p12["streams"],
        }
    back = [s for s, v in stream_summary.items()
            if v["NG0_mean"] < 0 and not v["pinned"]]
    x2_min = min(v["NG0_positive_fraction"] for v in stream_summary.values()
                 if not v["pinned"])
    log("[P14-N] Y2 new-stream forward fraction min = %.4f (backscatter "
        "draws among S11-S16: %s)" % (x2_min, back or "none"))

    # ---- Y5: leave-one-stream-out over all 16
    seeds_sorted = sorted(combined.keys())
    loo = {}
    for c, key in enumerate(seeds_sorted):
        subset = [stream_qv[i] for i in range(k) if i != c]
        loo[key] = float(np.mean(np.concatenate(
            [s["b_shift_ratio"] for s in subset])))
    loo_pos = all(v > 0 for v in loo.values())
    log("[P14-N] Y5 LOO b-shift: %s (all positive: %s)"
        % (", ".join("%.2f" % loo[s] for s in seeds_sorted), loo_pos))

    gate_results = {
        "Y0_checkpoint_roundtrip": bool(y0 == 0.0),
        "Y0t_t_quantile_implementation": bool(tq_dev <= 1e-9),
        "Y1_pool_reproduction": bool(y1_max <= 1e-12),
        "Y2_new_stream_forward": bool(x2_min >= 0.95),
        "Y3_interval_closure": bool(intervals["NG0"]["two_stage_hierarchical"]
                                    ["excludes_zero"]),
        "Y4_bootstrap_seed_robust": bool(max(intervals["NG0"]
                                             ["alt_seed_width_rel_dev"],
                                             intervals["b_shift_ratio"]
                                             ["alt_seed_width_rel_dev"])
                                         <= 0.05),
        "Y5_loo_stability": bool(loo_pos),
    }
    all_pass = all(gate_results.values())
    for name, ok in gate_results.items():
        log("[P14-N] gate %s: %s" % (name, "OK" if ok else "FAIL"))

    filed = None
    if back:
        filed = {
            "gate": "Y2_new_stream_forward",
            "measured": "backscatter draw(s) among the new streams: %s"
                        % back,
            "summary": "the S5-like state re-occurs among fresh draws at "
                       "the rate measured by No.15's census; the forward "
                       "base is draw-dependent (the No.12 finding "
                       "reproduced on an independent sample)",
            "disposition": "filed per the module convention",
        }

    protocol = {
        "program": "b-bridge",
        "title": "Research No. 14 - the forcing-stream campaign S11-S16: "
                 "the N_G(0) interval at k = 16",
        "date": "2026-12-11",
        "constants": dict(p12["constants"],
                          stream_seeds_new=NEW_SEEDS,
                          k_total=K_TOTAL),
        "provenance": {
            "engine": "code/08_multistream_ensemble.py (run_stream formulas "
                      "reproduced bitwise; No.16's F1 anchor)",
            "statistics": "code/10_error_budget.py (stack/decompose/"
                          "bootstrap/ci/two_stage unchanged)",
            "t_quantile": "code/12_stream_extension.py "
                          "(t_quantile_two_sided_95)",
            "pinned_rows": "data/p12l_stream_extension.json (S1-S10, "
                           "read-only)",
            "p12l_sha256": sha256_of(P12L_PATH),
            "p2_sha256": sha256_of(P2B_PATH),
            "p4_sha256": sha256_of(P4_PATH),
            "environment": {"python": sys.version.split()[0],
                            "numpy": np.__version__},
        },
        "first_design_record": {
            "projection_basis": "pinned k = 10 only: hier SE 4.71e-5 -> "
                                "at k = 16 (variance held) 3.72e-5, "
                                "half-width t(15) x SE ~ 7.9e-5; "
                                "alternative pre-registered scenario: one "
                                "more backscatter draw widens the interval",
            "closure_criterion": "two_stage_hierarchical excludes_zero "
                                 "(pre-registered); the conservative "
                                 "interval is reported, not gated",
        },
        "gates": GATES,
        "gate_results": gate_results,
        "filed_finding": filed,
        "t_quantile_df15": tq15,
        "stream_summary": stream_summary,
        "backscatter_census": {
            "k": K_TOTAL,
            "n_back": sum(1 for v in stream_summary.values()
                          if v["NG0_mean"] < 0),
            "forward_fraction_of_streams": sum(
                1 for v in stream_summary.values()
                if v["NG0_mean"] > 0) / K_TOTAL,
        },
        "decomposition": {q: {kk: dec[q][kk] for kk in
                              ("grand_mean", "s2_between", "s2_within",
                               "eta2_between", "var_mean_analytic",
                               "se_mean_analytic")}
                          for q in ("NG0", "N1", "b_shift_ratio",
                                    "kappa_filt", "cs_routeB", "eps")},
        "intervals": intervals,
        "loo": loo,
        "streams": {seed: {"rows": combined[seed]["rows"],
                           "pinned": combined[seed]["pinned"]}
                    for seed in seeds_sorted},
        "all_pass": bool(all_pass),
        "integrity": {
            "sha256_of_code": sha256_of(os.path.abspath(__file__)),
            "inputs": {"p12l_stream_extension.json": sha256_of(P12L_PATH)},
        },
    }
    out = os.path.join(HERE, "p14n_stream_campaign.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=1, ensure_ascii=True)
    log("[P14-N] ALL_PASS = %s" % all_pass)
    log("[P14-N] protocol -> %s" % out)
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
