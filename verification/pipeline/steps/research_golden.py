#!/usr/bin/env python3
"""research_golden.py — S14 of the pipeline (December-2026 review item 10).

Re-executes the nsb-lab-research experiments T–K (deterministic, seed
20260103) into a temp directory and golden-compares the fresh
summary.json / summary_extension.json against the SHIPPED copies with
tolerances. Numbers: relative tolerance 1e-9 (the runs are deterministic —
in practice the match is exact); strings and structure: exact. The
S_sign regression (the +sin θ_b sign of the flux identity, the December
review item 2) is part of the battery and is compared like every other
number.

Output: runstate/artifacts/research_golden.json; exit 0 iff all checks pass.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
RES = os.path.join(REPO, "nsb-lab-research", "research")
ART = os.path.normpath(os.path.join(HERE, "..", "runstate", "artifacts"))
PY = sys.executable or "python3"
TOL = 1e-9
# the absolute floor for near-zero residuals: values below 1e-9 are numerically
# zero at this repository's measurement scales (every pinned quantity is O(1e-4)
# or larger; the honest error metrics sit at 1e-11..1e-16 and drift in their
# last digits between numpy builds — machine epsilon, not physics)
ABS_TOL = 1e-9


def compare(a, b, path, diffs):
    if path.split(".")[-1] in ("wall_s", "wall", "elapsed_s"):
        return  # machine-dependent wall-clock timing — not part of the physics
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                diffs.append(f"{path}.{k}: missing in the shipped golden")
            elif k not in b:
                diffs.append(f"{path}.{k}: missing in the re-run")
            else:
                compare(a[k], b[k], f"{path}.{k}", diffs)
    elif isinstance(a, list) and isinstance(b, list):
        # element-wise numeric compare: an exact list comparison dies on the
        # last-ULP float drift between numpy builds, which is not physics
        if len(a) != len(b):
            diffs.append(f"{path}: length {len(a)} != {len(b)}")
            return
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{path}[{i}]", diffs)
    elif isinstance(a, bool) or isinstance(b, bool):
        if a != b:
            diffs.append(f"{path}: {a!r} != {b!r}")
    elif (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        denom = max(abs(a), abs(b), 1e-300)
        if abs(a - b) / denom > TOL and max(abs(a), abs(b)) > ABS_TOL:
            diffs.append(f"{path}: {a!r} != {b!r} (rel {abs(a - b) / denom:.2e})")
    elif a != b:
        diffs.append(f"{path}: {a!r} != {b!r}")


def main() -> int:
    out = {"step": "S14_research_golden", "executed": False, "pass": False,
           "runs": {}, "diffs": []}
    tmp = tempfile.mkdtemp(prefix="nsb_research_golden_")
    try:
        if not os.path.isdir(RES):
            out["diffs"].append("nsb-lab-research/research missing")
        else:
            runs = [("base", "b_volume_experiment.py"),
                    ("ext", "b_volume_extension.py"),
                    ("pred", "b_volume_predictions.py")]
            ok_runs = True
            for tag, script in runs:
                cmd = [PY, os.path.join(RES, script), "--lang", "en",
                       "--outdir", os.path.join(tmp, tag)]
                r = subprocess.run(cmd, cwd=RES, capture_output=True,
                                   text=True, timeout=1800)
                tail = (r.stdout or "").strip().splitlines()[-1:]
                out["runs"][script] = {"returncode": r.returncode, "tail": tail}
                if r.returncode != 0:
                    ok_runs = False
                    out["diffs"].append(f"{script}: exit {r.returncode}")
            if ok_runs:
                out["executed"] = True
                for fname, tag in (("summary.json", "base"),
                                   ("summary_extension.json", "ext"),
                                   ("summary_predictions.json", "pred")):
                    shipped = json.load(open(os.path.join(RES, fname),
                                             encoding="utf-8"))
                    fresh = json.load(open(os.path.join(tmp, tag, fname),
                                           encoding="utf-8"))
                    compare(shipped, fresh, fname, out["diffs"])
                out["pass"] = not out["diffs"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    os.makedirs(ART, exist_ok=True)
    json.dump(out, open(os.path.join(ART, "research_golden.json"), "w"),
              indent=1, ensure_ascii=False)
    print(f"S14 research golden: {'PASS' if out['pass'] else 'FAIL'} "
          f"({len(out['diffs'])} diffs)")
    for d in out["diffs"][:10]:
        print(f"  - {d}")
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
