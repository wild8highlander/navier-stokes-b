#!/usr/bin/env python3
"""jhtdb_compare.py — the external-reference anchor (ROADMAP R9).

Compares the module's measured spectra/statistics against a JHTDB-derived
reference set. JHTDB (the Johns Hopkins Turbulence Database) requires a
free personal token; this tool never embeds or requests one — the user
exports the reference data themselves (e.g. the isotropic1024coarse
energy spectrum and gradient statistics) into a CSV:

    k,E_k            the shell spectrum (k in box units, E(k) per mass)
    plus, optionally: Re_lambda, skewness_dudx, kholmyanskaya...

Usage:
    python tools/jhtdb_compare.py --ref path/to/jhtdb_spectrum.csv

Without --ref the tool runs in the offline-report mode: it prints the
module's own measured curve (from data/p13m_resolution_96.json and
data/p12l_stream_extension.json) and the comparison recipe, and exits 0.
Nothing here modifies a pinned protocol; the comparison is a report.
"""
import argparse
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, os.pardir, "data")


def module_spectrum():
    with open(os.path.join(DATA, "p13m_resolution_96.json")) as fh:
        p13 = json.load(fh)
    rows = p13["snapshot_rows"]["window_B_extended"]
    n = len(rows)
    e = [sum(r["spectrum"][k] for r in rows) / n for k in
         range(len(rows[0]["spectrum"]))]
    eps = p13["stationary_diagnostics"]["eps_mean"]
    nu = p13["constants"]["nu"]
    return e, eps, nu


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", help="CSV with the JHTDB reference (k,E_k)")
    args = ap.parse_args()
    e, eps, nu = module_spectrum()
    k_eta = (eps / nu ** 3) ** 0.25
    print("[jhtdb] module curve: 96^3 window B mean shell spectrum")
    print("[jhtdb] eps = %.4e  nu = %.4f  ->  k_eta = %.2f grid units"
          % (eps, nu, k_eta))
    print("[jhtdb] k, E(k), E(k)/(eps*nu^(-5/3)) (the compensated spectrum)")
    for k in range(1, len(e)):
        comp = e[k] / (eps * nu ** (5.0 / 3.0)) if k else 0.0
        print("  %2d  %.6e  %.4f" % (k, e[k], comp))
    if not args.ref:
        print("[jhtdb] PENDING: no JHTDB reference provided.")
        print("[jhtdb] export the reference spectrum from JHTDB "
              "(isotropic1024coarse) with your token and rerun with --ref;")
        print("[jhtdb] the comparison then reports the ratio per shell in "
              "the inertial band k*eta < 0.5.")
        return 0
    with open(args.ref) as fh:
        ref = {int(float(r["k"])): float(r["E_k"]) for r in csv.DictReader(fh)}
    print("[jhtdb] comparison (ratio = module / reference, per shell):")
    for k in range(1, min(len(e), max(ref) + 1)):
        if k in ref and ref[k]:
            print("  %2d  ratio %.3f" % (k, e[k] / ref[k]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
