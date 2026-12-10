# Research No.3 (b-bridge): joint universality of (C_s, C_K) — theorems J1–J4

Built on top of `research/no2-b-response` (Research No.1/No.2). This PR
lands the final theorem of the b-bridge chain
`b → phase coherence → transport statistics → (C_K, C_s)`.

## Files

| File | Role |
|------|------|
| `03_joint_universality.md` | the theorem document: the two-route universality curve, its b-response, the balance angle, the physical-angle verdict |
| `03_joint_universality.py` | numerical verification (deterministic, seed 20261210, 48³, numpy-only; imports `02_b_response_experiment.py`) |
| `p3c_joint_universality.json` | pinned protocol, `all_pass = true`, SHA-256 of both sources |
| `README.md` | research-track table extended with the No.3 row |

## The four theorems (each machine-verified)

1. **J1 — two-route determinism.** The pair
   `C_s(s) = √B(s)`, `C_K(s) = (2/3)[π²κ_S(s)B(s)]^{−2/3}` with
   `B(s) = N_G[s]/(Δ²⟨|S̄|³⟩[s])` is the unique solution of
   {Route A, Route B} at every angle `s = sin θ` — the universality curve
   of the coherence parameter. Verified as an arithmetic identity to
   **6.7·10⁻¹⁶** on all 30 positive-branch points.
2. **J2 — response of the curve.** On sign-symmetric ensembles
   `C_s²(s) = β₁·s + O(s²)` with `β₁ = N⁽¹⁾/(Δ²⟨|S̄|³⟩⁰)`: fitted/predicted
   **1.00000002–1.00000003** (probe-window fits); the triad carrier
   `M3⁽¹⁾` to 6·10⁻⁸. κ_S and the shell-spectrum amplitude respond only
   even in s (odd parts at θ_b ≤ 0.09 % / ≤ 0.14 %) — Route A and C_K are
   b-shielded; Route B is not.
3. **J3 — the balance angle is outside the rotation range.** Linear-response
   balance `s* = C_s,A²·Δ²⟨|S̄|³⟩/N⁽¹⁾ = 1.21–1.38 > 1` on all four fields;
   the measured positive branch confirms: the manufactured constant peaks
   at `C_s ≈ 0.052–0.056` (32–35 % of the Route-A value) near
   `s ≈ 0.19–0.30` and is turned over by the cubic `w³`-channel
   (`c₃ ≈ −0.46`, the same on all fields). Route-A balance is reached only
   on the negative branch (`s ≈ −0.75…−0.84`) — the wrong handedness.
4. **J4 — the physical-angle verdict.** At `s = b = 1/(4π+2√3)` the routes
   separate by two orders of magnitude in relative shift (ratio 52–2080):
   Route A moves ≤ 0.06 %; Route B moves at O(b) — a manufactured
   dissipative numerator with `c_s^{inj} = 0.0338–0.0365` =
   **20.9–22.4 %** of the Route-A value (forward sign selected by
   `θ_b > 0`), and a **+33–38 %** shift of the existing numerator on the
   coherent fields.

## Why this closes the program

The claim "`b` alone derives `C_s = 0.173`" is falsified on the protocol
fields; what `b` determines is exactly quantified: the sign of the
phase-coherence correction, its linearity
(`ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` — the dynamic-procedure correction), and
~21 % of the synthetic-field deficit at θ_b. The remaining 79 % is the
coherent base `N_G(0)` of a real cascade — measurable in one pass of the
unified functional on the P4 DNS fields (the designated follow-up).

## Reviewer notes

- Additive change: only the four files above; nothing existing is modified
  except the `README.md` table.
- The verification reuses the pinned No.2 machinery (seed 20261210, same
  fields, same conventions) — every number is reproducible from the
  committed sources, which are locked by SHA-256 in the protocol.
- The even s²-channel of the Germano numerator is *predicted* by the
  response calculus but reproduced only at the 25–65 % level on the fixed
  protocol fields (realization-level quantity); no theorem or gate relies
  on it, and the caveat is documented in the protocol and the document.
