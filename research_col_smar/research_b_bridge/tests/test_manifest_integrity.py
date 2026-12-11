"""The manifest: every file hashed and matching (rebuilt before CI)."""
def test_manifest_ok():
    import bb_manifest
    res = bb_manifest.verify()
    assert res["ok"], {"bad": res["mismatched"][:3],
                       "missing": res["missing"][:3],
                       "unlisted": res["unlisted"][:3]}
