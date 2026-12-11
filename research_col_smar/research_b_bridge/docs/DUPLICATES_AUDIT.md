# DUPLICATES_AUDIT.md — which copy is the source of truth

> Added in v4 (the review's point 14). The module carries historical
> per-study landing copies next to the canonical v3/v4 track. This file
> records the audited state so no copy can silently drift.

## 1. The audited state (2026-12-11)

| canonical (source of truth) | historical copies | audited relation |
|---|---|---|
| `code/01_audit_kappa.py` | `code/no2/01_audit_kappa.py` | **DIFFER BY DESIGN**: the canonical one gained the placement-flexible `locate_results_dir` (it searches upward for the master-track results); the `no2` copy is the frozen historical landing of the no2 package |
| `code/02_b_response_experiment.py` | `code/no2/…` | byte-identical |
| `code/sk_core_kappa.py` | `code/no2/…` | byte-identical |
| `code/03_joint_universality.py` | `code/no3/…` | byte-identical |
| `code/04_dns_unified_functional.py` | `code/no4/…` | byte-identical |
| `code/noN/*.py` | `push_packages/noN/files/research_col_smar/code/python/*.py` | byte-identical (the packages mirror the `noN` landings) |
| `code/p4_dns_les.py` | (the master-track original) | the pinned byte-identical copy; its SHA-256 is recorded in the №4 protocol provenance |

## 2. The convention

* The **top-level `code/*.py`** files are the canonical, maintained
  track (v3/v4).
* The **`code/noN/`** folders are the frozen historical landings of the
  per-study packages — they are never updated after the landing.
* The **`push_packages/noN/files/`** trees mirror `code/noN/` exactly
  (the packages are self-contained for an offline landing).

## 3. The enforcement

`make check-duplicates` (added in v4) re-runs this audit mechanically:
every pair above must be either byte-identical or differ only in the
whitelisted `01_audit_kappa.py` placement block. Any other divergence
fails the check — a copy can no longer drift silently.

## 4. Why the copies are kept at all

The `noN` folders and packages document the exact byte state that was
landed branch-by-branch during the program's build-up (the per-study PR
history, ROADMAP R6). Deleting them would break the audit trail; the
mechanical check makes their frozen status explicit instead.
