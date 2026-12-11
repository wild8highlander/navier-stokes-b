from conftest import m12 as m12mod


def test_pinned_t_constants():
    pins = {1: 12.706204736432095, 2: 4.302652729911275, 3: 3.182446305284263}
    for df, v in pins.items():
        assert abs(m12mod.t_quantile_two_sided_95(df) - v) <= 1e-9


def test_monotone_decreasing_in_df():
    qs = [m12mod.t_quantile_two_sided_95(d) for d in (1, 5, 10, 30, 60)]
    assert all(a > b for a, b in zip(qs, qs[1:]))
