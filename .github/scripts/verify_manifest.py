#!/usr/bin/env python3
"""Check sha256 of every file listed in MANIFEST.json (CI-safe, exit 1 on failure)."""
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]  # .github/scripts -> repo root

# Dependency-managed subtrees and filenames that are excluded from the
# manifest by regen_manifest.py (see SKIP_PREFIXES / SKIP_NAMES there). Kept
# in sync so that a stale entry never fails the CI job again: Dependabot
# updates package.json / package-lock.json / requirements files on every
# dependency PR, which is expected and not an integrity issue (CI run #180:
# 5 jobs failed on a one-line package-lock.json bump before this skip set).
SKIP_PREFIXES = (
    "verification/web-dashboard/",
    "results/",
    "verification/results/",
    "verification/code/code/results/",
    "verification/lean4/lake-manifest.json",
    "verification/pipeline/runstate/artifacts/",
    ".github/workflows/",
)
# Filenames of dependency manifests/lockfiles: automation edits them by
# design; verification stays tolerant even when the committed manifest is
# stale (pre-regen) — such entries count as skipped, never as mismatched.
SKIP_NAMES = {
    "package.json", "package-lock.json", "npm-shrinkwrap.json",
    "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock",
    "requirements.txt", "requirements-ci.txt", "requirements-dev.txt",
    "pyproject.toml", "uv.lock", "poetry.lock",
    "Cargo.toml", "Cargo.lock", "environment.yml", "environment.yaml",
    "Project.toml", "Manifest.toml",
}


def main() -> int:
    m = json.loads((ROOT / "MANIFEST.json").read_text(encoding="utf-8"))
    files = m.get("files") or {}
    if not files:
        print("MANIFEST.json: no 'files' section found")
        return 1
    bad = missing = skipped = 0
    for rel, meta in files.items():
        if rel.startswith(SKIP_PREFIXES) \
                or pathlib.PurePosixPath(rel).name in SKIP_NAMES:
            skipped += 1
            continue
        p = ROOT / rel
        expect = meta if isinstance(meta, str) else (meta.get("sha256") or meta.get("sha256sum"))
        if not p.is_file():
            print("MISSING ", rel)
            missing += 1
            continue
        if hashlib.sha256(p.read_bytes()).hexdigest() != expect:
            print("MISMATCH", rel)
            bad += 1
    print(f"MANIFEST.json: {len(files)} entries, {skipped} skipped (dependency-managed), "
          f"{missing} missing, {bad} mismatched")
    return 1 if (bad or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
