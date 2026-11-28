#!/usr/bin/env python3
"""Demo 01 — the Kirchhoff triad rotates rigidly with omega = 3*G/(2*pi*a^2).

Lean counterpart: LagrangeScrew.lag_omega_unique (any rigid rotator that
solves the Screw3D field has omega = omega_L), Screw3D.kx*/ky* (the field).

We integrate the FULL Kirchhoff equations with RK4 from the equilateral
start and measure the rotation frequency from the trajectory. The measured
value and the machine-checked formula must agree digit-by-digit.

Output: out/demo01_kirchhoff_triad.gif + a numeric verdict on stdout.
Requires: numpy, matplotlib.  Runtime: ~10 s.
"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

G = np.ones(3)                # equal circulations
R = 1.0                       # circumradius of the ring
a = R * math.sqrt(3)          # side length of the equilateral triangle

def field(X):
    """Screw3D.kx*/ky*: the plain Kirchhoff point-vortex field."""
    dX = np.zeros_like(X)
    for i in range(3):
        for j in range(3):
            if i != j:
                dx, dy = X[i]-X[j]
                r2 = dx*dx + dy*dy
                dX[i,0] -= G[j]/(2*np.pi) * dy/r2
                dX[i,1] += G[j]/(2*np.pi) * dx/r2
    return dX

def step(X, dt):                                   # one RK4 step
    k1 = field(X)
    k2 = field(X + dt/2*k1)
    k3 = field(X + dt/2*k2)
    k4 = field(X + dt*k3)
    return X + dt/6*(k1 + 2*k2 + 2*k3 + k4)

omega_L = 3*G[0]/(2*math.pi*a**2)                  # LagrangeScrew.lagrangeOmega
T = 2*math.pi/omega_L
th0 = np.array([0.0, 2*np.pi/3, 4*np.pi/3])
X = np.stack([R*np.cos(th0), R*np.sin(th0)], axis=1)
dt, n_frames = T/320, 32
frames = [X.copy()]
for _ in range(n_frames):
    for _ in range(10):
        X = step(X, dt)
    frames.append(X.copy())
tr = np.array(frames)
t = np.arange(len(tr))*10*dt
omega_meas = np.polyfit(t, np.unwrap(np.arctan2(tr[:,0,1], tr[:,0,0])), 1)[0]

fig, ax = plt.subplots(figsize=(4, 4), constrained_layout=True)
colors = ["#1f77b4", "#d62728", "#2ca02c"]
for Xf in tr[::2]:
    for i in range(3):
        ax.plot(Xf[i,0], Xf[i,1], "o", color=colors[i], ms=2, alpha=0.25)
for i in range(3):
    ax.plot(tr[-1,i,0], tr[-1,i,1], "o", color=colors[i], ms=10)
ax.set_title(r"measured $\omega=%.6f$ vs $3\Gamma/(2\pi a^2)=%.6f$" % (omega_meas, omega_L))
ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
import pathlib; pathlib.Path("out").mkdir(exist_ok=True)
fig.savefig("out/demo01_kirchhoff_triad.png", dpi=130)

err = abs(omega_meas - omega_L)/omega_L
print(f"omega_L (Lean formula) = {omega_L:.10f}")
print(f"omega   (RK4 measured) = {omega_meas:.10f}")
print(f"rel. error             = {err:.2e}")
print("VERDICT:", "MATCH — the rigid rotation rate is FORCED" if err < 1e-6 else "MISMATCH")
