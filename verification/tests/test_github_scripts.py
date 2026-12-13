#!/usr/bin/env python3
"""Unit tests for the repository's own CI gates (.github/scripts).

Every script is imported as a module (no path hacks beyond sys.path) and
exercised two ways:

* against the real checkout — the green path the CI job asserts;
* against synthetic temporary trees (monkeypatched ROOT / chdir) — the red
  paths, so a regression in a gate's failure mode is caught here, not on a
  release night.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = REPO / ".github" / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_action_pins = _load("check_action_pins")
check_readmes = _load("check_readmes")
check_md_links = _load("check_md_links")
verify_manifest = _load("verify_manifest")
regen_manifest = _load("regen_manifest")


# ---------------------------------------------------------------------------
# check_action_pins.py
# ---------------------------------------------------------------------------

def test_pin_policy_accepts_current_workflows() -> None:
    assert check_action_pins.main() == 0


def test_pin_policy_rejects_tag_pinned_action(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / ".github" / "workflows" / "wf.yml").write_text(
        "steps:\n  - uses: actions/checkout@v7\n", encoding="utf-8")
    assert check_action_pins.main() == 1
    assert "not pinned" in capsys.readouterr().out


def test_pin_policy_regex_boundaries() -> None:
    assert check_action_pins.SHA_RE.search("@3d3c42e5aac5ba805825da76410c181273ba90b1")
    assert not check_action_pins.SHA_RE.search("@3d3c42e")  # short sha
    assert not check_action_pins.SHA_RE.search("@v7.0.1")


# ---------------------------------------------------------------------------
# check_readmes.py
# ---------------------------------------------------------------------------

def test_readme_policy_accepts_current_tree() -> None:
    assert check_readmes.main() == 0


def test_readme_policy_flags_missing_and_cyrillic(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "empty_dir").mkdir()
    (tmp_path / "russian").mkdir()
    (tmp_path / "russian" / "README.md").write_text(
        "Здесь русский текст\n", encoding="utf-8")
    monkeypatch.setattr(check_readmes, "ROOT", tmp_path)
    assert check_readmes.main() == 1
    out = capsys.readouterr().out
    assert "empty_dir" in out and "russian/README.md" in out


def test_readme_policy_allows_language_suffixes(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "README.ru.md").write_text("Полностью русский\n", encoding="utf-8")
    monkeypatch.setattr(check_readmes, "ROOT", tmp_path)
    assert check_readmes.main() == 0


# ---------------------------------------------------------------------------
# check_md_links.py
# ---------------------------------------------------------------------------

def test_md_links_accept_current_tree() -> None:
    assert check_md_links.main() == 0


def test_md_links_catch_dangling_target(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    import subprocess
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "doc.md").write_text("[x](missing.md)\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "doc.md"], check=True)
    monkeypatch.setattr(check_md_links, "ROOT", tmp_path)
    assert check_md_links.main() == 1
    assert "missing.md" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# verify_manifest.py / regen_manifest.py
# ---------------------------------------------------------------------------

def test_manifest_verify_accepts_current_tree() -> None:
    assert verify_manifest.main() == 0


def test_manifest_verify_rejects_tampered_copy(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import hashlib
    data = b"payload\n"
    digest = hashlib.sha256(data).hexdigest()
    (tmp_path / "f.txt").write_bytes(data)
    (tmp_path / "MANIFEST.json").write_text(
        json.dumps({"files": {"f.txt": {"sha256": digest}}}), encoding="utf-8")
    monkeypatch.setattr(verify_manifest, "ROOT", tmp_path)
    assert verify_manifest.main() == 0
    (tmp_path / "f.txt").write_bytes(b"tampered\n")
    assert verify_manifest.main() == 1


def test_regen_manifest_is_idempotent(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Two regenerations of the same tree produce the same files section."""
    (tmp_path / "a.txt").write_text("a\n", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.txt").write_text("b\n", encoding="utf-8")
    (tmp_path / "MANIFEST.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(regen_manifest, "ROOT", tmp_path)
    regen_manifest.main()
    first = (tmp_path / "MANIFEST.json").read_text(encoding="utf-8")
    regen_manifest.main()
    second = (tmp_path / "MANIFEST.json").read_text(encoding="utf-8")
    assert first == second
    assert set(json.loads(first)["files"]) == {"a.txt", "sub/b.txt"}


def test_regen_manifest_writes_date_and_files(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "a.txt").write_text("a\n", encoding="utf-8")
    (tmp_path / "MANIFEST.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(regen_manifest, "ROOT", tmp_path)
    assert regen_manifest.main() == 0
    doc = json.loads((tmp_path / "MANIFEST.json").read_text(encoding="utf-8"))
    assert "a.txt" in doc["files"] and doc["date"]


# ---------------------------------------------------------------------------
# update_action_pins.py (the nightly self-update bot)
# ---------------------------------------------------------------------------

update_action_pins = _load("update_action_pins")


def _canned_resolver(table: dict[str, tuple[str, str]] | None = None):
    """A resolver stub: canned answers, no network."""
    table = table or {
        "actions/checkout": ("a" * 40, "v7.0.2"),
        "actions/setup-node": ("b" * 40, "v4.9.1"),
    }

    def resolve(ref: str, major: int,
                token: str | None) -> tuple[str, str] | None:
        return table.get(ref)

    return resolve


def _pins_workdir(tmp_path: pathlib.Path) -> dict[pathlib.Path, str]:
    (tmp_path / "wf.yml").write_text(
        "steps:\n"
        "  - uses: actions/checkout@" + "1" * 40 + " # v7.0.1\n"
        "  - uses: actions/setup-node@" + "2" * 40 + " # v4\n"
        "  - uses: github/codeql-action/init@" + "3" * 40 + " # v3.1.0\n",
        encoding="utf-8")
    return {tmp_path / "wf.yml": (tmp_path / "wf.yml").read_text(encoding="utf-8")}


def test_pin_updater_plans_same_major_and_upgrades_bare_comment(
        tmp_path: pathlib.Path) -> None:
    texts = _pins_workdir(tmp_path)
    plan = update_action_pins.plan_rewrites(texts, None,
                                            resolver=_canned_resolver())
    # checkout: newer same-major release -> planned
    assert plan["actions/checkout"] == ("a" * 40, "v7.0.2")
    # setup-node: bare `# v4` comment counts as (4, 0, 0) -> documented exactly
    assert plan["actions/setup-node"] == ("b" * 40, "v4.9.1")
    # codeql/init: no resolver answer -> untouched
    assert "github/codeql-action/init" not in plan


def test_pin_updater_rewrites_preserve_indentation_and_contract(
        tmp_path: pathlib.Path) -> None:
    texts = _pins_workdir(tmp_path)
    plan = update_action_pins.plan_rewrites(texts, None,
                                            resolver=_canned_resolver())
    new = update_action_pins.rewrite_text(texts[tmp_path / "wf.yml"], plan)
    assert "  - uses: actions/checkout@" + "a" * 40 + " # v7.0.2" in new
    assert "  - uses: actions/setup-node@" + "b" * 40 + " # v4.9.1" in new
    assert "github/codeql-action/init@" + "3" * 40 in new  # untouched


def test_pin_updater_never_moves_backwards_or_across_majors(
        tmp_path: pathlib.Path) -> None:
    texts = _pins_workdir(tmp_path)
    older = _canned_resolver({"actions/checkout": ("a" * 40, "v7.0.0")})
    assert update_action_pins.plan_rewrites(texts, None, resolver=older) == {}
    cross = _canned_resolver({"actions/checkout": ("d" * 40, "v8.0.0")})
    assert update_action_pins.plan_rewrites(texts, None, resolver=cross) == {}


def test_pin_updater_apply_plan_write_and_dry_run(
        tmp_path: pathlib.Path) -> None:
    texts = _pins_workdir(tmp_path)
    plan = update_action_pins.plan_rewrites(texts, None,
                                            resolver=_canned_resolver())
    dry = update_action_pins.apply_plan(texts, plan, write=False)
    assert dry == [tmp_path / "wf.yml"]
    assert "@" + "a" * 40 not in (tmp_path / "wf.yml").read_text(encoding="utf-8")
    update_action_pins.apply_plan(texts, plan, write=True)
    written = (tmp_path / "wf.yml").read_text(encoding="utf-8")
    assert "@" + "a" * 40 + " # v7.0.2" in written
    assert "@" + "b" * 40 + " # v4.9.1" in written


def test_pin_updater_regex_boundaries() -> None:
    ok = ("  - uses: actions/checkout@" + "1" * 40 + " # v7.0.1")
    assert update_action_pins.USES_LINE_RE.match(ok)
    # short sha / tag pin / local action: never matched
    assert not update_action_pins.USES_LINE_RE.match(
        "  - uses: actions/checkout@v7")
    assert not update_action_pins.USES_LINE_RE.match(
        "  - uses: ./local-action")
    assert not update_action_pins.USES_LINE_RE.match(
        "  - uses: actions/checkout@" + "1" * 40)


def test_pin_updater_resolver_finds_newest_same_major(
        monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_api(url: str, token: str | None):
        if "/releases?" in url:
            return [{"tag_name": "v8.0.0", "draft": False, "prerelease": False},
                    {"tag_name": "v7.1.2", "draft": False, "prerelease": False},
                    {"tag_name": "v7.1.1", "draft": False, "prerelease": False}]
        if "/commits/" in url:
            return {"sha": "e" * 40}
        return []

    monkeypatch.setattr(update_action_pins, "_api_json", fake_api)
    got = update_action_pins.latest_same_major("actions/checkout", 7, None)
    assert got == ("e" * 40, "v7.1.2")


def test_pin_updater_resolver_skips_drafts_and_prereleases(
        monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_api(url: str, token: str | None):
        if "/releases?" in url:
            return [{"tag_name": "v7.2.0-rc1", "prerelease": True, "draft": False},
                    {"tag_name": "v7.2.0", "draft": True, "prerelease": False},
                    {"tag_name": "v7.1.0", "draft": False, "prerelease": False}]
        if "/commits/" in url:
            return {"sha": "f" * 40}
        return []

    monkeypatch.setattr(update_action_pins, "_api_json", fake_api)
    got = update_action_pins.latest_same_major("actions/checkout", 7, None)
    assert got == ("f" * 40, "v7.1.0")


def test_pin_updater_resolver_falls_back_to_tags(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """CodeQL publishes tags, not releases: the fallback path must resolve."""
    def fake_api(url: str, token: str | None):
        if "/releases?" in url:
            return []
        if "/tags?" in url:
            return [{"name": "v3.1.0"}]
        if "/commits/" in url:
            return {"sha": "9" * 40}
        return []

    monkeypatch.setattr(update_action_pins, "_api_json", fake_api)
    got = update_action_pins.latest_same_major(
        "github/codeql-action/init", 3, None)
    assert got == ("9" * 40, "v3.1.0")


def test_pin_updater_resolver_reports_api_failure(
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    import urllib.error

    def boom(url: str, token: str | None):
        raise urllib.error.HTTPError(url, 403, "rate limit", {}, None)

    monkeypatch.setattr(update_action_pins, "_api_json", boom)
    assert update_action_pins.latest_same_major("actions/checkout", 7, None) is None
    assert "WARN" in capsys.readouterr().out
