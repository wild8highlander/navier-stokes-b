#!/usr/bin/env python3
"""Тесты единого реестра чисел Lean-ядра (пункт 1 рецензии 2026-12-07).

Каждый «якорь» — это документ + шаблон строки, в которой опубликованное
число должно совпадать с механо-пересчитанным реестром
(results/lean_census.json из tools/audit/lean_census.py). При расхождении
тест краснеет: числа больше нельзя править руками вразнобой — только через
перегенерацию реестра (после реального изменения ядра).

Правила подсчёта: indent-insensitive theorem|lemma|corollary, комментарии
убраны, список модулей — из lakefile.lean `roots := #[...]`.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

VER = Path(__file__).resolve().parents[1]
REPO = VER.parent
CENSUS = VER / "lean4" / "results" / "lean_census.json"
CENSUS_TOOL = VER / "tools" / "audit" / "lean_census.py"


def _load_census() -> dict:
    """Пересчитать реестр на месте (не доверяя сохранённой копии)."""
    proc = subprocess.run([sys.executable, str(CENSUS_TOOL)],
                          capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, f"lean_census.py: {proc.stdout[-400:]}"
    return json.loads(CENSUS.read_text(encoding="utf-8"))


def test_census_consistent_with_main_counter():
    """Реестр: счётчик Main.lean == числу теорем по lakefile-корням."""
    c = _load_census()
    assert c["all_consistent"], c
    assert c["main_counter"] == c["theorems_total"]
    assert c["axiom_prints"] >= 20


def test_audit_lean_agrees_with_census():
    """tools/audit/audit_lean.py даёт те же теоремы (регламент идентичен)."""
    proc = subprocess.run([sys.executable, str(VER / "tools" / "audit" / "audit_lean.py")],
                          capture_output=True, text=True, timeout=120)
    m = re.search(r"theorems=(\d+)", proc.stdout)
    assert m, proc.stdout[-400:]
    c = _load_census()
    assert int(m.group(1)) == c["theorems_total"], (m.group(1), c["theorems_total"])


def _anchor_ok(path: Path, pattern: str) -> bool:
    text = path.read_text(encoding="utf-8")
    return re.search(pattern, text, re.M) is not None


def test_published_doc_anchors_match_census():
    """Якоря публикаций: числа в README/доках == реестру (иначе CI красный)."""
    c = _load_census()
    thm, pr, mods = c["theorems_total"], c["axiom_prints"], c["n_modules"]
    lines = c["lines_total"]
    modword = "(?:fifteen|15)" if mods == 15 else f"{mods}"
    anchors = [
        ("verification/lean4/README.md",
         rf"badge/{thm}_theorems-2EA043"),
        ("verification/lean4/README.md",
         rf"axiom_prints-{pr}-FF8C00"),
        ("verification/lean4/README.md",
         rf"\*\*{thm} kernel-checked theorems\*\* \({lines} lines of Lean\)"),
        ("verification/lean4/README.md",
         rf"{thm} theorems · {modword} modules · 0 gaps · {pr} axiom prints"),
        ("verification/lean4/README.md",
         rf"\| \*\*Total\*\* \| \*\*{thm}\*\* \| \*\*{lines}\*\* \|"),
        ("verification/lean4/docs/MODULES.md",
         rf"carry \*\*{thm} `theorem` declarations\*\*"),
        ("verification/lean4/docs/3D_CLOSURE.md",
         rf"# 15 modules, {thm} theorems, 0 sorry"),
        ("verification/lean4/docs/3D_CLOSURE.md",
         rf"# {pr} axiom prints, all clean"),
        ("verification/pipeline/RUNBOOK.md",
         rf"{pr} `#print axioms` lines are all admissible"),
        ("verification/pipeline/RUNBOOK.md",
         rf"`Lean 4 type-check OK` \({thm} formal theorems\)"),
        ("README.md",
         rf"\({thm} theorems in {modword} modules, zero"),
        ("README.md",
         rf"the axiom base of {pr} core theorems printed by an audit file"),
        ("README.md",
         rf"the Lean 4 formal core \({thm} theorems, {modword} modules\)"),
        ("verification/README.md",
         rf"machine-checked theorems: {thm} `theorem`s in {modword} modules"),
        ("verification/README.md",
         rf"#print axioms of {pr} core theorems"),
        ("VERIFICATION.md",
         rf"— {thm} theorems, {modword} modules, 0 `sorry`"),
        ("VERIFICATION.md",
         rf"\| Trust base \| {pr} axiom prints,"),
        ("MECHANISM_MANIFEST.md",
         rf"\*\*15 modules, {thm} kernel-checked theorems,"),
    ]
    failed = []
    for rel, pattern in anchors:
        path = REPO / rel
        if not _anchor_ok(path, pattern):
            failed.append(f"{rel}: ожидается /{pattern}/")
    assert not failed, ("публикованные числа разошлись с реестром — "
                        "перегенерируйте lean_census.py после реального "
                        "изменения ядра и обновите документы:\n" + "\n".join(failed))


def test_module_list_from_lakefile():
    """Список модулей нигде не зашит: lakefile-корни == CORE_MODULES тестов."""
    sys.path.insert(0, str(VER / "tools" / "audit"))
    from verify_repo import lakefile_roots
    c = _load_census()
    assert lakefile_roots() == [m["name"] for m in c["modules"]]
