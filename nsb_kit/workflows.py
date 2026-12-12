"""GitHub Actions workflow auditing: parsing, naming hygiene, action pinning.

The library mirror of the repository's own workflow gates:

* unquoted colons inside ``name:`` values (the failure mode that once kept
  all 247 runs red without a single job executing — see ci.yml header);
* ``uses:`` references not pinned to a full-length commit SHA (the Actions
  supply-chain policy enforced by .github/scripts/check_action_pins.py).

Both checks are pure text transforms so they are unit-testable on synthetic
workflow files without a checkout.
"""
from __future__ import annotations

import re

NAME_RE = re.compile(r"^\s*(?:-\s+)?name:\s*(.+)$")
USES_RE = re.compile(r"^\s*(?:-\s+)?uses:\s*(\S+)\s*(?:#.*)?$", re.M)
SHA_RE = re.compile(r"@[0-9a-fA-F]{40}$")


def unquoted_colon_names(text: str) -> list[tuple[int, str]]:
    """Every (line, value) where a ``name:`` value carries an unquoted ``": "``.

    A plain (unquoted) YAML scalar with a colon-space sequence parses the
    rest of the line as a nested mapping — invalid workflow structure that
    GitHub surfaces as an opaque workflow-file error. Quoting is mandatory.
    """
    findings: list[tuple[int, str]] = []
    for i, line in enumerate(text.splitlines(), 1):
        m = NAME_RE.match(line)
        if m and not m.group(1).lstrip().startswith(("'", '"')):
            value = m.group(1).strip()
            if ": " in value:
                findings.append((i, value))
    return findings


def unpinned_action_refs(text: str) -> list[str]:
    """Every ``uses:`` reference not pinned to a full-length commit SHA.

    Local composite actions (``uses: ./path``) are exempt, mirroring the
    repository policy.
    """
    return [m.group(1) for m in USES_RE.finditer(text)
            if not m.group(1).startswith("./") and not SHA_RE.search(m.group(1))]


def audit_text(text: str) -> list[str]:
    """All workflow-hygiene violations of one workflow file, human-readable."""
    violations: list[str] = []
    for line, value in unquoted_colon_names(text):
        violations.append(f"line {line}: unquoted colon in name value {value!r}")
    for ref in unpinned_action_refs(text):
        violations.append(f"action reference not pinned to a full-length SHA: {ref}")
    return violations
