"""Documentation-tree auditing: README presence, Cyrillic prose, dead links.

The library mirror of ``.github/scripts/check_readmes.py`` and
``check_md_links.py``. The CI scripts remain the authoritative gates (they
run on the real checkout), but the same rules now live in a typed, tested
library so other tooling — the ``nsb-kit audit`` CLI, pre-commit hooks,
nightly reports — can reuse exactly one implementation.
"""
from __future__ import annotations

import pathlib
import re
import urllib.parse

CYRILLIC = re.compile(r"[\u0400-\u04FF]")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HTML_RE = re.compile(r"""(?:href|src)=["']([^"'#?]+)["']""")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "ftp://", "//", "data:",
                 "{{", "{%", "<%")


def dirs_without_readme(root: pathlib.Path,
                        skip_parts: frozenset[str] | set[str] | None = None) -> list[str]:
    """Every directory under ``root`` lacking a README* (relative posix paths).

    ``.github`` subtrees are exempt: GitHub renders ``.github/README.md``
    on the homepage *instead of* the project README, so automation
    directories carry none on purpose.
    """
    skip = skip_parts if skip_parts is not None else {"node_modules", ".git"}
    root = pathlib.Path(root)
    missing: list[str] = []
    for d in sorted(p for p in root.rglob("*") if p.is_dir()):
        if any(part in skip for part in d.parts):
            continue
        if ".github" in d.parts:
            continue
        if not any(d.glob("README*")):
            missing.append(d.relative_to(root).as_posix() or ".")
    return missing


def cyrillic_readme_prose(root: pathlib.Path,
                          skip_parts: frozenset[str] | set[str] | None = None) -> list[str]:
    """Primary README*.md files whose prose (outside code and links) is Cyrillic.

    Language-suffixed translations (README.ru.md, README.zh.md) are allowed
    by repository policy and skipped here as in the CI gate.
    """
    skip = skip_parts if skip_parts is not None else {"node_modules", ".git"}
    root = pathlib.Path(root)
    offenders: list[str] = []
    for md in sorted(root.rglob("README*.md")):
        if any(part in skip for part in md.parts):
            continue
        if re.match(r"README\.(ru|zh)\.md$", md.name):
            continue
        text = md.read_text(encoding="utf-8", errors="ignore")
        text = re.sub(r"```.*?```", " ", text, flags=re.S)
        text = re.sub(r"`[^`]*`", " ", text)
        text = re.sub(r"\]\([^)]*\)", "](...)", text)
        if CYRILLIC.search(text):
            offenders.append(md.relative_to(root).as_posix())
    return offenders


def broken_relative_md_links(root: pathlib.Path) -> list[str]:
    """Every relative markdown link or img target that does not resolve."""
    root = pathlib.Path(root)
    broken: list[str] = []
    for md in sorted(root.rglob("*.md")):
        if any(part in {"node_modules", ".git"} for part in md.parts):
            continue
        text = md.read_text(encoding="utf-8", errors="ignore")
        text = re.sub(r"```.*?```", " ", text, flags=re.S)
        text = re.sub(r"`[^`\n]*`", " ", text)
        targets = list(LINK_RE.finditer(text)) + list(HTML_RE.finditer(text))
        for m in targets:
            raw = m.group(1)
            target = urllib.parse.unquote(raw.split("#")[0].strip())
            if not target or target.startswith(SKIP_PREFIXES) or target.startswith("/"):
                continue
            resolved = md.parent / target
            if not resolved.exists():
                broken.append(f"{md.relative_to(root).as_posix()}: {raw}")
    return broken
