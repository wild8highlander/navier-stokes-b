#!/usr/bin/env python3
"""Unit tests for the repository's own CI gates (.github/scripts).

Every script is imported as a module (no path hacks beyond sys.path) and
exercised two ways:

* against the real checkout — the green path the CI job asserts;
* against synthetic temporary trees (monkeypatched ROOT / chdir) — the red
  paths, so a regression in a gate's failure mode is caught here, not on a
  release night.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = REPO / ".github" / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_action_pins = _load("check_action_pins")
check_readmes = _load("check_readmes")
check_md_links = _load("check_md_links")
verify_manifest = _load("verify_manifest")
regen_manifest = _load("regen_manifest")


# ---------------------------------------------------------------------------
# check_action_pins.py
# ---------------------------------------------------------------------------

def test_pin_policy_accepts_current_workflows() -> None:
    assert check_action_pins.main() == 0


def test_pin_policy_rejects_tag_pinned_action(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / ".github" / "workflows" / "wf.yml").write_text(
        "steps:\n  - uses: actions/checkout@v7\n", encoding="utf-8")
    assert check_action_pins.main() == 1
    assert "not pinned" in capsys.readouterr().out


def test_pin_policy_regex_boundaries() -> None:
    assert check_action_pins.SHA_RE.search("@3d3c42e5aac5ba805825da76410c181273ba90b1")
    assert not check_action_pins.SHA_RE.search("@3d3c42e")  # short sha
    assert not check_action_pins.SHA_RE.search("@v7.0.1")


# ---------------------------------------------------------------------------
# check_readmes.py
# ---------------------------------------------------------------------------

def test_readme_policy_accepts_current_tree() -> None:
    assert check_readmes.main() == 0


def test_readme_policy_flags_missing_and_cyrillic(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "empty_dir").mkdir()
    (tmp_path / "russian").mkdir()
    (tmp_path / "russian" / "README.md").write_text(
        "Здесь русский текст\n", encoding="utf-8")
    monkeypatch.setattr(check_readmes, "ROOT", tmp_path)
    assert check_readmes.main() == 1
    out = capsys.readouterr().out
    assert "empty_dir" in out and "russian/README.md" in out


def test_readme_policy_allows_language_suffixes(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "README.ru.md").write_text("Полностью русский\n", encoding="utf-8")
    monkeypatch.setattr(check_readmes, "ROOT", tmp_path)
    assert check_readmes.main() == 0


# ---------------------------------------------------------------------------
# check_md_links.py
# ---------------------------------------------------------------------------

def test_md_links_accept_current_tree() -> None:
    assert check_md_links.main() == 0


def test_md_links_catch_dangling_target(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    import subprocess
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "doc.md").write_text("[x](missing.md)\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "doc.md"], check=True)
    monkeypatch.setattr(check_md_links, "ROOT", tmp_path)
    assert check_md_links.main() == 1
    assert "missing.md" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# verify_manifest.py / regen_manifest.py
# ---------------------------------------------------------------------------

def test_manifest_verify_accepts_current_tree() -> None:
    assert verify_manifest.main() == 0


def test_manifest_verify_rejects_tampered_copy(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import hashlib
    data = b"payload\n"
    digest = hashlib.sha256(data).hexdigest()
    (tmp_path / "f.txt").write_bytes(data)
    (tmp_path / "MANIFEST.json").write_text(
        json.dumps({"files": {"f.txt": {"sha256": digest}}}), encoding="utf-8")
    monkeypatch.setattr(verify_manifest, "ROOT", tmp_path)
    assert verify_manifest.main() == 0
    (tmp_path / "f.txt").write_bytes(b"tampered\n")
    assert verify_manifest.main() == 1


def test_regen_manifest_is_idempotent(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Two regenerations of the same tree produce the same files section."""
    (tmp_path / "a.txt").write_text("a\n", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.txt").write_text("b\n", encoding="utf-8")
    (tmp_path / "MANIFEST.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(regen_manifest, "ROOT", tmp_path)
    regen_manifest.main()
    first = (tmp_path / "MANIFEST.json").read_text(encoding="utf-8")
    regen_manifest.main()
    second = (tmp_path / "MANIFEST.json").read_text(encoding="utf-8")
    assert first == second
    assert set(json.loads(first)["files"]) == {"a.txt", "sub/b.txt"}


def test_regen_manifest_writes_date_and_files(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "a.txt").write_text("a\n", encoding="utf-8")
    (tmp_path / "MANIFEST.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(regen_manifest, "ROOT", tmp_path)
    assert regen_manifest.main() == 0
    doc = json.loads((tmp_path / "MANIFEST.json").read_text(encoding="utf-8"))
    assert "a.txt" in doc["files"] and doc["date"]
