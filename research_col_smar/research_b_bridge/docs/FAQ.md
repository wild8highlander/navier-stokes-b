# FAQ.md — questions the module actually gets asked

Honest answers, with pointers to the pinned numbers. The tone follows the
module's provenance conventions: if the module does not know, it says so.

---

**Q: Is `b` derived from the Navier–Stokes equations here?**
No. This module *assumes* the parent program's geometric constant
`b = 1/(4π + 2√3)` and measures what it does to the turbulence statistics
that the Smagorinsky–Kolmogorov constants live on. The outcome is a
quantified, falsifiable role: `b` (through the rotation `B_θ`) manufactures
the Route-B sector at O(b) with the forward sign at `θ_b`, at ~21 % of the
Route-A constant on the synthetic protocol class, and at O(1) relative to
the real-cascade Germano base at Δ = 4dx. It does *not* derive
`C_s = 0.173` — the 4-field protocol refuted that claim (No. 3 J3), and
the ensemble confirmed the refutation (No. 7). See `docs/GLOSSARY.md`,
"the manufactured constant".

**Q: Why should I trust the numbers?**
Because they are pinned to code by SHA-256 and reproduce. The 2026-12-11
audit reran the whole track: №2/№3/№4 reproduced their committed protocols
**byte-identically**, №5 reproduced the №4 DNS ensemble **bitwise**
(max abs diff = 0.0 — true in the environment that produced the pinned
protocol; a different numerical environment gives machine-precision
differences, see the reproduction question below), and every protocol
carries `all_pass` with
pre-registered gates; the gate conventions are fixed in the pinned protocols.

**Q: The dynamic constant is negative on 21/24 snapshots — is the code
broken?**
No — that is the honest output of the repo's unclamped dynamic convention:
a negative raw least-squares coefficient means the *fixed* Smagorinsky
closure over-dissipates at this resolution (backscatter detection), which
is a known property of coarse-grid a priori/dynamic tests. No. 6 measures
the b-shift against that honest base (and finds the shift O(10) larger),
reporting the sign distribution in the protocol. Nothing is clamped.

**Q: Why is κ_S so close to the Gaussian value 1.1418 on the DNS? Isn't
turbulence intermittent?**
It is — but the intermittency that matters for the *filtered* strain lives
at scales the 48³ grid's test filter resolves poorly. No. 5 measured the
whole κ_S(Δ) curve: a near-Gaussian plateau [1.1385, 1.1467] at every
resolved filter width. The intermittency correction to C_s is a
resolution statement on this run; a resolved 96³ run (docs/ROADMAP.md R1)
is the designated test.

**Q: Can I rerun everything? How long?**
Yes: numpy-only, deterministic, no network. №1: seconds (needs the
master-track tensor dumps); №2: ~1.5 min; №3: ~3 min; №4: ~6 min; №5:
~4 min; №6: ~5 min; №7: ~6 min; №8: ~18 min (four DNS runs); №9: ~12 min
(four DNS runs). Total ≈ 55 min single-threaded. The committed protocols
in `data/` were produced by exactly these scripts.

**Q: What exactly changed in v2 relative to v1?**
Research No. 5–7 and 8–9 added; №1–4 theory documents extended with v2
sections (no pinned number altered); the audit's three defects fixed
(missing PUSH_INSTRUCTIONS.md; the №1 path resolution; the missing
`sk_core.py` dependency of №4); READMEs, figures (fig7–9, en+ru) and the
docs/ folder added; the v1 pinned protocols and push_packages left
byte-stable. The findings and fixes are on the record in
`docs/AUDIT_2026-12-12.md` and the pinned protocols.

**Q: The README says "separation ×51–2080" but the theory doc says
×52–2080 — which is it?**
51.49 (the exact protocol value for coherent_r1) rounds to 51; the v1
README carried a stale "×52". The v2 README uses the exact range. This was
audit finding D4.

**Q: What is the strongest claim this module can support?**
That the two-route universality curve is a real, machine-verified
structure; that a single geometric rotation parameter moves the pair
(C_s, C_K) strictly along the Route-B direction at O(b) with a sign
selected by the handedness; and that this channel rivals the dynamical
Germano base of a real cascade at coarse test filters — all reproducible
at byte level from the committed code. The claim it explicitly does *not*
support: that `b` alone derives the classical constants.

**Q: Where should a newcomer start reading?**
`README.md` (the arc) → `docs/GLOSSARY.md` (the vocabulary) →
`theory/01` (the audit — everything follows from the corrected master
relation) → `theory/03` (the separation theorem) → `theory/04` (the real
cascade). The Russian versions of all theory documents live in
`theory/ru/`.

**Q: Does anything here depend on the master-track files outside this
folder?**
One input: №1's rerun needs the tensor dumps
`research_col_smar/results/p5c_tensors_{dns,gauss}.f64` (the pinned
protocol ships in `data/`, and the script locates the dumps by upward
search). Everything else — №2–11 and the figures — runs self-contained.

**Q: The coherent base of the real cascade is "not statistically resolved".
Doesn't that invalidate No. 4?**
No — it *qualifies* it, and that is the point of No. 10. What the module
claims about the coherence channel is a **sign statement with an
interval**: `N_G(0) > 0` on 96/96 snapshots, in 100 % of the 4000
bootstrap replicates and in every leave-one-stream-out subset, but with
a 95 % two-stage interval of `[−1.80·10⁻⁴, +5.48·10⁻⁴]` — the
*magnitude* of the base is not determined by four forcing realizations
(the between-stream variance carries η² = 0.98 of the total). No. 4's
*structural* results (the odd-channel selection rule, the O(1) b-shift,
the κ_S shield, the forward sign) are unaffected; its *magnitude*
now carries the honest interval. The open axis is named in
`docs/ROADMAP.md` R5: more forcing streams (and a resolved run, R1).

**Q: Why does the module quote a two-stage interval instead of the
bootstrap everyone uses?**
Because the cluster bootstrap needs many clusters: with k = 4 the
variance of a mean of four draws with replacement carries a `1/k²`
factor on the between-cluster component, and the measured bootstrap
standard error is 0.43× the analytic one (No. 10, gate E1b). The
two-stage estimator with `k−1` degrees of freedom is conservative by
construction and is the module's recommendation. The failed first-design
gate is recorded in the protocol and in §3 of `theory/10`.

**Q: How do I check that the README still matches the data?**
`python3 engine/bb_cli.py claims` — every headline number of the README
is registered in `docs/CLAIMS.json` with its protocol, its JSON pointer
and its tolerance; the command recomputes all of them and reports the
deviation. `bb verify` also checks the schema of every protocol, the
gate state and the SHA-256 manifest.

**Q: Can I resolve the dissipation range at 48³ by raising the
viscosity?**
No — and No. 9 measured why. The ladder reaches k_max/k_η = 1.73 at
ν = 0.005 (the dissipation range is then inside the box), but the free
band k ∈ [4, 9] gets *steeper*, not Kolmogorov-like: −3.34 → −4.87 →
−7.35 → −9.73, always steeper than −5/3, with the C_K fit of the band
collapsing 3.19 → 0.11 and its residual rms growing 0.50 → 2.29. The
band is dissipation at every rung, and the price is 63 % of the
Reynolds number (Re_λ 166.9 → 61.7). At 48³ the only lever left is a
bigger grid (ROADMAP R1).

**Q: Is the "bitwise reproduction" claim of No. 5 still true?**
It is true *in the environment that produced the pinned protocol*, and
that is now stated explicitly everywhere. Re-run in a different
numerical environment, the same gate (the bitwise comparison of the
pinned No. 4 ensemble) deviates by 8.5·10⁻¹⁴ — machine precision — and
therefore fails the bitwise criterion while passing a machine-precision
one. The failing re-run is shipped as
`data/p5e_filter_scaling_rerun_2026-12-11.json`; the pinned protocol is
unchanged; the audit section that carried the detailed diagnosis was
removed from the tree by the author's decision.

**Q: A gate of mine failed at the first design. Is that a bug?**
No — it is the module's convention to file it. Four gates failed at
their first design in the v3 pass (No. 10 E1b, No. 11 K1 and K6, No. 9
V1). In each case the protocol keeps a `first_design_record` with the
original criterion, the measurement and the diagnosis, and the
re-registered gate is stronger or differently scoped, never simply
loosened. The corrections are on the record in the pinned protocols.
