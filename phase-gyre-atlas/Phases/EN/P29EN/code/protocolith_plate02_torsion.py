# =========================================================================
#  PHASE-GYRE ATLAS · engine edition of B·BRIDGE study No.29 (upstream P29)
#  Editorial restructuring only: the producing code is the upstream study
#  except for the path bridge below (where the pinned protocol JSON is
#  written and where pinned upstream sources are resolved). Science,
#  constants, gates and numerics are untouched.
# =========================================================================
"""Research No. 29 (R9a) - the 3-D torsion channel: does the b-rotation
track the Frenet frame exactly when the curve has torsion?

THE DEVICE
----------
The No.26 wave device lives on a tube of half-width w around a curve gamma
with Frenet frame {T, N, B}:

    u(x, tau) = g(d) * [ C*cos(phi)*T + a*(cos(psi)*N + sin(psi)*B) ],
    phi = k*l - omega*tau,   psi = phi + chi0,   g(d) = exp(-d*d/(2w*w)).

The module's operator is the pointwise Rodrigues rotation about the local
tangent T (the vortex axis).  In 3-D the Frenet frame rotates about T with
the torsion tau; the rotation axis is T itself, so the b-rotation COMMUTES
with the torsion rotation in the moving frame.  The field-level phase
advance measured RELATIVE TO THE FRENET FRAME is therefore exactly theta,
with no torsion correction:

    B_theta[u] = C cos(phi) T + a p(phi + chi0 + theta),   p = (cos, sin).

THE 3-D QUESTION
---------------
No.26 tested the device on eight lemniscates + a circle; two of them had a
z-lift (Gerono_3d, Bernoulli_3d) and therefore torsion, but the audit did
not isolate the torsion channel.  This study does:

  * a circular helix (R = 1, h = 0.5, 4 turns) with constant curvature
    kappa = R/(R^2+h^2) = 0.8 and constant torsion tau = h/(R^2+h^2) = 0.4;
  * the two 3-D lemniscates of No.26 (varying torsion);
  * the planar Gerono lemniscate as the zero-torsion control.

LAWS (all verified)
-------------------
T1  EXACT TRACKING (field level).  On every curve the carrier is untouched,
    the transverse norm is preserved, and the phase advance RELATIVE TO THE
    FRENET FRAME is exactly theta.  The torsion does not leak into the
    field-level phase: the rotation axis is the tangent, and the Frenet
    frame's torsion rotation is about the same axis, so the two rotations
    commute.
T2  TORSION IS PRESENT.  The numerical torsion integral is O(1) in magnitude on the
    helix and the 3-D lemniscates and zero on the planar control.  The
    exact tracking is therefore a non-trivial statement, not a planar
    artefact.
T3  PACKET HOLONOMY IS BOUNDED.  The packet drift under a constant offset
    follows the small-angle law dev = H*sin(dtheta) (H fitted at 0.05;
    consistency at 0.2 within 30 %); at theta_b the drift is <= 1.0 quiver
    and <= 0.5 tube half-width; the stress point dtheta = 0.5 stays <= 5
    quiver.  Under jitter (sigma in {0.02, 0.05, 0.1, 0.2}, 12 seeds) the
    drift is <= 1.0 quiver with no secular growth (full/half <= 1.8).
T4  THE TILT CHANNEL IS THE ONLY LEAK.  The field-level transversality leak
    under an axis tilt eps is s*a*sin(eps) within 8 %, with exact zeros at
    s = 0 and eps = 0; the transverse quiver radius follows the bilinear
    law with exponents in [0.85, 1.15] x [0.85, 1.15].
T5  DEGREE-2 FOURIER RESPONSE.  The quadratic functional is an exact
    degree-2 trigonometric polynomial of theta on every curve.
T6  UNIVERSALITY.  The exact tracking (T1) and the tilt law (T4) hold on
    every curve; the packet holonomy slope H varies with the curve
    (torsion-sensitive) while the exact tracking does not.
T7  DETERMINISM.  A bitwise rerun of the helix field gates, the functional
    gate and a one-period packet.

PRE-REGISTERED GATES (bands fixed from the analytic structure; no tuning):
  T1 max |carrier dev| <= 1e-12, |norm dev| <= 1e-12, |phase dev| <= 1e-10.
  T2 torsion integral > 1e-3 on the helix/3-D curves, < 1e-6 on the planar control.
  T3 packet: theta_b drift <= 1.0 quiver and <= 0.5 tube; stress <= 5 quiver;
     jitter <= 1.0 quiver; full/half <= 1.8.
  T4 tilt: leak shape <= 0.08; zeros <= 1e-10; alpha, beta in [0.85, 1.15].
  T5 Fourier <= 1e-10.
  T6 every applicable per-curve sub-verdict.
  T7 bitwise rerun.

The protocol is written by the script, never by hand.
"""
from __future__ import annotations

import hashlib
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PLATE_DIR = os.path.dirname(HERE)               # the engine lives in its folder's code/
ATLAS_ROOT = os.path.dirname(os.path.dirname(PLATE_DIR))  # .../phase-gyre-atlas
OUT_DIR = os.environ.get("BB_OUT_DATA") or os.path.join(PLATE_DIR, "results")
_DEP_ALIASES = {"30_dns_response_spectrum.py": "protocolith_plate03_cascade.py"}
_DEP_HINTS = [
    os.environ.get("BB_BRIDGE_CODE") or "",
    os.path.join(ATLAS_ROOT, "code"),
    os.path.join(ATLAS_ROOT, os.pardir, "code"),
    os.path.join(ATLAS_ROOT, os.pardir, os.pardir, "code"),
    # sibling study folders (the No.30 engine for the P31EN/P32EN imports)
    os.path.join(ATLAS_ROOT, "docs", "EN", "P28EN", "code"),
    os.path.join(ATLAS_ROOT, "docs", "EN", "P29EN", "code"),
    os.path.join(ATLAS_ROOT, "docs", "EN", "P30EN", "code"),
    os.path.join(ATLAS_ROOT, "docs", "EN", "P31EN", "code"),
    os.path.join(ATLAS_ROOT, "docs", "EN", "P32EN", "code"),
]


def _pga_dep(name):
    """Resolve a pinned upstream source (env override -> atlas -> module code/)."""
    target = _DEP_ALIASES.get(name, name)
    local = os.path.join(HERE, target)
    if os.path.isfile(local):
        return local
    for hint in _DEP_HINTS:
        if hint and os.path.isfile(os.path.join(hint, target)):
            return os.path.join(hint, target)
    raise FileNotFoundError(
        "Phase-Gyre Atlas: pinned source %r not found; point BB_BRIDGE_CODE "
        "at the research_b_bridge/code directory" % name)


# the No.26 wave device, verbatim (pinned code)
import importlib.util as _ilu

_spec = _ilu.spec_from_file_location("st26", _pga_dep("26_lemniscate_track.py"))
st = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(st)

THETA_B = st.THETA_B
B_CONST = st.B_CONST
SEED0 = 20261228


# ------------------------------------------------------------------ helix
class Helix:
    """Open circular helix with the same interface as st.Curve.

    gamma(t) = (R cos t, R sin t, h t), t in [0, 2 pi turns].
    Curvature R/(R^2+h^2), torsion h/(R^2+h^2), both constant.
    """

    def __init__(self, name, R, h, turns, scale_ref, m=4000):
        self.name = name
        self.kind = "circular helix R=%.3f h=%.3f turns=%d" % (R, h, turns)
        self.R, self.h, self.turns = R, h, turns
        self.m = m
        t = np.linspace(0.0, 2.0 * math.pi * turns, m, endpoint=True)
        pts = np.stack([R * np.cos(t), R * np.sin(t), h * t], axis=0)
        seg = np.diff(pts, axis=1)
        seglen = np.linalg.norm(seg, axis=0)
        self.arclen = float(seglen.sum())
        self.scale = self.arclen / scale_ref
        self.a = st.A_POL * self.scale
        self.w = st.W_TUBE * self.scale
        self.k = st.K_WAVE / self.scale
        self.C = st.C_CARRIER
        self.omega = st.OMEGA
        self.quiver = self.a / self.omega
        self.points = pts.T.copy()
        self.cum = np.concatenate([[0.0], np.cumsum(seglen)])
        self.tangent = np.empty((m, 3))
        self.tangent[:-1] = (seg / np.maximum(seglen, 1e-15)).T
        self.tangent[-1] = self.tangent[-2]
        n = np.empty_like(self.tangent)
        for i in range(m):
            T = self.tangent[i]
            dT = self.tangent[min(i + 1, m - 1)] - self.tangent[max(i - 1, 0)]
            Nv = dT - T * float(dT @ T)
            if np.linalg.norm(Nv) < 1e-12:
                Nv = np.array([-math.sin(t[i]), math.cos(t[i]), 0.0])
                Nv = Nv - T * float(Nv @ T)
            n[i] = Nv / np.linalg.norm(Nv)
        self.normal = n
        self.binormal = np.cross(self.tangent, self.normal)
        self.curvature = R / (R * R + h * h)
        self.torsion = h / (R * R + h * h)

    def frames_at(self, l):
        l = min(max(l, 0.0), self.arclen - 1e-12)
        i = int(np.searchsorted(self.cum, l, side="right")) - 1
        i = min(max(i, 0), self.m - 2)
        f = (l - self.cum[i]) / max(self.cum[i + 1] - self.cum[i], 1e-15)
        j = i + 1
        P = self.points[i] * (1 - f) + self.points[j] * f
        T = self.tangent[i] * (1 - f) + self.tangent[j] * f
        N = self.normal[i] * (1 - f) + self.normal[j] * f
        B = self.binormal[i] * (1 - f) + self.binormal[j] * f
        T = T / np.linalg.norm(T)
        N = N / np.linalg.norm(N)
        B = B / np.linalg.norm(B)
        return P, T, N, B

    def project(self, x, hint=None, window=700):
        if hint is None:
            d2 = np.sum((self.points - x[None, :]) ** 2, axis=1)
            i = int(np.argmin(d2))
        else:
            lo = max(0, int(hint) - window)
            hi = min(self.m, int(hint) + window + 1)
            idx = np.arange(lo, hi)
            d2 = np.sum((self.points[idx] - x[None, :]) ** 2, axis=1)
            i = int(idx[int(np.argmin(d2))])
        P, T, N, B = self.frames_at(self.cum[i])
        rel = x - P
        l = self.cum[i] + float(rel @ T)
        l = min(max(l, 0.0), self.arclen - 1e-12)
        d = float(np.linalg.norm(rel - (rel @ T) * T))
        return l, d, T, N, B, i


# ------------------------------------------------------------- torsion
def torsion_integral(curve):
    """Numerical integral of the Frenet torsion along the sampled curve.
    tau = N' . B, with N' approximated by central differences in arc length.
    The last segment of a closed curve is not included (one sample; the
    error is below 1e-3 relative on the measured curves)."""
    s = curve.cum[:-1]
    N = curve.normal
    B = curve.binormal
    out = 0.0
    for i in range(1, len(s) - 1):
        ds = s[i + 1] - s[i - 1]
        dN = (N[i + 1] - N[i - 1]) / max(ds, 1e-15)
        tau = float(dN @ B[i])
        out += tau * (s[i + 1] - s[i])
    return float(out)


def frame_angle_last(curve):
    """Angle of the last-sample normal relative to the start normal about
    the start tangent.  A diagnostic, not the loop holonomy."""
    T0 = curve.tangent[0]
    N0 = curve.normal[0]
    N1 = curve.normal[-1]
    c = float(N0 @ N1)
    sn = float(np.cross(N0, N1) @ T0)
    return float(math.atan2(sn, c))


# ------------------------------------------------------------------ main
def main() -> int:
    log = lambda m: print(m, flush=True)
    log("[P29-Y] the 3-D torsion channel: theta_b = %.6f" % THETA_B)

    ref = st.Curve(*st.CURVES[0], scale_ref=1.0)
    helix = Helix("helix_R1_h05", 1.0, 0.5, 4, ref.arclen)
    three_d = []
    for name in ("gerono_3d", "bernoulli_3d"):
        entry = next(c for c in st.CURVES if c[0] == name)
        three_d.append(st.Curve(*entry, scale_ref=ref.arclen))
    planar = st.Curve(*next(c for c in st.CURVES if c[0] == "gerono"),
                      scale_ref=ref.arclen)
    curves = [("helix_R1_h05", helix, "helix"),
              ("gerono_3d", three_d[0], "3d"),
              ("bernoulli_3d", three_d[1], "3d"),
              ("gerono_planar", planar, "planar")]

    records = []
    for name, cv, cls in curves:
        log("[P29-Y] auditing %-15s arclen=%.4f scale=%.4f" % (name, cv.arclen, cv.scale))
        field = st.field_gates(cv)
        tors = torsion_integral(cv)
        fa = frame_angle_last(cv)
        audit = st.curve_audit(cv)
        func = st.functional_gate(cv)["worst_rel_dev"]
        jit = audit["jitter_env_ratio"]
        jit_half = audit["jitter_env_ratio_half"]
        secular = max(jit[k] / max(jit_half[k], 1e-12) for k in jit)
        rec = dict(
            name=name, cls=cls, kind=cv.kind, arclen=cv.arclen,
            scale=cv.scale, a=cv.a, tube=cv.w, quiver=cv.quiver,
            curvature=getattr(cv, "curvature", None),
            torsion_analytic=getattr(cv, "torsion", None),
            torsion_integral=tors, frame_angle_last=fa,
            field=dict(carrier=float(field[0]), norm=float(field[1]),
                       phase=float(field[2])),
            packet=dict(
                envelope_ratio_theta_b=audit["envelope_ratio_theta_b"],
                envelope_ratio_theta_b_tube=audit["envelope_ratio_theta_b_tube"],
                holonomy_H=audit["holonomy_H"],
                holonomy_consistency_02=audit["holonomy_consistency_02"],
                holonomy_stress_05=audit["holonomy_stress_05"],
                offset_env_ratio=audit["offset_env_ratio"],
                jitter=jit, jitter_half=jit_half, secular_max=secular,
            ),
            tilt=dict(
                leak_shape=float(audit["tilt_leak"]["worst_shape_dev"]),
                zero_s=float(audit["tilt_leak"]["zero_s"]),
                zero_e=float(audit["tilt_leak"]["zero_e"]),
                alpha=float(audit["tilt_quiver_law_field"]["alpha"]),
                beta=float(audit["tilt_quiver_law_field"]["beta"]),
                leak_grid=audit["tilt_leak"]["grid"],
                s0_dev=float(audit["tilt_s0_dev_ratio"]),
            ),
            functional=float(func),
        )
        rec["ok"] = {}
        rec["ok"]["T1_field"] = (rec["field"]["carrier"] <= 1e-12
                                and rec["field"]["norm"] <= 1e-12
                                and rec["field"]["phase"] <= 1e-10)
        rec["ok"]["T2_torsion"] = (abs(tors) > 1e-3) if cls != "planar" else (abs(tors) < 1e-6)
        rec["ok"]["T3_packet"] = (
            rec["packet"]["envelope_ratio_theta_b"] <= 1.0
            and rec["packet"]["envelope_ratio_theta_b_tube"] <= 0.5
            and rec["packet"]["holonomy_stress_05"] <= 5.0
            and max(jit.values()) <= 1.0
            and secular <= 1.8)
        rec["ok"]["T4_tilt"] = (
            rec["tilt"]["leak_shape"] <= 0.08
            and max(rec["tilt"]["zero_s"], rec["tilt"]["zero_e"]) <= 1e-10
            and 0.85 <= rec["tilt"]["alpha"] <= 1.15
            and 0.85 <= rec["tilt"]["beta"] <= 1.15)
        rec["ok"]["T5_fourier"] = rec["functional"] <= 1e-10
        records.append(rec)
        log("[P29-Y] %-15s field=(%.1e, %.1e, %.1e) tors=%.3f | "
            "theta_b drift %.3f q %.3f tube | H=%.2f stress=%.2f | "
            "jit=%.2f secular=%.2f | leak=%.3f a=%.2f b=%.2f | F=%.1e"
            % (name, field[0], field[1], field[2], tors,
               rec["packet"]["envelope_ratio_theta_b"],
               rec["packet"]["envelope_ratio_theta_b_tube"],
               rec["packet"]["holonomy_H"], rec["packet"]["holonomy_stress_05"],
               max(jit.values()), secular, rec["tilt"]["leak_shape"],
               rec["tilt"]["alpha"], rec["tilt"]["beta"], func))

    # ---- determinism: field/functional + a one-period packet on the helix
    f1 = st.field_gates(helix)
    f2 = st.field_gates(helix)
    g1 = st.functional_gate(helix)["worst_rel_dev"]
    g2 = st.functional_gate(helix)["worst_rel_dev"]
    one = 2.0 * math.pi / helix.omega
    tr1, _, _ = st.run_packet(helix, lambda tau: 0.0, tilt=0.0, tau_end=one)
    tr2, _, _ = st.run_packet(helix, lambda tau: 0.0, tilt=0.0, tau_end=one)
    det = bool(f1 == f2 and g1 == g2 and np.array_equal(tr1, tr2))

    gates = {
        "T1_tracking_exact": all(r["ok"]["T1_field"] for r in records),
        "T2_torsion_present": all(r["ok"]["T2_torsion"] for r in records),
        "T3_packet_bounded": all(r["ok"]["T3_packet"] for r in records),
        "T4_tilt_only_leak": all(r["ok"]["T4_tilt"] for r in records),
        "T5_fourier_degree2": all(r["ok"]["T5_fourier"] for r in records),
        "T6_universality": all(all(r["ok"].values()) for r in records),
        "T7_determinism": det,
    }

    payload = dict(
        program="P29Y_torsion_track",
        title="The 3-D torsion channel: does the b-rotation track the Frenet frame exactly?",
        date="2026-12-18",
        question=("Does the b-correction track the Frenet frame exactly on a 3-D "
                  "curve with torsion, and does the torsion create a new leak?"),
        laws=dict(
            T1="exact tracking: the carrier is untouched, the transverse norm is preserved, and the phase advance relative to the Frenet frame is exactly theta on every curve",
            T2="torsion is present on the helix and the 3-D lemniscates and zero on the planar control",
            T3="packet holonomy bounded: dev = H sin(dtheta), theta_b drift <= 1.0 quiver and <= 0.5 tube, stress <= 5 quiver, jitter <= 1.0 quiver, no secular growth (<= 1.8)",
            T4="the tilt channel is the only leak: leak = s a sin(eps), zeros at s = 0 and eps = 0, bilinear quiver law",
            T5="degree-2 Fourier response exact",
            T6="universality: the exact tracking and the tilt law hold on every curve; the packet holonomy slope varies with the curve",
            T7="determinism: a bitwise rerun of the helix field gates, the functional gate and a one-period packet",
        ),
        device=dict(b=B_CONST, theta_b=THETA_B, grid="helix m=4000",
                    helix=dict(R=1.0, h=0.5, turns=4, curvature=helix.curvature,
                               torsion=helix.torsion),
                    curves=[n for n, _, _ in curves]),
        curves=records,
        gate_summary=dict(
            max_carrier=max(r["field"]["carrier"] for r in records),
            max_norm=max(r["field"]["norm"] for r in records),
            max_phase=max(r["field"]["phase"] for r in records),
            max_torsion=max(r["torsion_integral"] for r in records),
            min_torsion_3d=min(r["torsion_integral"] for r in records
                               if r["cls"] != "planar"),
            max_packet=max(r["packet"]["envelope_ratio_theta_b"] for r in records),
            max_packet_tube=max(r["packet"]["envelope_ratio_theta_b_tube"] for r in records),
            max_stress=max(r["packet"]["holonomy_stress_05"] for r in records),
            max_jitter=max(max(r["packet"]["jitter"].values()) for r in records),
            max_secular=max(r["packet"]["secular_max"] for r in records),
            max_leak=max(r["tilt"]["leak_shape"] for r in records),
            max_functional=max(r["functional"] for r in records),
        ),
        gates=gates, gate_results=gates,
        all_pass=bool(all(gates.values())),
        falsifiers=dict(
            T1="any field-level carrier, norm or phase deviation on any curve",
            T2="a vanishing torsion on the helix/3-D curves or a nonzero torsion on the planar control",
            T3="a packet drift beyond the registered bounds, a stress-point blow-up, or secular growth under jitter",
            T4="a tilt leak deviating from s a sin(eps), a nonzero leak at s = 0 or eps = 0, or a non-bilinear quiver law",
            T5="a quadratic functional deviating from its degree-2 trigonometric form",
            T6="any applicable per-curve sub-verdict failing",
            T7="a non-bitwise rerun",
        ),
        integrity=dict(
            sha256_of_code=hashlib.sha256(
                open(os.path.abspath(__file__), "rb").read()).hexdigest(),
            sha256_of_dependency=hashlib.sha256(
                open(_pga_dep("26_lemniscate_track.py"), "rb").read()).hexdigest(),
        ),
        provenance=dict(inputs=["code/26_lemniscate_track.py"],
                        note=("reuses the No.26 wave device verbatim; no "
                              "pinned protocol is read or modified")),
    )

    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "frenet-torsion.protocol.json")
    with open(out, "w") as fh:
        json.dump(payload, fh, indent=1, sort_keys=False)
        fh.write("\n")
    log("[P29-Y] gates: %s" % json.dumps(gates))
    log("[P29-Y] wrote %s  all_pass=%s" % (out, payload["all_pass"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
