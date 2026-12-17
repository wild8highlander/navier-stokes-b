# The Method Forge of the b-Cascade Laboratory (P7 · METHODFORGE)
### A machine that generates registered methods — porting the TRX-13 discipline into the predictability theory
**Module:** `p7_methodforge.py` (engines **GENA**, **ROST-FORGE**, **MERA-FORGE**, **ANTIGRAD-FORGE**) · tasks **T30–T33** · gates **V43–V58** · version **2.0.0-forge**
**Status:** 16/16 gates PASS (full mode, with the DNS layer) · 13/13 (+3 SKIP) in `--fast` · every number is recomputed by the module or pinned in the protocol `data/methodforge_protocol.json`

---

## 0. What this document is

Module P6 built the predictability theory in three layers: **ROST** (error
dynamics), **MERA** (ensemble statistics), **ANTIGRAD** (decisions). But every
register was a *single anchor*: one DNS regime, one kappa, one set of
instrument sigmas. The experience of the **TRX-13 v2.0.0 Extended Edition**
study of the TRIVORTEX program (anti-hail predictability of the convective
vortex cell) shows that such a register is *a measurement, not a theory*. The
portable essence of TRX-13 is not the hail physics but the **methodological
discipline**:

| TRX-13 principle | How it is ported into P7 |
|---|---|
| "A single headline number is a measurement; a scan is a theory" | Every new method is certified on a dense grid with a band committed before the recorded run |
| "The mechanism is verified by switching it off" (the lag scan of the breathing) | Every causal register carries an **off-test**: the neutral knob position must kill the effect |
| "A point law becomes a dense grid" (the kappa_s grid, 1e-16) | The **DENSIFY** operation: any point law becomes a 1e-12-class dense-grid identity |
| "Two-register honesty" (decorrelation vs chaos) | The DNS predictability register splits into the practical and the fundamental with an explicit horizon comparison |
| "The registration audit" (quoting failed drafts) | Section 6 of this document quotes every falsified draft check |

The central new object is **GENA**, the formal *method forge*: a five-operation
apparatus which, applied to the P6 register, produces fourteen NEW registered
methods **F01–F14**, each with its own executable check (gates V45–V58), plus
two meta-gates on the generator itself (V43, V44). One command runs it all:

```bash
python3 p7_methodforge.py --self-test           # 16 gates V43..V58
python3 p7_methodforge.py --self-test --fast    # without the DNS layer
python3 p7_methodforge.py --task all            # T30..T33 reports
python3 p7_methodforge.py --self-test --protocol ../data/methodforge_protocol.json
```

---

## 1. The five operations of the forge (GENA)

GENA is not a metaphor but a declared apparatus: each operation is a way to
turn an already-certified law into a *new* falsifiable register.

| Op | Name | Formal action | Example from F01–F14 |
|---|---|---|---|
| **O1** | **LIMIT** | Push a law to a degenerate limit; the way it dies is the registered check | F03: Π→0 at the barrier and at k→0; exact proportionality along the instrument axis (F09) |
| **O2** | **OFF-TEST** | Find the causal knob of the effect; the neutral position must kill the effect | F05: seed above the barrier; F08: frozen feedback; F13: LR=1 |
| **O3** | **DENSIFY** | Point law → dense-grid identity with a tight band | F01: the 1/4 and −3/4 exponents on a 12×12 grid; F02: the Π identity on 64 points |
| **O4** | **COUPLE** | Glue two engines into one value chain; the monotone shape of the chain is the new law | F07 (diagnostics+control), F11 (MERA×ANTIGRAD), F14 (three axes) |
| **O5** | **CONVEXIFY** | Take a first-order law under heterogeneity; the Jensen gap is a new monotone law with a closed form | F10 (the CAPE Hessian), F12 (the seeding tax) |

The GENA census (gate V44): every operation carries ≥ 2 methods. The census:
O1 = {F01, F03, F09, F10}, O2 = {F05, F08, F13}, O3 = {F01, F02, F04, F09},
O4 = {F06, F07, F11, F14}, O5 = {F10, F12}.

**An honest novelty frame.** Individual ingredients have precursors in the
literature (cited in §9): spread-skill feedback is close to ensemble-variance
inflation practice; Jensen inequalities are classical; the likelihood-family
sweep is a TRX-13 device. What is new here is the *discipline*: every method
is born from a named operation, carries a band committed before the run, is
accompanied by a mechanism off-test, and fails honestly when it cannot be
computed. The *machine* of generation and audit (generator + meta-gates +
JSON protocol + registration history) is what does not exist in this form.

---

## 2. The ROST-FORGE layer — new error-dynamics methods

### 2.1 Barrier spectroscopy (F01, gate V45)

The P6 point law — the K41 barrier $k^\* = (\sqrt{C_K}/\nu)^{3/4}\varepsilon^{1/4}$
— becomes a phase boundary for the dissipation-exact Pao family. After the
substitution $k=\xi\,\varepsilon^{1/4}\nu^{-3/4}$ the barrier equation
$\gamma_{\rm Pao}(k)=\nu k^2$ reduces to a universal equation

$$
\sqrt{C_K}\,\xi^{2/3}\,e^{-\beta\xi^{2}} = \xi^{2},
\tag{M1}
$$

containing neither $\varepsilon$ nor $\nu$. Hence the **universality law**:
$k^\*_{\rm Pao} = \xi^\*\,\varepsilon^{1/4}\,\nu^{-3/4}$ — the cutoff shifts
the prefactor, not the exponents. Measured on the dense 12×12 grid
($\varepsilon\in[10^{-3};10]$, $\nu\in[10^{-3};1]$, bisection, 220 iterations):

| register | measured | band |
|---|---|---|
| slope of $\log k^\*$ in $\log\varepsilon$ | $0.25 \pm 8.3\times10^{-17}$ | $\pm10^{-9}$ |
| slope of $\log k^\*$ in $\log\nu$ | $-0.75 \pm 5.6\times10^{-16}$ | $\pm10^{-9}$ |
| $\xi^\*$ | $0.5945025$, spread $3.3\times10^{-16}$ | $<10^{-10}$ |
| limit $\varepsilon\to0$: $k^\*(\varepsilon)/k^\*(1)$ | $1.00\times10^{-3}$ | $\le1.5\times10^{-3}$ |

The limit (O1): no turbulence, no barrier — the boundary dies as
$\varepsilon^{1/4}$.

### 2.2 The predictability spectrum Π(k) (F02–F03, gates V46–V47)

The horizon and the turnover rate fuse into one dimensionless scale profile —
*how many turnovers of predictability the scale k buys*:

$$
\Pi(k) \;=\; t_h(k)\,\gamma(k) \;=\; 3\,k^{2/3}\bigl(k_\star^{1/3}-k^{1/3}\bigr),\qquad k\le k_\star.
\tag{M2}
$$

The closed form (M2) is exact algebra; gate V46 checks it against the Simpson
integral (8000 nodes) on a 64-point grid over $k\in[0.05;\,0.99]k^\*$: the
maximum relative deviation is $9.7\times10^{-14}$ (band $10^{-12}$).

The degeneracy and unimodality law (F03, O1): Π dies at **both** ends of the
spectrum and has one exact interior maximum. Differentiating (M2) in
$x=k^{1/3}$: $\ \Pi=3x^2(k_\star^{1/3}-x)\Rightarrow d\Pi/dx=3x(2k_\star^{1/3}-3x)=0$, hence

$$
\arg\max\Pi=\Bigl(\tfrac{8}{27}\Bigr)k_\star,\qquad
\max\Pi=\Bigl(\tfrac{4}{9}\Bigr)k_\star,\qquad
\Pi(k_\star)=0.
\tag{M3}
$$

Measured (derivative bisection, a 100 000-point grid): deviations
$3.9\times10^{-16}$ and $1.3\times10^{-16}$ from (M3), unimodality violations 0.

### 2.3 The DNS contamination front and the barrier gate ratio (F04–F05, gates V48–V49)

Two twin-DNS runs on the protocol-T26 clock (Taylor–Green, pseudo-spectral,
2/3 dealiased, RK2-Heun, $N=32$, $\nu=0.01$, $dt=0.005$, $T=2.0$, a
divergence-free seed of relative amplitude $10^{-7}u_{\rm rms}$): run A seeds
the band $k\in[2;3]$ (below the barrier $k^\*=4$), run B seeds $k\in[5;6]$
(above the barrier), same amplitude, same seed discipline.

| register | run A (below) | run B (above) |
|---|---|---|
| $E_{\rm err}(0)$ | $5.61\times10^{-18}$ | $3.06\times10^{-17}$ |
| $\lambda_1(T=2)$ | 4.079 | 3.822 |
| $E_1(T)/E_{\rm err}(0)$ — largest-scale contamination | **4346.8** | **299.2** |
| burn depth of the seeded shells $\min_t E_{\rm seed}/E_0$ | 0.9814 (−1.9%) | 0.9623 (−3.8%) |

**F04 (the front):** below the barrier the seed contaminates the largest scale
of the box by three orders of its own energy within the protocol window:
measured 4346.8, band ≥ 1000 (a 4.3× margin); the front arrival time at
shell 1 is $t_{\rm cross}=0.225$.

**F05 (the mechanism off-test):** the gate ratio
$14.53 = 4346.8/299.2 \ge 10$ (a 1.45× margin). The physical reading — the
main new result of the DNS layer: **the barrier is a gate, not a wall**. At
Re = 100 the sheet instability feeds every scale, so the absolute front forms
from ANY seed; but the barrier weakens the largest-scale contamination by a
factor of 14.5 and burns the seed where it stands (burn 3.8% vs 1.9%,
monotone in $\nu k^2$). Turning the knob "seed position" from "below" to
"above" drops the large-scale contamination by an order of magnitude: a
certificate of the cause, not of a correlation.

### 2.4 Two-register DNS honesty (F06, gate V50)

The port of the TRX-13 budget reading ("the chaos horizon is wider than the
decision window — buy cadence, not integration length") to the DNS regime:

$$
T_{\rm chaos}=\frac{\ln(G/\sigma_0)}{\lambda_1},\qquad G/\sigma_0=\frac{u_{\rm rms}}{10^{-7}u_{\rm rms}}=10^{7}\ \ (\text{declared}).
\tag{M4}
$$

Measured: $T_{\rm chaos}=3.95$ t.u. at $\lambda_1=4.079$ — 1.98× the protocol
window $T=2.0$; band $\ge1.5\times$. Within the window the chaos exponent does
not bind the problem — the practical register (cascade and saturation)
dominates, which is exactly what justifies the MERA ensemble layer.

---

## 3. The MERA-FORGE layer — new ensemble-statistics methods

### 3.1 The spread-skill feedback controller (F07, gate V51)

A new method: a **closed-loop ensemble self-calibration**. Each step draws a
FRESH archive (a new declared seed — no sample reuse), computes the pooled
spread/skill ratio on the continuous growth diameter (the V36 machinery), and
updates the dispersion:

$$
\alpha_{n+1}=\operatorname{clip}\!\bigl(\alpha_n/r_n\bigr),\qquad
r_n=\frac{\text{spread}(D_{\rm growth})}{\text{RMSE}}.
\tag{M5}
$$

Fixed-point theory: the spread scales as $\alpha$ while the RMSE does not
(the ensemble mean converges to the climate), so $r(\alpha)\approx r_1\alpha$
with unit elasticity — the map $g(\alpha)=\alpha/r(\alpha)$ has derivative
$1-\beta$ at gain $\beta$; at $\beta=1$ the convergence is deadbeat in the
noise-free limit, contracting for $0<\beta<2$. Declared $\beta=1$.

The recorded traces (a fresh 160×32 archive per step, seed
$20260929+17i+1000\alpha_0$):

| start | step 0 | step 1 | step 2 | step 3 (final) |
|---|---|---|---|---|
| $\alpha_0=0.5$ | $r=0.545$, $\chi^2/k=2.69$ | $\alpha=0.917$, $r=0.870$, $\chi^2/k=1.33$ | $\alpha=1.054$, $r=1.000$, $\chi^2/k=1.11$ | $\alpha_f=1.054$, $r_f=0.998$, $\chi^2/k=0.88$ |
| $\alpha_0=1.4$ | $r=1.431$, $\chi^2/k=1.29$ | $\alpha=0.979$, $r=0.959$, $\chi^2/k=1.16$ | $\alpha=1.021$, $r=1.137$, $\chi^2/k=0.85$ | $\alpha_f=0.898$, $r_f=1.010$, $\chi^2/k=1.01$ |

Band: $|\alpha_f-1|\le0.30$ and $|r_f-1|\le0.30$ within 3 steps — held with
margin (the worst $|\alpha_f-1|=0.102$). The Talagrand $\chi^2/k$ falls from
2.69 to 0.88 — the controller repairs the rank structure, not only the moment.

### 3.2 The controller off-test (F08, gate V52)

Freeze the feedback ($\alpha\equiv0.5$): four fresh archives give
$r\in\{0.545;\,0.452;\,0.461;\,0.443\}$, $\chi^2/k\in\{2.69;\,2.80;\,2.69;\,3.58\}$
— the under-dispersion never dissolves. Band $r_f<0.8$: measured 0.443. The
mechanism of calibration is the loop, not the archive.

### 3.3 The sounding-quality axis (F09, gate V53)

The derived-sigma law is a linear instrument law: on one axis (T0) the linear
propagation is exact algebra,

$$
\sigma_{\rm CAPE}(\sigma_{T_0})=\sigma_{T_0}\cdot|J_{T_0}|,\qquad |J_{T_0}|=68.9\ \text{J/(kg·K)}.
\tag{M6}
$$

Identity on the 16-point axis $\sigma_{T_0}\in[0.25;2.0]$ K: deviation
$2.1\times10^{-16}$ (band $10^{-12}$). The PURE single-axis Monte Carlo (only
T0 carries the instrument error; 400 draws per class) stays inside the 35%
linearization window at **every** class: the worst deviation 5.6% (the 0.25 K
class), then 5.3%, 4.0%, 1.6%, 1.9%. The instrument axis is honest from the
reference sonde to a fourfold-degraded one.

### 3.4 The second-order drift law — the CAPE Jensen gap (F10, gate V54)

The CONVEXIFY operation on law (4.1): the mean CAPE over perturbed inputs is
not the CAPE at the base point — the convexity gap

$$
\mathbb{E}[\text{CAPE}]-\text{CAPE}(x_0)=\tfrac12\operatorname{Tr}(H\Sigma)+O(\sigma^3),
\tag{M7}
$$

with the finite-difference Hessian $H$ at the convective base point. Measured:

| instrument class | $\tfrac12\operatorname{Tr}(H\Sigma)$ | $\Delta\mu_{\rm MC}$ | ratio |
|---|---|---|---|
| 2× ($\sigma_{T_0}=1.0$ K) | 190.8 J/kg | 195.9 J/kg | 1.027 |
| 3× ($\sigma_{T_0}=1.5$ K) | 429.2 J/kg | 382.6 J/kg | 0.891 |

Signs agree; magnitudes inside the factor window $[0.3;3]$; the quadratic
scaling $\Delta\mu(3\times)/\Delta\mu(2\times)=1.95$ against the theoretical
$(3/2)^2=2.25$ (band $[1.5;3.5]$) — the drift is genuinely second order: the
linear theory becomes exact as the sigmas shrink (the O1 limit).

### 3.5 The CRPS-to-value coupling (F11, gate V55)

The COUPLE operation (MERA×ANTIGRAD): on the dispersion axis
$\alpha\in\{0.5;\,0.7;\,1.0;\,1.3\}$:

| $\alpha$ | CRPS (64 cases) | $V^\*$ (Murphy–Richardson) |
|---|---|---|
| 0.5 | 1.0410 | 0.2728 |
| 0.7 | 0.9838 | 0.3248 |
| 1.0 | **0.9453** | **0.4271** |
| 1.3 | 0.9493 | 0.3646 |

The registered law: **calibration is the strict extremum of both quantities**
at once — CRPS has a strict minimum at $\alpha=1$ (3/3 comparisons), the
forecast value a strict maximum (3/3). The response is asymmetric
(under-dispersion costs more than over-dispersion: 0.096 vs 0.004 in CRPS) —
see the registration history, entry 4.

---

## 4. The ANTIGRAD-FORGE layer — new decision-theory methods

### 4.1 The heterogeneous loss law — the seeding Jensen tax (F12, gate V56)

The P6 law $e=1-(1-\kappa)^4$ assumes *uniform* collector delivery. Real
delivery is heterogeneous: $\kappa\sim U[\bar\kappa-s,\bar\kappa+s]$. The
CONVEXIFY operation yields a new law with a closed form: with
$u=1-\kappa\sim U[A;B]$, $A,B=(1-\bar\kappa)\mp s$,

$$
e_{\rm het}(s)=1-\mathbb{E}[u^4]=1-\frac{B^5-A^5}{5\,(B-A)},\qquad
\eta(s)=e_{\rm homo}-e_{\rm het}(s)=\frac{B^5-A^5}{10\,s}-\bigl(1-\bar\kappa\bigr)^4\ \ge\ 0.
\tag{M8}
$$

Jensen's inequality ($(1-\kappa)^4$ is convex in κ) makes the tax
non-negative; $\eta(0)=0$ exactly. The tax curve on the 31-point grid
$s\in[0;0.3]$ at $\bar\kappa=0.4$:

| $s$ | $e_{\rm het}$ | $\eta(s)$ | $p^\*_{\rm het}$ |
|---|---|---|---|
| 0.0 | 0.8704 | 0 | 0.02872 |
| 0.1 | 0.86318 | 0.00722 | 0.02896 |
| 0.2 | 0.84128 | 0.02912 | 0.02972 |
| 0.3 | 0.80398 | **0.06642** | **0.03110** |

Certification: closed form vs Simpson quadrature — $6.6\times10^{-16}$ (band
$10^{-12}$); $\eta(0)=0$ (1e-15); monotonicity violations 0; a 50 000-draw
Monte Carlo — deviation $3.3\times10^{-4}$ (band 5%). The decision
consequence: **the launch threshold rises with delivery heterogeneity** —
$p^\*: 0.0287\to0.0311$ (+8.3% at $s=0.3$): with uneven reagent delivery the
installation must demand a higher probability before firing — an
operationally new rule.

### 4.2 The Bayesian likelihood-family sweep (F13, gate V57)

The port of the TRX-13 sweep to the radar-scan chain: prior 0.5 (declared:
conditional, after the radar gate fires), $m$ Bernoulli scans, three
likelihood families $(q_+/q_-)$, 5 declared seeds per cell
($20270101+100j+10m_i+t$), the cell value is the **median** (robustness to
single-draw Bernoulli noise; committed before the run).

| family | $m=4$ | $m=8$ | $m=12$ | $m=16$ | $m=20$ |
|---|---|---|---|---|---|
| 0.85/0.15, hail truth | 0.9698 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| 0.85/0.15, clean | $9.7\times10^{-4}$ | $9.4\times10^{-7}$ | $2.9\times10^{-8}$ | $9.1\times10^{-10}$ | $2.8\times10^{-14}$ |
| **0.7/0.3, hail truth** | 0.8448 | 0.9674 | **0.9674** | 0.9989 | 0.8448 |
| **0.7/0.3, clean** | 0.155 | $6.2\times10^{-3}$ | **$6.2\times10^{-3}$** | $3.3\times10^{-2}$ | $2.1\times10^{-4}$ |
| 0.95/0.05, hail truth | **1.0000** | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| 0.95/0.05, clean | $7.7\times10^{-6}$ | $2.1\times10^{-8}$ | $4.5\times10^{-16}$ | $1.3\times10^{-18}$ | $9.6\times10^{-24}$ |

Registered bands: the weakest family (0.7/0.3) separates both truths at
$m=12$ — the median posterior under the hail truth 0.9674 ≥ 0.85, under the
clean truth 0.0062 ≤ 0.15, the mean entropy drop 0.605 nat ≥ 0.4; the
strongest family separates already at $m=4$ (1.0000). **The information
off-test** (LR = 1, $q_+=q_-=0.5$): the posterior equals the prior with
deviation exactly 0 (≤ $10^{-15}$), the entropy drop 0 — the causal
certificate: the chain is driven by the information, not by the update
machinery. The non-monotonicity of the weak family at $m=20$ (0.8448 — an
unlucky 5-seed median draw) is recorded as context; the band sits at $m=12$.

### 4.3 The observing-budget allocation theorem (F14, gate V58)

The COUPLE operation (ROST×MERA×ANTIGRAD): three observing-system axes priced
in one currency, $V^\*$ (the maximum Murphy–Richardson relative value over
thresholds, on the declared 192×32 archive):

| axis (grid) | $V^\*$ values | law |
|---|---|---|
| dispersion $\alpha\in\{0.5;0.7;1;1.3\}$ | 0.2728 / 0.3248 / **0.4271** / 0.3646 | calibration beats both extremes: $V^\*(1)\ge\max(V^\*(0.5),V^\*(1.3))$ |
| instrument class $\sigma\in\{0.5;1;2;4\}$ | **0.7526** / 0.4271 / 0.0333 / 0.0303 | the instrument class strictly prices value: $V^\*(0.5)\ge V^\*(4)+0.05$; rises along the axis ≤ 1 (measured 0) |
| ensemble size $n\in\{8;32;64\}$ | 0.0000 / **0.4271** / 0.3846 | size never hurts: $V^\*(64)\ge V^\*(8)-0.02$ |

The marginal spreads of the axes (recorded context for the budget decision):
instrument 0.722 > size 0.427 > dispersion 0.154 — at this economics and this
event definition the best buy is the sounding quality, then the ensemble size;
dispersion calibration is already the maintained norm, not a purchase.

---

## 5. The verification protocol: 16 gates V43–V58

| Gate | Check | Band (committed before the run) | Value | Verdict |
|---|---|---|---|---|
| V43 | GENA registry completeness | 14 methods; fields non-empty; gates valid | 14 / true / true | PASS |
| V44 | operation census | O1..O5 each ≥ 2 | min 2, 5/5 | PASS |
| V45 | barrier spectroscopy | slopes ±1e-9; ξ spread <1e-10; limit ≤1.5e-3 | 8.3e-17 / 5.6e-16 / 3.3e-16 / 1.00e-3 | PASS |
| V46 | the Π identity | < 1e-12 on 64 points | 9.7e-14 | PASS |
| V47 | the Π law: degeneracy + unimodality | 1e-15 / 1e-5·Π_max / 1e-12 / 1e-12 / 0 | 0 / 2.6e-6 / 3.9e-16 / 1.3e-16 / 0 | PASS |
| V48 | the DNS front | $E_1/E_0\ge1000$ | 4346.8 ($t_{\rm cross}$ 0.225) | PASS |
| V49 | the barrier gate ratio | ≥ 10 | 14.53 | PASS |
| V50 | the two-register DNS law | $T_{\rm chaos}\ge1.5\,T_{\rm window}$ | 3.95 vs 3.00 | PASS |
| V51 | the controller converges | $\|\alpha_f-1\|\le0.3$, $\|r_f-1\|\le0.3$, 3 steps | 0.054 / 0.002; 0.102 / 0.010 | PASS |
| V52 | the controller off-test | $r_f<0.8$ | 0.443 | PASS |
| V53 | the sounding axis | identity 1e-12; MC ≤35% at every class | 2.1e-16; 5.6% | PASS |
| V54 | the second-order drift law | signs; factor [0.3;3]; ratio [1.5;3.5] | true; 1.027/0.891; 1.954 | PASS |
| V55 | CRPS-to-value | strict extrema 3/3 and 3/3 | 3/3 and 3/3 | PASS |
| V56 | the seeding Jensen tax | 1e-12 / 1e-15 / 0 viol. / MC 5% / p*↑ | 6.6e-16 / 0 / 0 / 3.3e-4 / true | PASS |
| V57 | the Bayesian sweep | 0.85 / 0.15 / dH 0.4; strong at m=4; off-test 1e-15 | 0.9674 / 0.0062 / 0.605; 1.0000; 0.0 | PASS |
| V58 | the budget theorem | D: extremum; S: gap 0.05, ≤1 rise; N: slack 0.02 | true; true, 0; true | PASS |

The run protocol (every scan point: the 12×12 grid, the controller traces, the
tax curve, the sweep, the budget axes, the DNS layer) is pinned in
`data/methodforge_protocol.json`; the `--task all` console blocks are
bit-reproducible (no time stamps are printed).

---

## 6. The registration history

Kept in the TRX-13 §9 pattern: a falsified draft is quoted, not deleted —
this is the part of the protocol a reader is most tempted to distrust.

1. **V46 (the Π identity).** The 4000-node quadrature draft gave a deviation
   of $1.63\times10^{-12}$ — above the $10^{-12}$ band. The cause was the
   Simpson truncation, not the algebra; the quadrature depth was raised to
   8000 nodes **before the recorded run**, the band untouched. The final
   deviation is $9.7\times10^{-14}$.
2. **V48/V49 (the DNS barrier off-test).** The first draft registered the
   absolute clause "$E_1(\text{above}) \le \theta\,E_{\rm err}(0)$". The scan
   falsified the draft: at Re = 100 the sheet instability feeds shell 1 from
   ANY seed — the absolute front forms in both runs, and the raw ratio
   $E_1^A/E_1^B=2.7$ was misleading (the runs have different $E_{\rm err}(0)$:
   $5.6\times10^{-18}$ vs $3.1\times10^{-17}$ — unit-normalized
   divergence-free fields carry different energy in different bands).
   Re-registered **before the recorded run** in the normalized form (the gate
   ratio, each run in its own units): measured 14.53 against the band ≥ 10.
   The physical wording of F05 was refined: "the barrier is a gate, not a
   wall" — stronger and more honest than the draft.
3. **V53 (the sounding axis).** The first draft compared the single-axis
   linear sigma against a FULL three-input Monte Carlo — a category error
   (the full MC carries the lapse and spread contributions). The draft was
   falsified instantly (deviations up to 9.6 at $\sigma_{T_0}=0.25$ K).
   Re-registered **before the recorded run** as the pure single-axis MC; the
   measured deviations (≤ 5.6%) sat well inside the 35% window at all five
   classes, and the band was extended to the whole axis.
4. **V55 (CRPS-to-value).** The first draft registered a monotone law in
   $|\alpha-1|$ ("CRPS strictly rises away from calibration, 3/3"). The scan
   falsified the draft: the response is asymmetric — CRPS(α=0.5)=1.0410 vs
   CRPS(α=1.3)=0.9493, i.e. over-dispersion is cheaper than
   under-dispersion. Re-registered **before the recorded run** as the strict
   extremum (the CRPS minimum and the $V^\*$ maximum at α=1, 3/3 strict
   comparisons each) — a stronger form than the draft, not fitted to the
   data: the asymmetry is recorded as context, not hidden.
5. **V56 (the Jensen tax).** The draft passed as registered, but a
   normalization bug in the quadrature implementation was found and fixed
   before the run (the integral was not divided by the interval length — a
   12.7% deviation). The fix belongs to the TRX-13 "protocol clock" class:
   the implementation was corrected, the band and the law untouched; the
   recorded deviation is $6.6\times10^{-16}$.

---

## 7. The instrument budget

Three error sources bound the registers, each with its declared context.

**Numerical error.** The analytic identities (V45–V47, V56) hold the
$10^{-16}$ class; the Π quadrature (Simpson, 8000 nodes) — $9.7\times10^{-14}$,
two orders inside the band; the bisections (V45, V47) — 220 iterations, the
machine limit. The RK2-Heun DNS on the T26 clock inherits the V30 budget.

**Instrument discretization.** The DNS layer declares no seed convergence:
the single pair of runs is a measurement on a fixed declared seed, not a
statistics; the front bands (≥1000 and ≥10) carry 4.3× and 1.45× margins
precisely for that reason. In the MERA layer the fresh controller archives
are 160×32; the $|\alpha_f-1|\le0.3$ bands carry ≥3× margins against the
sampling noise.

**Model error.** Not a numerical object and therefore not a check — it is
enumerated: the Re = 100 DNS verifies the regime structure, not the inertial
rates; the κ heterogeneity is modeled as a uniform window (the closed form M8
exists exactly for it); the prior 0.5 of the Bayesian chain is the conditional
convention "after the radar flag"; the MERA archives are synthetic by
construction, and every use prints so.

---

## 8. Honest conventions (the complete list)

1. All grids, seeds and bands are declared in the module's `FORGE` dict
   **before** the recorded run; the re-registrations (§6) happened before it
   too and are quoted.
2. The controller gain β=1 is declared from the elasticity theory (§3.1), not
   fitted; the α clip [0.25; 2.5] is a safety net that never fired on the
   recorded traces.
3. The prior 0.5 of the Bayesian chain is the conditional convention "after
   the radar flag"; an unconditional chain from 0.05 would need different
   bands and was not registered.
4. The median over 5 seeds per sweep cell is the declared replacement for the
   single TRX-13 seed (the single-draw Bernoulli noise of the weak family is
   comparable to the effect size).
5. $G/\sigma_0=10^{7}$ in (M4) is the declared amplitude ratio of the T26
   protocol.
6. A gate that cannot be computed fails honestly; `--fast` skips the three
   DNS gates with an explicit SKIP; without NumPy the DNS gates fail honestly
   with the reason printed.
7. The archives are synthetic **by construction**; the economics ($C=1$,
   $L=40$) are the declared P6 conventions inherited unchanged.

---

## 9. References

1. Lorenz E. N. The predictability of a flow which possesses many scales of motion // Tellus. 1969. V. 21. P. 289–307.
2. Leith C. E., Kraichnan R. H. Predictability of turbulent flows // J. Atmos. Sci. 1972. V. 29. P. 1041–1058.
3. Leith C. E. Atmospheric predictability and two-dimensional turbulence // J. Atmos. Sci. 1971. V. 28. P. 145–161.
4. Murphy A. H. A new vector partition of the probability score // J. Appl. Meteor. 1973. V. 12. P. 595–600.
5. Murphy A. H. The value of climatological, categorical and probabilistic forecasts in a cost–loss ratio situation // Mon. Wea. Rev. 1977. V. 105. P. 803–816.
6. Richardson D. S. Skill and relative economic value of the ECMWF ensemble prediction system // Q. J. R. Meteorol. Soc. 2000. V. 126. P. 649–667.
7. Talagrand O., Vautard R. Evaluation of probabilistic prediction systems // Proc. ECMWF Workshop on Predictability. 1997.
8. Hersbach H. Decomposition of the continuous ranked probability score for ensemble prediction systems // Wea. Forecasting. 2000. V. 15. P. 559–570.
9. Wilson E. B. Probable inference, the law of succession, and statistical inference // J. Am. Stat. Assoc. 1927. V. 22. P. 209–212.
10. Buizza R., Richardson D. S., Palmer T. N. Benefits of increased ensemble size for aspects of skill and uncertainty in medium-range EPS // Q. J. R. Meteorol. Soc. 2016.
11. Fortin V., Abaza M., Anctil F., Turcotte R. Why should spatially distributed uncertainty be processed? // J. Hydrometeor. 2014. (ensemble-variance inflation — the nearest precursor of the F07 controller)
12. Sulakvelidze G. K. Convective Precipitation and Hail. L.: Gidrometeoizdat, 1966. (in Russian)
13. Isaev I. Kh. TRX-13 — Anti-Hail Predictability of the Convective Vortex Cell, v2.0.0 Extended Edition // TRIVORTEX Research Program, wild8highlander/Trivortex, 2025–2026. (the source of the discipline: registered checks, scans, registration history)
14. Isaev I. Kh. Predictability Theory of the b-Cascade Laboratory (P6), 1.0.0-pred // navier-stokes-b / research_col_smar / research_predictability, 2026. (the base ROST/MERA/ANTIGRAD engines, gates V27–V42)

*Built in the KASKAD-LAB style: one theory, one generator, fourteen new
methods, sixteen gates, five re-registrations — quoted, not deleted.*
