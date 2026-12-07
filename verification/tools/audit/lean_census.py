#!/usr/bin/env python3
"""lean_census.py — THE single source of truth for the Lean census numbers.

Re-derives every published Lean count from the actual sources:

  * the module list — parsed from `lakefile.lean` `roots := #[...]`
    (never a hardcoded list again: this is what fixed verify_repo group C
    failing with «249 ≠ 341» — CaptureCycle and WaveCoupling were missing
    from its hardcoded CORE_MODULES);
  * theorems / definitions / lines per module and in total — counted after
    stripping Lean comments (`/- … -/` nested and `--` line comments), with
    an indent-insensitive pattern `^\\s*(?:theorem|lemma|corollary)\\s+`
    (the counting rule the auditor and the counter share);
  * the axiom-audit coverage — the number of `^#print axioms` lines in
    `Tests/AxiomAudit.lean`;
  * the `Main.lean` printed counter `totalVerifiedTheorems`.

Output: verification/lean4/results/lean_census.json (a tracked artifact).
Exit 0 iff every number is mutually consistent (counter == theorems_total).

Run: python3 verification/tools/audit/lean_census.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEAN = os.path.normpath(os.path.join(HERE, "..", "..", "lean4"))

THEOREM_RE = re.compile(r"^\s*(?:theorem|lemma|corollary)\s+", re.M)
DEF_RE = re.compile(r"^\s*(?:noncomputable\s+def|def|abbrev)\s+", re.M)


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
    modules = []
    tot_thm = tot_def = tot_lines = 0
    for mod in roots:
        path = os.path.join(LEAN, f"{mod}.lean")
        text = open(path, encoding="utf-8").read()
        code = strip_lean_comments(text)
        thm = len(THEOREM_RE.findall(code))
        df = len(DEF_RE.findall(code))
        lines = text.count("\n")
        modules.append({"name": mod, "theorems": thm, "defs": df, "lines": lines})
        tot_thm += thm
        tot_def += df
        tot_lines += lines

    audit = open(os.path.join(LEAN, "Tests", "AxiomAudit.lean"),
                 encoding="utf-8").read()
    axiom_prints = len(re.findall(r"^#print axioms", audit, re.M))

    main = open(os.path.join(LEAN, "Main.lean"), encoding="utf-8").read()
    m = re.search(r"totalVerifiedTheorems\s*:\s*Nat\s*:=\s*(\d+)", main)
    main_counter = int(m.group(1)) if m else None

    ok = main_counter == tot_thm
    out = {
        "generated_by": "verification/tools/audit/lean_census.py",
        "counting_rule": ("indent-insensitive theorem|lemma|corollary, "
                          "comments stripped, over the lakefile.lean roots"),
        "modules": modules,
        "n_modules": len(roots),
        "theorems_total": tot_thm,
        "defs_total": tot_def,
        "lines_total": tot_lines,
        "axiom_prints": axiom_prints,
        "main_counter": main_counter,
        "all_consistent": bool(ok),
    }
    dst = os.path.join(LEAN, "results", "lean_census.json")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(out, open(dst, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    print(f"census: {len(roots)} modules, theorems={tot_thm}, defs={tot_def}, "
          f"lines={tot_lines}, axiom_prints={axiom_prints}, "
          f"Main.lean counter={main_counter} "
          f"({'CONSISTENT' if ok else 'MISMATCH'})")
    print(f"results: {dst}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
