#!/usr/bin/env python3
"""b_monitor.py — the Q/(θ_b·B) monitor as a standalone, port-ready package.

December-2026 review item 14: the merged snippets `b_charge3`, `kick_flux3`,
`b_monitor3` (b-Lab audit v2.2.0) become a self-contained module with a CLI
and a machine-checkable output contract — the REFERENCE for the C / Rust /
Go ports. Only numpy is required; no dependency on the research suite.

Definitions (identical to lab-monitor/README.md):

    B     = ∫ |n_b·ω| dV          the b-charge (vorticity channel)
    Q_b   = ∫ |div(R_b u)| dV     the flux of ONE pointwise kick (velocity channel)
    m     = Q_b / (θ_b·B)         the flux-identity monitor
    D(u)  = ∫|(n_b·∇)(n_b·u)| / ∫|n_b·ω|

The rotation matrix is the RESEARCH convention (recorded everywhere in the
program): R_b = cosθ·I + (1−cosθ)·n̂n̂ᵀ − sinθ·[n̂]×, for which the exact
flux identity carries the PLUS sign (see verification/lean4/FluxIdentity.lean
and the S_sign regression).

The self-test battery pins the two known porting traps:

  1. THE SPECTRAL i — the velocity-channel divergence is div_hat = i·k·û;
     dropping or flipping the 1j corrupts the pointwise identity. The test
     compares the SPECTRAL div(R_b u) against the ANALYTIC identity
     pointwise on an analytic field (sign-sensitive, |·|-insensitive).
  2. THE k = 0 MODE — a uniform translation c must not change B, Q, m
     (div(R_b c) = 0, ω(c) = 0); a port that forgets to zero the k=0 mode
     of the derivative, or normalizes the box integral as mean·(2π)³
     incorrectly, shifts m. The test asserts B/m invariance under a large
     constant offset, and pins the Taylor–Green golden value
     B(n=16) = 118.4254 (the lab Julia selftest value).

Output contract (stdout): human lines `[PASS]/[FAIL] b-monitor: ...` plus
ONE line of JSON `{"tool": "b_monitor", ..., "pass": true}` — the same
contract as every verification suite in this repository (exit 0 iff pass).

`--vectors` emits the deterministic test-vector set (fields + expected
outputs) as JSON so the C/Rust/Go ports verify against the SAME vectors.

CLI:
    python3 b_monitor.py --selftest            # the battery + verdict
    python3 b_monitor.py --vectors             # emit the port test vectors
    python3 b_monitor.py --input field.npz     # measure a foreign field
                                               # (keys uh0, uh1, uh2 complex
                                               #  or w0, w1, w2 real vorticity)
"""
import argparse
import json
import math
import sys

import numpy as np

VERSION = "1.0.0"
THETA_B = 0.062421723636155434482141312472029840799307480257861  # arcsin(b)
SIN_TH = 0.062381194121028227540259335539393218382640835063571  # sin θ_b = b
C1M = 1.0 - math.cos(THETA_B)                                  # (1 − cos θ_b)
N_B = (0.3, -0.5, math.sqrt(1.0 - 0.3 ** 2 - 0.5 ** 2))  # exact unit axis
V_BOX = (2.0 * math.pi) ** 3
SEED = 20260103
B_TG_GOLDEN = 118.4254          # lab Julia selftest, n = 16 (4 dp)


# ---------------------------------------------------------------- spectral core
def make_k(n):
    k1 = np.fft.fftfreq(n, d=1.0 / n)
    kx = k1.reshape(n, 1, 1)
    ky = k1.reshape(1, n, 1)
    kz = k1.reshape(1, 1, n)
    return kx, ky, kz, kx * kx + ky * ky + kz * kz


def fft_field(u):
    return tuple(np.fft.fftn(a) for a in u)


def ifft_field(uh):
    return tuple(np.real(np.fft.ifftn(a)) for a in uh)


def curl_hat(uh, kx, ky, kz):
    return (1j * (ky * uh[2] - kz * uh[1]),
            1j * (kz * uh[0] - kx * uh[2]),
            1j * (kx * uh[1] - ky * uh[0]))


def vorticity_real(uh, kx, ky, kz):
    return ifft_field(curl_hat(uh, kx, ky, kz))


def b_rotation_matrix(theta=THETA_B, n=N_B):
    """R_b = cos I + (1−cos) n̂n̂ᵀ − sin [n̂]×  (the research convention)."""
    c, s = math.cos(theta), math.sin(theta)
    K = np.array([[0.0, -n[2], n[1]],
                  [n[2], 0.0, -n[0]],
                  [-n[1], n[0], 0.0]])
    return c * np.eye(3) + (1.0 - c) * np.outer(n, n) - s * K


R_B = b_rotation_matrix()


def rotate_pointwise(u, mat=R_B):
    return tuple(sum(mat[a][b] * u[b] for b in range(3)) for a in range(3))


# ---------------------------------------------------------------- the monitor
def b_charge3(uh, kx, ky, kz):
    """B = ∫|n_b·ω| dV — the b-charge of the flow (vorticity channel)."""
    w = vorticity_real(uh, kx, ky, kz)
    return float(np.mean(np.abs(N_B[0] * w[0] + N_B[1] * w[1]
                                + N_B[2] * w[2])) * V_BOX)


def kick_flux3(uh, kx, ky, kz):
    """Q_b = ∫|div(R_b u)| dV — mind the spectral i (div_hat = i·k·û)."""
    ruh = fft_field(rotate_pointwise(ifft_field(uh)))
    divx = np.real(np.fft.ifftn(1j * (kx * ruh[0] + ky * ruh[1] + kz * ruh[2])))
    return float(np.mean(np.abs(divx)) * V_BOX)


def b_monitor3(uh, kx, ky, kz):
    B = b_charge3(uh, kx, ky, kz)
    Q = kick_flux3(uh, kx, ky, kz)
    return {"B": B, "Q": Q,
            "monitor": Q / (THETA_B * B) if B > 0 else float("nan")}


def grad_term3(uh, kx, ky, kz):
    """∫|(n_b·∇)(n_b·u)| and ∫|n_b·ω| → D(u)."""
    u = ifft_field(uh)
    nu_r = N_B[0] * u[0] + N_B[1] * u[1] + N_B[2] * u[2]
    nuh = np.fft.fftn(nu_r)
    Y = np.zeros_like(nu_r)
    for kh, ncomp in ((kx, N_B[0]), (ky, N_B[1]), (kz, N_B[2])):
        Y += np.real(np.fft.ifftn(1j * kh * nuh)) * ncomp
    w = vorticity_real(uh, kx, ky, kz)
    B = float(np.mean(np.abs(N_B[0] * w[0] + N_B[1] * w[1]
                             + N_B[2] * w[2])) * V_BOX)
    G = float(np.mean(np.abs(Y)) * V_BOX)
    return {"G": G, "B": B, "D": G / B if B > 0 else float("nan")}


# ---------------------------------------------------------------- test fields
def field_taylor_green(n):
    """u = (sin x cos y, −cos x sin y, 0)-family used by the lab (n=16 golden)."""
    x1 = 2.0 * math.pi * np.arange(n) / n
    sx, cx = np.sin(x1), np.cos(x1)
    X = sx.reshape(n, 1, 1)
    CX = cx.reshape(n, 1, 1)
    Y = sx.reshape(1, n, 1)
    CY = cx.reshape(1, n, 1)
    Z = cx.reshape(1, 1, n)
    return (X * CY * Z, -CX * Y * Z, np.zeros((n, n, n)))


def field_sin_z(n):
    """u = (sin z, 0, 0) — analytic identity vector (trap 1: the spectral i).

    ω = (0, cos z, 0);  (n·u) = 0.3·sin z;  (n·∇)(n·u) = 0.3·cos(n_z)·cos z;
    div(R_b u) = +sinθ·(n·ω) + (1−cosθ)·(n·∇)(n·u) pointwise-analytic."""
    x1 = 2.0 * math.pi * np.arange(n) / n
    sz, cz = np.sin(x1).reshape(1, 1, n), np.cos(x1).reshape(1, 1, n)
    return (np.broadcast_to(sz, (n, n, n)).copy(),
            np.zeros((n, n, n)), np.zeros((n, n, n)))


def field_random(n, seed=SEED):
    """Divergence-free random field (Leray-projected, dealiased)."""
    rng = np.random.default_rng(seed)
    kx, ky, kz, k2 = make_k(n)
    uh = tuple(rng.normal(size=(n, n, n))
               + 1j * rng.normal(size=(n, n, n)) for _ in range(3))
    kdot = kx * uh[0] + ky * uh[1] + kz * uh[2]
    safe = np.where(k2 > 0, k2, 1.0)
    coeff = np.where(k2 > 0, kdot / safe, 0.0)
    uh = tuple((uh[a] - (kx if a == 0 else ky if a == 1 else kz) * coeff)
               for a in range(3))
    mask = (k2 <= (n / 3.0) ** 2).astype(float)
    return ifft_field(tuple(a * mask for a in uh))


def analytic_div_sin_z(n):
    """The pointwise-analytic div(R_b u) for field_sin_z (exact identity)."""
    x1 = 2.0 * math.pi * np.arange(n) / n
    cz = np.cos(x1).reshape(1, 1, n)
    n_z = N_B[2]
    n_w = -N_B[1]                                   # n_b·ω = −n1·cos z
    # ω = (0, +cos z, 0) → n·ω = N_B[1]·cos z; (n·u) = 0.3·sin z
    return (SIN_TH * N_B[1] + C1M * n_z * N_B[0]) * np.broadcast_to(
        cz, (n, n, n)).copy()


# ---------------------------------------------------------------- the battery
def selftest(n=16):
    kx, ky, kz, _ = make_k(n)
    checks = {}

    # golden: the Taylor–Green b-charge (the lab's Julia selftest value)
    uh_tg = fft_field(field_taylor_green(n))
    tg = b_monitor3(uh_tg, kx, ky, kz)
    checks["tg_B_golden"] = bool(abs(tg["B"] - B_TG_GOLDEN) < 5e-4)

    # trap 1 — the spectral i: spectral div vs the pointwise analytic identity
    uh_sz = fft_field(field_sin_z(n))
    ruh = fft_field(rotate_pointwise(ifft_field(uh_sz)))
    div_spectral = np.real(np.fft.ifftn(
        1j * (kx * ruh[0] + ky * ruh[1] + kz * ruh[2])))
    err_max = float(np.max(np.abs(div_spectral - analytic_div_sin_z(n))))
    checks["spectral_i_pointwise"] = bool(err_max < 1e-12)

    # trap 2 — the k=0 mode: constant translation must not change B, m
    uh_rand = fft_field(field_random(n))
    base = b_monitor3(uh_rand, kx, ky, kz)
    u_off = ifft_field(uh_rand)
    shift = 3.7
    uh_off = fft_field((u_off[0] + shift, u_off[1], u_off[2]))
    off = b_monitor3(uh_off, kx, ky, kz)
    checks["k0_translation_invariance"] = bool(
        abs(off["B"] - base["B"]) < 1e-10
        and abs(off["monitor"] - base["monitor"]) < 1e-8)

    # monitor validity on the random field
    checks["monitor_near_one"] = bool(0.97 < base["monitor"] < 1.03)

    verdict = {"tool": "b_monitor", "version": VERSION, "n": n,
               "taylor_green": tg, "random_field": base,
               "metrics": {"spectral_i_err_max": err_max},
               "checks": {k: v for k, v in checks.items()},
               "pass": all(v is True for v in checks.values())}
    return verdict


def emit_vectors(n=16):
    """The deterministic port test-vector set (C/Rust/Go verify against this)."""
    kx, ky, kz, _ = make_k(n)
    vectors = []
    for name, field in (("taylor_green", field_taylor_green(n)),
                        ("sin_z_analytic", field_sin_z(n)),
                        ("random_seed20260103", field_random(n))):
        uh = fft_field(field)
        mon = b_monitor3(uh, kx, ky, kz)
        g = grad_term3(uh, kx, ky, kz)
        vectors.append({"name": name, "n": n,
                        "input": {"uh0_real": np.real(uh[0]).tolist()[:0] or None,
                                  "note": ("full fields too large for JSON; "
                                           "ports regenerate the fields from "
                                           "the documented analytic forms + "
                                           "seed and compare B/Q/m/D")},
                        "expected": {"B": mon["B"], "Q": mon["Q"],
                                     "monitor": mon["monitor"], "D": g["D"]}})
    vec = sin_z_pointwise_vector(n)
    vectors.append({"name": "sin_z_pointwise_div_max_err", "n": n,
                    "expected": {"max_abs_err": vec}})
    return {"tool": "b_monitor", "version": VERSION, "vectors": vectors}


def sin_z_pointwise_vector(n):
    kx, ky, kz, _ = make_k(n)
    uh_sz = fft_field(field_sin_z(n))
    ruh = fft_field(rotate_pointwise(ifft_field(uh_sz)))
    div_spectral = np.real(np.fft.ifftn(
        1j * (kx * ruh[0] + ky * ruh[1] + kz * ruh[2])))
    return float(np.max(np.abs(div_spectral - analytic_div_sin_z(n))))


def measure_input(path):
    d = np.load(path)
    kx, ky, kz, _ = make_k(int(d["n"]) if "n" in d else d["uh0"].shape[0])
    if "uh0" in d:
        uh = (d["uh0"], d["uh1"], d["uh2"])
    else:
        raise SystemExit("input npz must contain uh0/uh1/uh2 (complex fields)")
    mon = b_monitor3(uh, kx, ky, kz)
    g = grad_term3(uh, kx, ky, kz)
    return {"tool": "b_monitor", "version": VERSION, "input": path,
            "B": mon["B"], "Q": mon["Q"], "monitor": mon["monitor"],
            "D": g["D"], "pass": 0.97 < mon["monitor"] < 1.03}


def main():
    ap = argparse.ArgumentParser(description="the Q/(θ_b·B) b-monitor (port reference)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--vectors", action="store_true")
    ap.add_argument("--input", default=None)
    ap.add_argument("--n", type=int, default=16)
    ap.add_argument("--json-only", action="store_true")
    args = ap.parse_args()
    if args.vectors:
        print(json.dumps(emit_vectors(args.n)))
        return 0
    if args.input:
        verdict = measure_input(args.input)
    else:
        verdict = selftest(args.n)
    if not args.json_only:
        tag = "[PASS]" if verdict["pass"] else "[FAIL]"
        b = verdict.get("B") or verdict.get("taylor_green", {}).get("B")
        m = (verdict.get("monitor") or verdict.get("random_field", {}).get("monitor"))
        print(f"{tag} b-monitor v{VERSION}: B={b:.4f} m={m:.6f} "
              f"checks={verdict['checks']}")
    print(json.dumps(verdict))
    return 0 if verdict["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
