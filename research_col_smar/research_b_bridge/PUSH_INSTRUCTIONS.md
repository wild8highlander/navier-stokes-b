# PUSH_INSTRUCTIONS — how to land `research_b_bridge` (recreated 2026-12-11)

> **Status note.** This file was listed in the original `MANIFEST.sha256`
> and referenced by both READMEs, but was missing from the folder (audit
> finding F1, see `audit/2026-12-11_external_verification.md`). It is
> recreated here, updated for the 2026-12-11 expansion.

This folder is a **self-contained theory module**: drop it into
`research_col_smar/` on `main` and it works as-is — no other folder needs
to change. Two landing strategies exist; both are described below with
their checksums.

---

## Strategy A (recommended) — one folder commit on `main`

The folder is the landing unit. Its internal integrity is self-verifying:

```bash
cd research_col_smar/research_b_bridge
sha256sum -c MANIFEST.sha256          # every file of the folder
python3 code/run_track.py --verify    # byte-verify all 8 committed protocols
```

Landing = a single branch + PR that touches only
`research_col_smar/research_b_bridge/**`:

```bash
git checkout -b research/b-bridge-expansion main
# add/replace the folder contents
git add research_col_smar/research_b_bridge
git commit -m "b-bridge: expansion 2026-12-11 (No.5-8, audit, fixes F1-F4)"
git push -u origin research/b-bridge-expansion
# open the PR to main
```

Nothing outside the folder changes; `research_predictability` and the
master track are untouched.

## Strategy B — the canonical-track branch chain (push packages)

The *canonical research track* of the four original studies lives in
`research_col_smar/code/python/` and lands via the per-study push
packages preserved in `push_packages/`:

```
research/no2-b-response  →  research/no3-joint-universality  →  research/no4-dns-functional
        (no2: exists on GitHub)        (created by no3 script)      (created by no4 script)
```

```bash
cd push_packages
./no2/apply_and_push.sh /path/to/navier-stokes-b --dry-run   # preview
./no2/apply_and_push.sh /path/to/navier-stokes-b             # branch + push + PR
./no3/apply_and_push.sh ...    # refuses to run before no2 is applied
./no4/apply_and_push.sh ...    # refuses to run before no3 is applied
```

The order no2 → no3 → no4 is mandatory (each branch builds on the
previous one). The per-package manifests verify in place
(`cd no2 && sha256sum -c MANIFEST.sha256`); the 13 payload files are
byte-identical to the showcase copies in `code/`, `data/`, `theory/`
(verified at packaging time and re-verified by the 2026-12-11 audit).

**The 2026-12-11 expansion (No. 5–8) has no push packages by design:** the
new studies are folder-native (they import No. 2's machinery and the
pinned DNS engine *from this folder*, self-gated against the pinned
protocols in `data/`), so Strategy A is their canonical landing. If the
canonical track later adopts them, the payloads are exactly
`code/0{5,6,7,8}_*.py`, `data/p{5e,6f,7g,8h}_*.json` and
`theory/0{0,5,6,7,8}_*.md`.

---

## Checksums of the landing-critical files (2026-12-11 state)

The authoritative, complete checksum list is `MANIFEST.sha256` (regenerated
at the end of the expansion; it pins every source file of the folder
including this one). The figure renders of figures 7–10 (PNG **and** SVG) are deliberately
**not** pinned: their bytes are matplotlib-version dependent; they are
regenerated deterministically from the pinned protocols by
`python3 code/make_figures.py`, and `run_track.py` treats them
accordingly. The entries that matter most for landing:

| file | role |
|---|---|
| `MANIFEST.sha256` | the folder's integrity root |
| `code/run_track.py` | the self-verification harness (byte-verifies all 8 protocols; runs the whole track) |
| `code/01…04_*.py` | the pinned executable track (SHA-256 recorded inside every protocol) |
| `code/05…08_*.py` | the expansion track (same integrity pattern) |
| `data/*.json` | the 8 pinned protocols |
| `audit/2026-12-11_external_verification.md` | the independent replay audit |

## After landing — the 60-second sanity check

```bash
cd research_col_smar/research_b_bridge
sha256sum -c MANIFEST.sha256          # → all OK
cd code && python3 run_track.py --verify   # → 8/8 protocols byte-verified
```

The full track (all 8 studies, ~25 min) is optional; `--verify` alone is
the landing gate.
