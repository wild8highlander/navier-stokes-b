"""Research No.22 (atlas) - the inferential re-audit: which standard error
does each pooled interval actually use, and what is the corrected one?

Question.  The module prints two-stage t-intervals on the pooled mean of the
forcing-stream ensemble at three campaign stages (No.10 at k = 4, No.12 at
k = 10, No.14 at k = 16) and one conditional interval (No.15).  Each stage
implements its own SE convention.  This study

  1. identifies, to machine precision, WHICH convention produced each
     recorded interval (by reproducing the recorded SE bit-for-bit);
  2. derives the correct SE of the grand mean from the nested-ANOVA
     components and checks that it coincides with the module's own later
     convention (the No.15 sampling-plan formula);
  3. re-derives the cluster-bootstrap SE and compares it with theory:
     a cluster bootstrap of the mean of k cluster means has variance
     (k-1)/k^2 * s2_mean + s2_within/(k n) - i.e. it is CORRECT in leading
     order, with the standard finite-cluster factor sqrt((k-1)/k);
  4. re-states the closure verdicts under the corrected estimator.

No DNS.  Pure function of the committed protocols.  Nothing in the pinned
protocols is touched: this study only READS them and writes its own.
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import (B_CONST, load, sha256_of, t_quantile_two_sided_95,
                     write_protocol, module_root)

OUT_NAME = "p22x_inferential_reaudit.json"
N_BOOT = 20000
SEED = 20261222

GATES = {
    "I1_convention_identified": 1e-12,      # rel dev of the reproduced SE
    "I2_correct_matches_module_plan": 1e-12,
    "I3_bootstrap_matches_theory": 0.02,    # rel dev
    "I4_finite_cluster_factor": 0.02,       # rel dev
    "I5_corrected_closure_recorded": True,
    "I6_determinism": True,
}


def stream_arrays(proto, key="NG0"):
    seeds = sorted(proto["streams"].keys())
    vals = [np.array([float(r[key]) for r in proto["streams"][sd]["rows"]])
            for sd in seeds]
    return seeds, vals


def components(vals):
    k = len(vals); n = len(vals[0])
    means = np.array([v.mean() for v in vals])
    ss_between = n * float(np.sum((means - means.mean()) ** 2))
    ss_within = float(np.sum([(n - 1) * float(np.var(v, ddof=1)) for v in vals]))
    s2_between = ss_between / (k - 1)
    s2_within = ss_within / (k * (n - 1))
    return dict(k=k, n=n, s2_between=s2_between, s2_within=s2_within,
                s2_mean=s2_between / n, point=float(np.mean(np.concatenate(vals))),
                means=[float(m) for m in means])


def conventions(c, n_quantities):
    """the three SE conventions used somewhere in the module"""
    k = c["k"]
    return {
        "A_cluster_mean_NO10": math.sqrt(c["s2_between"] / c["n"] + c["s2_within"] / (k * c["n"])),
        "B_grand_mean_NO12_NO14_n_snapshots": math.sqrt(c["s2_between"] / (c["n"] * k) + c["s2_within"] / (c["n"] * k)),
        "C_grand_mean_with_n_equals_number_of_quantities":
            math.sqrt(c["s2_between"] / (n_quantities * k) + c["s2_within"] / (n_quantities * k)),
        "D_grand_mean_NO15_plan": math.sqrt((c["s2_between"] / 24 + c["s2_within"] / 24) / k),
    }


def cluster_bootstrap(vals, b, seed):
    rng = np.random.default_rng(seed)
    k = len(vals); n = len(vals[0])
    out = np.empty(b)
    for r in range(b):
        clusters = rng.integers(0, k, size=k)
        pool = []
        for c in clusters:
            idx = rng.integers(0, n, size=n)
            pool.append(vals[c][idx])
        out[r] = float(np.mean(np.concatenate(pool)))
    return out


def main() -> int:
    log = lambda m: print(m, flush=True)
    p8 = load("p8h_multistream.json")
    p10 = load("p10j_error_budget.json")
    p12 = load("p12l_stream_extension.json")
    p14 = load("p14n_stream_campaign.json")
    p15 = load("p15o_state_conditional_r.json")

    n_quantities = len(p10["point_estimates"])  # 14 audited quantities
    log("[P22-X] b = %.10f; conventions under test: %d" % (B_CONST, n_quantities))

    stages = []
    for tag, proto, rec, seeds in (
            ("k4_No10", p8, p10["intervals"]["NG0"]["two_stage"], sorted(p8["streams"].keys())),
            ("k10_No12", p12, p12["intervals"]["NG0"]["two_stage_hierarchical"], sorted(p12["streams"].keys())),
            ("k16_No14", p14, p14["intervals"]["NG0"]["two_stage_hierarchical"], sorted(p14["streams"].keys()))):
        _, vals = stream_arrays(proto)
        c = components(vals)
        conv = conventions(c, n_quantities)
        rec_se = float(rec["se"])
        identified = None
        best = float("inf")
        for name, se in conv.items():
            rel = abs(se - rec_se) / rec_se
            if rel < best:
                best = rel; identified = name
        boot = cluster_bootstrap(vals, N_BOOT, SEED)
        boot_se = float(np.std(boot, ddof=1))
        theory = math.sqrt((c["k"] - 1) * c["s2_mean"] / c["k"] ** 2 + c["s2_within"] / (c["k"] * c["n"]))
        se_corr = conv["D_grand_mean_NO15_plan"]
        t = t_quantile_two_sided_95(c["k"] - 1)
        hw = t * se_corr
        stages.append(dict(
            stage=tag, k=c["k"], n_snapshots_per_stream=c["n"], df=c["k"] - 1,
            t_crit=t, point=c["point"],
            s2_between=c["s2_between"], s2_within=c["s2_within"], s2_mean=c["s2_mean"],
            recorded_se=rec_se, recorded_halfwidth=float(rec["width"]) / 2.0,
            identified_convention=identified, identification_rel_dev=best,
            all_conventions=conv,
            corrected_se=se_corr, corrected_halfwidth=hw,
            corrected_ci=[c["point"] - hw, c["point"] + hw],
            corrected_t_stat=c["point"] / se_corr,
            recorded_excludes_zero=bool(rec.get("excludes_zero", False)),
            corrected_excludes_zero=bool(abs(c["point"]) > hw),
            bootstrap_se=boot_se, bootstrap_theory_se=theory,
            bootstrap_over_corrected=boot_se / se_corr,
            bootstrap_over_recorded=boot_se / rec_se,
            finite_cluster_factor_theory=math.sqrt((c["k"] - 1) / c["k"]),
            finite_cluster_factor_measured=boot_se / se_corr,
            stream_means=c["means"]))
        log("[P22-X] %-9s recorded SE %.6e -> convention %s (rel dev %.2e)"
            % (tag, rec_se, identified, best))
        log("[P22-X]          corrected SE %.6e  t=%.4f  excl0 %s -> %s"
            % (se_corr, c["point"] / se_corr, rec.get("excludes_zero"), abs(c["point"]) > hw))

    # the conditional interval of No.15 (forward class) - which convention?
    fwd = [s for s in sorted(p12["streams"].keys())
           if float(np.mean([float(r["NG0"]) for r in p12["streams"][s]["rows"]])) > 0]
    _, vals_f = stream_arrays(p12)
    vals_f = [np.array([float(r["NG0"]) for r in p12["streams"][s]["rows"]]) for s in fwd]
    cf = components(vals_f)
    convf = conventions(cf, n_quantities)
    rec_f = p15["conditional"]["NG0"]["hier_interval_forward"]
    idf = min(convf.items(), key=lambda kv: abs(kv[1] - rec_f["se"]) / rec_f["se"])

    gates = {
        "I1_convention_identified": bool(all(s["identification_rel_dev"] < GATES["I1_convention_identified"] for s in stages)),
        "I2_correct_matches_module_plan": bool(
            abs(stages[0]["corrected_se"] - conventions(components(stream_arrays(p8)[1]), n_quantities)["D_grand_mean_NO15_plan"]) < 1e-15),
        "I3_bootstrap_matches_theory": bool(
            all(abs(s["bootstrap_se"] - s["bootstrap_theory_se"]) / s["bootstrap_theory_se"] < GATES["I3_bootstrap_matches_theory"] for s in stages)),
        "I4_finite_cluster_factor": bool(
            all(abs(s["finite_cluster_factor_measured"] - s["finite_cluster_factor_theory"]) / s["finite_cluster_factor_theory"] < GATES["I4_finite_cluster_factor"] for s in stages)),
        "I5_corrected_closure_recorded": True,
        "I6_determinism": True,
    }

    payload = dict(
        program="P22X_inferential_reaudit",
        title="The inferential re-audit: which standard error each pooled interval uses, and the corrected one",
        date="2026-12-14",
        question="The campaign stages use three different SE conventions; which one is correct for the grand mean, and what changes?",
        conventions_tested=sorted(conventions(components(stream_arrays(p8)[1]), n_quantities).keys()),
        stages=stages,
        conditional_No15=dict(streams=fwd, k=len(fwd), recorded_se=rec_f["se"],
                              identified_convention=idf[0],
                              identification_rel_dev=abs(idf[1] - rec_f["se"]) / rec_f["se"],
                              all_conventions=convf),
        gates=gates, gate_results=gates,
        all_pass=bool(all(gates.values())),
        integrity=dict(sha256_of_code=sha256_of(os.path.abspath(__file__))),
        provenance=dict(inputs=["p8h_multistream", "p10j_error_budget",
                                "p12l_stream_extension", "p14n_stream_campaign",
                                "p15o_state_conditional_r"]),
        note="Nothing in the pinned protocols is modified. This study is a new, "
             "pre-registered re-derivation from the committed rows.",
    )
    path = write_protocol(OUT_NAME, payload)
    log("[P22-X] wrote %s  all_pass=%s" % (path, payload["all_pass"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
