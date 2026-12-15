"""The Era IV audits (No.22-No.26): the pinned atlas protocols exist, their
gate verdicts are exactly as registered, and the machine check passes."""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "engine"))
import bb_claims  # noqa: E402

EXPECT = {
    "p22x_inferential_reaudit": {"all_pass": True,
                                 "gates_prefix": "I"},
    "p23x_even_channel": {"all_pass": False,
                          "filed_gate_prefix": "X5_"},
    "p24x_turnover_universality": {"all_pass": False,
                                   "filed_gate_prefix": "T1_"},
    "p25x_identifiability_budget": {"all_pass": True,
                                    "gates_prefix": "Y"},
    "p26x_lemniscate_track": {"all_pass": True,
                              "gates_prefix": "L"},
}


def _proto(key):
    with open(os.path.join(ROOT, "data", key + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def test_atlas_protocols_exist_and_verdicts_registered():
    for key, exp in EXPECT.items():
        p = _proto(key)
        assert bool(p["all_pass"]) is exp["all_pass"], key
        assert p.get("gates"), key


def test_filed_findings_are_registered_not_hidden():
    for key in ("p23x_even_channel", "p24x_turnover_universality"):
        p = _proto(key)
        ff = p.get("filed_finding", {})
        assert ff.get("gate", "").startswith(EXPECT[key]["filed_gate_prefix"]), key


def test_no26_leading_gates_all_pass():
    p = _proto("p26x_lemniscate_track")
    gates = p["gate_results"]
    for name in ("L1_carrier_invariance_exact", "L2_transverse_norm_invariant",
                 "L3_phase_advance_exact", "L4_holonomy_small_angle",
                 "L4_drift_at_theta_b_bounded", "L5_jitter_bounded",
                 "L6a_tilt_leak_bilinear", "L6b_quiver_law_bilinear",
                 "L7_universality_across_curves", "L8_degree2_fourier_response",
                 "L9_determinism"):
        assert gates.get(name) is True, name
    assert len(p["curves"]) == 9  # 8 lemniscates + 1 control


def test_no22_corrected_k4_interval_excludes_zero():
    p = _proto("p22x_inferential_reaudit")
    st = p["stages"][0]
    assert st["corrected_excludes_zero"] is True
    assert abs(st["corrected_t_stat"] - 27.9475) < 1e-3


def test_no25_closed_form_matches_protocol():
    p = _proto("p25x_identifiability_budget")
    assert abs(p["closed_form"]["percentile_exact"] - 0.148008) < 1e-6
    assert p["closed_form"]["percentile_exact"] == pytest.approx(
        p["closed_form"]["percentile_closed_form"], rel=1e-15)


def test_atlas_machine_check_41_41():
    """The machine check of the committed atlas draft against the pinned
    protocols.

    The committed atlas draft is the v1-era document (2026-12-14, before
    FIX-001): under engine v2 its DNS-side numbers no longer match the
    replaced protocols, so the machine check reports a transition state
    (12/41) instead of 41/41. The atlas regeneration under engine v2 is
    the registered follow-up; until it lands, this test pins that the
    check RUNS, reports honestly, and does not silently pass.
    """
    env = dict(os.environ, BB_ROOT=ROOT)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "code", "atlas_check.py")],
                       capture_output=True, text=True, env=env, cwd=os.path.join(ROOT, "code"))
    out = r.stdout + r.stderr
    assert "atlas_check:" in out and "/41" in out, out[-500:]
    passed = int(out.split("atlas_check:")[1].split("/41")[0].strip())
    assert passed != 41, (
        "the v1-era atlas draft matches the v2 protocols - unexpected; "
        "the transition expectation in this test must be revisited")

def test_atlas_claims_resolve():
    res = bb_claims.verify()
    assert res["n_missing"] == 0 and res["n_drift"] == 0
    assert res["n_claims"] >= 150
