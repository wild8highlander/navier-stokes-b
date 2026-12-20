#!/usr/bin/env python3
"""meshkit — tiny mesh toolkit for the Phase-Gyre creative pack.

Mesh class, marching-tetrahedra isosurfaces, analytic builders (twisted
ribbon, torus + holonomy loop, response-surface terrain), STL/OBJ export,
orientation fixing.  Pure NumPy; no external mesh libraries.
"""
from __future__ import annotations

import json
import struct
import math

import numpy as np

# --------------------------------------------------------------- Mesh
class Mesh:
    def __init__(self, verts, faces):
        self.verts = np.asarray(verts, dtype=np.float64).reshape(-1, 3)
        self.faces = np.asarray(faces, dtype=np.int64).reshape(-1, 3)

    def __len__(self):
        return len(self.faces)

    def tri_areas_normals(self):
        t = self.verts[self.faces]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        a = 0.5 * np.linalg.norm(n, axis=1)
        ok = a > 0
        nn = np.zeros_like(n)
        nn[ok] = n[ok] / (2 * a[ok])[:, None]
        return a, nn

    def signed_volume(self):
        t = self.verts[self.faces]
        return float(np.sum(np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2]))) / 6.0)

    def bbox(self):
        return self.verts.min(axis=0), self.verts.max(axis=0)

    def center_scale(self, target=1.6):
        lo, hi = self.bbox()
        c = 0.5 * (lo + hi)
        self.verts -= c
        s = float((hi - lo).max())
        if s > 0:
            self.verts *= target / s
        return self

    def merge(self, other):
        off = len(self.verts)
        self.verts = np.vstack([self.verts, other.verts])
        self.faces = np.vstack([self.faces, other.faces + off])
        return self

    def flip_all(self):
        self.faces = self.faces[:, [0, 2, 1]]
        return self

    # ----------------------------------------------------------- writers
    def write_stl(self, path, name=b"phase-gyre"):
        a, n = self.tri_areas_normals()
        with open(path, "wb") as f:
            f.write(name.ljust(80, b"\0")[:80])
            f.write(struct.pack("<I", len(self.faces)))
            for k in range(len(self.faces)):
                v = self.verts[self.faces[k]]
                f.write(struct.pack("<3f", *n[k]))
                for p in v:
                    f.write(struct.pack("<3f", *p))
                f.write(struct.pack("<H", 0))

    def write_obj(self, path, name="mesh"):
        a, n = self.tri_areas_normals()
        with open(path, "w") as f:
            f.write(f"# {name}\n")
            for p in self.verts:
                f.write("v %.6f %.6f %.6f\n" % tuple(p))
            for nk in n:
                f.write("vn %.4f %.4f %.4f\n" % tuple(nk))
            for i, face in enumerate(self.faces, 1):
                f.write("f %d//%d %d//%d %d//%d\n" % (
                    face[0] + 1, i, face[1] + 1, i, face[2] + 1, i))

    def export_b64(self):
        """(base64 verts float32, base64 faces uint32) for the HTML viewer."""
        import base64
        v = np.ascontiguousarray(self.verts, dtype=np.float32)
        fc = np.ascontiguousarray(self.faces, dtype=np.uint32)
        return (base64.b64encode(v.tobytes()).decode(),
                base64.b64encode(fc.tobytes()).decode())


# --------------------------------------------------- trilinear sampler
def make_sampler(field, origin=0.0, spacing=1.0):
    """f(x,y,z) via trilinear interpolation; coords in physical units."""
    n = field.shape[0]
    inv = 1.0 / spacing

    def f(pts):
        q = (np.atleast_2d(pts) - origin) * inv
        q = np.clip(q, 0.0, n - 1.000001)
        i0 = np.floor(q).astype(int)
        d = q - i0
        i1 = np.minimum(i0 + 1, n - 1)
        x0, y0, z0 = i0[:, 0], i0[:, 1], i0[:, 2]
        x1, y1, z1 = i1[:, 0], i1[:, 1], i1[:, 2]
        dx, dy, dz = d[:, 0], d[:, 1], d[:, 2]
        c000 = field[x0, y0, z0]; c100 = field[x1, y0, z0]
        c010 = field[x0, y1, z0]; c110 = field[x1, y1, z0]
        c001 = field[x0, y0, z1]; c101 = field[x1, y0, z1]
        c011 = field[x0, y1, z1]; c111 = field[x1, y1, z1]
        c00 = c000 * (1 - dx) + c100 * dx
        c10 = c010 * (1 - dx) + c110 * dx
        c01 = c001 * (1 - dx) + c101 * dx
        c11 = c011 * (1 - dx) + c111 * dx
        c0 = c00 * (1 - dy) + c10 * dy
        c1 = c01 * (1 - dy) + c11 * dy
        return c0 * (1 - dz) + c1 * dz
    return f


# ------------------------------------------------- marching tetrahedra
_TETS = (
    ((0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1)),
    ((0, 0, 0), (1, 1, 0), (0, 1, 0), (1, 1, 1)),
    ((0, 0, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)),
    ((0, 0, 0), (0, 1, 1), (0, 0, 1), (1, 1, 1)),
    ((0, 0, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1)),
    ((0, 0, 0), (1, 0, 1), (1, 0, 0), (1, 1, 1)),
)


def marching_tets(field, level, origin=(0.0, 0.0, 0.0), spacing=1.0):
    """Isosurface f = level (solid = f > level). Returns Mesh with faces
    oriented so normals point toward LOWER f (outward from the solid)."""
    n = field.shape[0]
    origin = np.asarray(origin, dtype=np.float64)
    verts = []
    faces = []

    def corner(i, j, k):
        return origin + spacing * np.array((i, j, k), dtype=np.float64)

    def interp(p0, p1, f0, f1):
        t = (level - f0) / (f1 - f0)
        return p0 + t * (p1 - p0)

    for i in range(n - 1):
        for j in range(n - 1):
            for k in range(n - 1):
                fcell = (field[i, j, k], field[i + 1, j, k], field[i, j + 1, k],
                         field[i, j, k + 1], field[i + 1, j + 1, k], field[i + 1, j, k + 1],
                         field[i, j + 1, k + 1], field[i + 1, j + 1, k + 1])
                fmin, fmax = min(fcell), max(fcell)
                if fmax < level or fmin > level:
                    continue
                for tet in _TETS:
                    idx = [(i + a, j + b, k + c) for a, b, c in tet]
                    fv = [field[t] for t in idx]
                    pv = [corner(*t) for t in idx]
                    mask = [f > level for f in fv]
                    n_in = sum(mask)
                    if n_in == 0 or n_in == 4:
                        continue
                    # collect intersection points per edge
                    epts = {}
                    for ea in range(4):
                        for eb in range(ea + 1, 4):
                            if mask[ea] != mask[eb]:
                                epts[(ea, eb)] = interp(pv[ea], pv[eb], fv[ea], fv[eb])
                    pts = list(epts.values())
                    if len(pts) == 3:
                        tri = [pts]
                    elif len(pts) == 4:
                        # order the 4 coplanar points around their centroid
                        P = np.array(pts)
                        ctr = P.mean(axis=0)
                        u = P[1] - P[0]
                        nrm = np.cross(P[2] - P[0], P[3] - P[0])
                        if np.linalg.norm(nrm) < 1e-14:
                            continue
                        nrm /= np.linalg.norm(nrm)
                        v = np.cross(nrm, u)
                        ang = [math.atan2(float(np.dot(p - ctr, v)),
                                          float(np.dot(p - ctr, u))) for p in pts]
                        order = np.argsort(ang)
                        q = [pts[o] for o in order]
                        tri = [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
                    else:
                        continue
                    for t in tri:
                        base = len(verts)
                        verts.extend(t)
                        faces.append((base, base + 1, base + 2))
    mesh = Mesh(np.array(verts) if verts else np.zeros((0, 3)),
                np.array(faces) if faces else np.zeros((0, 3), dtype=int))
    if len(mesh.faces):
        fix_orientation_by_field(mesh, field, level, origin, spacing)
    return mesh


def fix_orientation_by_field(mesh, field, level, origin, spacing, eps_rel=1e-3):
    sampler = make_sampler(field, origin=origin, spacing=spacing)
    t = mesh.verts[mesh.faces]
    cent = t.mean(axis=1)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    ln = np.linalg.norm(n, axis=1)
    ok = ln > 0
    n[ok] /= ln[ok][:, None]
    bbox = mesh.bbox()
    eps = eps_rel * float((bbox[1] - bbox[0]).max())
    fp = sampler(cent + eps * n)
    fm = sampler(cent - eps * n)
    flip = ok & (fp > fm)          # normal points toward higher f -> invert
    faces = mesh.faces.copy()
    faces[flip] = faces[flip][:, [0, 2, 1]]
    mesh.faces = faces


# ------------------------------------------------ analytic mesh builders
def twisted_ribbon(turns=3.0, theta0=0.0, pitch=1.6, radius=1.0, width=0.30,
                   thick=0.055, sections=220):
    """A rectangular-section tube along a helix, twisted `turns` full turns —
    the Frenet-frame ribbon of Plate II carrying the phase twist theta."""
    s = np.linspace(0.0, 1.0, sections)
    ang = 2 * np.pi * 2.2 * s
    gamma = np.stack([radius * np.cos(ang), radius * np.sin(ang), pitch * (s - 0.5)], axis=1)
    # frames by finite differences
    d = np.gradient(gamma, axis=0)
    T = d / np.linalg.norm(d, axis=1)[:, None]
    dd = np.gradient(T, axis=0)
    N = dd - (np.sum(dd * T, axis=1)[:, None]) * T
    N /= np.maximum(np.linalg.norm(N, axis=1)[:, None], 1e-12)
    B = np.cross(T, N)
    phi = theta0 + 2 * np.pi * turns * s
    V = np.cos(phi)[:, None] * N + np.sin(phi)[:, None] * B     # width dir
    U = -np.sin(phi)[:, None] * N + np.cos(phi)[:, None] * B    # thickness dir
    corners = [gamma + width * V + thick * U,
               gamma + width * V - thick * U,
               gamma - width * V + thick * U,
               gamma - width * V - thick * U]
    verts = np.concatenate(corners, axis=0)   # 4*sections
    faces = []
    idx = lambda w, t_: w * sections + t_     # w in 0..3
    # side strips between corner strips (0-1, 1-3, 3-2, 2-0)
    strips = [(0, 1), (1, 3), (3, 2), (2, 0)]
    for a, b in strips:
        for t_ in range(sections - 1):
            v0, v1 = idx(a, t_), idx(a, t_ + 1)
            v2, v3 = idx(b, t_), idx(b, t_ + 1)
            faces.append((v0, v1, v3))
            faces.append((v0, v3, v2))
    # end caps
    faces.append((idx(0, 0), idx(2, 0), idx(3, 0)))
    faces.append((idx(0, 0), idx(3, 0), idx(1, 0)))
    e = sections - 1
    faces.append((idx(0, e), idx(1, e), idx(3, e)))
    faces.append((idx(0, e), idx(3, e), idx(2, e)))
    mesh = Mesh(verts, faces)
    if mesh.signed_volume() < 0:
        mesh.flip_all()
    return mesh


def torus_mesh(R=1.0, r=0.42, nu=110, nv=26):
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    v = np.linspace(0, 2 * np.pi, nv, endpoint=False)
    UU, VV = np.meshgrid(u, v, indexing="ij")
    X = (R + r * np.cos(VV)) * np.cos(UU)
    Y = (R + r * np.cos(VV)) * np.sin(UU)
    Z = r * np.sin(VV)
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=1)
    faces = []
    for i in range(nu):
        for j in range(nv):
            a = i * nv + j
            b = i * nv + (j + 1) % nv
            c = ((i + 1) % nu) * nv + j
            d = ((i + 1) % nu) * nv + (j + 1) % nv
            faces.append((a, c, d))
            faces.append((a, d, b))
    mesh = Mesh(verts, faces)
    if mesh.signed_volume() < 0:
        mesh.flip_all()
    return mesh


def tube_along_curve(points, frame_u, frame_v, radius=0.06, nv=12):
    """Closed or open tube around `points` with per-section frame (u, v)."""
    m = len(points)
    verts = []
    for t_ in range(m):
        for j in range(nv):
            a = 2 * np.pi * j / nv
            p = points[t_] + radius * (np.cos(a) * frame_u[t_] + np.sin(a) * frame_v[t_])
            verts.append(p)
    verts = np.array(verts)
    faces = []
    last = m - 1
    for t_ in range(last):
        for j in range(nv):
            a = t_ * nv + j
            b = t_ * nv + (j + 1) % nv
            c = (t_ + 1) * nv + j
            d = (t_ + 1) * nv + (j + 1) % nv
            faces.append((a, c, d))
            faces.append((a, d, b))
    # caps for open tubes
    center0 = points[0]
    center1 = points[-1]
    i0 = len(verts); verts = np.vstack([verts, center0[None, :]])
    i1 = len(verts); verts = np.vstack([verts, center1[None, :]])
    for j in range(nv):
        faces.append((i0, (j + 1) % nv, j))
        base = last * nv
        faces.append((i1, base + j, base + (j + 1) % nv))
    mesh = Mesh(verts, faces)
    if mesh.signed_volume() < 0:
        mesh.flip_all()
    return mesh


def holonomy_loop(torus_R=1.0, loop_r=0.045, wind=1, samples=260):
    """A closed (wind,1) torus-knot-like loop lying ON the torus surface:
    the theta-loop of Plate VII with its geometric phase."""
    t = np.linspace(0, 2 * np.pi, samples, endpoint=False)
    a = wind * t                      # toroidal
    b = t + 0.55 * np.sin(t)          # poloidal wobble
    x = (torus_R + 1.02 * np.cos(b)) * np.cos(a)
    y = (torus_R + 1.02 * np.cos(b)) * np.sin(a)
    z = 1.02 * np.sin(b)
    pts = np.stack([x, y, z], axis=1)
    d = np.roll(pts, -1, axis=0) - np.roll(pts, 1, axis=0)
    T = d / np.maximum(np.linalg.norm(d, axis=1)[:, None], 1e-12)
    up = np.stack([np.zeros_like(t), np.zeros_like(t), np.ones_like(t)], axis=1)
    U = np.cross(T, up)
    U /= np.maximum(np.linalg.norm(U, axis=1)[:, None], 1e-12)
    V = np.cross(T, U)
    return tube_along_curve(pts, U, V, radius=loop_r, nv=12)


def terrain_mesh(Z, x0=0.0, x1=1.0, y0=0.0, y1=1.0, base=None, skirt=True):
    """Height field Z (ny, nx) as a printable sculpture with skirt walls."""
    ny, nx = Z.shape
    xs = np.linspace(x0, x1, nx)
    ys = np.linspace(y0, y1, ny)
    if base is None:
        base = float(Z.min()) - 0.06 * float(np.ptp(Z) + 1e-12)
    verts = []
    for j in range(ny):
        for i in range(nx):
            verts.append((xs[i], ys[j], Z[j, i]))
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            b = j * nx + i + 1
            c = (j + 1) * nx + i
            d = (j + 1) * nx + i + 1
            faces.append((a, c, d))
            faces.append((a, d, b))
    if skirt:
        ring = ([i for i in range(nx)] +
                [j * nx + (nx - 1) for j in range(1, ny)] +
                [(ny - 1) * nx + i for i in range(nx - 2, -1, -1)] +
                [j * nx for j in range(ny - 2, 0, -1)])
        base_idx = []
        for vi in ring:
            x, y, _ = verts[vi]
            base_idx.append(len(verts))
            verts.append((x, y, base))
        m = len(ring)
        for q in range(m):
            v0 = ring[q]; v1 = ring[(q + 1) % m]
            b0 = base_idx[q]; b1 = base_idx[(q + 1) % m]
            faces.append((v0, b0, b1))
            faces.append((v0, b1, v1))
        # bottom fan
        ctr = len(verts)
        verts.append(((x0 + x1) / 2, (y0 + y1) / 2, base))
        for q in range(m):
            faces.append((ctr, base_idx[(q + 1) % m], base_idx[q]))
    mesh = Mesh(np.array(verts), faces)
    if mesh.signed_volume() < 0:
        mesh.flip_all()
    return mesh


def mesh_stats(mesh):
    lo, hi = mesh.bbox()
    return {"vertices": int(len(mesh.verts)), "triangles": int(len(mesh.faces)),
            "bbox_min": [round(float(x), 3) for x in lo],
            "bbox_max": [round(float(x), 3) for x in hi],
            "signed_volume": round(mesh.signed_volume(), 6)}


def decimate_vertex_cluster(mesh, cell):
    """Vertex-clustering decimation: snap to a coarse grid, weld, drop
    degenerate triangles.  Keeps the overall shape; good for the viewer."""
    if cell <= 0:
        return mesh
    key = np.floor(mesh.verts / cell).astype(np.int64)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    new_verts = np.zeros((len(uniq), 3))
    counts = np.zeros(len(uniq))
    np.add.at(new_verts, inv, mesh.verts)
    np.add.at(counts, inv, 1.0)
    new_verts /= np.maximum(counts, 1)[:, None]
    faces = inv[mesh.faces]
    ok = ((faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2])
          & (faces[:, 0] != faces[:, 2]))
    return Mesh(new_verts, faces[ok])
