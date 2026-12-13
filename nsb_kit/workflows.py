"""GitHub Actions workflow auditing: parsing, naming hygiene, action pinning.

The library mirror of the repository's own workflow gates:

* unquoted colons inside ``name:`` values (the failure mode that once kept
  all 247 runs red without a single job executing — see ci.yml header);
* ``uses:`` references not pinned to a full-length commit SHA (the Actions
  supply-chain policy enforced by .github/scripts/check_action_pins.py);
* ``gh`` CLI invocations without ``GH_REPO`` — gh resolves the repository
  from the git remotes of the working tree, so a workflow that runs without
  ``actions/checkout`` must carry ``GH_REPO`` in the step or job env, or
  every call dies with ``failed to run git: fatal: not a git repository``
  (the 2026-12-13 labels-bootstrap / auto-merge regression).

The first two checks are pure text transforms; the gh check parses the YAML
(pyyaml is a hard dependency of nsb_kit). All three are unit-testable on
synthetic workflow files without a checkout.
"""
from __future__ import annotations

import re

import yaml

NAME_RE = re.compile(r"^\s*(?:-\s+)?name:\s*(.+)$")
USES_RE = re.compile(r"^\s*(?:-\s+)?uses:\s*(\S+)\s*(?:#.*)?$", re.M)
SHA_RE = re.compile(r"@[0-9a-fA-F]{40}$")
GH_CALL_RE = re.compile(r"\bgh\s+[A-Za-z]")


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


def _script_invokes_gh(run_script: str) -> bool:
    """True when the step's run script actually calls the gh CLI.

    Comment lines are stripped first, so a comment like "gh label create is
    documented elsewhere" does not count as an invocation.
    """
    code = "\n".join(
        line for line in run_script.splitlines()
        if not line.lstrip().startswith("#")
    )
    return GH_CALL_RE.search(code) is not None


def gh_steps_without_gh_repo(text: str) -> list[str]:
    """Every ``gh`` CLI step that cannot resolve the repository without git.

    ``gh`` determines the repository from ``-R``/``GH_REPO`` or from the git
    remotes of the current directory. A workflow that runs without
    ``actions/checkout`` (an empty workspace) therefore needs ``GH_REPO`` in
    the step or job env — otherwise the call fails with
    ``failed to run git: fatal: not a git repository``. The contract is
    enforced unconditionally (even for workflows that do check out), which
    also keeps them immune to future ``persist-credentials`` changes.
    """
    try:
        doc = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return [f"workflow does not parse as YAML - cannot audit gh steps ({exc})"]
    if not isinstance(doc, dict):
        return []
    offenders: list[str] = []
    jobs = doc.get("jobs") or {}
    if not isinstance(jobs, dict):
        return []
    for job_name, job in sorted(jobs.items()):
        if not isinstance(job, dict):
            continue
        job_env = job.get("env") or {}
        steps = job.get("steps") or []
        for step in steps:
            if not isinstance(step, dict):
                continue
            run_script = step.get("run")
            if not isinstance(run_script, str) or not _script_invokes_gh(run_script):
                continue
            step_env = step.get("env") or {}
            if "GH_REPO" in job_env or "GH_REPO" in step_env:
                continue
            label = step.get("name") or run_script.strip().splitlines()[0][:60]
            offenders.append(f"job {job_name!r} step {label!r} calls gh without GH_REPO")
    return offenders


def audit_text(text: str) -> list[str]:
    """All workflow-hygiene violations of one workflow file, human-readable."""
    violations: list[str] = []
    for line, value in unquoted_colon_names(text):
        violations.append(f"line {line}: unquoted colon in name value {value!r}")
    for ref in unpinned_action_refs(text):
        violations.append(f"action reference not pinned to a full-length SHA: {ref}")
    for finding in gh_steps_without_gh_repo(text):
        violations.append(f"gh repository resolution: {finding}")
    return violations
