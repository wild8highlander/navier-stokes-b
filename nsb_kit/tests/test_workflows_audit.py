"""Workflow hygiene and docs-tree audit libraries on synthetic trees."""
from __future__ import annotations

import pathlib

from nsb_kit.audit import broken_relative_md_links, cyrillic_readme_prose, dirs_without_readme
from nsb_kit.workflows import audit_text, unpinned_action_refs, unquoted_colon_names

SHA = "@" + "a" * 40

GOOD_WORKFLOW = f"""
name: Good
on:
  push:
    branches: [main]
jobs:
  build:
    name: Build job
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout{SHA} # v7.0.1
      - run: echo ok
"""


def test_clean_workflow_has_no_violations() -> None:
    assert audit_text(GOOD_WORKFLOW) == []


def test_unquoted_colon_in_name_is_caught() -> None:
    text = "jobs:\n  a:\n    name: Build: step one\n    steps: []\n"
    findings = unquoted_colon_names(text)
    assert findings == [(3, "Build: step one")]
    assert "unquoted colon" in audit_text(text)[0]


def test_quoted_colon_in_name_is_allowed() -> None:
    text = "jobs:\n  a:\n    name: \"Build: step one\"\n"
    assert unquoted_colon_names(text) == []


def test_unpinned_action_refs() -> None:
    text = f"""
steps:
  - uses: actions/checkout{SHA} # v7.0.1
  - uses: actions/setup-python@v7
  - uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
  - uses: ./.github/actions/local
"""
    refs = unpinned_action_refs(text)
    assert refs == ["actions/setup-python@v7"]


def test_short_sha_is_not_a_pin() -> None:
    text = "- uses: actions/checkout@" + "a" * 7
    assert unpinned_action_refs(text) == [text.split("uses: ")[1]]


def _mini_tree(tmp_path: pathlib.Path) -> pathlib.Path:
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "README.md").write_text("# pkg\n", encoding="utf-8")
    (tmp_path / "empty").mkdir()
    (tmp_path / ".github").mkdir()
    return tmp_path


def test_dirs_without_readme(tmp_path: pathlib.Path) -> None:
    tree = _mini_tree(tmp_path)
    missing = dirs_without_readme(tree)
    assert "empty" in missing
    assert "pkg" not in missing
    assert all(not m.startswith(".github") for m in missing)  # .github exempt


def test_dirs_without_readme_skips_node_modules(tmp_path: pathlib.Path) -> None:
    (tmp_path / "node_modules" / "lib").mkdir(parents=True)
    assert "node_modules/lib" not in dirs_without_readme(tmp_path)


def test_audit_skips_local_cache_and_build_dirs(tmp_path: pathlib.Path) -> None:
    """Running pytest/ruff/mypy/build before `nsb-kit audit` must not produce
    false README findings — the library skip list matches the CI script's
    (2026-12-13 parity fix)."""
    for d in (".pytest_cache", ".mypy_cache", ".ruff_cache", "build",
              "dist", "results", "artifacts", ".cache"):
        (tmp_path / d).mkdir()
    assert dirs_without_readme(tmp_path) == []


def test_cyrillic_prose_detected(tmp_path: pathlib.Path) -> None:
    (tmp_path / "README.md").write_text("English prose with да word\n", encoding="utf-8")
    assert cyrillic_readme_prose(tmp_path) == ["README.md"]


def test_cyrillic_inside_code_spans_allowed(tmp_path: pathlib.Path) -> None:
    (tmp_path / "README.md").write_text("Run `python да.py` first.\n", encoding="utf-8")
    assert cyrillic_readme_prose(tmp_path) == []


def test_language_suffixed_readmes_allowed(tmp_path: pathlib.Path) -> None:
    (tmp_path / "README.ru.md").write_text("Полностью русский текст\n", encoding="utf-8")
    assert cyrillic_readme_prose(tmp_path) == []


def test_broken_link_detected(tmp_path: pathlib.Path) -> None:
    (tmp_path / "README.md").write_text("[x](missing-file.md)\n", encoding="utf-8")
    broken = broken_relative_md_links(tmp_path)
    assert broken and broken[0].endswith(": missing-file.md")


def test_working_link_and_absolute_url_pass(tmp_path: pathlib.Path) -> None:
    (tmp_path / "README.md").write_text(
        "[ok](README.md) [web](https://example.com) [mail](mailto:a@b.c)\n",
        encoding="utf-8")
    assert broken_relative_md_links(tmp_path) == []


def test_link_inside_code_span_is_math_not_a_link(tmp_path: pathlib.Path) -> None:
    (tmp_path / "README.md").write_text("Operator `B_theta[u](x)` notation.\n",
                                        encoding="utf-8")
    assert broken_relative_md_links(tmp_path) == []
