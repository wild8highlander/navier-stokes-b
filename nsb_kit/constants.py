"""The universal b-correction constants at arbitrary precision.

Everything in this module is derived from a single formula, the closed-form
polarization constant of the repository::

    b     = 1 / (4*pi + 2*sqrt(3))
    theta = arcsin(b)                          (rotation angle, radians)
    C_s   = 1 / (pi * (3*C_K / 2)**(3/4))      (Smagorinsky-Kolmogorov master
                                               relation at C_K = 3/2)

The digit strings are the repository's published pins (README section 1 and
verification/tests/test_numerical_consistency.py). They act as the contract
between this toolkit, the Lean core and the research goldens: if a future
refactor changes any digit below, that is a published-number change and
must go through the golden-regeneration procedure, never silently.
"""
from __future__ import annotations

import math

import mpmath as mp

# --- pinned digit strings (the published contract) --------------------------
PINNED_B_50 = "0.062381194121028227546339671639402081186993306823604"
PINNED_THETA_B_DEG_38 = "3.5765013142837210201064663953695291751"
PINNED_CS_50 = "0.1732659558297058017568595667273903913207704370073762727"

# --- high-precision values (mpmath, dps may exceed the pin length) ----------
_MP_DPS = 60


def kirchhoff_b(dps: int = _MP_DPS) -> mp.mpf:
    """Recompute b = 1/(4*pi + 2*sqrt(3)) at ``dps`` significant digits."""
    mp.mp.dps = dps
    return 1 / (4 * mp.pi + 2 * mp.sqrt(3))


def theta_b(dps: int = _MP_DPS) -> mp.mpf:
    """The rotation angle theta_b = arcsin(b) in radians."""
    mp.mp.dps = dps
    return mp.asin(kirchhoff_b(dps))


def theta_b_degrees(dps: int = _MP_DPS) -> mp.mpf:
    """The rotation angle theta_b in degrees."""
    mp.mp.dps = dps
    return mp.degrees(theta_b(dps))


def kolmogorov_constant(dps: int = _MP_DPS) -> mp.mpf:
    """The Kolmogorov constant C_K = 3/2 used by the master relation."""
    mp.mp.dps = dps
    return mp.mpf(3) / 2


def smagorinsky_constant(dps: int = _MP_DPS) -> mp.mpf:
    """C_s = 1/(pi * (3*C_K/2)**(3/4)) at ``dps`` significant digits."""
    mp.mp.dps = dps
    ck = kolmogorov_constant(dps)
    return 1 / (mp.pi * (3 * ck / 2) ** (mp.mpf(3) / 4))


# --- float64 conveniences (spectral solvers work in double precision) -------
B_FLOAT = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
THETA_B_RAD_FLOAT = math.asin(B_FLOAT)
THETA_B_DEG_FLOAT = math.degrees(THETA_B_RAD_FLOAT)
C_KOLMOGOROV_FLOAT = 1.5
C_S_FLOAT = 1.0 / (math.pi * (3.0 * C_KOLMOGOROV_FLOAT / 2.0) ** 0.75)


def check_pinned(dps: int = 55) -> dict[str, bool]:
    """Verify the recomputed constants against the pinned digit strings.

    Comparison semantics follow the repository's own numerical-consistency
    test: the pinned string carries *at least* the recomputed significant
    digits, so the verdict is "pinned starts with the recomputed prefix".
    Returns a mapping name -> bool so callers (and the ``nsb-kit constants``
    CLI) can report an honest verdict per constant instead of a single flag.
    """
    mp.mp.dps = max(dps, _MP_DPS)
    b_str = mp.nstr(kirchhoff_b(), 50)
    th_str = mp.nstr(theta_b_degrees(), 38)
    cs_str = mp.nstr(smagorinsky_constant(), 55)
    return {
        "b": PINNED_B_50.startswith(b_str) or b_str == PINNED_B_50,
        "theta_b_deg": th_str == PINNED_THETA_B_DEG_38,
        "c_s": PINNED_CS_50.startswith(cs_str) or cs_str == PINNED_CS_50,
    }
