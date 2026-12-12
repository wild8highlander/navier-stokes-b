# REPO_STATE_SNAPSHOT — the fixed state of the repository
# (research_b_bridge focus, root context)

> **What this document is.** A fixation of the repository state exactly as
> committed at **`980a4f1` ("Navier - Stokes")** — the folder structure, the
> configurations, the full internal-link map and the live verification
> state — produced by the v5.1 maintenance pass of 2026-12-12, BEFORE its
> changes landed. Every deviation this pass later fixed is recorded here as
> it was found (the broken links, the manifest drift), so the "before" is
> on the record. This file is itself
> covered by the rebuilt `MANIFEST.sha256`.

---

## 1. The root repository (`wild8highlander/navier-stokes-b`)

Commit `980a4f1`, single commit history (shallow-clone view), 2,047 tracked
files, ~716 MB working tree. Top-level layout:

| Path | Files | What it is |
|---|---|---|
| `research_col_smar/` | 1,395 | the research collection: the b-bridge module, the predictability track, monographs, figures, reports |
| `verification/` | 275 | the root verification framework (python levels, Lean 4 core, tests) |
| `papers/` | 87 | paper sources |
| `assets/` | 72 | root-level branding/figures |
| `nsb-lab-research/` | 69 (+2 quoted paths) | the research lab app |
| `nsb-lab-multilang/` | 33 | the multilang lab |
| `research_webapp_fluid/` | 23 | the fluid web app |
| `data/` | 23 | root data |
| `.github/` | 21 | root workflows |
| `research_lab/` | 20 | lab package |
| `monograph/` | 7 | monograph sources |
| `site/` | 4 | the site |
| root files | 17 | `README.md`, `Makefile`, `MANIFEST.json`, `CITATION.cff`, `CONTRIBUTING.md`, `NOTICE.md`, `RELEASE_PASSPORT.md`, `SECURITY.md`, `VERIFICATION.md`, `LICENSE.md` (+`.ru`/`.zh`), `pyproject.toml`, `environment.yml`, `requirements.txt`, `.gitignore` |

**Root configs, as committed.**

* `pyproject.toml` — project `navier-stokes-b`, requires-python >= 3.10,
  dependencies numpy/scipy/matplotlib/mpmath; `[tool.pytest.ini_options]
  testpaths = ["verification/tests"]`; `[tool.ruff].extend-exclude`
  includes the whole `research_col_smar` tree.
* `Makefile` — root targets: `install`, `test` (verification suite),
  `verify-all`, `verify-python`, `verify-lean`, `verify-code`,
  `verify-monolith`, `verify-repo`, `verify-manifest`, `manifest`,
  `check-readmes`, `lint`, `format`, `clean`.
* `environment.yml` — conda env (numpy/scipy/matplotlib/mpmath stack).
* `CITATION.cff` — root citation file.

`research_col_smar/` itself: `README.md`, `.gitignore`, `code/`,
`covers/` (+2 cover html), `figures/`, `monograph/`, `reference/`,
`reports/`, `results/` (212 files), `tools/`,
`research_predictability/` (202 files), **`research_b_bridge/` (789
files)** — the module this snapshot focuses on.

---

## 2. `research_col_smar/research_b_bridge/` — the module tree

789 tracked files:

| Folder | Files | Contents (as committed) |
|---|---|---|
| `web/` | 438 | the prebuilt React/Vite laboratory (`index.html`, `data/bundle.json`+`bundle.js`, `figures/` EN+RU) and the full TypeScript source (`web/source/`) |
| `assets/` | 129 | 20 figures PNG+SVG (EN) + `ru/` twins + 42 GIFs + `branding/` (7 files) + `README.md` |
| `push_packages/` | 60 | per-study landing packages no2…no12 (the v4 layout: `python/`, `code/`, `theory/`, `data/`, per-package `MANIFEST.sha256`) |
| `code/` | 50 | 19 study scripts + `p4_dns_les.py`, `sk_core.py`, `sk_core_kappa.py`, 3 figure/GIF layers + `no2/ no3/ no4/` snapshots + JSON protocol copies p13m…p19s + 2 READMEs |
| `theory/` | 35 | 20 EN documents (№1–№19 + README) + `ru/` 14 documents (№1–№12, №19, README) + 1 extra EN file |
| `data/` | 22 | 20 pinned protocols (p1a…p19s + the p5e rerun audit) + 2 READMEs |
| `b_bridge_release/` | 12 | monographs EN/RU (A4+B5 docx/pdf) + presentations EN/RU (pptx+pdf) |
| `tests/` | 11 | 8 pytest files + conftest + 2 READMEs |
| `docs/` | 11 | AUDIT_2026-12-12, CLAIMS.json, DERIVATIONS, ENVIRONMENT_PINNING, FAQ, GLOSSARY, NUMBERS_GUIDE(+RU), README(+RU), ROADMAP — **11 files; the README doc map lists 14** (A2 below) |
| `engine/` | 9 | bb_core, bb_registry, bb_claims, bb_export, bb_manifest, bb_cli, selftest + 2 READMEs |
| `tools/` | 3 | `jhtdb_compare.py` + 2 READMEs |
| root files | 10 | `README.md`, `README.ru.md`, `Makefile`, `MANIFEST.sha256`, `CITATION.cff`, `LICENSE`, `environment.lock.txt`, `requirements.txt`, `requirements-min.txt`, `CITATION.cff` |

Notably **absent** from the committed tree although referenced (see §5):
`FIXES.md`, `docs/AUDIT_2026-12-11.md`, `docs/P5B_PLAN_96{,_RU}.md`,
`docs/ADVISOR_REVIEW_RESPONSE{,_RU}.md`, `docs/DUPLICATES_AUDIT.md`,
`root_integrations/`.

---

## 3. Configurations, as committed

**`Makefile` (module) targets:** `all` = export → manifest → verify;
`verify`; `selftest`; `studies-fast` (№10, №15, №18); `studies-v4-dns`
(№13, №14, №16, №17 — №19 not wired); `test` (pytest); `check-duplicates`
(cites `docs/DUPLICATES_AUDIT.md`); `studies` (№1–№12); `figures`;
`export`; `manifest`; `serve`; `package`; `clean`.

**`requirements.txt`:** numpy>=1.24,<3.0 · matplotlib>=3.7 · pillow>=9.0 ·
pytest>=7.0. **`requirements-min.txt`:** numpy>=1.22.
**`environment.lock.txt`** (the producing environment of the DNS studies):
python==3.12.16 · numpy==2.1.3 · blas==OpenBLAS-0.3.27-scipy-openblas64-HASWELL ·
pytest==8.x · x86_64 linux, AVX2-class CPU.

**`CITATION.cff` (module):** v4.0.0, date-released 2026-12-11, abstract
"eighteen pinned studies (No.1-18)" — stale against №19 (the README
revision history records №19 as v5, 2026-12-12).

**Engine CLI** (`python3 engine/bb_cli.py`): `list`, `show <n|key>`,
`verify`, `claims`, `calc <mode>`, `export`, `manifest [--build]`,
`selftest`, `cache`.

**Registry** (`engine/bb_registry.py`): 19 studies registered (№1–№19;
№12 registered after №18 by history), each with `key`, `script`,
`figure`, EN question and RU title/headline. Schema keys of a protocol:
`program`, `title`, `date` (+gates/gate_results/all_pass/integrity).

**Tests** (`tests/`, 8 files): test_claims_ledger (asserts
`n_claims == 98`), test_engine_core, test_figures_determinism,
test_manifest_integrity, test_provenance_chain, test_registry_schema
(asserts `n_studies == 19`), test_state_conditional_machinery,
test_t_quantile; conftest loads m10/m12.

**Web stack** (`web/source/`): Vite + React + TypeScript
(`package.json`, `package-lock.json`, `tsconfig.json`, `vite.config.ts`),
content copies of the docs/theory under `src/content/`, protocols under
`src/protocols/`.

---

## 4. The verification state, as committed (live runs on the checkout)

```text
registry : 15/19 studies pass, 4 filed (№12, №13, №17, №19)
gates    : 89/103 pass, 14 filed
claims   : 98/98 verified, 0 drifted, 0 missing
selftest : 18/18 pass
pytest   : 16/16 pass, 1 FAIL — tests/test_manifest_integrity.py
manifest : 723 files checked, 0 mismatched, 60 MISSING, 52 UNLISTED
bb verify: ATTENTION
```

**The manifest drift (the finding of this snapshot).** The committed
`MANIFEST.sha256` was built over an older tree layout:

* **60 listed files are missing from the committed tree**, in three
  classes: (a) the seven documentation files the README references —
  `FIXES.md`, `docs/AUDIT_2026-12-11.md`, `docs/P5B_PLAN_96.md`,
  `docs/P5B_PLAN_96_RU.md`, `docs/ADVISOR_REVIEW_RESPONSE.md`,
  `docs/ADVISOR_REVIEW_RESPONSE_RU.md`, `docs/DUPLICATES_AUDIT.md`;
  (b) the whole `root_integrations/` folder (`README.md`,
  `HOW_TO_APPLY.md`, `pyproject.toml.patch.md`,
  `.github/workflows/research_b_bridge.yml`); (c) the historical
  `push_packages` layout (`files/…` payloads, `apply_and_push.sh`,
  `PR_TEMPLATE.md`, `README_PUSH.md` for no2–no9) that R6 deliberately
  replaced.
* **52 present files are unlisted**: the 12 `b_bridge_release/`
  documents and the 40 current-layout `push_packages` files.

So the seven docs of class (a) and the `root_integrations/` folder
**existed at the manifest build time and were lost before the commit** —
the manifest is the proof of their existence; `web/source/src/content/docs/`
still carries byte-exact copies of one of them (`AUDIT_2026-12-11.md`,
SHA-256 match) and earlier revisions of two more (`P5B_PLAN_96{,_RU}.md`).

---

## 5. The internal-link map, as committed

129 markdown files, 400 valid relative links, **57 broken** (measured by
the link checker over the committed checkout; `<…>`-wrapped and
`http(s)` links excluded):

| Broken target | Referenced from |
|---|---|
| `FIXES.md` | README.md ×2, README.ru.md ×3 |
| `docs/AUDIT_2026-12-11.md` | README.md, README.ru.md, docs/README.md, docs/README.ru.md, code/README.md, code/README.ru.md |
| `docs/P5B_PLAN_96.md`, `docs/P5B_PLAN_96_RU.md` | README.md, README.ru.md, docs/README.md, docs/README.ru.md |
| `docs/ADVISOR_REVIEW_RESPONSE.md`, `…_RU.md` | README.md, README.ru.md, docs/README.md, docs/README.ru.md |
| `docs/DUPLICATES_AUDIT.md` | README.md, README.ru.md, docs/README.md, docs/README.ru.md, code/README.md, code/README.ru.md |
| `root_integrations/` | README.md ×2 (+mermaid node), README.ru.md ×2 (+mermaid node) |
| `no2/README_PUSH.md`, `no3/…`, `no4/…` | push_packages/README.md |
| `../README.md` (package-level README missing) | push_packages/no2/python/README.md, no3/python/README.md, no4/code/python/README.md |
| `../README.ru.md` (wrong level: assets/ has no README_RU) | assets/ru/README.md |

Plus one **false-positive class** (not links): the math notation
`B_θ[u](x)` inside `theory/02_b_theta_response.md` (EN/RU ×2 copies),
`docs/GLOSSARY.md` and the web-source content twins parses as a markdown
link `[u](x)`; there is nothing to fix.

---

## 6. Provenance of this snapshot

* Structure and counts: `git ls-tree -r --name-only HEAD` at `980a4f1`.
* Verification state: live `python3 engine/bb_cli.py verify | claims |
  selftest` and `python3 -m pytest tests -q` on the committed checkout.
* Link map: the v5.1 link checker (relative markdown links + `<img src>`
  over all 129 module `.md` files).
PLACEHOLDER_SENTINEL