#!/usr/bin/env python3
"""Demo 06 — the braking protocol: cos^n(dt*theta_b) EXACTLY equals the
exponential envelope at the calibrated step.

Lean counterpart: Protocol.protocol_ode_form — with
gamma_eff = -ln(cos(dt*theta_b))/dt the discrete protocol amplitude
cos(dt*theta_b)^M equals exp(-gamma_eff * M*dt) IDENTICALLY (not
asymptotically); plus gammaEff_ratio_tendsto: gamma_eff/dt -> theta_b^2/2.

Output: out/demo06_braking_protocol.png + numeric verdict.  numpy+matplotlib.
"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pathlib

b = 1.0/(4*math.pi + 2*math.sqrt(3))            # Foundation.bCorrection
theta_b = math.asin(b)                          # Basic.sin_
dt = 0.25
gamma_eff = -math.log(math.cos(dt*theta_b))/dt  # Protocol.gammaEff

n = np.arange(0, 60)
discrete = np.cos(dt*theta_b)**n                # Braking2D.vort_brakingIter
continuous = np.exp(-gamma_eff*dt*n)            # the ODE-form envelope

pathlib.Path("out").mkdir(exist_ok=True)
fig, ax = plt.subplots(figsize=(6, 3), constrained_layout=True)
ax.plot(n*dt, discrete, "o", ms=4, label=r"protocol $\cos^n(dt\,\theta_b)$")
ax.plot(n*dt, continuous, "-", lw=1.2, label=r"$e^{-\gamma_{\rm eff}t}$")
ax.set_xlabel("t"); ax.set_ylabel("amplitude")
ax.set_title(r"discrete braking rides exactly on the exponential ($dt=%.2f$)" % dt)
ax.legend(fontsize=8)
fig.savefig("out/demo06_braking_protocol.png", dpi=130)

dev = float(np.max(np.abs(discrete - continuous)))
ratio = gamma_eff/dt
print(f"gamma_eff           = {gamma_eff:.12f}")
print(f"gamma_eff/dt        = {ratio:.12f}   (limit theta_b^2/2 = {theta_b**2/2:.12f})")
print(f"max |discrete-cont| = {dev:.2e}   (identity, not an approximation)")
print("VERDICT:", "MATCH — protocol_ode_form reproduced" if dev < 1e-15 else "MISMATCH")
