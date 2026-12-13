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


def test_compute_files_skips_tsbuildinfo_artifacts(tmp_path: pathlib.Path) -> None:
    """A local `npx tsc` leaves tsconfig.tsbuildinfo behind: never in a manifest
    (2026-12-13 failure class: the git-ignored artifact was absent from every
    fresh clone, so the manifest-integrity job reported a missing file)."""
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "tsconfig.tsbuildinfo").write_bytes(b'{"version": "5.9.3"}\n')
    (tmp_path / "keep.py").write_bytes(b"x = 1\n")
    (tmp_path / "MANIFEST.json").write_text("{}", encoding="utf-8")
    computed = compute_files(tmp_path)
    assert "keep.py" in computed
    assert not any("tsbuildinfo" in rel for rel in computed)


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


def test_skip_names_exclude_dependency_files(tmp_path: pathlib.Path) -> None:
    """Dependency manifests/lockfiles never enter the manifest: Dependabot
    edits them by design, and a hash-drift gate on them painted 5 CI jobs
    red on every dependency PR (run #180)."""
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "package.json").write_bytes(b'{"name": "app"}\n')
    (tmp_path / "app" / "package-lock.json").write_bytes(b"{}\n")
    (tmp_path / "requirements-ci.txt").write_bytes(b"numpy==1.26.4\n")
    (tmp_path / "Cargo.toml").write_bytes(b"[package]\n")
    (tmp_path / "Cargo.lock").write_bytes(b"version = 3\n")
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / ".github" / "workflows" / "ci.yml").write_bytes(b"jobs: {}\n")
    (tmp_path / "keep.py").write_bytes(b"x = 1\n")
    (tmp_path / "MANIFEST.json").write_text("{}", encoding="utf-8")

    regenerate(tmp_path, date="2026-01-01")
    manifest = load_manifest(tmp_path)
    assert "keep.py" in manifest
    for excluded in ("app/package.json", "app/package-lock.json",
                     "requirements-ci.txt", "Cargo.toml", "Cargo.lock",
                     ".github/workflows/ci.yml"):
        assert excluded not in manifest, excluded


def test_verify_tolerates_stale_dependency_entries(tree: pathlib.Path) -> None:
    """A pre-regen manifest that still lists an automation-edited file must
    not fail verification: the entry is counted as skipped, never mismatched
    (this is what keeps dependency PRs green on old manifests)."""
    stale: dict[str, object] = {"sha256": "0" * 64, "bytes": 0}
    real = load_manifest(tree)
    report = verify_tree(tree, manifest={
        "src/a.py": real["src/a.py"],
        "src/b.py": real["src/b.py"],
        "package-lock.json": stale,
        ".github/workflows/ci.yml": stale,
    })
    assert report.ok
    assert report.total == 4
    assert report.skipped == 2
    assert report.missing == [] and report.mismatched == []


def test_verify_tolerates_stale_tsbuildinfo_entries(tree: pathlib.Path) -> None:
    """A pre-regen manifest that still lists a *.tsbuildinfo build artifact
    must not fail verification: the entry is skipped, never missing (the
    artifact exists on the author machine, never on a fresh clone)."""
    stale: dict[str, object] = {"sha256": "0" * 64, "bytes": 0}
    real = load_manifest(tree)
    report = verify_tree(tree, manifest={
        "src/a.py": real["src/a.py"],
        "research_webapp_fluid/nextjs-source/tsconfig.tsbuildinfo": stale,
    })
    assert report.ok
    assert report.total == 2
    assert report.skipped == 1
    assert report.missing == [] and report.mismatched == []


def test_skip_names_match_ci_script() -> None:
    """The name-level skip set stays in sync with .github/scripts/verify_manifest.py."""
    from nsb_kit.manifest import SKIP_NAMES
    text = (pathlib.Path(__file__).resolve().parents[2]
            / ".github" / "scripts" / "verify_manifest.py").read_text(encoding="utf-8")
    for name in sorted(SKIP_NAMES):
        assert f'"{name}"' in text, f"name {name!r} missing from the CI script"
    assert "SKIP_NAMES" in text


def test_skip_part_suffixes_match_ci_script() -> None:
    """The artifact-suffix skip set stays in sync with .github/scripts/verify_manifest.py."""
    from nsb_kit.manifest import SKIP_PART_SUFFIXES
    text = (pathlib.Path(__file__).resolve().parents[2]
            / ".github" / "scripts" / "verify_manifest.py").read_text(encoding="utf-8")
    for sfx in SKIP_PART_SUFFIXES:
        assert f'"{sfx}"' in text, f"suffix {sfx!r} missing from the CI script"
    assert "SKIP_PART_SUFFIXES" in text
