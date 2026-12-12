#!/usr/bin/env python3
"""Actions pinning audit: every `uses:` in every workflow must reference a
full-length commit SHA.

The repository's GitHub Actions policy blocks tag-pinned actions at "Set up
job" ("all actions must be pinned to a full-length commit SHA"), which turns
a missing pin into a red run instead of a security review. This gate makes
the same rule in-repo and instant: a workflow that references an action by
branch, tag or version fails here, before the runner is even allocated.
Local composite actions (`uses: ./path`) are exempt.
"""
import glob
import re

USES_RE = re.compile(r"^\s*(?:-\s+)?uses:\s*(\S+)\s*(?:#.*)?$", re.M)
SHA_RE = re.compile(r"@[0-9a-fA-F]{40}$")


def main() -> int:
    violations = []
    checked = 0
    for path in sorted(glob.glob(".github/workflows/*.yml")):
        text = open(path, encoding="utf-8").read()
        for m in USES_RE.finditer(text):
            ref = m.group(1)
            checked += 1
            if ref.startswith("./"):
                continue  # local composite action, lives in this repo
            if not SHA_RE.search(ref):
                violations.append(f"{path}: {ref} is not pinned to a full-length commit SHA")
    if violations:
        print("unpinned actions:", *("  " + v for v in violations), sep="\n")
        print(f"ACTIONS PINNING: FAIL ({len(violations)} of {checked})")
        return 1
    print(f"ACTIONS PINNING: OK ({checked} uses, all pinned to full-length commit SHAs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
