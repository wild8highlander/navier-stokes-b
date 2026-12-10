# push_packages/ — the three original push packages, preserved intact

Each subfolder is the **complete original package** (`nsb_no2_push_package`,
`nsb_no3_push_package`, `nsb_no4_push_package`), byte-for-byte as shipped:
instruction, PR template, push script, per-package manifest **and** the full
`files/` payload. The per-package `MANIFEST.sha256` files verify inside each
subfolder (`cd no2 && sha256sum -c MANIFEST.sha256` → all OK), and the
`apply_and_push.sh` scripts run in place, exactly as documented in their
`README_PUSH.md`.

| Package | Branch | Built on | Payload |
|---|---|---|---|
| `no2/` (nsb_no2_push_package) | `research/no2-b-response` | `main` | 8 files: Research No.1 (audit + patch + protocol) + No.2 (theory + experiment + protocol) + track README |
| `no3/` (nsb_no3_push_package) | `research/no3-joint-universality` | `research/no2-b-response` | 4 files: theory + verification + protocol + track README row |
| `no4/` (nsb_no4_push_package) | `research/no4-dns-functional` | `research/no3-joint-universality` | 4 files: theory + measurement + protocol + track README row |

## Redundancy policy (honest statement)

The 13 payload artifacts are **deliberately present twice** in this module:

* inside the intact original packages (this folder) — so that the branch-chain
  machinery works in place and each package remains verifiable against its own
  manifest;
* in the showcase layout of the parent folder (`../code/`, `../data/`,
  `../theory/`) — so the module reads as one coherent theory folder.

Verified at packaging time: **13/13 payload files are byte-identical**
between the two layouts (SHA-256). The only package file *not* mirrored
outside is the per-package track `README.md` of
`files/research_col_smar/code/python/` — its content (the P1–P5 +
b-bridge table) is superseded by [`../code/README.md`](../code/README.md),
adapted to this folder's paths.

## Branch-chain state at packaging time (2026-12-10)

* `research/no2-b-response` — **exists on GitHub** (4 commits: `8b5e013`
  README, `b19168f` theory, `ec2a2da` experiment, `e6bbd12` protocol);
  package no2's payload is a no-op against it ("Everything up-to-date").
* `research/no3-joint-universality` — **does not exist**; created by
  `no3/apply_and_push.sh` from `origin/research/no2-b-response`.
* `research/no4-dns-functional` — **does not exist**; created by
  `no4/apply_and_push.sh` from `origin/research/no3-joint-universality`
  (the script refuses to run before package no3 is applied).
* PR bases: `no2` → `main`; `no3` → `research/no2-b-response`;
  `no4` → `research/no3-joint-universality`. Ready titles/bodies:
  `no*/PR_TEMPLATE.md`.

## Usage

```bash
cd push_packages
chmod +x no2/apply_and_push.sh no3/apply_and_push.sh no4/apply_and_push.sh

./no2/apply_and_push.sh /path/to/navier-stokes-b --dry-run   # preview
./no2/apply_and_push.sh /path/to/navier-stokes-b             # apply + push + PR
# options: --no-push (local commit only), --no-pr; order no2 → no3 → no4 is mandatory
```

The scripts are idempotent: an already-applied tree yields "nothing to
commit" and proceeds to the push/PR step; the index receives **only** the
package's file paths, never the working tree. Full walkthroughs:
[`no2/README_PUSH.md`](no2/README_PUSH.md),
[`no3/README_PUSH.md`](no3/README_PUSH.md),
[`no4/README_PUSH.md`](no4/README_PUSH.md).
