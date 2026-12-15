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

Every DNS-based study of the module is **re-run under engine v2**
(2026-12-14); the regenerated protocols replace the pinned v1 files in
`data/` and carry the new `integrity.inputs` hash of `p4_dns_les.py`.
The v1 protocols remain reconstructible from git history. The analytic
studies never invoke `DNS.nl`, are unaffected by the defect, and stand
(bit-exact re-runs of No.3/№10/№15-style audits reproduce the pinned
files verbatim; No.15/№18 were re-run because their INPUT protocols
were replaced). The re-run outcome table:

| study | v2 outcome | filed gates (engine-v2 bands) |
|---|---|---|
| №4 unified functional | 7/8 gates PASS | TD1_m31 (snapshot 8's M31 ≈ 10⁻⁶ — ill-conditioned ratio) |
| №5 filter scaling | 3/4 PASS, G1 bitwise 0.0 | G4 (C_s^B = 0.113 vs the v1 band [0.0330, 0.0350]) |
| №6 dynamic procedure | 3/3 PASS | — (the v1 backscatter report was the defect: C_dyn² > 0 on 24/24) |
| №8 multistream | 3/4 PASS, S1 bitwise 0.0 | S4 (the between-stream Re_λ spread vs the v1 ±10 % band) |
| №9 viscosity ladder | 3/3 PASS | — |
| №10 error budget | 8/8 PASS | — (the magnitude CLOSES: [+3.02, +4.75]·10⁻⁴, t = 14.3) |
| №11 filter axis | 5/6 PASS, K1 bitwise 0.0 | K6 (min r = 0.061 vs the v1 0.25) |
| №12 stream extension | 6/6 PASS | — (all 10/10 streams forward; the v1 S5 backscatter draw was the defect) |
| №13 resolution 96 | W0×4 + W2/W3/W5 PASS | W1/W4/W4b (the decay-dominated budget, as in v1) |
| №14 stream campaign | 8/8 PASS | — (16/16 streams forward) |
| №16 backtransfer | 5/5 PASS | — (the X2 state does not occur under v2) |
| №17 cross-method | R1/R3/R5 PASS | R2/R4/R6 (the decay-stage magnitude entanglement, as in v1) |
| №19 forced-stationary 1 | B0/D1 PASS | B1/B2/B4/W4/W4b/W5 (the v2 equilibrium: Re_λ 219.7, share 0.63) |
| №20 forced-stationary 2 | C0/C2/D1 PASS | C1/C3/W4/W4b/W5 (**C2 now PASSES**: Re_λ 172.9 IN [150, 180]) |
| №21 natural forcing | N0–N3/N5–N8 PASS ×4 | N4 ×4 (the share 0.42–0.43 ABOVE the band) |

The registry after the rebuild: **27 studies — 16 pass, 11 filed;
166/196 gates; claims 150/150 verified** (the conditional №20 ladder
point P = 0.37 was never reached — the v2 descent entered the band at
P = 1.11 — so its claim is dropped). The preregistered bands that now
fail were calibrated on v1 data whose Germano numerator was ~10×
suppressed by the quadrant defect; re-registering them for engine v2
is a NEW pre-registration, not a tuning — the module keeps the failures
filed, exactly as its convention demands.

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
