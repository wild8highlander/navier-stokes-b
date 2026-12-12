"""bb_claims - the claims registry and the documentation drift check.

Every headline number printed in README.md / README.ru.md is registered
here with the protocol it comes from, the JSON pointer inside that
protocol, the printed value and the tolerance. "bb claims" recomputes
each claim from the pinned protocol and reports the drift, so the
documentation can never silently disagree with the data.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CLAIMS_PATH = os.path.join(ROOT, "docs", "CLAIMS.json")


def load_claims(path: str | None = None) -> list[dict]:
    with open(path or CLAIMS_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)["claims"]


def resolve(protocol: dict, pointer: str):
    """Resolve a dotted JSON pointer (numeric segments are strings)."""
    cur = protocol
    for part in pointer.split("."):
        if isinstance(cur, list):
            cur = cur[int(part)]
        elif isinstance(cur, dict):
            if part not in cur:
                raise KeyError(part)
            cur = cur[part]
        else:
            raise KeyError(part)
    return cur


def verify(claims: list[dict] | None = None, data_dir: str | None = None) -> dict:
    """Recompute every registered claim from the pinned protocols."""
    claims = claims if claims is not None else load_claims()
    data_dir = data_dir or os.path.join(ROOT, "data")
    protocols: dict[str, dict] = {}
    results = []
    for claim in claims:
        key = claim["protocol"]
        if key not in protocols:
            path = os.path.join(data_dir, key + ".json")
            with open(path, "r", encoding="utf-8") as fh:
                protocols[key] = json.load(fh)
        proto = protocols[key]
        rec = {"id": claim["id"], "doc": claim.get("doc", "README.md"),
               "label": claim.get("label", claim["id"]),
               "pointer": claim["pointer"], "expected": claim["expected"],
               "tol": claim.get("tol", 1e-9)}
        try:
            actual = float(resolve(proto, claim["pointer"]))
        except Exception as exc:
            rec.update({"actual": None, "status": "MISSING",
                        "detail": str(exc)})
            results.append(rec)
            continue
        expected = float(claim["expected"])
        tol = float(claim.get("tol", 1e-9))
        rel = abs(actual - expected) / abs(expected) if expected else abs(actual)
        ok = rel <= tol
        rec.update({"actual": actual, "rel_dev": rel, "status": "OK" if ok else "DRIFT"})
        results.append(rec)
    n_ok = sum(1 for r in results if r["status"] == "OK")
    return {"n_claims": len(results), "n_ok": n_ok,
            "n_drift": sum(1 for r in results if r["status"] == "DRIFT"),
            "n_missing": sum(1 for r in results if r["status"] == "MISSING"),
            "results": results}

