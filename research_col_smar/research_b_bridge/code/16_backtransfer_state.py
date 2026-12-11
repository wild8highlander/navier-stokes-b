#!/usr/bin/env python3
"""Research No. 16 of the b-bridge program: the anatomy of the X2
backscatter state - what makes forcing stream S5 (seed 424246) different.

No. 12 filed the finding: on stream S5 the Leonard base N_G(0) is NEGATIVE
on all 24 snapshots (a full backscatter state), while kappa_S and
Re_lambda stay healthy on the same rows. No. 12 called the follow-up: a
separate study of how the back-transfer state differs from the forward
state (large-scale shear? initial conditions? a persistent attractor
basin?). This study answers with measurements, not with a story.

Design (three streams of the pinned protocol, engine unchanged):
    424242  the canonical FORWARD reference (pinned No.4 stream 0);
    424246  the BACKSCATTER state (the X2 finding);
    424243  a second FORWARD control.

Per stream, two windows of the SAME trajectory:
    window A   the committed ensemble (spin-up 1600 + 24 x 10 steps) -
               must reproduce the pinned No.12 rows BITWISE (the engine
               and environment are bit-compatible: No.13's W0b anchor);
    extension  +1600 steps of the SAME trajectory (spin-up length
               sensitivity: does the state persist?);
    window B   a second 24 x 10 ensemble on the extended trajectory.

Per snapshot, the standard row block PLUS the state diagnostics (all
rng-neutral: no forcing draw is consumed outside the engine steps):
    E_large  = sum_{k<=3} E(k)           the resolved large-scale energy;
    U_large  = sqrt(2 sum_{k<=6} E(k))   the large-scale velocity;
    S_large  = <|Sbar|^3> of the sharp k<=6 low-pass   the large-scale
             shear proxy the review asked about;
    kappa_large = kappa_S of the k<=6 low-pass strain;
    S_skew  = the longitudinal gradient skewness <(du/dx)^3>/<..>^{3/2};
    stretch = <omega_i omega_j S_ij> / (<omega^2> <|S|^2>^{1/2});
    e_x,e_y,e_z component-energy shares (anisotropy of the large scales).

Gates (pre-registered):
    G0  checkpoint round-trip is bitwise (the resumability machinery);
    F1  window-A rows reproduce the pinned No.12 rows bitwise for all
        three streams (the re-run lands on the same trajectories);
    F2  window B is fully sampled (24/24 rows per stream) with the same
        machinery (determinism re-run);
    F3  the window-A state classification (sign of the stream-mean N_G(0))
        matches the pinned No.12 classification for all three streams;
    F4  the persistence quantities are finite and reported for both
        windows (the scientific finding itself is REPORTED in the
        findings block, per the module's honesty convention).

Resumable: `--budget SECONDS` checkpoints each stream (field + PCG64 rng
+ rows) into ../cache/ and exits 42; re-invoking continues bitwise.
Deterministic; numpy-only. Runtime ~27 min (3 x 3680 steps at 48^3).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, os.pardir, "data")
CACHE = os.path.join(HERE, os.pardir, "cache")

P12L_PATH = os.path.join(DATA, "p12l_stream_extension.json")

SEEDS = [424242, 424246, 424243]          # forward, back, forward control
NU = None                                  # from the engine
SPINUP = 1600
EXTENSION = 1600
N_SNAPS = 24
STEP_GAP = 10


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, os.path.join(HERE, filename)


p2, P2B_PATH = _load("p2b", "02_b_response_experiment.py")
p4, P4_PATH = _load("p4mod", "p4_dns_les.py")
m8, M8_PATH = _load("m08", "08_multistream_ensemble.py")
m12, M12_PATH = _load("m12", "12_stream_extension.py")

B_CONST = p2.B_CONST
CK_PRIOR = m8.CK_PRIOR
NU = p4.NU
N = p4.N

DELTA_DX = m8.DELTA_DX
DELTA = DELTA_DX * (2.0 * math.pi / N)
GH = p2.sharp_filter_hat(DELTA)
GH_LARGE = p2.sharp_filter_hat(6.0 * (2.0 * math.pi / N))   # k <= 6 sharp

GATES = {
    "G0_checkpoint_roundtrip": 0.0,
    "F1_trajectory_reproduction": 0.0,
    "F2_extension_sampled": True,
    "F3_classifier_consistency": True,
    "F4_persistence_reported": True,
}

CKPT_FMT = os.path.join(CACHE, "x2_stream_%d.npz")
ROWS_FMT = os.path.join(CACHE, "x2_rows_%d.json")
CKPT_PROBE = os.path.join(CACHE, "x2_w0_probe.npz")


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _rng_pack(rng: np.random.Generator) -> str:
    st = rng.bit_generator.state
    return json.dumps({
        "state_hi": int(st["state"]["state"] >> 64),
        "state_lo": int(st["state"]["state"] & ((1 << 64) - 1)),
        "inc_hi": int(st["state"]["inc"] >> 64),
        "inc_lo": int(st["state"]["inc"] & ((1 << 64) - 1)),
        "has_uint32": int(st["has_uint32"]),
        "uinteger": int(st["uinteger"]),
    })


def _rng_unpack(s: str) -> dict:
    d = json.loads(s)
    return {
        "bit_generator": "PCG64",
        "state": {
            "state": (int(d["state_hi"]) << 64) | int(d["state_lo"]),
            "inc": (int(d["inc_hi"]) << 64) | int(d["inc_lo"]),
        },
        "has_uint32": int(d["has_uint32"]),
        "uinteger": int(d["uinteger"]),
    }


def init_dns(seed: int):
    """The pinned IC construction of No.4/No.8 (the 48^3 cube)."""
    rng = np.random.default_rng(seed)
    dns = p4.DNS(N, NU, p4.DT, rng)
    amp = 1.0 / (1.0 + dns.kmag) ** (5.0 / 6.0)
    uh0 = (rng.normal(size=dns.uh.shape)
           + 1j * rng.normal(size=dns.uh.shape)) * amp
    uh0[:, 0, 0, 0] = 0.0
    dns.uh = dns.div_free(uh0) * dns.mask
    e0 = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / N ** 6
    dns.uh *= np.sqrt(1.0 / max(e0, 1e-300))
    return dns, rng


def save_ckpt(seed: int, dns, rng, steps_done: int, frames) -> None:
    os.makedirs(CACHE, exist_ok=True)
    tmp = CKPT_FMT % seed + ".tmp.npz"
    np.savez_compressed(tmp, uh=dns.uh, steps_done=steps_done,
                        rng=np.array([_rng_pack(rng)]),
                        frames=frames)
    os.replace(tmp, CKPT_FMT % seed)


def load_ckpt(seed: int):
    z = np.load(CKPT_FMT % seed, allow_pickle=False)
    dns, rng = init_dns(seed)
    rng.bit_generator.state = _rng_unpack(str(z["rng"][0]))
    dns.uh = z["uh"]
    return dns, rng, int(z["steps_done"]), z["frames"]


def g0_roundtrip(log) -> float:
    dns, rng = init_dns(999001)
    for _ in range(30):
        dns.step()
    np.savez_compressed(CKPT_PROBE, uh=dns.uh, steps_done=30,
                        rng=np.array([_rng_pack(rng)]),
                        frames=np.zeros((0, 2, N, N)))
    for _ in range(30):
        dns.step()
    ref = dns.uh.copy()
    z = np.load(CKPT_PROBE, allow_pickle=False)
    dns2, rng2 = init_dns(999001)
    rng2.bit_generator.state = _rng_unpack(str(z["rng"][0]))
    dns2.uh = z["uh"]
    for _ in range(30):
        dns2.step()
    dev = float(np.max(np.abs(dns2.uh - ref)))
    os.remove(CKPT_PROBE)
    log("[P16-P] G0 checkpoint roundtrip: max abs dev = %.3e" % dev)
    return dev


# ------------------------------------------------------- state diagnostics
def state_diag(u: np.ndarray, e_spec: np.ndarray) -> dict:
    """The rng-neutral state block (window rows carry it alongside the
    standard No.8 row block)."""
    out = {}
    kk = np.arange(len(e_spec), dtype=float)
    out["E_large"] = float(np.sum(e_spec[kk <= 3.0]))
    out["U_large"] = math.sqrt(2.0 * float(np.sum(e_spec[kk <= 6.0])))
    ubar = p2.filter_field(u, GH_LARGE)
    sm_b = p2.strain_tensor(ubar)
    s2b = 2.0 * p2.s2_frobenius(sm_b)
    out["S_large"] = float(np.mean(s2b ** 1.5))
    out["kappa_large"] = p2.kappa_s_of_s2(s2b)
    g = p2.gradients(u)
    dux = g[(0, 0)]
    m2 = float(np.mean(dux ** 2))
    out["S_skew"] = float(np.mean(dux ** 3)) / max(m2 ** 1.5, 1e-300)
    om = p2.curl_of(u)
    orm2 = om[0] ** 2 + om[1] ** 2 + om[2] ** 2
    sm = p2.strain_tensor(u)
    s2 = p2.s2_frobenius(sm)
    stretch = (om[0] * (sm[0, 0] * om[0] + sm[0, 1] * om[1] + sm[0, 2] * om[2])
               + om[1] * (sm[1, 0] * om[0] + sm[1, 1] * om[1] + sm[1, 2] * om[2])
               + om[2] * (sm[2, 0] * om[0] + sm[2, 1] * om[1] + sm[2, 2] * om[2]))
    out["stretch"] = float(np.mean(stretch)) / max(
        float(np.mean(orm2)) * math.sqrt(float(np.mean(s2))), 1e-300)
    out["enstrophy"] = float(np.mean(orm2))
    uh = p2.to_spec(u)
    ec = [2.0 * float(np.sum(np.abs(uh[c]) ** 2)) / N ** 6 for c in range(3)]
    tot = sum(ec) or 1.0
    out["e_share"] = [c / tot for c in ec]
    return out


def vort_frame(u: np.ndarray) -> np.ndarray:
    om = p2.curl_of(u)
    orm = np.sqrt(om[0] ** 2 + om[1] ** 2 + om[2] ** 2)
    return np.stack([orm[:, :, N // 2], orm[:, N // 2, :]])


# ------------------------------------------------------------- one stream
def standard_row(dns, u, e_spec) -> dict:
    """The exact No.8 run_stream row block (bitwise-identical formulas)."""
    eps_i = dns.dissipation()
    upr = math.sqrt(2.0 * float(np.sum(e_spec)))
    lam = math.sqrt(15.0 * NU * upr ** 2 / eps_i)
    d = p2.diagnostics(u, GH, DELTA)
    coefN = p2.germano_coefficients(u, GH)
    coefM = p2.m3_coefficients(u)
    ck_fit, slope_free, res_rms = p4.fit_kolmogorov_constant(
        np.arange(len(e_spec), dtype=float), e_spec, 4.0, 9.0, eps=eps_i)
    b0 = d["cs2_apriori"]
    cs_a = 1.0 / (math.pi * (1.5 * CK_PRIOR) ** 0.75
                  * math.sqrt(d["kappa_filt"]))
    cs_b = math.sqrt(max(b0, 0.0))
    return {
        "eps": eps_i, "u_rms": upr, "re_lambda": upr * lam / NU,
        "kappa_raw": d["kappa"], "kappa_filt": d["kappa_filt"],
        "s3_filt": d["s3_filt"], "NG0": d["NG"], "M30": d["M3"],
        "H": d["H"], "N1": coefN["N1"], "M31": coefM["M31"],
        "cs2_routeB": b0, "cs_routeB": cs_b, "cs_routeA_prior": cs_a,
        "csB_over_csA": cs_b / cs_a,
        "ck_fit": ck_fit, "slope_free": slope_free,
        "spectrum": [float(x) for x in e_spec],
    }


def run_stream(seed: int, log, deadline) -> tuple[list, list, int]:
    """Windows A and B of one stream; resumable; returns (rowsA, rowsB, 0)
    when complete. exit via 42 when the budget is exhausted."""
    rows_a, rows_b = [], []
    frames = np.zeros((0, 2, N, N))
    if os.path.exists(ROWS_FMT % seed):
        with open(ROWS_FMT % seed) as fh:
            blk = json.load(fh)
        rows_a, rows_b = blk["rows_a"], blk["rows_b"]
    resumed = False
    if os.path.exists(CKPT_FMT % seed):
        dns, rng, steps_done, frames = load_ckpt(seed)
        resumed = True
        log("[P16-P] stream %d resumed at step %d (A:%d B:%d)"
            % (seed, steps_done, len(rows_a), len(rows_b)))
    else:
        dns, rng = init_dns(seed)
        steps_done = 0
        log("[P16-P] stream %d: fresh start" % seed)

    def save():
        save_ckpt(seed, dns, rng, steps_done,
                  frames if len(frames) else np.zeros((0, 2, N, N)))
        with open(ROWS_FMT % seed, "w") as fh:
            json.dump({"rows_a": rows_a, "rows_b": rows_b}, fh)

    def oob() -> bool:
        return deadline is not None and time.time() > deadline

    def spin_to(target):
        nonlocal steps_done
        while steps_done < target:
            t0 = time.time()
            n_chunk = 40
            for _ in range(n_chunk):
                dns.step()
                steps_done += 1
            log("[P16-P]   stream %d step %5d (%.0f ms/step)"
                % (seed, steps_done, 1000 * (time.time() - t0) / n_chunk))
            save()
            if oob():
                log("[P16-P] BUDGET_EXHAUSTED seed=%d step=%d"
                    % (seed, steps_done))
                return False
        return True

    def window(rows, tag):
        nonlocal steps_done, frames
        start = len(rows)
        for i in range(start, N_SNAPS):
            t0 = time.time()
            for _ in range(STEP_GAP):
                dns.step()
                steps_done += 1
            u = dns.phys()
            e_spec = dns.spectrum()
            row = {"snapshot": i, "window": tag}
            row.update(standard_row(dns, u, e_spec))
            row.update(state_diag(u, e_spec))
            rows.append(row)
            nf = list(frames) if len(frames) else []
            nf.append(vort_frame(u))
            frames = np.array(nf) if nf else frames
            save()
            log("[P16-P]   stream %d %s snap %2d: NG0=%+.4e E_large=%.3e "
                "U_large=%.3f S_skew=%+.3f stretch=%+.4f [%.1f s]"
                % (seed, tag, i, row["NG0"], row["E_large"], row["U_large"],
                   row["S_skew"], row["stretch"], time.time() - t0))
            if oob():
                save()
                log("[P16-P] BUDGET_EXHAUSTED seed=%d %s snap=%d"
                    % (seed, tag, i))
                return False
        return True

    # ---- window A
    if not spin_to(SPINUP):
        return rows_a, rows_b, 42
    if not window(rows_a, "A"):
        return rows_a, rows_b, 42
    # ---- the extension: the SAME trajectory continues +1600 steps
    if not spin_to(SPINUP + EXTENSION):
        return rows_a, rows_b, 42
    # ---- window B
    if not window(rows_b, "B"):
        return rows_a, rows_b, 42
    return rows_a, rows_b, 0


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    budget = None
    args = sys.argv[1:]
    if "--budget" in args:
        budget = float(args[args.index("--budget") + 1])
    os.makedirs(CACHE, exist_ok=True)
    log("[P16-P] Research No.16: the X2 backscatter-state anatomy; "
        "b = %.10f" % B_CONST)

    g0 = g0_roundtrip(log)

    deadline = (time.time() + budget) if budget else None
    results = {}
    for seed in SEEDS:
        rows_a, rows_b, code = run_stream(seed, log, deadline)
        results[str(seed)] = {"rows_a": rows_a, "rows_b": rows_b}
        if code == 42:
            return 42

    # ---- F1: window A vs the pinned No.12 rows
    with open(P12L_PATH) as fh:
        p12 = json.load(fh)
    f1_max = 0.0
    for seed in SEEDS:
        pinned = p12["streams"][str(seed)]["rows"]
        mine = results[str(seed)]["rows_a"]
        for i in range(N_SNAPS):
            for key in ("kappa_filt", "NG0", "s3_filt", "eps", "re_lambda",
                        "N1", "M31", "kappa_raw", "M30", "H"):
                f1_max = max(f1_max, abs(float(pinned[i][key])
                                         - float(mine[i][key])))
    log("[P16-P] F1 trajectory reproduction (3 streams x 24 rows x 10 keys): "
        "max abs dev = %.3e" % f1_max)

    # ---- F3: the window-A classification vs the pinned one
    cls_ok = True
    cls = {}
    for seed in SEEDS:
        mean_a = float(np.mean([r["NG0"]
                                for r in results[str(seed)]["rows_a"]]))
        pinned_mean = p12["stream_summary"][str(seed)]["NG0_mean"]
        same = (mean_a > 0) == (pinned_mean > 0)
        near = abs(mean_a - pinned_mean) <= 1e-12
        cls[str(seed)] = {"window_A_NG0_mean": mean_a,
                          "pinned_NG0_mean": pinned_mean,
                          "same_sign": bool(same), "bitwise": bool(near)}
        cls_ok = cls_ok and same and near
    log("[P16-P] F3 classifier: %s" % cls)

    # ---- F4: the persistence quantities
    persist = {}
    for seed in SEEDS:
        ra, rb = results[str(seed)]["rows_a"], results[str(seed)]["rows_b"]
        fa = float(np.mean([r["NG0"] > 0 for r in ra]))
        fb = float(np.mean([r["NG0"] > 0 for r in rb]))
        persist[str(seed)] = {
            "fwd_fraction_A": fa, "fwd_fraction_B": fb,
            "NG0_mean_A": float(np.mean([r["NG0"] for r in ra])),
            "NG0_mean_B": float(np.mean([r["NG0"] for r in rb])),
            "E_large_A": float(np.mean([r["E_large"] for r in ra])),
            "E_large_B": float(np.mean([r["E_large"] for r in rb])),
            "U_large_A": float(np.mean([r["U_large"] for r in ra])),
            "U_large_B": float(np.mean([r["U_large"] for r in rb])),
            "S_large_A": float(np.mean([r["S_large"] for r in ra])),
            "S_large_B": float(np.mean([r["S_large"] for r in rb])),
            "S_skew_A": float(np.mean([r["S_skew"] for r in ra])),
            "S_skew_B": float(np.mean([r["S_skew"] for r in rb])),
            "stretch_A": float(np.mean([r["stretch"] for r in ra])),
            "stretch_B": float(np.mean([r["stretch"] for r in rb])),
            "re_lambda_A": float(np.mean([r["re_lambda"] for r in ra])),
            "re_lambda_B": float(np.mean([r["re_lambda"] for r in rb])),
            "eps_A": float(np.mean([r["eps"] for r in ra])),
            "eps_B": float(np.mean([r["eps"] for r in rb])),
        }
        log("[P16-P] stream %d: fwd A=%.2f B=%.2f | NG0 A=%+.3e B=%+.3e | "
            "E_large A=%.3f B=%.3f | U_large A=%.3f B=%.3f | S_large "
            "A=%.3e B=%.3e | S_skew A=%+.3f B=%+.3f"
            % (seed, fa, fb, persist[str(seed)]["NG0_mean_A"],
               persist[str(seed)]["NG0_mean_B"], persist[str(seed)]["E_large_A"],
               persist[str(seed)]["E_large_B"], persist[str(seed)]["U_large_A"],
               persist[str(seed)]["U_large_B"], persist[str(seed)]["S_large_A"],
               persist[str(seed)]["S_large_B"], persist[str(seed)]["S_skew_A"],
               persist[str(seed)]["S_skew_B"]))

    # the mechanism contrast: back state vs the forward controls
    back = persist[str(424246)]
    fwd_ctrl = {k: float(np.mean([persist[str(s)][k]
                                  for s in (424242, 424243)]))
                for k in persist["424242"]}
    contrast = {}
    for k in ("E_large", "U_large", "S_large", "S_skew", "stretch",
              "re_lambda", "eps", "NG0_mean"):
        a, f = back[k + "_A"], fwd_ctrl[k + "_A"]
        contrast[k] = {"back_A": a, "forward_A": f,
                       "ratio": (a / f if f else None),
                       "log10_ratio": (math.log10(abs(a / f))
                                       if f and a else None)}
    log("[P16-P] contrast (back vs forward, window A): %s"
        % {k: ("%.2f" % v["ratio"] if v["ratio"] else None)
           for k, v in contrast.items()})

    f2_ok = all(len(results[str(s)]["rows_b"]) == N_SNAPS for s in SEEDS)
    f4_ok = all(math.isfinite(v) for p in persist.values() for v in p.values())

    gate_results = {
        "G0_checkpoint_roundtrip": bool(g0 == 0.0),
        "F1_trajectory_reproduction": bool(f1_max == 0.0),
        "F2_extension_sampled": bool(f2_ok),
        "F3_classifier_consistency": bool(cls_ok),
        "F4_persistence_reported": bool(f4_ok),
    }
    all_pass = all(gate_results.values())
    for k, ok in gate_results.items():
        log("[P16-P] gate %s: %s" % (k, "OK" if ok else "FAIL"))

    # frames for the GIF layer (loaded from the finished checkpoints)
    fr_path = os.path.join(CACHE, "x2_frames.npz")
    fr_blocks = {}
    for seed in SEEDS:
        z = np.load(CKPT_FMT % seed, allow_pickle=False)
        fr_blocks["seed_%d" % seed] = z["frames"]
    np.savez_compressed(fr_path, **fr_blocks)
    log("[P16-P] vorticity frames -> %s" % fr_path)

    protocol = {
        "program": "b-bridge",
        "title": "Research No. 16 - the anatomy of the X2 backscatter "
                 "state: windows, extension, state diagnostics",
        "date": "2026-12-11",
        "constants": {
            "b": B_CONST, "grid": N, "nu": NU, "dt": p4.DT,
            "spinup_steps": SPINUP, "extension_steps": EXTENSION,
            "n_snapshots": N_SNAPS, "step_gap": STEP_GAP,
            "delta_dx": DELTA_DX, "seeds": SEEDS,
        },
        "provenance": {
            "engine": "code/p4_dns_les.py (pinned copy)",
            "row_block": "code/08_multistream_ensemble.py run_stream "
                         "(formulas unchanged)",
            "pinned_rows": "data/p12l_stream_extension.json (F1 reference)",
            "p12l_sha256": sha256_of(P12L_PATH),
            "p2_sha256": sha256_of(P2B_PATH),
            "p4_sha256": sha256_of(P4_PATH),
            "environment": {"python": sys.version.split()[0],
                            "numpy": np.__version__},
        },
        "gates": GATES,
        "gate_results": gate_results,
        "classification": cls,
        "persistence": persist,
        "contrast_back_vs_forward": contrast,
        "finding": {
            "question": "what makes the backscatter state of stream S5 "
                        "(seed 424246) different: large-scale shear, "
                        "initial conditions, or a persistent state?",
            "method": "the same trajectory extended by 1600 steps "
                      "(window B); if the back state is a transient, the "
                      "extended window returns forward; if it persists, "
                      "the state is trajectory-borne (IC + forcing draw)",
            "measured": "see the persistence block: fwd fractions A/B, "
                        "large-scale energy/shear/skewness/stretch "
                        "contrasts (filed, never gated)",
        },
        "snapshot_rows": {s: {"rows_a": results[s]["rows_a"],
                              "rows_b": results[s]["rows_b"]}
                          for s in results},
        "all_pass": bool(all_pass),
        "integrity": {
            "sha256_of_code": sha256_of(os.path.abspath(__file__)),
            "inputs": {"p12l_stream_extension.json": sha256_of(P12L_PATH)},
        },
    }
    out = os.path.join(HERE, "p16p_backtransfer_state.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=1, ensure_ascii=True)
    log("[P16-P] ALL_PASS = %s" % all_pass)
    log("[P16-P] protocol -> %s" % out)
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
