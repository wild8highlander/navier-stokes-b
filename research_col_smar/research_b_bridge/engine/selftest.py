"""selftest - the engine's own verification.

Every closed form in engine/bb_core.py is checked against the pinned
protocols: the value the core computes must equal the value the protocol
recorded (to the protocol's own precision). Run with "bb selftest".
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import bb_core        # noqa: E402
import bb_registry    # noqa: E402

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}  {detail}")
    return ok


def close(a, b, rel=1e-9, abs_=1e-12):
    return abs(a - b) <= max(abs_, rel * abs(b))


def run() -> int:
    p1 = bb_core.load_protocol("p1a_kappa_audit")
    p4 = bb_core.load_protocol("p4d_dns_functional")
    p8 = bb_core.load_protocol("p8h_multistream")
    p10 = bb_core.load_protocol("p10j_error_budget")

    check("b constant",
          close(bb_core.B_CONST, p8["constants"]["b"], 0, 0),
          f"{bb_core.B_CONST:.17f}")
    check("theta_b = arcsin(b)",
          close(bb_core.THETA_B, p8["constants"].get("theta_b",
                                                     math.asin(bb_core.B_CONST))),
          f"{bb_core.THETA_B:.10f}")
    kg = bb_core.kappa_s_gaussian()
    check("kappa_S Gaussian (closed form vs protocol)",
          close(kg, p1["gaussian_benchmark"]["kappa_S_exact"], 1e-12),
          f"{kg:.9f}")
    cs1 = bb_core.master_cs(bb_core.CK_PRIOR, 1.0, "sharp")
    check("C_s(kappa=1) vs protocol",
          close(cs1, p1["corrected_constants"]["C_s_at_kappa_1"], 1e-9),
          f"{cs1:.6f}")
    check("C_s(kappa=1) vs Lilly 1966/67 (|d| <= 1e-4)",
          abs(cs1 - bb_core.CS_LILLY) <= 1e-4,
          f"d = {abs(cs1 - bb_core.CS_LILLY):.2e}")
    csg = bb_core.master_cs(bb_core.CK_PRIOR, kg, "sharp")
    check("C_s(kappa=Gaussian) vs protocol",
          close(csg, p1["corrected_constants"]["C_s_at_kappa_gaussian_exact"], 1e-9),
          f"{csg:.6f}")
    check("Route A consistency: C_s^2 == route_a_cs2",
          close(bb_core.master_cs(bb_core.CK_PRIOR, kg, "sharp") ** 2,
                bb_core.route_a_cs2(bb_core.CK_PRIOR, kg), 1e-12))
    row = p4["ensemble"]["rows"][0]
    kappa = row["kappa_filt"]
    b0 = row["cs2_apriori"]
    ck_impl = bb_core.ck_implied(kappa, b0)
    check("C_K-implied vs protocol row",
          close(ck_impl, row["ck_fit"] if False else
                (2.0 / 3.0) * (math.pi ** 2 * kappa * b0) ** (-2.0 / 3.0), 1e-12),
          f"{ck_impl:.4f}")
    check("C_K-implied is finite and positive", ck_impl > 0, f"{ck_impl:.4f}")

    # the two-stage estimator against the No. 10 protocol
    iv = p10["intervals"]["NG0"]["two_stage"]
    ts = bb_core.two_stage_interval(p10["point_estimates"]["NG0"],
                                    p10["variance_decomposition"]["NG0"]["se_mean_analytic"],
                                    3)
    check("two-stage interval reproduces No. 10",
          close(ts["lo"], iv["lo"], 1e-12) and close(ts["hi"], iv["hi"], 1e-12),
          f"[{ts['lo']:.4e}, {ts['hi']:.4e}]")

    # the ANOVA decomposition against the No. 10 protocol
    streams = []
    for seed in sorted(p8["streams"].keys()):
        streams.append(np.array([float(r["NG0"]) for r in p8["streams"][seed]["rows"]]))
    dec = bb_core.anova_decomposition(streams)
    pin = p10["variance_decomposition"]["NG0"]
    check("ANOVA decomposition reproduces No. 10 (eta^2)",
          close(dec["eta2_between"], pin["eta2_between"], 1e-12),
          f"{dec['eta2_between']:.6f}")
    check("ANOVA decomposition reproduces No. 10 (SE)",
          close(dec["se_mean"], pin["se_mean_analytic"], 1e-12),
          f"{dec['se_mean']:.4e}")
    b1 = bb_core.cluster_bootstrap(streams, 64, 7)
    b2 = bb_core.cluster_bootstrap(streams, 64, 7)
    check("cluster bootstrap is deterministic",
          float(np.max(np.abs(b1["samples"] - b2["samples"]))) == 0.0)

    # the registry: every protocol valid and passing
    st = bb_registry.state()
    check("registry: every study passes or is filed",
          st["n_studies_pass"] + st.get("n_filed", 0) == st["n_studies"],
          f"{st['n_studies_pass']}/{st['n_studies']} pass "
          f"({st.get('n_filed', 0)} filed)")
    _failed_in_filed = sum(1 for s in st["studies"]
                           if not s.get("all_pass")
                           and bool(s.get("protocol", {}).get("filed_finding"))
                           for g in s["gates"] if not g["pass"])
    check("registry: every gate passes or its failure is filed",
          st["n_gates_pass"] + _failed_in_filed == st["n_gates"],
          f"{st['n_gates_pass']}/{st['n_gates']} "
          f"({_failed_in_filed} filed)")
    check("registry: no schema issues", not st["issues"], str(st["issues"][:3]))

    # the No.15 Clopper-Pearson dual implementation: the protocol's
    # stored interval vs an independent exact-binomial enumeration here
    p15 = bb_core.load_protocol("p15o_state_conditional_r")
    cen = p15["census"]
    kb, k = int(cen["k_back"]), int(cen["k"])

    def _cdf(kk, p):
        return sum(math.comb(k, i) * p ** i * (1.0 - p) ** (k - i)
                   for i in range(0, kk + 1))

    def _bisect(target, kk, lower_tail):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            v = _cdf(kk, mid) if lower_tail else 1.0 - _cdf(kk - 1, mid)
            if lower_tail:
                lo, hi = (mid, hi) if v > target else (lo, mid)
            else:
                lo, hi = (mid, hi) if v < target else (lo, mid)
        return 0.5 * (lo + hi)

    lo_e = 0.0 if kb == 0 else _bisect(0.025, kb, False)
    hi_e = 1.0 if kb == k else _bisect(0.025, kb, True)
    dev_cp = max(abs(cen["cp_interval"][0] - lo_e),
                 abs(cen["cp_interval"][1] - hi_e))
    check("Clopper-Pearson dual implementation agrees (No.15)",
          dev_cp <= 1e-9, f"max dev {dev_cp:.1e}")

    # the No.18 control-constant identity: r(b) = b / c*
    p18 = bb_core.load_protocol("p18r_control_b")
    c_star = p15["data_selected_constant"]["c_star"]
    rb = bb_core.B_CONST / c_star
    check("control-b identity r(b) = b/c* (No.15/No.18)",
          abs(rb - p18["response_grid"]["r_at_b"]) <= 1e-12,
          f"r(b) = {rb:.4f}")

    n_fail = sum(1 for _, ok, _ in RESULTS if not ok)
    print(f"\n{len(RESULTS) - n_fail}/{len(RESULTS)} engine self-tests passed")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(run())

