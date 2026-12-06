# `lean4/docs/` — deep documentation

> **Navigation:** [repository root](../../../README.md) › [verification](../../README.md) › [lean4](../README.md) › **`docs`**

Detailed companion documentation for the Lean 4 formal core. The
[module README](../README.md) is the quick map; the two documents here
go one level deeper.

| Document | What it covers |
|---|---|
| [`MODULES.md`](MODULES.md) | A guided tour of **every** Lean file: purpose, key definitions, the full theorem inventory (272 theorems), and how each module participates in the audit chain. |
| [`3D_CLOSURE.md`](3D_CLOSURE.md) | The mathematical narrative of the 3D program: the gap that was explicitly marked in the code and README, the new mathematics that closes it (Chaplygin screw gauge → Lagrange screw → forced decay → full 3D Navier–Stokes solution), and the exact boundary between what is machine-checked and what remains open. |

Both documents reference only names that the kernel actually checked —
every theorem mentioned here can be located verbatim in the sources and
is covered (directly or via its dependencies) by
[`Tests/AxiomAudit.lean`](../Tests/AxiomAudit.lean).
