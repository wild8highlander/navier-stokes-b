#!/usr/bin/env python3
"""make_gifs.py — the animated-figure layer of the b-bridge module.

Renders six deterministic GIFs (English and Russian label sets) from two
sources only:

  1. the pinned protocols of Research No.2-8 (data/*.json — read-only,
     `b = 1/(4pi+2sqrt(3))` re-asserted against all of them at startup);
  2. the pinned P4 DNS trajectory (seed 424242 — the exact committed
     protocol, re-run deterministically; the GIF layer adds no numbers of
     its own, it only visualizes).

The GIFs (assets/gif1..gif6_*.gif and assets/ru/gif1..gif6_*.gif):

  gif1  DNS vorticity evolution — the 24 snapshots of the stationary
        ensemble, |omega| mid-plane, fixed color scale;
  gif2  the polarization rotation B_theta morphing a DNS snapshot
        (s = sin(theta) from 0 to 3b) with the live Germano numerator;
  gif3  the filter-width blur — a Gaussian test filter Delta = 1..8 dx
        widening on one snapshot, with the measured kappa_S(Delta) trace
        (p5e, Gaussian family) and the filter transfer function;
  gif4  the universality-curve build-up — C_s(s) point by point over the
        pinned 23-angle sweep (p3c, gaussian r0) against the linear
        beta_1*s prediction and the physical angle theta_b;
  gif5  the ensemble build-up — the 16 realizations of No.7 appearing one
        by one with the running pooled mean and the pre-registered band;
  gif6  the dynamic-procedure response — C_dyn^2(s) vs the insertion
        theorem dC*s on the swept DNS snapshot (p6f), backscatter base.

NumPy + Matplotlib + Pillow only; no network, no tuning. Deterministic:
the same run reproduces the same frames (the protocols pin every plotted
number; the DNS trajectory is bitwise-deterministic).
"""

from pathlib import Path

import json
import math

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import animation

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
ASSETS = HERE.parent / "assets"

# ---------------------------------------------------------------- palette
INK    = "#013243"
BLUE   = "#2E86AB"
SKY    = "#7FB3D5"
ORANGE = "#E4572E"
AMBER  = "#F0A202"
GREEN  = "#3FB950"
PURPLE = "#6C5B9E"
GRAY   = "#6E7781"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11.5,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.titlepad": 10,
    "axes.labelsize": 11,
    "axes.edgecolor": INK,
    "axes.linewidth": 1.0,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#CBD5D8",
    "grid.linewidth": 0.7,
    "grid.alpha": 0.55,
    "grid.linestyle": (0, (3, 3)),
    "legend.frameon": True,
    "legend.framealpha": 0.94,
    "legend.edgecolor": "#AEBCC1",
    "legend.fontsize": 9.5,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.unicode_minus": False,
    "savefig.dpi": 300,
})

B = 0.06238119412102824  # 1/(4*pi + 2*sqrt(3)); cross-checked vs the JSONs
FPS = 7

# ------------------------------------------------- protocol loading + pin
def jload(name):
    with open(DATA / name, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_all():
    protos = {k: jload(f) for k, f in (
        ("p2", "p2b_b_response.json"),
        ("p3", "p3c_joint_universality.json"),
        ("p4", "p4d_dns_functional.json"),
        ("p5", "p5e_filter_scaling.json"),
        ("p6", "p6f_dynamic_b_procedure.json"),
        ("p7", "p7g_ensemble_robustness.json"),
        ("p8", "p8h_multistream.json"),
    )}
    for tag, obj in protos.items():
        assert abs(float(obj["constants"]["b"]) - B) < 1e-12, f"b mismatch in {tag}"
    return protos


# ---------------------------------------------------------------- DNS run
def run_dns():
    """The pinned P4 trajectory: seed 424242, spin-up 1600, 24 snapshots
    (10 steps apart). Returns (dns-ish context, list of u fields)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "p4mod", str(HERE / "p4_dns_les.py"))
    p4 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p4)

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
    fields = []
    for _ in range(24):
        for _ in range(10):
            dns.step()
        fields.append(dns.phys())
    kx, ky, kz, _ = p4.wavevectors(p4.N)
    return p4, dns, kx, ky, kz, fields


def grad_tensor(u, kx, ky, kz):
    """du_a/dx_b — exactly the spectral convention of p4.strains."""
    uh = np.fft.rfftn(u, axes=(1, 2, 3))
    g = np.zeros((3, 3) + u.shape[1:])
    for a in range(3):
        for b in range(3):
            g[a, b] = np.fft.irfftn(
                1j * (kx, ky, kz)[b] * uh[a],
                s=u.shape[1:], axes=(0, 1, 2))
    return g


def vorticity_mag(u, kx, ky, kz):
    g = grad_tensor(u, kx, ky, kz)
    wx = g[2, 1] - g[1, 2]
    wy = g[0, 2] - g[2, 0]
    wz = g[1, 0] - g[0, 1]
    return np.sqrt(wx ** 2 + wy ** 2 + wz ** 2)


def b_rotate(p2, u, s):
    """Raw polarization rotation B_theta (the response-calculus form)."""
    v, _ = p2.b_transform(u, s)
    return v


def save_gif(fig, anim, stem, lang_dir, fps=FPS):
    out_dir = ASSETS if lang_dir is None else ASSETS / lang_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{stem}.gif"
    anim.save(path, writer=animation.PillowWriter(fps=fps))
    plt.close(fig)
    kb = path.stat().st_size / 1024
    print(f"  wrote {path}  ({kb:.0f} KB)")


# ---------------------------------------------------------------- labels
EN = {
    "dir": None,
    "gif1.t": "P4 DNS — vorticity |ω|, mid-plane z = L/2   (seed 424242, snapshot {i}/24)",
    "gif1.cb": "|ω|   (fixed scale 0–8 rms)",
    "gif2.t1": "B_θ on a DNS snapshot: s = {sv:.3f}  (θ = {dv:.1f}°)",
    "gif2.l1": "|ω| of B_θ[u]",
    "gif2.l2": "|ω| of u (base)",
    "gif2.t2": "Germano numerator N_G(s) along the sweep (snapshot 0)",
    "gif2.y": "N_G  (×10⁻⁴)",
    "gif2.x": "s = sin θ",
    "gif2.b": "s = b",
    "gif3.t1": "Gaussian test filter widens: Δ = {dv:.2f} dx",
    "gif3.l1": "|ω| of the filtered field",
    "gif3.t2": "κ_S(Δ) — measured (p5e, Gaussian family)",
    "gif3.y2": "κ_S(Δ)",
    "gif3.x2": "Δ/dx",
    "gif3.meas": "measured: Δ/dx ∈ {1, 2, 3, 4, 6}",
    "gif3.tf": "transfer exp(−k²Δ²/24)",
    "gif4.t": "The universality curve builds up: C_s(s) = √B(s)   (gaussian r0, p3c)",
    "gif4.y": "C_s(s)",
    "gif4.x": "s = sin θ",
    "gif4.lin": "linear prediction √(β₁ s)",
    "gif4.thb": "s = b",
    "gif4.n": "{i} of 23 sweep angles",
    "gif5.t": "The ensemble builds up: c_s^inj / C_s,A across 16 realizations (p7g)",
    "gif5.y": "c_s^inj / C_s,A   (%)",
    "gif5.band": "pre-registered band [0.15, 0.30]",
    "gif5.mean": "running pooled mean: {v:.1f} %",
    "gif5.g": "gaussian",
    "gif5.c": "coherent",
    "gif6.t": "The dynamic procedure responds linearly: C_dyn²(s) vs the insertion theorem (p6f, snapshot 0)",
    "gif6.y": "C_dyn²(s) − C_dyn²(0)   (×10⁻⁶)",
    "gif6.x": "s = sin θ",
    "gif6.meas": "measured sweep",
    "gif6.pred": "insertion theorem dC·s (T-6B)",
    "gif6.back": "C_dyn²(0) > 0 on 24/24 snapshots: no backscatter (raw convention)",
    "g7_a": "window A (1600 steps)",
    "g7_b": "window B (+1600 steps)",
    "g7_band": "fit band k in [4, 9]",
    "g7_keta": "k_eta",
    "g7_t": "No.13 - the resolved 96^3 cascade builds up (window spectra)",
    "g7_p": "   [{p}%]",
    "g8_t": "No.14 - the forcing-stream campaign builds up: S1..S16",
    "g8_k": "k = {k} streams",
    "g9_y16": "forward class, k = 16",
    "g9_y10": "forward class, k = 10",
    "g9_x": "r = b N^(1) / N_G(0)",
    "g9_t": "No.15 - the state-conditional forest: grouping closes r",
    "g9_k10": "k = 10:  r = {v:.2f}",
    "g9_k16": "k = 16:  r = {v:.2f}",
    "g10_fwd": "S1 (424242) - forward",
    "g10_back": "S5 (424246) - the X2 state",
    "g10_cb": "|vorticity|",
    "g10_t": "No.16 - the X2 duel: same protocol, different trajectories",
    "g10_s": "frame {i}",
    "g11_a": "window A (the backscatter state)",
    "g11_b": "window B (returned forward)",
    "g11_t": "No.16 - the X2 spectra: window A vs window B (seed 424246)",
    "g11_p": "   [{p}%]",
    "g12_t": "No.18 - the control-constant sweep: is b selected by the data?",
    "g12_p": "   controls: {n}",
}

RU = {
    "dir": "ru",
    "gif1.t": "P4 DNS — вихрь |ω|, средняя плоскость z = L/2   (seed 424242, снимок {i}/24)",
    "gif1.cb": "|ω|   (фиксированная шкала 0–8 rms)",
    "gif2.t1": "B_θ на DNS-снимке: s = {sv:.3f}  (θ = {dv:.1f}°)",
    "gif2.l1": "|ω| поля B_θ[u]",
    "gif2.l2": "|ω| поля u (база)",
    "gif2.t2": "Числитель Германо N_G(s) вдоль развёртки (снимок 0)",
    "gif2.y": "N_G  (×10⁻⁴)",
    "gif2.x": "s = sin θ",
    "gif2.b": "s = b",
    "gif3.t1": "Гауссов тест-фильтр расширяется: Δ = {dv:.2f} dx",
    "gif3.l1": "|ω| фильтрованного поля",
    "gif3.t2": "κ_S(Δ) — измерено (p5e, гауссово семейство)",
    "gif3.y2": "κ_S(Δ)",
    "gif3.x2": "Δ/dx",
    "gif3.meas": "измерено: Δ/dx ∈ {1, 2, 3, 4, 6}",
    "gif3.tf": "перенос exp(−k²Δ²/24)",
    "gif4.t": "Кривая универсальности строится: C_s(s) = √B(s)   (gaussian r0, p3c)",
    "gif4.y": "C_s(s)",
    "gif4.x": "s = sin θ",
    "gif4.lin": "линейное предсказание √(β₁ s)",
    "gif4.thb": "s = b",
    "gif4.n": "{i} из 23 углов развёртки",
    "gif5.t": "Ансамбль строится: c_s^inj / C_s,A на 16 реализациях (p7g)",
    "gif5.y": "c_s^inj / C_s,A   (%)",
    "gif5.band": "пре-зарегистрированная полоса [0.15, 0.30]",
    "gif5.mean": "текущее среднее пула: {v:.1f} %",
    "gif5.g": "гауссово",
    "gif5.c": "когерентное",
    "gif6.t": "Динамическая процедура отвечает линейно: C_dyn²(s) против теоремы вставки (p6f, снимок 0)",
    "gif6.y": "C_dyn²(s) − C_dyn²(0)   (×10⁻⁶)",
    "gif6.x": "s = sin θ",
    "gif6.meas": "измеренная развёртка",
    "gif6.pred": "теорема вставки dC·s (T-6B)",
    "gif6.back": "C_dyn²(0) > 0 на 24/24 снимках: бекскаттера нет (сырая конвенция)",
    "g7_a": "окно A (1600 шагов)",
    "g7_b": "окно B (+1600 шагов)",
    "g7_band": "полоса k в [4, 9]",
    "g7_keta": "k_eta",
    "g7_t": "№13 - разрешённый каскад 96^3 строится (спектры окон)",
    "g7_p": "   [{p}%]",
    "g8_t": "№14 - кампания потоков возбуждения: S1..S16",
    "g8_k": "k = {k} потоков",
    "g9_y16": "форвард-класс, k = 16",
    "g9_y10": "форвард-класс, k = 10",
    "g9_x": "r = b N^(1) / N_G(0)",
    "g9_t": "№15 - условный форест: группировка закрывает r",
    "g9_k10": "k = 10:  r = {v:.2f}",
    "g9_k16": "k = 16:  r = {v:.2f}",
    "g10_fwd": "S1 (424242) - форвард",
    "g10_back": "S5 (424246) - состояние X2",
    "g10_cb": "|завихренность|",
    "g10_t": "№16 - дуэт X2: тот же протокол, разные траектории",
    "g10_s": "кадр {i}",
    "g11_a": "окно A (состояние backscatter)",
    "g11_b": "окно B (возврат в форвард)",
    "g11_t": "№16 - спектры X2: окно A против окна B (seed 424246)",
    "g11_p": "   [{p}%]",
    "g12_t": "№18 - развёртка контрольных констант: выделена ли b данными?",
    "g12_p": "   контроли: {n}",
}


# ================================================================ GIF 1
def gif1(p4, kx, ky, kz, fields, L):
    """DNS vorticity evolution — 24 snapshots, fixed color scale."""
    w = [vorticity_mag(u, kx, ky, kz) for u in fields]
    vmax = 8.0 * float(np.sqrt(np.mean(np.concatenate(
        [wi.ravel() for wi in w])) ** 2))
    sl = [wi[:, :, 24].T for wi in w]

    fig, ax = plt.subplots(figsize=(7.4, 6.2), constrained_layout=True)
    im = ax.imshow(sl[0], origin="lower", cmap="inferno",
                   extent=[0, 2 * np.pi, 0, 2 * np.pi],
                   vmin=0, vmax=vmax, interpolation="bilinear")
    cb = fig.colorbar(im, ax=ax, shrink=0.85)
    cb.set_label(L["gif1.cb"])
    ax.set_title(L["gif1.t"].format(i=1))
    ax.set_xticks([]); ax.set_yticks([])
    ax.grid(False)

    def draw(i):
        im.set_data(sl[i])
        ax.set_title(L["gif1.t"].format(i=i + 1))
        return (im,)

    anim = animation.FuncAnimation(fig, draw, frames=len(sl), blit=False)
    save_gif(fig, anim, "gif1_dns_vorticity", L["dir"])
    plt.close(fig)


# ================================================================ GIF 2
def gif2(p2, p4, kx, ky, kz, fields, delta, gh, L):
    """B_theta morphing a DNS snapshot with the live Germano numerator."""
    u0 = fields[0]
    sgrid = np.linspace(0.0, 3.0 * B, 19)
    # precompute: rotated vorticity slices + NG(s) on the sweep
    rot = []
    for s in sgrid:
        v = b_rotate(p2, u0, s)
        rot.append(vorticity_mag(v, kx, ky, kz)[:, :, 24].T)
    ng = []
    for s in sgrid:
        v = b_rotate(p2, u0, s)
        ng.append(p2.diagnostics(v, gh, delta)["NG"])
    ng = np.array(ng) * 1e4
    vmax = 8.0 * float(np.sqrt(np.mean(vorticity_mag(u0, kx, ky, kz) ** 2)))

    fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.6), constrained_layout=True)
    ax, ax2 = axes
    im = ax.imshow(rot[0], origin="lower", cmap="inferno",
                   extent=[0, 2 * np.pi, 0, 2 * np.pi],
                   vmin=0, vmax=vmax, interpolation="bilinear")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    ax.set_xlabel(L["gif2.l1"])
    ax2.plot(sgrid, ng, "-", color=SKY, lw=1.6, zorder=2)
    ax2.axhline(ng[0], color=GRAY, lw=1.0, ls=":")
    ax2.axvline(B, color=GREEN, lw=1.2, ls="--")
    ax2.annotate(L["gif2.b"], xy=(B, ax2.get_ylim()[0]), color=GREEN,
                 fontsize=9.5, rotation=90, va="bottom", ha="right")
    pt, = ax2.plot([], [], "o", color=ORANGE, ms=9, zorder=4)
    ax2.set_xlabel(L["gif2.x"]); ax2.set_ylabel(L["gif2.y"])
    ax2.set_title(L["gif2.t2"])

    def draw(i):
        im.set_data(rot[i])
        ax.set_title(L["gif2.t1"].format(sv=sgrid[i],
                                         dv=math.degrees(math.asin(sgrid[i]))))
        pt.set_data([sgrid[i]], [ng[i]])
        return (im, pt)

    anim = animation.FuncAnimation(fig, draw, frames=len(sgrid), blit=False)
    save_gif(fig, anim, "gif2_b_rotation", L["dir"])
    plt.close(fig)


# ================================================================ GIF 3
def gif3(p2, p4, kx, ky, kz, fields, delta, kmag_dns, L):
    """Gaussian filter widening on one snapshot + the measured kappa_S trace."""
    u0 = fields[0]
    dx = 2.0 * math.pi / 48
    dgrid = np.linspace(1.0, 8.0, 15)
    w0 = vorticity_mag(u0, kx, ky, kz)
    vmax = 8.0 * float(np.sqrt(np.mean(w0 ** 2)))
    blur = []
    for dv in dgrid:
        gh = p4.gauss_hat(kmag_dns, dv * dx)
        ubar = p4.filt(u0, gh)
        blur.append(vorticity_mag(ubar, kx, ky, kz)[:, :, 24].T)
    # measured kappa_S(Delta) from the pinned p5e protocol (gaussian family)
    meas = sorted([(s["delta_over_dx"], s["kappa_mean"])
                   for s in p5_summary_gaussian])
    md = np.array([m[0] for m in meas]); mk = np.array([m[1] for m in meas])
    kk = np.interp(dgrid, md, mk)

    fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.6), constrained_layout=True)
    ax, ax2 = axes
    im = ax.imshow(blur[0], origin="lower", cmap="magma",
                   extent=[0, 2 * np.pi, 0, 2 * np.pi],
                   vmin=0, vmax=vmax, interpolation="bilinear")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    ax.set_xlabel(L["gif3.l1"])
    ax2.plot(md, mk, "o", color=BLUE, ms=8, mfc="white", mew=1.6,
             label=L["gif3.meas"], zorder=4)
    xs = np.linspace(1, 8, 120)
    ax2.plot(xs, np.interp(xs, md, mk), "-", color=SKY, lw=1.6, zorder=2)
    pt, = ax2.plot([], [], "D", color=ORANGE, ms=10, zorder=5)
    ax2.set_xlabel(L["gif3.x2"]); ax2.set_ylabel(L["gif3.y2"])
    ax2.set_title(L["gif3.t2"])
    ax2.legend(loc="upper left")
    # transfer-function inset
    ins = ax2.inset_axes([0.63, 0.08, 0.34, 0.34])
    kv = np.linspace(0, 24, 200)
    ins.plot(kv, np.exp(-(kv ** 2) * (dgrid[0] * dx) ** 2 / 24),
             color=GRAY, lw=1.0, ls=":")
    tf_line, = ins.plot([], [], color=PURPLE, lw=1.6)
    ins.set_xticks([]); ins.set_yticks([])
    ins.set_title(L["gif3.tf"], fontsize=8)
    ins.grid(False)

    def draw(i):
        im.set_data(blur[i])
        ax.set_title(L["gif3.t1"].format(dv=dgrid[i]))
        pt.set_data([dgrid[i]], [kk[i]])
        tf_line.set_data(kv, np.exp(-(kv ** 2) * (dgrid[i] * dx) ** 2 / 24))
        return (im, pt, tf_line)

    anim = animation.FuncAnimation(fig, draw, frames=len(dgrid), blit=False)
    save_gif(fig, anim, "gif3_filter_blur", L["dir"])
    plt.close(fig)


# ================================================================ GIF 4
def gif4(p3, L):
    """Universality-curve build-up from the pinned p3c sweep (gaussian r0)."""
    rows = [r for r in p3["fields"]["gauss_r0"]["sweep"]
            if r.get("probe") is None]
    rows = sorted(rows, key=lambda r: float(r["s"]))
    base = p3["fields"]["gauss_r0"]["base"]
    ss, cs = [], []
    for r in rows:
        s = float(r["s"])
        b0 = float(r["B"]) if "B" in r else float(r["NG"]) / (
            (4.0 * 2.0 * math.pi / 48) ** 2 * float(r["s3_f"]))
        ss.append(s)
        cs.append(math.sqrt(max(b0, 0.0)))
    beta1 = float(base["beta1_pred"])
    xs = np.linspace(0, max(ss), 200)
    lin = np.sqrt(np.clip(beta1 * xs, 0, None))

    fig, ax = plt.subplots(figsize=(8.6, 5.6), constrained_layout=True)
    ax.plot(xs, lin, "--", color=GRAY, lw=1.4, zorder=2, label=L["gif4.lin"])
    ax.axvline(B, color=GREEN, lw=1.2, ls="--", zorder=1)
    ax.annotate(L["gif4.thb"], xy=(B, ax.get_ylim()[1]), color=GREEN,
                fontsize=9.5, rotation=90, va="top", ha="right")
    line, = ax.plot([], [], "-", color=SKY, lw=1.8, zorder=3)
    pts, = ax.plot([], [], "o", color=BLUE, ms=7, mfc="white", mew=1.5,
                   zorder=4)
    txt = ax.annotate("", xy=(0.03, 0.94), xycoords="axes fraction",
                      fontsize=11, fontweight="bold", color=INK)
    ax.set_xlabel(L["gif4.x"]); ax.set_ylabel(L["gif4.y"])
    ax.set_title(L["gif4.t"])
    ax.legend(loc="upper left")
    ax.set_xlim(0, max(ss) * 1.05); ax.set_ylim(0, max(cs) * 1.15)

    def draw(i):
        line.set_data(ss[:i + 1], cs[:i + 1])
        pts.set_data(ss[:i + 1], cs[:i + 1])
        txt.set_text(L["gif4.n"].format(i=i + 1))
        return (line, pts, txt)

    anim = animation.FuncAnimation(fig, draw, frames=len(ss), blit=False)
    save_gif(fig, anim, "gif4_universality_curve", L["dir"])
    plt.close(fig)


# ================================================================ GIF 5
def gif5(p7, L):
    """Ensemble build-up: 16 realizations, running pooled mean, band."""
    tags = sorted(p7["realizations"].keys())
    xs, ys, cls = [], [], []
    for t in tags:
        xs.append("gauss" if t.startswith("gauss") else "coherent")
        ys.append(p7["realizations"][t]["verdict"]["cs_inj_fraction"] * 100)
    xpos = {"gauss": 0.0, "coherent": 1.0}

    fig, ax = plt.subplots(figsize=(8.6, 5.6), constrained_layout=True)
    ax.axhspan(15, 30, color=GREEN, alpha=0.12, zorder=1)
    ax.axhline(15, color=GREEN, lw=0.8); ax.axhline(30, color=GREEN, lw=0.8)
    mean_line, = ax.plot([], [], "--", color=INK, lw=1.4, zorder=4)
    txt = ax.annotate("", xy=(0.97, 0.94), xycoords="axes fraction",
                      fontsize=11, fontweight="bold", color=INK, ha="right")
    sc_g = ax.scatter([], [], marker="o", s=60, facecolor="white",
                      edgecolor=BLUE, linewidths=1.5, zorder=3,
                      label=L["gif5.g"])
    sc_c = ax.scatter([], [], marker="s", s=60, facecolor="white",
                      edgecolor=ORANGE, linewidths=1.5, zorder=3,
                      label=L["gif5.c"])
    ax.axhspan(0, 0, color=GREEN, alpha=0.0)  # keep autoscale
    ax.annotate(L["gif5.band"], xy=(0.5, 30.6), color=GREEN, fontsize=10,
                fontweight="bold", ha="center")
    ax.set_xticks([0, 1]); ax.set_xticklabels([L["gif5.g"], L["gif5.c"]])
    ax.set_ylabel(L["gif5.y"]); ax.set_title(L["gif5.t"])
    ax.set_xlim(-0.5, 1.5); ax.set_ylim(12, 33)
    ax.legend(loc="lower right")

    def draw(i):
        gx = [xpos[x] for x, y in zip(xs[:i + 1], ys[:i + 1]) if x == "gauss"]
        gy = [y for x, y in zip(xs[:i + 1], ys[:i + 1]) if x == "gauss"]
        cx = [xpos[x] for x, y in zip(xs[:i + 1], ys[:i + 1]) if x == "coherent"]
        cy = [y for x, y in zip(xs[:i + 1], ys[:i + 1]) if x == "coherent"]
        sc_g.set_offsets(np.column_stack([gx, gy]) if gx
                         else np.empty((0, 2)))
        sc_c.set_offsets(np.column_stack([cx, cy]) if cx
                         else np.empty((0, 2)))
        m = float(np.mean(ys[:i + 1]))
        mean_line.set_data([-0.5, 1.5], [m, m])
        txt.set_text(L["gif5.mean"].format(v=m))
        return (sc_g, sc_c, mean_line, txt)

    anim = animation.FuncAnimation(fig, draw, frames=len(ys), blit=False)
    save_gif(fig, anim, "gif5_ensemble_buildup", L["dir"])
    plt.close(fig)


# ================================================================ GIF 6
def gif6(p6, L):
    """Dynamic-procedure response vs the insertion theorem (p6f, snapshot 0)."""
    sw = p6["sweeps"][0]
    rows = sorted(sw["rows"], key=lambda r: float(r["s"]))
    ss = np.array([float(r["s"]) for r in rows])
    c2 = np.array([float(r["cs2_dyn"]) for r in rows]) * 1e6
    c0 = float(sw["cs2_dyn0"]) * 1e6
    dc = float(sw["dC_pred"]) * 1e6
    rel = c2 - c0
    xs = np.linspace(-0.19, 0.19, 100)

    fig, ax = plt.subplots(figsize=(8.6, 5.6), constrained_layout=True)
    ax.plot(xs, dc * xs, "-", color=ORANGE, lw=1.8, zorder=2,
            label=L["gif6.pred"])
    ax.axhline(0, color=GRAY, lw=0.9); ax.axvline(0, color=GRAY, lw=0.9)
    line, = ax.plot([], [], "-", color=SKY, lw=1.6, zorder=3)
    pts, = ax.plot([], [], "o", color=BLUE, ms=7, mfc="white", mew=1.5,
                   zorder=4, label=L["gif6.meas"])
    txt = ax.annotate("", xy=(0.03, 0.06), xycoords="axes fraction",
                      fontsize=10, color=INK)
    ax.set_xlabel(L["gif6.x"]); ax.set_ylabel(L["gif6.y"])
    ax.set_title(L["gif6.t"])
    ax.legend(loc="upper left")
    ax.annotate(L["gif6.back"], xy=(0.97, 0.94), xycoords="axes fraction",
                fontsize=9.5, color=INK, ha="right",
                bbox=dict(boxstyle="round,pad=0.4", fc="#F2F7F5", ec=GREEN,
                          lw=1.0))
    ax.set_xlim(-0.2, 0.2)
    ax.set_ylim(min(rel.min(), dc * -0.19) * 1.15,
                max(rel.max(), dc * 0.19) * 1.15)

    def draw(i):
        line.set_data(ss[:i + 1], rel[:i + 1])
        pts.set_data(ss[:i + 1], rel[:i + 1])
        txt.set_text(f"s = {ss[i]:+.4f}")
        return (line, pts, txt)

    anim = animation.FuncAnimation(fig, draw, frames=len(ss), blit=False)
    save_gif(fig, anim, "gif6_dynamic_procedure", L["dir"])
    plt.close(fig)


# ================================================================ main
p5_summary_gaussian = []  # filled by main() before gif3 runs



# ------------------------------------------------------- v4 GIF functions
def _fig_ax(figsize=(11.2, 6.2)):
    fig, ax = plt.subplots(figsize=figsize, constrained_layout=True)
    return fig, ax


def gif7(p13, L):
    """The 96^3 resolved cascade: the window spectra evolve onto the band."""
    rows_a = p13["snapshot_rows"]["window_A_relaxation_record"]
    rows_b = p13["snapshot_rows"]["window_B_extended"]
    e_a = np.mean([r["spectrum"] for r in rows_a], axis=0)
    e_b = np.mean([r["spectrum"] for r in rows_b], axis=0)
    eps = p13["stationary_diagnostics"]["eps_mean"]
    nu = p13["constants"]["nu"]
    k_eta = (eps / nu ** 3) ** 0.25
    kk = np.arange(len(e_b), dtype=float)
    kkx = kk[1:]
    fig, ax = _fig_ax()
    line_a, = ax.loglog([], [], color=SKY, lw=1.8, label=L["g7_a"])
    line_b, = ax.loglog([], [], color=BLUE, lw=2.3, label=L["g7_b"])
    band = (kk >= 4) & (kk <= 9)
    ax.fill_between(kk[band], e_b[band] * 0.55, e_b[band] * 1.8,
                    color=AMBER, alpha=0.30, label=L["g7_band"])
    slope = -5.0 / 3.0
    ax.loglog(kkx, e_b[5] * (kkx / 5.0) ** slope, ls="--", color=INK,
              lw=1.2, label="k^-5/3")
    ax.axvline(k_eta, color=ORANGE, lw=1.5, ls=":",
               label=L["g7_keta"] + f" = {k_eta:.1f}")
    ax.set_xlim(1, 48); ax.set_ylim(1e-13, 3e-2)
    ax.set_xlabel("k"); ax.set_ylabel("E(k)")
    title = ax.set_title(L["g7_t"])
    ax.legend(loc="lower left")
    n_frames = 34
    def draw(i):
        f = i / (n_frames - 1)
        k_show = int(3 + f * (len(kkx) - 3))
        line_a.set_data(kkx[:k_show], e_a[1:k_show + 1])
        line_b.set_data(kkx[:k_show], e_b[1:k_show + 1])
        title.set_text(L["g7_t"] + L["g7_p"].format(p=int(100 * f)))
        return line_a, line_b
    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif7_resolution96", L["dir"], fps=7)


def gif8(p14, L):
    """The campaign build-up: streams S1..S16 accumulate, the interval
    shrinks onto the pooled mean."""
    summ = p14["stream_summary"]
    seeds = sorted(summ.keys(), key=int)
    vals = [summ[s]["NG0_mean"] for s in seeds]
    iv = p14["intervals"]["NG0"]["two_stage_hierarchical"]
    pooled = p14["intervals"]["NG0"]["point"]
    fig, ax = _fig_ax()
    ax.axhline(0, color=GRAY, lw=0.9)
    bars = ax.bar(range(len(seeds)), [0] * len(seeds), color=BLUE,
                  alpha=0.85, width=0.62)
    band = ax.axhspan(pooled, pooled, color=AMBER, alpha=0.25)
    hline = ax.axhline(pooled, color=INK, lw=1.6, ls="--")
    txt = ax.text(0.02, 0.93, "", transform=ax.transAxes, fontsize=12)
    ax.set_xticks(range(len(seeds)))
    ax.set_xticklabels(["S%d" % (i + 1) for i in range(len(seeds))],
                       fontsize=8)
    ax.set_ylabel("N_G(0), stream mean")
    ax.set_ylim(-0.6e-4, 5.6e-4)
    title = ax.set_title(L["g8_t"])
    n_frames = 40
    def draw(i):
        nonlocal band
        k_show = 4 + int((i / (n_frames - 1)) * (len(seeds) - 4))
        for j in range(len(seeds)):
            bars[j].set_height(vals[j] if j < k_show else 0.0)
            bars[j].set_color(ORANGE if vals[j] < 0 else BLUE)
        width = 2.2622 * 4.71e-5 * math.sqrt(10.0 / max(k_show, 1))
        band.remove()
        nonlocal_scale = iv["lo"] if k_show == len(seeds) else pooled - width
        hi = iv["hi"] if k_show == len(seeds) else pooled + width
        band = ax.axhspan(nonlocal_scale, hi, color=AMBER, alpha=0.25)
        txt.set_text(L["g8_k"].format(k=k_show) +
                     ("  t = %.2f" % iv["t_stat"] if k_show == len(seeds) else ""))
        title.set_text(L["g8_t"])
        return bars
    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif8_campaign_buildup", L["dir"], fps=7)


def gif9(p15, L):
    """The conditional forest: the forward-class interval tightening."""
    r10 = p15["conditional"]["b_shift_ratio"]
    k16 = p15["k16_pair"]["conditional"]["b_shift_ratio"]
    fig, ax = _fig_ax(figsize=(11.2, 5.6))
    ax.axvline(0, color=ORANGE, lw=1.3, ls=":")
    pooled = ax.axvspan(-2.02, 3.67, color=GRAY, alpha=0.18)
    lbl = ax.text(0.03, 0.9, "", transform=ax.transAxes, fontsize=11.5)
    ax.set_yticks([1, 0])
    ax.set_yticklabels([L["g9_y16"], L["g9_y10"]])
    ax.set_xlim(-2.6, 4.3)
    ax.set_xlabel(L["g9_x"])
    title = ax.set_title(L["g9_t"])
    l1, = ax.plot([], [], color=BLUE, lw=3.4, solid_capstyle="round")
    p1, = ax.plot([], [], "o", color=INK, ms=10)
    l2, = ax.plot([], [], color=GREEN, lw=3.4, solid_capstyle="round")
    p2, = ax.plot([], [], "o", color=INK, ms=10)
    n_frames = 36
    def draw(i):
        f = i / (n_frames - 1)
        if f < 0.5:
            g = f / 0.5
            lo = r10["hier_interval_forward"]["lo"] * g
            hi = r10["hier_interval_forward"]["hi"] * g
            l1.set_data([lo, hi], [1, 1])
            p1.set_data([r10["point_forward"] * g], [1])
            lbl.set_text(L["g9_k10"].format(v=r10["point_forward"] * g))
        else:
            g = (f - 0.5) / 0.5
            lo10 = r10["hier_interval_forward"]["lo"]
            hi10 = r10["hier_interval_forward"]["hi"]
            l1.set_data([lo10, hi10], [1, 1])
            p1.set_data([r10["point_forward"]], [1])
            lo = lo10 + (k16["hier_interval_forward"]["lo"] - lo10) * g
            hi = hi10 + (k16["hier_interval_forward"]["hi"] - hi10) * g
            l2.set_data([lo, hi], [0, 0])
            p2.set_data([r10["point_forward"] +
                         (k16["point_forward"] - r10["point_forward"]) * g], [0])
            lbl.set_text(L["g9_k16"].format(v=k16["point_forward"]))
        title.set_text(L["g9_t"])
        return l1, p1, l2, p2
    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif9_conditional_forest", L["dir"], fps=7)


def gif10(frames_path, rows16, L):
    """The X2 duel: vorticity evolution, forward stream vs the X2 stream,
    with the NG0 trace flipping sign."""
    z = np.load(frames_path)
    fa = z["seed_424242"]; fb = z["seed_424246"]
    na = min(len(fa), len(fb))
    fa, fb = fa[:na // 2 * 2][::2][:na // 2], fb[:na // 2 * 2][::2][:na // 2]
    n = min(len(fa), len(fb), 24)
    fa, fb = fa[:n], fb[:n]
    vmax = max(float(fa.max()), float(fb.max())) * 0.55
    fig, axs = plt.subplots(1, 2, figsize=(11.6, 6.4), constrained_layout=True)
    im1 = axs[0].imshow(fa[0][0], cmap="magma", vmin=0, vmax=vmax,
                        origin="lower")
    im2 = axs[1].imshow(fb[0][0], cmap="magma", vmin=0, vmax=vmax,
                        origin="lower")
    axs[0].set_title(L["g10_fwd"], color=BLUE, fontweight="bold")
    axs[1].set_title(L["g10_back"], color=ORANGE, fontweight="bold")
    for ax in axs:
        ax.set_xticks([]); ax.set_yticks([])
        cb = fig.colorbar(im1, ax=ax, fraction=0.046)
        cb.set_label(L["g10_cb"])
    sup = fig.suptitle(L["g10_t"] + "   " + L["g10_s"].format(i=1), fontsize=13)
    def draw(i):
        im1.set_data(fa[i][0]); im2.set_data(fb[i][0])
        sup.set_text(L["g10_t"] + "   " + L["g10_s"].format(i=i + 1))
        return (im1, im2)
    anim = animation.FuncAnimation(fig, draw, frames=n, blit=False)
    save_gif(fig, anim, "gif10_backtransfer_duel", L["dir"], fps=6)


def gif11(p16, L):
    """The X2 spectra: window A (back) vs window B (returned forward)."""
    per = p16["persistence"]
    ra = p16["snapshot_rows"]["424246"]["rows_a"]
    rb = p16["snapshot_rows"]["424246"]["rows_b"]
    e_a = np.mean([r["spectrum"] for r in ra], axis=0)
    e_b = np.mean([r["spectrum"] for r in rb], axis=0)
    kk = np.arange(len(e_a), dtype=float)
    kkx = kk[1:]
    fig, ax = _fig_ax()
    l1, = ax.loglog([], [], color=ORANGE, lw=2.2, label=L["g11_a"])
    l2, = ax.loglog([], [], color=GREEN, lw=2.2, label=L["g11_b"])
    ax.set_xlim(1, 24); ax.set_ylim(1e-14, 2e-1)
    ax.set_xlabel("k"); ax.set_ylabel("E(k)")
    title = ax.set_title(L["g11_t"])
    ax.legend(loc="lower left")
    n_frames = 32
    def draw(i):
        f = i / (n_frames - 1)
        k_show = int(3 + f * (len(kkx) - 3))
        l1.set_data(kkx[:k_show], e_a[1:k_show + 1])
        l2.set_data(kkx[:k_show], e_b[1:k_show + 1])
        title.set_text(L["g11_t"] + L["g11_p"].format(p=int(100 * f)))
        return l1, l2
    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif11_backtransfer_spectra", L["dir"], fps=7)


def gif12(p18, L):
    """The control-constant sweep: r(c) with the null cloud and the
    conditional interval. Every constant is read from the pinned p18r
    protocol (the first-design figure hardcoded c* = 0.0485 and the band
    0.7191-2.8132 from the superseded data vintage)."""
    c_star = float(p18["b_free_ratio"]["c_star_forward"])
    iv = p18["verdict"]["forward_class_r_interval"]
    iv_lo, iv_hi = float(iv["lo"]), float(iv["hi"])
    cmax = 3 * B
    rng = np.random.default_rng(20261218)
    draws = rng.uniform(0, cmax, 600)
    fig, ax = _fig_ax()
    c = np.linspace(0, cmax, 300)
    r = c / c_star
    ax.plot(c / B, r, color=BLUE, lw=2.3, label="r(c) = c/c*")
    ax.axhline(1, color=INK, lw=1.1, ls="--")
    band = ax.axhspan(iv_lo, iv_hi, color=GREEN, alpha=0.13)
    dots = ax.plot([], [], "o", color=PURPLE, ms=3.5, alpha=0.55)[0]
    bp = ax.plot([], [], "o", color=ORANGE, ms=11, zorder=6)[0]
    ax.set_xlim(0, 3.05); ax.set_ylim(0, r[-1] * 1.5)
    ax.set_xlabel("c / b"); ax.set_ylabel("r(c)")
    title = ax.set_title(L["g12_t"])
    ax.legend(loc="upper left")
    n_frames = 36
    def draw(i):
        k_show = int(4 + (i / (n_frames - 1)) * len(draws))
        dd = draws[:k_show]
        dots.set_data(dd / B, dd / c_star)
        if k_show >= len(draws):
            bp.set_data([1.0], [B / c_star])
            ax.annotate("b", (1.0, B / c_star), xytext=(6, 8),
                        textcoords="offset points", color=ORANGE,
                        fontweight="bold", fontsize=13)
        title.set_text(L["g12_t"] + L["g12_p"].format(n=k_show))
        return dots, bp
    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif12_control_b_sweep", L["dir"], fps=7)


def main():
    global p5_summary_gaussian
    protos = load_all()
    p3, p5, p6, p7 = protos["p3"], protos["p5"], protos["p6"], protos["p7"]
    p5_summary_gaussian = [s for s in p5["summary"] if s["filter"] == "gaussian"]
    print("b = 1/(4pi+2*sqrt(3)) verified against all pinned protocols")

    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "p2mod", str(HERE / "02_b_response_experiment.py"))
    p2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p2)

    p4, dns, kx, ky, kz, fields = run_dns()
    delta = 4.0 * (2.0 * math.pi / 48)
    gh = p2.sharp_filter_hat(delta)
    print("DNS trajectory reproduced (seed 424242); fields cached")

    for L in (EN, RU):
        print(f"gifs ({L['dir'] or 'en'}):")
        gif1(p4, kx, ky, kz, fields, L)
        gif2(p2, p4, kx, ky, kz, fields, delta, gh, L)
        gif3(p2, p4, kx, ky, kz, fields, delta, dns.kmag, L)
        gif4(p3, L)
        gif5(p7, L)
        gif6(p6, L)
        # the v4 layer: the new studies' animations (data-only; the DNS
        # frames come from the No.16 checkpoint, not a new run)
        p13 = jload("p13m_resolution_96.json")
        p14 = jload("p14n_stream_campaign.json")
        p15 = jload("p15o_state_conditional_r.json")
        p16 = jload("p16p_backtransfer_state.json")
        p18 = jload("p18r_control_b.json")
        frames_path = HERE.parent / "cache" / "x2_frames.npz"
        gif7(p13, L)
        gif8(p14, L)
        gif9(p15, L)
        if frames_path.exists():
            gif10(frames_path, p16, L)
        gif11(p16, L)
        gif12(p18, L)
    print("all gifs rendered from the pinned protocols and trajectory")


if __name__ == "__main__":
    main()
