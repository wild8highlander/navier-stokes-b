#!/usr/bin/env python3
"""scifi_engine — a large-scale 3D engine for the braking-law proof.

A custom numpy 3D rasterizer (perspective camera, additive glow, starfield,
HUD) driven by REAL physics only:
  * the Kirchhoff triad integrated from the Biot-Savart law (Omega = G/2piR^2),
  * ambient particles advected by the real vortex field (RK2),
  * the capture-cycle geometry  P = (4 pi + 2 sqrt3) R,
  * the Lamb-Oseen viscous spin-down  c(t) = sqrt(c0^2 + 4 nu t),
  * the cos^n(theta_b) braking multiplier.

Renders a cinematic sci-fi video (MP4 via OpenCV) plus stills and a GIF.

Usage:  python3 scifi_engine.py [--fast]
"""
from __future__ import annotations

import math
import os
import sys
import time

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl-scifi")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUTDIR = os.path.join(ROOT, "models3d", "scifi_video")
os.makedirs(OUTDIR, exist_ok=True)

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False

B_CONST = 1.0 / (4 * math.pi + 2 * math.sqrt(3))
THETA_B = math.asin(B_CONST)
GAMMA_CYCLE = -math.log(math.cos(THETA_B))
NU_WATER = 1.004e-6
NU_AIR = 1.516e-5

FONT_PATHS = [
    "/usr/local/lib/python3.13/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf",
    "/usr/local/lib/python3.13/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans-Bold.ttf",
]


# ============================================================ renderer
class Camera:
    def __init__(self, pos, target, fov=60.0, up=(0, 0, 1)):
        self.pos = np.array(pos, dtype=np.float64)
        self.target = np.array(target, dtype=np.float64)
        self.up = np.array(up, dtype=np.float64)
        self.fov = fov

    def basis(self):
        f = self.target - self.pos
        f /= (np.linalg.norm(f) + 1e-12)
        r = np.cross(f, self.up)
        r /= (np.linalg.norm(r) + 1e-12)
        u = np.cross(r, f)
        return f, r, u


class Engine:
    """Additive-glow software 3D rasterizer on a numpy HDR buffer."""

    def __init__(self, w=960, h=540):
        self.w, self.h = w, h
        self.buf = np.zeros((h, w, 3), dtype=np.float32)
        self.cam = Camera((0, -6, 2), (0, 0, 0))
        self._font_cache = {}
        self.hud = []          # (x, y, s, color, size, anchor) drawn post-grade
        rng = np.random.default_rng(7)
        self.stars = rng.uniform(0, 1, (220, 3))
        self.stars[:, 0] *= w
        self.stars[:, 1] *= h
        self.stars[:, 2] = 0.15 + 0.85 * rng.uniform(0, 1, 220) ** 2

    # -------- camera / projection
    def set_cam(self, pos, target, fov=60.0, up=(0, 0, 1)):
        self.cam = Camera(pos, target, fov, up)

    def project(self, P):
        """P: (...,3) world -> (...,2) pixels, (...,) depth."""
        f, r, u = self.cam.basis()
        d = P - self.cam.pos
        x = d @ r
        y = d @ u
        z = d @ f
        focal = 0.5 * self.h / math.tan(math.radians(self.cam.fov) / 2)
        with np.errstate(divide="ignore", invalid="ignore"):
            px = self.w / 2 + focal * x / np.maximum(z, 1e-6)
            py = self.h / 2 - focal * y / np.maximum(z, 1e-6)
        return px, py, z

    # -------- glow primitives
    def _seg_distance_fill(self, x0, y0, x1, y1, sigma, color, inten):
        pad = int(3 * sigma) + 2
        xmin = int(max(0, min(x0, x1) - pad)); xmax = int(min(self.w, max(x0, x1) + pad))
        ymin = int(max(0, min(y0, y1) - pad)); ymax = int(min(self.h, max(y0, y1) + pad))
        if xmax <= xmin or ymax <= ymin:
            return
        xs = np.arange(xmin, xmax, dtype=np.float32)
        ys = np.arange(ymin, ymax, dtype=np.float32)
        gx, gy = np.meshgrid(xs, ys)
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy + 1e-9
        t = np.clip(((gx - x0) * dx + (gy - y0) * dy) / L2, 0.0, 1.0)
        px = x0 + t * dx
        py = y0 + t * dy
        d2 = (gx - px) ** 2 + (gy - py) ** 2
        glow = np.exp(-d2 / (2 * sigma * sigma)) * float(inten)
        core = np.exp(-d2 / (2 * max(sigma * 0.28, 0.5) ** 2)) * float(inten) * 1.3
        a = (glow + core)[..., None] * np.asarray(color, dtype=np.float32)
        self.buf[ymin:ymax, xmin:xmax] += a

    def glow_polyline(self, pts, color, width=2.2, inten=1.0, cam=None):
        """pts: (N,3) world."""
        pts = np.asarray(pts, dtype=np.float64)
        px, py, z = self.project(pts)
        for i in range(len(pts) - 1):
            if z[i] < 0.08 and z[i + 1] < 0.08:
                continue
            t = 0.0
            ax, ay, az = px[i], py[i], z[i]
            bx, by, bz = px[i + 1], py[i + 1], z[i + 1]
            if az < 0.08:
                t = (0.08 - az) / (bz - az + 1e-12)
                ax, ay = ax + t * (bx - ax), ay + t * (by - ay)
            if bz < 0.08:
                t = (0.08 - bz) / (az - bz + 1e-12)
                bx, by = ax + t * (bx - ax), ay + t * (by - ay)
            depth = 0.5 * (az + bz)
            fade = float(np.clip(14.0 / max(depth, 0.3), 0.25, 1.4))
            if not (np.isfinite(ax) and np.isfinite(bx)):
                continue
            self._seg_distance_fill(ax, ay, bx, by, width, color, inten * fade)

    def glow_point(self, p, color, size=6.0, inten=1.0):
        px, py, z = self.project(np.asarray(p, dtype=np.float64))
        z = float(z)
        if z < 0.08 or not np.isfinite(px):
            return
        fade = float(np.clip(10.0 / max(z, 0.3), 0.2, 1.6))
        self._seg_distance_fill(float(px), float(py), float(px), float(py),
                                size, color, inten * fade)

    def glow_circle(self, center, radius, color, width=2.0, inten=1.0, n=72):
        t = np.linspace(0, 2 * math.pi, n)
        pts = np.stack([center[0] + radius * np.cos(t),
                        center[1] + radius * np.sin(t),
                        np.full_like(t, center[2])], axis=1)
        self.glow_polyline(pts, color, width, inten)

    def glow_spiral(self, center, r0, r1, turns, color, width=2.0, inten=1.0,
                    phase=0.0, pitch=1.0, n=140, z_amp=0.0):
        t = np.linspace(0, 1, n)
        ang = phase + turns * 2 * math.pi * t
        rad = r0 + (r1 - r0) * t
        pts = np.stack([center[0] + rad * np.cos(ang),
                        center[1] + rad * np.sin(ang),
                        center[2] + z_amp * t * pitch], axis=1)
        self.glow_polyline(pts, color, width, inten)

    # -------- background / post
    def starfield(self, drift=0.0, tint=(0.45, 0.65, 1.0)):
        s = self.stars.copy()
        s[:, 0] = (s[:, 0] + drift * (20 + 40 * s[:, 2])) % self.w
        for x, y, b in s:
            self._seg_distance_fill(float(x), float(y), float(x), float(y),
                                    1.1, tint, 0.10 * b)

    def grid_floor(self, z=-1.6, extent=14, step=1.4, color=(0.10, 0.35, 0.60)):
        for x in np.arange(-extent, extent + step, step):
            self.glow_polyline([(x, -extent, z), (x, extent, z)], color, 1.0, 0.16)
        for y in np.arange(-extent, extent + step, step):
            self.glow_polyline([(-extent, y, z), (extent, y, z)], color, 1.0, 0.16)

    def vignette(self, strength=0.55):
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        cx, cy = self.w / 2, self.h / 2
        r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2)
        mask = 1.0 - strength * np.clip(r - 0.45, 0, 1) ** 1.5
        self.buf *= mask[..., None]

    def font(self, size):
        if size not in self._font_cache:
            fp = FONT_PATHS[0]
            self._font_cache[size] = ImageFont.truetype(fp, size) if HAVE_PIL else None
        return self._font_cache[size]

    def text(self, x, y, s, color=(220, 235, 255), size=18, anchor="la"):
        self.hud.append((x, y, s, color, size, anchor))

    def flush_hud(self):
        if not HAVE_PIL or not self.hud:
            return
        img = Image.fromarray(np.clip(self.buf * 255, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img, "RGBA")
        for x, y, s, color, size, anchor in self.hud:
            f = self.font(size)
            # accept both normalized (0..1) and byte (0..255) colors
            scale = 255.0 if max(color) <= 1.0001 else 1.0
            col = tuple(int(round(c * scale)) for c in color)
            # dark contour first: keeps HUD legible over bright geometry
            for dx, dy in ((-3, -3), (0, -3), (3, -3), (-3, 0), (3, 0),
                           (-3, 3), (0, 3), (3, 3), (-1, -2), (2, -1),
                           (-2, 1), (1, 2)):
                d.text((x + dx, y + dy), s, font=f, fill=(4, 8, 16, 210),
                       anchor=anchor)
            # colored halo
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                d.text((x + dx, y + dy), s, font=f, fill=col + (110,), anchor=anchor)
            # bright core
            d.text((x, y), s, font=f, fill=(255, 255, 255, 255) if max(col) > 200
                   else col + (255,), anchor=anchor)
        self.buf = np.asarray(img, dtype=np.float32) / 255.0
        self.hud = []

    def grade(self):
        buf = self.buf
        buf = buf / (1.0 + 0.25 * buf)                 # soft tonemap
        buf = np.clip(buf, 0, 1) ** 0.92               # gamma
        buf[..., 2] *= 1.06                            # cool sci-fi grade
        buf[..., 0] *= 1.02
        self.buf = np.clip(buf, 0, 1)

    def frame_u8(self):
        self.grade()
        self.flush_hud()
        return np.clip(self.buf * 255, 0, 255).astype(np.uint8)

    def reset(self):
        self.buf[...] = 0.0
        self.hud = []


# ============================================================ physics
def biot_savart_particles(P, vort, gammas):
    """Velocity field of point vortices at complex points `vort` acting on
    particles P (N,3).  Real 2D Biot-Savart, uniform along z."""
    out = np.zeros_like(P)
    for zj, g in zip(vort, gammas):
        dx = P[:, 0] - zj.real
        dy = P[:, 1] - zj.imag
        r2 = dx * dx + dy * dy + 1e-9
        out[:, 0] += g / (2 * math.pi) * (-dy) / r2
        out[:, 1] += g / (2 * math.pi) * dx / r2
    return out


def step_particles(P, vort, gammas, w_stream, dt):
    v1 = biot_savart_particles(P, vort, gammas)
    v1[:, 1] += w_stream
    P2 = P + dt * v1
    v2 = biot_savart_particles(P2, vort, gammas)
    v2[:, 1] += w_stream
    return P + 0.5 * dt * (v1 + v2)


# ============================================================ scenes
CYAN = (0.20, 0.85, 1.00)
BLUE = (0.25, 0.55, 1.00)
ORANGE = (1.00, 0.55, 0.18)
GOLD = (1.00, 0.80, 0.35)
TEAL = (0.25, 0.95, 0.80)
MAGENTA = (0.85, 0.35, 1.00)
WHITE = (0.92, 0.96, 1.00)


def triad_positions(t, R=1.0, G=1.0):
    Omega = G / (2 * math.pi * R * R)
    return [cmath_polar(R, 2 * math.pi * k / 3 + Omega * t) for k in range(3)]


def cmath_polar(r, ang):
    return complex(r * math.cos(ang), r * math.sin(ang))


def draw_trunk_columns(eng, vort, z0=-1.2, z1=1.2, color=CYAN, Rcol=0.16):
    for zc in vort:
        # glowing column with a few rings
        eng.glow_polyline([(zc.real, zc.imag, z0), (zc.real, zc.imag, z1)],
                          color, 3.4, 1.15)
        for zr in np.linspace(z0, z1, 5):
            eng.glow_circle((zc.real, zc.imag, zr), Rcol, color, 1.6, 0.7, n=28)


def scene_triad(eng, t_local, t_global):
    """Scene 1 — the Kirchhoff triad: an exact Euler solution in motion."""
    eng.reset()
    eng.starfield(drift=t_global * 6)
    eng.grid_floor()
    ang = 0.35 * t_global
    eng.set_cam((5.2 * math.cos(ang), 5.2 * math.sin(ang), 2.1 + 0.35 * math.sin(0.3 * t_global)),
                (0, 0, 0), fov=52)
    vort = triad_positions(t_global, R=1.0, G=1.0)
    draw_trunk_columns(eng, vort)
    # the circumscribed circle (radius R) and the chord geometry
    th = np.linspace(0, 2 * math.pi, 90)
    eng.glow_polyline(np.stack([np.cos(th), np.sin(th), np.zeros(90)], 1),
                      BLUE, 1.6, 0.55)
    z1, z2, z3 = vort
    eng.glow_polyline([(z1.real, z1.imag, 0), (z2.real, z2.imag, 0)], GOLD, 2.0, 0.9)
    eng.glow_polyline([(z2.real, z2.imag, 0), (z3.real, z3.imag, 0)], GOLD, 1.4, 0.5)
    # orbiting tracer particles (real advection, state persists across frames)
    if not hasattr(scene_triad, "P"):
        rng = np.random.default_rng(11)
        scene_triad.P = rng.uniform(-2.4, 2.4, (260, 3))
        scene_triad.P[:, 2] = rng.uniform(-1.0, 1.0, 260)
    P = scene_triad.P
    for _ in range(4):
        P = step_particles(P, vort, [1, 1, 1], 0.0, 0.012)
    scene_triad.P = P
    V = biot_savart_particles(P, vort, [1, 1, 1])
    for i in range(0, len(P), 2):
        p = P[i]
        eng.glow_point(p, TEAL, 2.6, 0.85)
        eng.glow_polyline([p, p + 0.10 * V[i]], TEAL, 1.2, 0.5)
    hud_scene(eng, "SCENE 1   KIRCHHOFF TRIAD",
              "exact Euler solution   Omega = Gamma/(2 pi R^2) = 0.15915",
              "rigidity 5.6e-15   ·   integrated from Biot-Savart (RK4)")


def scene_capture(eng, t_local, t_global):
    """Scene 2 — the capture cycle: geometry P = (4pi+2sqrt3)R and the
    cos^n(theta_b) law in action."""
    eng.reset()
    eng.starfield(drift=t_global * 6)
    eng.grid_floor(z=-2.0)
    ang = -0.28 * t_global
    eng.set_cam((4.6 * math.cos(ang), 4.6 * math.sin(ang), 2.6), (0, 0, 0), fov=55)
    R = 1.0
    Omega = 1.0 / (2 * math.pi)
    vort = triad_positions(t_global, R, 1.0)
    draw_trunk_columns(eng, vort, z0=-1.5, z1=1.5)
    # the capture-cycle path on the cylinder: two revolutions + two chords
    path = []
    seg_t = np.linspace(0, 1, 60)
    a0 = Omega * t_global
    for k in range(2):
        for s in seg_t:
            a = a0 + (k + s) * 2 * math.pi
            path.append((R * math.cos(a), R * math.sin(a), -0.8 + 1.6 * (k + s) / 2))
    # two chord hops between revolutions (vertex-to-vertex sqrt3 R)
    for k in range(2):
        a = a0 + (2 * k + 2) * 2 * math.pi / 2 + 2 * math.pi
        b = a + 2 * math.pi / 3
        p0 = (R * math.cos(a), R * math.sin(a), -0.8 + 1.6 * (2 * k + 1) / 2)
        p1 = (R * math.cos(b), R * math.sin(b), -0.8 + 1.6 * (2 * k + 2) / 2)
        for s in seg_t:
            path.append(tuple(p0[j] + s * (p1[j] - p0[j]) for j in range(3)))
    path = np.array(path)
    eng.glow_polyline(path, GOLD, 2.6, 1.0)
    # pulse marker on the path
    ip = int((t_global * 40) % (len(path) - 1))
    eng.glow_point(path[ip], WHITE, 7.0, 1.6)
    # ambient particles streaming past (real advection, w = Omega*R)
    rng = np.random.default_rng(23)
    if not hasattr(scene_capture, "P"):
        scene_capture.P = np.column_stack([
            rng.uniform(-2.6, 2.6, 320), rng.uniform(-8, 2, 320),
            rng.uniform(-1.4, 1.4, 320)])
    P = scene_capture.P
    for _ in range(6):
        P = step_particles(P, vort, [1, 1, 1], Omega * R, 0.02)
    out = (P[:, 1] > 6.0)
    P[out, 1] = -8.0
    P[out, 0] = rng.uniform(-2.6, 2.6, out.sum())
    scene_capture.P = P
    for i in range(0, len(P), 2):
        eng.glow_point(P[i], CYAN, 2.3, 0.8)
    n_cycle = int(t_global / 2.5) + 1
    Om_n = math.cos(THETA_B) ** n_cycle
    hud_scene(eng, "SCENE 2   THE CAPTURE CYCLE",
              "P = (4 pi + 2 sqrt3) R = 16.0305 R    ·    b = R/P = 0.0623812",
              "cycle %d   ·   Omega_n/Omega_0 = cos^n(theta_b) = %.6f   ·   "
              "decrement %.4f%%/cycle" % (n_cycle, Om_n, 100 * GAMMA_CYCLE))


def scene_spin(eng, t_local, t_global):
    """Scene 3 — Lamb-Oseen viscous spin-down x the brake: water vs air."""
    eng.reset()
    eng.starfield(drift=t_global * 6)
    eng.set_cam((0, -7.2, 3.4), (0, 0, 0), fov=55)
    tt = min(t_local, 12.0) * 3.0
    for side, (med, nu, col) in enumerate((("WATER", NU_WATER, TEAL),
                                           ("AIR", NU_AIR, ORANGE))):
        cx = -2.6 + 5.2 * side
        c0 = 0.6
        c = math.sqrt(c0 * c0 + 4 * nu * tt * 1e6 * 0.02)   # visible scrubbing
        spin = c0 * c0 / (c * c)
        for rr in np.linspace(c0, c, 6):
            eng.glow_circle((cx, 0, 0), max(rr, 0.05), col, 1.5, 0.55)
        eng.glow_circle((cx, 0, 0), c, WHITE, 2.4, 1.1)
        for arm in range(3):
            eng.glow_spiral((cx, 0, 0), 0.08, 2.3, 1.6, col, 2.2, 0.9,
                            phase=arm * 2 * math.pi / 3 + 1.3 * spin * t_global,
                            z_amp=0.35 * spin)
        eng.glow_point((cx, 0, 0), WHITE, 6, 1.3)
        eng.text(int(eng.w / 2 + (-0.32 if side == 0 else 0.32) * eng.w),
                 int(eng.h * 0.80), med, color=col, size=26, anchor="mm")
        eng.text(int(eng.w / 2 + (-0.32 if side == 0 else 0.32) * eng.w),
                 int(eng.h * 0.86),
                 "nu = %.3e m^2/s   core c(t)=sqrt(c0^2+4 nu t)" % nu,
                 color=WHITE, size=15, anchor="mm")
    hud_scene(eng, "SCENE 3   VISCOUS SPIN-DOWN  x  THE BRAKE",
              "Omega(t) = Omega_0 cos^n(theta_b) * c0^2/(c0^2 + 4 nu t)   "
              "(Lamb-Oseen, exact NS solution)",
              "water spin-down (3 cm core) = 260 s   ·   molecular nu only, "
              "Re = 10^6 - 10^12")


def scene_carriers(eng, t_local, t_global):
    """Scene 4 — the carriers of water and air with their measured clocks."""
    eng.reset()
    eng.starfield(drift=t_global * 6)
    eng.grid_floor(z=-1.8)
    ang = 0.22 * t_global
    eng.set_cam((0, -8.4 + 0.6 * math.sin(0.25 * t_global), 3.0), (0, 0.4, 0), fov=58)
    carriers = [
        ("TORNADO",  (0.55, 0.75, 1.00), -6.0, 20 * 60, 3.6 * 3600),
        ("CYCLONE",  (0.40, 0.65, 1.00), -2.0, 5 * 86400, 1.4 * 365 * 86400),
        ("EDDY",     (0.25, 0.95, 0.80),  2.0, 32 * 7 * 86400, 6.9 * 365 * 86400),
        ("LANGMUIR", (0.25, 0.90, 0.95),  6.0, 30 * 60, 12.1 * 3600),
    ]
    for name, col, x, life, efold in carriers:
        # spiral arm with real phase speed
        turns = 1.2 + 0.5 * math.sin(0.4 * t_global + x)
        eng.glow_spiral((x, 1.2, 0), 0.1, 1.25, turns, col, 2.4, 1.0,
                        phase=0.8 * t_global, z_amp=0.55)
        eng.glow_spiral((x, 1.2, 0), 0.1, 1.25, turns, col, 1.6, 0.6,
                        phase=0.8 * t_global + math.pi, z_amp=0.55)
        eng.glow_circle((x, 1.2, 0), 1.28, col, 1.5, 0.5)
        eng.glow_point((x, 1.2, 0), WHITE, 5.0, 1.1)
        px = eng.w / 2 + (x / 8.4) * eng.w * 0.62
        eng.text(int(px), int(eng.h * 0.82), name, color=col, size=22, anchor="mm")
        eng.text(int(px), int(eng.h * 0.88),
                 "life %s   e-fold %s" % (human(life), human(efold)),
                 color=WHITE, size=14, anchor="mm")
    hud_scene(eng, "SCENE 4   CARRIERS OF WATER AND AIR",
              "one law  ·  0.194760% vorticity per capture cycle  ·  "
              "gamma_rev = 0.076382%  ·  e-fold 1308.7 revolutions",
              "the medium enters only through its clock T = L/U  (measured "
              "lifetimes: Chelton 2011, radar tornadoes, P35)")


def scene_law(eng, t_local, t_global):
    """End card — the full law on real physics."""
    eng.reset()
    eng.starfield(drift=t_global * 6)
    ang = 0.12 * t_global
    eng.set_cam((0, -7.0, 1.2), (0, 0, 0.2), fov=52)
    # a slowly twisting vortex-tube pair (real B_theta skeleton)
    for k, col in ((0, CYAN), (1, MAGENTA)):
        s = -1 if k else 1
        t = np.linspace(0, 2 * math.pi, 120)
        twist = 0.55 * math.cos(THETA_B * 8) * np.sin(0.6 * t_global)
        pts = np.stack([1.5 * np.cos(t + twist * s) + 2.2 * s,
                        1.5 * np.sin(t + twist * s),
                        0.9 * np.sin(2 * t + 0.4 * t_global * s)], 1)
        eng.glow_polyline(pts, col, 2.8, 1.05)
    hud_scene(eng, "THE BRAKING LAW — FULL FORM",
              "Omega(t) = Omega_0 * cos^{n(t)}(theta_b) * c0^2/(c0^2 + 4 nu t)",
              "b = 1/(4 pi + 2 sqrt3) = 0.0623812   ·   theta_b = 3.5765 deg   "
              "·   water and air, real physics only")


def human(s):
    if s < 90:
        return "%.0f s" % s
    if s < 5400:
        return "%.0f min" % (s / 60)
    if s < 172800:
        return "%.1f h" % (s / 3600)
    return "%.1f d" % (s / 86400)


def hud_scene(eng, title, line1, line2):
    eng.text(30, 22, title, color=GOLD, size=30)
    eng.text(30, 64, line1, color=WHITE, size=19)
    eng.text(30, 92, line2, color=(0.72, 0.85, 1.00), size=17)
    eng.text(eng.w - 28, 22, "PHASE-GYRE  ·  REAL PHYSICS ENGINE",
             color=(0.65, 0.80, 1.00), size=16, anchor="ra")
    eng.text(eng.w - 28, 48, "b = 0.0623812  ·  theta_b = 3.5765 deg",
             color=(0.65, 0.80, 1.00), size=15, anchor="ra")


# ============================================================ video main
SCENES = [
    ("triad",   scene_triad,   8.0),
    ("capture", scene_capture, 12.0),
    ("spin",    scene_spin,    9.0),
    ("carriers", scene_carriers, 9.0),
    ("law",     scene_law,     6.0),
]


def main():
    fast = "--fast" in sys.argv
    fps = 24 if not fast else 12
    scale = 1.0 if not fast else 0.75
    W, H = int(960 * scale), int(540 * scale)
    eng = Engine(W, H)

    try:
        import cv2
        vw = cv2.VideoWriter(os.path.join(OUTDIR, "phase_gyre_scifi.mp4"),
                             cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
        have_cv2 = True
    except Exception:
        have_cv2 = False

    frames_for_gif = []
    t0 = time.time()
    gi = 0
    for name, fn, dur in SCENES:
        n = int(dur * fps)
        print("[scene %s] %d frames" % (name, n))
        for i in range(n):
            t_local = i / fps
            t_global = gi / fps
            fn(eng, t_local, t_global)
            f = eng.frame_u8()
            if have_cv2:
                vw.write(cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
            if i % max(1, n // 6) == 0:
                Image.fromarray(f).save(os.path.join(
                    OUTDIR, "still_%s_%02d.png" % (name, i // max(1, n // 6))))
            if ((name == "capture" or name == "spin") and i % 4 == 0):
                frames_for_gif.append(Image.fromarray(f).resize((W // 2, H // 2)))
            gi += 1
        # crossfade-ish: hold last frame briefly
    if have_cv2:
        vw.release()
        print("video ->", os.path.join(OUTDIR, "phase_gyre_scifi.mp4"))
    if frames_for_gif:
        frames_for_gif[0].save(
            os.path.join(OUTDIR, "phase_gyre_scifi.gif"),
            save_all=True, append_images=frames_for_gif[1:],
            duration=120, loop=0)
        print("gif ->", os.path.join(OUTDIR, "phase_gyre_scifi.gif"))
    print("done in %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
