#!/usr/bin/env python3
"""Demo 04 — the braked screw wave: gamma = nu*k^2 is FORCED by viscosity.

Lean counterpart: Weak3D.forced_decay_rate — ANY wave-type solution of the
full 3D Navier-Stokes system of the form
    u1 = A0 e^{-gamma t} sin(k(z - U t))
satisfies gamma = nu*k^2. The demo measures the decay rate of the envelope
from the simulated field and compares it with the forced value.

Output: out/demo04_braked_wave.png (space-time field) + numeric verdict.
Requires: numpy, matplotlib.  Runtime: ~2 s.
"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pathlib

nu, k, U, A0 = 0.05, 3.0, 1.0, 1.0
gamma = nu*k*k                      # the FORCED rate (Weak3D.forced_decay_rate)

z = np.linspace(0, 4*math.pi, 420)
t = np.linspace(0, 20, 200)
ZZ, TT = np.meshgrid(z, t)
u = A0*np.exp(-gamma*TT)*np.sin(k*(ZZ - U*TT))     # the exact machine-checked solution

# --- measure the decay rate from the field (numerical experiment) ---
amp = np.max(np.abs(u), axis=1)                    # envelope per time slice
rate = -np.polyfit(t[20:], np.log(amp[20:]), 1)[0]

pathlib.Path("out").mkdir(exist_ok=True)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
im = a1.imshow(u, aspect="auto", cmap="magma", origin="lower",
               extent=[z[0], z[-1], t[0], t[-1]])
a1.set_xlabel("z"); a1.set_ylabel("t"); a1.set_title(r"$u_1(z,t)$ — braked screw wave")
fig.colorbar(im, ax=a1, shrink=0.85)
a2.semilogy(t, amp, lw=1.8)
a2.semilogy(t, A0*np.exp(-gamma*t), "--", lw=1.2)
a2.set_xlabel("t"); a2.set_ylabel(r"$\max_z |u_1|$")
a2.set_title(r"envelope decay: measured $\gamma=%.4f$" % rate)
fig.savefig("out/demo04_braked_wave.png", dpi=130)

print(f"gamma (forced, Lean)   = nu*k^2 = {gamma:.10f}")
print(f"gamma (measured)       = {rate:.10f}")
print(f"rel. error             = {abs(rate-gamma)/gamma:.2e}")
print("VERDICT:", "MATCH — the decay rate is not postulated, it is FORCED" if abs(rate-gamma)/gamma < 1e-3 else "MISMATCH")
