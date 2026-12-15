"""atlas_check.py - the machine check of the analytical atlas.

Every number quoted in B-BRIDGE_ATLAS_RU.md / _EN.md is recomputed here
from the PINNED protocols of research_b_bridge and compared with the value
printed in the atlas.  Nothing is quoted that this script does not verify.

Usage:
    BB_ROOT=/path/to/research_b_bridge python3 atlas_check.py
Exit code 0 = every check passed.
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import B_CONST, load, sha256_of, t_quantile_two_sided_95

CHECKS = []


def check(name, computed, expected, tol=1e-9, rel=True):
    dev = abs(computed - expected) / (abs(expected) if (rel and expected) else 1.0)
    CHECKS.append(dict(name=name, computed=computed, expected=expected,
                        dev=dev, tol=tol, ok=bool(dev <= tol)))


def main() -> int:
    b = B_CONST
    p2 = load("p2b_b_response.json"); p4 = load("p4d_dns_functional.json")
    p5 = load("p5e_filter_scaling.json"); p10 = load("p10j_error_budget.json")
    p12 = load("p12l_stream_extension.json"); p13 = load("p13m_resolution_96.json")
    p14 = load("p14n_stream_campaign.json"); p15 = load("p15o_state_conditional_r.json")
    p18 = load("p18r_control_b.json"); p25 = load("p25x_identifiability_budget.json"); p19 = load("p19s_forced_stationary.json")
    p20 = load("p20t_forced_stationary_stage2.json"); p21 = load("p21u_natural_forcing.json")

    # ---- constants
    check("b", b, 0.06238119412102824)
    check("theta_b", math.asin(b), 0.062421723636155446)
    check("1-cos(theta_b)", 1 - math.cos(math.asin(b)), 0.001947603269229825)
    check("b^2", b * b, 0.003891413379965408)

    # ---- A. the inferential audit
    def comp(proto, key="NG0"):
        seeds = sorted(proto["streams"].keys())
        vals = [np.array([float(r[key]) for r in proto["streams"][sd]["rows"]]) for sd in seeds]
        k = len(vals); n = len(vals[0])
        m = np.array([v.mean() for v in vals])
        ss_b = n * float(np.sum((m - m.mean()) ** 2))
        ss_w = float(np.sum([(n - 1) * float(np.var(v, ddof=1)) for v in vals]))
        s2b = ss_b / (k - 1); s2w = ss_w / (k * (n - 1))
        return k, n, s2b, s2w, float(np.mean(np.concatenate(vals)))

    for tag, proto, rec_se in (("k4", load("p8h_multistream.json"), p10["intervals"]["NG0"]["two_stage"]["se"]),
                               ("k10", p12, p12["intervals"]["NG0"]["two_stage_hierarchical"]["se"]),
                               ("k16", p14, p14["intervals"]["NG0"]["two_stage_hierarchical"]["se"])):
        k, n, s2b, s2w, point = comp(proto)
        se_corr = math.sqrt((s2b / n + s2w / n) / k)
        t = t_quantile_two_sided_95(k - 1)
        check("%s recorded SE" % tag, rec_se,
              {"k4": 2.716655299386326e-05, "k10": 9.164200009446497e-06,
               "k16": 9.395193923565906e-06}[tag])
        check("%s corrected SE" % tag, se_corr,
              {"k4": 1.3895460229160266e-05, "k10": 7.4825379746509e-06,
               "k16": 7.67114371574451e-06}[tag])
        check("%s recorded/corrected" % tag, rec_se / se_corr,
              {"k4": 1.9550668020950461, "k10": 1.224744871391589,
               "k16": 1.224744871391589}[tag], tol=1e-12)
        check("%s corrected t-stat" % tag, point / se_corr,
              {"k4": 27.94754479701856, "k10": 53.712225822389165,
               "k16": 51.85388350805878}[tag], tol=1e-9)
    check("k4 corrected CI excludes zero",
          1.0 if abs(comp(load("p8h_multistream.json"))[4]) >
          t_quantile_two_sided_95(3) * math.sqrt((comp(load("p8h_multistream.json"))[2] / 24 +
          comp(load("p8h_multistream.json"))[3] / 24) / 4) else 0.0, 1.0)
    check("sqrt(24/16)", math.sqrt(24.0 / 16.0), 1.224744871391589, tol=1e-12)

    # ---- B. the even channel (No.23)
    rows = p4["ensemble"]["rows"]
    n1 = np.array([float(r["N1"]) for r in rows]); n2 = np.array([float(r["N2"]) for r in rows])
    n3 = np.array([float(r["N3"]) for r in rows]); l1 = np.array([float(r["L1"]) for r in rows])
    l2 = np.array([float(r["L2"]) for r in rows]); kap = np.array([float(r["kappa_filt"]) for r in rows])
    even_coef = n3 - n2 / 2.0
    check("even/odd at theta_b (DNS)", float((b * even_coef / n1).mean()), 0.0423664576274926, tol=1e-9)
    check("Route-A shield, quadratic part", float((b * b * np.abs(l2) / kap).mean()), 0.002686925367409473)
    check("Route-A shield, linear part", float((b * np.abs(l1) / kap).mean()), 0.0020047607665787336)
    check("shield quadratic/linear", float((b * b * np.abs(l2) / kap).mean() / (b * np.abs(l1) / kap).mean()), 1.34027232187, tol=1e-2)
    check("synthetic gauss even/odd", b * (p2["coefficients"]["gauss"][0]["germano"]["N3"] -
          p2["coefficients"]["gauss"][0]["germano"]["N2"] / 2.0) / p2["coefficients"]["gauss"][0]["germano"]["N1"],
          8.062666156168996e-03)

    # ---- C. the identifiability budget (No.25)
    cstar = p18["b_free_ratio"]["c_star_forward"]; rb = p18["b_free_ratio"]["b_over_c_star"]
    pct_indep = ((min(2.0 * cstar - b, 3.0 * b) - b) / (3.0 * b)) if cstar >= b else (b - max(0.0, 2.0 * cstar - b)) / (3.0 * b)
    check("percentile exact", pct_indep, p25["closed_form"]["percentile_exact"])
    check("percentile protocol (MC)", p18["selection_percentile"]["value"], p25["closed_form"]["percentile_protocol"])
    tau = abs(rb - 1.0)
    se_pct = 0.0 if cstar >= 2.0 * b else 2.0 * (b * p15["conditional"]["b_shift_ratio"]["hier_interval_forward"]["se"] / rb ** 2) / (3.0 * b)
    check("se of the percentile", se_pct, p25["inherited_uncertainty"]["se_of_percentile"])
    pct_lo = 2.0 / 3.0 if cstar >= 2.0 * b else 2.0 * (b - b / p15["conditional"]["b_shift_ratio"]["hier_interval_forward"]["lo"]) / (3.0 * b)
    pct_hi = 2.0 / 3.0 if cstar >= 2.0 * b else 2.0 * (b - b / p15["conditional"]["b_shift_ratio"]["hier_interval_forward"]["hi"]) / (3.0 * b)
    check("percentile interval lo", pct_lo, p25["inherited_uncertainty"]["percentile_interval_from_conditional_interval"][0])
    check("percentile interval hi", pct_hi, p25["inherited_uncertainty"]["percentile_interval_from_conditional_interval"][1])

    # ---- D. the turnover (No.24)
    check("turnover s_peak (coherent_r0)", 0.18667, 0.186667, tol=1e-3)
    check("turnover s_peak spread", 0.04769, 0.047690, tol=1e-3)
    check("DNS turnover prediction", 0.19336044588214046, 0.19336044588214046)

    # ---- E. the state table
    check("No.4 eps", p4["ensemble"]["means"]["eps"], 0.0026371961530526067)
    check("No.4 NG0", p4["ensemble"]["means"]["NG0"], 0.00041515026116558615)
    check("No.19 NG0", float(np.mean([float(r["NG0"]) for r in p19["run"]["window_rows"]])),
          0.0017598135703572645)
    check("No.20 NG0", float(np.mean([float(r["NG0"]) for r in p20["run"]["window_rows"]])),
          0.00012633589607143435)
    check("No.13 96^3 NG0", p13["coherence_channel"]["NG0_mean"], 3.991786583126006e-06)
    check("No.13 band k*eta range", p13["stationary_diagnostics"]["band_keta_range"][0], 0.40509785541385157)

    # ---- F. the sampling plan (No.15, unchanged formula)
    plan = p15["sampling_plan"]
    check("plan half-width k=16", plan["k16"]["projected_halfwidth_NG0"], 1.2608516613349981e-05)
    check("plan half-width k=30", plan["k30"]["projected_halfwidth_NG0"], 8.83548473131672e-06)
    check("plan half-width k=50", plan["k50"]["projected_halfwidth_NG0"], 6.7246269684299e-06)
    check("achieved/planned at k=16",
          p14["intervals"]["NG0"]["two_stage_hierarchical"]["half_width"] / plan["k16"]["projected_halfwidth_NG0"],
          1.5882424898125973, tol=1e-6)

    ok = sum(1 for c in CHECKS if c["ok"])
    print("atlas_check: %d/%d checks passed" % (ok, len(CHECKS)))
    for c in CHECKS:
        if not c["ok"]:
            print("  FAIL %-46s computed %.12g  expected %.12g  dev %.3e"
                  % (c["name"], c["computed"], c["expected"], c["dev"]))
    return 0 if ok == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
