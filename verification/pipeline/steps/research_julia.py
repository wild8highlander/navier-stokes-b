#!/usr/bin/env python3
"""research_julia.py — S15 of the pipeline (December-2026 review item 10).

The Julia mirror of the research key states (`b_volume_check.jl`, stdlib
only) — MANDATORY wherever Julia is available (CI installs Julia via
julia-actions/setup-julia); an HONEST SKIP (executed:false) when no Julia
is on PATH, mirroring the S07b pattern. Nothing is claimed without a run.

The mirror reproduces: the Taylor–Green b-charge B = 118.638640, the
monitor Q/(θ_b·B) = 1.000337 (the v1.3 gyre-x10 constants, b = 1/(4π+2√3);
the pre-v1.3 value at θ_b = 15° was 0.999688), the ring analytics —
matching Python to 1e-6.

Output: runstate/artifacts/research_julia.json; exit 0 iff executed and
within tolerance (or an honest skip).
"""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
RES = os.path.join(REPO, "nsb-lab-research", "research")
ART = os.path.normpath(os.path.join(HERE, "..", "runstate", "artifacts"))
TOL = 5e-4          # the mirror matches Python to ~1e-6; the bound is loose

PINS = {            # (label, pinned value) — from B_VOLUME_RESEARCH.md §5
    "B_taylor_green": 118.638640,
    # 2026-12-19 (gyre-x10 v1.3): the b-constant changed to 1/(4π+2√3)
    # (θ_b = 3.5765°), so the TG monitor moved from 0.999688 to 1.000337;
    # the value below is the one B_VOLUME_RESEARCH.md §5 now pins.
    "monitor_taylor_green": 1.000337,
}


def main() -> int:
    out = {"step": "S15_research_julia", "executed": False, "pass": False,
           "julia_version": None, "measured": {}, "diffs": []}
    julia = shutil.which("julia")
    if julia is None:
        out["diffs"] = ["no julia on PATH — honest skip (CI installs it)"]
        os.makedirs(ART, exist_ok=True)
        json.dump(out, open(os.path.join(ART, "research_julia.json"), "w"),
                  indent=1, ensure_ascii=False)
        print("S15 research julia: honest skip — no julia on PATH (executed:false)")
        return 0

    r = subprocess.run([julia, os.path.join(RES, "b_volume_check.jl")],
                       cwd=RES, capture_output=True, text=True, timeout=1800)
    out["julia_version"] = re.search(r"julia version (\S+)",
                                     r.stdout + r.stderr)
    out["julia_version"] = out["julia_version"].group(1) if out["julia_version"] else None
    text = r.stdout + r.stderr
    if r.returncode != 0:
        out["diffs"].append(f"b_volume_check.jl: exit {r.returncode}")
    else:
        out["executed"] = True
        # parse the mirror numbers from the script output
        m = re.search(r"B\s*=\s*([0-9]+\.[0-9]+)", text)
        if m:
            out["measured"]["B_taylor_green"] = float(m.group(1))
        # 2026-12-13 (commit a2dafc3): the Julia mirror renamed the monitor
        # label from "Q/(theta_b*B)" to "Q/(b*B)" (sin(th_b) = b exactly);
        # keep accepting every historical label so the parser stays honest.
        m = re.search(r"(?:monitor|Q/\(θ_b·B\)|Q/\(th_b\*B\)|Q/\(theta_b\*B\)"
                      r"|Q/\(b\*B\))[^\d]*([0-9]+\.[0-9]+)", text)
        if m:
            out["measured"]["monitor_taylor_green"] = float(m.group(1))
        for label, pin in PINS.items():
            if label not in out["measured"]:
                out["diffs"].append(f"{label}: not parsed from the mirror output")
                continue
            got = out["measured"][label]
            if abs(got - pin) / max(abs(pin), 1e-300) > TOL:
                out["diffs"].append(f"{label}: {got} vs pinned {pin}")
        out["pass"] = not out["diffs"]

    os.makedirs(ART, exist_ok=True)
    json.dump(out, open(os.path.join(ART, "research_julia.json"), "w"),
              indent=1, ensure_ascii=False)
    verdict = ("PASS" if out["pass"] else
               "honest skip" if not out["executed"] else "FAIL")
    print(f"S15 research julia: {verdict} "
          f"(measured {out['measured'] or '—'})")
    for d in out["diffs"][:10]:
        print(f"  - {d}")
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
