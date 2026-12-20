"""MANIFEST.json integrity: load, verify and regenerate (library layer).

This module is the reusable twin of the CI gate
``.github/scripts/verify_manifest.py`` / ``regen_manifest.py``: same walk
rules, same skip lists, same sha256 contract — but importable, typed and
unit-tested, so the tests (not the release night) are where regressions
surface first.

The skip lists MUST stay in sync with the CI scripts; both sides point at
each other in their comments and the test suite exercises both on the same
temporary trees.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
from dataclasses import dataclass, field

# Cache / build / VCS directories that never enter a manifest.
SKIP_PARTS: frozenset[str] = frozenset({
    ".git", "node_modules", "__pycache__", ".pytest_cache", ".ruff_cache",
    ".mypy_cache", ".pytype", ".hypothesis", ".venv", "venv", ".idea",
    ".vscode", ".cache", "dist", "build", "target", "dist-newstyle",
    ".lake", "output", ".next",
    # coverage tool artifacts: git-ignored and absent from any fresh
    # checkout, so listing them would fail verify_manifest on every clone
    ".coverage", "coverage.xml", ".tsbuildinfo",
})

# Path-component suffixes of build artifacts (git-ignored, absent from any
# fresh checkout — same failure class as .coverage above): setuptools
# egg-info directories and TypeScript incremental build info
# (tsconfig.tsbuildinfo, the 2026-12-13 failure class).
SKIP_PART_SUFFIXES: tuple[str, ...] = (".egg-info", ".tsbuildinfo")

# Dependency-managed / git-ignored subtrees excluded from the integrity
# manifest (see regen_manifest.py for the full history of each entry).
# .github/workflows/ is rewritten by automation on a routine basis
# (Dependabot action-bump PRs, the nightly self-update bot); the workflows
# are guarded by the workflow-hygiene and actions-pinning jobs instead of a
# sha256 snapshot.
SKIP_PREFIXES: tuple[str, ...] = (
    "verification/web-dashboard/",
    "results/",
    "verification/results/",
    "verification/code/code/results/",
    "verification/lean4/lake-manifest.json",
    "verification/pipeline/runstate/artifacts/",
    ".github/workflows/",
    # runtime run logs (2026-12 CI run #261): research_col_smar/logs/ holds
    # regenerable console logs that exist only on the author machine — they
    # were never tracked, so listing them failed verify_manifest on every
    # fresh checkout. Same class as the git-ignored results/ run directory.
    "research_col_smar/logs/",
)

# Filenames of dependency manifests and lockfiles — the exact files
# automation is SUPPOSED to edit (Dependabot PRs, lockfile refreshes). Each
# of them already carries its own integrity guarantee (the lockfile itself),
# so pinning them into the sha256 manifest only made every dependency PR
# red: CI run #180 failed 5 jobs (Tests py3.11/py3.12, Coverage, Manifest
# integrity, Manifest freshness) on a one-line package-lock.json bump.
# Must stay in sync with .github/scripts/regen_manifest.py and
# .github/scripts/verify_manifest.py.
SKIP_NAMES: frozenset[str] = frozenset({
    "package.json", "package-lock.json", "npm-shrinkwrap.json",
    "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock",
    "requirements.txt", "requirements-ci.txt", "requirements-dev.txt",
    "pyproject.toml", "uv.lock", "poetry.lock",
    "Cargo.toml", "Cargo.lock", "environment.yml", "environment.yaml",
    "Project.toml", "Manifest.toml",
})


@dataclass
class VerifyReport:
    """The outcome of a manifest-vs-tree verification pass."""

    total: int = 0
    skipped: int = 0
    missing: list[str] = field(default_factory=list)
    mismatched: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.missing and not self.mismatched

    def as_text(self) -> str:
        lines = [f"entries={self.total} skipped={self.skipped} "
                 f"missing={len(self.missing)} mismatched={len(self.mismatched)}"]
        lines += [f"MISSING   {rel}" for rel in self.missing]
        lines += [f"MISMATCH  {rel}" for rel in self.mismatched]
        return "\n".join(lines)


def load_manifest(root: pathlib.Path) -> dict[str, dict[str, object]]:
    """Read MANIFEST.json and return its ``files`` mapping."""
    manifest = json.loads((pathlib.Path(root) / "MANIFEST.json").read_text(encoding="utf-8"))
    files = manifest.get("files") or {}
    if not isinstance(files, dict):
        raise ValueError("MANIFEST.json has no usable 'files' mapping")
    return files


def compute_files(root: pathlib.Path) -> dict[str, dict[str, object]]:
    """The sha256/bytes mapping for the current tree (regen rules applied)."""
    root = pathlib.Path(root)
    files: dict[str, dict[str, object]] = {}
    for p in sorted(root.rglob("*")):
        if not p.is_file() or any(part in SKIP_PARTS for part in p.parts) \
                or any(part.endswith(sfx) for part in p.parts for sfx in SKIP_PART_SUFFIXES):
            continue
        rel = p.relative_to(root).as_posix()
        if rel == "MANIFEST.json" or rel.startswith(SKIP_PREFIXES) \
                or p.name in SKIP_NAMES:
            continue
        data = p.read_bytes()
        files[rel] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    return files


def verify_tree(root: pathlib.Path,
                manifest: dict[str, dict[str, object]] | None = None) -> VerifyReport:
    """Verify every manifest entry against the tree (CI-identical semantics)."""
    root = pathlib.Path(root)
    if manifest is None:
        manifest = load_manifest(root)
    report = VerifyReport(total=len(manifest))
    for rel, meta in manifest.items():
        if rel.startswith(SKIP_PREFIXES) \
                or pathlib.PurePosixPath(rel).name in SKIP_NAMES \
                or any(pathlib.PurePosixPath(rel).name.endswith(sfx)
                       for sfx in SKIP_PART_SUFFIXES):
            # Tolerant by design: even a stale manifest that still lists an
            # automation-edited file (e.g. pre-regen checkout of this fix)
            # must not fail a dependency PR.
            report.skipped += 1
            continue
        expect = meta if isinstance(meta, str) else (meta.get("sha256") or meta.get("sha256sum"))
        p = root / rel
        if not p.is_file():
            report.missing.append(rel)
            continue
        if hashlib.sha256(p.read_bytes()).hexdigest() != expect:
            report.mismatched.append(rel)
    return report


def regenerate(root: pathlib.Path, write: bool = True,
               date: str | None = None) -> dict[str, object]:
    """Regenerate the manifest (files + date) and optionally rewrite it.

    Returns the full manifest document. ``date`` defaults to today (UTC
    date of the running machine, matching the CI script's behaviour).
    """
    root = pathlib.Path(root)
    mpath = root / "MANIFEST.json"
    m: dict[str, object] = json.loads(mpath.read_text(encoding="utf-8"))
    m["files"] = compute_files(root)
    m["date"] = date or datetime.date.today().isoformat()
    if write:
        mpath.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return m
