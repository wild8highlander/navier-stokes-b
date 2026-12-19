#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P35 · pack the push-ready zip (excludes python caches)."""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent

EXCLUDE_DIRS = {"__pycache__", ".ipynb_checkpoints", ".git"}
EXCLUDE_SUFFIX = {".pyc", ".pyo"}


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else PKG.parent / "phase-gyre-atlas-real-gyre.zip"
    n = 0
    total = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(PKG.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(PKG.parent)
            if any(d in rel.parts for d in EXCLUDE_DIRS) or p.suffix in EXCLUDE_SUFFIX:
                continue
            z.write(p, arcname=str(rel))
            n += 1
            total += p.stat().st_size
    print(f"packed {n} files ({total/1e6:.1f} MB raw) -> {out} "
          f"({out.stat().st_size/1e6:.1f} MB zip)")


if __name__ == "__main__":
    main()
