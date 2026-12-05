# README addendum — METHODFORGE (P7 · v2.0.0-forge)

> Ready-to-paste section for `research_predictability/README.md`.
> Insert after the P6 "Verification" section (or after the engines table);
> the tree block below also updates the project structure listing.

---

## 🔨 METHODFORGE — the method-generation layer (P7 · v2.0.0-forge)

**The forge does not use methods — it generates them.** The design ports the
registered-check discipline of the TRX-13 v2.0.0 Extended Edition study
(TRIVORTEX program) into the predictability theory: *a single headline number
is a measurement; a scan is a theory; a mechanism is certified by switching it
off; a failed draft is quoted, not deleted.*  The generator itself — **GENA** —
is formalized as five operations applied to the P6 register:

| Op | Name | Action |
|---|---|---|
| **O1** | LIMIT | push a law to a degenerate limit; the way it dies is a registered check |
| **O2** | OFF-TEST | find the causal knob; the neutral position must kill the effect |
| **O3** | DENSIFY | point law → dense-grid identity (1e-12 class) |
| **O4** | COUPLE | fuse two engines into one value chain |
| **O5** | CONVEXIFY | heterogeneity turns a first-order law into a Jensen gap |

**14 new registered methods F01–F14**, each with its own gate — 16 gates
**V43–V58** in total (2 meta-gates on the generator itself):

```text
[PASS] V43 GENA registry complete           [PASS] V52 controller off-test (frozen alpha)
[PASS] V44 operation census 5/5             [PASS] V53 sounding-quality axis
[PASS] V45 barrier spectroscopy (xi*)       [PASS] V54 second-order drift law
[PASS] V46 Pi closed form == numeric        [PASS] V55 CRPS-to-value coupling
[PASS] V47 Pi degeneracy + unimodality      [PASS] V56 seeding Jensen tax
[PASS] V48 DNS contamination front          [PASS] V57 Bayesian family sweep
[PASS] V49 barrier gate ratio = 14.5        [PASS] V58 observing-budget theorem
[PASS] V50 two-register DNS law             (V51 controller convergence)
[PASS] V51 spread-skill controller
```

Headline registers of the new methods:

| Method | Law | Measured |
|---|---|---|
| F01 barrier spectroscopy | $k^\* = \xi^\*\,\varepsilon^{1/4}\nu^{-3/4}$, $\xi^\*$ universal | $\xi^\* = 0.5945025$, spread $3.3\times10^{-16}$ on a 12×12 grid |
| F02/F03 predictability spectrum | $\Pi(k)=3k^{2/3}(k^{\star 1/3}-k^{1/3})$, $\arg\max=(8/27)k^\*$, $\max=(4/9)k^\*$ | identities to $10^{-16}$ |
| F04/F05 DNS front + gate | below-barrier seed contaminates shell 1 by $\ge1000\times$; the barrier is a **gate, not a wall** | 4346.8 vs 299.2 → gate ratio **14.5** |
| F06 two-register DNS | $T_{\rm chaos}=\ln(G/\sigma_0)/\lambda_1 \ge 1.5\,T_{\rm window}$ | 3.95 vs 2.0 t.u. |
| F07/F08 dispersion controller | $\alpha_{n+1}=\alpha_n/r_n$ (deadbeat at gain 1) + frozen off-test | converges in ≤3 steps; frozen stays $r=0.44$ |
| F09 sounding-quality axis | $\sigma_{\rm CAPE}=\sigma_{T_0}|J_{T_0}|$ (exact) | identity $2.1\times10^{-16}$; MC ≤ 5.6% at every class |
| F10 CAPE Jensen gap | $\mathbb{E}[\text{CAPE}]-\text{CAPE}(x_0)=\tfrac12\operatorname{Tr}(H\Sigma)$ | drift 195.9 vs 190.8 J/kg; quadratic ratio 1.95 ≈ 2.25 |
| F11 CRPS-to-value | calibration is the strict extremum of CRPS (min) and value (max) | 3/3 + 3/3 |
| F12 seeding Jensen tax | $e_{\rm het}=1-\langle(1-\kappa)^4\rangle$, tax $\eta(s)$ closed form | $\eta(0.3)=0.0664$, $p^\*$: 0.0287 → 0.0311 |
| F13 Bayesian family sweep | weakest family (0.7/0.3) separates at $m=12$; LR=1 collapses to prior | 0.9674 / 0.0062 / dH 0.605 nat |
| F14 budget theorem | calibration beats extremes; instrument class prices value; size never hurts | spreads: 0.722 / 0.427 / 0.154 |

Quick start:

```bash
cd research_predictability/code
python3 p7_methodforge.py --self-test          # 16 gates → expect 16/16 PASS
python3 p7_methodforge.py --self-test --fast   # skips the 3 DNS gates (~SKIP)
python3 p7_methodforge.py --task all           # T30..T33 reports
python3 p7_methodforge.py --task 33            # the GENA forge report
```

The full recorded protocol — every scan point of the 12×12 barrier grid, the
controller traces, the tax curve, the sweep, the budget axes and the DNS
front layer — is pinned in `data/methodforge_protocol.json`.  The
registration history (five re-registrations, each quoted with its falsified
draft) lives in `theory/methodforge_theory_RU.md` §6 / `..._EN.md` §6.

Structure additions:

```
research_predictability/
├── code/
│   ├── p7_methodforge.py            ← NEW: engines GENA / ROST-FORGE /
│   │                                  MERA-FORGE / ANTIGRAD-FORGE, tasks
│   │                                  T30–T33, gates V43–V58, self-test
│   ├── make_figures_forge.py        ← NEW: regenerates the forge figures
│   └── P7_INTEGRATION.md            ← NEW: hooks for master_col_smar.py
├── theory/
│   ├── methodforge_theory_EN.md     ← NEW: the full theory, laws (M1)–(M8)
│   └── methodforge_theory_RU.md     ← NEW: the same in Russian
├── assets/ (+ assets/ru/)           ← NEW: fig_f1..fig_f6 (SVG + PNG)
└── data/
    └── methodforge_protocol.json    ← NEW: the recorded forge protocol
```

Provenance & honesty (forge layer): every grid, seed and band is declared in
the module's `FORGE` dict **before** the recorded run; the DNS layer runs on
the protocol-T26 clock and inherits its anchors; the archives are synthetic
by construction and print so; a gate that cannot be computed fails honestly
(`--fast` skips the DNS gates with explicit SKIP statuses).

*The forge extends the KASKAD-LAB charter: one theory, one generator,
fourteen new methods, sixteen gates, five quoted re-registrations — zero
tuning.*
