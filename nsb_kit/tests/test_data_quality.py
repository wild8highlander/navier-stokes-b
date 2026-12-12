"""Data-quality validators: JSON, CSV, SVG, CITATION.cff, tree scan."""
from __future__ import annotations

import pathlib

import pytest

from nsb_kit.data_quality import scan_tree, validate_cff, validate_csv, validate_json, validate_svg

yaml = pytest.importorskip("yaml")


def test_validate_json(tmp_path: pathlib.Path) -> None:
    good = tmp_path / "good.json"
    good.write_text('{"a": 1, "b": [1, 2]}', encoding="utf-8")
    assert validate_json(good) == []
    bad = tmp_path / "bad.json"
    bad.write_text('{"a": 1,', encoding="utf-8")
    assert validate_json(bad) and "Expecting" in validate_json(bad)[0]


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
    good.write_text(
        'cff-version: 1.2.0\nmessage: cite me\ntitle: t\ntype: software\n'
        'authors:\n  - family-names: Doe\n',
        encoding="utf-8")
    assert validate_cff(good) == []
    bad = tmp_path / "BAD.cff"
    bad.write_text("cff-version: 1.2.0\n", encoding="utf-8")
    assert "missing required CFF keys" in validate_cff(bad)[0]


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
