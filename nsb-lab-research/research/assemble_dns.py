#!/usr/bin/env python3
"""Assemble research/summary_dns.json from the DNS experiment JSONs."""
import json
import os
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "/tmp/dns_out"
DST = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "summary_dns.json")


def load(name):
    p = os.path.join(SRC, name)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return None


out = {}
ann = load("exp_annihilate.json")
ann2 = load("exp_annihilate2.json")
x1 = load("x1/exp_xdiff.json")
x2 = load("x2/exp_xdiff.json")
ctrl = load("exp_control.json")
forced = load("exp_forced.json")
if ann:
    out["L_annihilate"] = ann
if ann2:
    out["L_annihilate_headon"] = ann2
if x1:
    out["X_xdiff_d011"] = x1
if x2:
    out["X_xdiff_d0165"] = x2
if ctrl:
    out["L_control"] = ctrl
if forced:
    out["M_forced"] = forced
_loaded = [x for x in (ann, ann2, x1, x2, ctrl, forced) if x is not None]
out["_all_pass"] = all(x.get("pass", False) for x in _loaded) if _loaded else False
out["_blocks_present"] = len(_loaded)
with open(DST, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print(f"summary_dns.json written: blocks={list(out.keys())[:-1]} "
      f"all_pass={out['_all_pass']}")
