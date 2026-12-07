#!/usr/bin/env python3
"""The standalone b-monitor package (review item 14): CLI contract checks.

Runs the self-test battery of nsb-lab-research/lab-monitor/b_monitor.py —
the golden Taylor–Green b-charge, the spectral-i trap, the k=0-mode trap,
the monitor band — and verifies the [PASS]/JSON output contract.
"""
import json
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[2] / "nsb-lab-research" / "lab-monitor"
TOOL = LAB / "b_monitor.py"


def _run(*args):
    return subprocess.run([sys.executable, str(TOOL), *args],
                          capture_output=True, text=True, timeout=300)


def test_selftest_battery_passes():
    r = _run("--selftest", "--json-only")
    assert r.returncode == 0, r.stdout[-400:]
    verdict = json.loads(r.stdout.strip().splitlines()[-1])
    assert verdict["tool"] == "b_monitor"
    assert verdict["pass"] is True
    assert verdict["checks"]["tg_B_golden"] is True
    assert verdict["checks"]["spectral_i_pointwise"] is True
    assert verdict["checks"]["k0_translation_invariance"] is True
    assert verdict["metrics"]["spectral_i_err_max"] < 1e-12
    assert abs(verdict["taylor_green"]["B"] - 118.4254) < 5e-4


def test_human_contract_line():
    r = _run("--selftest")
    first = r.stdout.strip().splitlines()[0]
    assert first.startswith("[PASS] b-monitor v")
    assert "B=118.4254" in first
    # the last line must be a single JSON object (the machine contract)
    json.loads(r.stdout.strip().splitlines()[-1])


def test_vectors_emit():
    r = _run("--vectors")
    assert r.returncode == 0
    d = json.loads(r.stdout)
    names = {v["name"] for v in d["vectors"]}
    assert {"taylor_green", "sin_z_analytic", "random_seed20260103",
            "sin_z_pointwise_div_max_err"} <= names
    for v in d["vectors"]:
        if v["name"] == "sin_z_pointwise_div_max_err":
            assert v["expected"]["max_abs_err"] < 1e-12
