#!/usr/bin/env python3
"""Phase-Gyre Atlas — provenance & integrity audit.

Checks, all against the cloned tree at /home/user/navier-stokes-b:

  A1  full-tree SHA-256 vs Catalog/SHA256SUMS.txt
  A2  the 7 pinned protocol hashes quoted in MANIFEST.md
  A3  EN <-> RU protocol pairs are byte-identical
  A4  archive-anchor copies (GYRE_Research) are byte-identical to the plates
  A5  the per-protocol `integrity` self-hashes (sha256_of_code / deps)
  A6  the constants b and theta_b at 50-digit precision vs every pinned value

Output: results/checksum_audit.json (+ a human-readable summary on stdout).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys

ATLAS = "/home/user/navier-stokes-b/phase-gyre-atlas"
REPO = "/home/user/navier-stokes-b"
OUT = "/home/user/phase-gyre-audit/results/checksum_audit.json"

PROTO_PAIRS = [
    ("Phases/EN/P28EN/results/response-spectrum.protocol.json",
     "Phases/RU/P28/results/p28x_response_spectrum.json"),
    ("Phases/EN/P29EN/results/frenet-torsion.protocol.json",
     "Phases/RU/P29/results/p29y_torsion_track.json"),
    ("Phases/EN/P30EN/results/real-cascade.protocol.json",
     "Phases/RU/P30/results/p30z_dns_response_spectrum.json"),
    ("Phases/EN/P31EN/results/transport-audit.protocol.json",
     "Phases/RU/P31/results/p31a_transport_audit.json"),
    ("Phases/EN/P32EN/results/dynamical-brake.protocol.json",
     "Phases/RU/P32/results/p32b_dynamic_brake.json"),
    ("Phases/EN/P33EN/results/proj-lamb-delta.protocol.json",
     "Phases/RU/P33/results/p33c_proj_lamb_delta.json"),
    ("Phases/EN/P34EN/results/creative-atlas-p34en.protocol.json",
     "Phases/RU/P34/results/p34d_creative_atlas.json"),
]

ANCHOR_COPIES = [
    ("GYRE_Research/data/archive_anchor/proj-lamb-delta.protocol.json",
     "Phases/EN/P33EN/results/proj-lamb-delta.protocol.json"),
    ("GYRE_Research/data/archive_anchor/creative-atlas-p34en.protocol.json",
     "Phases/EN/P34EN/results/creative-atlas-p34en.protocol.json"),
]

# candidate engine/dependency files for each integrity key
INTEG_CANDIDATES = {
    "sha256_of_code": [
        "Phases/EN/{p}EN/code/{engine}",
        "Phases/RU/{pru}/code/{engine_ru}",
    ],
}


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel_files(root: str):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in {".git", ".ipynb_checkpoints"}]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            yield os.path.relpath(full, root), full


# ----------------------------------------------------------------- A1
def audit_tree_checksums():
    sums_path = os.path.join(ATLAS, "Catalog", "SHA256SUMS.txt")
    catalog = {}
    with open(sums_path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            digest, path = line.split(None, 1)
            catalog[path.strip()] = digest
    on_disk = {}
    for rel, full in rel_files(ATLAS):
        if rel.replace(os.sep, "/") == "Catalog/SHA256SUMS.txt":
            continue  # the manifest cannot contain its own hash
        on_disk[rel.replace(os.sep, "/")] = sha256_file(full)

    mismatches, missing_disk, extra_disk = [], [], []
    for path, digest in catalog.items():
        if path not in on_disk:
            missing_disk.append(path)
        elif on_disk[path] != digest:
            mismatches.append({"path": path, "catalog": digest, "actual": on_disk[path]})
    for path in on_disk:
        if path not in catalog:
            extra_disk.append(path)
    return {
        "catalog_entries": len(catalog),
        "files_on_disk": len(on_disk),
        "hash_mismatches": mismatches,
        "listed_but_missing_on_disk": missing_disk,
        "on_disk_but_not_listed": sorted(extra_disk),
        "pyc_entries_in_catalog": sorted(p for p in catalog if "__pycache__" in p),
        "pass": not mismatches and not missing_disk and not extra_disk,
    }


# ----------------------------------------------------------------- A2
def audit_manifest_table():
    text = open(os.path.join(ATLAS, "MANIFEST.md"), encoding="utf-8").read()
    rows = re.findall(r"\|\s*`([^`]+\.protocol\.json)`\s*\|\s*`([0-9a-f]{64})`\s*\|", text)
    results = []
    for rel, quoted in rows:
        full = os.path.join(ATLAS, rel)
        actual = sha256_file(full) if os.path.isfile(full) else None
        results.append({"path": rel, "manifest": quoted, "actual": actual,
                        "pass": actual == quoted})
    return {"rows": results, "pass": all(r["pass"] for r in results), "rows_found": len(rows)}


# ----------------------------------------------------------------- A3
def audit_pairs():
    out = []
    for a, b in PROTO_PAIRS:
        ha = sha256_file(os.path.join(ATLAS, a))
        hb = sha256_file(os.path.join(ATLAS, b))
        out.append({"en": a, "ru": b, "sha_en": ha, "sha_ru": hb, "pass": ha == hb})
    return {"pairs": out, "pass": all(r["pass"] for r in out)}


# ----------------------------------------------------------------- A4
def audit_anchors():
    out = []
    for a, b in ANCHOR_COPIES:
        ha = sha256_file(os.path.join(ATLAS, a))
        hb = sha256_file(os.path.join(ATLAS, b))
        out.append({"anchor": a, "plate": b, "sha_anchor": ha, "sha_plate": hb,
                    "pass": ha == hb})
    return {"copies": out, "pass": all(r["pass"] for r in out)}


# ----------------------------------------------------------------- A5
def audit_integrity_chains():
    """Each pinned protocol records sha256 of its own engine and its deps.

    The engine computes the hash of `__file__` at run time, so we look for
    a file anywhere under the repo whose hash matches the pinned value and
    report where it lives (EN engine vs RU engine differ by the path bridge).
    """
    # build a reverse index hash -> [paths] over *.py and *.json under repo
    index = {}
    for dirpath, dirnames, filenames in os.walk(REPO):
        dirnames[:] = [d for d in dirnames if d not in {".git", "__pycache__"}]
        for fn in filenames:
            if not (fn.endswith(".py") or fn.endswith(".json")):
                continue
            full = os.path.join(dirpath, fn)
            try:
                h = sha256_file(full)
            except OSError:
                continue
            index.setdefault(h, []).append(os.path.relpath(full, REPO))

    out = []
    for en_rel, ru_rel in PROTO_PAIRS:
        proto = json.load(open(os.path.join(ATLAS, en_rel)))
        integ = proto.get("integrity", {})
        plate = en_rel.split("/")[1]
        entry = {"plate": plate, "checks": []}
        for key, want in integ.items():
            paths = index.get(want, [])
            entry["checks"].append({
                "key": key, "pinned": want,
                "found_at": paths, "pass": bool(paths),
            })
        out.append(entry)
    allpass = all(c["pass"] for e in out for c in e["checks"])
    return {"plates": out, "pass": allpass}


# ----------------------------------------------------------------- A6
def audit_constants():
    try:
        from mpmath import mp, mpf, asin, pi, sqrt
        mp.dps = 60
        b_exact = 1 / (4 * pi + 2 * sqrt(3))
        th_exact = asin(b_exact)
        b_float = float(b_exact)
        th_float = float(th_exact)
        precision_note = "mpmath 60 dps"
    except Exception:
        b_float = 1.0 / (4 * math.pi + 2 * math.sqrt(3.0))
        th_float = math.asin(b_float)
        precision_note = "IEEE-754 double (mpmath unavailable)"

    pinned_b = 0.06238119412102824
    pinned_th = 0.062421723636155446
    out = {
        "precision": precision_note,
        "b_exact_float": repr(b_float),
        "theta_b_exact_float": repr(th_float),
        "b_pinned": repr(pinned_b),
        "theta_b_pinned": repr(pinned_th),
        "b_abs_err": abs(b_float - pinned_b),
        "theta_b_abs_err": abs(th_float - pinned_th),
    }
    # every protocol that carries constants must carry the same values
    per_proto = []
    for en_rel, _ in PROTO_PAIRS:
        proto = json.load(open(os.path.join(ATLAS, en_rel)))
        blob = json.dumps(proto)
        has_b = repr(pinned_b) in blob or "0.06238119412102824" in blob
        has_th = repr(pinned_th) in blob or "0.062421723636155446" in blob
        per_proto.append({"plate": en_rel.split("/")[1], "has_b": has_b,
                          "has_theta_b": has_th})
    out["per_protocol"] = per_proto
    # tolerance: the pinned doubles may sit 1 ULP off the correctly rounded
    # double of the exact constant; anything within 3 ULP is one value.
    def ulp(x):
        import struct
        hx = struct.unpack("<Q", struct.pack("<d", x))[0]
        return abs(struct.unpack("<d", struct.pack("<Q", hx + 1))[0] - x)
    out["b_err_in_ulp"] = out["b_abs_err"] / ulp(abs(b_float))
    out["theta_b_err_in_ulp"] = out["theta_b_abs_err"] / ulp(abs(th_float))
    out["pass"] = (out["b_err_in_ulp"] <= 3.0 and out["theta_b_err_in_ulp"] <= 3.0
                   and all(p["has_b"] for p in per_proto))
    return out


def main():
    report = {}
    report["A1_tree_checksums"] = audit_tree_checksums()
    report["A2_manifest_table"] = audit_manifest_table()
    report["A3_en_ru_pairs"] = audit_pairs()
    report["A4_archive_anchors"] = audit_anchors()
    report["A5_integrity_chains"] = audit_integrity_chains()
    report["A6_constants"] = audit_constants()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)

    # human summary
    def status(key):
        return "PASS" if report[key].get("pass") else "FAIL"
    print("=== Phase-Gyre Atlas — provenance audit ===")
    for k in ["A1_tree_checksums", "A2_manifest_table", "A3_en_ru_pairs",
              "A4_archive_anchors", "A5_integrity_chains", "A6_constants"]:
        print(f"{k:28s} {status(k)}")
    a1 = report["A1_tree_checksums"]
    print(f"  A1: {a1['catalog_entries']} catalog entries, "
          f"{len(a1['hash_mismatches'])} mismatches, "
          f"{len(a1['listed_but_missing_on_disk'])} missing, "
          f"{len(a1['on_disk_but_not_listed'])} extra")
    for m in a1["hash_mismatches"][:10]:
        print("   mismatch:", m["path"])
    for m in a1["on_disk_but_not_listed"][:10]:
        print("   extra:", m)
    a5 = report["A5_integrity_chains"]
    for e in a5["plates"]:
        bad = [c for c in e["checks"] if not c["pass"]]
        print(f"  A5 {e['plate']}: {len(e['checks'])-len(bad)}/{len(e['checks'])} integrity hashes located")
        for c in bad:
            print("     NOT FOUND:", c["key"], c["pinned"][:16], "…")
    a6 = report["A6_constants"]
    print(f"  A6: b err={a6['b_abs_err']:.3e}, theta_b err={a6['theta_b_abs_err']:.3e} ({a6['precision']})")
    print(f"report -> {OUT}")
    return 0 if all(report[k].get("pass") for k in report) else 1


if __name__ == "__main__":
    sys.exit(main())
