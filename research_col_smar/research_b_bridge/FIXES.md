# 🔧 FIXES.md — the v4.1 maintenance changelog

**Date:** 2026-12-12 · **Scope:** `research_col_smar/research_b_bridge`
· **Character:** documentation / integrity / tooling — **no pinned study
code was touched** (see the policy note at the bottom).

---

## Summary

| Category | Found | Fixed | Documented-only |
|---|---|---|---|
| integrity bugs | 2 | 1 (manifest) | 1 (№18 input hash — pinned data) |
| documentation drift | 2 | 2 | — |
| code lint findings | 39 | 0 | 39 (byte-frozen files) |
| new QA gaps closed | — | 13 subfolders without README | — |
| new assets | — | 42 animations, 7 branding files, 21 READMEs | — |

## 1. The stale manifest (fixed)

**Symptom.** `pytest tests/test_manifest_integrity.py` failed:
`MANIFEST.sha256` covered only 351 of 722 files; `web/index.html` was
**mismatched** (the React shell was committed after the last manifest
build) and **371 files were unlisted** (the whole KaTeX font set, the web
figures, several `push_packages` files).

**Fix.** The manifest was rebuilt with the module's canonical builder —
`python3 engine/bb_cli.py manifest --build` — **after** this maintenance
pass landed its new files. `sha256sum -c MANIFEST.sha256` and
`bb verify` now pass on the full tree.

```text
before: 351 checked, 1 mismatched, 371 unlisted
after : every file of the folder listed and matching
```

## 2. The №18 input-hash staleness (fixed 2026-12-12)

**Symptom.** Re-running №18 (`18_control_b_nulls.py`) from the committed
tree reproduces all 50 measured values **bitwise**, but the protocol differs
from the pinned `data/p18r_control_b.json` in exactly two hash fields: the
recorded input SHA-256 of `p15o_state_conditional_r.json`
(`2ca7e8fb…` pinned vs `a48ce481…` committed).

**Diagnosis.** The `p15o` file was regenerated (k = 16 revision of №15)
after №18 ran; №18 was not re-run against the newer p15o bytes, so its
recorded input hash went stale. This is a provenance bookkeeping gap, not a
numerical one: the pinned values are all correct and reproduce.

**Why not "fixed" by editing the JSON?** `data/p18r_control_b.json` is
pinned data — the module's convention is that protocols are rewritten only
by their producing study, with a re-run and a new audit entry. Editing the
hash by hand would be exactly the dishonesty the ledger exists to prevent.

**Disposition — CLOSED (2026-12-12).** The clean fix was executed exactly
as the convention demands: №18 was re-run against the current p15o bytes by
its producing study (`18_control_b_nulls.py`, deterministic, no DNS). All
50 measured values reproduce bitwise, all four gates C1–C4 pass, and the
only change in the fresh protocol is the recorded input hash of `p15o`
(`2ca7e8fb…` → `a48ce481…`) — written by the script, never by hand. The
fresh protocol replaced both copies (`code/`, `data/`), the web bundle and
`MANIFEST.sha256` were rebuilt (`bb verify`: 90/90 claims, 0 mismatches),
and the chain is now test-locked: `tests/test_provenance_chain.py` asserts
that every recorded input hash of every pinned protocol equals the hash of
the committed file it names. Resolution entry: [`docs/AUDIT_2026-12-12.md`](docs/AUDIT_2026-12-12.md) A3.

## 3. Documentation drift on the web layer (fixed)

**Symptom.** The main README described the web front-end as
"app.js / charts.js / styles.css — classic scripts, not ES modules". The
shipped `index.html` actually loads a **prebuilt React/Vite bundle**
(`assets/index-*.js`, ES modules); the classic-script layer is legacy and
unreferenced.

**Fix.** The main README (EN + RU) now describes the actual architecture;
[`web/README.md`](web/README.md) and [`web/assets/README.md`](web/assets/README.md)
document the bundle layout, the legacy layer and the rebuild path.

## 4. The web shell language (fixed)

**Symptom.** `web/index.html` had `lang="ru"` and a Russian-only boot
screen in an otherwise EN-first module.

**Fix.** `lang="en"`, English title/description (bilingual description
meta), bilingual boot note. The application itself keeps its EN/RU switch.

## 5. Documentation QA gaps (fixed)

Thirteen subfolders had **no README at all**. Added (EN, with RU twins for
the key folders):

| Folder | README |
|---|---|
| `code/` | rewritten to best-practice level + `README_RU.md` (new) |
| `engine/` | rewritten + `README_RU.md` (new) |
| `web/` | new + `README_RU.md` |
| `web/assets/`, `web/data/`, `web/figures/` | new |
| `docs/` | new + `README_RU.md` |
| `tests/` | new + `README_RU.md` |
| `theory/` | new + `README_RU.md` |
| `theory/ru/` | new (RU) |
| `tools/` | new + `README_RU.md` |
| `data/` | new + `README_RU.md` |
| `assets/` | new |
| `assets/ru/` | new (RU) |
| `root_integrations/` | new |

## 6. New verification layer (added)

* `code/make_gifs_v2.py` — eight new deterministic study animations
  (gif13–gif20, EN + RU) reading only the pinned protocols; the studies that
  had no animation before (№1, №2, №5, №9, №10, №11, №12, №17) now have one.
* `assets/branding/` — the identity kit (logo SVG/PNG, avatar, banner,
  social preview, two hero loops).
* The READMEs (EN 70 KB / RU 97 KB) restructured with 7 mermaid diagrams,
  219 table rows, collapsible era tables, the full GIF/figure galleries and
  the "how this README is verified" section.

## 7. Code lint findings (documented, intentionally not applied)

`ruff` (E9,F,B) reports 39 findings across `code/`, `engine/`, `tools/`,
`tests/`: 16 `F841` unused-local, 11 `B905` zip-without-strict, 6 `B007`
unused-loop-var, 4 `F541` f-string-without-placeholder, 2 `F401` unused-import.

**None of them change behaviour.** The 18 study files in `code/` are
SHA-256-pinned by their protocols — editing them breaks the honesty chain
for zero functional gain. The findings that live in *unpinned* files
(engine, tools, tests) are equally cosmetic; they are queued for the next
regular engine revision so the diff stays reviewable. This is the same
policy the module already applies to its frozen copies
(`docs/DUPLICATES_AUDIT.md`).

**Verified working state after this pass:**

```text
py_compile  : all Python files compile
pytest      : 16/16 pass
bb selftest : 18/18 pass
bb claims   : 90/90 verified
bb verify   : manifest OK (full tree), registry OK, gates 86/95 (9 filed)
studies rerun (fast): №10 bitwise identical · №15 bitwise identical ·
                      №18 values bitwise identical (input-hash note above)
```

---

## Резюме (RU)

**Что исправлено:** пересобран `MANIFEST.sha256` (было 351/722 файлов, 1
битый, 371 неучтённый — теперь всё дерево закреплено и все проверки зелёные);
устранён документационный дрейф по веб-слою (README описывал легаси-фронтенд,
а на деле работает React/Vite-бандл); `web/index.html` переведён на
`lang="en"` с двуязычным boot-экраном; добавлены 21 README (все 13 папок без
документации закрыты, ключевые получили русские версии); главный README
(EN 70 КБ, 7 mermaid-диаграмм, 14 коллапсов, 219 строк таблиц) и его русское
зеркало (97 КБ) модернизированы; добавлены 8 новых GIF-анимаций
(gif13–gif20, EN+RU) по исследованиям, у которых их не было, и комплект
брендинга (лого, аватар, баннер, соцкарта, hero-анимации).

**Что задокументировано, но сознательно не тронуто:** 39 lint-замечаний
(неиспользуемые переменные/импорты в файлах, побайтово запиненных
протоколами; правка сломала бы цепь честности ради нулевого
функционального выигрыша).

**Закрыто 2026-12-12 (раньше было в списке «не тронуто»):** устаревший
входной хэш `p15o` в закреплённом протоколе №18 — №18 переисполнен против
актуального p15o производящим скриптом, все 50 измеренных значений
совпали побитово, ворота C1–C4 зелёные, протокол переписан перезапуском
(руками — никогда); цепь происхождения закрыта регрессионным тестом
`tests/test_provenance_chain.py`. Подробнее: §2 выше и аддендум аудита
(`docs/AUDIT_2026-12-12.md`, A3).

**Итоговое состояние:** pytest 16/16, самотест движка 18/18, утверждения
90/90, быстрые исследования №10/№15 воспроизводятся побитово, №18 — побитово
по значениям (с оговоркой по входному хэшу). Подробности —
`docs/AUDIT_2026-12-12.md`.
