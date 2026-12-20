#!/usr/bin/env python3
"""Phase-Gyre Atlas — protocol reproduction runner.

Usage:  python3 rerun_engine.py P28|P29|P30|P31|P32|P33|P34|all

Assembles an upstream-style scratch code directory from byte-identical
copies of the RU engines + the pinned bridge dependencies, then runs the
requested engine with BB_OUT_DATA / --out-dir pointing into

    /home/user/phase-gyre-audit/reproduced/

Nothing in the cloned repo is modified.  Logs go to reproduced/logs/.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time

REPO = "/home/user/navier-stokes-b"
ATLAS = os.path.join(REPO, "phase-gyre-atlas")
BRIDGE = os.path.join(REPO, "research_col_smar", "research_b_bridge", "code")
AUDIT = "/home/user/phase-gyre-audit"
SCRATCH = os.path.join(AUDIT, "scratch")
UPSTREAM = os.path.join(SCRATCH, "upstream_code")
SHARED_OUT = os.path.join(AUDIT, "reproduced", "upstream_out")
LOGS = os.path.join(AUDIT, "reproduced", "logs")

ENGINE_FILES = [
    (os.path.join(ATLAS, "Phases/RU/P28/code/28_response_spectrum.py"), "28_response_spectrum.py"),
    (os.path.join(ATLAS, "Phases/RU/P29/code/29_torsion_track.py"), "29_torsion_track.py"),
    (os.path.join(ATLAS, "Phases/RU/P30/code/30_dns_response_spectrum.py"), "30_dns_response_spectrum.py"),
    (os.path.join(ATLAS, "Phases/RU/P31/code/31_transport_audit.py"), "31_transport_audit.py"),
    (os.path.join(ATLAS, "Phases/RU/P32/code/32_dynamic_brake.py"), "32_dynamic_brake.py"),
]
BRIDGE_FILES = [
    "02_b_response_experiment.py",
    "p4_dns_les.py",
    "26_lemniscate_track.py",
    "sk_core.py",
    "sk_core_kappa.py",
]


def assemble():
    os.makedirs(UPSTREAM, exist_ok=True)
    os.makedirs(SHARED_OUT, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    for src, name in ENGINE_FILES:
        dst = os.path.join(UPSTREAM, name)
        shutil.copyfile(src, dst)
    for name in BRIDGE_FILES:
        shutil.copyfile(os.path.join(BRIDGE, name), os.path.join(UPSTREAM, name))


def run(cmd, cwd, log_name, env_extra=None):
    env = dict(os.environ)
    env["MPLBACKEND"] = "Agg"
    env["BB_OUT_DATA"] = SHARED_OUT
    if env_extra:
        env.update(env_extra)
    log_path = os.path.join(LOGS, log_name)
    t0 = time.time()
    with open(log_path, "w") as lf:
        proc = subprocess.run(cmd, cwd=cwd, env=env, stdout=lf,
                              stderr=subprocess.STDOUT)
    dt = time.time() - t0
    tail = open(log_path).read().splitlines()[-3:]
    print(f"[{log_name}] rc={proc.returncode}  {dt:.1f}s")
    for line in tail:
        print("   |", line)
    return proc.returncode


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    plates = ["P28", "P29", "P30", "P31", "P32", "P33", "P34"] if which == "all" else [which]
    assemble()
    py = sys.executable
    rc = 0
    for plate in plates:
        if plate == "P28":
            rc |= run([py, os.path.join(UPSTREAM, "28_response_spectrum.py")],
                      UPSTREAM, "P28.log")
        elif plate == "P29":
            rc |= run([py, os.path.join(UPSTREAM, "29_torsion_track.py")],
                      UPSTREAM, "P29.log")
        elif plate == "P30":
            rc |= run([py, os.path.join(UPSTREAM, "30_dns_response_spectrum.py")],
                      UPSTREAM, "P30.log")
        elif plate == "P31":
            rc |= run([py, os.path.join(UPSTREAM, "31_transport_audit.py")],
                      UPSTREAM, "P31.log")
        elif plate == "P32":
            rc |= run([py, os.path.join(UPSTREAM, "32_dynamic_brake.py")],
                      UPSTREAM, "P32.log")
        elif plate == "P33":
            out = os.path.join(AUDIT, "reproduced", "P33EN")
            rc |= run([py, os.path.join(ATLAS, "Phases/EN/P33EN/code/protocolith_plate06_proj_delta.py"),
                       "--out-dir", out], UPSTREAM, "P33.log")
        elif plate == "P34":
            cwd = os.path.join(SCRATCH, "p34run")
            os.makedirs(cwd, exist_ok=True)
            r = run([py, os.path.join(ATLAS, "Phases/EN/P34EN/code/protocolith_plate07_creative_atlas.py")],
                    cwd, "P34.log")
            rc |= r
            if r == 0:
                src = os.path.join(cwd, "artifacts/file_generation/ttl=63d/intermediate/P34EN/results")
                dst = os.path.join(AUDIT, "reproduced", "P34EN")
                os.makedirs(dst, exist_ok=True)
                for fn in os.listdir(src):
                    shutil.copyfile(os.path.join(src, fn), os.path.join(dst, fn))
        else:
            print("unknown plate", plate)
            rc |= 2
    return rc


if __name__ == "__main__":
    sys.exit(main())
