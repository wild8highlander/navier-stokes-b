"""MANIFEST integrity library: regen / verify semantics on temporary trees."""
from __future__ import annotations

import hashlib
import json
import pathlib

import pytest

from nsb_kit.manifest import (
    SKIP_PREFIXES,
    VerifyReport,
    compute_files,
    load_manifest,
    regenerate,
    verify_tree,
)


@pytest.fixture()
def tree(tmp_path: pathlib.Path) -> pathlib.Path:
    """A miniature repository: manifest + a few files + a skipped subtree.

    Byte-exact ``write_bytes`` is mandatory here: ``write_text`` opens the
    file in text mode, and on Windows that silently translates ``\\n`` into
    ``\\r\\n`` — the sha256 then no longer matches ``b"print('a')\\n"`` and
    the manifest test fails on windows-latest only (2026-12-13 incident).
    """
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_bytes(b"print('a')\n")
    (tmp_path / "src" / "b.py").write_bytes(b"print('b')\n")
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "ignored.json").write_text("{}", encoding="utf-8")
    (tmp_path / "MANIFEST.json").write_text("{}", encoding="utf-8")
    regenerate(tmp_path, date="2026-01-01")
    return tmp_path


def test_regen_lists_files_and_skips_prefixes(tree: pathlib.Path) -> None:
    manifest = load_manifest(tree)
    assert "src/a.py" in manifest and "src/b.py" in manifest
    assert "results/ignored.json" not in manifest  # SKIP_PREFIXES honoured
    assert "MANIFEST.json" not in manifest  # the manifest excludes itself
    entry = manifest["src/a.py"]
    assert entry["sha256"] == hashlib.sha256(b"print('a')\n").hexdigest()
    assert entry["bytes"] == len(b"print('a')\n")


def test_write_bytes_contract_matches_text_mode_on_posix() -> None:
    """Guard the fixture contract itself: LF content must hash identically
    whether written via bytes or via text mode with an explicit newline="\n".
    """
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        a = pathlib.Path(td) / "bytes.txt"
        a.write_bytes(b"payload\n")
        b = pathlib.Path(td) / "text.txt"
        with b.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write("payload\n")
        assert a.read_bytes() == b.read_bytes() == b"payload\n"
        assert hashlib.sha256(a.read_bytes()).hexdigest() == \
            hashlib.sha256(b.read_bytes()).hexdigest()


def test_verify_ok_on_fresh_tree(tree: pathlib.Path) -> None:
    report = verify_tree(tree)
    assert report.ok
    assert report.total == 2 and report.missing == [] and report.mismatched == []


def test_verify_detects_mismatch(tree: pathlib.Path) -> None:
    (tree / "src" / "a.py").write_text("tampered\n", encoding="utf-8")
    report = verify_tree(tree)
    assert not report.ok
    assert report.mismatched == ["src/a.py"]


def test_verify_detects_missing_file(tree: pathlib.Path) -> None:
    (tree / "src" / "b.py").unlink()
    report = verify_tree(tree)
    assert not report.ok
    assert report.missing == ["src/b.py"]


def test_verify_report_text_contains_findings(tree: pathlib.Path) -> None:
    (tree / "src" / "a.py").write_text("changed\n", encoding="utf-8")
    (tree / "src" / "b.py").unlink()
    report = verify_tree(tree)
    text = report.as_text()
    assert "MISMATCH  src/a.py" in text
    assert "MISSING   src/b.py" in text
    assert VerifyReport(total=1).ok  # an empty findings list is "ok"


def test_compute_files_matches_regen_section(tree: pathlib.Path) -> None:
    computed = compute_files(tree)
    manifest = load_manifest(tree)
    assert computed == manifest


def test_compute_files_skips_egg_info_artifacts(tmp_path: pathlib.Path) -> None:
    """A local `pip install -e .` leaves *.egg-info behind: never in a manifest."""
    (tmp_path / "pkg.egg-info").mkdir()
    (tmp_path / "pkg.egg-info" / "PKG-INFO").write_text("Name: pkg\n", encoding="utf-8")
    (tmp_path / "keep.py").write_bytes(b"x = 1\n")
    (tmp_path / "MANIFEST.json").write_text("{}", encoding="utf-8")
    computed = compute_files(tmp_path)
    assert "keep.py" in computed
    assert not any("egg-info" in rel for rel in computed)


def test_regen_is_idempotent_given_fixed_date(tree: pathlib.Path) -> None:
    before = (tree / "MANIFEST.json").read_text(encoding="utf-8")
    regenerate(tree, date="2026-01-01")
    after = (tree / "MANIFEST.json").read_text(encoding="utf-8")
    assert before == after


def test_regen_updates_date_field(tree: pathlib.Path) -> None:
    regenerate(tree, date="2026-12-13")
    doc = json.loads((tree / "MANIFEST.json").read_text(encoding="utf-8"))
    assert doc["date"] == "2026-12-13"


def test_load_manifest_rejects_broken_document(tmp_path: pathlib.Path) -> None:
    (tmp_path / "MANIFEST.json").write_text("not json", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        load_manifest(tmp_path)
    (tmp_path / "MANIFEST.json").write_text('{"files": 42}', encoding="utf-8")
    with pytest.raises(ValueError, match="'files' mapping"):
        load_manifest(tmp_path)


def test_skip_prefixes_match_ci_script() -> None:
    """The library skip list stays in sync with .github/scripts/regen_manifest.py."""
    import re
    text = (pathlib.Path(__file__).resolve().parents[2]
            / ".github" / "scripts" / "regen_manifest.py").read_text(encoding="utf-8")
    for prefix in SKIP_PREFIXES:
        assert f'"{prefix}"' in text, f"prefix {prefix!r} missing from the CI script"
    assert re.search(r"SKIP_PREFIXES", text)
