"""Machine-readable data validation: JSON, CSV, SVG and CITATION.cff.

The repository ships hundreds of machine-readable artifacts (210 JSON
protocols, 72 CSV tables, 199 SVG figures, one CITATION.cff). The
``data-integrity`` CI job walks the tree with this module so that a
truncated upload, a trailing comma or an unreadable figure fails fast and
names the exact file.
"""
from __future__ import annotations

import csv
import json
import pathlib

# Preferred: hardened XML parsing. Kept optional so slim environments that
# only carry the scientific stack still import the module; the first-party
# SVGs are git-tracked and sha256-verified by MANIFEST.json, so stdlib
# parsing is an acceptable fallback (defusedxml removes the theoretical XXE
# surface when it is installed).
try:
    import defusedxml.ElementTree as ElementTree
except ImportError:  # pragma: no cover - exercised only without defusedxml
    import xml.etree.ElementTree as ElementTree  # nosec B405

CFF_REQUIRED_KEYS = ("cff-version", "message", "title", "type", "authors")


def validate_json(path: pathlib.Path) -> list[str]:
    """Parse errors of one JSON file (empty list = healthy)."""
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        return [f"{path}: {exc}"]
    return []


def validate_csv(path: pathlib.Path, sample_rows: int = 50) -> list[str]:
    """Structural errors of one CSV: ragged rows vs the header width."""
    errors: list[str] = []
    try:
        with path.open(encoding="utf-8", errors="strict", newline="") as fh:
            reader = csv.reader(fh)
            width: int | None = None
            for i, row in enumerate(reader):
                if i == 0:
                    width = len(row)
                    if width == 0:
                        errors.append(f"{path}: empty header row")
                        break
                    continue
                if len(row) != width:
                    errors.append(f"{path}: row {i + 1} has {len(row)} columns, header {width}")
                    break
                if i >= sample_rows:
                    break
    except (UnicodeDecodeError, csv.Error) as exc:
        errors.append(f"{path}: {exc}")
    return errors


def validate_svg(path: pathlib.Path) -> list[str]:
    """XML/figure errors of one SVG: parseable XML with an <svg> root."""
    try:
        # Fallback branch: first-party, git-tracked and sha256-verified SVGs;
        # defusedxml is used whenever installed.
        root = ElementTree.parse(path).getroot()  # nosec B314
    except ElementTree.ParseError as exc:
        return [f"{path}: XML parse error: {exc}"]
    if not root.tag.lower().endswith("svg"):
        return [f"{path}: root element is <{root.tag}>, expected an svg root"]
    return []


def validate_cff(path: pathlib.Path) -> list[str]:
    """CITATION.cff sanity: YAML-parsable (CFF is YAML) with required keys.

    pyyaml has been a HARD runtime dependency of nsb_kit since the
    2026-12-13 CI incident (listed in pyproject.toml and requirements-ci.txt);
    the ImportError fallback below stays only as a belt-and-braces guard for
    exotic environments — it must never fire in CI again.
    """
    try:
        import yaml
    except ImportError:  # pragma: no cover - pyyaml is a hard CI dependency
        return [f"{path}: pyyaml unavailable, CFF validation skipped"]
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return [f"{path}: YAML parse error: {exc}"]
    if not isinstance(doc, dict):
        return [f"{path}: CFF document is not a mapping"]
    missing = [k for k in CFF_REQUIRED_KEYS if k not in doc]
    if missing:
        return [f"{path}: missing required CFF keys: {', '.join(missing)}"]
    return []


def scan_tree(root: pathlib.Path) -> list[str]:
    """Validate every json/csv/svg/cff artifact under ``root``."""
    root = pathlib.Path(root)
    errors: list[str] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or any(part in {"node_modules", ".git"} for part in p.parts):
            continue
        suffix = p.suffix.lower()
        if suffix == ".json":
            errors += validate_json(p)
        elif suffix == ".csv":
            errors += validate_csv(p)
        elif suffix == ".svg":
            errors += validate_svg(p)
        elif suffix == ".cff":
            errors += validate_cff(p)
    return errors
