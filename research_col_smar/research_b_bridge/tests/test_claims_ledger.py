"""The claims ledger: every README-printed number re-derives."""
import bb_claims


def test_all_claims_ok():
    res = bb_claims.verify()
    assert res["n_missing"] == 0, [r for r in res["results"]
                                   if r["status"] == "MISSING"]
    assert res["n_drift"] == 0, [r for r in res["results"]
                                 if r["status"] == "DRIFT"]
    assert res["n_ok"] == res["n_claims"]
    assert res["n_claims"] == 125
