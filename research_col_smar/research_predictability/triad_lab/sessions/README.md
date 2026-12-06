<div align="center">

# 🗂 sessions/ — append-only journal of lab sessions

### **Every `--self-test` run = one JSON line. Records are never edited. Bands are never edited retroactively.**

[![format](https://img.shields.io/badge/format_JSONL+LATEST-7C3AED?style=flat-square)](#-files)
[![sessions](https://img.shields.io/badge/records_in_journal-5-0969DA?style=flat-square)](#history)
[![digest](https://img.shields.io/badge/digest_a92fd53d742d-3FB950?style=flat-square)](#digest)

[⬅ Lab README](../README.md) · [📦 package](../triad_lab/README.md)

</div>

---

<a id="files"></a>

## 📄 Files

| file | what it is | how it is updated |
|---|---|---|
| [sessions.jsonl](sessions.jsonl) | the full journal: **one JSON line = one session** (5 records) | `sessions.save()` appends the line at the end — append-only |
| [LATEST.json](LATEST.json) | the latest session in full, pretty-formatted (indent=1) | rewritten on every run that appends a record |

The journal is maintained by the [`triad_lab/sessions.py`](../triad_lab/sessions.py) module; CLI access goes
through `python3 run_lab.py --session show | diff | resume`.

---

<a id="schema"></a>

## 🧬 Record schema

```jsonc
{
  "id": "s20261205T193236Z",              // 's' + UTC stamp
  "iso_utc": "2026-12-05T19:32:36+00:00",
  "python": "3.12.16",                    // run environment
  "numpy": "2.1.3",
  "platform": "Linux-…-x86_64-with-glibc2.41",
  "cwd": "/…/research_predictability/triad_lab",
  "argv": ["--self-test", "--note", "…"], // full argv — "how the run was invoked"
  "note": "v1.0.0-unified final record: …",
  "lab_version": "1.0.0-unified",
  "summary": {"pass": 32, "fail": 0, "skip": 1, "info": 2},
  "gates": [                              // EVERY gate with status/value/band
    {"id": "L01", "title": "lemma D: …", "tier": "registered",
     "status": "PASS", "value": "8.88e-16", "band": "<= 1e-12 …"},
    …
  ],
  "digest": "a92fd53d…"                   // sha256 of the canonical gates record
}
```

<a id="digest"></a>

### What the digest guarantees

`digest` is the sha256 of `json.dumps(rec["gates"], sort_keys=True)` — the **canonical**
record of all 35 gates (id, title, tier, status, value, band). Properties:

- **stable across runs:** deterministic seeds ⇒ identical values ⇒ identical digest;
- "digest matches: gate state unchanged (deterministic run)" — that is what
  `--session diff` prints when the two sessions are equal;
- editing a gate's **band** or **title** changes the digest — retroactive band edits
  become visible when comparing sessions.

---

<a id="history"></a>

## 📖 History: 5 recorded sessions

| id | time (UTC) | summary | note (the note field) |
|---|---|---|---|
| `s20261205T072746Z` | 07:27:46 | PASS 16 · FAIL 0 · SKIP 1 · INFO 2 | v0.2: L13 SKIP lifted (P6 found in code/), registered L18 (breathing measured) and L19 (vertical-stack smoothness criterion) |
| `s20261205T073258Z` | 07:32:58 | PASS 16 · FAIL 0 · SKIP 1 · INFO 2 | v0.2 rerun — stability check |
| `s20261205T192329Z` | 19:23:29 | PASS 32 · FAIL 0 · SKIP 1 · INFO 2 | **v1.0.0-unified**: methodforge + triad_lab merged into a single lab; +10 unified-theory gates L20–L29 |
| `s20261205T192549Z` | 19:25:49 | PASS 32 · FAIL 0 · SKIP 1 · INFO 2 | v1.0.0-unified (record 2): E02 moved to the unified date-selection rule |
| `s20261205T193236Z` | 19:32:36 | PASS 32 · FAIL 0 · SKIP 1 · INFO 2 | **v1.0.0-unified final record**: theory documentation EN/RU, README, HISTORY 9–12 |

```mermaid
flowchart LR
    A["s20261205T072746Z<br/>v0.2 · 19 gates<br/>PASS 16"] --> B["s20261205T073258Z<br/>stability · PASS 16"]
    B --> C["s20261205T192329Z<br/>v1.0.0-unified · 35 gates<br/>PASS 32"]
    C --> D["s20261205T192549Z<br/>unified E02 rule · PASS 32"]
    D --> E["s20261205T193236Z<br/>final · digest a92fd53d<br/>PASS 32 · FAIL 0"]
```

The jump from 16 to 32 PASS comes from adding the L20–L29 gates (unified theory) and E01–E06
(empirical) **with bands declared in the same commit, before the run**; the only
SKIP (L12) across all sessions is the absence of an attached polyvortex archive.

---

<a id="cli"></a>

## ⌨️ Working with the journal from the CLI

| command | output |
|---|---|
| `python3 run_lab.py --session show` | the last 10 sessions: id, time, summary, digest, note, FAIL/SKIP lists |
| `python3 run_lab.py --session show --last 2` | only the last 2 |
| `python3 run_lab.py --session diff` | compares the two latest: status changes, "**BAND CHANGED**" (a red flag), value drifts without a status change |
| `python3 run_lab.py --session resume` | "where to resume": every FAIL/SKIP with a hint on how to lift it (RESUME_HINTS); INFO — marked "no verdict required" |

A real diff between two adjacent v1.0.0 sessions:

```text
SESSION DIFF · s20261205T192549Z -> s20261205T193236Z
  summary: PASS 32 · FAIL 0 · SKIP 1 · INFO 2  ->  PASS 32 · FAIL 0 · SKIP 1 · INFO 2
  digest matches: gate state unchanged (deterministic run)
  no status changes
  values without a status change: none
```

Example resume hints:

```text
  where to resume:
    [SKIP] L12 -- cross-check against polyvortex (formulas + the T_comp W7 table)
        how to lift: the SKIP is lifted by setting POLYVORTEX_DIR: the polyvortex folder (python/polyvortex/__init__.py)
    [INFO] L15 -- observation: in the TRX-13 preset Gamma_tot(t) < 0 over part of the cycle (observation, no verdict required)
```

The full RESUME_HINTS table: L12 → `POLYVORTEX_DIR`; L13 → `P7_DIR` + `P6_DIR`
(found automatically in this repository); E01–E06 → `python3 fetch_empirical.py`.

---

<a id="rules"></a>

## ⚖️ Journal rules (the same discipline as HISTORY.md)

1. **Append-only:** records of past sessions are never edited or deleted.
2. **A new session = a new line** — no exceptions.
3. **Bands are copied into the record as-is** — any edit between sessions is visible in the diff.
4. **A session = a snapshot of the lab state:** statuses/values/bands of all gates,
   the summary, the digest, and the environment (python, numpy, platform, time, cwd, argv).
5. Programmatic access: `from triad_lab import sessions; sessions.load()`,
   `sessions.diff(prev, cur)` — see the [package README](../triad_lab/README.md#sessions).

<div align="center">

**5 records · 0 deletions · 0 band edits · digest stable**

[⬅ Lab README](../README.md) · [🌍 data_empirical](../data_empirical/README.md) · [📐 theory](../theory/README.md)

</div>
