"""Workflow hygiene and docs-tree audit libraries on synthetic trees."""
from __future__ import annotations

import pathlib

import pytest

from nsb_kit.audit import broken_relative_md_links, cyrillic_readme_prose, dirs_without_readme
from nsb_kit.workflows import (
    audit_text,
    gh_steps_without_gh_repo,
    unpinned_action_refs,
    unquoted_colon_names,
)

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


# ---------------------------------------------------------------------------
# the GH_REPO contract: every gh CLI step must resolve the repo without git
# ---------------------------------------------------------------------------

GH_STEP_WORKFLOW = """
name: Needs the repository context
on:
  workflow_dispatch:
jobs:
  act:
    runs-on: ubuntu-24.04
    steps:
      - name: Create or update the label vocabulary
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          create() {
            gh label create "$1" --force
          }
          create dependencies
"""


def test_gh_step_without_gh_repo_is_caught() -> None:
    findings = gh_steps_without_gh_repo(GH_STEP_WORKFLOW)
    assert len(findings) == 1
    assert "Create or update the label vocabulary" in findings[0]
    assert "GH_REPO" in findings[0]
    assert any("gh repository resolution" in v for v in audit_text(GH_STEP_WORKFLOW))


def test_gh_step_with_job_level_gh_repo_passes() -> None:
    text = GH_STEP_WORKFLOW.replace(
        "    runs-on: ubuntu-24.04\n",
        "    runs-on: ubuntu-24.04\n    env:\n      GH_REPO: owner/repo\n",
    )
    assert gh_steps_without_gh_repo(text) == []


def test_gh_step_with_step_level_gh_repo_passes() -> None:
    text = GH_STEP_WORKFLOW.replace(
        "          GH_TOKEN: ${{ github.token }}\n",
        "          GH_TOKEN: ${{ github.token }}\n          GH_REPO: owner/repo\n",
    )
    assert gh_steps_without_gh_repo(text) == []


def test_gh_mention_in_comment_or_prose_is_not_a_call() -> None:
    text = """
jobs:
  act:
    runs-on: ubuntu-24.04
    steps:
      - name: nothing here
        run: |
          # gh label create is documented in the runbook
          echo done
"""
    assert gh_steps_without_gh_repo(text) == []


def test_non_mapping_and_unparsable_documents_are_handled() -> None:
    assert gh_steps_without_gh_repo("- one\n- two\n") == []
    findings = gh_steps_without_gh_repo("jobs: [unclosed\n")
    assert findings and "does not parse as YAML" in findings[0]


def test_real_workflows_satisfy_the_gh_repo_contract() -> None:
    """CI gate: run #3 died on `fatal: not a git repository` (2026-12-13)."""
    wf_dir = pathlib.Path(__file__).resolve().parents[2] / ".github" / "workflows"
    assert wf_dir.is_dir(), "the real workflow tree must be present"
    bad: list[str] = []
    for wf in sorted(wf_dir.glob("*.yml")):
        text = wf.read_text(encoding="utf-8")
        bad.extend(f"{wf.name}: {v}" for v in gh_steps_without_gh_repo(text))
    assert bad == []


def test_workflows_module_imports_without_the_scientific_stack(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """A bare load of workflows.py must succeed with mpmath BLOCKED.

    The workflow-hygiene job imports the real package (nsb_kit/__init__ ->
    constants -> mpmath) and installs the pinned mpmath for exactly that
    reason (2026-12-13 ModuleNotFoundError). This test keeps the other
    invariant: workflows.py itself stays dependency-light (re + yaml only),
    so a bare importlib load - the recovery path if a lightweight job ever
    appears again - must not pull the scientific core.
    """
    import importlib.util
    import sys

    monkeypatch.setitem(sys.modules, "mpmath", None)  # import -> ImportError
    module_path = pathlib.Path(__file__).resolve().parents[1] / "workflows.py"
    spec = importlib.util.spec_from_file_location(
        "nsb_kit_workflows_bare", module_path)
    # mypy: spec_from_file_location returns ModuleSpec | None and the loader
    # slot is optional; narrow both explicitly instead of type: ignore.
    if spec is None or spec.loader is None:  # pragma: no cover - real file
        raise ImportError(f"importlib cannot bare-load {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # ImportError here == the regression
    assert hasattr(module, "gh_steps_without_gh_repo")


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
