"""bb_core - the calculation core of the b-bridge program.

Single source of truth for every closed form the program quotes:

  * the geometric constant b = 1/(4 pi + 2 sqrt 3) and the physical angle
    theta_b = arcsin(b);
  * the kappa_S-corrected master relation
        C_s = 1/(pi (3 C_K/2)^{3/4} sqrt(kappa_S))
    for the sharp, Gaussian and box filter families;
  * the two routes: Route A (Lilly flux, amplitude statistics) and Route B
    (Germano a priori, signed third-order correlation), their agreement
    gap and the C_K-implied value;
  * the two-route universality curve C_s(s) = sqrt(B(s)),
    C_K(s) = (2/3)[pi^2 kappa_S(s) B(s)]^{-2/3} and the balance angle;
  * the dynamic Germano-Lilly insertion dC = (A1 D - A D1)/D^2;
  * the inferential apparatus of Research No. 10 (two-stage interval,
    cluster bootstrap, ANOVA decomposition).

The module is import-safe (numpy + math only) and never mutates the
repository: it only reads the pinned protocols when asked to.
"""
from __future__ import annotations

import hashlib
import json
import math
import os

import numpy as np

# ---------------------------------------------------------------------------
# constants
# ---------------------------------------------------------------------------
B_CONST = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
THETA_B = math.asin(B_CONST)
GAMMA_23 = 1.3541179394264005
CK_SREENIVASAN = 1.50
CK_LHDIA = 1.52
CK_DIA = 1.77
CS_LILLY = 0.17326
CK_PRIOR = 1.50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CODE = os.path.join(ROOT, "code")
DATA = os.path.join(ROOT, "data")


# ---------------------------------------------------------------------------
# moment closure: kappa_S
# ---------------------------------------------------------------------------
def kappa_s_gaussian() -> float:
    """Exact kappa_S of a Gaussian incompressible isotropic field.

    kappa_S = <|S|^3> / <|S|^2>^{3/2} = 2^{3/2} Gamma(4) / (Gamma(5/2) 5^{3/2}).
    """
    return 2.0 ** 1.5 * math.gamma(4.0) / (math.gamma(2.5) * 5.0 ** 1.5)


def kappa_s_of_field(s2: np.ndarray) -> float:
    """kappa_S from the strain energy density |S|^2 (any shape)."""
    s2 = np.asarray(s2, dtype=float)
    return float(np.mean(s2 ** 1.5) / np.mean(s2) ** 1.5)


# ---------------------------------------------------------------------------
# the master relation (the hub of the program)
# ---------------------------------------------------------------------------
def master_cs(ck: float = CK_PRIOR, kappa_s: float = 1.0,
              filter_type: str = "sharp") -> float:
    """The kappa_S-corrected master relation C_s(C_K, kappa_S).

    sharp    : C_s = 1/(pi (3 C_K/2)^{3/4} sqrt(kappa_S))
    gaussian : C_s = (C_K Gamma(2/3) 12^{2/3})^{-3/4} / sqrt(kappa_S)
    box      : C_s = val^{-3/4} / sqrt(kappa_S), val from the sinc^2 quadrature
    """
    if filter_type == "sharp":
        base = 1.0 / (math.pi * (1.5 * ck) ** 0.75)
    elif filter_type == "gaussian":
        base = (ck * GAMMA_23 * 12.0 ** (2.0 / 3.0)) ** -0.75
    elif filter_type == "box":
        chi = np.linspace(1e-9, 200.0, 200_000)
        sinc = np.sinc(chi / (2.0 * math.pi))
        val = 2.0 * ck * float(np.trapezoid(chi ** (1.0 / 3.0) * sinc ** 2, chi))
        base = val ** -0.75
    else:
        raise ValueError(f"unknown filter_type: {filter_type}")
    return base / math.sqrt(kappa_s)


def lilly_cs(ck: float = CK_PRIOR, filter_type: str = "sharp") -> float:
    """The un-closed master relation (kappa_S = 1) - the historic value."""
    return master_cs(ck, 1.0, filter_type)


# ---------------------------------------------------------------------------
# the two routes
# ---------------------------------------------------------------------------
def route_a_cs2(ck: float = CK_PRIOR, kappa_s: float = 1.0) -> float:
    """Route A (Lilly flux): C_s^2 = 1/(pi^2 (3 C_K/2)^{3/2} kappa_S)."""
    return 1.0 / (math.pi ** 2 * (1.5 * ck) ** 1.5 * kappa_s)


def route_a_cs(ck: float = CK_PRIOR, kappa_s: float = 1.0) -> float:
    return math.sqrt(route_a_cs2(ck, kappa_s))


def route_b_cs2(n_germano: float, delta: float, s3_filt: float) -> float:
    """Route B (Germano a priori): C_s^2 = N_G / (Delta^2 <|Sbar|^3>)."""
    if s3_filt <= 0:
        return float("nan")
    return n_germano / (delta ** 2 * s3_filt)


def route_b_cs(n_germano: float, delta: float, s3_filt: float) -> float:
    return math.sqrt(max(route_b_cs2(n_germano, delta, s3_filt), 0.0))


def ck_implied(kappa_s: float, cs2_route_b: float) -> float:
    """The universality-curve inverse: C_K from (kappa_S, B(s))."""
    if cs2_route_b <= 0:
        return float("nan")
    return (2.0 / 3.0) * (math.pi ** 2 * kappa_s * cs2_route_b) ** (-2.0 / 3.0)


def route_share(cs2_b: float, cs2_a: float) -> float:
    """Route-B share of the Route-A value (the two-route gap)."""
    if cs2_a <= 0:
        return float("nan")
    return math.sqrt(max(cs2_b, 0.0)) / math.sqrt(cs2_a)


def b_shift_ratio(n1: float, n_germano: float) -> float:
    """r = b * N^(1) / N_G(0) - the coherence-channel size."""
    if n_germano == 0:
        return float("nan")
    return B_CONST * n1 / n_germano


def cs2_shift_from_b(n1: float, delta: float, s3_filt: float) -> float:
    """The O(b) shift of C_s^2: b*N^(1)/(Delta^2 <|Sbar|^3>)."""
    if s3_filt <= 0:
        return float("nan")
    return B_CONST * n1 / (delta ** 2 * s3_filt)


# ---------------------------------------------------------------------------
# the two-route universality curve
# ---------------------------------------------------------------------------
def two_route_curve(s: np.ndarray, b0: float, beta1: float,
                    kappa_s: float = 1.1418394,
                    kappa_odd: float = 0.0,
                    kappa_even: float = 0.0) -> dict:
    """C_s(s), C_K(s) along the coherence angle.

    B(s) = b0 + beta1 * s  (the measured odd response of the Route-B
    amplitude, C_s = sqrt(B)), and
        C_K(s) = (2/3)[pi^2 kappa_S(s) B(s)]^{-2/3},
    with kappa_S(s) = kappa_s + kappa_odd*s + kappa_even*s^2 (the even
    channel is the O(b^2) shielded part).
    """
    s = np.asarray(s, dtype=float)
    B = b0 + beta1 * s
    Bc = np.where(B > 0, B, np.nan)
    kap = kappa_s + kappa_odd * s + kappa_even * s ** 2
    with np.errstate(invalid="ignore", divide="ignore"):
        cs = np.sqrt(np.where(B > 0, B, np.nan))
        ck = (2.0 / 3.0) * (math.pi ** 2 * kap * B) ** (-2.0 / 3.0)
    return {"s": s, "B": B, "cs_routeB": cs, "ck_implied": ck,
            "kappa_s": kap, "cs_routeA": route_a_cs(CK_PRIOR, kap)}


def balance_angle(b0: float, beta1: float, kappa_s: float = 1.1418394,
                  s_max: float = 2.0, n: int = 20001) -> float:
    """s* solving B(s*) = A(C_K = 1.5, kappa_S(s*)) - the balance angle."""
    s = np.linspace(0.0, s_max, n)
    B = b0 + beta1 * s
    with np.errstate(invalid="ignore", divide="ignore"):
        A = 1.0 / (math.pi ** 2 * (1.5 * CK_PRIOR) ** 1.5 * kappa_s)
    diff = B - A
    sign = np.sign(diff)
    idx = np.where(np.diff(sign) != 0)[0]
    if idx.size == 0:
        return float("nan")
    i = int(idx[0])
    d0, d1 = diff[i], diff[i + 1]
    if d1 == d0:
        return float(s[i])
    return float(s[i] - d0 * (s[i + 1] - s[i]) / (d1 - d0))


# ---------------------------------------------------------------------------
# the dynamic Germano-Lilly constant and its b-insertion
# ---------------------------------------------------------------------------
def dynamic_cs2(a_lm: float, d_mm: float) -> float:
    """C_dyn^2 = <L M> / <M M>."""
    if d_mm == 0:
        return float("nan")
    return a_lm / d_mm


def dynamic_insertion(a1: float, d1: float, a_lm: float, d_mm: float) -> float:
    """dC = (A1 D - A D1)/D^2 - the exact O(s) response (theorem T-6B)."""
    if d_mm == 0:
        return float("nan")
    return (a1 * d_mm - a_lm * d1) / d_mm ** 2


# ---------------------------------------------------------------------------
# inferential apparatus (Research No. 10)
# ---------------------------------------------------------------------------
def t_quantile_975(df: int) -> float:
    """Two-sided 95 % Student-t quantile (closed form for df = 1, 2, 3)."""
    if df == 1:
        return math.tan(0.5 * math.pi * 0.95)
    if df == 2:
        return 2.0 / math.sqrt(3.0) * math.sqrt((0.95 * 2.0 - 1.0) / (1.0 - 0.95))

    def cdf3(t):
        x = t / math.sqrt(3.0)
        return 0.5 + (1.0 / math.pi) * (math.atan(x) + x / (1.0 + x * x))
    lo, hi = 0.0, 20.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if cdf3(mid) < 0.975:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def two_stage_interval(mean: float, se: float, df: int) -> dict:
    """The two-stage (ANOVA) interval with Student-t(df = k - 1)."""
    tcrit = t_quantile_975(df)
    half = tcrit * se
    return {"lo": mean - half, "hi": mean + half, "width": 2 * half,
            "se": se, "t_crit": tcrit, "df": df,
            "t_stat": (mean / se) if se > 0 else float("inf"),
            "excludes_zero": bool(abs(mean) > half)}


def anova_decomposition(streams: list[np.ndarray]) -> dict:
    """Two-level decomposition of a balanced design (k streams x n rows)."""
    k = len(streams)
    n = len(streams[0])
    m = np.array([float(np.mean(s)) for s in streams])
    v = np.array([float(np.var(s, ddof=1)) for s in streams])
    mbar = float(np.mean(m))
    ss_between = n * float(np.sum((m - mbar) ** 2))
    ss_within = float(np.sum((n - 1) * v))
    pooled = np.concatenate(streams)
    ss_total_direct = float(np.sum((pooled - mbar) ** 2))
    s2_between = ss_between / (k - 1)
    s2_within = ss_within / (k * (n - 1))
    var_mean = s2_between / n + s2_within / (k * n)
    return {"stream_means": m.tolist(), "grand_mean": mbar,
            "ss_between": ss_between, "ss_within": ss_within,
            "ss_total": ss_between + ss_within,
            "rel_dev": abs((ss_between + ss_within) - ss_total_direct)
            / (ss_total_direct if ss_total_direct else 1.0),
            "s2_between": s2_between, "s2_within": s2_within,
            "var_mean": var_mean, "se_mean": math.sqrt(var_mean)
            if var_mean > 0 else 0.0,
            "eta2_between": ss_between / (ss_between + ss_within)
            if (ss_between + ss_within) > 0 else 0.0}


def cluster_bootstrap(streams: list[np.ndarray], b: int = 4000,
                      seed: int = 20261212) -> dict:
    """Hierarchical bootstrap: resample clusters, then rows inside them."""
    rng = np.random.default_rng(seed)
    k = len(streams)
    n = len(streams[0])
    out = np.zeros(b)
    for r in range(b):
        clusters = rng.integers(0, k, size=k)
        vals = []
        for c in clusters:
            idx = rng.integers(0, n, size=n)
            vals.append(streams[c][idx])
        out[r] = float(np.mean(np.concatenate(vals)))
    return {"samples": out, "lo": float(np.percentile(out, 2.5)),
            "hi": float(np.percentile(out, 97.5)),
            "std": float(np.std(out, ddof=1)),
            "mean": float(np.mean(out))}


def percentile_ci(samples: np.ndarray, level: float = 0.95) -> dict:
    lo = float(np.percentile(samples, 100 * (1 - level) / 2))
    hi = float(np.percentile(samples, 100 * (1 + level) / 2))
    return {"lo": lo, "hi": hi, "width": hi - lo,
            "std": float(np.std(samples, ddof=1)),
            "mean": float(np.mean(samples))}


# ---------------------------------------------------------------------------
# protocol access
# ---------------------------------------------------------------------------
def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_protocol(name: str, data_dir: str = DATA) -> dict:
    """Load a pinned protocol by program name (e.g. 'p8h_multistream')."""
    path = os.path.join(data_dir, name + ".json")
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def protocol_path(name: str, data_dir: str = DATA) -> str:
    return os.path.join(data_dir, name + ".json")

