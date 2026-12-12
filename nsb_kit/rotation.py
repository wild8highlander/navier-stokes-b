"""The b-rotation: Rodrigues matrices, field rotation and energy neutrality.

The b-correction of the repository is a *strictly geometric* rotation of the
velocity field: ``u'(x) = R(theta_b) u(x)`` with a constant orthogonal
matrix ``R``. This module implements the rotation and the algebraic facts
that are exactly checkable on arbitrary discrete fields:

1. energy neutrality — an orthogonal rotation preserves the L2 norm,
   ``E(R u) = E(u)`` to machine zero;
2. the Leray decomposition is Parseval-exact — every field splits into its
   divergence-free part and a pure gradient part whose energies sum to the
   total, ``|Pu|^2 + |(I-P)u|^2 = |u|^2`` to machine zero, which is the
   numerical form of "the Leray projection absorbs the gradient part";
3. projecting the rotated field makes it divergence-free again by
   construction, so the b-protocol never leaves the incompressible manifold.

Note the (deliberate) absence of a P-R commutation claim: for a constant
orthogonal R the projector P does NOT commute with R (``R^T k k^T R !=
k k^T`` in general); what holds exactly is the decomposition above.
"""
from __future__ import annotations

import numpy as np

from nsb_kit.constants import THETA_B_RAD_FLOAT

Array3 = np.ndarray  # (3, ...) array: one component per axis


def rodrigues_matrix(theta: float, axis: tuple[float, float, float]) -> np.ndarray:
    """The rotation matrix about ``axis`` by ``theta`` (Rodrigues formula).

    The axis is normalised internally; passing a zero vector raises. The
    result is a 3x3 orthogonal matrix with determinant +1.
    """
    ax, ay, az = axis
    norm = float(np.linalg.norm(axis))
    if norm == 0.0:
        raise ValueError("rotation axis must be a non-zero vector")
    ax, ay, az = ax / norm, ay / norm, az / norm
    cross = np.array([[0.0, -az, ay], [az, 0.0, -ax], [-ay, ax, 0.0]])
    outer = np.outer([ax, ay, az], [ax, ay, az])
    return np.asarray(np.eye(3) * np.cos(theta)
                      + (1.0 - np.cos(theta)) * outer + np.sin(theta) * cross)


def b_rotation_matrix(axis: tuple[float, float, float] = (0.0, 0.0, 1.0)) -> np.ndarray:
    """The reference b-rotation R(theta_b, axis); defaults to the z-axis."""
    return rodrigues_matrix(THETA_B_RAD_FLOAT, axis)


def rotate_field(field: Array3, matrix: np.ndarray) -> Array3:
    """Rotate a velocity field ``u'(x) = R u(x)`` (constant R, every point).

    ``field`` has shape (3, ...) — the leading axis carries the components;
    works for both single vectors (3,) and grids (3, nx, ny, nz).
    """
    return np.tensordot(np.asarray(matrix), np.asarray(field), axes=([1], [0]))


def wavevectors(n: int, length: float = 2.0 * np.pi) -> np.ndarray:
    """Broadcastable wavenumber array of shape (3, n, n, n)."""
    k1d = 2.0 * np.pi * np.fft.fftfreq(n, d=length / n)
    kx, ky, kz = np.meshgrid(k1d, k1d, k1d, indexing="ij")
    return np.stack((kx, ky, kz))


def project_solenoidal(field_hat: Array3, kvec: np.ndarray) -> Array3:
    """The Leray projection P onto divergence-free fields (spectral form).

    ``P u = u - k (k . u) / |k|^2``; the k = 0 mode (mean flow) is returned
    unchanged. ``field_hat`` and ``kvec`` share the shape (3, n, n, n).
    """
    k2 = np.sum(kvec * kvec, axis=0)
    kdot = np.sum(kvec * field_hat, axis=0)
    scale = np.divide(1.0, k2, out=np.zeros_like(k2), where=k2 > 0.0)
    return np.asarray(field_hat - kvec * (scale * kdot))


def divergence_norm(field_hat: Array3, kvec: np.ndarray) -> float:
    """The L2 norm of the divergence of a spectral field (machine zero gate)."""
    div_hat = np.sum(kvec * field_hat, axis=0)
    # 2*mean(|div|^2) is the discrete Parseval norm of the physical field
    return float(np.sqrt(2.0 * np.mean(np.abs(div_hat) ** 2)))


def energy_neutrality_residual(field: Array3, matrix: np.ndarray) -> float:
    """|E(R u) - E(u)| — must be machine zero for any orthogonal R."""
    field = np.asarray(field)
    rotated = rotate_field(field, matrix)
    e0 = float(np.sum(np.asarray(field) ** 2))
    e1 = float(np.sum(rotated**2))
    return abs(e1 - e0)


def projection_decomposition_residual(field_hat: Array3, kvec: np.ndarray) -> float:
    """Parseval exactness of the Leray split: |Pu|^2 + |Qu|^2 - |u|^2.

    This is the machine-zero form of "the Leray projection absorbs the
    gradient part": the split is an orthogonal decomposition, so the
    divergence-free and gradient energies sum to the total energy exactly.
    """
    projected = project_solenoidal(field_hat, kvec)
    complement = field_hat - projected
    total = float(np.sum(np.abs(field_hat) ** 2))
    parts = (float(np.sum(np.abs(projected) ** 2))
             + float(np.sum(np.abs(complement) ** 2)))
    return abs(parts - total)
