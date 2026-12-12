"""nsb_kit — the clean-room Python toolkit for the b-correction program.

This package is the *engineering layer* of the repository: high-precision
constants, the spectral Navier-Stokes machinery, KdV, LES diagnostics and
the repository-integrity tooling (manifest, workflow and docs auditors),
all typed, lint-clean and covered by a fast pytest suite.

It is intentionally independent from the legacy research scripts: nothing
here rewrites or replaces published verification code, so the golden
numbers of the research program stay bit-stable while the toolkit keeps
evolving with the CI infrastructure.
"""
from __future__ import annotations

from nsb_kit.constants import (
    B_FLOAT,
    C_KOLMOGOROV_FLOAT,
    C_S_FLOAT,
    PINNED_B_50,
    PINNED_CS_50,
    PINNED_THETA_B_DEG_38,
    THETA_B_DEG_FLOAT,
    THETA_B_RAD_FLOAT,
)

__version__ = "1.0.0"

__all__ = [
    "B_FLOAT",
    "C_KOLMOGOROV_FLOAT",
    "C_S_FLOAT",
    "PINNED_B_50",
    "PINNED_CS_50",
    "PINNED_THETA_B_DEG_38",
    "THETA_B_DEG_FLOAT",
    "THETA_B_RAD_FLOAT",
    "__version__",
]
