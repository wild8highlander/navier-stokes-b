#!/usr/bin/env python3
"""Self-update bot: bump pinned GitHub Actions to the latest same-major release.

The nightly counterpart of the Dependabot github-actions section — and the
only dependency-update path in this repository that pushes directly to the
current branch without a pull request (requested 2026-12-13). The policy:

* same major only — Dependabot stays responsible for major upgrades, whose
  PRs are CI-gated and merged by the automerge workflow by design;
* every rewrite keeps the pinning contract intact: a full-length commit SHA
  plus a `# vX.Y.Z` version comment (see check_action_pins.py);
* bare-major comments (`# v4`) are upgraded to the exact release
  (`# v4.4.0`) so the audit log always names the deployed version;
* dry-run by default; `--write` edits the workflow files in place.

The GitHub API is queried once per unique action; an API hiccup skips the
action with a warning instead of failing the nightly run.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import typing
import urllib.request

USES_LINE_RE = re.compile(
    r"^(?P<prefix>\s*(?:-\s+)?uses:\s*)"
    r"(?P<ref>[A-Za-z0-9._-]+/[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)?)"
    r"@(?P<sha>[0-9a-fA-F]{40})"
    r"(?P<comment>\s*#\s*v?(?P<major>\d+)(?:\.\d+\.\d+)?\s*)$",
    re.MULTILINE,
)

WORKFLOW_DIR = pathlib.Path(__file__).resolve().parents[1] / "workflows"

API_BASE = "https://api.github.com"

_TAG_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")
_LOOSE_TAG_RE = re.compile(r"v?(\d+)(?:\.(\d+))?(?:\.(\d+))?")

Resolver = typing.Callable[[str, int, str | None], "tuple[str, str] | None"]


def _api_json(url: str, token: str | None) -> typing.Any:
    """One authenticated-or-anonymous GitHub API GET (JSON)."""
    # B310 (SSRF via urlopen) is a false positive here: the URL is always the
    # literal https-only API_BASE constant plus a repo slug parsed out of this
    # repository's own workflow files - never user-controlled input.
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:  # nosec B310
        return json.load(resp)


def _tag_sem(tag: str) -> tuple[int, int, int]:
    """(major, minor, patch) of a `vX.Y.Z` tag, else (0, 0, 0)."""
    m = _TAG_RE.match(tag)
    if not m:
        return (0, 0, 0)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)))


def _comment_sem(comment: str) -> tuple[int, int, int]:
    """(major, minor, patch) of a pin comment; a bare `# v4` means (4, 0, 0)."""
    m = _LOOSE_TAG_RE.search(comment)
    if not m:
        return (0, 0, 0)
    parts = [m.group(1), m.group(2) or "0", m.group(3) or "0"]
    return (int(parts[0]), int(parts[1]), int(parts[2]))


def latest_same_major(ref: str, major: int, token: str | None) -> tuple[str, str] | None:
    """(commit SHA, tag) of the newest stable release inside the same major.

    Releases are scanned newest-first, then tags as the fallback for actions
    that publish no GitHub releases (CodeQL). Returns None when the major
    has no stable release or the API is unreachable — never raises, but an
    API failure is reported loudly (a silent skip would hide a stale bot).
    """
    for url in (f"{API_BASE}/repos/{ref}/releases?per_page=100",
                f"{API_BASE}/repos/{ref}/tags?per_page=100"):
        try:
            items = _api_json(url, token)
        except OSError as exc:
            print(f"  WARN {ref}: API unavailable ({exc.__class__.__name__}) - "
                  "the pin stays untouched this run")
            return None
        if not isinstance(items, list):
            return None
        for item in items:
            if item.get("draft") or item.get("prerelease"):
                continue
            tag = str(item.get("tag_name") or item.get("name") or "")
            m = _TAG_RE.match(tag)
            if not m or int(m.group(1)) != major:
                continue
            try:
                commit = _api_json(f"{API_BASE}/repos/{ref}/commits/{tag}", token)
            except OSError as exc:
                print(f"  WARN {ref}: cannot resolve {tag} to a commit "
                      f"({exc.__class__.__name__}) - pin stays untouched")
                return None
            sha = str(commit.get("sha") or "")
            if len(sha) != 40:
                return None
            return sha, f"v{m.group(1)}.{m.group(2)}.{m.group(3)}"
    return None


def plan_rewrites(texts: dict[pathlib.Path, str], token: str | None,
                  resolver: Resolver = latest_same_major) -> dict[str, tuple[str, str]]:
    """ref -> (new sha, new tag) for every pin that has a newer same-major."""
    majors: dict[str, int] = {}
    comments: dict[str, str] = {}
    for text in texts.values():
        for m in USES_LINE_RE.finditer(text):
            ref = m.group("ref")
            majors[ref] = int(m.group("major"))
            comments[ref] = m.group("comment")

    plan: dict[str, tuple[str, str]] = {}
    for ref, major in sorted(majors.items()):
        found = resolver(ref, major, token)
        if not found:
            continue
        sha, tag = found
        if _tag_sem(tag)[0] != major:
            continue  # defensive: never jump across a major boundary
        if _tag_sem(tag) < _comment_sem(comments[ref]):
            continue  # never move a pin backwards
        if _tag_sem(tag) == _comment_sem(comments[ref]):
            continue  # already exact: nothing to document
        plan[ref] = (sha, tag)
    return plan


def rewrite_text(text: str, plan: dict[str, tuple[str, str]]) -> str:
    """Rewrite the pinned `uses:` lines according to the plan (pure function)."""
    def repl(m: re.Match[str]) -> str:
        ref = m.group("ref")
        if ref not in plan:
            return m.group(0)
        sha, tag = plan[ref]
        return f"{m.group('prefix')}{ref}@{sha} # {tag}"

    return USES_LINE_RE.sub(repl, text)


def apply_plan(texts: dict[pathlib.Path, str],
               plan: dict[str, tuple[str, str]], write: bool) -> list[pathlib.Path]:
    """Rewrite files in place when --write; return the changed file paths."""
    changed: list[pathlib.Path] = []
    for path, text in texts.items():
        new_text = rewrite_text(text, plan)
        if new_text == text:
            continue
        if write:
            path.write_text(new_text, encoding="utf-8", newline="\n")
        changed.append(path)
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Bump pinned GitHub Actions to the latest same-major release.")
    parser.add_argument("--write", action="store_true",
                        help="edit the workflow files (default: dry-run)")
    parser.add_argument("--dir", type=pathlib.Path, default=WORKFLOW_DIR,
                        help="workflow directory (default: .github/workflows)")
    args = parser.parse_args(argv)

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    texts = {p: p.read_text(encoding="utf-8") for p in sorted(args.dir.glob("*.yml"))}
    plan = plan_rewrites(texts, token)

    if not plan:
        print("SELF-UPDATE: every action pin is already at the latest "
              "same-major release")
        return 0

    for ref, (sha, tag) in sorted(plan.items()):
        print(f"  {ref} -> {tag} ({sha[:12]})")
    changed = apply_plan(texts, plan, args.write)
    mode = "written" if args.write else "planned (dry-run; pass --write to apply)"
    print(f"SELF-UPDATE: {len(changed)} file(s) {mode}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
