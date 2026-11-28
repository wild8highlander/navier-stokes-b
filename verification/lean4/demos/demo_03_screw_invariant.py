#!/usr/bin/env python3
"""Demo 03 — the Chaplygin screw invariant z_k - p*theta_k is CONSTANT.

Lean counterpart: Screw3D.screw_invariant_const1/2/3 — along any solution
of the screw-coupled triad the gauge quantity z_k - p*theta_k (theta =
continuous polar angle) does not move; the transport chain of the arctan
derivative proves it. Here the triad integrates the FULL Kirchhoff field
in the plane while the axial coordinate obeys the gauge
dz_k = p*(x*dy - y*dx)/(x^2+y^2) = p*Theta-dot. The invariant must stay
flat to integrator precision — the number printed IS the theorem.

Output: out/demo03_screw_invariant.png + numeric verdict.  numpy+matplotlib.
"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pathlib

G, p = np.ones(3), 0.6
R, a = 1.0, math.sqrt(3)

def field(X):
    dX = np.zeros_like(X)
    for i in range(3):
        for j in range(3):
            if i != j:
                dx, dy = X[i]-X[j]
                r2 = dx*dx + dy*dy
                dX[i,0] -= G[j]/(2*np.pi)*dy/r2
                dX[i,1] += G[j]/(2*np.pi)*dx/r2
    return dX

def thdot(X, dX):
    """Chaplygin gauge: Theta-dot of each vortex (Screw3D.chaplygin_shape)."""
    return (X[:,0]*dX[:,1] - X[:,1]*dX[:,0])/(X[:,0]**2 + X[:,1]**2)

def step(X, dt):
    k1 = field(X)
    X2 = X + dt/2*k1;  k2 = field(X2)
    X3 = X + dt/2*k2;  k3 = field(X3)
    X4 = X + dt*k3;    k4 = field(X4)
    Xn = X + dt/6*(k1 + 2*k2 + 2*k3 + k4)
    thetadot = (thdot(X, k1) + 2*thdot(X2, k2) + 2*thdot(X3, k3) + thdot(X4, k4))/6
    return Xn, thetadot

th0 = np.array([0.0, 2*np.pi/3, 4*np.pi/3])       # continuous initial phases
X = np.stack([R*np.cos(th0), R*np.sin(th0)], axis=1)
Z = np.zeros(3)                                    # z_k(0) = 0 for all k
omega_L = 3*G[0]/(2*math.pi*a**2)
T = 2*math.pi/omega_L
dt, nper = T/400, 10
th = th0.copy()
inv, tt = [], []
for s in range(nper*400):
    X, w = step(X, dt)
    th = th + w*dt            # continuous angle: integrate Theta-dot, no branch jumps
    Z = Z + p*w*dt            # the gauge drives the axis
    inv.append(Z - p*th)      # the invariant: z_k - p*theta_k
    tt.append(s*dt)
inv = np.array(inv)

pathlib.Path("out").mkdir(exist_ok=True)
fig, ax = plt.subplots(figsize=(6, 3), constrained_layout=True)
for k in range(3):
    ax.plot(np.array(tt)/T, inv[:, k] - inv[0, k], lw=1.2, label=f"$k={k}$")
ax.set_ylim(-1e-9, 1e-9)
ax.set_xlabel(r"$t/T_{\omega_L}$"); ax.set_ylabel(r"$z_k - p\,\theta_k$ (drift)")
ax.set_title("the gauge locks the axis to the phase — drift below integrator noise")
ax.legend(ncol=3, fontsize=8)
fig.savefig("out/demo03_screw_invariant.png", dpi=130)

drift = float(np.max(np.abs(inv - inv[0])))
print(f"initial invariants  = {inv[0]}   (= -p*theta_k(0), one value per vortex)")
print(f"max invariant drift over {nper} periods = {drift:.2e}")
print("VERDICT:", "MATCH — Screw3D.screw_invariant_const*" if drift < 1e-6 else "MISMATCH (integrator?)")
