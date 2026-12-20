#!/usr/bin/env python3
"""Regenerate MANIFEST.json for the current tree (keeps metadata, refreshes files+date)."""
import datetime
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
# Cache / build / VCS directories that must never enter MANIFEST.json.
# (.ruff_cache was the 2026-09 CI failure: ruff-created files listed in the
# manifest but absent from any fresh checkout, so verify_manifest.py exited 1.)
SKIP_PARTS = {
    ".git", "node_modules", "__pycache__", ".pytest_cache", ".ruff_cache",
    ".mypy_cache", ".pytype", ".hypothesis", ".venv", "venv", ".idea",
    ".vscode", ".cache", "dist", "build", "target", "dist-newstyle",
    ".lake", "output", "site/node_modules", ".next",
    # coverage tool artifacts: git-ignored and absent from any fresh
    # checkout, so listing them would fail verify_manifest on every clone
    ".coverage", "coverage.xml", ".tsbuildinfo",
}
# Subtrees excluded from the integrity manifest:
#  * verification/web-dashboard is a Node app whose package.json is updated by
#    Dependabot PRs; pinning it into the sha256 manifest broke the
#    manifest-integrity job on every dependency PR (2026-09 CI failures #14-#16).
#  * git-ignored local artifacts (2026-12 fix): the root results/ run
#    directory (created by pytest), verification/results/ and
#    verification/code/code/results/ (both in .gitignore), and the lake
#    manifest (created by `lake update`) must never enter the sha256
#    manifest — otherwise the manifest-integrity job fails on every fresh
#    checkout. NB: tracked result directories (data/results/,
#    research_col_smar/results/, verification/*/results/) STAY in the
#    manifest — only the exact git-ignored prefixes are excluded.
SKIP_PREFIXES = (
    "verification/web-dashboard/",
    "results/",
    "verification/results/",
    "verification/code/code/results/",
    "verification/lean4/lake-manifest.json",
    "verification/pipeline/runstate/artifacts/",
    # workflow files are rewritten by automation routinely (Dependabot
    # action-bump PRs, the nightly self-update bot); guarded by the
    # workflow-hygiene and actions-pinning jobs, not by a sha256 snapshot
    ".github/workflows/",
    # runtime run logs (2026-12 CI run #261): regenerable console logs that
    # exist only on the author machine and were never tracked — same class
    # as the git-ignored results/ run directory
    "research_col_smar/logs/",
)
# Filenames of dependency manifests/lockfiles — the files automation is
# SUPPOSED to edit (Dependabot PRs). Each carries its own integrity guarantee
# (the lockfile itself), so pinning them into the sha256 manifest only made
# every dependency PR red (CI run #180: 5 jobs failed on a one-line
# package-lock.json bump). Keep in sync with nsb_kit.manifest.SKIP_NAMES and
# verify_manifest.py.
SKIP_NAMES = {
    "package.json", "package-lock.json", "npm-shrinkwrap.json",
    "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock",
    "requirements.txt", "requirements-ci.txt", "requirements-dev.txt",
    "pyproject.toml", "uv.lock", "poetry.lock",
    "Cargo.toml", "Cargo.lock", "environment.yml", "environment.yaml",
    "Project.toml", "Manifest.toml",
}
# setuptools build artifacts (git-ignored, absent from any fresh checkout —
# same failure class as .coverage above): a local `pip install -e .` before
# regen must not poison the integrity manifest with egg-info entries.
# .tsbuildinfo — TypeScript incremental build info (2026-12-13 failure class):
# a local `npx tsc --noEmit` before regen wrote
# research_webapp_fluid/nextjs-source/tsconfig.tsbuildinfo; the file is
# git-ignored and absent from every fresh clone, so listing it made the
# manifest-integrity job report a missing file on CI.
SKIP_PART_SUFFIXES = (".egg-info", ".tsbuildinfo")


def main() -> int:
    mpath = ROOT / "MANIFEST.json"
    m = json.loads(mpath.read_text(encoding="utf-8"))
    files = {}
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or any(part in SKIP_PARTS for part in p.parts) \
                or any(part.endswith(sfx) for part in p.parts for sfx in SKIP_PART_SUFFIXES):
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel == "MANIFEST.json" or rel.startswith(SKIP_PREFIXES) \
                or p.name in SKIP_NAMES:
            continue
        b = p.read_bytes()
        files[rel] = {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
    m["files"] = files
    m["date"] = datetime.date.today().isoformat()
    mpath.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"MANIFEST.json regenerated: {len(files)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
