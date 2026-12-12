"""The provenance chain: recorded input hashes match the committed files."""
import glob
import hashlib
import json
import os


def _sha256_of(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def test_protocol_inputs_match_files():
    """Every recorded input hash of every pinned protocol is the hash of
    the committed file it names (the No.18 p15o staleness must not
    return)."""
    protocols = sorted(glob.glob(os.path.join("data", "p*.json")))
    assert protocols, "no pinned protocols found under data/"
    for proto in protocols:
        recorded = json.load(open(proto, encoding="utf-8")).get(
            "integrity", {}).get("inputs", {})
        for name, recorded_hash in recorded.items():
            candidates = [os.path.join("data", name),
                          os.path.join("code", name)]
            path = next((p for p in candidates if os.path.exists(p)), None)
            assert path is not None, f"{proto}: input {name} not found"
            actual = _sha256_of(path)
            assert actual == recorded_hash, (
                f"{proto}: stale input hash for {name} "
                f"(recorded {recorded_hash[:8]}…, committed {actual[:8]}…)"
            )
