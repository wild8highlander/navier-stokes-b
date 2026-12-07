#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""map_closure.py — the formalization-map linkage closure.

docs/formalization_map.json promises, for every audit finding, the exact Lean
symbols, the exact machine-check names and the exact evidence numbers that
implement the fix.  This step verifies the promise mechanically:

  * every `lean` symbol resolves to a real declaration in verification/lean4
    (namespace tracking included);
  * every `check` name occurs literally in verification/lean4/
    capture_cycle_check.py (the check exists and is wired);
  * `evidence` entries are satisfied:
      - {"symbol": ..., "value": ...}     — vs the canonical 80-digit ledger;
      - {"artifact": ..., "pointer": ..., "bound": ...} — a JSON pointer into
        an executed artifact with a hard numeric bound;
      - {"equals_artifact": ..., "value": ..., "rel_tol": ...} — the doc
        number must equal the artifact number to the stated precision;
      - {"static": "axiom_audit_unresolved_zero"} — the static Lean audit's
        AxiomAudit reference table must be fully resolved;
      - {"counter": "capture_cycle_check_40_of_0_skipped"} — the counter.

No dangling references: a map entry that names a theorem that does not exist,
or a check that is not wired, fails the run.

Output: runstate/artifacts/map_closure.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lean_static_audit import scan_file, LEAN4  # noqa: E402

REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ART = os.path.normpath(os.path.join(HERE, "..", "runstate", "artifacts"))
MAP = os.path.join(REPO, "verification/lean4/docs/formalization_map.json")
CHECK_PY = os.path.join(REPO, "verification/lean4/capture_cycle_check.py")

FAILS = []
CHECKED = []


def rec(ok, item, detail):
    CHECKED.append({"item": item, "ok": bool(ok), "detail": detail})
    if not ok:
        FAILS.append(f"{item}: {detail}")


def one_ulp(value, literal, scale=1.0):
    from decimal import Decimal
    mant = literal.lower().split("e")[0] if "e" in literal.lower() else literal
    dec = len(mant.split(".")[1]) if "." in mant else 0
    return abs(float(value) * scale - float(literal)) <= 1.01 * 10 ** (-dec)


def build_decl_set():
    decls = set()
    for root, dirs, names in os.walk(LEAN4):
        dirs[:] = [d for d in dirs if d not in (".lake", "assets", "demos")]
        for nm in names:
            if nm.endswith(".lean"):
                _, ds = scan_file(os.path.join(root, nm))
                decls.update(d["full"] for d in ds)
    return decls


def pointer_get(data, pointer):
    cur = data
    for part in pointer.split("/"):
        if isinstance(cur, list):
            cur = cur[int(part)]
        elif isinstance(cur, dict):
            if part not in cur:
                return None, f"pointer '{pointer}' stuck at '{part}'"
            cur = cur[part]
        else:
            return None, f"pointer '{pointer}' descends into a scalar"
    return cur, None


def main():
    if not os.path.exists(MAP):
        print(f"FATAL: {MAP} missing")
        return 1
    mp_doc = json.load(open(MAP, encoding="utf-8"))
    decls = build_decl_set()
    check_src_cache = {CHECK_PY: open(CHECK_PY, encoding="utf-8").read()}

    def check_src_for(rel):
        path = os.path.join(REPO, rel)
        if path not in check_src_cache:
            check_src_cache[path] = open(path, encoding="utf-8").read()
        return check_src_cache[path]
    constants = {c["symbol"]: c["value"] for c in
                 json.load(open(os.path.join(ART, "constants.json"), encoding="utf-8"))["constants"]}
    static = json.load(open(os.path.join(ART, "lean_static.json"), encoding="utf-8"))
    lean_results = json.load(open(os.path.join(REPO, "verification/lean4/results/capture_cycle_lean.json"),
                                  encoding="utf-8"))

    # preload artifacts for evidence pointers
    artifacts = {}
    for rel in {e.get("artifact") for u in mp_doc["units"] for e in u.get("evidence", [])
                if e.get("artifact")}:
        artifacts[rel] = json.load(open(os.path.join(REPO, rel), encoding="utf-8"))

    n_lean = n_checks = n_ev = 0
    for unit in mp_doc["units"]:
        uid = unit["id"]
        for sym in unit.get("lean", []):
            n_lean += 1
            rec(sym in decls, f"{uid}:lean:{sym}",
                "declaration exists" if sym in decls else "NOT FOUND in verification/lean4 sources")
        for chk in unit.get("checks", []):
            n_checks += 1
            src = check_src_for(unit.get("checks_file",
                                         "verification/lean4/capture_cycle_check.py"))
            where = os.path.basename(unit.get("checks_file",
                                              "verification/lean4/capture_cycle_check.py"))
            rec(f'"{chk}"' in src, f"{uid}:check:{chk}",
                f"wired in {where}" if f'"{chk}"' in src
                else f"check name NOT present in {where}")
        for ev in unit.get("evidence", []):
            n_ev += 1
            label = f"{uid}:evidence:{ev.get('symbol') or ev.get('artifact') or ev.get('static') or ev.get('counter')}"
            if "symbol" in ev:
                ok = ev["symbol"] in constants and one_ulp(constants[ev["symbol"]], ev["value"])
                rec(ok, label, f"ledger {constants.get(ev['symbol'], '?')[:24]}... vs pinned {ev['value'][:24]}...")
            elif "artifact" in ev:
                art = artifacts.get(ev["artifact"])
                val, err = pointer_get(art, ev["pointer"]) if art is not None else (None, "artifact missing")
                if err:
                    rec(False, label, err)
                elif "bound" in ev:
                    rec(float(val) < ev["bound"], label, f"{float(val):.3e} < {ev['bound']:.0e}")
                elif "equals" in ev:
                    ok = abs(float(val) - float(ev["equals"])) <= float(val) * ev.get("rel_tol", 1e-6)
                    rec(ok, label, f"artifact {float(val):.6e} vs pinned {ev['equals']:.3e}")
                else:
                    rec(False, label, "evidence entry has neither bound nor equals")
            elif "static" in ev:
                if ev["static"] == "axiom_audit_unresolved_zero":
                    unres = static["axiom_audit_references"]["unresolved"]
                    rec(len(unres) == 0, label,
                        f"AxiomAudit unresolved references: {len(unres)}")
                else:
                    rec(False, label, f"unknown static predicate {ev['static']}")
            elif "counter" in ev:
                if ev["counter"] == "capture_cycle_check_40_of_0_skipped":
                    ok = (lean_results.get("all_ok") is True and lean_results.get("skipped") == 0
                          and lean_results.get("failed") == 0
                          and lean_results.get("passed") == lean_results.get("passed", -1))
                    rec(ok and lean_results["passed"] >= 40, label,
                        f"capture_cycle_check: {lean_results.get('passed')} passed, "
                        f"{lean_results.get('skipped')} skipped")
                else:
                    rec(False, label, f"unknown counter {ev['counter']}")
            else:
                rec(False, label, "empty evidence entry")

    out = {
        "audit": "verification/pipeline/steps/map_closure.py",
        "map": "verification/lean4/docs/formalization_map.json",
        "units": len(mp_doc["units"]),
        "lean_symbols": n_lean,
        "checks_wired": n_checks,
        "evidence_items": n_ev,
        "items_checked": len(CHECKED),
        "failed": len(FAILS),
        "checks": CHECKED,
        "ok": len(FAILS) == 0,
    }
    os.makedirs(ART, exist_ok=True)
    with open(os.path.join(ART, "map_closure.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    for c in CHECKED:
        if not c["ok"]:
            print(f"FAIL  {c['item']}: {c['detail']}")
    print(f"\n{'MAP CLOSURE OK' if not FAILS else 'MAP CLOSURE FAILED'} — "
          f"{len(mp_doc['units'])} units, {n_lean} lean symbols, {n_checks} checks, "
          f"{n_ev} evidence items; {len(FAILS)} failures")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
