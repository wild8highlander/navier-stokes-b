#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools/build_release.py — regenerate the whole b_bridge_release bundle
from the live data, in one command.

Steps (mirrors what the v4.2 upgrade of 2026-12-13 did, now codified):

  1. verify       — bb_cli.py verify (claims/gates/manifest) — must print OK
  2. patch        — chapters No.20/No.21 + v4.2 stats into the monograph docx
                    (idempotent: skips if "Chapter 20" already present)
  3. slides       — the two new slides + colophon v4.2 into the pptx decks
  4. polish_docx  — editorial/metadata polish of the docx (v3, idempotent)
  5. polish_pptx  — deck metadata scrub (v3, idempotent)
  6. pdf          — soffice convert docx/pptx -> pdf
  7. scrub        — neutral PDF metadata on every PDF of the bundle
  8. latex        — regenerate latex/*.tex from the docx/pptx (tectonic-ready)
                    then build the four LaTeX PDFs (optional, --pdf skips)

The heavy lifting lives in the same scripts that produced v4.2; they are
versioned alongside the module so the bundle is reproducible:

    python3 tools/build_release.py            # all steps
    python3 tools/build_release.py --only latex

Requirements: python-docx, python-pptx, pikepdf, LibreOffice (soffice);
tectonic for the LaTeX PDFs.
"""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # .../research_b_bridge/tools
ROOT = HERE.parent                              # .../research_b_bridge
REL = ROOT / "b_bridge_release"
GEN = Path("/home/z/my-project/scripts")        # fallback: search ./tools/gen

def sh(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd))
    return subprocess.run([str(c) for c in cmd], check=True, **kw)

def step_verify():
    sh(["python3", ROOT / "engine" / "bb_cli.py", "verify"])
    # the manifest is rebuilt by 'make manifest' when files change; keep in sync
    sh(["python3", ROOT / "engine" / "bb_cli.py", "manifest", "--build"])
    r = subprocess.run(["python3", str(ROOT / "engine" / "bb_cli.py"), "verify"],
                       capture_output=True, text=True)
    if "VERIFY: OK" not in r.stdout:
        sys.exit("verify failed after manifest rebuild:\n" + r.stdout[-2000:])

def _locate(name):
    for c in (HERE / name, GEN / name):
        if c.exists():
            return c
    sys.exit(f"generator {name} not found (looked in tools/ and {GEN})")

def step_patch_docx():
    # the docx patcher is idempotent by design (chapter insert checks heading)
    sh(["python3", _locate("patch_release_docx.py")])

def step_patch_pptx():
    sh(["python3", _locate("patch_release_pptx.py")])

def step_polish_docx():
    # editorial/metadata polish: claim-box title bars, table autofit+zebra,
    # running-head v4.2, body indents, artifact drop (idempotent)
    sh(["python3", _locate("polish_release_docx.py")])

def step_polish_pptx():
    sh(["python3", _locate("polish_release_pptx.py")])

def step_pdf():
    for sub in ("monograph_EN", "monograph_RU", "presentation_EN", "presentation_RU"):
        for f in sorted((REL / sub).glob("*.docx")) + sorted((REL / sub).glob("*.pptx")):
            sh(["soffice", "--headless", "--convert-to", "pdf", "--outdir", REL / sub, f])

def step_scrub():
    # neutral DocInfo/XMP on every PDF (soffice and tectonic alike)
    sh(["python3", _locate("scrub_pdf_metadata.py")])

def step_latex():
    sh(["python3", _locate("gen_release_latex.py")])

STEPS = {
    "verify": step_verify,
    "docx": step_patch_docx,
    "pptx": step_patch_pptx,
    "polish_docx": step_polish_docx,
    "polish_pptx": step_polish_pptx,
    "pdf": step_pdf,
    "scrub": step_scrub,
    "latex": step_latex,
}
ORDER = ["verify", "docx", "pptx", "polish_docx", "polish_pptx", "pdf",
         "scrub", "latex"]

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", choices=ORDER, help="run a single step")
    args = ap.parse_args()
    steps = [args.only] if args.only else ORDER
    for name in steps:
        print(f"== step: {name}")
        STEPS[name]()
    print("bundle rebuilt under", REL)

if __name__ == "__main__":
    main()
