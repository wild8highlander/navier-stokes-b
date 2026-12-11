import math
import bb_core


def test_b_constant_exact():
    assert bb_core.B_CONST == 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))


def test_kappa_gaussian_closed_form():
    assert abs(bb_core.kappa_s_gaussian() - 1.1418394) < 1e-7


def test_master_cs_vs_lilly():
    cs1 = bb_core.master_cs(bb_core.CK_PRIOR, 1.0, "sharp")
    assert abs(cs1 - bb_core.CS_LILLY) <= 1e-4


def test_two_stage_vs_no10():
    p10 = bb_core.load_protocol("p10j_error_budget")
    ts = bb_core.two_stage_interval(
        p10["point_estimates"]["NG0"],
        p10["variance_decomposition"]["NG0"]["se_mean_analytic"], 3)
    iv = p10["intervals"]["NG0"]["two_stage"]
    assert abs(ts["lo"] - iv["lo"]) <= 1e-12
    assert abs(ts["hi"] - iv["hi"]) <= 1e-12
