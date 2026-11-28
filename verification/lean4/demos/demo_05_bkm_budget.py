#!/usr/bin/env python3
"""Demo 05 — the BKM budget: integral of vorticity saturates k*A0/gamma.

Lean counterpart: Weak3D.wave_vorticity_bkm_bound
    ∫_0^T k*A0*e^{-gamma t} dt <= k*A0/gamma   for every T,
the integral part of the BKM-type continuation criterion. The demo
computes the running budget and shows saturation below the bound.

Output: out/demo05_bkm_budget.png + numeric verdict.  numpy+matplotlib.
"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pathlib

k, A0, gamma = 3.0, 1.0, 0.45
t = np.linspace(0, 8, 400)
w = k*A0*np.exp(-gamma*t)                       # vorticity of the braked wave
budget = np.array([np.trapezoid(w[:i+1], t[:i+1]) for i in range(len(t))])
bound = k*A0/gamma                              # the machine-checked bound

pathlib.Path("out").mkdir(exist_ok=True)
fig, ax = plt.subplots(figsize=(6, 3), constrained_layout=True)
ax.plot(t, budget, lw=1.8, label=r"$\int_0^T \omega\,dt$")
ax.axhline(bound, ls="--", color="#d62728", lw=1.4)
ax.text(0.4, bound*1.02, r"bound $kA_0/\gamma = %.3f$" % bound, color="#d62728")
ax.set_xlabel("T"); ax.set_ylabel("accumulated vorticity")
ax.set_title("the BKM budget can never cross the line — uniformly in T")
ax.legend(fontsize=8)
fig.savefig("out/demo05_bkm_budget.png", dpi=130)

ratio = budget[-1]/bound
print(f"bound k*A0/gamma          = {bound:.10f}")
print(f"budget at T=8 (as T->inf) = {budget[-1]:.10f}")
print(f"ratio                     = {ratio:.6f}   (< 1 uniformly in T)")
print("VERDICT:", "MATCH — wave_vorticity_bkm_bound reproduced" if ratio < 1 else "MISMATCH")
