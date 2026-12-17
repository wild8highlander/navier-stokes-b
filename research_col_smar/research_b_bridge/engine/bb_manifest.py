"""bb_manifest - the SHA-256 manifest of the module.

The manifest is the provenance backbone: every file of the module is
hashed, so a reader can verify that the committed code produced the
committed protocols and that nothing was edited afterwards.
"""
from __future__ import annotations

import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MANIFEST = os.path.join(ROOT, "MANIFEST.sha256")
EXCLUDE_DIRS = {"__pycache__", ".git", "cache", "node_modules", ".pytest_cache"}
EXCLUDE_FILES = {"MANIFEST.sha256"}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iter_files(root: str = ROOT):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        for name in sorted(filenames):
            if name in EXCLUDE_FILES or name.endswith(".pyc"):
                continue
            full = os.path.join(dirpath, name)
            yield full, os.path.relpath(full, root)


def build(root: str = ROOT, out_path: str | None = None) -> str:
    lines = []
    for full, rel in iter_files(root):
        lines.append(f"{sha256_of(full)}  {rel}")
    out = out_path or os.path.join(root, "MANIFEST.sha256")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return out


def verify(root: str = ROOT, manifest: str | None = None) -> dict:
    path = manifest or os.path.join(root, "MANIFEST.sha256")
    bad, missing, checked = [], [], 0
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            digest, rel = line.split("  ", 1)
            full = os.path.join(root, rel)
            if not os.path.exists(full):
                missing.append(rel)
                continue
            checked += 1
            if sha256_of(full) != digest:
                bad.append(rel)
    extra = []
    listed = set()
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                listed.add(line.strip().split("  ", 1)[1])
    for full, rel in iter_files(root):
        if rel not in listed:
            extra.append(rel)
    return {"checked": checked, "mismatched": bad, "missing": missing,
            "unlisted": extra,
            "ok": not bad and not missing and not extra}

