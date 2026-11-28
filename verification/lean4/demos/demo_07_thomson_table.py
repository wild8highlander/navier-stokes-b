#!/usr/bin/env python3
"""Demo 07 — the proved Thomson table, recovered numerically.

Lean counterpart: Stability3D.linX1..linY3 + eig_trans1/2, eig_rot,
eig_dil, eig_shapeU/W — the 6x6 rotating-frame linearization of the
screw anchor has EXACTLY the spectrum
    { +3i, -3i, +3i, -3i, 0, 0 }        (translations x2, shape, phase/size)
— no mode grows exponentially (the anchor is linearly stable).

The demo builds the 6x6 Jacobian of the rotating-frame Kirchhoff field at
the equilateral anchor by finite differences and prints its eigenvalues.
They must coincide with the machine-checked table, digit by digit.

Output: numeric table on stdout (and out/demo07_thomson_table.txt).
Requires: numpy only.  Runtime: < 1 s.
"""
import math
import numpy as np
import pathlib

a = 1.0                          # side length (Lean convention)
R = a/math.sqrt(3)               # circumradius: LagrangeScrew.lagX
w = 1.0/R**2                     # omega-tilde for Gamma=1 (no 1/2pi normalization)

def K(X):
    """Plain Kirchhoff field, Gamma_j*(-dy, dx)/r^2 (Screw3D.kx*/ky* x 2pi)."""
    Xr = X.reshape(3, 2)
    dX = np.zeros_like(Xr)
    for i in range(3):
        for j in range(3):
            if i != j:
                dx = Xr[i,0]-Xr[j,0]; dy = Xr[i,1]-Xr[j,1]
                r2 = dx*dx + dy*dy
                dX[i,0] += -dy/r2
                dX[i,1] +=  dx/r2
    return dX.ravel()

th0 = np.array([0.0, 2*np.pi/3, 4*np.pi/3])
X0 = (R*np.stack([np.cos(th0), np.sin(th0)], axis=1)).ravel()

# finite-difference Jacobian of K at the anchor
Jk = np.zeros((6, 6)); eps = 1e-7
for c in range(6):
    e = np.zeros(6); e[c] = eps
    Jk[:, c] = (K(X0+e) - K(X0-e))/(2*eps)

# subtract the rigid rotation omega-tilde * J (the rotating frame)
Jrot = np.zeros((6, 6))
for i in range(3):
    Jrot[2*i, 2*i+1] = -w
    Jrot[2*i+1, 2*i] =  w
A = Jk + Jrot

ev = list(np.linalg.eigvals(A))
lean_table = [0j, 0j, -3j, -3j, 3j, 3j]

lines = []
lines.append("numeric Jacobian spectrum      Lean (Stability3D.eig_*)")
used = [False]*6
ok = True
for z_lean in lean_table:
    pick = min((i for i in range(6) if not used[i]),
               key=lambda i: abs(ev[i] - z_lean))
    match = abs(ev[pick] - z_lean) < 1e-3
    used[pick] = True
    ok = ok and match
    z_num = ev[pick]
    lines.append(f"  {z_num.real:+7.4f}{z_num.imag:+7.4f}i          "
                 f"{z_lean.real:+5.1f}{z_lean.imag:+5.1f}i   {'MATCH' if match else 'MISMATCH'}")
report = "\n".join(lines)
pathlib.Path("out").mkdir(exist_ok=True)
pathlib.Path("out/demo07_thomson_table.txt").write_text(report + "\n")
print(report)
print("VERDICT:", "MATCH — the proved table is reproduced numerically" if ok else "MISMATCH")
