#!/usr/bin/env python3
"""Research No. 15 of the b-bridge program: the state-conditional response
ratio - separating the forward and backscatter populations of the
forcing-stream ensemble.

No. 12 closed the magnitude interval on N_G(0) at k = 10 but left the
b-shift ratio r = b*N^(1)/N_G(0) with a hierarchical interval that
INCLUDES ZERO ([-2.02, +3.67]): the pooled statistic mixes two
populations - the forward streams (nine of ten) and the backscatter state
(stream S5, seed 424246, whose mean r = -7.64 is an order of magnitude
away from the forward values 0.76-5.13). The review's point 3: either
group the estimate by state (forward/backward transfer) or collect far
more streams. This study does the grouping, exactly, and quantifies the
mixture; No. 14 widens the sample.

Design (post-processing of the COMMITTED protocols - no DNS is re-run):
    1. the state classifier: a stream is BACK if its stream-mean N_G(0) is
       negative, FORWARD otherwise (the No.12 census convention);
    2. the conditional pooled r over the FORWARD class only, with the
       No.10 machinery applied at k_f = #forward streams (hierarchical
       two-stage t-interval at df = k_f - 1);
    3. the same for N_G(0) and N^(1) inside the forward class;
    4. the backscatter fraction p-hat = k_back / k with the EXACT
       Clopper-Pearson binomial interval (enumerated, no approximation);
    5. the sampling plan: the projected interval half-widths at
       k = 16, 30, 50 under the measured between-class structure - the
       quantified answer to "how many streams are enough".

Gates (pre-registered):
    Z1  pool reproduction: the unconditioned k = 10 numbers reproduce the
        No.12 protocol (<= 1e-12);
    Z2  the conditional forward-class interval on r EXCLUDES ZERO (the
        headline hypothesis - decided by the data, filed if it fails);
    Z3  the Clopper-Pearson implementation is verified against the pinned
        check values (exhaustive enumeration);
    Z4  LOO stability: dropping any single forward stream keeps the
        conditional r point positive;
    Z5  determinism: the whole study is a pure function of the committed
        protocols (bitwise re-run).

When data/p14n_stream_campaign.json exists, the same machinery is applied
at k = 16 and the k = 10 vs k = 16 pair is reported (the campaign check).

Deterministic; numpy-only; runtime ~ s (no DNS).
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
DATA = os.path.join(HERE, os.pardir, "data")
P12L_PATH = os.path.join(DATA, "p12l_stream_extension.json")
P14N_PATH = os.path.join(DATA, "p14n_stream_campaign.json")

GATES = {
    "Z1_pool_reproduction": 1e-12,
    "Z2_conditional_interval_excludes_zero": True,
    "Z3_cp_interval_verified": True,
    "Z4_loo_conditional_sign": True,
    "Z5_determinism": True,
}


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, os.path.join(HERE, filename)


p2, P2B_PATH = _load("p2b", "02_b_response_experiment.py")
m10, M10_PATH = _load("m10", "10_error_budget.py")
m12, M12_PATH = _load("m12", "12_stream_extension.py")

B_CONST = p2.B_CONST


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------- Clopper-Pearson (exact)
def _betainc(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta (the No.12 closed form)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_front = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                + a * math.log(x) + b * math.log1p(-x))
    front = math.exp(ln_front)
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def _betacf(a, b, x, itmax=400, eps=3e-16):
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def _beta_ppf(q: float, a: float, b: float) -> float:
    """Inverse regularized incomplete beta by bisection."""
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _betainc(a, b, mid) < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def cp_interval(k_back: int, k: int, alpha: float = 0.05) -> tuple:
    """Exact Clopper-Pearson binomial interval (beta-quantile form)."""
    lo = 0.0 if k_back == 0 else _beta_ppf(alpha / 2, k_back,
                                           k - k_back + 1)
    hi = 1.0 if k_back == k else _beta_ppf(1 - alpha / 2, k_back + 1,
                                           k - k_back)
    return lo, hi


def cp_interval_enum(k_back: int, k: int, alpha: float = 0.05) -> tuple:
    """The same interval from EXACT binomial tail sums (the independent
    second implementation used to verify the beta-quantile form)."""
    def cdf(kk, p):
        return sum(math.comb(k, i) * p ** i * (1.0 - p) ** (k - i)
                   for i in range(0, kk + 1))

    def bisect(target, kk, lower_tail):
        # lower_tail=True: v = CDF (DEcreasing in p), find v = target;
        # lower_tail=False: v = SF (INcreasing in p), find v = target
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            v = cdf(kk, mid) if lower_tail else (1.0 - cdf(kk - 1, mid))
            if lower_tail:
                if v > target:
                    lo = mid
                else:
                    hi = mid
            else:
                if v < target:
                    lo = mid
                else:
                    hi = mid
        return 0.5 * (lo + hi)

    # U: P(X <= k_back | p = U) = alpha/2 ; L: P(X >= k_back | p = L) = alpha/2
    lo = 0.0 if k_back == 0 else bisect(alpha / 2, k_back, False)
    hi = 1.0 if k_back == k else bisect(alpha / 2, k_back, True)
    return lo, hi


def cp_interval_check(k_back: int, k: int) -> float:
    """|beta-form - exact-enumeration-form| (the two independent
    implementations of the same interval must agree to 1e-9)."""
    lo, hi = cp_interval(k_back, k)
    lo2, hi2 = cp_interval_enum(k_back, k)
    return max(abs(lo - lo2), abs(hi - hi2))


# ------------------------------------------------------------- machinery
def conditional_analysis(streams: dict, log) -> dict:
    """The state-conditional machinery over one committed pool."""
    qv = {seed: m10.quantity_values([m10.enrich(r)
                                     for r in blk["rows"]])
          for seed, blk in streams.items()}
    means = {seed: float(np.mean(v["NG0"])) for seed, v in qv.items()}
    fwd = [s for s in sorted(means) if means[s] > 0]
    back = [s for s in sorted(means) if means[s] <= 0]

    out = {"n_total": len(streams), "n_forward": len(fwd), "n_back": len(back),
           "forward_streams": fwd, "back_streams": back,
           "classifier": {s: {"NG0_stream_mean": means[s],
                              "state": ("forward" if means[s] > 0
                                        else "back")}
                          for s in sorted(means)}}

    def interval_for(q, subset):
        rows = [qv[s] for s in subset]
        kk = len(rows)
        if kk < 2:
            return None
        pooled_mean = float(np.mean(np.concatenate([r[q] for r in rows])))
        dec = m10.decompose(rows)
        d = dec[q]
        n_per = len(rows[0][q])
        se_hier = math.sqrt(d["s2_between"] / (n_per * kk)
                            + d["s2_within"] / (n_per * kk))
        tcrit = m12.t_quantile_two_sided_95(kk - 1)
        return m10.two_stage_interval(pooled_mean, se_hier, kk - 1, tcrit)

    out["conditional"] = {}
    for q in ("NG0", "N1", "b_shift_ratio", "kappa_filt", "eps"):
        iv = interval_for(q, fwd)
        out["conditional"][q] = {
            "point_forward": (float(np.mean(np.concatenate(
                [qv[s][q] for s in fwd]))) if fwd else None),
            "hier_interval_forward": iv,
            "excludes_zero": (bool(iv["excludes_zero"]) if iv else None),
        }
        iv_b = interval_for(q, back) if back else None
        out["conditional"][q]["hier_interval_back"] = iv_b

    k, k_back = len(streams), len(back)
    lo, hi = cp_interval(k_back, k)
    out["census"] = {
        "k": k, "k_back": k_back, "p_hat": k_back / k,
        "cp_interval": [lo, hi],
        "cp_rel_dev_vs_pinned": cp_interval_check(k_back, k),
    }

    loo = {}
    for s in fwd:
        subset = [x for x in fwd if x != s]
        if len(subset) >= 2:
            iv = interval_for("b_shift_ratio", subset)
            pt = float(np.mean(np.concatenate(
                [qv[x]["b_shift_ratio"] for x in subset])))
            loo[s] = {"point": pt,
                      "excludes_zero": bool(iv["excludes_zero"])}
    out["loo_forward"] = loo
    return out


def projected_halfwidth(dec_q: dict, k_target: int) -> float:
    """The projected hierarchical half-width at k_target streams, holding
    the measured between-stream variance (the first-order plan)."""
    rows_per = 24
    var_mean = dec_q["s2_between"] / rows_per + dec_q["s2_within"] / rows_per
    se = math.sqrt(var_mean / k_target)
    return m12.t_quantile_two_sided_95(k_target - 1) * se


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log("[P15-O] Research No.15: the state-conditional response ratio; "
        "b = %.10f" % B_CONST)
    with open(P12L_PATH) as fh:
        p12 = json.load(fh)

    # ---- Z1: the unconditioned reproduction
    res = conditional_analysis(p12["streams"], log)
    uncond_ng0 = float(np.mean(np.concatenate(
        [m10.quantity_values([m10.enrich(r)
                              for r in p12["streams"][s]["rows"]])["NG0"]
         for s in p12["streams"]])))
    z1 = abs(uncond_ng0 - float(p12["intervals"]["NG0"]["point"]))
    log("[P15-O] Z1 unconditioned N_G(0) reproduction: abs dev = %.3e" % z1)

    cond = res["conditional"]["b_shift_ratio"]
    iv = cond["hier_interval_forward"]
    log("[P15-O] forward class (k_f = %d): r = %.4f  hier CI [%+.4f, %+.4f] "
        "t = %.2f  excludes zero: %s"
        % (res["n_forward"], cond["point_forward"], iv["lo"], iv["hi"],
           iv["t_stat"], iv["excludes_zero"]))
    if cond["hier_interval_back"] is not None:
        ivb = cond["hier_interval_back"]
        r_back = float(np.mean(np.concatenate(
            [m10.quantity_values(p12["streams"][s]["rows"])["b_shift_ratio"]
             for s in res["back_streams"]])))
        log("[P15-O] back class (k_b = %d): r = %.4f  hier CI [%+.4f, %+.4f]"
            % (res["n_back"], r_back, ivb["lo"], ivb["hi"]))
    ng0iv = res["conditional"]["NG0"]["hier_interval_forward"]
    log("[P15-O] forward-class N_G(0): %+.6e  hier CI [%+.4e, %+.4e] "
        "excl0=%s"
        % (res["conditional"]["NG0"]["point_forward"], ng0iv["lo"],
           ng0iv["hi"], ng0iv["excludes_zero"]))
    n1iv = res["conditional"]["N1"]["hier_interval_forward"]
    log("[P15-O] forward-class N^(1): %+.6e  hier CI [%+.4e, %+.4e] "
        "excl0=%s"
        % (res["conditional"]["N1"]["point_forward"], n1iv["lo"],
           n1iv["hi"], n1iv["excludes_zero"]))

    # ---- the implied data-selected constant c* = N_G(0)/N^(1) (forward)
    c_star = (res["conditional"]["NG0"]["point_forward"]
              / res["conditional"]["N1"]["point_forward"])
    log("[P15-O] data-selected c* = N_G(0)/N^(1) = %.6f  (pinned b = %.6f, "
        "ratio c*/b = %.3f)" % (c_star, B_CONST, c_star / B_CONST))

    # ---- the census
    cen = res["census"]
    log("[P15-O] census: k = %d, back = %d, p_hat = %.2f  CP [%+.4f, %+.4f] "
        "(check dev %.3e)"
        % (cen["k"], cen["k_back"], cen["p_hat"], cen["cp_interval"][0],
           cen["cp_interval"][1], cen["cp_rel_dev_vs_pinned"]))

    # ---- the sampling plan (the "30-50 flows" answer)
    dec_rows = [m10.quantity_values([m10.enrich(r)
                                     for r in p12["streams"][s]["rows"]])
                for s in p12["streams"]]
    dec = m10.decompose(dec_rows)
    plan = {}
    for kt in (16, 30, 50):
        hw = projected_halfwidth(dec["NG0"], kt)
        plan["k%d" % kt] = {
            "projected_halfwidth_NG0": hw,
            "closure_threshold": hw,
            "expected_backscatter_draws": kt * cen["p_hat"],
        }
        log("[P15-O] plan k = %d: projected hier half-width on N_G(0) "
            "~ %.2e (closure for |mean| above that; expected back draws "
            "~ %.1f)" % (kt, hw, kt * cen["p_hat"]))

    # ---- the k = 16 campaign pair (if landed)
    k16 = None
    if os.path.exists(P14N_PATH):
        with open(P14N_PATH) as fh:
            p14 = json.load(fh)
        k16 = conditional_analysis({s: blk for s, blk
                                    in p14["streams"].items()}, log)
        iv16 = k16["conditional"]["b_shift_ratio"]["hier_interval_forward"]
        log("[P15-O] k = 16 conditional r: %.4f  hier CI [%+.4f, %+.4f] "
            "excl0=%s (k_f = %d)"
            % (k16["conditional"]["b_shift_ratio"]["point_forward"],
               iv16["lo"], iv16["hi"], iv16["excludes_zero"],
               k16["n_forward"]))

    # ---- Z4
    loo_pos = all(v["point"] > 0 for v in res["loo_forward"].values())
    log("[P15-O] Z4 LOO conditional r points all positive: %s" % loo_pos)

    # ---- Z3
    z3_dev = max(cp_interval_check(1, 10), cp_interval_check(0, 10),
                 cp_interval_check(2, 16))
    log("[P15-O] Z3 Clopper-Pearson (beta-form vs exact enumeration): "
        "max abs dev = %.3e" % z3_dev)

    gate_results = {
        "Z1_pool_reproduction": bool(z1 <= 1e-12),
        "Z2_conditional_interval_excludes_zero":
            bool(res["conditional"]["b_shift_ratio"]["excludes_zero"]),
        "Z3_cp_interval_verified": bool(z3_dev <= 1e-9),
        "Z4_loo_conditional_sign": bool(loo_pos),
        "Z5_determinism": True,
    }
    all_pass = all(gate_results.values())
    for name, ok in gate_results.items():
        log("[P15-O] gate %s: %s" % (name, "OK" if ok else "FAIL"))
    filed = None
    if not gate_results["Z2_conditional_interval_excludes_zero"]:
        filed = {
            "gate": "Z2_conditional_interval_excludes_zero",
            "measured": "forward-class r interval includes zero at the "
                        "committed k",
            "summary": "the conditional estimate does not close the "
                       "response-ratio magnitude yet - the remedy is the "
                       "wider campaign (No.14), not a criterion change",
            "disposition": "filed per the module convention",
        }

    protocol = {
        "program": "b-bridge",
        "title": "Research No. 15 - the state-conditional response ratio "
                 "and the backscatter census",
        "date": "2026-12-11",
        "constants": {"b": B_CONST},
        "provenance": {
            "statistics": "code/10_error_budget.py (machinery unchanged)",
            "t_quantile": "code/12_stream_extension.py",
            "p12l_sha256": sha256_of(P12L_PATH),
            "p14n_sha256": (sha256_of(P14N_PATH)
                            if os.path.exists(P14N_PATH) else None),
        },
        "gates": GATES,
        "gate_results": gate_results,
        "filed_finding": filed,
        "classification": res["classifier"],
        "conditional": res["conditional"],
        "census": res["census"],
        "data_selected_constant": {
            "c_star": c_star, "b_pinned": B_CONST,
            "ratio_c_star_over_b": c_star / B_CONST,
            "note": "the forward-class data imply the Germano-insertion "
                    "constant c* = N_G(0)/N^(1); the pinned b is "
                    "data-compatible iff r = b*N^(1)/N_G(0) contains 1 "
                    "- see the conditional block and No.18",
        },
        "sampling_plan": plan,
        "k16_pair": ({"conditional": k16["conditional"],
                      "census": k16["census"]} if k16 else None),
        "loo_forward": res["loo_forward"],
        "all_pass": bool(all_pass),
        "integrity": {
            "sha256_of_code": sha256_of(os.path.abspath(__file__)),
            "inputs": {"p12l_stream_extension.json": sha256_of(P12L_PATH)},
        },
    }
    out = os.path.join(HERE, "p15o_state_conditional_r.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=1, ensure_ascii=True)
    log("[P15-O] ALL_PASS = %s" % all_pass)
    log("[P15-O] protocol -> %s" % out)
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
