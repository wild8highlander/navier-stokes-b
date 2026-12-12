# Push Package No. 6 — Code: the Dynamic-Procedure B-Response

`06_dynamic_b_procedure.py` — the executable of Research No.6: the b-response
of the dynamic Germano-Lilly procedure, the deliverable No.4 §7.1 called
"the dynamic-procedure correction".

The script measures the dynamic constant `C_dyn^2 = <LM>/<MM>` (the repo's
Germano-Lilly convention, test filter `2Delta`, Gaussian) on the pinned P4
ensemble and verifies the new theorem T-6B — the exact O(s) expansion
`C_dyn^2(s) = C_dyn^2(0) + s*dC + O(s^2)` with the insertion functionals of
the No.2 response calculus — to machine precision.

Companions in this package: `../theory/06_dynamic_b_procedure.md` and
`../data/p6f_dynamic_b_procedure.json`. Byte-identical copy of the module's
`code/06_dynamic_b_procedure.py`.
