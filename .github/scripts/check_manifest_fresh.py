#!/usr/bin/env python3
"""Manifest freshness: the committed MANIFEST.json must match the tree.

regen_manifest.py is the release-time procedure; this gate runs on every
push and fails when a file was added, removed or edited without the
manifest being regenerated. The comparison covers the 'files' section only
(the 'date' field moves daily by design and is ignored here), so the job
is timezone- and weekday-stable.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from nsb_kit.manifest import compute_files  # noqa: E402


def main() -> int:
    committed = json.loads((ROOT / "MANIFEST.json").read_text(encoding="utf-8"))
    files = committed.get("files") or {}
    fresh = compute_files(ROOT)
    added = sorted(set(fresh) - set(files))
    removed = sorted(set(files) - set(fresh))
    changed = sorted(rel for rel in set(fresh) & set(files)
                     if fresh[rel]["sha256"] != files[rel].get("sha256"))
    if added or removed or changed:
        for rel in added:
            print("NOT IN MANIFEST   ", rel)
        for rel in removed:
            print("STALE ENTRY       ", rel)
        for rel in changed:
            print("HASH DRIFT        ", rel)
        print(f"MANIFEST FRESHNESS: FAIL "
              f"({len(added)} added, {len(removed)} removed, {len(changed)} changed)")
        return 1
    print(f"MANIFEST FRESHNESS: OK ({len(fresh)} files match the tree)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
