#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_complex_plane_figure.py — the complex-plane braking figure, regenerated
in-repo and verified.

Three panels:
  1. the capture cycle on the orbit circle |z| = R: revolutions 2*pi*R and
     chords sqrt(3)*R (sides of the inscribed equilateral triad);
  2. the chord triangle: |R*(omega-1)| = sqrt(3)*R with omega = e^{2i*pi/3}
     — the chord is built from the radius by the rotation alone;
  3. the braking unit cos(theta_b) + i*sin(theta_b) = (sqrt(P^2-R^2) + i*R)/P:
     Im = the radius share R/P = b, the per-cycle decrement is the radius
     shortfall (P - sqrt(P^2-R^2))/P.

After rendering, the PNG is verified mechanically:
  * it opens, has the expected pixel size (1980 x 690 @150 dpi);
  * it is not blank (>= 1% non-background pixels);
  * determinism: byte-compare against the committed asset; if bytes differ
    (library-version drift), a pixel-exact comparison (>= 99.9% equal) is
    required instead, and the fact is recorded.

Output: verification/lean4/assets/complex_plane_braking.png
"""
import hashlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "verification", "lean4", "assets", "complex_plane_braking.png")

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Arc

b = 1.0 / (4 * math.pi + 2 * math.sqrt(3))
theta_b = math.asin(b)
cos_tb, sin_tb = math.cos(theta_b), math.sin(theta_b)
D = 4 * math.pi + 2 * math.sqrt(3)

plt.rcParams["font.family"] = "DejaVu Sans"
fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.6), constrained_layout=True)

# ---------------------------------------------------------------- panel 1: the cycle
ax = axes[0]
R1 = 1.0
verts = [(R1 * math.cos(math.pi / 2 + k * 2 * math.pi / 3),
          R1 * math.sin(math.pi / 2 + k * 2 * math.pi / 3)) for k in range(3)]
circ = plt.Circle((0, 0), R1, fill=False, color="#9ab0c4", lw=1.4)
ax.add_patch(circ)
tv = np.array(verts)
ax.plot(np.append(tv[:, 0], tv[0, 0]), np.append(tv[:, 1], tv[0, 1]),
        "--", color="#e07b39", lw=1.2, label="equilateral triad (sides $\\sqrt{3}\\,R$)")
ax.plot(tv[:, 0], tv[:, 1], "o", color="#e07b39", ms=7)
tt = np.linspace(math.pi / 2, math.pi / 2 + 2 * math.pi, 400)
ax.plot(R1 * np.cos(tt), R1 * np.sin(tt), color="#2568a4", lw=2.2,
        label="revolution $2\\pi R$")
for v1, v2 in [(verts[0], verts[1]), (verts[0], verts[2])]:
    ax.annotate("", xy=v2, xytext=v1,
                arrowprops=dict(arrowstyle="-|>", color="#7a1f1f", lw=2.2))
ax.plot([], [], color="#7a1f1f", lw=2.2, label="chords $\\sqrt{3}\\,R$ (collapse, exit)")
ax.annotate("$2\\pi R$", (R1 * math.cos(math.pi / 2 + 1.05), R1 * math.sin(math.pi / 2 + 1.05)),
            (-0.05, 0.12), color="#2568a4", fontsize=10)
ax.annotate("$\\sqrt{3}R$", (0.52, -0.18), color="#7a1f1f", fontsize=10, rotation=-30)
ax.set_title("1. The capture cycle: $P = (4\\pi{+}2\\sqrt{3})\\,R \\approx 16.030\\,R$\n"
             "$b = R/P$ = one radius of path per cycle", fontsize=10)
ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5)
ax.set_aspect("equal"); ax.axis("off")
ax.legend(loc="lower center", fontsize=8, frameon=False)

# ---------------------------------------------------------------- panel 2: the chord triangle
ax = axes[1]
ax.add_patch(plt.Circle((0, 0), R1, fill=False, color="#9ab0c4", lw=1.4))
z1 = np.array(verts[0]); z2 = np.array(verts[1])
ax.plot(*zip(np.array([0, 0]), z1), color="#2568a4", lw=2.4)
ax.plot(*zip(np.array([0, 0]), z2), color="#2568a4", lw=2.4)
ax.plot(*zip(z1, z2), color="#7a1f1f", lw=2.6)
ax.scatter([0, z1[0], z2[0]], [0, z1[1], z2[1]],
           color=["#1a1a1a", "#e07b39", "#e07b39"], s=42, zorder=5)
ax.annotate("$R$", (0.42, 0.50), color="#2568a4", fontsize=11)
ax.annotate("$R$", (-0.50, 0.40), color="#2568a4", fontsize=11)
ax.annotate("$|R(\\omega{-}1)| = \\sqrt{3}\\,R$", (0.05, 0.72),
            color="#7a1f1f", fontsize=10, ha="center")
arc = Arc((0, 0), 0.9, 0.9, angle=0, theta1=math.degrees(math.pi / 2 + 2 * math.pi / 3),
          theta2=90, color="#555555", lw=1.2)
ax.add_patch(arc)
ax.annotate("$2\\pi/3$", (-0.20, 0.34), color="#555555", fontsize=9)
ax.annotate("", xy=z2, xytext=z1,
            arrowprops=dict(arrowstyle="-|>", color="#7a1f1f", lw=2.6))
ax.annotate("$\\omega = e^{2i\\pi/3}$:\nvertex 1 → vertex 2", (-1.15, -1.05),
            color="#1a1a1a", fontsize=9)
ax.set_title("2. The chord is built from the radius alone\n"
             "$|\\omega| = 1$, chord $= R\\,|\\omega - 1| = \\sqrt{3}\\,R$", fontsize=10)
ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5)
ax.set_aspect("equal"); ax.axis("off")

# ---------------------------------------------------------------- panel 3: the braking unit
ax = axes[2]
zoom = axes[2].inset_axes([0.04, 0.42, 0.92, 0.56])
zoom.set_xlim(0.955, 1.008); zoom.set_ylim(-0.027, 0.080)
ax.add_patch(plt.Circle((0, 0), 1.0, fill=False, color="#9ab0c4", lw=1.2))
ax.annotate("", xy=(cos_tb, sin_tb), xytext=(0, 0),
            arrowprops=dict(arrowstyle="-|>", color="#7a1f1f", lw=2.0))
ax.plot([0, 1.0], [0, 0], color="#2568a4", lw=2.0)
ax.plot([1.0], [0.0], "s", color="#555555", ms=5)
ax.set_xlim(-1.45, 1.45); ax.set_ylim(-1.45, 1.45)
ax.set_aspect("equal"); ax.axis("off")

zoom.add_patch(plt.Circle((0, 0), 1.0, fill=False, color="#9ab0c4", lw=1.6))
zoom.annotate("", xy=(cos_tb, sin_tb), xytext=(0.955, 0),
              arrowprops=dict(arrowstyle="-|>", color="#7a1f1f", lw=2.4))
zoom.plot([0.955, cos_tb], [0, 0], color="#2568a4", lw=2.6)
zoom.plot([cos_tb, cos_tb], [0, sin_tb], color="#e07b39", lw=2.6)
zoom.plot([0.955, cos_tb], [0, 0], color="#2568a4", lw=2.6)
zoom.plot([1.0], [0.0], "s", color="#555555", ms=7, zorder=6)
zoom.plot([cos_tb], [sin_tb], "o", color="#7a1f1f", ms=7, zorder=6)
zarc = Arc((0, 0), 0.09, 0.09, theta1=0, theta2=math.degrees(theta_b),
           color="#555555", lw=1.4)
zoom.add_patch(zarc)
zoom.annotate("$\\theta_b = 3.5765^\\circ$", (0.972, 0.006), fontsize=9, color="#555555")
zoom.annotate("brakingUnit ends on the unit circle", (1.006, 0.074), fontsize=8,
              color="#6f8ba3", ha="right")
zoom.annotate("$\\sin\\theta_b = R/P = b$\n(the radius share)",
              (0.9575, 0.044), fontsize=9, color="#e07b39", ha="left",
              arrowprops=dict(arrowstyle="->", color="#e07b39", lw=1.0))
zoom.annotate("$\\cos\\theta_b = \\sqrt{P^2{-}R^2}/P = 0.99805$\n(the radius-free share)",
              (0.9575, -0.016), fontsize=9, color="#2568a4", ha="left",
              arrowprops=dict(arrowstyle="->", color="#2568a4", lw=1.0))
zoom.annotate("$1 = P/P$ (the full path)", (0.9585, 0.028), fontsize=9, color="#2568a4")
zoom.set_xticks([]); zoom.set_yticks([])
zoom.set_facecolor("#fbfbfb")
for s in zoom.spines.values():
    s.set_color("#cccccc")

ax.annotate("$\\mathrm{brakingUnit} = \\cos\\theta_b + i\\sin\\theta_b = (\\sqrt{P^2{-}R^2} + iR)/P$",
            (-1.30, 1.24), color="#7a1f1f", fontsize=9.5, ha="left")
ax.annotate("(magnified: the rectangle above)", (-1.30, -1.28), color="#888888",
            fontsize=8, ha="left")
ax.annotate("decrement per cycle $= (P{-}\\sqrt{P^2{-}R^2})/P \\approx 0.195\\%$\n"
            "braking per revolution $= 1-\\cos^{1/2.5513}\\theta_b \\approx 0.0764\\%$",
            (-1.30, -1.10), color="#1a1a1a", fontsize=8.5, ha="left")
ax.set_title("3. The braking unit carries the radius:\n"
             "$\\mathrm{Im} = R/P = b$, decrement = radius shortfall", fontsize=10)
ax.set_xlim(-1.45, 1.45); ax.set_ylim(-1.45, 1.45)
ax.set_aspect("equal"); ax.axis("off")

fig.suptitle("Braking is generated by the radius: the capture cycle on the complex plane "
             "($b = R/P = 1/(4\\pi{+}2\\sqrt{3}) = 0.0623811941\\ldots$)", fontsize=11)
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# --- determinism probe: hash of the committed asset before regeneration
pre_hash = None
if os.path.exists(OUT):
    pre_hash = hashlib.sha256(open(OUT, "rb").read()).hexdigest()

fig.savefig(OUT, dpi=150)
print(f"saved: {OUT}")

# --- verification block
from PIL import Image
img = Image.open(OUT).convert("RGB")
w, h = img.size
arr = np.asarray(img)
background = arr.reshape(-1, 3)
nonbg = int((np.abs(background.astype(int) - 255).sum(axis=1) > 30).sum())
frac = nonbg / background.shape[0]
print(f"size = {w}x{h}; non-background pixel fraction = {frac:.4f}")
assert (w, h) == (1980, 690), f"unexpected size {w}x{h}"
assert frac > 0.01, "figure looks blank"

post_hash = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
verdict = {"pre_hash": pre_hash, "post_hash": post_hash,
           "byte_identical_to_committed": pre_hash == post_hash,
           "pixel_identical": None}
if pre_hash and pre_hash != post_hash:
    # byte drift (font/library version): require pixel-level identity instead
    import io, subprocess
    old = None
    # recover the committed pixels from git (HEAD version of the asset)
    try:
        blob = subprocess.run(
            ["git", "-C", REPO, "show", f"HEAD:verification/lean4/assets/complex_plane_braking.png"],
            capture_output=True).stdout
        old_img = Image.open(io.BytesIO(blob)).convert("RGB")
        if old_img.size == (w, h):
            diff = np.abs(np.asarray(old_img).astype(int) - arr.astype(int)).sum(axis=2)
            verdict["pixel_identical"] = bool((diff <= 6).all())
    except Exception:
        pass
    if not verdict["pixel_identical"]:
        print("WARNING: asset changed at pixel level vs the committed version")
        sys.exit(1)

print(f"determinism: byte_identical={verdict['byte_identical_to_committed']}, "
      f"pixel_identical={verdict['pixel_identical']}")
print(f"b = {b:.16f}, cos(theta_b) = {cos_tb:.16f}, sin(theta_b) = {sin_tb:.16f}")
print(f"sqrt(D^2-1)/D = {math.sqrt(D*D-1)/D:.16f} (must equal cos(theta_b))")
print(f"(D - sqrt(D^2-1))/D = {(D - math.sqrt(D*D-1))/D:.16f} (must equal 1 - cos(theta_b))")
with open(os.path.join(HERE, "..", "runstate", "artifacts", "figure_check.json"), "w") as f:
    import json
    json.dump({"size": [w, h], "nonbg_fraction": frac, **verdict}, f, indent=1)
print("figure verification OK")
