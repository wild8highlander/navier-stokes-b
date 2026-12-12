"""The nsb-kit CLI: exit codes, output content, plotting helpers."""
from __future__ import annotations

import pathlib

import matplotlib
import numpy as np
import pytest

matplotlib.use("Agg")

from nsb_kit import __version__
from nsb_kit.cli import build_parser, cmd_selftest, main
from nsb_kit.plotting import energy_spectrum_figure, enstrophy_curve_figure, rotation_grid_figure


def test_cli_constants_exit_zero(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["constants"]) == 0
    out = capsys.readouterr().out
    assert "b       = 0.06238119412102824" in out
    assert "match: True" in out


def test_cli_selftest_smoke_exit_zero(capsys: pytest.CaptureFixture[str]) -> None:
    assert cmd_selftest("smoke") == 0
    out = capsys.readouterr().out
    assert "SELFTEST: OK" in out


def test_cli_selftest_unknown_preset(capsys: pytest.CaptureFixture[str]) -> None:
    # argparse rejects unknown choices with SystemExit(2)
    with pytest.raises(SystemExit) as excinfo:
        main(["selftest", "--preset", "turbo"])
    assert excinfo.value.code == 2


def test_cli_version(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["version"]) == 0
    assert f"nsb-kit {__version__}" in capsys.readouterr().out


def test_parser_requires_a_command() -> None:
    with pytest.raises(SystemExit):
        build_parser().parse_args([])


def test_cli_manifest_verify_on_tampered_tree(
        tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "MANIFEST.json").write_text(
        '{"files": {"gone.txt": {"sha256": "' + "0" * 64 + '"}}}', encoding="utf-8")
    assert main(["manifest-verify", "--root", str(tmp_path)]) == 1
    assert "MISSING" in capsys.readouterr().out


def test_cli_data_quality_ok(tmp_path: pathlib.Path,
                             capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "a.json").write_text("[1, 2, 3]", encoding="utf-8")
    assert main(["data-quality", "--root", str(tmp_path)]) == 0
    assert "DATA QUALITY: OK" in capsys.readouterr().out


def test_cli_audit_clean_mini_tree(tmp_path: pathlib.Path,
                                   capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "README.md").write_text("# pkg\n", encoding="utf-8")
    assert main(["audit", "--root", str(tmp_path)]) == 0
    assert "AUDIT: OK" in capsys.readouterr().out


def test_plotting_energy_spectrum_figure(tmp_path: pathlib.Path) -> None:
    k = np.logspace(0, 2, 20)
    fig = energy_spectrum_figure(k, k ** (-5.0 / 3.0))
    out = tmp_path / "spectrum.png"
    fig.savefig(out, dpi=72)
    assert out.stat().st_size > 1000
    import matplotlib.pyplot as plt
    plt.close(fig)


def test_plotting_enstrophy_and_rotation_figures(tmp_path: pathlib.Path) -> None:
    times = np.linspace(0, 1, 10)
    fig1 = enstrophy_curve_figure(times, times**2)
    fig2 = rotation_grid_figure(np.eye(3))
    out1 = tmp_path / "enstrophy.png"
    out2 = tmp_path / "rotation.png"
    fig1.savefig(out1, dpi=72)
    fig2.savefig(out2, dpi=72)
    assert out1.stat().st_size > 1000 and out2.stat().st_size > 1000
    import matplotlib.pyplot as plt
    plt.close(fig1)
    plt.close(fig2)
