"""Shared helpers for the b-bridge atlas studies (No.22-No.25).

The atlas studies follow the module's protocol conventions: every study is a
pure function of the committed protocols (no DNS), writes its own protocol
JSON with the SHA-256 of its source, records pre-registered gates and
reports all_pass honestly.
"""
from __future__ import annotations

import hashlib
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def module_root() -> str:
    """Root of the research_b_bridge module (override with BB_ROOT)."""
    env = os.environ.get("BB_ROOT")
    if env:
        return env
    # default: the module sits one level above the code/ folder
    cand = os.path.dirname(HERE)
    if os.path.isdir(os.path.join(cand, "data")):
        return cand
    return "/workspace/work/repo/research_col_smar/research_b_bridge"


def data_path(name: str) -> str:
    return os.path.join(module_root(), "data", name)


def load(name: str) -> dict:
    with open(data_path(name)) as fh:
        return json.load(fh)


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def write_protocol(name: str, payload: dict) -> str:
    """Write the protocol into the atlas data folder (never into the
    pinned module data folder: the pinned protocols are read-only here)."""
    out_dir = os.environ.get("BB_OUT_DATA") or os.path.join(
        os.path.dirname(HERE), "data")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, name)
    with open(out, "w") as fh:
        json.dump(payload, fh, indent=1, sort_keys=False)
        fh.write("\n")
    return out


def t_quantile_two_sided_95(df: int) -> float:
    """Student-t 0.975 quantile, computed from the CDF (no SciPy)."""
    from math import lgamma, log, exp

    def betacf(a, b, x):
        qab = a + b; qap = a + 1.0; qam = a - 1.0
        c = 1.0; d = 1.0 - qab * x / qap
        if abs(d) < 1e-30:
            d = 1e-30
        d = 1.0 / d; h = d
        for m in range(1, 300):
            m2 = 2 * m
            aa = m * (b - m) * x / ((qam + m2) * (a + m2))
            d = 1.0 + aa * d
            if abs(d) < 1e-30:
                d = 1e-30
            c = 1.0 + aa / c
            if abs(c) < 1e-30:
                c = 1e-30
            d = 1.0 / d; h *= d * c
            aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
            d = 1.0 + aa * d
            if abs(d) < 1e-30:
                d = 1e-30
            c = 1.0 + aa / c
            if abs(c) < 1e-30:
                c = 1e-30
            d = 1.0 / d; de = d * c; h *= de
            if abs(de - 1.0) < 1e-12:
                break
        return h

    def betai(a, b, x):
        if x <= 0.0:
            return 0.0
        if x >= 1.0:
            return 1.0
        bt = exp(lgamma(a + b) - lgamma(a) - lgamma(b)
                 + a * log(x) + b * log(1.0 - x))
        if x < (a + 1.0) / (a + b + 2.0):
            return bt * betacf(a, b, x) / a
        return 1.0 - bt * betacf(b, a, 1.0 - x) / b

    def cdf(t, d):
        x = d / (d + t * t)
        ib = 0.5 * betai(0.5 * d, 0.5, x)
        return (1.0 - ib) if t > 0 else ib

    lo, hi = 0.0, 200.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if cdf(mid, df) < 0.975:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


B_CONST = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
