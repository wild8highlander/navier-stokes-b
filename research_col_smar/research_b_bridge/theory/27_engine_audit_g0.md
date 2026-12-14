# No.27 — G0 engine audit (theory)

RU twin: `theory/ru/27_engine_audit_g0.md`. Protocol: `data/p27x_engine_audit_g0.json`. Script: `code/27_engine_audit_g0.py`.

## 1. The two defects of the nonlinear term

Reference term: `NL = P[−(u·∇)u]` (convective form + Leray projection). `DNS.nl` in `p4_dns_les.py` (lines 104–142):

**Defect 1 — quadrants.** `phys()` copies into the 72³ padded grid only the `[:crit, :crit, :crit+1]` block, crit = 16. On the rfftn half-grid, indices 0…47 correspond to kx = 0…23 and kx = −24…−1; the `[:16]` slice keeps only kx, ky ∈ {0…15} — one quadrant out of four. The same slice sits at the output. Spectral carrier: kx ∈ {0…15}.

**Defect 2 — normalisation.** The inverse transform normalises by the grid volume: zero-padding 48³ → 72³ shrinks the physical amplitude by (72/48)³. A product of two such fields gives (2/3)⁶, the forward transform returns (3/2)³ — the total factor is (2/3)³ = 0.296296…, exactly as observed after fixing the quadrants.

**Reference.** Full complex FFT (all quadrants), 2/3 mask by \|k\| ≤ crit, Leray projection. Reference check: ⟨u·NL⟩ = 4.7e-20 (energy conservation by skew-symmetry).

## 2. Audit numbers

| Check | Value |
|---|---|
| orig Taylor–Green \|nl\|/\|ref\| | 1.25e-16 (machine zero; reference rms 0.072169) |
| orig random solenoidal | 0.056228 |
| quadrants fixed only | 0.296296296 = (2/3)³ |
| both fixes (DNSfix subclass over the pinned engine) | 2.607e-15 / 4.78e-8 |

## 3. Identities used in the before/after diagnostics

- **Ц2:** ∇·(ω̂×u) = u·(∇×ω̂) − \|ω\| (exact vector identity).
- **Ц3:** P[ω×u] = −NL; with uniform normalisation P[w₀] = −NL/ω₀ ⇒ N1^unif = −D_NL N_G/ω₀.
- **Betchov algebra:** tr(AAᵀS) = tr S³ − tr(Ω²S), Ω² = (ωωᵀ − \|ω\|²I)/4 ⇒ ⟨∂_k u_i ∂_k u_j S_ij⟩ = ⟨tr S³⟩ − ¼⟨ωSω⟩; with Betchov-1 ⟨tr S³⟩ = −¾⟨ωSω⟩ this equals −⟨ωSω⟩; with Betchov-2 ⟨ωSω⟩ = −(35/2)⟨s₁³⟩ we get N_G → (Δ²/12)⟨ωSω⟩ = −(35/24)Δ²⟨s₁³⟩ and C_sB² = 35\|S₃\|/(24·15^{3/2}κ_S) = 0.0251\|S₃\|/κ_S (Smagorinsky norm: \|S\|² = 2S:S ⇒ ⟨\|S\|²⟩ = ⟨ω²⟩; No.27 confirms numerically: ratio 1.000).
- **Re_λ:** code: u′ = √(2·ΣE) = √6·u′_text, λ = √(15ν·u′²/ε) = √6·λ_text ⇒ Re_λ,code = 6·(E_spec/E_phys)·Re_λ,text (the E_spec/E_phys factor is the non-Hermitian kz = 0 excess injected by the random forcing; No.27 confirms the formula to 4 digits on both engines).

## 4. Gates (preregistered in the protocol)

E1 (fix reproduces the reference, 1e-4 on both tests), E2 (Betchov-1 within 1e-4; Betchov-2 in [0.9; 1.1] on the fixed engine), E3 (flux balance ≤ 0.15), E4 (Re_λ(code)/(Re_λ(textbook)·E_spec/E_phys) = 6 ± 2 %), G1 (quadrant factor = (2/3)³ ± 1e-6), G9 (Galilean linearity, 2 %), G10 (clock correction in [0.85; 1.05]).

## 5. What the study does not do

It does not modify pinned files (the fix is an in-memory subclass); it does not replace the campaign (one flow S5); it does not estimate the Ito term D_F (open item of No.28).
