# FIXES — the engine corrections ledger

> **What this document is.** The permanent record of every accepted
> correction to the module's computational core: what was wrong, who found
> it, how the fix is validated, and which pinned data it supersedes. A
> correction lands here only after its gate protocol is committed to
> `data/` and the registry accepts it. Companion of `docs/AUDIT_2026-12-12.md`
> and of the claims ledger (`docs/CLAIMS.json`).

---

## FIX-001 — the DNS nonlinear term is not P[-(u.grad)u] (the G0 defect)

**Status: FIXED (engine v2, `code/p4_dns_les.py`), 2026-12-14.**
**Evidence protocol: `data/p27x_engine_audit_g0.json` (Research No.27, 10/10 gates).**

### The defect (engine v1)

The v1 `DNS.nl()` in `code/p4_dns_les.py` evaluated the convective
nonlinear term on a 3/2-padded grid but copied only the
`[:crit, :crit, :crit+1]` block of the rfft half-spectrum into the padded
grid — three of the four `(kx, ky)` quadrants were silently dropped — and
omitted the `(npad/n)^3` padding normalisation. Consequences, measured by
Research No.27 against an independent full-spectrum implementation of the
exact dealiased Leray term `P[-(u.grad)u]`:

| probe field | v1 relative L2 error | note |
|---|---|---|
| Taylor–Green vortex | carrier ratio `1.25e-16` (machine zero) | the vortex lives entirely in the kept block, so v1 returns ~nothing |
| random solenoidal field | `0.9893` (98.9 % wrong) | three quadrants of the spectrum missing |
| quadrants fixed, scale still wrong | ratio exactly `(2/3)^3 = 0.296296` | isolates the second bug |

The defect was invisible to the Taylor–Green-only smoke tests and to every
diagnostic that does not probe the nonlinear term directly; it biased all
Route-B (Germano a priori) DNS measurements, whose signal is exactly this
term (protocol No.27, `engine_audit` block).

### The fix (engine v2)

`DNS.nl()` now (a) keeps **all four (kx,ky) quadrants** — the source rows
`[0:crit+1]` and `[n-crit:n]` are placed at `[0:crit+1]` and
`[npad-crit:npad]` of the padded grid — and (b) applies the
`(npad/n)^3` normalisation on the padded physical fields (and its inverse
on the way back). The result is the exact dealiased Leray term:

| check | engine v2 | threshold | verdict |
|---|---|---|---|
| rel. L2 vs reference, Taylor–Green | `2.607e-15` | `< 1e-4` | PASS |
| rel. L2 vs reference, random solenoidal | `4.785e-8` | `< 1e-4` | PASS |
| energy conservation `<u, nl(u)>` | `7.5e-22` | — | exact |
| spectral divergence of `nl(u)` | `3.7e-15` | — | exact (Leray projection) |

The `make gate-g0` target (Research No.27's `code/gate_G0_engine.py`)
re-checks the committed engine against the reference in seconds; it is a
standing regression gate.

### What changes in the pinned data (the v1 protocols superseded)

Research No.27 ran the pinned S5 stream protocol (seed 424246, the
No.12/No.8 machinery) twice — v1 and v2 engines, identical initialisation
and forcing — and produced the before/after diagnostic table
(`stream_original` / `stream_fixed` in the protocol):

| diagnostic (S5 ensemble mean) | engine v1 | engine v2 |
|---|---|---|
| `N_G` (Germano numerator) | `-3.67e-5` | `+4.08e-4` |
| forward-share of `N_G` over snapshots | 0/24 | 24/24 |
| `N1` (b-coherence channel) | `4.28e-3` | `7.83e-4` |
| `r_b = b·N1/N_G` | `-7.64` | `+0.120` |
| strain-gradient skewness `S3` | `-0.010` | `-0.465` |
| Betchov 3/4 law `c1` | `1.00000` (accidental) | `1.00001` (restored) |
| flux-balance mismatch `dN_G/dt` vs `D_NL + D_VIS` | `42.3 %` | `7.7 %` |
| clock `N1_sol/N1_unif` | `0.911` | `1.046` |
| band slope (k = 4–9) | `-3.20` | `-2.79` |
| `Re_lambda` (code/textbook) | `167 / 21.1` | `124 / 11.5` |

Every DNS-based study of the module (No.4, No.6, No.8, No.9, No.11–No.14,
No.16, No.17, No.19–No.21) is **re-run under engine v2**; the regenerated
protocols replace the pinned v1 files in `data/` and carry the new
`integrity.inputs` hash of `p4_dns_les.py`. The v1 protocols remain
reconstructible from git history. The analytic studies (No.1–No.3, No.5,
No.7, No.10, No.15, No.18, No.22–No.26) never invoke `DNS.nl`, are
unaffected by the defect, and stand.

### Reproducing the defect audit (No.27)

The audit script `code/27_engine_audit_g0.py` documents the DEFECT, so its
"original" arm expects the **v1** engine: reproduce it against
`code/p4_dns_les.py` from git history (the commit before the G0-fix
commit). On the fixed engine the standing gate is `make gate-g0`
(`code/gate_G0_engine.py`), which must PASS forever.

---

## Russian summary

**FIX-001 (исправление G0, движок v2).** Нелинейный член v1 в
`code/p4_dns_les.py` копировал в дополняемую сетку 3/2 только один блок
`[:crit,:crit,:crit+1]` — три квадранта спектра молча отбрасывались — и
без нормировки `(npad/n)^3`. Аудит №27 (`data/p27x_engine_audit_g0.json`,
10/10 гейтов) показал: на тейлоре–Грине v1 возвращает машинный ноль, на
случайном соленоидальном поле ошибка 0.989, при починке одних квадрантов
отношение ровно `(2/3)^3`. Движок v2 держит все четыре квадранта и
нормировку: эталон восстановлен до 2.6e-15 (Тейлор–Грин) и 4.8e-8
(случайное поле), сохранение энергии 7.5e-22, спектральная дивергенция
3.7e-15. Стол «до/после» S5: N_G -3.67e-5 → +4.08e-4 (доля прямых снимков
0 → 24/24), S3 -0.010 → -0.465, небаланс потока 42.3 % → 7.7 %. Все
DNS-исследования перезапущены на v2, протоколы v1 заменены (восстанавливаются
из истории git); аналитические исследования дефекту не подчинены и стоят.
Постоянный регрессионный гейт: `make gate-g0`.
