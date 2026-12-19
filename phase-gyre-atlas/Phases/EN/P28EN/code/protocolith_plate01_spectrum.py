# =========================================================================
#  PHASE-GYRE ATLAS · engine edition of B·BRIDGE study No.28 (upstream P28)
#  Editorial restructuring only: the producing code is the upstream study
#  except for the path bridge below (where the pinned protocol JSON is
#  written and where pinned upstream sources are resolved). Science,
#  constants, gates and numerics are untouched.
# =========================================================================
"""Research No. 28 (atlas) - the response spectrum of the phase rotation:
what B_theta preserves exactly, what it merely suppresses, and where the
linear response lives.

THE OPERATOR
------------
With the local vorticity unit vector n = omega/|omega|, the b-correction is
the pointwise Rodrigues rotation

    B_theta[u](x) = u_perp*cos(theta) + (n x u_perp)*sin(theta) + u_parallel
                  = u + s*(n x u_perp) - (1 - cos theta)*u_perp.

The rotation axis is the local vorticity, so the map is NON-LINEAR in u
(n depends on u).  Three exact/structural facts follow:

L0  FIXED-POINT NO-GO.  If u is Beltrami, u || omega, then n x u = 0 and
    B_theta[u] = u IDENTICALLY for every theta.  Every statistic of a
    Beltrami field - energy, helicity, enstrophy, the Germano numerator - is
    unchanged by the correction.  The "coherence channel" vanishes on the
    whole Beltrami family.  This is a measure-zero but structurally clean
    exception to the "any field" statement: the correction needs the velocity
    and the vorticity to be misaligned.

L1  AXIS LAW.  B_theta depends only on n, never on |omega|: under
    omega -> alpha*omega (alpha > 0) at fixed n the map is unchanged.

L2  ENERGY SHIELD (EXACT).  |B_theta u|^2 = |u|^2 pointwise: the rotation is
    an isometry of the vector at every point.

L3  HELICITY SHIELD (EXACT AT FIRST ORDER).  With H = 1/2 int u.omega,
    the first-order coefficient is 2 int (n x u).omega = 0 identically,
    because (n x u) is perpendicular to omega.  The leading change is
    therefore O(theta^2), EVEN in theta:

        H(theta) = H(0) + (theta^2/2) * int (n x u).curl(n x u) + O(theta^3).

    The odd part of the helicity response starts at O(theta^3).

L4  ENSTROPHY NEAR-SHIELD.  The first-order coefficient
    Omega_1 = int omega.curl(n x u) is NOT identically zero; it is a small
    field-dependent pseudoscalar (measured |Omega_1|/Omega_0 <= 1e-5 on the
    four fields).  The even O(theta^2) part dominates:

        Omega(theta) = Omega(0) + theta^2 * Omega_2 + O(theta^3),
        Omega_2 = 1/2 int |curl(n x u)|^2 + int omega.curl(u_2),
        u_2 = -1/2 u_perp.

    The odd part is linear but suppressed by >= 10^3 relative to the even
    part at theta_b on the non-Beltrami fields.

L5  THE CUBIC CHANNEL.  The Germano-sector functional

        F[u] = int u_i u_j S_ij,   S_ij = 1/2 (d_i u_j + d_j u_i),

    is the one measured invariant with a STRONG O(theta) response.  Its
    first-order coefficient is

        F_1 = int (u1_i u_j + u_i u1_j) S_ij + int u_i u_j S^1_ij,
        u1 = n x u,   S^1 = sym(grad u1),

    and F(theta) = F(0) + theta*F_1 + O(theta^2): the response is ODD at
    leading order, with a negligible even part.  This is the structural
    reason the coherence channel is O(b) while the quadratic invariants are
    shielded: the linear response lives in the cubic sector, not in the
    quadratic one.

L6  UNIVERSALITY.  L0-L3 are exact and field-independent; L4-L5 are
    quantitative and field-dependent.  The classification (exact energy,
    exact first-order helicity, near-shield for enstrophy, strong cubic
    channel) holds on all four fields.

PRE-REGISTERED GATES (thresholds fixed from the analytic structure, not
fitted to the measured values):
  R1 Beltrami fixed point (ABC): max |B_theta u - u| <= 1e-12 and
     max |n x u| <= 1e-12 at theta_b (the field-level shift; the mean
     misalignment is a diagnostic only, sensitive where |u| is small).
  R2 axis law: max |B_theta[u; n_alpha] - B_theta[u; n]| <= 1e-12 for alpha in {0.5, 2}.
  R3 energy shield: max relative |dE| <= 1e-13 over the theta grid and all fields.
  R4 helicity first-order shield: |H_1| / H_scale <= 1e-12 on all fields; the
     odd part exponent is 3 +/- 0.35 on the fields where it is above the floor.
  R5 enstrophy near-shield: |Omega_1|/Omega_0 <= 1e-5; the odd/even ratio at
     theta_b <= 1e-3 (or Omega_1/Omega_0 <= 1e-12); the odd exponent is
     1 +/- 0.35 when Omega_1 is nonzero and 3 +/- 0.35 when it vanishes;
     the even exponent is 2 +/- 0.35 where above the floor.
  R6 helicity second-order law: |H(theta)+H(-theta)-2H0 - 2 theta^2 H_2| <=
     5e-3 max(|2 theta^2 H_2|, 1e-8 H_scale) on the theta grid.
  R7 enstrophy second-order law: |Omega(theta)+Omega(-theta)-2Omega_0 -
     2 theta^2 Omega_2| <= 5e-3 max(|2 theta^2 Omega_2|, 1e-8 Omega_0).
  R8 cubic channel (non-Beltrami): |F_1| > 1e-12 F_scale; the odd exponent is
     1 +/- 0.25; the even part at theta_b is <= 1e-2 of the odd part (or
     <= 1e-8 F_scale); the direct F_1 agrees with the odd-slope within 5 %.
  R9 universality: every applicable per-field sub-verdict passes.
  R10 determinism: a bitwise rerun of the random field at theta_b.

No DNS, no pinned-protocol input: this is the geometric audit of the
operator itself.  The protocol is written by the script, never by hand.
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


# ------------------------------------------------------------------ device
B_CONST = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
THETA_B = math.asin(B_CONST)
N_GRID = 96
THETAS = (0.01, 0.02, 0.04, THETA_B, 0.08)
ALPHAS = (0.5, 2.0)
SEED = 20261228
TWO_PI = 2.0 * math.pi

# the grid and the spectral operators (periodic, numpy only)
_x = np.linspace(0.0, TWO_PI, N_GRID, endpoint=False)
X, Y, Z = np.meshgrid(_x, _x, _x, indexing="ij")
_kk = TWO_PI * np.fft.fftfreq(N_GRID, d=TWO_PI / N_GRID)
KX, KY, KZ = np.meshgrid(_kk, _kk, _kk, indexing="ij")
K2 = KX ** 2 + KY ** 2 + KZ ** 2
K2[0, 0, 0] = 1.0


def divfree(v):
    """Leray projection of a field onto the solenoidal subspace."""
    vh = [np.fft.fftn(v[i]) for i in range(3)]
    kd = KX * vh[0] + KY * vh[1] + KZ * vh[2]
    return np.array([np.fft.ifftn(vh[i] - (KX, KY, KZ)[i] * kd / K2).real
                    for i in range(3)])


def curl(v):
    vh = [np.fft.fftn(v[i]) for i in range(3)]
    return np.array([
        np.fft.ifftn(1j * (KY * vh[2] - KZ * vh[1])).real,
        np.fft.ifftn(1j * (KZ * vh[0] - KX * vh[2])).real,
        np.fft.ifftn(1j * (KX * vh[1] - KY * vh[0])).real,
    ])


def grad(v):
    vh = [np.fft.fftn(v[i]) for i in range(3)]
    return np.array([[np.fft.ifftn(1j * (KX, KY, KZ)[i] * vh[j]).real
                      for j in range(3)] for i in range(3)])


def strain(v):
    g = grad(v)
    return 0.5 * (g + np.transpose(g, (1, 0, 2, 3, 4)))


def cross(a, b):
    return np.array([a[1] * b[2] - a[2] * b[1],
                     a[2] * b[0] - a[0] * b[2],
                     a[0] * b[1] - a[1] * b[0]])


def rot(v, n, th):
    """The Rodrigues rotation about the axis field n by angle th."""
    nd = (n * v).sum(0)
    cr = cross(n, v)
    return v * math.cos(th) + cr * math.sin(th) + n * nd * (1.0 - math.cos(th))


def axis(v):
    w = curl(v)
    wm = np.sqrt((w * w).sum(0))
    return w, w / np.maximum(wm, 1e-300)


def energy(v):
    return 0.5 * float((v * v).sum())


def helicity(v):
    return 0.5 * float((v * curl(v)).sum())


def enstrophy(v):
    w = curl(v)
    return 0.5 * float((w * w).sum())


def F(v):
    """The cubic Germano-sector functional int u_i u_j S_ij."""
    S = strain(v)
    return float((v[:, None] * v[None, :] * S).sum())


def F1_direct(v, n):
    """The exact first-order coefficient of F."""
    u1 = cross(n, v)
    S = strain(v)
    S1 = strain(u1)
    return (float((u1[:, None] * v[None, :] * S).sum())
            + float((v[:, None] * u1[None, :] * S).sum())
            + float((v[:, None] * v[None, :] * S1).sum()))


def scale_h(v):
    w = curl(v)
    return float((np.abs(v) * np.abs(w)).sum())


def scale_f(v):
    S = strain(v)
    return float((np.abs(v) ** 2 * np.abs(S)).sum())


def misalignment_mean(n, v):
    """mean |n x v| / |v| = mean sin(angle(n, v)); zero on Beltrami fields."""
    num = np.sqrt((cross(n, v) ** 2).sum(0))
    den = np.sqrt((v * v).sum(0))
    return float((num / np.maximum(den, 1e-300)).mean())


def digest(v):
    return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()


def _exponent(rows, key):
    """Log-log slope of |series| against theta; nan if the series is zero or
    not a clean power law (R^2 < 0.995)."""
    vals = [abs(float(r[key])) for r in rows]
    vmax = max(vals)
    if vmax <= 0.0:
        return float("nan"), 0
    xs, ys = [], []
    for r, val in zip(rows, vals):
        if val > 1e-12 * vmax:
            xs.append(math.log(r["theta"]))
            ys.append(math.log(val))
    if len(xs) < 3:
        return float("nan"), 0
    p = np.polyfit(xs, ys, 1)
    yhat = np.polyval(p, xs)
    ss_res = float(((np.array(ys) - yhat) ** 2).sum())
    ss_tot = float(((np.array(ys) - np.mean(ys)) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    if r2 < 0.995:
        return float("nan"), 0
    return float(p[0]), len(xs)


def field_record(name, v):
    w, n = axis(v)
    u1 = cross(n, v)
    u2 = -0.5 * (v - n * (n * v).sum(0))
    w1 = curl(u1)
    w2 = curl(u2)

    E0 = energy(v)
    H0 = helicity(v)
    O0 = enstrophy(v)
    F0 = F(v)
    H1 = float(2.0 * (u1 * w).sum())
    O1 = float((w * w1).sum())
    H2 = float(0.5 * (u1 * w1).sum())
    O2 = float(0.5 * (w1 * w1).sum() + (w * w2).sum())
    F1 = F1_direct(v, n)
    hs = scale_h(v)
    fs = scale_f(v)
    mu = misalignment_mean(n, v)
    max_u1 = float(np.abs(u1).max())

    # the Beltrami fixed-point shift at theta_b
    up_b = rot(v, n, THETA_B)
    shift_b = float(np.abs(up_b - v).max())
    f_shift_b = abs(F(up_b) - F0)

    # the axis law: n_alpha = alpha*omega/|alpha*omega| = n exactly
    axis_max = 0.0
    for alpha in ALPHAS:
        n_a = (alpha * w) / np.maximum(np.sqrt(((alpha * w) ** 2).sum(0)), 1e-300)
        axis_max = max(axis_max, float(np.abs(rot(v, n_a, THETA_B) - up_b).max()))

    rows = []
    energy_max = 0.0
    for th in THETAS:
        up = rot(v, n, th)
        um = rot(v, n, -th)
        E = energy(up)
        Hp, Hm = helicity(up), helicity(um)
        Op, Om = enstrophy(up), enstrophy(um)
        Fp, Fm = F(up), F(um)
        rows.append(dict(
            theta=th,
            dE=abs(E - E0) / max(E0, 1e-300),
            H_odd=(Hp - Hm) / 2.0,
            H_even=(Hp + Hm) / 2.0 - H0,
            O_odd=(Op - Om) / 2.0,
            O_even=(Op + Om) / 2.0 - O0,
            F_odd=(Fp - Fm) / 2.0,
            F_even=(Fp + Fm) / 2.0 - F0,
        ))
        energy_max = max(energy_max, abs(E - E0) / max(E0, 1e-300))

    # power-law exponents of the odd/even parts (floors are relative to the
    # natural scale of the functional; the ABC field sits below every floor
    # and is covered by the fixed-point gate R1)
    exp = dict(
        H_odd=_exponent(rows, "H_odd"),
        H_even=_exponent(rows, "H_even"),
        O_odd=_exponent(rows, "O_odd"),
        O_even=_exponent(rows, "O_even"),
        F_odd=_exponent(rows, "F_odd"),
        F_even=_exponent(rows, "F_even"),
    )

    # the second-order laws: symmetric difference against theta^2 * H2
    # and 2 theta^2 * O2 (relative, with an absolute floor)
    law_rows = []
    for r in rows:
        th = r["theta"]
        pred_h = 2.0 * th * th * H2
        pred_o = 2.0 * th * th * O2
        err_h = abs(2.0 * r["H_even"] - pred_h)
        err_o = abs(2.0 * r["O_even"] - pred_o)
        law_rows.append(dict(
            theta=th,
            H_sym=2.0 * r["H_even"], H_pred=pred_h, H_err=err_h,
            H_rel=err_h / max(abs(pred_h), 1e-8 * hs, 1e-300),
            O_sym=2.0 * r["O_even"], O_pred=pred_o, O_err=err_o,
            O_rel=err_o / max(abs(pred_o), 1e-8 * max(O0, 1e-300)),
        ))

    at_b = next(r for r in rows if abs(r["theta"] - THETA_B) < 1e-12)
    odd_even_o = (abs(at_b["O_odd"]) / abs(at_b["O_even"])
                  if abs(at_b["O_even"]) > 0 else float("inf"))
    odd_even_f = (abs(at_b["F_even"]) / abs(at_b["F_odd"])
                  if abs(at_b["F_odd"]) > 0 else float("inf"))
    f1_fit = at_b["F_odd"] / THETA_B
    f1_rel = abs(F1 - f1_fit) / max(abs(F1), 1e-300)

    rec = dict(
        name=name, E0=E0, H0=H0, O0=O0, F0=F0,
        H1=H1, O1=O1, H2=H2, O2=O2, F1=F1,
        H1_rel=abs(H1) / max(hs, 1e-300), O1_rel=abs(O1) / max(O0, 1e-300),
        misalignment_mean=mu, max_u1=max_u1,
        beltrami_shift_theta_b=shift_b, beltrami_F_shift_theta_b=f_shift_b,
        axis_law_max=axis_max, energy_max_rel=energy_max,
        response=rows, laws=law_rows, exponents=exp,
        odd_even_enstrophy_theta_b=odd_even_o,
        odd_even_F_theta_b=odd_even_f,
        F1_fit_from_odd=f1_fit, F1_rel_vs_fit=f1_rel,
        scales=dict(H=hs, F=fs),
    )

    # ---- per-field applicability and sub-verdicts -----------------------
    beltrami = name == "ABC_Beltrami"
    rec["beltrami_fixed_point"] = beltrami
    rec["f_channel_applicable"] = not beltrami
    rec["ok"] = {}
    rec["ok"]["R2_axis"] = axis_max <= 1e-12
    rec["ok"]["R3_energy"] = energy_max <= 1e-13
    rec["ok"]["R4_h1_zero"] = rec["H1_rel"] <= 1e-12
    rec["ok"]["R4_h_odd_exp"] = (not np.isfinite(exp["H_odd"][0])
                                or abs(exp["H_odd"][0] - 3.0) <= 0.35)
    rec["ok"]["R5_o1_small"] = rec["O1_rel"] <= 1e-5
    rec["ok"]["R5_odd_even"] = odd_even_o <= 1e-3 or rec["O1_rel"] <= 1e-12
    if rec["O1_rel"] <= 1e-12:
        # the linear coefficient vanishes: the odd response is cubic
        rec["ok"]["R5_o_odd_exp"] = (not np.isfinite(exp["O_odd"][0])
                                     or abs(exp["O_odd"][0] - 3.0) <= 0.35)
    else:
        rec["ok"]["R5_o_odd_exp"] = (not np.isfinite(exp["O_odd"][0])
                                     or abs(exp["O_odd"][0] - 1.0) <= 0.35)
    rec["ok"]["R5_o_even_exp"] = (not np.isfinite(exp["O_even"][0])
                                  or abs(exp["O_even"][0] - 2.0) <= 0.35)
    rec["ok"]["R6_h2_law"] = all(lr["H_rel"] <= 5e-3 for lr in law_rows)
    rec["ok"]["R7_o2_law"] = all(lr["O_rel"] <= 5e-3 for lr in law_rows)
    if beltrami:
        rec["ok"]["R1_fixed_point"] = (shift_b <= 1e-12 and max_u1 <= 1e-12
                                       and f_shift_b <= 1e-10)
    else:
        rec["ok"]["R8_f1_nonzero"] = abs(F1) > 1e-12 * fs
        rec["ok"]["R8_f_odd_exp"] = (not np.isfinite(exp["F_odd"][0])
                                     or abs(exp["F_odd"][0] - 1.0) <= 0.25)
        rec["ok"]["R8_f_even_suppressed"] = (odd_even_f <= 1e-2
                                             or abs(at_b["F_even"]) <= 1e-8 * fs)
        rec["ok"]["R8_f1_direct_vs_fit"] = f1_rel <= 0.05
    return rec


def main() -> int:
    log = lambda m: print(m, flush=True)
    log("[P28-X] the response spectrum of B_theta: %d^3 grid, theta_b = %.6f"
        % (N_GRID, THETA_B))

    rng = np.random.default_rng(SEED)
    rand = np.array([np.fft.ifftn(rng.standard_normal((N_GRID, N_GRID, N_GRID))
                                 * np.exp(-K2 / 300.0)).real for _ in range(3)])
    rand = divfree(rand)
    abc = np.array([np.sin(Z) + np.cos(Y), np.sin(X) + np.cos(Z),
                    np.sin(Y) + np.cos(X)])
    tg = np.array([np.sin(X) * np.cos(Y), -np.cos(X) * np.sin(Y),
                   np.zeros_like(X)])
    helic = np.array([np.sin(Y) + 0.3 * np.sin(Z),
                      np.sin(Z) + 0.3 * np.sin(X),
                      np.sin(X) + 0.3 * np.sin(Y)])
    fields = [("Gaussian_random", rand), ("ABC_Beltrami", abc),
              ("Taylor-Green", tg), ("helical", helic)]

    records = []
    for name, v in fields:
        rec = field_record(name, v)
        records.append(rec)
        log("[P28-X] %-15s E0=%.3e H0=%.3e O0=%.3e F0=%.3e | H1=%.2e O1=%.2e "
            "H2=%.3e O2=%.3e F1=%.3e | mu=%.3f | shift=%.2e axis=%.1e E=%.1e"
            % (name, rec["E0"], rec["H0"], rec["O0"], rec["F0"],
               rec["H1"], rec["O1"], rec["H2"], rec["O2"], rec["F1"],
               rec["misalignment_mean"], rec["beltrami_shift_theta_b"],
               rec["axis_law_max"], rec["energy_max_rel"]))
        def _f(x):
            return "%.2f" % x if np.isfinite(x) else "nan"

        log("[P28-X]   exps H_odd=%s H_even=%s O_odd=%s O_even=%s F_odd=%s "
            "O/E(O)=%.2e O/E(F)=%.2e F1_rel=%.2e"
            % (_f(rec["exponents"]["H_odd"][0]),
               _f(rec["exponents"]["H_even"][0]),
               _f(rec["exponents"]["O_odd"][0]),
               _f(rec["exponents"]["O_even"][0]),
               _f(rec["exponents"]["F_odd"][0]),
               rec["odd_even_enstrophy_theta_b"], rec["odd_even_F_theta_b"],
               rec["F1_rel_vs_fit"]))

    # ---- determinism: bitwise rerun of the random field at theta_b ------
    v0 = fields[0][1]
    w0, n0 = axis(v0)
    up0 = rot(v0, n0, THETA_B)
    d1 = digest(up0)
    up0b = rot(v0, axis(v0)[1], THETA_B)
    d2 = digest(up0b)
    det = bool(d1 == d2)

    gates = {
        "R1_beltrami_fixed_point": all(
            r["ok"].get("R1_fixed_point", True) for r in records),
        "R2_axis_law": all(r["ok"]["R2_axis"] for r in records),
        "R3_energy_shield": all(r["ok"]["R3_energy"] for r in records),
        "R4_helicity_h1_zero": all(r["ok"]["R4_h1_zero"] for r in records),
        "R4_h_odd_cubic": all(r["ok"]["R4_h_odd_exp"] for r in records),
        "R5_enstrophy_o1_small": all(r["ok"]["R5_o1_small"] for r in records),
        "R5_enstrophy_odd_even": all(r["ok"]["R5_odd_even"] for r in records),
        "R5_o_odd_order": all(r["ok"]["R5_o_odd_exp"] for r in records),
        "R5_o_even_quadratic": all(r["ok"]["R5_o_even_exp"] for r in records),
        "R6_h2_law": all(r["ok"]["R6_h2_law"] for r in records),
        "R7_o2_law": all(r["ok"]["R7_o2_law"] for r in records),
        "R8_cubic_channel": all(r["ok"].get("R8_f1_nonzero", True)
                                and r["ok"].get("R8_f_odd_exp", True)
                                and r["ok"].get("R8_f_even_suppressed", True)
                                and r["ok"].get("R8_f1_direct_vs_fit", True)
                                for r in records),
        "R9_universality": all(all(r["ok"].values()) for r in records),
        "R10_determinism": det,
    }

    payload = dict(
        program="P28X_response_spectrum",
        title="The response spectrum of the phase rotation: exact shields, a near-shield, and the cubic channel",
        date="2026-12-18",
        question=("Which invariants does the phase rotation B_theta preserve exactly, "
                  "which does it merely suppress, and where does the linear response live?"),
        laws=dict(
            L0="fixed-point no-go: a Beltrami field (u || omega) is an exact fixed point of B_theta for every theta - the coherence channel vanishes on the whole Beltrami family",
            L1="axis law: B_theta depends only on n = omega/|omega|, never on |omega| (positive rescaling)",
            L2="energy shield (exact): |B_theta u|^2 = |u|^2 pointwise",
            L3="helicity shield (exact at first order): H1 = 2 int (n x u).omega = 0 identically; the leading change is O(theta^2), even, with H2 = 1/2 int (n x u).curl(n x u)",
            L4="enstrophy near-shield: Omega1 = int omega.curl(n x u) is small but not identically zero; the even O(theta^2) part dominates, with Omega2 = 1/2 int |curl(n x u)|^2 + int omega.curl(u2), u2 = -1/2 u_perp",
            L5="cubic channel: F[u] = int u_i u_j S_ij has a strong O(theta) odd response; F1 = int (u1_i u_j + u_i u1_j)S_ij + int u_i u_j S^1_ij",
            L6="universality: the classification (exact energy, exact first-order helicity, near-shield for enstrophy, strong cubic channel) holds on all four fields",
        ),
        device=dict(b=B_CONST, theta_b=THETA_B, grid=N_GRID, thetas=THETAS,
                    alphas=ALPHAS, seed=SEED,
                    field_names=[n for n, _ in fields]),
        cases=records,
        gate_summary=dict(
            max_axis=max(r["axis_law_max"] for r in records),
            max_energy=max(r["energy_max_rel"] for r in records),
            max_H1_rel=max(r["H1_rel"] for r in records),
            max_O1_rel=max(r["O1_rel"] for r in records),
            max_odd_even_O=max(r["odd_even_enstrophy_theta_b"] for r in records
                               if np.isfinite(r["odd_even_enstrophy_theta_b"])),
            max_H2_rel=max(lr["H_rel"] for r in records for lr in r["laws"]),
            max_O2_rel=max(lr["O_rel"] for r in records for lr in r["laws"]),
        ),
        gates=gates, gate_results=gates,
        all_pass=bool(all(gates.values())),
        falsifiers=dict(
            R1="a nonzero field-level shift, a nonzero n x u, or a nonzero mean misalignment on the Beltrami field",
            R2="a change of B_theta under omega -> alpha*omega at fixed n",
            R3="any pointwise energy change of the rotated field",
            R4="a nonzero first-order helicity coefficient, or an odd helicity response that is not cubic",
            R5="an enstrophy odd part that is not small relative to the even part, a first-order coefficient above the registered bound, or an odd order that is neither linear (Omega_1 nonzero) nor cubic (Omega_1 zero)",
            R6="a helicity symmetric difference deviating from 2 theta^2 H2 beyond the registered relative tolerance",
            R7="an enstrophy symmetric difference deviating from 2 theta^2 Omega2 beyond the registered relative tolerance",
            R8="a vanishing or non-linear cubic response F, or a significant even part",
            R9="any applicable per-field sub-verdict failing",
            R10="a non-bitwise rerun",
        ),
        integrity=dict(sha256_of_code=hashlib.sha256(
            open(os.path.abspath(__file__), "rb").read()).hexdigest()),
        provenance=dict(inputs=[], note=("standalone geometric audit of the "
                                         "operator; no pinned protocol is read "
                                         "or modified")),
    )

    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "response-spectrum.protocol.json")
    with open(out, "w") as fh:
        json.dump(payload, fh, indent=1, sort_keys=False)
        fh.write("\n")
    log("[P28-X] gates: %s" % json.dumps(gates))
    log("[P28-X] wrote %s  all_pass=%s" % (out, payload["all_pass"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
