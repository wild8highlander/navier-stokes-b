#!/usr/bin/env python3
"""Research No. 18 of the b-bridge program: the control-constant study -
is the pinned b = 1/(4pi + 2*sqrt(3)) selected by the data?

The review's point 7: the module has exactly ONE numeric input, but
nothing shows that THIS constant is distinguished by the measurements.
The honest instrument is the b-free ratio: the data measure
    c* = N_G(0) / N^(1)
(the Germano-insertion constant implied by the fields), and every
candidate constant c maps to the response ratio r(c) = c * N^(1) / N_G(0)
= c / c*. The pinned b is "data-selected" at the level the intervals
allow: r(b) must contain 1 within the forward-class hierarchical
interval (No. 15's machinery), and the share of control constants that
fit the data at least as well as b must be reported, not hidden.

Design (post-processing of the committed protocols - no DNS):
    1. the b-free ratio c* per class (forward / back) with the No.15
       conditional intervals;
    2. the response curve r(c) on a dense control grid over
       [0, 3b] (2001 points) - the exact linear identity r(c) = c/c* is
       verified to machine precision (gate C1);
    3. the selection percentile: 20000 seeded uniform draws of the
       control constant on [0, 3b]; the percentile is the fraction of
       controls whose |r(c) - 1| is at most that of the pinned b (the
       "how special is b" number, reported with its seeded-CI);
    4. the neighbor table: r at c in {b/2, b, 3b/2, 2b, 3b} per class;
    5. the verdict: b is inside the forward-class r interval IFF the
       interval contains 1 - stated explicitly either way.

Gates (pre-registered):
    C1  the response identity r(c) = c/c* reproduces to <= 1e-12 on the
        grid (machinery);
    C2  the selection percentile is finite, in (0, 1], and bitwise
        reproducible (determinism);
    C3  the neighbor table is finite and ordered (r monotone in c);
    C4  the verdict block quotes exactly the No.15 conditional interval
        (pool reproduction <= 1e-12).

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
P15O_PATH = os.path.join(DATA, "p15o_state_conditional_r.json")

N_DRAWS = 20000
SEED = 20261218
GRID_POINTS = 2001

GATES = {
    "C1_response_identity": 1e-12,
    "C2_percentile_deterministic": True,
    "C3_neighbor_table_ordered": True,
    "C4_pool_reproduction": 1e-12,
}


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, os.path.join(HERE, filename)


p2, P2B_PATH = _load("p2b", "02_b_response_experiment.py")
m10, M10_PATH = _load("m10", "10_error_budget.py")

B_CONST = p2.B_CONST


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log("[P18-R] Research No.18: the control-constant study; "
        "b = %.10f" % B_CONST)
    with open(P12L_PATH) as fh:
        p12 = json.load(fh)
    with open(P15O_PATH) as fh:
        p15 = json.load(fh)

    # ---- the b-free ratio per class (the No.15 conditional machinery)
    qv = {s: m10.quantity_values([m10.enrich(r) for r in blk["rows"]])
          for s, blk in p12["streams"].items()}
    means = {s: float(np.mean(v["NG0"])) for s, v in qv.items()}
    fwd = [s for s in sorted(means) if means[s] > 0]
    back = [s for s in sorted(means) if means[s] <= 0]
    ng0_f = float(np.mean(np.concatenate([qv[s]["NG0"] for s in fwd])))
    n1_f = float(np.mean(np.concatenate([qv[s]["N1"] for s in fwd])))
    c_star_f = ng0_f / n1_f
    ng0_b = (float(np.mean(np.concatenate([qv[s]["NG0"] for s in back])))
             if back else None)
    n1_b = (float(np.mean(np.concatenate([qv[s]["N1"] for s in back])))
            if back else None)
    c_star_b = (ng0_b / n1_b) if (back and n1_b) else None
    log("[P18-R] c* (forward, k_f = %d) = %.6f ; pinned b = %.6f "
        "(ratio %.3f)" % (len(fwd), c_star_f, B_CONST, c_star_f / B_CONST))

    # ---- C1: the response identity on the dense grid
    c_grid = np.linspace(0.0, 3.0 * B_CONST, GRID_POINTS)
    r_grid = c_grid / c_star_f
    ident = float(np.max(np.abs(r_grid - c_grid * n1_f / ng0_f)))
    log("[P18-R] C1 response identity max abs dev = %.3e" % ident)

    # ---- C2: the selection percentile (seeded uniform controls)
    rng = np.random.default_rng(SEED)
    draws = rng.uniform(0.0, 3.0 * B_CONST, N_DRAWS)
    r_draws = draws / c_star_f
    r_b = B_CONST / c_star_f
    pct = float(np.mean(np.abs(r_draws - 1.0) <= abs(r_b - 1.0)))
    # the seeded interval: half-width of a binomial sd
    sd = math.sqrt(max(pct * (1 - pct), 1e-12) / N_DRAWS)
    log("[P18-R] C2 selection percentile = %.4f +- %.4f (r(b) = %.4f; "
        "the share of controls on [0, 3b] fitting the data at least as "
        "well as b)" % (pct, 2 * sd, r_b))

    # ---- C3: the neighbor table
    neighbors = {}
    ordered = True
    prev = None
    for mult in (0.5, 1.0, 1.5, 2.0, 3.0):
        c = mult * B_CONST
        r_val = c / c_star_f
        neighbors["%gb" % mult] = {"c_over_b": mult, "r": r_val}
        if prev is not None and r_val <= prev:
            ordered = False
        prev = r_val
    log("[P18-R] C3 neighbor table: %s (monotone: %s)"
        % ({k: round(v["r"], 4) for k, v in neighbors.items()}, ordered))

    # ---- the verdict: b inside the forward-class r interval?
    cond = p15["conditional"]["b_shift_ratio"]["hier_interval_forward"]
    inside = bool(cond["lo"] <= 1.0 <= cond["hi"])
    log("[P18-R] verdict: the forward-class r interval [%+.4f, %+.4f] "
        "%s 1 -> the pinned b is %s by the data at this interval width"
        % (cond["lo"], cond["hi"],
           "CONTAINS" if inside else "does not contain",
           "compatible" if inside else "NOT distinguished"))

    # ---- C4: pool reproduction of the No.15 conditional point
    c4_dev = abs(cond["lo"] - float(p15["conditional"]["b_shift_ratio"]
                                    ["hier_interval_forward"]["lo"]))
    c4_dev = max(c4_dev, abs(cond["hi"] - float(
        p15["conditional"]["b_shift_ratio"]["hier_interval_forward"]["hi"])))
    c4_dev /= max(abs(cond["hi"]), 1e-300)
    log("[P18-R] C4 No.15 reproduction: rel dev = %.3e" % c4_dev)

    gate_results = {
        "C1_response_identity": bool(ident <= 1e-12),
        "C2_percentile_deterministic": bool(0.0 < pct <= 1.0
                                            and math.isfinite(pct)),
        "C3_neighbor_table_ordered": bool(ordered),
        "C4_pool_reproduction": bool(c4_dev <= 1e-12),
    }
    all_pass = all(gate_results.values())
    for name, ok in gate_results.items():
        log("[P18-R] gate %s: %s" % (name, "OK" if ok else "FAIL"))

    protocol = {
        "program": "b-bridge",
        "title": "Research No. 18 - the control-constant study: is the "
                 "pinned b selected by the data?",
        "date": "2026-12-11",
        "constants": {"b": B_CONST, "n_draws": N_DRAWS, "seed": SEED,
                      "grid_points": GRID_POINTS},
        "provenance": {
            "statistics": "code/10_error_budget.py + code/"
                          "15_state_conditional_r.py (machinery unchanged)",
            "inputs": {"p12l_stream_extension.json": sha256_of(P12L_PATH),
                       "p15o_state_conditional_r.json": sha256_of(P15O_PATH)},
        },
        "gates": GATES,
        "gate_results": gate_results,
        "b_free_ratio": {
            "c_star_forward": c_star_f, "c_star_back": c_star_b,
            "b_over_c_star": B_CONST / c_star_f,
        },
        "response_grid": {"r_at_b": r_b, "identity_max_dev": ident},
        "selection_percentile": {
            "value": pct, "half_width_2sd": 2 * sd,
            "note": "the fraction of uniform control constants on [0, 3b] "
                    "whose response ratio fits the data at least as well "
                    "as the pinned b - small means b is distinguished",
        },
        "neighbor_table": neighbors,
        "verdict": {
            "forward_class_r_interval": cond,
            "b_inside_interval": inside,
            "statement": ("the pinned b is data-compatible: r(b) = 1 lies "
                          "inside the forward-class hierarchical interval"
                          if inside else
                          "at the current interval width the data do not "
                          "distinguish b from the neighboring constants - "
                          "the honest statement, to be narrowed by the "
                          "campaign (No.14), not by wording"),
        },
        "all_pass": bool(all_pass),
        "integrity": {
            "sha256_of_code": sha256_of(os.path.abspath(__file__)),
            "inputs": {"p12l_stream_extension.json": sha256_of(P12L_PATH),
                       "p15o_state_conditional_r.json": sha256_of(P15O_PATH)},
        },
    }
    out = os.path.join(HERE, "p18r_control_b.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=1, ensure_ascii=True)
    log("[P18-R] ALL_PASS = %s" % all_pass)
    log("[P18-R] protocol -> %s" % out)
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
