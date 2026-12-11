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
(max abs diff = 0.0), and every protocol carries `all_pass` with
pre-registered gates. See `docs/AUDIT_2026-12-11.md` §1.3.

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
(the №1 path resolution; the missing `sk_core.py` dependency of №4; the
manifest's stale PUSH_INSTRUCTIONS.md entry — the file itself was later
removed at the owner's request, see CHANGELOG); READMEs, figures (fig7–9, en+ru) and the
docs/ folder added; the v1 pinned protocols and push_packages left
byte-stable. Full list: `docs/CHANGELOG.md`.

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
search). Everything else — №2–9 and the figures — runs self-contained.
