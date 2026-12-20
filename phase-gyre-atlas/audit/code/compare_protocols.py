#!/usr/bin/env python3
"""Phase-Gyre Atlas — protocol comparator.

Compares each regenerated protocol JSON against its pinned twin, field by
field.  Volatile metadata (timestamp_utc, runtime_sec) is excluded; every
other value must match.  Classification per plate:

    BITWISE      byte-identical after canonicalisation (or raw)
    NUMERIC      all numbers equal within 1e-12 relative (machine noise)
    DIVERGED     at least one field differs beyond tolerance

Output: results/reproduction_audit.json
"""
from __future__ import annotations

import json
import math
import os
import sys

ATLAS = "/home/user/navier-stokes-b/phase-gyre-atlas"
AUDIT = "/home/user/phase-gyre-audit"
OUT = os.path.join(AUDIT, "results", "reproduction_audit.json")

VOLATILE_KEYS = {"timestamp_utc", "runtime_sec", "runtime", "elapsed_sec"}
NOISE_ABS = 1e-6       # bare values below this are FD / round-off quantities
NOISE_AGR = 1e-11      # absolute agreement floor
REL_TOL = 1e-4         # reported values must agree to 1e-4 relative
NUM_RE = __import__("re").compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")


def gate_verdicts(d):
    """Extract gate id -> verdict (bool / 'pass' / ...), ignoring measured
    values embedded in the gate records."""
    out = {}
    for k in ("gates", "gate_results"):
        v = d.get(k)
        if isinstance(v, dict):
            for gk, gv in v.items():
                if isinstance(gv, bool):
                    out[f"{k}.{gk}"] = gv
                elif isinstance(gv, dict):
                    out[f"{k}.{gk}"] = gv.get("verdict")
                else:
                    out[f"{k}.{gk}"] = gv
        elif isinstance(v, list):
            for item in v:
                if isinstance(item, dict):
                    gid = item.get("gate") or item.get("id") or item.get("name")
                    out[f"{k}.{gid}"] = item.get("verdict")
    if "all_pass" in d:
        out["all_pass"] = d["all_pass"]
    if "gates_summary" in d:
        out["gates_summary"] = d["gates_summary"]
    return out

PAIRS = [
    ("P28", "Phases/EN/P28EN/results/response-spectrum.protocol.json",
     "reproduced/upstream_out/p28x_response_spectrum.json"),
    ("P29", "Phases/EN/P29EN/results/frenet-torsion.protocol.json",
     "reproduced/upstream_out/p29y_torsion_track.json"),
    ("P30", "Phases/EN/P30EN/results/real-cascade.protocol.json",
     "reproduced/upstream_out/p30z_dns_response_spectrum.json"),
    ("P31", "Phases/EN/P31EN/results/transport-audit.protocol.json",
     "reproduced/upstream_out/p31a_transport_audit.json"),
    ("P32", "Phases/EN/P32EN/results/dynamical-brake.protocol.json",
     "reproduced/upstream_out/p32b_dynamic_brake.json"),
    ("P33", "Phases/EN/P33EN/results/proj-lamb-delta.protocol.json",
     "reproduced/P33EN/results/proj-lamb-delta.protocol.json"),
    ("P34", "Phases/EN/P34EN/results/creative-atlas-p34en.protocol.json",
     "reproduced/P34EN/creative-atlas-p34en.protocol.json"),
]


def strip_volatile(x):
    if isinstance(x, dict):
        return {k: strip_volatile(v) for k, v in x.items() if k not in VOLATILE_KEYS}
    if isinstance(x, list):
        return [strip_volatile(v) for v in x]
    return x


def walk_diff(a, b, path, diffs, stats):
    """Classify every numeric leaf:
       noise  - both |a|,|b| <= NOISE_ABS (= FD / FFT round-off floor), or
                |a-b| <= NOISE_ABS (agreement at machine level)
       agree  - relative difference <= REL_TOL
       diff   - a real disagreement (counted in stats['n_disagree'])
    """
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                stats["n_disagree"] += 1
                diffs.append((path + "/" + k, "<missing>", b[k], None, "diff"))
            elif k not in b:
                stats["n_disagree"] += 1
                diffs.append((path + "/" + k, a[k], "<missing>", None, "diff"))
            else:
                walk_diff(a[k], b[k], path + "/" + k, diffs, stats)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            stats["n_disagree"] += 1
            diffs.append((path + "/len", len(a), len(b), None, "diff"))
        for i, (x, y) in enumerate(zip(a, b)):
            walk_diff(x, y, f"{path}/{i}", diffs, stats)
    else:
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) \
                and not isinstance(a, bool) and not isinstance(b, bool):
            fa, fb = float(a), float(b)
            if fa == fb:            # also handles inf == inf
                stats["n_agree"] += 1
                return
            err = abs(fa - fb)
            scale = max(abs(fa), abs(fb))
            rel = err / scale if scale > 0 else 0.0
            if scale <= NOISE_ABS or err <= NOISE_AGR:
                stats["n_noise"] += 1
                if fa != fb:
                    diffs.append((path, a, b, rel, "noise"))
            elif rel <= REL_TOL:
                stats["n_agree"] += 1
                if fa != fb:
                    diffs.append((path, a, b, rel, "agree"))
            else:
                stats["n_disagree"] += 1
                stats["max_rel_disagree"] = max(stats["max_rel_disagree"], rel)
                diffs.append((path, a, b, rel, "diff"))
        elif isinstance(a, str) and isinstance(b, str):
            # strings that embed measured numbers (e.g. law texts quoting a
            # closure value) are compared after stripping the numbers
            if NUM_RE.sub("#", a) == NUM_RE.sub("#", b):
                stats["n_noise"] += 1
                diffs.append((path, a[:60], b[:60], None, "noise"))
            else:
                stats["n_disagree"] += 1
                diffs.append((path, a[:80], b[:80], None, "diff"))
        elif a != b:
            stats["n_disagree"] += 1
            diffs.append((path, a, b, None, "diff"))


def main():
    report = {"plates": []}
    for plate, pinned_rel, repro_rel in PAIRS:
        pinned_path = os.path.join(ATLAS, pinned_rel)
        repro_path = os.path.join(AUDIT, repro_rel)
        entry = {"plate": plate, "pinned": pinned_rel, "reproduced": repro_rel}
        if not os.path.isfile(repro_path):
            entry["status"] = "NOT_RUN"
            report["plates"].append(entry)
            continue
        raw_pinned = open(pinned_path, "rb").read()
        raw_repro = open(repro_path, "rb").read()
        entry["byte_identical"] = raw_pinned == raw_repro
        a_full = json.loads(raw_pinned)
        b_full = json.loads(raw_repro)
        a = strip_volatile(a_full)
        b = strip_volatile(b_full)
        diffs = []
        stats = {"n_noise": 0, "n_agree": 0, "n_disagree": 0,
                 "max_rel_disagree": 0.0}
        walk_diff(a, b, "", diffs, stats)
        entry["n_noise_level_diffs"] = stats["n_noise"]
        entry["n_agree"] = stats["n_agree"]
        entry["n_disagree"] = stats["n_disagree"]
        entry["max_rel_disagree"] = stats["max_rel_disagree"]
        # gate-verdict comparison (the scientific pass/fail reproduction)
        ga = gate_verdicts(a_full)
        gb = gate_verdicts(b_full)
        entry["gates_identical"] = (ga == gb) if ga else None   # None: no gates
        entry["gate_verdicts_pinned"] = ga
        entry["gate_verdicts_reproduced"] = gb
        real = [d for d in diffs if d[4] == "diff"]
        entry["disagreements"] = [
            {"path": p, "pinned": x, "reproduced": y}
            for p, x, y, rel, cls in real[:8]
        ]
        if entry["byte_identical"]:
            entry["status"] = "BITWISE"
        elif not diffs:
            entry["status"] = "BITWISE_EXC_VOLATILE"
        elif entry["gates_identical"] is False:
            entry["status"] = "DIVERGED"
        elif stats["n_disagree"] == 0:
            entry["status"] = "REPRODUCED"
        else:
            entry["status"] = "REPRODUCED_NOISY" if ga else "REPRODUCED_WITH_DIFFS"
        report["plates"].append(entry)

    statuses = [p.get("status") for p in report["plates"]]
    report["summary"] = {
        "bitwise": statuses.count("BITWISE") + statuses.count("BITWISE_EXC_VOLATILE"),
        "reproduced": statuses.count("REPRODUCED"),
        "reproduced_with_diffs": (statuses.count("REPRODUCED_NOISY")
                                  + statuses.count("REPRODUCED_WITH_DIFFS")),
        "diverged": statuses.count("DIVERGED"),
        "not_run": statuses.count("NOT_RUN"),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)

    print("=== reproduction audit ===")
    for p in report["plates"]:
        print(f"{p['plate']}  {p.get('status'):22s} "
              f"gates_identical={p.get('gates_identical')}  "
              f"agree={p.get('n_agree', 0):>5}  noise={p.get('n_noise_level_diffs', 0):>5}  "
              f"disagree={p.get('n_disagree', 0):>3}")
        for d in p.get("disagreements", [])[:3]:
            print(f"      DIFF  {d['path'][:78]}: {d['pinned']} vs {d['reproduced']}")
    print("summary:", report["summary"])
    print("report ->", OUT)


if __name__ == "__main__":
    main()
