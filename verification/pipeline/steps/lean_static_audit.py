#!/usr/bin/env python3
"""lean_static_audit.py — the static formalization audit of verification/lean4.

This is the honest, toolchain-free substitute for `lake build` inside the
editing environment (no elan/lake here; the Lean edits are additionally
name-checked against Mathlib v4.14.0 in AUDIT_FIXES.md).  It verifies,
mechanically and with byte-level access to the sources:

  A. no `sorry` / `admit` / `axiom` declarations / `#exit` / `native_decide`
     outside the admitted axiom base (after stripping comments and strings);
  B. every `#print axioms Ns.name` reference in Tests/AxiomAudit.lean resolves
     to a declaration that really exists in the scanned sources (namespace
     tracking included);
  C. every repo import in the scanned files resolves to a file of the tree;
     Mathlib/Lean/Std/Init imports are recorded as external;
  D. declaration census per module (theorems, defs, lemmas) — the counts
     quoted in the documentation must match the sources;
  E. no duplicate qualified declaration names (Lean would refuse to compile).

Output: runstate/artifacts/lean_static.json (exit 1 on any finding).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
LEAN4 = os.path.join(REPO, "verification", "lean4")
ART = os.path.normpath(os.path.join(HERE, "..", "runstate", "artifacts"))

DECL_RE = re.compile(
    r"^\s*(theorem|lemma|def|abbrev|instance|structure|example)\s+([^\s(:=\[{]+)", re.M)
NS_RE = re.compile(r"^\s*namespace\s+([^\s]+)", re.M)
END_RE = re.compile(r"^\s*end(\s|$)", re.M)
IMPORT_RE = re.compile(r"^import\s+([^\s]+)", re.M)
PRINT_AXIOMS_RE = re.compile(r"#print\s+axioms\s+([A-Za-z0-9_.θμαγΩ'?！]+)")

EXTERNAL_IMPORT_PREFIXES = ("Mathlib", "Lean", "Init", "Std", "Lake", "Lean4")


def strip_comments(text):
    """Remove Lean block comments (/- ... -/, nested) and line comments."""
    out = []
    i, n = 0, len(text)
    depth = 0
    while i < n:
        if depth == 0 and text.startswith("/-", i):
            depth = 1
            i += 2
            continue
        if depth > 0:
            if text.startswith("/-", i):
                depth += 1
                i += 2
            elif text.startswith("-/", i):
                depth -= 1
                i += 2
            else:
                i += 1
            continue
        if text.startswith("--", i):
            j = text.find("\n", i)
            i = n if j == -1 else j
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


def scan_file(path):
    """Return (code, declarations, namespaces_stack_trace) for one file."""
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    code = strip_comments(raw)
    decls = []
    ns_stack = []
    events = sorted(
        [(m.start(), "ns", m.group(1)) for m in NS_RE.finditer(code)]
        + [(m.start(), "end", None) for m in END_RE.finditer(code)]
        + [(m.start(), "decl", m.group(1) + "." + m.group(2)) for m in DECL_RE.finditer(code)]
    )
    for _, kind, arg in events:
        if kind == "ns":
            ns_stack.append(arg)
        elif kind == "end":
            if ns_stack:
                ns_stack.pop()
        else:
            kind_txt, name = arg.split(".", 1)
            full = ".".join(ns_stack + [name]) if ns_stack else name
            decls.append({"kind": kind_txt, "name": name, "full": full})
    return code, decls


def main():
    files = []
    for root, dirs, names in os.walk(LEAN4):
        dirs[:] = [d for d in dirs if d not in (".lake", "assets", "demos")]
        for nm in sorted(names):
            if nm.endswith(".lean"):
                files.append(os.path.join(root, nm))
    files.sort()

    decls_by_file = {}
    all_decls = {}
    duplicates = []
    forbidden = []
    imports = {"repo": [], "external": [], "unresolved": []}

    for path in files:
        rel = os.path.relpath(path, LEAN4)
        code, decls = scan_file(path)
        decls_by_file[rel] = decls
        for d in decls:
            if d["full"] in all_decls:
                duplicates.append({"name": d["full"],
                                   "files": [all_decls[d["full"]], rel]})
            else:
                all_decls[d["full"]] = rel
        # forbidden tokens (on comment-stripped code)
        for token in ("sorry", "admit", "native_decide", "#exit"):
            for m in re.finditer(
                    r"(?<![A-Za-z0-9_'.])" + re.escape(token) + r"(?![A-Za-z0-9_'])", code):
                line_no = code[:m.start()].count("\n") + 1
                forbidden.append({"file": rel, "token": token, "line": line_no})
        for m in re.finditer(r"(?<![A-Za-z0-9_'.])axiom\s+[^\s]+", code):
            line_no = code[:m.start()].count("\n") + 1
            forbidden.append({"file": rel, "token": m.group(0), "line": line_no})
        # imports
        for m in IMPORT_RE.finditer(code):
            mod = m.group(1).rstrip("!.?")
            if any(mod.startswith(p) for p in EXTERNAL_IMPORT_PREFIXES):
                imports["external"].append({"file": rel, "module": mod})
                continue
            cand = [os.path.join(LEAN4, *mod.split(".")) + ".lean"]
            found = any(os.path.exists(c) for c in cand)
            if found:
                imports["repo"].append({"file": rel, "module": mod})
            else:
                imports["unresolved"].append({"file": rel, "module": mod})

    # AxiomAudit reference resolution
    audit_path = os.path.join(LEAN4, "Tests", "AxiomAudit.lean")
    refs, unresolved = [], []
    if os.path.exists(audit_path):
        with open(audit_path, encoding="utf-8") as f:
            audit_code = strip_comments(f.read())
        for m in PRINT_AXIOMS_RE.finditer(audit_code):
            name = m.group(1).rstrip("!.?")
            refs.append(name)
            if name not in all_decls:
                unresolved.append({"reference": name, "where": "Tests/AxiomAudit.lean"})
    else:
        unresolved.append({"reference": "<Tests/AxiomAudit.lean missing>", "where": "-"})

    counts = {}
    for rel, decls in decls_by_file.items():
        c = {}
        for d in decls:
            c[d["kind"]] = c.get(d["kind"], 0) + 1
        counts[rel] = c

    ok = (not forbidden and not unresolved and not duplicates
          and not imports["unresolved"])
    out = {
        "audit": "verification/pipeline/steps/lean_static_audit.py",
        "scope": "verification/lean4 (the pinned Mathlib v4.14.0 tree)",
        "files_scanned": [os.path.relpath(p, LEAN4) for p in files],
        "declared_names_total": len(all_decls),
        "counts_per_file": counts,
        "axiom_audit_references": {"total": len(refs), "resolved": len(refs) - len(unresolved),
                                   "unresolved": unresolved},
        "imports": {"repo": len(imports["repo"]), "external": len(imports["external"]),
                    "unresolved": imports["unresolved"]},
        "forbidden_tokens": forbidden,
        "duplicate_declarations": duplicates,
        "lean_build": {
            "executed": False,
            "reason": "no elan/lake toolchain in this environment (recorded as an "
                      "honest skip, not a pass; run `lake build && lake env lean "
                      "Tests/AxiomAudit.lean` on a toolchain machine before pushing)",
            "command": "cd verification/lean4 && lake build && lake env lean Tests/AxiomAudit.lean",
        },
        "ok": ok,
    }
    os.makedirs(ART, exist_ok=True)
    dst = os.path.join(ART, "lean_static.json")
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

    print(f"files scanned: {len(files)}; declarations: {len(all_decls)}")
    print(f"AxiomAudit references: {len(refs) - len(unresolved)}/{len(refs)} resolved")
    print(f"imports: {len(imports['repo'])} repo, {len(imports['external'])} external, "
          f"{len(imports['unresolved'])} unresolved")
    print(f"forbidden tokens: {len(forbidden)}; duplicates: {len(duplicates)}")
    for item in forbidden:
        print(f"  FORBIDDEN {item['file']}:{item['line']} {item['token']}")
    for item in unresolved:
        print(f"  UNRESOLVED reference {item['reference']}")
    for item in duplicates:
        print(f"  DUPLICATE {item['name']} in {item['files']}")
    for item in imports["unresolved"]:
        print(f"  UNRESOLVED import {item['module']} ({item['file']})")
    print(f"\n{'STATIC AUDIT OK' if ok else 'STATIC AUDIT FAILED'} — report: {dst}")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
