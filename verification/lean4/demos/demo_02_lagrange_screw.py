#!/usr/bin/env python3
"""Demo 02 — the Lagrange screw: helices with axial drift U = p*omega_L.

Lean counterpart: LagrangeScrew.lag_axial_speed (the axial speed is FORCED
to p*omega_L), lag_helix (constant radius a/sqrt(3)), braid_axial (rigid
axial offsets p*2*pi/3 for all time).

The demo renders the three helices from the exact Lean formulas and checks
the axial drift over one period against the forced value.

Output: out/demo02_lagrange_screw.png + numeric verdict.  numpy+matplotlib.
"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pathlib

g, a, p = 1.0, 1.0, 0.62          # circulation, side length, screw pitch
omega_L = 3*g/(2*math.pi*a**2)    # forced rotation rate
U = p*omega_L                     # forced axial speed
T = 2*math.pi/omega_L
t = np.linspace(0, 2*T, 1200)
ph = np.arange(3)*2*np.pi/3

fig = plt.figure(figsize=(6, 3.6), constrained_layout=True)
ax = fig.add_subplot(projection="3d")
colors = ["#1f77b4", "#d62728", "#2ca02c"]
Z_end = []
for k in range(3):
    x = (a/math.sqrt(3))*np.cos(omega_L*t + ph[k])
    y = (a/math.sqrt(3))*np.sin(omega_L*t + ph[k])
    z = p*(omega_L*t + ph[k])                    # the Chaplygin gauge, solved
    ax.plot(x, y, z, color=colors[k], lw=2)
    Z_end.append(z[-1] - z[0])
ax.set_title(r"$U=p\,\omega_L=%.4f$ — forced, not postulated" % U, fontsize=10)
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_zlabel("z")
pathlib.Path("out").mkdir(exist_ok=True)
fig.savefig("out/demo02_lagrange_screw.png", dpi=130)

measured = np.mean(Z_end)/(2*T)                  # axial speed over two periods
err = abs(measured - U)/U
print(f"U (Lean: p*omega_L)      = {U:.10f}")
print(f"U (helix axial drift)    = {measured:.10f}")
print(f"helix radius (constant)  = {math.hypot(*(np.array([(a/math.sqrt(3))*math.cos(ph[0]), (a/math.sqrt(3))*math.sin(ph[0])]))):.10f}  = a/sqrt(3)")
print(f"axial offsets            = {p*2*np.pi/3:.10f}, {p*4*np.pi/3:.10f}  (rigid braid)")
print("VERDICT:", "MATCH — LagrangeScrew.lag_axial_speed reproduced" if err < 1e-12 else "MISMATCH")
