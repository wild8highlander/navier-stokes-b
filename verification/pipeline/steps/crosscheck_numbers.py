#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""crosscheck_numbers.py — the rationalization closure: no published number is
hand-typed, every pinned digit is re-derived.

Checks (all failures are fatal, exit 1):

  A. canonical ledger (derive_constants.py, 80 dps) vs the RESULTS block of
     capture_cycle_lean.json — every published 50-digit constant matches;
  B. LITERAL SCAN: every decimal literal with >= 6 fractional digits in
     CaptureCycle.lean, capture_cycle_check.py, verify_capture_cycle.py must
     equal SOME canonical value (directly, or x100 / /100 — percent forms),
     within one ulp at the literal's precision (truncation is allowed, the
     last digit may not be rounded).  Tolerance WINDOWS are whitelisted
     explicitly, with the reason;
  C. curated quotes of docs/AUDIT_FIXES.md (the dual-convention table and the
     residual claims) vs the recomputed constants and the executed artifacts;
  D. REPO_DIGITS in verify_capture_cycle.py is the canonical b, digit by digit.

Output: runstate/artifacts/crosscheck.json
"""
import json
import os
import re
import sys
from decimal import Decimal
from mpmath import mp

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ART = os.path.normpath(os.path.join(HERE, "..", "runstate", "artifacts"))

FAILS = []
CHECKED = []


def rec(ok, item, detail):
    CHECKED.append({"item": item, "ok": bool(ok), "detail": detail})
    if not ok:
        FAILS.append(f"{item}: {detail}")


def frac_digits(s):
    s = s.strip().lower()
    mant = s.split("e")[0] if "e" in s else s
    return len(mant.split(".")[1]) if "." in mant else 0


def one_ulp_match(value, literal, scale=1.0):
    """|value*scale - literal| <= 1.01 ulp at the literal's decimal count."""
    dec = frac_digits(literal)
    lit = float(literal)
    v = float(value) * scale
    return abs(v - lit) <= 1.01 * 10 ** (-dec)


def load_constants():
    with open(os.path.join(ART, "constants.json"), encoding="utf-8") as f:
        data = json.load(f)
    return {c["symbol"]: c["value"] for c in data["constants"]}


# tolerance windows, not derived constants (explicit whitelist with reasons)
WHITELIST = {
    "0.001947": "lower bound of the per-cycle decrement window (check braking_per_CYCLE)",
    "0.001949": "upper bound of the per-cycle decrement window",
    "0.000763": "lower bound of the per-revolution decrement window",
    "0.000765": "upper bound of the per-revolution decrement window",
}


def literal_scan(constants):
    """Part B: every long literal in the sources is derived."""
    targets = {
        "verification/lean4/CaptureCycle.lean": REPO,
        "verification/lean4/capture_cycle_check.py": REPO,
        "papers/correction-b/derivation/verify_capture_cycle.py": REPO,
    }
    lit_re = re.compile(r"(?<![\w.])\d+\.\d{6,}(?![\w.])")
    values = list(constants.values())
    total = 0
    for rel, root in targets.items():
        path = os.path.join(root, rel)
        text = open(path, encoding="utf-8").read()
        lits = sorted(set(lit_re.findall(text)))
        for lit in lits:
            total += 1
            if lit in WHITELIST:
                rec(True, f"{rel}::{lit}", f"whitelisted tolerance window — {WHITELIST[lit]}")
                continue
            matched = [name for name, v in constants.items()
                       if one_ulp_match(v, lit)
                       or one_ulp_match(v, lit, scale=100.0)
                       or one_ulp_match(v, lit, scale=0.01)]
            rec(bool(matched), f"{rel}::{lit}",
                f"derived as {matched[0]}" if matched
                else "NO canonical value matches this literal (hand-typed drift?)")
    return total


def json_string_match(constants, json_results, mapping, label):
    """Compare string constants of capture_cycle_lean.json to the ledger."""
    for key, symbol in mapping.items():
        if key not in json_results:
            rec(False, f"{label}:{key}", "key missing in capture_cycle_lean.json RESULTS")
            continue
        s = json_results[key]
        if isinstance(s, dict):
            continue
        dec = frac_digits(s)
        lit = float(s)
        if symbol not in constants:
            rec(False, f"{label}:{key}", f"symbol {symbol} missing in the ledger")
            continue
        v = float(constants[symbol])
        ok = abs(v - lit) <= max(1.01 * 10 ** (-dec), 10 ** (-45))
        rec(ok, f"{label}:{key}", f"{s[:24]}... vs {symbol}")


def _flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, str):
            out[key] = v
        elif isinstance(v, dict):
            out.update(_flatten(v, key))
    return out


def part_a(constants):
    res_path = os.path.join(REPO, "verification", "lean4", "results", "capture_cycle_lean.json")
    data = json.load(open(res_path, encoding="utf-8"))
    flat = _flatten(data.get("results", {}))
    mapping = {
        "b": "b", "chord_share": "chord_share",
        "theta_b_rad": "theta_b_rad", "theta_b_deg": "theta_b_deg",
        "cos_theta_b": "cos_theta_b", "braking_per_cycle": "braking_per_cycle",
        "gamma_step": "gamma_step", "T_cyc_over_T": "T_ratio",
        "eps_ratio": "eps_ratio_cycle", "kstar_ratio": "kstar_ratio_cycle",
        "eta_ratio_k41": "eta_ratio_k41",
        "chord_calibration_decrement": "chord_calibration_decrement",
        "dual_time_convention.per_revolution.factor": "decay_per_rev",
        "dual_time_convention.per_revolution.decrement": "braking_per_rev",
        "dual_time_convention.per_revolution.gamma": "gamma_rev",
        "dual_time_convention.per_revolution.e_fold_revolutions": "e_fold_revolutions",
        "dual_time_convention.per_revolution.eps_factor": "eps_factor_per_rev",
        "dual_time_convention.per_revolution.kstar_factor": "kstar_factor_per_rev",
    }
    for key, symbol in mapping.items():
        if key not in flat:
            rec(False, f"lean_results:{key}", "missing in capture_cycle_lean.json")
            continue
        s = flat[key]
        dec = frac_digits(s)
        v = float(constants[symbol])
        ok = abs(v - float(s)) <= max(1.01 * 10 ** (-dec), 10 ** (-45))
        rec(ok, f"lean_results:{key}", f"{s[:26]}... == {symbol} (ledger)")
    # per-cycle block of the dual convention
    dtc = flat
    for key, symbol in (("dual_time_convention.per_cycle.factor", "cos_theta_b"),
                        ("dual_time_convention.per_cycle.decrement", "braking_per_cycle"),
                        ("dual_time_convention.per_cycle.gamma", "gamma_step")):
        s = dtc.get(key)
        if s is None:
            rec(False, "lean_results:per_cycle." + key, "missing")
            continue
        dec = frac_digits(s)
        ok = abs(float(constants[symbol]) - float(s)) <= max(1.01 * 10 ** (-dec), 10 ** (-45))
        rec(ok, f"lean_results:per_cycle.{key}", f"{s[:26]}... == {symbol}")
    # the worst residual quoted in the RESULTS must equal the artifact's
    cc = json.load(open(os.path.join(REPO, "papers/correction-b/derivation/capture_cycle.json"), encoding="utf-8"))
    worst = float(cc["protocol_per_cycle"]["worst relative residual"])
    quoted = flat.get("triad_execution_worst_residual")
    if quoted:
        ok = abs(float(quoted) - worst) <= abs(worst) * 1e-6
        rec(ok, "lean_results:triad_execution_worst_residual",
            f"{quoted} vs artifact {worst:.6e}")
    # the check counter
    rec(data.get("failed") == 0 and data.get("skipped") == 0 and data.get("all_ok") is True,
        "lean_results:counter",
        f"passed {data.get('passed')}/{data.get('passed') + data.get('failed')}, "
        f"skipped {data.get('skipped')} (must be all real, none skipped)")


def part_c(constants):
    """Curated quotes of docs/AUDIT_FIXES.md vs ledger + executed artifacts."""
    doc = open(os.path.join(REPO, "verification/lean4/docs/AUDIT_FIXES.md"), encoding="utf-8").read()
    doc = doc.replace("\u2212", "-").replace("\u00d7", "x")  # unicode minus/times in the doc
    cc = json.load(open(os.path.join(REPO, "papers/correction-b/derivation/capture_cycle.json"), encoding="utf-8"))
    kt = json.load(open(os.path.join(REPO, "papers/correction-b/derivation/kirchhoff_triad.json"), encoding="utf-8"))
    lean = json.load(open(os.path.join(REPO, "verification/lean4/results/capture_cycle_lean.json"), encoding="utf-8"))
    checks = {c["name"]: c["detail"] for c in lean.get("checks", [])}

    def have(lit):
        return lit in doc, f"doc {'contains' if lit in doc else 'MISSES'} '{lit}'"

    # --- table quotes: (literal, ledger symbol, scale)
    table = [
        ("0.9980523967", "cos_theta_b", 1.0), ("0.9992361794", "decay_per_rev", 1.0),
        ("0.19476033", "braking_per_cycle", 100.0), ("0.07638206", "braking_per_rev", 100.0),
        ("1.9495023e-3", "gamma_step", 1.0), ("7.6411251e-4", "gamma_rev", 1.0),
        ("1308.7", "e_fold_revolutions", 1.0),
        ("0.99416856", "eps_ratio_cycle", 1.0), ("0.99771029", "eps_factor_per_rev", 1.0),
        ("0.228971", "eps_dec_per_rev", 100.0),
        ("0.99853894", "kstar_ratio_cycle", 1.0), ("0.99942708", "kstar_factor_per_rev", 1.0),
        ("0.057292", "kstar_dec_per_rev", 100.0),
        ("0.21609", "chord_share", 1.0), ("16.0304722295", "D_over_R", 1.0),
        ("0.0623811941210282", "b", 1.0), ("0.0623811941", "b", 1.0),
        ("2.3628", "chord_calibration_decrement", 100.0),
    ]
    for lit, sym, scale in table:
        present, detail = have(lit)
        ok = present and one_ulp_match(constants[sym], lit, scale=scale)
        rec(ok, f"doc_table:{lit}", f"{sym} ({'x'+str(int(scale)) if scale != 1.0 else 'direct'}) — {detail}")

    # --- residual claims vs the executed artifacts
    worst = float(cc["protocol_per_cycle"]["worst relative residual"])
    rec(abs(worst - 7.6128e-12) <= 5e-16, "doc_residual:triad_execution_cos8",
        f"doc '7.6128e-12' vs artifact {worst:.6e}")
    detail = checks.get("triad_execution_p2_rate", "")
    m = re.search(r"deviation ([0-9.e+-]+)", detail)
    if m:
        rate = float(m.group(1))
        # the doc quotes 3 significant figures: 1.576e-13 -> 1.58e-13;
        # tolerance = half ulp at the quoted precision (0.005 x 1e-13)
        rec(abs(rate - 1.58e-13) <= 5e-16, "doc_residual:triad_execution_p2_rate",
            f"doc '1.58e-13' vs check detail {rate:.3e} (3-s.f. rounding)")
    else:
        rec(False, "doc_residual:triad_execution_p2_rate", "rate not found in the check detail")
    detail = checks.get("triad_execution_p4_equilateral", "")
    m = re.search(r"= ([0-9.e+-]+) $", detail) or re.search(r"= ([0-9.e+-]+)", detail)
    if m:
        side = float(m.group(1))
        rec(side < 1e-12 and abs(side - 2.22e-16) <= 1e-17, "doc_residual:triad_execution_p4_equilateral",
            f"doc '2.22e-16' vs check detail {side:.3e}")
    sp = cc["skeleton_path"]["abs residual"]
    rec(abs(sp - 5.71e-10) <= 5e-13, "doc_residual:skeleton_path",
        f"doc '5.71e-10' vs artifact {sp:.3e}")

    # --- the dual-convention conversion, recomputed at 40 dps:
    # the RATES convert exactly: gamma_step / gamma_rev = T_ratio;
    # the DECREMENTS do not (their ratio carries a O(gamma) correction:
    # (1-e^-g)/(1-e^(-g/T)) = T*(1 - g(T-1)/(2T) + O(g^2)) ~= 2.5498),
    # and nothing in the documentation claims otherwise
    from mpmath import mp, mpf
    mp.dps = 40
    g_c = mpf(constants["gamma_step"])
    g_r = mpf(constants["gamma_rev"])
    tr = mpf(constants["T_ratio"])
    rec(abs(g_c / g_r - tr) < mpf(10) ** (-30), "doc:convention_ratio_exact",
        f"gamma_step/gamma_rev = {mp.nstr(g_c / g_r, 20)} = T_ratio (exact conversion)")
    dec_c = mpf(constants["braking_per_cycle"])
    dec_r = mpf(constants["braking_per_rev"])
    ratio = dec_c / dec_r
    rec(abs(ratio / tr - 1) < mpf("0.01"), "doc:convention_ratio_decrements",
        f"decrement ratio {mp.nstr(ratio, 10)} ~= T_ratio (2nd-order: not exact, "
        "the doc quotes the rates, which convert exactly)")

    # --- chord-share rejection factor
    ratio_ch = float(constants["chord_calibration_decrement"]) / float(constants["braking_per_cycle"])
    rec(abs(ratio_ch - 12.13) <= 0.005 and "12.13" in doc, "doc:chord_rejection_factor",
        f"doc '12.13x' vs computed {ratio_ch:.4f}")


def part_d(constants):
    vc = open(os.path.join(REPO, "papers/correction-b/derivation/verify_capture_cycle.py"), encoding="utf-8").read()
    m = re.search(r'REPO_DIGITS = "([0-9.]+)"', vc)
    ok = False
    detail = "REPO_DIGITS literal not found"
    if m:
        digits = m.group(1)
        b_str = constants["b"][:50]
        ok = digits[:49] == b_str[:49]
        detail = f"REPO_DIGITS {digits[:20]}... {'==' if ok else '!='} ledger b"
    rec(ok, "repo_digits:verify_capture_cycle", detail)


def main():
    constants = load_constants()
    n_lit = literal_scan(constants)
    part_a(constants)
    part_c(constants)
    part_d(constants)
    passed = sum(1 for c in CHECKED if c["ok"])
    out = {
        "audit": "verification/pipeline/steps/crosscheck_numbers.py",
        "ledger": "runstate/artifacts/constants.json (80 dps)",
        "literals_scanned": n_lit,
        "items_checked": len(CHECKED),
        "passed": passed,
        "failed": len(FAILS),
        "checks": CHECKED,
        "ok": len(FAILS) == 0,
    }
    os.makedirs(ART, exist_ok=True)
    with open(os.path.join(ART, "crosscheck.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    for item in CHECKED:
        if not item["ok"]:
            print(f"FAIL  {item['item']}: {item['detail']}")
    print(f"\n{'CROSSCHECK OK' if not FAILS else 'CROSSCHECK FAILED'} — "
          f"{passed}/{len(CHECKED)} items ({n_lit} source literals all derived), "
          f"{len(FAILS)} failures")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
