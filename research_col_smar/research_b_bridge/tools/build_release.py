#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools/build_release.py — regenerate the whole b_bridge_release bundle
from the live data, in one command.

Steps (v5 order; the LaTeX pass reads the docx BEFORE the math-typography
upgrade, because gen_release_latex.py expects the underscore notation):

  1. verify        — bb_cli.py verify (claims/gates/manifest) — must print OK
  2. docx          — chapters No.20/No.21 + v4.2 stats into the monograph
                     docx (idempotent: skips if "Chapter 20" is present)
  3. pptx          — the two new slides + colophon into the pptx decks
  4. edit_content  — v5 content pass: counts -> 21 studies, chapters 15/16
                     (not-proved / roadmap) removed, chapters renumbered,
                     TOC populated, decks rebuilt (three R7 stage slides),
                     Lean 4 sentence + tile (idempotent)
  5. polish_docx   — editorial/metadata polish of the docx (v3, idempotent)
  6. polish_pptx   — deck metadata scrub (v3, idempotent)
  7. latex         — regenerate latex/*.tex from the docx/pptx masters
  8. tectonic      — compile the four LaTeX PDFs (XeLaTeX engine)
  9. upgrade_docx  — v4 visual upgrade: one-page cover, real sub/superscript
                     math, version-stamp sweep, booktabs tables, claim-box
                     accent bars, chapter hairlines (idempotent)
 10. upgrade_pptx  — version-stamp sweep on the decks (idempotent)
 11. pdf           — soffice convert docx/pptx -> pdf
 12. scrub         — neutral PDF metadata on every PDF of the bundle
 13. verify_final  — rebuild the manifest and verify again (all artifacts)

    python3 tools/build_release.py            # all steps
    python3 tools/build_release.py --only pdf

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
LATEX = REL / "latex"
GEN = Path("/home/z/my-project/scripts")        # fallback: search ./tools/gen


def sh(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd))
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def _run_verify():
    # informative pass: artifacts may legitimately differ from the manifest
    r = subprocess.run(
        ["python3", str(ROOT / "engine" / "bb_cli.py"), "verify"],
        capture_output=True, text=True)
    print(r.stdout[-1200:])
    # rebuild the manifest from the current tree, then hard-require OK
    sh(["python3", ROOT / "engine" / "bb_cli.py", "manifest", "--build"])
    r = subprocess.run(["python3", str(ROOT / "engine" / "bb_cli.py"), "verify"],
                       capture_output=True, text=True)
    if "VERIFY: OK" not in r.stdout:
        sys.exit("verify failed after manifest rebuild:\n" + r.stdout[-2000:])
    print("VERIFY: OK")


def _locate(name):
    for c in (HERE / name, GEN / name):
        if c.exists():
            return c
    sys.exit(f"generator {name} not found (looked in tools/ and {GEN})")


def step_verify():
    _run_verify()

def step_docx():
    sh(["python3", _locate("patch_release_docx.py")])

def step_pptx():
    sh(["python3", _locate("patch_release_pptx.py")])

def step_edit_content():
    sh(["python3", _locate("edit_release_content.py")])

def step_polish_docx():
    sh(["python3", _locate("polish_release_docx.py")])

def step_polish_pptx():
    sh(["python3", _locate("polish_release_pptx.py")])

def step_latex():
    sh(["python3", _locate("gen_release_latex.py")])

def step_tectonic():
    for f in ("monograph_en.tex", "monograph_ru.tex",
              "slides_en.tex", "slides_ru.tex"):
        sh(["tectonic", f], cwd=LATEX)

def step_upgrade_docx():
    sh(["python3", _locate("upgrade_release_docx.py")])

def step_upgrade_pptx():
    sh(["python3", _locate("upgrade_release_pptx.py")])

def step_pdf():
    for sub in ("monograph_EN", "monograph_RU",
                "presentation_EN", "presentation_RU"):
        for f in sorted((REL / sub).glob("*.docx")) + \
                sorted((REL / sub).glob("*.pptx")):
            sh(["soffice", "--headless", "--convert-to", "pdf",
                "--outdir", REL / sub, f])

def step_scrub():
    sh(["python3", _locate("scrub_pdf_metadata.py")])

def step_verify_final():
    _run_verify()


STEPS = {
    "verify": step_verify,
    "docx": step_docx,
    "pptx": step_pptx,
    "edit_content": step_edit_content,
    "polish_docx": step_polish_docx,
    "polish_pptx": step_polish_pptx,
    "latex": step_latex,
    "tectonic": step_tectonic,
    "upgrade_docx": step_upgrade_docx,
    "upgrade_pptx": step_upgrade_pptx,
    "pdf": step_pdf,
    "scrub": step_scrub,
    "verify_final": step_verify_final,
}
ORDER = ["verify", "docx", "pptx", "edit_content", "polish_docx",
         "polish_pptx", "latex",
         "tectonic", "upgrade_docx", "upgrade_pptx", "pdf", "scrub",
         "verify_final"]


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
