#!/usr/bin/env python3
"""bb - the command-line face of the b-bridge module.

    bb list                  the study table with the verification state
    bb show <n|key>          one study in full
    bb verify                registry + gates + manifest + claims
    bb claims                the documentation drift check
    bb calc <mode> [args]    the calculators (cs, ck, kappa, share, curve,
                             balance, dynamic, shift)
    bb export                rebuild web/data/bundle.json
    bb manifest [--build]    build / verify MANIFEST.sha256
    bb selftest              the engine self-tests
    bb cache                 the DNS snapshot cache state

The CLI is the management surface of the module: every number it prints
comes from a pinned protocol or from engine/bb_core.py.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import bb_claims          # noqa: E402
import bb_core            # noqa: E402
import bb_export          # noqa: E402
import bb_manifest        # noqa: E402
import bb_registry        # noqa: E402


def _fmt(v, digits=6):
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        if v == 0:
            return "0"
        if abs(v) < 1e-3 or abs(v) >= 1e5:
            return f"{v:.{digits}e}"
        return f"{v:.{digits}g}"
    if isinstance(v, list):
        return "[" + ", ".join(_fmt(x, digits) for x in v) + "]"
    return str(v)


def cmd_list(args):
    st = bb_registry.state()
    print(f"module: research_b_bridge   studies: {st['n_studies']}   "
          f"gates: {st['n_gates_pass']}/{st['n_gates']} pass")
    for s in st["studies"]:
        flag = "PASS" if s["all_pass"] else "FAIL"
        issues = f"  ({len(s['issues'])} issues)" if s["issues"] else ""
        print(f"  No.{s['no']:<3d} {s['key']:<28s} {flag}  "
              f"{len(s['gates'])} gates{issues}")
        print(f"        {s.get('title_en', '')}")
    if st["issues"]:
        print("issues:")
        for no, issue in st["issues"]:
            print(f"  No.{no}: {issue}")
    return 0 if all(s["all_pass"] for s in st["studies"]) else 1


def cmd_show(args):
    st = bb_registry.state()
    target = args.study.lower()
    for s in st["studies"]:
        if target in (str(s["no"]), s["key"].lower()):
            print(f"No.{s['no']} - {s.get('title_en', '')}")
            print(f"program : {s.get('program')}")
            print(f"date    : {s.get('date')}")
            print(f"script  : {s.get('script')}")
            print(f"all_pass: {s.get('all_pass')}")
            print("gates:")
            for g in s["gates"]:
                print(f"   {'PASS' if g['pass'] else 'FAIL'}  {g['name']:<42s} "
                      f"threshold {_fmt(g['threshold'])}")
            proto = s.get("protocol", {})
            hl = bb_export.highlights_for(s["key"], proto)
            if hl:
                print("highlights:")
                for h in hl:
                    print(f"   {h['label']:<44s} {_fmt(h['value']):<14s} {h.get('note','')}")
            return 0
    print(f"no study matches {args.study!r}")
    return 2


def cmd_verify(args):
    st = bb_registry.state()
    print(f"studies: {st['n_studies_pass']}/{st['n_studies']} pass"
          + (f" ({st['n_filed']} filed: "
             + ", ".join("No.%d %s" % f for f in st["filed"]) + ")"
             if st.get("n_filed") else ""))
    print(f"gates  : {st['n_gates_pass']}/{st['n_gates']} pass")
    if st["issues"]:
        for no, issue in st["issues"]:
            print(f"  ISSUE No.{no}: {issue}")
    else:
        print("  schema: all protocols valid")
    mf = bb_manifest.verify(ROOT)
    print(f"manifest: {mf['checked']} files checked, "
          f"{len(mf['mismatched'])} mismatched, {len(mf['missing'])} missing, "
          f"{len(mf['unlisted'])} unlisted")
    for rel in mf["mismatched"][:20]:
        print(f"  MISMATCH {rel}")
    cl = bb_claims.verify()
    print(f"claims  : {cl['n_ok']}/{cl['n_claims']} verified, "
          f"{cl['n_drift']} drifted, {cl['n_missing']} missing")
    for r in cl["results"]:
        if r["status"] != "OK":
            print(f"  {r['status']} {r['id']} ({r['doc']}): "
                  f"expected {_fmt(r['expected'])} got {_fmt(r.get('actual'))}")
    ok = (not st["issues"] and mf["ok"] and cl["n_drift"] == 0
          and cl["n_missing"] == 0
          and st["n_studies_pass"] + st.get("n_filed", 0) == st["n_studies"])
    print("VERIFY:", "OK" if ok else "ATTENTION")
    return 0 if ok else 1


def cmd_claims(args):
    cl = bb_claims.verify()
    for r in cl["results"]:
        print(f"{r['status']:<7s} {r['id']:<34s} {r['doc']:<14s} "
              f"expected {_fmt(r['expected']):<14s} actual {_fmt(r.get('actual'))}")
    print(f"{cl['n_ok']}/{cl['n_claims']} claims verified")
    return 0 if cl["n_drift"] == 0 and cl["n_missing"] == 0 else 1


def cmd_calc(args):
    mode = args.mode
    if mode == "cs":
        ck = args.ck if args.ck is not None else bb_core.CK_PRIOR
        kap = args.kappa if args.kappa is not None else 1.0
        print(f"C_s(sharp)    = {bb_core.master_cs(ck, kap, 'sharp'):.6f}")
        print(f"C_s(gaussian) = {bb_core.master_cs(ck, kap, 'gaussian'):.6f}")
        print(f"C_s(box)      = {bb_core.master_cs(ck, kap, 'box'):.6f}")
        print(f"Route A C_s^2 = {bb_core.route_a_cs2(ck, kap):.6e}")
    elif mode == "ck":
        kap = args.kappa if args.kappa is not None else bb_core.kappa_s_gaussian()
        cs2 = args.cs2 if args.cs2 is not None else 1.0 / (3.141592653589793 ** 2)
        print(f"C_K implied by (kappa_S={kap}, C_s^2={cs2:.6e}) = "
              f"{bb_core.ck_implied(kap, cs2):.6f}")
    elif mode == "kappa":
        print(f"kappa_S (Gaussian, exact) = {bb_core.kappa_s_gaussian():.9f}")
        print(f"kappa_S (Gaussian, MC)    = see data/p1a_kappa_audit.json")
    elif mode == "share":
        print(f"share = C_s^B / C_s^A = "
              f"{bb_core.route_share(args.cs2_b, args.cs2_a):.6f}")
    elif mode == "balance":
        print(f"s* = {bb_core.balance_angle(args.b0, args.beta1):.6f}")
    elif mode == "curve":
        import numpy as np
        c = bb_core.two_route_curve(np.linspace(-0.9, 0.9, 37), args.b0,
                                    args.beta1)
        for s, cs, ck in zip(c["s"], c["cs_routeB"], c["ck_implied"]):
            print(f"  s={s:+.3f}  C_s^B={cs:.6f}  C_K_implied={ck:.4f}")
    elif mode == "dynamic":
        print(f"dC = (A1 D - A D1)/D^2 = "
              f"{bb_core.dynamic_insertion(args.a1, args.d1, args.a, args.d):.6e}")
    elif mode == "shift":
        print(f"dC_s^2 = b N1/(Delta^2 <|Sbar|^3>) = "
              f"{bb_core.cs2_shift_from_b(args.n1, args.delta, args.s3):.6e}")
    else:
        print("unknown mode", mode)
        return 2
    return 0


def cmd_export(args):
    res = bb_export.build_bundle()
    b = res["bundle"]
    print(f"exported {res['path']}")
    print(f"  studies: {b['meta']['n_studies']}   "
          f"gates: {b['meta']['n_gates_pass']}/{b['meta']['n_gates']}   "
          f"figures: {len(b['figures'])}   glossary terms: {len(b['glossary'])}")
    return 0


def cmd_manifest(args):
    if args.build:
        out = bb_manifest.build(ROOT)
        print(f"manifest written: {out}")
        return 0
    mf = bb_manifest.verify(ROOT)
    print(f"manifest: {mf['checked']} files, {len(mf['mismatched'])} mismatched, "
          f"{len(mf['missing'])} missing, {len(mf['unlisted'])} unlisted")
    for rel in mf["mismatched"][:20]:
        print(f"  MISMATCH {rel}")
    for rel in mf["missing"][:20]:
        print(f"  MISSING  {rel}")
    return 0 if mf["ok"] else 1


def cmd_selftest(args):
    import selftest
    return selftest.run()


def cmd_cache(args):
    cache_dir = os.path.join(ROOT, "cache")
    if not os.path.isdir(cache_dir):
        print("no cache directory")
        return 0
    for name in sorted(os.listdir(cache_dir)):
        full = os.path.join(cache_dir, name)
        print(f"  {name}  {os.path.getsize(full)/1e6:.1f} MB")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="bb", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("list").set_defaults(func=cmd_list)
    sp = sub.add_parser("show")
    sp.add_argument("study")
    sp.set_defaults(func=cmd_show)
    sub.add_parser("verify").set_defaults(func=cmd_verify)
    sub.add_parser("claims").set_defaults(func=cmd_claims)

    sp = sub.add_parser("calc")
    sp.add_argument("mode", choices=["cs", "ck", "kappa", "share", "balance",
                                     "curve", "dynamic", "shift"])
    sp.add_argument("--ck", type=float, default=None)
    sp.add_argument("--kappa", type=float, default=None)
    sp.add_argument("--cs2", type=float, default=None)
    sp.add_argument("--cs2-b", dest="cs2_b", type=float, default=1.0)
    sp.add_argument("--cs2-a", dest="cs2_a", type=float, default=1.0)
    sp.add_argument("--b0", type=float, default=0.03)
    sp.add_argument("--beta1", type=float, default=0.05)
    sp.add_argument("--a", type=float, default=1.0)
    sp.add_argument("--d", type=float, default=1.0)
    sp.add_argument("--a1", type=float, default=0.1)
    sp.add_argument("--d1", type=float, default=0.1)
    sp.add_argument("--n1", type=float, default=0.0045)
    sp.add_argument("--delta", type=float, default=0.5235987755982988)
    sp.add_argument("--s3", type=float, default=0.9)
    sp.set_defaults(func=cmd_calc)

    sub.add_parser("export").set_defaults(func=cmd_export)
    sp = sub.add_parser("manifest")
    sp.add_argument("--build", action="store_true")
    sp.set_defaults(func=cmd_manifest)
    sub.add_parser("selftest").set_defaults(func=cmd_selftest)
    sub.add_parser("cache").set_defaults(func=cmd_cache)

    args = p.parse_args(argv)
    if not getattr(args, "func", None):
        p.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

