#!/usr/bin/env python3
"""Figure: the misalignment sweep (new experiment) + reproduction summary."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

R = json.load(open("/home/user/phase-gyre-audit/results/independent_btheta.json"))
rows = R["misalignment_sweep"]["rows"]
mu = np.array([r["mu"] for r in rows])
F1 = np.array([r["F1_raw"] for r in rows])
O1 = np.array([r["O1_raw"] for r in rows])
k = R["misalignment_sweep"]["F1_vs_mu_sqrt_1mmu2_fit_k"]
shape = mu * np.sqrt(np.maximum(1 - mu**2, 0))

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))

ax[0].plot(mu, F1, "o-", color="#2c6fbb", lw=2, label=r"measured $F_1(\mu)$")
ax[0].plot(mu, k * shape, "--", color="#e07b39", lw=2,
           label=r"fit $k\,\mu\sqrt{1-\mu^2}$, $R^2=0.909$")
ax[0].axhline(0, color="k", lw=0.6)
ax[0].set_xlabel(r"misaligned energy share  $\mu$")
ax[0].set_ylabel(r"cubic-channel response $F_1$")
ax[0].set_title("NEW: cubic-channel response vs misalignment")
ax[0].legend(fontsize=9)
ax[0].grid(alpha=0.3)

ax[1].plot(mu, O1, "s-", color="#7a4fb6", lw=2, label=r"$\Omega_1(\mu)$")
ax[1].axhline(0, color="k", lw=0.6)
ax[1].set_xlabel(r"misaligned energy share  $\mu$")
ax[1].set_ylabel(r"enstrophy first-order coeff $\Omega_1$")
ax[1].set_title(r"enstrophy response: zero at $\mu=0$ (Beltrami no-go)")
ax[1].legend(fontsize=9)
ax[1].grid(alpha=0.3)

fig.suptitle("Phase-Gyre Atlas audit — independent B_theta implementation, new fields",
             fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig("/home/user/phase-gyre-audit/results/fig_misalignment_sweep.png", dpi=140)
print("saved results/fig_misalignment_sweep.png")
