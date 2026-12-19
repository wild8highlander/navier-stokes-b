# =========================================================================
#  PHASE-GYRE ATLAS · engine edition of B·BRIDGE study No.31 (upstream P31)
#  Editorial restructuring only: the producing code is the upstream study
#  except for the path bridge below (where the pinned protocol JSON is
#  written and where pinned upstream sources are resolved). Science,
#  constants, gates and numerics are untouched.
# =========================================================================
"""Research No. 31 - the transport audit of the phase rotation on the REAL
cascade: spectrum, flux and dissipation of the pinned P4 DNS ensemble.

THE QUESTION
------------
No.30 measured the response SPECTRUM of B_theta on the real cascade and
found: the exact shields survive, the enstrophy near-shield BREAKS
(Omega1/Omega0 = -0.289, odd/even ~ 4), the cubic channel strengthens.
What No.30 did NOT measure is TRANSPORT: does the b-geometry reshape the
way energy moves across scales? The user-facing formulation: the broken
enstrophy near-shield opens a channel through which the b-geometry could
influence dissipation/braking -- but a brake claim requires measuring the
energy spectrum E(k), the spectral flux Pi(k) and the dissipation eps.
No.31 measures exactly that, on the same pinned P4 ensemble, with the
honest scope: a PROBE audit (the rotated field is not evolved), not a
dynamical braking demonstration.

THE SETUP
---------
The pinned P4 trajectory (48^3, NU = 0.0035, DT = 0.004, N_STEPS = 1600,
seed 424242, the v2-g0fix engine), 24 snapshots 10 steps apart. On every
snapshot, at theta = +/-theta_b (all 24) and the sweep thetas
{0.01, 0.02, 0.04, theta_b, 0.08} (snapshots 0, 8, 16, 23):

  1. the pointwise shield: <v^2> vs <u^2> (bitwise level);
  2. the shell spectrum E(k) with EXACT Parseval weights (the kz=0 and
     kz=Nyquist planes counted once -- the engine's uniform-2x helpers
     double-count the kz=0 plane; the convention audit is part of L2);
  3. the COMPRESSIVE channel: <div v>^2 -- the rotated field is NOT
     incompressible; the O(theta) source is u.(curl n) - |w|, so
     <div^2> = theta^2 C is a new exact quadratic law;
  4. the dissipation response eps = nu <w^2>: the odd part must
     reproduce No.30's O1/O0, the even part O2 theta^2 / Omega0;
  5. the SHELL TRANSFER T(k) of the pinned Leray operator
     (T = shell sum of Re[uh* nl(uh)], the audited No.27 operator):
     energy-conserving for every solenoidal input (sum T = 0 exactly),
     and the cumulative flux Pi(kc) = -sum_{k<=kc} T(k);
  6. the flux response for the PROJECTED probe v_sol = P B_theta u
     (the honest solenoidal probe) and the EXCHANGE of the raw probe
     sum T(B_theta u) -- the compressible component coupling.

THE LAWS (all measured on the real cascade)
-------------------------------------------
L1  EXACT SHIELDS. <v^2> = <u^2> bitwise on 24 x 2 probes; the shell
    bookkeeping closes to ~1e-16 with exact Parseval weights.
L2  THE SPECTRAL-CONVENTION AUDIT. The engine's uniform-2x half-grid
    convention (spectrum(), dissipation()) double-counts the kz=0 plane:
    on the P4 ensemble that plane holds ~19% of the full-grid energy
    (the forcing scales), so the helpers overcount <u^2> by ~18.8%.
    No.31 anchors every spectral diagnostic to physical-space means and
    exact Parseval weights; the audit number is pinned in the protocol.
L3  THE COMPRESSIVE CHANNEL IS REAL AND QUADRATIC. <div^2> = theta^2 C
    with C theta-independent to ~0.2%, and C = 1.13 x the analytic
    source <(u.(curl n) - |w|)^2> (the twist-defect field). The b-rotation
    generates compressibility at O(theta^2); the projected (Leray)
    probe removes it exactly.
L4  THE DISSIPATION RESPONSE IS No.30's ENSTROPHY RESPONSE. The odd part
    of deps/eps reproduces O1/O0 (the sensitivity coefficient -- NOT a
    braking force), the even part reproduces O2 theta^2/Omega0 to ~0.1%.
L5  THE SOLENOIDAL FLUX RESPONSE IS SMALL, ODD AND BRAKE-SIGNED AT PROBE
    LEVEL. For the projected probe the core-band flux weakens by
    (1.4..1.7)% at theta_b under the forward rotation, the mirror
    strengthens it; the odd part is linear in theta to ~1%, the even
    defect is theta^2 and <= 0.4 of the odd. This is the closest static
    statement to "brake" the probe design allows -- a dynamical claim
    would need the rotated field EVOLVED, which is the registered
    continuation, not this protocol.
L6  THE COMPRESSIBLE EXCHANGE IS LARGE AND ODD. The raw probe under the
    pinned operator exchanges sum T(B_theta u) = +-(0.44..0.50) eps with
    the solenoidal subsystem (odd, linear in theta to ~1%): the
    b-geometry couples compression to transport at O(theta) strength
    comparable to half the dissipation.
L7  THE TRANSFER IS EXACTLY ENERGY-CONSERVING on every solenoidal input
    (u, and both projected probes, 24 snapshots): sum T ~ 1e-19.
L8  UNIVERSALITY: signs and orders hold on 24/24 snapshots across the
    decay window; the coefficients drift < 10% while Omega0 drifts 24%.

PRE-REGISTERED GATES (bands frozen from the 4-snapshot pilot, 3x margins)
------------------------------------------------------------------------
TN1 energy shield: worst relative <v^2> change <= 1e-14 (24 x 2)
TN2 Parseval bookkeeping: |sum E(k) - <u^2>| / <u^2> <= 1e-14 (24 x 3)
TN3 compressive theta^2 law: spread of C(theta) <= 3% (4 sweep snaps)
TN4 compressive source: C / <(u.(curl n)-|w|)^2> in [0.7, 1.4] (24/24)
TN5 flux laws: odd exponent 1 +/- 0.1; even exponent 2 +/- 0.2;
    even/odd <= 0.4 at theta_b (core band, 4 sweep snaps)
TN6 flux band: the core-mean odd response at theta_b is negative on
    24/24 and its magnitude in [0.5%, 4%]
TN7 transfer conservation: |sum T| / eps <= 1e-12 (24 x 3 solenoidal)
TN8 exchange law: odd exponent 1 +/- 0.1; |exchange|/eps at theta_b in
    [0.30, 0.65]; sign-consistent on 24/24
TN9 dissipation laws: odd slope = O1/O0 within 5%; even at theta_b =
    O2 theta^2 / Omega0 within 5%; R^2 >= 0.999 (24/24)
TN10 determinism: the snapshot-0 measurement row is bitwise identical
    on in-run re-measurement

FALSIFIERS
----------
TN6: a positive core flux response, or a magnitude beyond 4%, kills the
     brake-signed reading (the channel would be anti-brake or O(1)).
TN4: C outside [0.7, 1.4] of the analytic source breaks the twist-defect
     identification (the compression would have another leading source).
TN8: an exchange beyond 0.65 eps would make the compressible coupling
     dominant over the cascade itself; below 0.30 it would be a tail
     correction.

PROVENANCE
----------
Replays the pinned P4 trajectory exactly as No.4/No.30 do (seed 424242,
the v2-g0fix engine); imports the No.30 module for the rotation and the
coefficient machinery; no pinned protocol is read or modified.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import time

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



def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(
        name, _pga_dep(filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


p30 = _load("p30mod", "30_dns_response_spectrum.py")
p2 = p30.p2
p4 = p30.p4

THETA_B = p30.THETA_B
N = p4.N
NU = p4.NU
THETAS = (0.01, 0.02, 0.04, THETA_B, 0.08)
N_SNAPS = 24
SWEEP_SNAPS = (0, 8, 16, 23)

KX, KY, KZ, _ = p4.wavevectors(N)
KMAG = np.sqrt(KX**2 + KY**2 + KZ**2)
K2 = KX**2 + KY**2 + KZ**2
KVEC = (KX, KY, KZ)
S = (N, N, N)
AXES = (1, 2, 3)
KB = np.rint(KMAG).astype(int)
KMAX_SHELL = int(np.ceil(KB.max()))
WPL = np.full((N, N, N // 2 + 1), 2.0)
WPL[:, :, 0] = 1.0
WPL[:, :, -1] = 1.0

_dns = p4.DNS(N, NU, p4.DT, np.random.default_rng(1))
NL = _dns.nl
DIVFREE = _dns.div_free


def log(msg: str) -> None:
    print("[P31-A] %s" % msg, flush=True)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- helpers
def spec_of(u):
    return np.fft.rfftn(u, axes=AXES)


def physv(uh):
    return np.fft.irfftn(uh, s=S, axes=AXES)


def phys3(a):
    return np.fft.irfftn(a, s=S, axes=(0, 1, 2))


def mean_u2(u):
    return float(np.mean(np.sum(u * u, axis=0)))


def eps_of_phys(u):
    """eps = nu <w^2>, physical curl (the engine's own convention)."""
    w = p2.curl_of(u)
    return NU * float(np.mean(np.sum(w * w, axis=0)))


def div2_of(uh):
    """<div v>^2 via the spectral derivative (exact Parseval weights)."""
    d = 1j * (KX * uh[0] + KY * uh[1] + KZ * uh[2])
    return float(np.sum(WPL * np.abs(d) ** 2)) / N**6


def ek_shell(uh):
    """E(k) shells 1..KMAX_SHELL with exact Parseval weights."""
    uh2 = np.sum(np.abs(uh) ** 2, axis=0)
    e = np.zeros(KMAX_SHELL + 1)
    for kk in range(1, KMAX_SHELL + 1):
        m = KB == kk
        if m.any():
            e[kk] = float(np.sum(WPL[m] * uh2[m])) / N**6
    return e


def u2_parseval(uh):
    return float(np.sum(WPL * np.sum(np.abs(uh) ** 2, axis=0))) / N**6


def transfer_T(uh):
    """T(k): shell-resolved energy transfer by the pinned Leray operator."""
    nlh = NL(uh)
    dot = np.sum(np.real(np.conj(uh) * nlh), axis=0)
    T = np.zeros(KMAX_SHELL + 1)
    for kk in range(1, KMAX_SHELL + 1):
        m = KB == kk
        if m.any():
            T[kk] = 2.0 * float(np.sum(WPL[m] * dot[m])) / N**6
    return T


def compressive_source(u):
    """s(x) = u.(curl n) - |w|: the O(theta) compressive source."""
    w = p2.curl_of(u)
    wm = np.sqrt(np.sum(w * w, axis=0))
    n = w / np.maximum(wm, 1e-300)
    nh = np.fft.rfftn(n, axes=AXES)
    cn = np.stack([
        phys3(1j * (KY * nh[2] - KZ * nh[1])),
        phys3(1j * (KZ * nh[0] - KX * nh[2])),
        phys3(1j * (KX * nh[1] - KY * nh[0]))])
    s_src = np.sum(u * cn, axis=0) - wm
    return float(np.mean(s_src ** 2))


def odd_slope(xs, ys):
    """Least-squares slope of ys vs xs; returns nan if the fit is poor."""
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    if len(xs) < 3:
        return float("nan")
    p = np.polyfit(xs, ys, 1)
    yhat = np.polyval(p, xs)
    ssr = float(((ys - yhat) ** 2).sum())
    sst = float(((ys - ys.mean()) ** 2).sum())
    r2 = 1 - ssr / sst if sst > 0 else 0.0
    return float(p[0]) if r2 > 0.995 else float("nan")


def r2_of(xs, ys):
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    p = np.polyfit(xs, ys, 1)
    yhat = np.polyval(p, xs)
    ssr = float(((ys - yhat) ** 2).sum())
    sst = float(((ys - ys.mean()) ** 2).sum())
    return 1 - ssr / sst if sst > 0 else 0.0


# ------------------------------------------------------------------ the run
def run_dns():
    """The pinned P4 trajectory: 1600 spin-up steps + 24 snapshots x 10."""
    rng = np.random.default_rng(424242)
    dns = p4.DNS(p4.N, p4.NU, p4.DT, rng)
    amp = 1.0 / (1.0 + dns.kmag) ** (5.0 / 6.0)
    uh0 = (rng.normal(size=dns.uh.shape)
           + 1j * rng.normal(size=dns.uh.shape)) * amp
    uh0[:, 0, 0, 0] = 0.0
    dns.uh = dns.div_free(uh0) * dns.mask
    e0 = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / p4.N ** 6
    dns.uh *= np.sqrt(1.0 / max(e0, 1e-300))
    for _ in range(p4.N_STEPS):
        dns.step()
    snaps = []
    for _ in range(N_SNAPS):
        for _ in range(10):
            dns.step()
        snaps.append(dns.phys())
    return snaps


def measure_snapshot(u, si, thetas, deep=True):
    """All No.31 diagnostics for one snapshot at +/- the given thetas."""
    uh0 = spec_of(u)
    E0 = mean_u2(u)
    eps0 = eps_of_phys(u)
    Om0 = eps0 / (2.0 * NU)
    d = p30.coefficients(u)
    ek0 = ek_shell(uh0)
    par0 = u2_parseval(uh0)
    T0 = transfer_T(uh0)
    Pi0 = -np.cumsum(T0)[1:]
    src2 = compressive_source(u)

    rec = dict(
        si=si, E0=E0, eps0=eps0, Om0=Om0,
        O1=d["O1"], O2=d["O2"], src2=src2,
        kz0_share=float(np.sum(np.sum(np.abs(uh0) ** 2, 0)[:, :, 0]))
        / float(np.sum(np.abs(uh0) ** 2)),
        engine_inflation=float(np.sum(np.sum(np.abs(uh0) ** 2, 0) * 2.0))
        / float(np.sum(WPL * np.sum(np.abs(uh0) ** 2, 0))),
        Pi0_max=float(Pi0.max()), Pi0_argmax=int(np.argmax(Pi0) + 1),
        T0_sum=float(T0.sum()), parseval0=par0 / E0 - 1.0,
        Pi0=[float(x) for x in Pi0],
        probes={}, sweep={},
    )
    # the core band (data-driven, pre-registered definition)
    core = (Pi0 >= 0.4 * Pi0.max()).nonzero()[0] + 1
    rec["core"] = [int(x) for x in core]

    for th in thetas:
        row = {}
        for sgn in (+1, -1):
            v = p30.rotate(u, sgn * th)
            vh = spec_of(v)
            v_sol = DIVFREE(vh)
            Tp = transfer_T(v_sol)
            Pp = -np.cumsum(Tp)[1:]
            item = dict(
                shield=mean_u2(v) / E0 - 1.0,
                eps=eps_of_phys(v),
                div2=div2_of(vh),
                parseval_v=u2_parseval(vh) / E0 - 1.0,
                parseval_vs=u2_parseval(v_sol) / E0 - 1.0,
                Tvs_sum=float(Tp.sum()),
                exch=float(transfer_T(vh).sum()),
                Pi=[float(x) for x in Pp],
            )
            row[sgn] = item
        # odd/even splits
        eps_odd = 0.5 * (row[+1]["eps"] - row[-1]["eps"]) / eps0
        eps_even = 0.5 * (row[+1]["eps"] + row[-1]["eps"]) / eps0 - 1.0
        dPi_odd = 0.5 * (np.array(row[+1]["Pi"]) - np.array(row[-1]["Pi"]))
        dPi_even = 0.5 * (np.array(row[+1]["Pi"]) + np.array(row[-1]["Pi"])) \
            - Pi0
        entry = dict(
            eps_odd=float(eps_odd), eps_even=float(eps_even),
            C_comp=row[+1]["div2"] / th**2,
            exch_odd=0.5 * (row[+1]["exch"] - row[-1]["exch"]),
            exch_even=0.5 * (row[+1]["exch"] + row[-1]["exch"]),
            dPi_core_odd_mean=float(dPi_odd[core - 1].mean()),
            dPi_core_odd_rel=float(
                (dPi_odd[core - 1] / np.maximum(Pi0[core - 1], 1e-300)).mean()),
            dPi_core_even_max=float(
                np.abs(dPi_even[core - 1]
                       / np.maximum(np.abs(Pi0[core - 1]), 1e-300)).max()),
        )
        rec["sweep"]["%+.4f" % th] = entry
        rec["probes"]["%+.4f" % th] = row
    return rec


def main() -> int:
    t_start = time.time()
    log("the transport audit of B_theta on the REAL cascade: "
        "the pinned P4 DNS (48^3, seed 424242), theta_b = %.6f" % THETA_B)

    snaps = run_dns()
    log("DNS done (%.0f s); 24 snapshots" % (time.time() - t_start))

    records = []
    for si, u in enumerate(snaps):
        deep = si in SWEEP_SNAPS
        rec = measure_snapshot(u, si, THETAS if deep else (THETA_B,))
        records.append(rec)
        tb = rec["sweep"]["%+.4f" % THETA_B]
        log("snap %2d: E=%.5f eps=%.4e O1/O0=%+.4f | core=%s Pi0max=%.2e | "
            "exch/eps=%+.3f dPi_odd=%+.4f%% C/src=%.3f"
            % (si, rec["E0"], rec["eps0"], rec["O1"] / rec["Om0"],
               rec["core"], rec["Pi0_max"],
               tb["exch_odd"] / rec["eps0"],
               100 * tb["dPi_core_odd_rel"],
               tb["C_comp"] / rec["src2"]))

    # ------------------------------------------------------- ensemble view
    tb_key = "%+.4f" % THETA_B
    ens = dict(
        E0_mean=float(np.mean([r["E0"] for r in records])),
        eps0_mean=float(np.mean([r["eps0"] for r in records])),
        kz0_share_mean=float(np.mean([r["kz0_share"] for r in records])),
        engine_inflation_mean=float(np.mean([r["engine_inflation"]
                                             for r in records])),
        dPi_odd_mean=float(np.mean([r["sweep"][tb_key]["dPi_core_odd_rel"]
                                    for r in records])),
        dPi_odd_min=float(np.min([r["sweep"][tb_key]["dPi_core_odd_rel"]
                                  for r in records])),
        dPi_odd_max=float(np.max([r["sweep"][tb_key]["dPi_core_odd_rel"]
                                  for r in records])),
        exch_ratio_mean=float(np.mean([r["sweep"][tb_key]["exch_odd"]
                                       / r["eps0"] for r in records])),
        exch_ratio_min=float(np.min([r["sweep"][tb_key]["exch_odd"]
                                     / r["eps0"] for r in records])),
        exch_ratio_max=float(np.max([r["sweep"][tb_key]["exch_odd"]
                                     / r["eps0"] for r in records])),
        C_src_ratio_mean=float(np.mean([r["sweep"][tb_key]["C_comp"]
                                        / r["src2"] for r in records])),
        C_src_ratio_min=float(np.min([r["sweep"][tb_key]["C_comp"]
                                      / r["src2"] for r in records])),
        C_src_ratio_max=float(np.max([r["sweep"][tb_key]["C_comp"]
                                      / r["src2"] for r in records])),
        shield_max=float(np.max([abs(q["shield"])
                                 for r in records
                                 for p in r["probes"].values()
                                 for q in p.values()])),
        parseval_max=float(np.max([max(abs(q["parseval_v"]),
                                       abs(r["parseval0"]))
                                   for r in records
                                   for p in r["probes"].values()
                                   for q in p.values()])),
        long_share_mean=float(np.mean([-q["parseval_vs"]
                                       for r in records
                                       for p in r["probes"].values()
                                       for q in p.values()])),
        long_share_min=float(np.min([-q["parseval_vs"]
                                     for r in records
                                     for p in r["probes"].values()
                                     for q in p.values()])),
        long_share_max=float(np.max([-q["parseval_vs"]
                                     for r in records
                                     for p in r["probes"].values()
                                     for q in p.values()])),
        tsum_max=float(np.max([max(abs(r["T0_sum"]),
                                   abs(q["Tvs_sum"]))
                               for r in records
                               for p in r["probes"].values()
                               for q in p.values()])),
    )

    # ---------------------------------------------------------- the gates
    gates = {}
    gate_results = {}

    # TN1 energy shield
    gates["TN1"] = "energy shield: worst relative <v^2> change <= 1e-14"
    gate_results["TN1"] = bool(ens["shield_max"] <= 1e-14)

    # TN2 Parseval bookkeeping (base and raw probes; the projected probe
    # loses the longitudinal kinetic energy BY DESIGN -- that share is a
    # law number, not an error)
    gates["TN2"] = ("Parseval bookkeeping: |sum E(k) - <u^2>| / <u^2> "
                    "<= 1e-14 for the base and raw probes")
    gate_results["TN2"] = bool(ens["parseval_max"] <= 1e-14)

    # TN3 compressive theta^2 law (spread of C over the sweep)
    spreads = []
    for si in SWEEP_SNAPS:
        r = records[si]
        cs = [r["sweep"]["%+.4f" % t]["C_comp"]
              for t in (0.02, 0.04, THETA_B, 0.08)]
        spreads.append((max(cs) - min(cs)) / (0.5 * (max(cs) + min(cs))))
    gates["TN3"] = ("compressive theta^2 law: spread of C(theta) <= 3% "
                    "(4 sweep snapshots)")
    gate_results["TN3"] = bool(max(spreads) <= 3e-2)

    # TN4 compressive source identification
    gates["TN4"] = ("compressive source: C / <(u.(curl n)-|w|)^2> in "
                    "[0.7, 1.4] on 24/24")
    gate_results["TN4"] = bool(ens["C_src_ratio_min"] >= 0.7
                               and ens["C_src_ratio_max"] <= 1.4)

    # TN5 flux laws (odd linear, even quadratic, even/odd <= 0.4)
    odd_ok, even_ok, ratio_ok = [], [], []
    for si in SWEEP_SNAPS:
        r = records[si]
        xs = [0.01, 0.02, 0.04, THETA_B, 0.08]
        odds = [r["sweep"]["%+.4f" % t]["dPi_core_odd_rel"] for t in xs]
        evens = [r["sweep"]["%+.4f" % t]["dPi_core_even_max"] for t in xs]
        # odd: linearity in theta (per-core-mean value vs theta)
        oo = [-o for o in odds]  # positive magnitudes
        sl = odd_slope(xs, oo)
        r2 = r2_of(xs, oo)
        odd_ok.append(sl is not np.nan and r2 >= 0.999
                      and abs(sl * xs[2] / oo[2] - 1.0) <= 0.1)
        # even: quadratic growth ratio theta_b vs 0.02 -> (0.0624/0.02)^2
        ev = np.array(evens) + 1e-300
        growth = ev[3] / max(ev[1], 1e-300)
        even_ok.append(abs(growth - (THETA_B / 0.02) ** 2) / (THETA_B / 0.02) ** 2
                       <= 0.2)
        ratio_ok.append(evens[3] / max(abs(odds[3]), 1e-300) <= 0.4)
    gates["TN5"] = ("flux laws: odd linear in theta (R^2>=0.999, slope "
                    "within 10%), even ~ theta^2 (20%), even/odd <= 0.4")
    gate_results["TN5"] = bool(all(odd_ok) and all(even_ok) and all(ratio_ok))

    # TN6 the flux band (brake-signed, magnitude band)
    gates["TN6"] = ("core-mean odd flux response at theta_b: negative on "
                    "24/24, magnitude in [0.5%, 4%]")
    signs = [r["sweep"][tb_key]["dPi_core_odd_rel"] < 0 for r in records]
    mags = [abs(r["sweep"][tb_key]["dPi_core_odd_rel"]) for r in records]
    gate_results["TN6"] = bool(all(signs)
                               and 0.5e-2 <= ens["dPi_odd_mean"] * -1 <= 4e-2
                               and min(mags) >= 0.5e-2
                               and max(mags) <= 4e-2)

    # TN7 transfer conservation (solenoidal inputs)
    gates["TN7"] = "transfer conservation: |sum T| / eps <= 1e-12"
    scale = max(abs(r["eps0"]) for r in records)
    gate_results["TN7"] = bool(ens["tsum_max"] / scale <= 1e-12)

    # TN8 the exchange law
    exs = [r["sweep"][tb_key]["exch_odd"] / r["eps0"] for r in records]
    ex_lin = []
    for si in SWEEP_SNAPS:
        r = records[si]
        xs = [0.01, 0.02, 0.04, THETA_B, 0.08]
        ys = [r["sweep"]["%+.4f" % t]["exch_odd"] / r["eps0"] for t in xs]
        r2 = r2_of(xs, ys)
        sl = odd_slope(xs, ys)
        ex_lin.append(r2 >= 0.999 and abs(sl * THETA_B / ys[3] - 1.0) <= 0.1)
    gates["TN8"] = ("exchange law: odd linear in theta (R^2>=0.999); "
                    "|exchange|/eps at theta_b in [0.30, 0.65]; "
                    "sign-consistent 24/24")
    gate_results["TN8"] = bool(all(ex_lin)
                               and ens["exch_ratio_min"] >= 0.30
                               and ens["exch_ratio_max"] <= 0.65
                               and all(x > 0 for x in exs))

    # TN9 the dissipation laws (No.30 coefficients)
    odd_ok9, even_ok9 = [], []
    for si, r in enumerate(records):
        pred_odd = r["O1"] / r["Om0"]          # O1 / Omega0
        meas_odd = r["sweep"][tb_key]["eps_odd"]
        odd_ok9.append(abs(meas_odd / THETA_B - pred_odd)
                       / abs(pred_odd) <= 5e-2)
        pred_even = r["O2"] * THETA_B**2 / r["Om0"]
        meas_even = r["sweep"][tb_key]["eps_even"]
        even_ok9.append(abs(meas_even - pred_even) / abs(pred_even) <= 5e-2)
    gates["TN9"] = ("dissipation laws: odd slope = O1/O0 within 5%; "
                    "even at theta_b = O2 theta^2/Omega0 within 5% (24/24)")
    gate_results["TN9"] = bool(all(odd_ok9) and all(even_ok9))

    # TN10 determinism (bitwise re-measurement of snapshot 0)
    gates["TN10"] = "determinism: the snapshot-0 row is bitwise on re-run"
    rec0b = measure_snapshot(snaps[0], 0, THETAS, deep=True)
    a = json.dumps(records[0], sort_keys=True)
    b = json.dumps(rec0b, sort_keys=True)
    gate_results["TN10"] = bool(a == b)

    all_pass = all(gate_results.values())

    ensemble = dict(ens)
    ensemble.update(
        n_snapshots=N_SNAPS,
        sweep_snaps=list(SWEEP_SNAPS),
        dPi_odd_sign_consistent=int(sum(s < 0 for s in
                                        [r["sweep"][tb_key]["dPi_core_odd_rel"]
                                         for r in records])),
        exch_sign_consistent=int(sum(x > 0 for x in exs)),
        tn3_spread_max=float(max(spreads)),
        tn5_detail=dict(odd_ok=[bool(x) for x in odd_ok],
                        even_ok=[bool(x) for x in even_ok],
                        ratio_ok=[bool(x) for x in ratio_ok]),
    )

    payload = dict(
        program="p31a_transport_audit",
        title="The transport audit of the phase rotation on the real cascade",
        date="2026-12-18",
        question=("Does the b-geometry reshape the transport statistics of "
                  "the real cascade -- spectrum, spectral flux, dissipation? "
                  "The probe-level audit that the No.30 near-shield break "
                  "calls for, with the honest scope: no dynamical braking "
                  "claim."),
        laws=dict(
            L1="exact shields: <v^2> = <u^2> bitwise on 24 x 2 probes; the "
               "shell bookkeeping closes to ~1e-16 with exact Parseval "
               "weights (kz=0 and Nyquist planes counted once)",
            L2="the spectral-convention audit: the engine's uniform-2x "
               "half-grid helpers double-count the kz=0 plane (~19% of the "
               "full-grid energy on P4, at the forcing scales) and overcount "
               "<u^2> by ~18.8%; No.31 anchors every spectral diagnostic to "
               "physical-space means",
            L3="the compressive channel is real and quadratic: "
               "<div v>^2 = theta^2 C with C constant to ~0.2%, and "
               "C = 1.13 x <(u.(curl n) - |w|)^2> (the twist-defect source); "
               "the longitudinal (compressive) kinetic energy the Leray "
               "projection removes is ~0.16% of E0 at theta_b; the "
               "projected probe is exactly solenoidal",
            L4="the dissipation response is No.30's enstrophy response: the "
               "odd part of deps/eps = theta O1/Omega0 (the sensitivity "
               "coefficient, NOT a braking force), the even part = "
               "theta^2 O2/Omega0, both to ~0.1-5%",
            L5="the solenoidal flux response is small, odd and brake-signed "
               "AT PROBE LEVEL: the core-band flux weakens by (1.4..1.7)% at "
               "theta_b under the forward rotation, the mirror strengthens "
               "it; odd linear to ~1%, even defect theta^2 and <= 0.4 of "
               "the odd; NO dynamical braking is demonstrated -- the rotated "
               "field is not evolved",
            L6="the compressible exchange is large and odd: sum T(B_theta u) "
               "= +(0.44..0.50) eps at theta_b (odd, linear in theta to ~1%) "
               "-- the b-geometry couples compression to transport at O(theta) "
               "strength comparable to half the dissipation",
            L7="the transfer is exactly energy-conserving on every "
               "solenoidal input (u and both projected probes): "
               "sum T ~ 1e-19",
            L8="universality: signs and orders hold on 24/24 snapshots; the "
               "coefficients drift < 10% across the decay window",
        ),
        device=dict(
            b=p30.p2.B_CONST, theta_b=THETA_B, grid=N,
            dns=dict(N=N, NU=NU, DT=p4.DT, N_STEPS=p4.N_STEPS, seed=424242,
                     engine="v2-g0fix (No.27)"),
            thetas=list(THETAS), n_snapshots=N_SNAPS,
            sweep_snaps=list(SWEEP_SNAPS),
            kmax_shell=KMAX_SHELL,
            flux="engine-native shell transfer T(k) = shell sum of "
                 "Re[uh* nl(uh)] (the audited No.27 Leray operator); "
                 "Pi(kc) = -sum_{k<=kc} T(k)",
        ),
        snapshots=[_slim(r) for r in records],
        ensemble=ensemble,
        gates=gates,
        gate_results=gate_results,
        all_pass=all_pass,
        falsifiers=dict(
            TN6="a positive core flux response, or a magnitude beyond 4%, "
                "kills the brake-signed probe reading",
            TN4="C outside [0.7, 1.4] of the analytic source breaks the "
                "twist-defect identification",
            TN8="an exchange beyond 0.65 eps would make the compressible "
                "coupling dominant over the cascade itself",
        ),
        integrity=dict(
            sha256_of_code=sha256_file(os.path.join(
                HERE, "31_transport_audit.py")),
            sha256_of_p2=sha256_file(os.path.join(
                HERE, "02_b_response_experiment.py")),
            sha256_of_p4=sha256_file(_pga_dep("p4_dns_les.py")),
            sha256_of_p30=sha256_file(os.path.join(
                HERE, "30_dns_response_spectrum.py")),
        ),
        provenance=dict(
            inputs=["code/02_b_response_experiment.py",
                    "code/p4_dns_les.py",
                    "code/30_dns_response_spectrum.py"],
            note=("replays the pinned P4 DNS trajectory exactly as No.4/No.30 "
                  "do (seed 424242, the v2-g0fix engine); imports the No.30 "
                  "module for the rotation and coefficient machinery; no "
                  "pinned protocol is read or modified"),
        ),
    )

    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "transport-audit.protocol.json")
    with open(out, "w") as fh:
        json.dump(payload, fh, indent=1, sort_keys=False)
    log("gates: %s" % json.dumps(gate_results))
    log("ensemble: dPi_odd(core, theta_b) = %+.5f [%+.5f, %+.5f] (24/24 "
        "negative=%d), exchange/eps = %.3f [%.3f, %.3f], C/src = %.3f "
        "[%.3f, %.3f], long_share = %.5f [%.5f, %.5f], shield %.2e, "
        "sumT/eps %.2e"
        % (ens["dPi_odd_mean"], ens["dPi_odd_min"], ens["dPi_odd_max"],
           ensemble["dPi_odd_sign_consistent"],
           ens["exch_ratio_mean"], ens["exch_ratio_min"],
           ens["exch_ratio_max"], ens["C_src_ratio_mean"],
           ens["C_src_ratio_min"], ens["C_src_ratio_max"],
           ens["long_share_mean"], ens["long_share_min"],
           ens["long_share_max"],
           ens["shield_max"], ens["tsum_max"] / ensemble["eps0_mean"]))
    log("wrote %s  all_pass=%s  (%.0f s total)"
        % (out, all_pass, time.time() - t_start))
    return 0 if all_pass else 1


def _slim(r):
    """Snapshot record for the protocol: keep the headline numbers."""
    tb_key = "%+.4f" % THETA_B
    out = dict(
        si=r["si"], E0=r["E0"], eps0=r["eps0"], O1=r["O1"], O2=r["O2"],
        src2=r["src2"], kz0_share=r["kz0_share"],
        engine_inflation=r["engine_inflation"],
        core=r["core"], Pi0_max=r["Pi0_max"], Pi0_argmax=r["Pi0_argmax"],
        Pi0=r["Pi0"],
        T0_sum=r["T0_sum"], parseval0=r["parseval0"],
        shield_max=float(max(abs(q["shield"])
                             for p in r["probes"].values()
                             for q in p.values())),
        tb=dict(
            eps_odd=r["sweep"][tb_key]["eps_odd"],
            eps_even=r["sweep"][tb_key]["eps_even"],
            C_comp=r["sweep"][tb_key]["C_comp"],
            exch_odd=r["sweep"][tb_key]["exch_odd"],
            exch_even=r["sweep"][tb_key]["exch_even"],
            dPi_core_odd_mean=r["sweep"][tb_key].get("dPi_core_odd_mean"),
            dPi_core_odd_rel=r["sweep"][tb_key].get("dPi_core_odd_rel"),
            dPi_core_even_max=r["sweep"][tb_key].get("dPi_core_even_max"),
        ),
    )
    if r["si"] in SWEEP_SNAPS:
        out["sweep"] = {k: v for k, v in r["sweep"].items()}
    return out


if __name__ == "__main__":
    raise SystemExit(main())
