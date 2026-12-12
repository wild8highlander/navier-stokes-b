#!/usr/bin/env python3
"""audit_lean.py — static audit of the Lean 4 formal core.

Same counting regulation as lean_census.py (indent-insensitive
theorem|lemma|corollary, comments stripped, module list from lakefile.lean
`roots := #[...]`), plus the hygiene checks the published claims rest on:

  * zero `sorry` / `admit` / `axiom` / `postulate` / `lemma` declarations
    in comment-stripped code of every audited file;
  * zero bad imports: every `import X` must be `Mathlib.*`, a lakefile root,
    `Main`, or a standard `Init/Std` prefix;
  * the `Main.lean` counter matches the recount.

Audited file set (18): the 15 lakefile roots, `Main.lean`,
`Tests/AxiomAudit.lean`, `lakefile.lean`.

Run: python3 verification/tools/audit/audit_lean.py
Exit 0 iff every check is clean.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEAN = os.path.normpath(os.path.join(HERE, "..", "..", "lean4"))

THEOREM_RE = re.compile(r"^\s*(?:theorem|lemma|corollary)\s+", re.M)
DEF_RE = re.compile(r"^\s*(?:noncomputable\s+def|def|abbrev)\s+", re.M)
DECL_KIND_RE = re.compile(r"^\s*(?:lemma|corollary)\b", re.M)
FORBIDDEN_RE = re.compile(r"\b(?:sorry|admit|postulate)\b|^\s*axiom\s+\w", re.M)
IMPORT_RE = re.compile(r"^import\s+([\w.]+)", re.M)


def strip_lean_comments(text: str) -> str:
    """Strip `/- … -/` (nested) and `--` line comments, as the auditors do."""
    out, i, n = [], 0, len(text)
    while i < n:
        if text.startswith("/-", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if text.startswith("/-", j):
                    depth, j = depth + 1, j + 2
                elif text.startswith("-/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            i = j
        elif text.startswith("--", i):
            j = text.find("\n", i)
            i = n if j == -1 else j
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def lakefile_roots() -> list:
    lake = open(os.path.join(LEAN, "lakefile.lean"), encoding="utf-8").read()
    m = re.search(r"roots\s*:=\s*#\[(.*?)\]", lake, re.S)
    if not m:
        raise SystemExit("lakefile.lean: roots not found")
    return re.findall(r"`(\w+)", m.group(1))


def main() -> int:
    roots = lakefile_roots()
    known = set(roots) | {"Main"}
    files = ([f"{mod}.lean" for mod in roots]
             + ["Main.lean", "Tests/AxiomAudit.lean", "lakefile.lean"])

    tot_thm = tot_def = 0
    problems = []
    for rel in files:
        path = os.path.join(LEAN, rel)
        if not os.path.exists(path):
            problems.append(f"{rel}: MISSING")
            continue
        text = open(path, encoding="utf-8").read()
        code = strip_lean_comments(text)
        thm = len(THEOREM_RE.findall(code))
        df = len(DEF_RE.findall(code))
        tot_thm += thm
        tot_def += df
        if rel != "lakefile.lean":
            bad_decl = DECL_KIND_RE.findall(code)
            bad_tok = FORBIDDEN_RE.findall(code)
            if bad_decl:
                problems.append(f"{rel}: {len(bad_decl)} lemma/corollary declarations")
            if bad_tok:
                problems.append(f"{rel}: {len(bad_tok)} sorry/admit/axiom/postulate tokens")
        for imp in IMPORT_RE.findall(code):
            if imp.startswith("Mathlib") or imp == "Lake" \
                    or imp.split(".")[0] in ("Init", "Std"):
                continue
            top = imp.split(".")[0]
            if top not in known:
                problems.append(f"{rel}: bad import {imp}")

    main = open(os.path.join(LEAN, "Main.lean"), encoding="utf-8").read()
    m = re.search(r"totalVerifiedTheorems\s*:\s*Nat\s*:=\s*(\d+)", main)
    counter = int(m.group(1)) if m else None
    if counter != tot_thm:
        problems.append(f"Main.lean counter {counter} != recount {tot_thm}")

    print(f"audit: files={len(files)}, theorems={tot_thm}, defs={tot_def}, "
          f"main_counter={counter}")
    for p in problems:
        print(f"PROBLEM: {p}")
    if not problems:
        print("audit: CLEAN — 0 sorry, 0 bad imports, counter agrees")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
