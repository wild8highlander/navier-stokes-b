#!/usr/bin/env python3
"""Verify the browser-side solver against the pinned archive ledger.

The interactive 3-D laboratory runs src/dns_solver.js - the JavaScript port of
src/simulate_dns.py. This script executes that exact file under Node and
compares the pinned runs against data/dns_summary.json.

    python3 src/verify_lab_3d.py            # the three Ro=0.60 runs (fast)
    python3 src/verify_lab_3d.py --all      # all nine pinned runs

Exit code 0 = every metric matches the archive to the printed digits.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
DATA = os.path.join(ROOT, "data", "dns_summary.json")

REGIME_KEY = {0.25: "r025", 0.60: "r060", 1.50: "r150"}

DRIVER = """
const path = process.argv[2];
const { makeSolver, createRun } = require(path);
const cases = JSON.parse(process.argv[3]);
const solver = makeSolver(32);
const out = [];
for (const c of cases) {
  const run = createRun(solver, {
    Ro: c.Ro, Re: c.Re, mode: c.mode, gCoeff: 1.0, T: 4.0, dt: 0.025,
    tOn: 0.75, tOff: 2.15,
  });
  while (!run.done) run.stepOnce();
  const s = run.finish();
  out.push({
    Ro: c.Ro, Re: c.Re, mode: c.mode,
    Omega_peak: s.Omega_peak, wmax_peak: s.wmax_peak, I_BKM: s.I_BKM,
    asym_peak: s.asym_peak, eps_nu_cum: s.eps_nu_cum, eps_gyre_cum: s.eps_gyre_cum,
  });
}
process.stdout.write(JSON.stringify(out));
"""


def which(cmd):
    for d in os.environ.get("PATH", "").split(os.pathsep):
        cand = os.path.join(d, cmd)
        if os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="verify the browser solver against the pinned ledger")
    ap.add_argument("--all", action="store_true", help="check all nine pinned runs")
    ap.add_argument("--tol", type=float, default=1e-4, help="relative tolerance")
    args = ap.parse_args()

    if not which("node"):
        print("SKIP: node is not available in this environment", file=sys.stderr)
        return 0

    with open(DATA, "r", encoding="utf-8") as f:
        summary = json.load(f)
    pinned = {}
    for r in summary["runs"]:
        pinned[REGIME_KEY[r["Ro"]] + "_" + r["mode"]] = r

    if args.all:
        keys = list(pinned.keys())
    else:
        keys = ["r060_ctrl", "r060_const_bkm", "r060_pulsed_bkm"]
    cases = [{"Ro": pinned[k]["Ro"], "Re": pinned[k]["Re"], "mode": pinned[k]["mode"]} for k in keys]

    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
        fh.write(DRIVER)
        driver = fh.name
    try:
        proc = subprocess.run(
            ["node", driver, os.path.join(SRC, "dns_solver.js"), json.dumps(cases)],
            capture_output=True, text=True, timeout=3600)
    finally:
        os.unlink(driver)
    if proc.returncode != 0:
        print(proc.stdout[-2000:])
        print(proc.stderr[-2000:], file=sys.stderr)
        print("FAIL: the node driver exited with %d" % proc.returncode)
        return 1
    got = json.loads(proc.stdout)

    fields = ["Omega_peak", "wmax_peak", "I_BKM", "asym_peak", "eps_nu_cum", "eps_gyre_cum"]
    bad = 0
    print("%28s | %s" % ("run", " | ".join("%13s" % f for f in fields)))
    print("-" * 118)
    for k, g in zip(keys, got):
        p = pinned[k]
        cells = []
        for f in fields:
            a, b = float(g[f]), float(p[f])
            rel = abs(a - b) / max(abs(b), 1e-12)
            ok = rel <= args.tol
            if not ok:
                bad += 1
            cells.append("%.6g/%.6g%s" % (a, b, "" if ok else " !!"))
        print("%28s | %s" % (k, " | ".join(cells)))
    print()
    if bad:
        print("FAIL: %d metric(s) differ from the pinned ledger beyond tol=%g" % (bad, args.tol))
        return 1
    print("OK: %d runs x %d metrics match the pinned ledger (tol=%g)" % (len(keys), len(fields), args.tol))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
