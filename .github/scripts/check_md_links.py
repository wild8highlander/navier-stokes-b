#!/usr/bin/env python3
"""Docs links: every relative link in a tracked Markdown file must resolve.

Checks markdown links `[text](target)`, inline HTML `href="..."` / `src="..."`
and bare image autolinks `<img ...>`; skips absolute URLs (http/https/mailto),
pure anchors and plain e-mail autolinks. A link is broken when its target
file (anchor part stripped, percent-decoded) does not exist in the tree.
Deleted research files must not leave dangling references behind: this gate
keeps the tree navigable after every author deletion.
"""
import pathlib
import re
import subprocess
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[2]

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HTML_RE = re.compile(r"""(?:href|src)=["']([^"'#?]+)["']""")
AUTOLINK_RE = re.compile(r"<((?:img|a)\b[^>]*?)(?:/>|>)")
TAG_ATTR_RE = re.compile(r"""(?:href|src)=["']([^"'#?]+)["']""")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "ftp://", "//", "data:",
                 "{{", "{%", "<%")


def collect_targets(text: str):
    for m in LINK_RE.finditer(text):
        yield m.group(1)
    for m in HTML_RE.finditer(text):
        yield m.group(1)
    for m in AUTOLINK_RE.finditer(text):
        for a in TAG_ATTR_RE.finditer(m.group(1)):
            yield a.group(1)


def main() -> int:
    files = subprocess.run(["git", "-C", str(ROOT), "ls-files", "*.md"],
                           capture_output=True, text=True, check=True
                           ).stdout.splitlines()
    broken = []
    for rel in sorted(files):
        md = ROOT / rel
        text = md.read_text(encoding="utf-8", errors="ignore")
        # drop fenced blocks AND inline code spans: `B_theta[u](x)`-style
        # operator notation inside backticks is math, not a markdown link
        text = re.sub(r"```.*?```", " ", text, flags=re.S)
        text = re.sub(r"`[^`\n]*`", " ", text)
        for raw in collect_targets(text):
            target = urllib.parse.unquote(raw.split("#")[0].strip())
            if not target or target.startswith(SKIP_PREFIXES):
                continue
            if target.endswith((".png>", ".jpg>")):
                target = target.rstrip(">")
            if (ROOT / rel).parent and target.startswith("/"):
                continue  # root-absolute: used only inside generated sites
            resolved = (md.parent / target).resolve()
            if not resolved.exists():
                broken.append(f"{rel}: {raw}")
    if broken:
        print("broken relative links:", *("  " + s for s in broken), sep="\n")
        print(f"MD LINKS: FAIL ({len(broken)} broken)")
        return 1
    print(f"MD LINKS: OK ({len(files)} files, every relative link resolves)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
