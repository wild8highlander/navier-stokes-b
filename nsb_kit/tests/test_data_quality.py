"""Data-quality validators: JSON, CSV, SVG, CITATION.cff, tree scan, CLI.

pyyaml became a HARD runtime dependency of nsb_kit (2026-12-13): when it
was missing from two CI environments, this module's tests were silently
skipped (importorskip) and the nsb_kit coverage gate fell to 89.09 percent,
while the data-integrity job failed with two "pyyaml unavailable" findings.
The skip is gone: without pyyaml these tests must FAIL, not skip — the
failure is honest and the dependency chain (requirements-ci.txt +
pyproject.toml) guarantees it can only be an environment bug.
"""
from __future__ import annotations

import pathlib

import pytest

from nsb_kit.cli import main
from nsb_kit.data_quality import scan_tree, validate_cff, validate_csv, validate_json, validate_svg

CFF_OK = (
    'cff-version: 1.2.0\nmessage: cite me\ntitle: t\ntype: software\n'
    'authors:\n  - family-names: Doe\n'
)


def test_validate_json(tmp_path: pathlib.Path) -> None:
    good = tmp_path / "good.json"
    good.write_text('{"a": 1, "b": [1, 2]}', encoding="utf-8")
    assert validate_json(good) == []
    bad = tmp_path / "bad.json"
    bad.write_text('{"a": 1,', encoding="utf-8")
    assert validate_json(bad) and "Expecting" in validate_json(bad)[0]


def test_validate_json_rejects_non_utf8(tmp_path: pathlib.Path) -> None:
    p = tmp_path / "latin1.json"
    p.write_bytes(b'{"name": "r\xeave"}')  # latin-1 é byte, invalid as utf-8
    errors = validate_json(p)
    assert len(errors) == 1 and "latin1.json" in errors[0]


def test_validate_csv_ragged_row(tmp_path: pathlib.Path) -> None:
    good = tmp_path / "good.csv"
    good.write_text("t,e\n0.0,1.0\n0.1,0.9\n", encoding="utf-8")
    assert validate_csv(good) == []
    bad = tmp_path / "bad.csv"
    bad.write_text("t,e\n0.0,1.0\n0.1\n", encoding="utf-8")
    assert "columns" in validate_csv(bad)[0]


def test_validate_csv_empty_header(tmp_path: pathlib.Path) -> None:
    empty = tmp_path / "empty.csv"
    empty.write_text("\n", encoding="utf-8")
    assert "empty header" in validate_csv(empty)[0]


def test_validate_csv_rejects_non_utf8(tmp_path: pathlib.Path) -> None:
    p = tmp_path / "latin1.csv"
    p.write_bytes(b"t,e\nr\xeave,1.0\n")
    errors = validate_csv(p)
    assert len(errors) == 1 and "latin1.csv" in errors[0]


def test_validate_csv_survives_csv_module_errors(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The csv.Error branch: a reader-level failure must surface, not crash."""
    import csv as csv_mod
    p = tmp_path / "err.csv"
    p.write_text("t,e\n1.0,2.0\n", encoding="utf-8")

    def boom(*args: object, **kwargs: object) -> object:
        raise csv_mod.Error("synthetic reader failure")

    monkeypatch.setattr(csv_mod, "reader", boom)
    errors = validate_csv(p)
    assert len(errors) == 1 and "synthetic reader failure" in errors[0]


def test_validate_csv_sample_rows_limit(tmp_path: pathlib.Path) -> None:
    """Rows beyond sample_rows are not scanned: a ragged deep row stays hidden."""
    p = tmp_path / "deep.csv"
    p.write_text("t,e\n0.0,1.0\n0.1,0.9\n0.2\n", encoding="utf-8")
    assert validate_csv(p, sample_rows=2) == []


def test_validate_svg(tmp_path: pathlib.Path) -> None:
    good = tmp_path / "good.svg"
    good.write_text('<svg xmlns="http://www.w3.org/2000/svg"><rect/></svg>',
                    encoding="utf-8")
    assert validate_svg(good) == []
    bad = tmp_path / "bad.svg"
    bad.write_text("<svg><oops></svg>", encoding="utf-8")
    assert "XML parse error" in validate_svg(bad)[0]
    not_svg = tmp_path / "not.svg"
    not_svg.write_text("<html><body/></html>", encoding="utf-8")
    assert "root element" in validate_svg(not_svg)[0]


def test_validate_cff(tmp_path: pathlib.Path) -> None:
    good = tmp_path / "CITATION.cff"
    good.write_text(CFF_OK, encoding="utf-8")
    assert validate_cff(good) == []
    bad = tmp_path / "BAD.cff"
    bad.write_text("cff-version: 1.2.0\n", encoding="utf-8")
    assert "missing required CFF keys" in validate_cff(bad)[0]


def test_validate_cff_rejects_broken_yaml(tmp_path: pathlib.Path) -> None:
    bad = tmp_path / "BROKEN.cff"
    bad.write_text("cff-version: [unclosed\n", encoding="utf-8")
    errors = validate_cff(bad)
    assert len(errors) == 1 and "YAML parse error" in errors[0]


def test_validate_cff_rejects_non_mapping(tmp_path: pathlib.Path) -> None:
    bad = tmp_path / "LIST.cff"
    bad.write_text("- a\n- b\n", encoding="utf-8")
    errors = validate_cff(bad)
    assert len(errors) == 1 and "not a mapping" in errors[0]


def test_scan_tree_covers_all_artifacts(tmp_path: pathlib.Path) -> None:
    (tmp_path / "a.json").write_text("{ok}", encoding="utf-8")
    (tmp_path / "b.csv").write_text("t,e\n1\n", encoding="utf-8")
    (tmp_path / "c.svg").write_text("<svg/>", encoding="utf-8")
    (tmp_path / "README.md").write_text("text", encoding="utf-8")  # ignored
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "z.json").write_text("{", encoding="utf-8")
    errors = scan_tree(tmp_path)
    assert len(errors) == 2
    assert any("a.json" in e for e in errors)
    assert any("b.csv" in e for e in errors)
    assert not any("node_modules" in e for e in errors)


def test_scan_tree_covers_cff_files(tmp_path: pathlib.Path) -> None:
    """The .cff branch of scan_tree (both repo CITATION.cff files ride on it)."""
    (tmp_path / "CITATION.cff").write_text(CFF_OK, encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "BAD.cff").write_text("cff-version: 1.2.0\n", encoding="utf-8")
    errors = scan_tree(tmp_path)
    assert len(errors) == 1 and "BAD.cff" in errors[0]
    assert "missing required CFF keys" in errors[0]


def test_cli_data_quality_exit_codes(
        tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "CITATION.cff").write_text(CFF_OK, encoding="utf-8")
    assert main(["data-quality", "--root", str(tmp_path)]) == 0
    assert "DATA QUALITY: OK" in capsys.readouterr().out
    (tmp_path / "broken.json").write_text("{", encoding="utf-8")
    assert main(["data-quality", "--root", str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "DATA QUALITY: FAIL (1 findings)" in out
    assert "broken.json" in out
