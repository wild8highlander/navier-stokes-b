# 08 — The between-run ensemble of the P4 protocol: the forcing-stream axis, population statistics of the forward base and the b-shift

> **Protocol:** `data/p8h_multistream.json`; **script:**
> `code/08_multistream_ensemble.py`.
> **Program:** b-bridge / Research No. 8 (the designated No. 8 of
> docs/ROADMAP.md R2 — executed)
> **Status:** executed 2026-12-11; every number below is produced by
> `08_multistream_ensemble.py` and pinned in `data/p8h_multistream.json`
> (`all_pass = false` — gate S4 is the study's filed finding, §2;
> SHA-256 of the sources and of the reference protocol recorded).
> Figure: `assets/{,ru/}fig10_multistream.{png,svg}`;
> GIF: `assets/gif5_ensemble_buildup.gif`.
> **Design:** four independent streams of the committed P4 protocol —
> identical engine, grid, IC construction and ensemble bookkeeping,
> differing only in the rng seed: {424242 (the canonical run), 424243,
> 424244, 424245} × (1600-step spin-up + 24 snapshots × 10 steps).
> **Machinery:** the exact No. 4 diagnostics per snapshot, plus the shell
> spectrum and the band C_K fit.
> *(Русская версия: `theory/ru/08_multistream_ensemble.md`)*

---

## 0. Executive verdict

Every DNS-based number of Research No. 4–6 inherited ONE forcing
realization. No. 8 turns the DNS-side quantities into population
statistics over four streams (96 snapshots):

1. **The canonical trajectory is bitwise-embedded in the ensemble**
   (gate S1: stream 424242 vs the pinned №4 rows — max abs diff = 0.0).
   The between-run machinery changed nothing about the canonical run; all
   №4-derived numbers remain exactly valid.
2. **The forward base is a population property: `N_G(0) > 0` on 96/96
   snapshots across all four streams** (gate S2 ≥ 0.95, measured 1.000).
   The №4 claim (24/24 forward) upgrades from a run property to a
   protocol-class property.
3. **The base magnitude is stream-dependent: `N_G(0)` = +4.15 / +4.07 /
   +3.61 / +3.70 ·10⁻⁴** (streams in seed order) — pooled
   **+3.883440·10⁻⁴ ± 0.40·10⁻⁴** (population SD over the 96 snapshots).
   The forcing realization is a first-order input of the coherent base:
   the stream means span ±7 % of the pooled mean, while the inferential
   decomposition (№10) attributes η² = 0.34 of the total variance to the
   between-stream axis — most of the scatter now lives within streams.
4. **The b-shift ratio `b·N⁽¹⁾/N_G(0)` is stream-dependent:
   0.126 / 0.117 / 0.119 / 0.106** — pooled **0.1170 ± 0.0087**. The №4
   headline (the canonical stream's 0.126) is the canonical value; the
   ratio is a population quantity with a ±7.4 % spread — it inherits the
   base's stream scatter.
5. **The protocol-level balance splits (gates S3/S4):** per-stream
   ensemble ε within −8.5 % of the canonical stream (2.413–2.637·10⁻³;
   gate S3 ≤ ±10 % — OK) but per-stream Re_λ within −11.0 %
   (106.3–119.5; gate S4 ≤ ±10 % — **FAILED, filed**): the
   forcing/dissipation balance is ε-robust, while Re_λ is
   chaos-sensitive — the per-stream trajectories are pointwise
   divergent (the No. 27 pointwise caveat), and the Re_λ spread exceeds
   the registered consistency band. This is the study's filed finding
   (§2), not a hidden failure.

---

## 1. Per-stream results

| stream | ε (ens) | Re_λ | N_G(0) (ens) | forward | b·N⁽¹⁾/N_G(0) | C_K fit | slope | κ_S |
|---|---|---|---|---|---|---|---|---|
| 424242 (canonical) | 2.6372·10⁻³ | 119.5 | +4.1515·10⁻⁴ | 24/24 | **0.1261** | 2.170 | −2.85 | 1.1527 |
| 424243 | 2.5134·10⁻³ | 108.5 | +4.0740·10⁻⁴ | 24/24 | **0.1165** | 2.113 | −2.69 | 1.1525 |
| 424244 | 2.4760·10⁻³ | 106.3 | +3.6061·10⁻⁴ | 24/24 | **0.1188** | 2.139 | −2.81 | 1.1611 |
| 424245 | 2.4130·10⁻³ | 107.1 | +3.7021·10⁻⁴ | 24/24 | **0.1064** | 2.073 | −2.60 | 1.1588 |
| **pooled** | — | — | **+3.883440·10⁻⁴ ± 0.40·10⁻⁴** | **96/96** | **0.1170 ± 0.0087** | — | — | — |

Reading of the table:

* The canonical stream is the *most* turbulent-looking one (highest
  Re_λ); its №4 numbers are not an outlier of the protocol — ε sits
  within the gate S3 band on every stream — but they are not the
  population mean either.
* The stream-ordering of `N_G(0)` correlates with nothing mechanical we
  measured here (ε is flat to −8.5 % across streams) — the coherent
  base is sensitive to the large-scale forcing configuration (the low-k
  modes inside |k| ≤ 2.5), which varies per seed. This is exactly the
  kind of quantity that requires the between-run axis to be quoted with
  errors.
* The κ_S plateau persists per stream (means 1.1525–1.1611, all inside
  the №5 band [1.10, 1.20]) — Route A stays population-stable while
  Route B's base scatters: the two-route asymmetry sharpens at the
  population level.

## 2. Gates — and the filed finding

| gate | threshold | measured | result |
|---|---|---|---|
| S1 bitwise stream-0 vs pinned №4 | max abs diff = 0.0 | **0.0e+00** | OK |
| S2 pooled forward fraction | ≥ 0.95 | **1.000** (96/96) | OK |
| S3 per-stream ε band vs canonical | ≤ ±10 % | max 8.5 % | OK |
| S4 per-stream Re_λ band vs canonical | ≤ ±10 % | **max 11.0 %** | **FAIL — filed** |

**The filed finding (gate S4).** The per-stream Re_λ means are 119.5 /
108.5 / 106.3 / 107.1 against the registered ±10 % consistency band
around the canonical stream (119.5): the maximum deviation is 11.0 %.
The protocol's diagnosis: the per-stream trajectories are
chaos-sensitive (the No. 27 pointwise caveat), so the between-run
Re_λ spread exceeds the band, while the ε spread stays inside its own
(S3 OK) and the pooled forward base is 96/96 (S2 OK). Disposition:
**filed** — re-registering the consistency band is a new pre-registered
protocol, not a tuning of this gate. What failed is the Re_λ
*consistency band*, not the forward base and not the balance: the study
is carried as a first-class filed result (`all_pass = false` by design
of the convention).

## 3. Consequences for the program

1. **№4's headline survives, with an error bar.** The honest way to
   quote the coherent channel henceforth is the population value
   `+3.883440·10⁻⁴ ± 0.40·10⁻⁴` (pooled, 96 snapshots) or, inferentially,
   the two-stage interval of №10 ([+3.018879, +4.748001]·10⁻⁴, t = 14.29).
2. **The forward-base claim is now a population theorem at 48³:**
   96/96 forward snapshots over four independent forcing realizations —
   the coherence base of the real cascade does not depend on the
   particular forcing draw, only its magnitude does. The campaign
   extends the same claim to 240/240 (№12) and 384/384 (№14).
3. **The between-run axis is now the standard error source.** Any future
   48³ DNS-based number in this program should either use the pooled
   statistics of this protocol (96 snapshots) or quote the stream spread;
   the inferential apparatus that does so is №10.
4. **The remaining statistical gap is resolution** (the 96³ rerun, №13;
   the 48³-accessible subset is attacked by the ladder experiment,
   `09_viscosity_ladder.py`, Research No. 9).

## 4. Reproduction

```
cd research_b_bridge/code
python3 08_multistream_ensemble.py     # ~18-20 min, numpy-only, deterministic
```

runs the four streams sequentially (stream 0 cross-checked bitwise against
`../data/p4d_dns_functional.json`), and writes
`data/p8h_multistream.json`-equivalent next to the script (move to `data/`
to refresh the pinned copy): per-stream rows with spectra and insertion
coefficients, stream summaries, population statistics, gates, `all_pass`,
source hashes. Reference verdict — see the protocol's `gate_results`
(S1 measured 0.0; S2 1.000; S3 max 8.5 %; S4 max 11.0 %, filed;
`all_pass = false`).

Conventions: those of №4 (kinetic E(k), `|S̄| = √(2 S:S)`, sharp test
filter Δ = 4dx, Leonard-form `N_G`, zero-Nyquist derivatives,
ε-regularized ω̂) applied unchanged to four seeds of the committed P4
protocol.
