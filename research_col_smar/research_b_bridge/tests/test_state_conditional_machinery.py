"""The No.15 conditional machinery on synthetic populations."""
import numpy as np
from conftest import m10 as m10mod  # noqa: F401
from conftest import m12 as m12mod  # noqa: F401


def _synthetic(n_streams=6, n_per=24, back_seeds=()):
    streams = {}
    for i in range(n_streams):
        ng = -3e-5 if i in back_seeds else 2e-4 + 3e-5 * ((i * 7) % 5)
        rows = [{"NG0": ng + 1e-6 * ((j * 13) % 7), "N1": 4e-3 + 1e-5 * (j % 3),
                 "kappa_filt": 1.14, "eps": 5.6e-3, "re_lambda": 166.0,
                 "u_rms": 0.44, "cs2_routeB": 1e-3,
                 "s3_filt": 0.9, "M30": 4e-3, "H": 0.0,
                 "M31": 2e-4, "kappa_raw": 1.142, "spectrum": [0.0] * 25,
                 "cs_routeB": 0.03, "cs_routeA_prior": 0.15,
                 "csB_over_csA": 0.2, "ck_fit": 1.5,
                 "slope_free": -3.3} for j in range(n_per)]
        streams[str(424300 + i)] = {"rows": rows}
    return streams


def test_classifier_splits_signs():
    import importlib.util, os, sys
    HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "code")
    spec = importlib.util.spec_from_file_location("s15", os.path.join(HERE, "15_state_conditional_r.py"))
    s15 = importlib.util.module_from_spec(spec)
    sys.modules["s15"] = s15
    spec.loader.exec_module(s15)
    streams = _synthetic(n_streams=6, back_seeds=(2,))
    res = s15.conditional_analysis(streams, lambda m: None)
    assert res["n_forward"] == 5 and res["n_back"] == 1
    assert res["census"]["p_hat"] == 1.0 / 6.0
    lo, hi = res["census"]["cp_interval"]
    assert 0.0 <= lo <= 1.0 / 6.0 <= hi <= 1.0
    assert res["conditional"]["b_shift_ratio"]["excludes_zero"] is True


def test_cp_dual_implementations_agree():
    import importlib.util, os, sys
    HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "code")
    spec = importlib.util.spec_from_file_location("s15", os.path.join(HERE, "15_state_conditional_r.py"))
    s15 = importlib.util.module_from_spec(spec)
    sys.modules["s15"] = s15
    spec.loader.exec_module(s15)
    for kb, k in ((0, 10), (1, 10), (2, 16), (3, 20)):
        a = s15.cp_interval(kb, k)
        b = s15.cp_interval_enum(kb, k)
        assert abs(a[0] - b[0]) <= 1e-9 and abs(a[1] - b[1]) <= 1e-9
