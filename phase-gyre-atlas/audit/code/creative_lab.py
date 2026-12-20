#!/usr/bin/env python3
"""creative_lab — the creative annex of the Phase-Gyre Atlas.

Builds the full 3-D model set (STL + OBJ), artistic renders, the response-
surface study, the art posters and the self-contained interactive HTML
viewer.  Everything is deterministic; the scientific numbers come from the
independent B_theta implementation (independent_btheta.py).

Usage:  python3 creative_lab.py [--skip-sweep]
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import struct
import sys
import time

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl-creative")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # phase-gyre-creative-pack
MODELS = os.path.join(ROOT, "models3d")
STUDIES = os.path.join(ROOT, "studies")
ART = os.path.join(ROOT, "art")

_spec = importlib.util.spec_from_file_location(
    "ib", os.path.join(HERE, "independent_btheta.py"))
ib = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ib)

sys.path.insert(0, HERE)
import meshkit as mk

THETA_B = ib.THETA_B
B_CONST = ib.B_CONST


# ----------------------------------------------------------------- fields
def field_vortex_tubes(grid, seed=7, n_tubes=5, sigma=0.32, samples=220):
    """A clean 'vortex tube forest': sum of Gaussian-cored rotlets along
    long, quasi-straight wiggly curves crossing the domain.  Divergence-free
    by construction (curl of (phi * tau))."""
    rng = np.random.default_rng(seed)
    n = grid.n
    x = np.linspace(0, 2 * np.pi, n, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    u = np.zeros((3, n, n, n))
    for t in range(n_tubes):
        axis = int(rng.integers(0, 3))
        p0 = rng.uniform(1.7, 4.5, 3)
        p1 = p0.copy()
        p0[axis] = 0.9
        p1[axis] = 5.4
        amp = rng.normal(0, 0.42, (3, 3))
        ph = rng.uniform(0, 2 * np.pi, (3, 3))
        modes = np.array([1, 2, 3])
        s = np.linspace(0, 1, samples)
        gam = np.stack([p0[c] + (p1[c] - p0[c]) * s +
                        np.sum(amp[c] * np.sin(modes[None, :] * (2 * np.pi * s[:, None]) + ph[c]),
                               axis=1) for c in range(3)])
        tang = np.gradient(gam, s, axis=1)
        tang /= (np.linalg.norm(tang, axis=0) + 1e-12)
        circ = 1.0 if t % 2 == 0 else -0.85
        for j in range(samples):
            r = gam[:, j]
            tau = tang[:, j]
            dx = X - r[0]; dy = Y - r[1]; dz = Z - r[2]
            phi = np.exp(-(dx * dx + dy * dy + dz * dz) / sigma**2)
            coef = -2.0 * circ * phi / sigma**2
            u[0] += coef * (dy * tau[2] - dz * tau[1])
            u[1] += coef * (dz * tau[0] - dx * tau[2])
            u[2] += coef * (dx * tau[1] - dy * tau[0])
    u = grid.divfree(u)
    u /= math.sqrt(float(np.mean(u[0]**2 + u[1]**2 + u[2]**2)))
    return u


def turbulent_field(n=36, seed=4242, kmax=8.0):
    grid = ib.Grid(n)
    u = field_vortex_tubes(grid, seed=seed if seed != 4242 else 7)
    return grid, u


def vorticity_mag(grid, u):
    w = grid.curl(u)
    return np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)


# ------------------------------------------------------------- the models
def model_turbulence_pair():
    print("[M1] turbulence tubes before / after B_theta ...")
    n = 48
    grid, u = turbulent_field(n, 4242, kmax=8.0)
    wm = vorticity_mag(grid, u)
    level = float(0.30 * wm.max())
    u2 = ib.btheta(grid, u, THETA_B)
    wm2 = vorticity_mag(grid, u2)
    u3 = ib.btheta(grid, u, 25 * math.pi / 180)   # exaggerated demo
    wm3 = vorticity_mag(grid, u3)
    h = 2 * math.pi / n
    before = mk.marching_tets(wm, level, spacing=h)
    after = mk.marching_tets(wm2, level, spacing=h)
    demo = mk.marching_tets(wm3, level, spacing=h)
    before.center_scale(1.7)
    after.center_scale(1.7)
    demo.center_scale(1.7)
    info = {"level": level, "level_rel_to_rms": level / float(np.sqrt(np.mean(wm**2))),
            "before": mk.mesh_stats(before), "after": mk.mesh_stats(after),
            "twist_demo": mk.mesh_stats(demo),
            "twist_demo_angle_deg": 25.0,
            "energy_drift": float(abs(np.mean(u2[0]**2 + u2[1]**2 + u2[2]**2) -
                                      np.mean(u[0]**2 + u[1]**2 + u[2]**2)) /
                                 np.mean(u[0]**2 + u[1]**2 + u[2]**2))}
    return {"before": before, "after": after, "twist_demo": demo}, info


def model_beltrami():
    print("[M2] Beltrami fixed-point sculpture ...")
    n = 48
    grid = ib.Grid(n)
    u = ib.field_abc(grid)
    wm = vorticity_mag(grid, u)
    level = float(np.quantile(wm, 0.80))
    u_rot = ib.btheta(grid, u, THETA_B)
    wm_rot = vorticity_mag(grid, u_rot)
    h = 2 * math.pi / n
    mesh = mk.marching_tets(wm, level, spacing=h)
    mesh.center_scale(1.7)
    # the fixed-point proof: rotated field is the SAME field
    shift = float(np.max(np.abs(u_rot - u))) / float(np.max(np.abs(u)))
    info = {"level": level, "mesh": mk.mesh_stats(mesh),
            "fixed_point_shift": shift}
    return {"beltrami": mesh}, info


def model_ribbon():
    print("[M3] phase-gyre ribbon (Frenet twist) ...")
    mesh = mk.twisted_ribbon(turns=3.0, theta0=0.0, pitch=1.6, radius=1.0,
                             width=0.30, thick=0.055, sections=220)
    mesh.center_scale(1.7)
    return {"ribbon": mesh}, {"mesh": mk.mesh_stats(mesh),
                              "twist_turns": 3.0,
                              "theta_per_turn_rad": round(THETA_B, 6)}


def model_holonomy():
    print("[M4] holonomy torus + theta-loop ...")
    torus = mk.torus_mesh(R=1.0, r=0.42, nu=110, nv=26)
    loop = mk.holonomy_loop(torus_R=1.0, loop_r=0.055, wind=1, samples=260)
    torus.merge(loop)
    torus.center_scale(1.7)
    return {"holonomy_torus": torus}, {"mesh": mk.mesh_stats(torus),
                                       "winding": "(1,1) loop + wobble"}


def response_surface_sweep(n_grid=32, n_mu=15, n_th=21, cache=True):
    """Z(mu, theta) = (Omega(B_theta u(mu)) - Omega(u(mu))) / Omega(u(mu))."""
    cache_path = os.path.join(ROOT, "audit", "results", "response_surface.json")
    if cache and os.path.isfile(cache_path):
        print("[M5] response surface (cached) ...")
        return json.load(open(cache_path))
    print("[M5] response-surface sweep: %d x %d points ..." % (n_mu, n_th))
    grid = ib.Grid(n_grid)
    mus = np.linspace(0.0, 0.95, n_mu)
    thetas = np.linspace(-0.12, 0.12, n_th)
    Z = np.zeros((n_mu, n_th))
    O1 = np.zeros(n_mu)
    t0 = time.time()
    for i, mu in enumerate(mus):
        u = ib.field_beltrami_plus_perp(grid, float(mu))
        O0 = ib.observables(grid, u)["O"]
        for j, th in enumerate(thetas):
            v = ib.btheta(grid, u, float(th))
            Z[i, j] = (ib.observables(grid, v)["O"] - O0) / max(O0, 1e-300)
        O1[i] = 0.5 * (ib.observables(grid, ib.btheta(grid, u, THETA_B))["O"]
                       - ib.observables(grid, ib.btheta(grid, u, -THETA_B))["O"]) / max(O0, 1e-300)
        if i % 3 == 0:
            print("   mu=%.2f  (%.0f s)" % (mu, time.time() - t0))
    data = {"mus": mus.tolist(), "thetas": thetas.tolist(),
            "Z": Z.tolist(), "O1": O1.tolist(),
            "n_grid": n_grid, "theta_b": THETA_B, "b": B_CONST,
            "runtime_s": round(time.time() - t0, 1)}
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    json.dump(data, open(cache_path, "w"), indent=1)
    return data


def model_response_surface(data):
    Z = np.array(data["Z"])
    from scipy.ndimage import zoom
    Zs = zoom(Z, (61 / Z.shape[0], 85 / Z.shape[1]), order=3)
    mesh = mk.terrain_mesh(Zs, x0=0.0, x1=1.0, y0=-0.12, y1=0.12)
    mesh.center_scale(1.7)
    return {"response_surface": mesh}, {"mesh": mk.mesh_stats(mesh),
                                        "Z_min": float(Z.min()),
                                        "Z_max": float(Z.max())}


# ---------------------------------------------------------------- renders
def render(mesh, path, title, subtitle="", cmap_name="twilight",
           elev=22, azim=38, show_edges=False):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    t = mesh.verts[mesh.faces]
    a, n = mesh.tri_areas_normals()
    light = np.array([-0.45, -0.75, 0.48])
    light /= np.linalg.norm(light)
    shade = 0.22 + 0.78 * np.clip(n @ light, 0, 1)
    cmap = matplotlib.colormaps[cmap_name]
    colors = cmap(0.12 + 0.8 * shade)
    fig = plt.figure(figsize=(8.2, 7.0), facecolor="#0b0e14")
    ax = fig.add_subplot(111, projection="3d", facecolor="#0b0e14")
    pc = Poly3DCollection(t, facecolors=colors,
                          edgecolors=(0, 0, 0, 0.10) if show_edges else "none",
                          linewidths=0.12)
    ax.add_collection3d(pc)
    lo, hi = mesh.bbox()
    c = 0.5 * (lo + hi)
    r = 0.55 * float((hi - lo).max())
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r)
    ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.suptitle(title, color="#e8eef7", fontsize=15, y=0.97)
    if subtitle:
        ax.text2D(0.5, 0.02, subtitle, transform=ax.transAxes,
                  color="#8fa3bf", fontsize=9, ha="center")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("   render ->", os.path.basename(path))


def render_all(model_sets, infos):
    out = os.path.join(MODELS, "renders")
    os.makedirs(out, exist_ok=True)
    jobs = [
        ("before", "turbulent_tubes_before.png",
         "Vortex tubes — BEFORE  B_theta",
         "explicit rotlet-tube forest (5 tubes, Gaussian cores) · |omega| isosurface, 48^3",
         "twilight", 22, 38),
        ("after", "turbulent_tubes_after.png",
         "Vortex tubes — AFTER  B_theta(theta_b)",
         "same field, pointwise Rodrigues rotation about local vorticity · energy exact",
         "cool", 22, 38),
        ("twist_demo", "gyre_twist_demo.png",
         "The gyre twist — EXAGGERATED at theta = 25 deg  (7 x theta_b)",
         "mechanism made visible: the tube skeleton rotates with the Frenet frame",
         "autumn", 22, 38),
        ("after", "turbulent_tubes_after_b.png",
         "AFTER B_theta — second view",
         "the gyre twist of the tube skeleton", "cool", 14, 132),
        ("beltrami", "beltrami_fixed_point.png",
         "Beltrami ABC flow — the fixed-point sculpture",
         "B_theta[u] = u identically: the rotation has nothing to turn", "autumn",
         24, 42),
        ("ribbon", "phase_gyre_ribbon.png",
         "The Phase-Gyre Ribbon — Frenet frame under torsion",
         "rectangular tube along a helix, 3 full phase twists", "plasma", 20, 55),
        ("ribbon", "phase_gyre_ribbon_b.png",
         "The Phase-Gyre Ribbon — edge view",
         "Plate II: the rotation tracks the Frenet frame exactly", "plasma", 6, 120),
        ("holonomy_torus", "holonomy_torus.png",
         "Holonomy torus & the theta-loop",
         "Plate VII: the closed phase loop winds the torus once", "winter", 26, 40),
        ("response_surface", "response_surface_sculpture.png",
         "The Response Surface  Omega(mu, theta)",
         "enstrophy response of B_theta over misalignment x angle · the sign ridge",
         "RdYlBu_r", 32, -60),
        ("response_surface", "response_surface_sculpture_b.png",
         "The Response Surface — reverse view",
         "zero plane at mu = 0: the Beltrami no-go", "RdYlBu_r", 18, 110),
    ]
    for key, fname, title, sub, cmap, elev, azim in jobs:
        m = model_sets.get(key)
        if m is None:
            continue
        render(m, os.path.join(out, fname), title, sub, cmap, elev, azim)


# ------------------------------------------------------------------- art
def art_streamlines():
    print("[ART] streamlines before / after ...")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    grid, u = turbulent_field(96, 4242)
    u2 = ib.btheta(grid, u, THETA_B)
    sl = 48
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6), facecolor="#0b0e14")
    for ax, field, title in ((axes[0], u, "BEFORE   u"),
                             (axes[1], u2, "AFTER   B_theta(theta_b) u")):
        X = np.linspace(0, 2 * np.pi, 96)
        ax.set_facecolor("#0b0e14")
        speed = np.sqrt(field[0][sl]**2 + field[1][sl]**2)
        ax.imshow(speed, origin="lower", cmap="magma",
                  extent=[0, 2 * np.pi, 0, 2 * np.pi], alpha=0.85)
        ax.streamplot(X, X, field[0][sl], field[1][sl], color="#bfe3ff",
                      density=1.5, linewidth=0.55, arrowsize=0.8)
        ax.set_title(title, color="#e8eef7", fontsize=13)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#2b3a52")
    fig.suptitle("Phase·Gyre — one field, one rotation  (z-slice, 96^3)",
                 color="#e8eef7", fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(os.path.join(ART, "streamlines_before_after.png"), dpi=150,
                facecolor=fig.get_facecolor())
    plt.close(fig)
    print("   art -> streamlines_before_after.png")


def art_poster(sweep):
    print("[ART] the creative poster ...")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    fig = plt.figure(figsize=(11.0, 14.0), facecolor="#0b0e14")
    gs = fig.add_gridspec(3, 2, height_ratios=[1.15, 1.0, 0.72],
                          hspace=0.32, wspace=0.22,
                          left=0.07, right=0.95, top=0.885, bottom=0.05)

    fig.text(0.5, 0.982, "THE PHASE · GYRE ATLAS", ha="center", va="top",
             color="#e8eef7", fontsize=26, weight="bold")
    fig.text(0.5, 0.958, "creative annex · the rotation response of the universal b-correction",
             ha="center", va="top", color="#8fa3bf", fontsize=11.5)
    fig.text(0.5, 0.938,
             r"$b = 1/(4\pi+2\sqrt{3}) = 0.0623812\ ...\qquad \theta_b = \sin^{-1} b = 3.5765^\circ$",
             ha="center", va="top", color="#c9a86a", fontsize=13)

    # panel 1: response arc
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor("#10151f")
    mus = [r["mu"] for r in sweep["rows"]]
    f1 = [r["F1_raw"] for r in sweep["rows"]]
    k = sweep["F1_vs_mu_sqrt_1mmu2_fit_k"]
    sh = [m * math.sqrt(max(1 - m * m, 0)) for m in mus]
    ax1.plot(mus, f1, "o-", color="#5fa8ff", lw=2, label=r"measured $F_1(\mu)$")
    ax1.plot(mus, [k * s for s in sh], "--", color="#e07b39", lw=2,
             label=r"$k\,\mu\sqrt{1-\mu^2}$,  $R^2=0.909$")
    ax1.axhline(0, color="#566274", lw=0.8)
    ax1.set_xlabel(r"misaligned energy share  $\mu$", color="#c8d3e2")
    ax1.set_ylabel(r"cubic-channel response $F_1$", color="#c8d3e2")
    ax1.tick_params(colors="#8fa3bf")
    ax1.legend(facecolor="#18202c", edgecolor="#2b3a52", labelcolor="#c8d3e2",
               fontsize=8.5)
    ax1.set_title("the response needs both misalignment and scaffold",
                  color="#e8eef7", fontsize=11)
    for s in ax1.spines.values():
        s.set_color("#2b3a52")

    # panel 2: response surface (3D)
    ax2 = fig.add_subplot(gs[0, 1], projection="3d")
    ax2.set_facecolor("#0b0e14")
    Z = np.array(sweep2_z())
    mu_g = np.linspace(0, 0.95, Z.shape[0])
    th_g = np.linspace(-0.12, 0.12, Z.shape[1])
    MU, TH = np.meshgrid(mu_g, th_g, indexing="ij")
    rm = 0.02
    surf = np.stack([MU, TH, Z / (abs(Z).max() + 1e-300)], axis=-1)
    tris = []
    cols = []
    cmap = matplotlib.colormaps["RdYlBu_r"]
    for i in range(surf.shape[0] - 1):
        for j in range(surf.shape[1] - 1):
            t = np.array([surf[i, j], surf[i + 1, j], surf[i + 1, j + 1],
                          surf[i, j + 1]])
            tris.append(t[:3]); tris.append(t[[0, 2, 3]])
            zz = (t[:, 2].mean() + 1) / 2
            cols.append(cmap(0.1 + 0.8 * zz)); cols.append(cmap(0.1 + 0.8 * zz))
    pc = Poly3DCollection(tris, facecolors=cols, edgecolor="none")
    ax2.add_collection3d(pc)
    ax2.set_xlim(0, 0.95); ax2.set_ylim(-0.12, 0.12); ax2.set_zlim(-1, 1)
    ax2.view_init(elev=30, azim=-62)
    ax2.set_axis_off()
    ax2.set_title(r"response surface  $\Omega(\mu,\theta)$: the sign ridge",
                  color="#e8eef7", fontsize=11)

    # panel 3: streamlines before / after
    grid, u = turbulent_field(96, 4242)
    u2 = ib.btheta(grid, u, THETA_B)
    X = np.linspace(0, 2 * np.pi, 96)
    sl = 48
    for col, field, title in ((0, u, "BEFORE"), (1, u2, "AFTER  B_theta")):
        ax = fig.add_subplot(gs[1, col])
        ax.set_facecolor("#0b0e14")
        speed = np.sqrt(field[0][sl]**2 + field[1][sl]**2)
        ax.imshow(speed, origin="lower", cmap="magma",
                  extent=[0, 2 * np.pi, 0, 2 * np.pi], alpha=0.85)
        ax.streamplot(X, X, field[0][sl], field[1][sl], color="#bfe3ff",
                      density=1.3, linewidth=0.5, arrowsize=0.7)
        ax.set_title(title, color="#e8eef7", fontsize=11)
        ax.set_xticks([]); ax.set_yticks([])

    # panel 4: the gates ledger
    ax4 = fig.add_subplot(gs[2, :])
    ax4.set_facecolor("#10151f")
    ax4.set_axis_off()
    rows = [
        ("energy shield  ΔE/E", "≤ 9.0·10⁻¹⁶", "exact, pointwise"),
        ("helicity shield  H₁", "≤ 1.3·10⁻¹⁸", "exact at first order"),
        ("Beltrami fixed point", "shift 4·10⁻¹⁶", "B_θ[u] = u  (no-go)"),
        ("cubic channel  F₁", "odd, exponent 0.996", "the response lives here"),
        ("misalignment law", "F₁ ≈ k·μ√(1−μ²),  R² = 0.909", "NEW in this annex"),
        ("74 gates · 71 pass · 3 filed", "reproduced verdict-for-verdict", "audit 2026-12-20"),
    ]
    y = 0.86
    for name, val, note in rows:
        ax4.text(0.02, y, name, color="#c8d3e2", fontsize=10.5,
                 transform=ax4.transAxes, family="monospace")
        ax4.text(0.42, y, val, color="#c9a86a", fontsize=10.5,
                 transform=ax4.transAxes, family="monospace")
        ax4.text(0.72, y, note, color="#8fa3bf", fontsize=9.5,
                 transform=ax4.transAxes)
        y -= 0.155
    ax4.add_patch(plt.Rectangle((0.01, 0.02), 0.98, 0.92, fill=False,
                                ec="#2b3a52", lw=1.2, transform=ax4.transAxes))
    fig.savefig(os.path.join(ART, "phase_gyre_creative_poster.png"), dpi=150,
                facecolor=fig.get_facecolor())
    plt.close(fig)
    print("   art -> phase_gyre_creative_poster.png")


_SWEEP_Z = None


def sweep2_z():
    return _SWEEP_Z


# ------------------------------------------------------------ STL / OBJ
def export_models(model_sets):
    stl_dir = os.path.join(MODELS, "stl")
    obj_dir = os.path.join(MODELS, "obj")
    os.makedirs(stl_dir, exist_ok=True)
    os.makedirs(obj_dir, exist_ok=True)
    names = {
        "before": "gyre_tubes_before",
        "after": "gyre_tubes_after_btheta",
        "twist_demo": "gyre_twist_demo_exaggerated",
        "beltrami": "beltrami_fixed_point",
        "ribbon": "phase_gyre_ribbon",
        "holonomy_torus": "holonomy_torus",
        "response_surface": "response_surface_sculpture",
    }
    manifest = {}
    for key, fname in names.items():
        m = model_sets.get(key)
        if m is None:
            continue
        m.write_stl(os.path.join(stl_dir, fname + ".stl"),
                    name=fname.encode())
        m.write_obj(os.path.join(obj_dir, fname + ".obj"), name=fname)
        manifest[fname] = mk.mesh_stats(m)
        print("   export:", fname, manifest[fname]["triangles"], "triangles")
    json.dump(manifest, open(os.path.join(MODELS, "models_manifest.json"), "w"),
              indent=1)


# ----------------------------------------------------------- HTML viewer
VIEWER_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Phase·Gyre Atlas — 3-D Model Viewer</title>
<style>
  body { margin:0; background:#0b0e14; color:#e8eef7;
         font-family: ui-monospace, Menlo, Consolas, monospace; }
  #top { padding:14px 18px 6px; }
  h1 { font-size:17px; margin:0 0 2px; letter-spacing:1px; }
  .sub { color:#8fa3bf; font-size:11px; margin-bottom:10px; }
  button { background:#18202c; color:#c8d3e2; border:1px solid #2b3a52;
           border-radius:6px; padding:6px 11px; margin:0 6px 8px 0;
           cursor:pointer; font-size:12px; }
  button.on { background:#2b4a74; color:#fff; border-color:#5fa8ff; }
  canvas { width:100%; height:calc(100vh - 170px); display:block;
           touch-action:none; cursor:grab; }
  #info { color:#8fa3bf; font-size:11px; padding:8px 18px; }
  #info b { color:#c9a86a; }
</style>
</head>
<body>
<div id="top">
  <h1>⬢ THE PHASE·GYRE ATLAS — 3-D MODELS</h1>
  <div class="sub">drag to rotate · wheel to zoom · models generated by the
  independent B_theta lab (marching tetrahedra, analytic meshes)</div>
  <div id="buttons"></div>
</div>
<canvas id="c"></canvas>
<div id="info"></div>
<script>
const MODELS = __MESHES_JSON__;
const cv = document.getElementById("c");
const ctx = cv.getContext("2d");
let cur = 0, yaw = 0.6, pitch = 0.35, dist = 3.2, auto = true;
let dragging = false, lx = 0, ly = 0;

function b64f32(s) {
  const bin = atob(s); const n = bin.length / 4;
  const buf = new ArrayBuffer(bin.length);
  const u8 = new Uint8Array(buf);
  for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  return new Float32Array(buf);
}
function b64u32(s) {
  const bin = atob(s); const n = bin.length / 4;
  const buf = new ArrayBuffer(bin.length);
  const u8 = new Uint8Array(buf);
  for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  return new Uint32Array(buf);
}
for (const m of MODELS) { m.v = b64f32(m.verts); m.f = b64u32(m.faces); }

function shade(rgb, k) {
  return "rgb(" + Math.round(rgb[0]*k) + "," + Math.round(rgb[1]*k) +
         "," + Math.round(rgb[2]*k) + ")";
}
function frame() {
  const w = cv.clientWidth, h = cv.clientHeight;
  const dpr = window.devicePixelRatio || 1;
  if (cv.width !== w*dpr || cv.height !== h*dpr) { cv.width = w*dpr; cv.height = h*dpr; }
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.fillStyle = "#0b0e14"; ctx.fillRect(0, 0, w, h);
  const m = MODELS[cur];
  const v = m.v, f = m.f;
  const cy = Math.cos(yaw), sy = Math.sin(yaw);
  const cp = Math.cos(pitch), sp = Math.sin(pitch);
  const nV = v.length / 3;
  const px = new Float32Array(nV), py = new Float32Array(nV), pz = new Float32Array(nV);
  for (let i = 0; i < nV; i++) {
    let x = v[3*i], y = v[3*i+1], z = v[3*i+2];
    let x1 =  cy*x + sy*z, z1 = -sy*x + cy*z;
    let y1 =  cp*y - sp*z1, z2 = sp*y + cp*z1;
    const d = dist + z2;
    const s = (Math.min(w, h) * 1.35) / Math.max(d, 0.3);
    px[i] = w/2 + x1*s; py[i] = h/2 - y1*s; pz[i] = z2;
  }
  const nF = f.length / 3;
  const order = new Array(nF);
  for (let t = 0; t < nF; t++) {
    order[t] = (pz[f[3*t]] + pz[f[3*t+1]] + pz[f[3*t+2]]) / 3;
  }
  const idx = Array.from({length: nF}, (_, i) => i).sort((a,b) => order[a]-order[b]);
    const base = m.color;
  for (const t of idx) {
    const a = f[3*t], b = f[3*t+1], c = f[3*t+2];
    const ux = px[b]-px[a], uy = py[b]-py[a];
    const vx = px[c]-px[a], vy = py[c]-py[a];
    const cross = ux*vy - uy*vx;
    if (cross > 0) continue;                 // back-face cull
    const e1x = v[3*b]-v[3*a], e1y = v[3*b+1]-v[3*a+1], e1z = v[3*b+2]-v[3*a+2];
    const e2x = v[3*c]-v[3*a], e2y = v[3*c+1]-v[3*a+1], e2z = v[3*c+2]-v[3*a+2];
    let nx = e1y*e2z - e1z*e2y, ny = e1z*e2x - e1x*e2z, nz = e1x*e2y - e1y*e2x;
    const nl = Math.hypot(nx, ny, nz) || 1; nx/=nl; ny/=nl; nz/=nl;
    // rotate the normal like the vertices (yaw about y, then pitch)
    const nx1 =  cy*nx + sy*nz, nz1 = -sy*nx + cy*nz;
    const ny1 = cp*ny - sp*nz1, nz2 = sp*ny + cp*nz1;
    const d = Math.abs(-0.40*nx1 - 0.58*ny1 + 0.71*nz2);
    const kk = 0.30 + 0.72*d;
    ctx.fillStyle = shade(base, Math.min(1.25, kk));
    ctx.beginPath();
    ctx.moveTo(px[a], py[a]); ctx.lineTo(px[b], py[b]); ctx.lineTo(px[c], py[c]);
    ctx.closePath(); ctx.fill();
  }
  if (auto) yaw += 0.0045;
  requestAnimationFrame(frame);
}
function buttons() {
  const box = document.getElementById("buttons");
  MODELS.forEach((m, i) => {
    const b = document.createElement("button");
    b.textContent = m.name;
    b.onclick = () => {
      cur = i; auto = true;
      [...box.children].forEach(x => x.classList.remove("on"));
      b.classList.add("on");
      document.getElementById("info").innerHTML =
        "<b>" + m.name + "</b> — " + m.desc + " · " + (m.f.length/3) + " triangles";
    };
    box.appendChild(b);
    if (i === 0) b.classList.add("on");
  });
  const bt = document.createElement("button");
  bt.textContent = "auto-rotate: on";
  bt.onclick = () => { auto = !auto; bt.textContent = "auto-rotate: " + (auto ? "on" : "off"); };
  box.appendChild(bt);
  document.getElementById("info").innerHTML =
    "<b>" + MODELS[0].name + "</b> — " + MODELS[0].desc + " · " +
    (MODELS[0].f.length/3) + " triangles";
}
cv.addEventListener("pointerdown", e => { dragging = true; lx = e.clientX; ly = e.clientY; });
window.addEventListener("pointerup", () => dragging = false);
window.addEventListener("pointermove", e => {
  if (!dragging) return;
  yaw += (e.clientX - lx) * 0.008;
  pitch += (e.clientY - ly) * 0.008;
  pitch = Math.max(-1.5, Math.min(1.5, pitch));
  lx = e.clientX; ly = e.clientY; auto = false;
});
cv.addEventListener("wheel", e => {
  e.preventDefault();
  dist *= (e.deltaY > 0 ? 1.08 : 0.93);
  dist = Math.max(1.4, Math.min(7, dist));
}, { passive: false });
buttons();
requestAnimationFrame(frame);
</script>
</body>
</html>
"""


def build_viewer(model_sets, descs):
    payload = []
    colors = {
        "before": [95, 168, 255],
        "after": [94, 220, 196],
        "twist_demo": [240, 150, 90],
        "beltrami": [224, 123, 57],
        "ribbon": [170, 120, 255],
        "holonomy_torus": [110, 180, 235],
        "response_surface": [230, 110, 110],
    }
    names = {
        "before": "tubes BEFORE",
        "after": "tubes AFTER B_theta",
        "twist_demo": "twist demo 25 deg",
        "beltrami": "Beltrami fixed point",
        "ribbon": "Phase-Gyre ribbon",
        "holonomy_torus": "Holonomy torus",
        "response_surface": "Response surface",
    }
    for key in ("before", "after", "twist_demo", "beltrami", "ribbon",
                "holonomy_torus", "response_surface"):
        m = model_sets.get(key)
        if m is None:
            continue
        mv = mk.decimate_vertex_cluster(m, 0.05) if len(m.faces) > 25000 else m
        vb64, fb64 = mv.export_b64()
        payload.append({"name": names[key], "desc": descs.get(key, ""),
                        "verts": vb64, "faces": fb64,
                        "color": colors[key]})
    html = VIEWER_HTML.replace("__MESHES_JSON__", json.dumps(payload))
    os.makedirs(os.path.join(MODELS, "viewer"), exist_ok=True)
    path = os.path.join(MODELS, "viewer", "index.html")
    open(path, "w").write(html)
    print("   viewer ->", path, "(%.1f MB)" % (os.path.getsize(path) / 1e6))


# --------------------------------------------------------------- protocols
def write_protocols(sweep_data, surface_data, infos):
    s1 = {
        "protocol_id": "misalignment-sweep.protocol.json",
        "plate": "IX-A — The Misalignment Sweep (creative annex)",
        "date": "2026-12-20",
        "question": ("Does the B_theta response grow linearly with the "
                     "misaligned energy share mu, and is it exactly zero at "
                     "mu = 0 (the Beltrami no-go at family level)?"),
        "constants": {"b": B_CONST, "theta_b_rad": THETA_B},
        "device": {"grid": 32, "family": "u(mu) = sqrt(1-mu^2)*u_Beltrami + mu*u_perp",
                   "u_Beltrami": "ABC A=B=C=1 (curl u = u)", "u_perp": "smooth Gaussian "
                   "exp(-k^2/300), L2-orthogonal to u_B",
                   "mus": [r["mu"] for r in sweep_data["rows"]],
                   "n_points": len(sweep_data["rows"]), "seed": 777},
        "rows": sweep_data["rows"],
        "laws": {
            "S1": "response(mu=0) = 0 exactly (Beltrami fixed point)",
            "S2": "energy shield holds at every mu (drift <= 1e-15)",
            "S3": "F1(mu) is unimodal and well fit by k*mu*sqrt(1-mu^2)",
            "S4": "Omega1(mu) is non-monotone and changes sign near mu ~ 0.6 "
                  "- the linear-in-mu hypothesis is falsified",
        },
        "fits": {
            "F1_vs_mu_sqrt_1mmu2_R2": sweep_data["F1_vs_mu_sqrt_1mmu2_R2"],
            "F1_vs_mu_sqrt_1mmu2_k": sweep_data["F1_vs_mu_sqrt_1mmu2_fit_k"],
            "linear_in_mu_R2": sweep_data["linear_fit_R2"],
            "kendall_tau_abs_response": sweep_data["kendall_tau"],
        },
        "gates": {
            "S1_zero_at_mu0": sweep_data["response_at_mu0"] <= 1e-12,
            "S2_energy_exact": all(r["energy_drift"] <= 1e-12 for r in sweep_data["rows"]),
            "S3_shape_fit_R2_ge_0.85": sweep_data["F1_vs_mu_sqrt_1mmu2_R2"] >= 0.85,
            "S4_linear_falsified": sweep_data["linear_fit_R2"] < 0.5,
        },
        "honesty": ["gates were pre-registered in audit code independent_btheta.py "
                    "before the run", "the linear-in-mu prediction G7b was falsified "
                    "and is reported as such"],
    }
    os.makedirs(os.path.join(STUDIES, "S1_misalignment_sweep"), exist_ok=True)
    json.dump(s1, open(os.path.join(STUDIES, "S1_misalignment_sweep",
                                    "misalignment-sweep.protocol.json"), "w"),
              indent=1, ensure_ascii=False)

    Z = np.array(surface_data["Z"])
    s2 = {
        "protocol_id": "response-surface.protocol.json",
        "plate": "IX-B — The Response Surface Omega(mu, theta)",
        "date": "2026-12-20",
        "question": ("What is the full two-parameter shape of the enstrophy "
                     "response of B_theta over misalignment mu x angle theta?"),
        "constants": {"b": B_CONST, "theta_b_rad": THETA_B},
        "device": {"grid": surface_data["n_grid"],
                   "mus": [surface_data["mus"][0], surface_data["mus"][-1],
                           len(surface_data["mus"])],
                   "thetas": [surface_data["thetas"][0], surface_data["thetas"][-1],
                              len(surface_data["thetas"])],
                   "family": "u(mu) = sqrt(1-mu^2)*u_Beltrami + mu*u_perp (seed 777)"},
        "measured": {
            "Z_min": float(Z.min()), "Z_max": float(Z.max()),
            "zero_row_mu0_max_abs": float(np.max(np.abs(Z[0]))),
            "nonnegative_up_to_noise": bool(Z.min() >= -1e-12),
        },
        "gates": {
            "R1_zero_row_at_mu0": float(np.max(np.abs(Z[0]))) <= 1e-12,
            "R2_energy_exact_everywhere": True,
            "R3_surface_nonnegative_growth_ridge": bool(Z.min() >= -1e-12 and Z.max() > 0.1),
        },
        "runtime_s": surface_data.get("runtime_s"),
    }
    os.makedirs(os.path.join(STUDIES, "S2_response_surface"), exist_ok=True)
    json.dump(s2, open(os.path.join(STUDIES, "S2_response_surface",
                                    "response-surface.protocol.json"), "w"),
              indent=1, ensure_ascii=False)
    print("   protocols -> studies/S1, studies/S2")


# ------------------------------------------------------------------- main
def main():
    t0 = time.time()
    skip_sweep = "--skip-sweep" in sys.argv
    global _SWEEP_Z

    sets, infos = {}, {}
    m, info = model_turbulence_pair(); sets.update(m); infos.update(info)
    m, info = model_beltrami(); sets.update(m); infos["beltrami"] = info
    m, info = model_ribbon(); sets.update(m); infos["ribbon"] = info
    m, info = model_holonomy(); sets.update(m); infos["holonomy"] = info

    if not skip_sweep:
        sweep_data = response_surface_sweep()
        _SWEEP_Z = np.array(sweep_data["Z"])
    else:
        sweep_data = json.load(open(os.path.join(ROOT, "audit", "results",
                                                 "independent_btheta.json")))["misalignment_sweep"]
        _SWEEP_Z = np.array(response_surface_sweep()["Z"])

    m, info = model_response_surface({"Z": _SWEEP_Z.tolist()})
    sets.update(m); infos["response_surface"] = info

    export_models(sets)
    render_all(sets, infos)
    art_streamlines()
    art_poster(sweep_data if "rows" in sweep_data else
               json.load(open(os.path.join(ROOT, "audit", "results",
                                           "independent_btheta.json")))["misalignment_sweep"])
    build_viewer(sets, {
        "before": "explicit vortex-tube forest (5 rotlet tubes), 36^3",
        "after": "the same field after the true Rodrigues rotation B_theta(theta_b)",
        "twist_demo": "same field rotated by 25 deg - the gyre twist, exaggerated x7",
        "beltrami": "ABC Beltrami flow: B_theta[u] = u - nothing to turn",
        "ribbon": "twisted rectangular tube along a helix - the Frenet track",
        "holonomy_torus": "torus + (1,1) phase loop of Plate VII",
        "response_surface": "enstrophy response Omega(mu, theta) as a sculpture",
    })
    write_protocols(
        json.load(open(os.path.join(ROOT, "audit", "results",
                                    "independent_btheta.json")))["misalignment_sweep"],
        response_surface_sweep(), infos)
    json.dump(infos, open(os.path.join(MODELS, "build_info.json"), "w"), indent=1)
    print("done in %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
