"""The pinned-constants contract: b, theta_b, C_s against the published digits."""
from __future__ import annotations

import math

import pytest

from nsb_kit.constants import (
    B_FLOAT,
    C_KOLMOGOROV_FLOAT,
    C_S_FLOAT,
    PINNED_B_50,
    PINNED_CS_50,
    PINNED_THETA_B_DEG_38,
    THETA_B_DEG_FLOAT,
    THETA_B_RAD_FLOAT,
    check_pinned,
    kirchhoff_b,
    kolmogorov_constant,
    smagorinsky_constant,
    theta_b,
    theta_b_degrees,
)


def test_pinned_contract_all_true() -> None:
    verdicts = check_pinned()
    assert verdicts == {"b": True, "theta_b_deg": True, "c_s": True}


def test_b_recomputation_matches_pin() -> None:
    mp = pytest.importorskip("mpmath")
    mp.mp.dps = 60
    b = 1 / (4 * mp.pi + 2 * mp.sqrt(3))
    assert PINNED_B_50.startswith(mp.nstr(b, 50))
    assert PINNED_B_50.startswith(mp.nstr(kirchhoff_b(), 50))


def test_theta_b_matches_pin() -> None:
    mp = pytest.importorskip("mpmath")
    mp.mp.dps = 60
    assert mp.nstr(theta_b_degrees(), 38) == PINNED_THETA_B_DEG_38
    # radians <-> degrees consistency of the high-precision chain
    assert abs(mp.degrees(theta_b()) - theta_b_degrees()) < mp.mpf(10) ** -50


def test_master_relation_roundtrip() -> None:
    mp = pytest.importorskip("mpmath")
    mp.mp.dps = 60
    cs = smagorinsky_constant()
    assert PINNED_CS_50.startswith(mp.nstr(cs, 55))
    ck = kolmogorov_constant()
    # invert the master relation: C_K = (2/3) (1/(pi C_s))^(4/3)
    ck_inverted = mp.mpf(2) / 3 * (1 / (mp.pi * cs)) ** (mp.mpf(4) / 3)
    assert abs(ck_inverted - ck) < mp.mpf(10) ** -50


def test_float_constants_agree_with_mpmath() -> None:
    mp = pytest.importorskip("mpmath")
    mp.mp.dps = 40
    # double precision may round by a few ULP; 1e-15 relative is honest
    assert math.isclose(B_FLOAT, float(kirchhoff_b()), rel_tol=1e-15)
    assert math.isclose(THETA_B_RAD_FLOAT, float(theta_b()), rel_tol=1e-15)
    assert math.isclose(THETA_B_DEG_FLOAT, float(theta_b_degrees()), rel_tol=1e-15)
    assert math.isclose(C_S_FLOAT, float(smagorinsky_constant()), rel_tol=1e-15)
    assert C_KOLMOGOROV_FLOAT == 1.5


def test_float_bounds_and_definitions() -> None:
    assert 0.062 < B_FLOAT < 0.063
    assert B_FLOAT == 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
    assert math.isclose(THETA_B_RAD_FLOAT, math.asin(B_FLOAT), rel_tol=1e-15)
    assert 0.17 < C_S_FLOAT < 0.18
