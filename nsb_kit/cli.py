"""The nsb-kit command line: constants, self-test, integrity and audit gates.

Every subcommand is a thin, exit-code-honest wrapper over the library:

* ``constants``      — recompute and verify the published b-correction constants;
* ``selftest``       — spectral invariants smoke/full run (divergence, energy, rotation);
* ``manifest-verify``— MANIFEST.json vs the tree (same verdict as the CI gate);
* ``audit``          — README/link/workflow hygiene of the current tree;
* ``data-quality``   — JSON/CSV/SVG/CFF artifact scan;
* ``version``        — print the package version.

Design contract: ``main(argv)`` is pure w.r.t. the process environment and
returns 0/1, so the CLI is directly usable both interactively and in CI.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

import numpy as np

from nsb_kit import __version__, data_quality, manifest
from nsb_kit import audit as audit_mod
from nsb_kit.constants import check_pinned
from nsb_kit.rotation import b_rotation_matrix, energy_neutrality_residual
from nsb_kit.spectral import (
    WaveGrid,
    divergence_rms,
    energy_density,
    project_solenoidal,
    step_heun,
    taylor_green_hat,
)

PRESETS: dict[str, tuple[int, int]] = {
    # name -> (grid size, number of Heun steps)
    "smoke": (16, 3),
    "full": (24, 12),
}


def cmd_constants() -> int:
    """Print the constants and the pinned-digits verdict."""
    verdicts = check_pinned()
    from nsb_kit.constants import B_FLOAT, C_S_FLOAT, PINNED_B_50, PINNED_CS_50, THETA_B_DEG_FLOAT
    print(f"b       = {B_FLOAT!r}")
    print(f"theta_b = {THETA_B_DEG_FLOAT!r} deg")
    print(f"C_s     = {C_S_FLOAT!r}")
    print(f"b  pinned[{len(PINNED_B_50)} digits]        match: {verdicts['b']}")
    print(f"C_s pinned[{len(PINNED_CS_50)} digits]        match: {verdicts['c_s']}")
    print(f"theta pinned digits          match: {verdicts['theta_b_deg']}")
    return 0 if all(verdicts.values()) else 1


def cmd_selftest(preset: str) -> int:
    """Divergence-free + energy + rotation invariants on the spectral solver."""
    if preset not in PRESETS:
        print(f"unknown preset {preset!r}; choose from {sorted(PRESETS)}")
        return 2
    n, steps = PRESETS[preset]
    grid = WaveGrid(n)
    u_hat = taylor_green_hat(grid)

    div0 = divergence_rms(u_hat, grid)
    e0 = energy_density(u_hat, grid)
    for _ in range(steps):
        u_hat = step_heun(u_hat, grid, 1e-3, nu=0.0)
    e1 = energy_density(u_hat, grid)
    div1 = divergence_rms(u_hat, grid)

    rng = np.random.default_rng(42)
    field = rng.standard_normal((3, n, n, n))
    field_hat = project_solenoidal(grid.to_hat(field), grid)
    residual = energy_neutrality_residual(grid.to_phys(field_hat),
                                          b_rotation_matrix())

    print(f"preset={preset} n={n} steps={steps}")
    print(f"divergence rms (t=0): {div0:.3e}")
    print(f"divergence rms (t=T): {div1:.3e}")
    print(f"energy density (t=0): {e0:.12f}")
    print(f"energy density (t=T): {e1:.12f}  drift={abs(e1 - e0):.3e}")
    print(f"rotation energy-neutrality residual: {residual:.3e}")

    gates = [div0 < 1e-12, div1 < 1e-12, abs(e1 - e0) < 1e-10, residual < 1e-10]
    print("SELFTEST:", "OK" if all(gates) else "FAIL")
    return 0 if all(gates) else 1


def cmd_manifest_verify(root: str) -> int:
    """Verify MANIFEST.json against the tree (CI-identical verdict)."""
    report = manifest.verify_tree(pathlib.Path(root))
    print(report.as_text())
    return 0 if report.ok else 1


def cmd_audit(root: str) -> int:
    """README presence, Cyrillic prose and workflow-hygiene quick audit."""
    base = pathlib.Path(root)
    problems: list[str] = []
    problems += [f"dir without README: {d}" for d in audit_mod.dirs_without_readme(base)]
    problems += [f"Cyrillic README prose: {f}"
                 for f in audit_mod.cyrillic_readme_prose(base)]
    wf_dir = base / ".github" / "workflows"
    if wf_dir.is_dir():
        from nsb_kit.workflows import audit_text
        for wf in sorted(wf_dir.glob("*.yml")):
            problems += [f"{wf.name}: {v}" for v in audit_text(wf.read_text(encoding="utf-8"))]
    if problems:
        print("\n".join(problems))
        print(f"AUDIT: FAIL ({len(problems)} findings)")
        return 1
    print("AUDIT: OK")
    return 0


def cmd_data_quality(root: str) -> int:
    """Scan every json/csv/svg/cff artifact of the tree."""
    errors = data_quality.scan_tree(pathlib.Path(root))
    if errors:
        print("\n".join(errors[:50]))
        print(f"DATA QUALITY: FAIL ({len(errors)} findings)")
        return 1
    print("DATA QUALITY: OK")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """The nsb-kit argument parser (exposed for the test suite)."""
    parser = argparse.ArgumentParser(prog="nsb-kit", description=__doc__.splitlines()[0])
    parser.add_argument("--version", action="version", version=f"nsb-kit {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("constants", help="recompute and verify the b-correction constants")
    st = sub.add_parser("selftest", help="spectral invariant smoke/full run")
    st.add_argument("--preset", choices=sorted(PRESETS), default="smoke")
    mv = sub.add_parser("manifest-verify", help="MANIFEST.json vs the tree")
    mv.add_argument("--root", default=".")
    au = sub.add_parser("audit", help="README/link/workflow hygiene audit")
    au.add_argument("--root", default=".")
    dq = sub.add_parser("data-quality", help="json/csv/svg/cff artifact scan")
    dq.add_argument("--root", default=".")
    sub.add_parser("version", help="print the package version")
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point; returns a process exit code."""
    args = build_parser().parse_args(argv)
    if args.command == "constants":
        return cmd_constants()
    if args.command == "selftest":
        return cmd_selftest(args.preset)
    if args.command == "manifest-verify":
        return cmd_manifest_verify(args.root)
    if args.command == "audit":
        return cmd_audit(args.root)
    if args.command == "data-quality":
        return cmd_data_quality(args.root)
    print(f"nsb-kit {__version__}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
