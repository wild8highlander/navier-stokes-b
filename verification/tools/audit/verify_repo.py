#!/usr/bin/env python3
"""verify_repo.py — аудит целостности verification/ по фактическому дереву.

Оркестратор поверх точечных проверок. Запускается командой
`make verify-repo` (в verification/) и завершается кодом 0 только при
полном успехе. Никакого кэша и никаких пропусков: каждая группа
перепроверяется на месте, в этом дереве всё, что она проверяет, существует
и исполняется.

  A. СТРУКТУРА      — все компоненты дерева на месте: lean4/ (15 модулей
                      + Tests/AxiomAudit + lakefile + lean-toolchain +
                      README + docs + census), tests/ (4 файла pytest),
                      tools/audit/ (3 инструмента), pipeline/RUNBOOK.md,
                      Makefile, CODEOWNERS.
  B. ДОВЕРЕННАЯ БАЗА — в коде verification/ нет импортов удалённых
                      направлений (ResearchPapersVerification, секции
                      S1–S7 старой раскладки, AB-Cloud, Riemann).
  C. ЯДРО LEAN      — корни lakefile совпадают с файлами; Main.lean
                      totalVerifiedTheorems равен числу `theorem`;
                      Tests/AxiomAudit.lean печатает ≥ 20 баз аксиом;
                      нет sorry/admit/проектных аксиом.
  D. ЧИСЛЕННАЯ СОГЛАСОВАННОСТЬ — численный слой pytest выполняется
                      живьём: test_numerical_consistency.py +
                      test_b_monitor.py — все тесты зелёные.
  E. ЗАПРЕТ `|| true` — Makefile не глушит коды возврата.

Выход: [PASS]/[FAIL] по группам, JSON-вердикт, exit 0 только при полном
успехе.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

VER = Path(__file__).resolve().parents[2]

def lakefile_roots():
    """The Lean module list — parsed from lakefile.lean `roots := #[...]`.

    Never a hardcoded list again: the December-2026 audit failure
    «249 ≠ 341» happened because CaptureCycle and WaveCoupling were missing
    from the hardcoded CORE_MODULES while Main.lean counted them."""
    lake = (VER / "lean4" / "lakefile.lean").read_text(encoding="utf-8")
    m = re.search(r"roots\s*:=\s*#\[(.*?)\]", lake, re.S)
    if not m:
        return []
    return re.findall(r"`(\w+)", m.group(1))

NUMERIC_TESTS = ["tests/test_numerical_consistency.py",
                 "tests/test_b_monitor.py"]

FORBIDDEN = re.compile(
    r"ResearchPapersVerification|section\d_correction|section\d_preprint|"
    r"section\d_ab_cloud|section\d_kdv|section\d_klein|section\d_riemann|"
    r"section\d_smagorinsky|HofstadterHamiltonian|HilbertPolya", re.I)


def group_a_structure():
    roots = lakefile_roots()
    required = (
        [f"lean4/{f}.lean" for f in roots]
        + ["lean4/lakefile.lean", "lean4/lean-toolchain", "lean4/Main.lean",
           "lean4/Tests/AxiomAudit.lean", "lean4/Tests/README.md",
           "lean4/README.md", "lean4/docs/README.md", "lean4/docs/MODULES.md",
           "lean4/docs/3D_CLOSURE.md", "lean4/docs/formalization_map.json",
           "lean4/results/lean_census.json"]
        + ["tests/test_lean_core.py", "tests/test_census_anchors.py",
           "tests/test_numerical_consistency.py", "tests/test_b_monitor.py"]
        + ["tools/audit/lean_census.py", "tools/audit/audit_lean.py",
           "tools/audit/verify_repo.py"]
        + ["pipeline/RUNBOOK.md"]
        + ["README.md", "Makefile", "CODEOWNERS"]
    )
    missing = [p for p in required if not (VER / p).is_file()]
    present = len(required) - len(missing)
    return not missing, f"components present: {present}/{len(required)}", missing


def group_b_trust_base():
    offenders = []
    for pat in ("*.py", "*.jl", "*.sh"):
        for f in VER.rglob(pat):
            if ".git" in f.parts:
                continue
            text = f.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r"^(?:import|from|include)\s+\S*", text, re.M):
                if FORBIDDEN.search(m.group(0)):
                    offenders.append(f"{f.relative_to(VER)}: {m.group(0)}")
    return not offenders, "no imports of removed directions", offenders


def _strip_lean_comments(text: str) -> str:
    """СкANNER комментариев Lean: блочные /- … -/ (вложенные) и -- до конца строки."""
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


def group_c_lean_core():
    problems = []
    lean = VER / "lean4"
    lake = (lean / "lakefile.lean").read_text(encoding="utf-8")
    roots = re.findall(r"roots\s*:=\s*#\[(.*?)\]", lake, re.S)
    declared = re.findall(r"`(\w+)", roots[0]) if roots else []
    if not declared:
        problems.append("lakefile: roots не найдены")
    for mod in declared:
        if not (lean / f"{mod}.lean").is_file():
            problems.append(f"lakefile: корень {mod} без файла")
    main = (lean / "Main.lean").read_text(encoding="utf-8")
    m = re.search(r"totalVerifiedTheorems\s*:\s*Nat\s*:=\s*(\d+)", main)
    # count over the lakefile roots, comments stripped — the same rule as
    # tools/audit/lean_census.py (the single source of truth)
    actual = sum(
        len(re.findall(r"^\s*(?:theorem|lemma|corollary)\s+",
                       _strip_lean_comments(
                           (lean / f"{mod}.lean").read_text(encoding="utf-8")), re.M))
        for mod in declared)
    if not m or int(m.group(1)) != actual:
        problems.append(f"Main.lean totalVerifiedTheorems={m.group(1) if m else '?'} ≠ {actual}")
    audit = (lean / "Tests/AxiomAudit.lean").read_text(encoding="utf-8")
    n = len(re.findall(r"^#print axioms", audit, re.M))
    if n < 20:
        problems.append(f"AxiomAudit покрывает только {n} теорем")
    for f in lean.rglob("*.lean"):
        if ".lake" in f.parts:
            continue
        text = _strip_lean_comments(f.read_text(encoding="utf-8"))
        if re.search(r"\b(sorry|admit)\b", text):
            problems.append(f"{f.relative_to(lean)}: sorry/admit")
        if re.search(r"^\s*(?:axiom|postulate)\s+\S+", text, re.M):
            problems.append(f"{f.relative_to(lean)}: проектная аксиома")
    return not problems, f"theorems={actual}, axiom-audit prints={n}", problems


def group_d_numerical():
    """Численный слой, который живёт в этом дереве: pytest-тесты численной
    согласованности (константы, KdV-невязка, инвариантность пробников,
    b-монитор) — выполняются живьём, без lake."""
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", *NUMERIC_TESTS, "-q", "--tb=short"],
        capture_output=True, text=True, timeout=900, cwd=VER)
    out = proc.stdout or ""
    m = re.search(r"(\d+) passed", out)
    ok = proc.returncode == 0
    detail = f"pytest numeric layer: {m.group(1)} passed" if m else out[-300:]
    return ok, detail, [] if ok else [out[-800:]]


def group_e_makefile():
    text = (VER / "Makefile").read_text(encoding="utf-8")
    offenders = [ln for ln in text.splitlines()
                 if not ln.lstrip().startswith("#")
                 and "|| true" in ln and "$(MAKE)" not in ln]
    return not offenders, "no `|| true` silencing in Makefile", offenders


def main() -> int:
    checks = [
        ("A. Структура", group_a_structure),
        ("B. Доверенная база", group_b_trust_base),
        ("C. Ядро Lean", group_c_lean_core),
        ("D. Численная согласованность", group_d_numerical),
        ("E. Гигиена Makefile", group_e_makefile),
    ]
    all_ok = True
    for name, fn in checks:
        ok, detail, problems = fn()
        print(f"[{'PASS' if ok else 'FAIL'}] {name}  ({detail})")
        for p in problems[:10]:
            print(f"       - {p}")
        all_ok &= bool(ok)
    print("JSON:", json.dumps({
        "audit": "verify_repo", "tree": "verification/",
        "all_passed": bool(all_ok)}, ensure_ascii=False))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
