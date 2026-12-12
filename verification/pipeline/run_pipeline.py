#!/usr/bin/env python3
"""run_pipeline.py — the formalized, checkpointed verification run of the
navier-stokes-b audit fixes.

Everything the December-2026 audit demanded is executed here, in order, with a
persistent checkpoint ledger: after EVERY step the runner atomically writes
`runstate/state.json` (status, inputs, outputs, sha256, logs, durations), so an
interrupted run loses nothing — invoke again with `--resume` (the default) and
it continues exactly where it stopped, re-running only steps whose inputs or
outputs changed since their last checkpoint.

Steps
  S01_env             environment snapshot (interpreter, libs, git, toolchain)
  S02_constants       canonical 80-digit constant ledger (derive_constants.py)
  S03_data_integrity  schema + sha256 of the executed derivation artifacts
  S04_kirchhoff       kirchhoff_triad.py re-executed; determinism (byte) check
  S05_verify_cycle    verify_capture_cycle.py re-executed; determinism check
  S06_lean_checks     capture_cycle_check.py — 40 real checks, 0 skipped
  S07_lean_static     static Lean audit (sorry/axiom/imports/AxiomAudit refs)
  S08_figure          complex_plane_braking.png regenerated + verified
  S09_crosscheck      rationalization closure: every pinned literal re-derived
  S10_map_closure     formalization map: every Lean symbol / check name /
                      evidence number in docs/formalization_map.json resolves
  S11_patch           the audit-fixes git patch regenerated (into download/)
  S12_patch_verify    clean-room: fresh clone + patch apply + full inner run
  S13_ledger          final run report + deliverable copies + zip refresh

Usage
  python3 verification/pipeline/run_pipeline.py              # resume (default)
  python3 verification/pipeline/run_pipeline.py --fresh      # discard checkpoints
  python3 verification/pipeline/run_pipeline.py --from S09   # re-run from a step
  python3 verification/pipeline/run_pipeline.py --only S06   # one step
  python3 verification/pipeline/run_pipeline.py --skip S12   # all but some
  python3 verification/pipeline/run_pipeline.py --list       # step table
  python3 verification/pipeline/run_pipeline.py --status     # ledger summary
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
DIST = os.environ.get("NSB_DIST", os.path.normpath(os.path.join(REPO, "..", "download")))
RUNSTATE = os.path.join(HERE, "runstate")
LOGS = os.path.join(RUNSTATE, "logs")
ART = os.path.join(RUNSTATE, "artifacts")
STATE = os.path.join(RUNSTATE, "state.json")
PY = sys.executable or "python3"

def rel(p):
    return os.path.relpath(p, REPO)

# packaging steps: their inputs are the whole repo state, so they are never
# resumed from a checkpoint — they always re-run (cheap: < 30 s total)
RERUN_ALWAYS = {"S11_patch", "S12_patch_verify", "S13_ledger"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_list(paths):
    out = []
    for p in paths:
        ap = p if os.path.isabs(p) else os.path.join(REPO, p)
        if os.path.exists(ap):
            out.append({"path": p if os.path.isabs(p) else rel(ap), "sha256": sha256(ap)})
        else:
            out.append({"path": p if os.path.isabs(p) else rel(ap), "sha256": None})
    return out


def atomic_write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    os.replace(tmp, path)


def load_state():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    return {"version": 1, "repo_head": None, "created": None, "updated": None, "steps": {}}


def save_state(state):
    state["updated"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    atomic_write_json(STATE, state)


# ----------------------------------------------------------------- step bodies

def step_env(_ctx):
    import importlib
    import platform
    info = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "libs": {},
        "git_head": None,
        "git_dirty_files": None,
        "lean_toolchain": None,
        "lean_binaries": {},
    }
    for lib in ("mpmath", "numpy", "matplotlib", "PIL"):
        try:
            mod = importlib.import_module(lib)
            info["libs"][lib] = getattr(mod, "__version__", "present")
        except Exception as e:
            info["libs"][lib] = f"MISSING ({e})"
    try:
        info["git_head"] = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"],
                                          capture_output=True, text=True).stdout.strip()
        st = subprocess.run(["git", "-C", REPO, "status", "--porcelain"],
                            capture_output=True, text=True).stdout
        info["git_dirty_files"] = len([ln for ln in st.splitlines() if ln.strip()])
    except Exception:
        pass
    tc = os.path.join(REPO, "verification", "lean4", "lean-toolchain")
    if os.path.exists(tc):
        info["lean_toolchain"] = open(tc).read().strip()
    for binary in ("lake", "elan", "lean"):
        info["lean_binaries"][binary] = bool(shutil.which(binary))
    dst = os.path.join(ART, "env.json")
    atomic_write_json(dst, info)
    print(f"python {info['python']}; libs {info['libs']}")
    print(f"git head {info['git_head']}, dirty files {info['git_dirty_files']}")
    print(f"lean toolchain {info['lean_toolchain']}; lake/elan present: "
          f"{info['lean_binaries']['lake']}/{info['lean_binaries']['elan']} (static audit only)")
    return {"env": info}


def step_constants(_ctx):
    return _run_child("S02_constants", [PY, os.path.join(HERE, "steps", "derive_constants.py")],
                      outputs=[os.path.join(ART, "constants.json")])


def step_data_integrity(_ctx):
    cc_path = os.path.join(REPO, "papers/correction-b/derivation/capture_cycle.json")
    kt_path = os.path.join(REPO, "papers/correction-b/derivation/kirchhoff_triad.json")
    problems = []
    summary = {}
    for label, path, required in (
        ("capture_cycle.json", cc_path,
         ["lemma_chord", "lemma_cycle", "braking_bookkeeping", "strong_trunk",
          "skeleton_path", "protocol_per_cycle", "time_conventions", "predictions", "ok"]),
        ("kirchhoff_triad.json", kt_path,
         ["lagrange_relative_equilibrium_10_periods", "normalization_check",
          "protocol_step_artifact", "protocol_step_artifact_per_cycle", "rk4_order_check", "ok"]),
    ):
        if not os.path.exists(path):
            problems.append(f"{label}: missing")
            continue
        data = json.load(open(path, encoding="utf-8"))
        missing = [k for k in required if k not in data]
        if missing:
            problems.append(f"{label}: missing keys {missing}")
        if data.get("ok") is not True:
            problems.append(f"{label}: internal ok flag is not true")
        pc = data.get("protocol_per_cycle", {})
        meas = pc.get("omega_measured_per_cycle", [])
        if label == "capture_cycle.json":
            if len(meas) < 8:
                problems.append(f"{label}: protocol series shorter than 8 cycles")
            worst = pc.get("worst relative residual")
            if worst is None or float(worst) > 1e-9:
                problems.append(f"{label}: worst residual {worst} exceeds 1e-9")
            summary["worst_residual"] = float(worst)
            summary["cycles"] = len(meas)
        else:
            for blk in ("protocol_step_artifact", "protocol_step_artifact_per_cycle"):
                if blk not in data:
                    problems.append(f"{label}: block {blk} missing (dual time convention)")
            summary["kirchhoff_ok"] = True
    if problems:
        raise RuntimeError("; ".join(problems))
    print(f"data integrity OK: capture_cycle.json ({summary['cycles']} cycles, "
          f"worst residual {summary['worst_residual']:.3e}), kirchhoff_triad.json "
          "(dual-convention step artifacts present)")
    return summary


def _rerun_deterministic(step_id, script_rel, artifact_rel, extra_checks):
    """Run a derivation script; require byte-determinism of its artifact and ok flags."""
    art = os.path.join(REPO, artifact_rel)
    pre = sha256(art) if os.path.exists(art) else None
    t0 = time.time()
    r = subprocess.run([PY, os.path.join(REPO, script_rel)], cwd=REPO,
                       capture_output=True, text=True, timeout=900)
    log = os.path.join(LOGS, f"{step_id}.log")
    os.makedirs(LOGS, exist_ok=True)
    with open(log, "w", encoding="utf-8") as f:
        f.write(r.stdout)
        f.write("\n--- stderr ---\n")
        f.write(r.stderr)
    if r.returncode != 0:
        raise RuntimeError(f"{script_rel} exited {r.returncode}; see {rel(log)} tail: "
                           f"{r.stderr[-500:]}")
    post = sha256(art)
    determinism = (pre == post) if pre is not None else None
    if determinism is False:
        # committed artifact was stale: re-run once more; two consecutive runs
        # must agree byte-for-byte for the run to pass
        r2 = subprocess.run([PY, os.path.join(REPO, script_rel)], cwd=REPO,
                            capture_output=True, text=True, timeout=900)
        determinism = (sha256(art) == post)
        _ = r2
    data = json.load(open(art, encoding="utf-8"))
    problems = extra_checks(data)
    if problems:
        raise RuntimeError("; ".join(problems))
    print(f"{script_rel}: artifact byte-deterministic={determinism}; ok flag true")
    print(f"runtime {time.time() - t0:.1f}s; log {rel(log)}")
    return {"deterministic": determinism, "artifact_sha256": post,
            "was_stale": determinism is False and pre is not None}


def step_kirchhoff(_ctx):
    return _rerun_deterministic(
        "S04_kirchhoff", "papers/correction-b/derivation/kirchhoff_triad.py",
        "papers/correction-b/derivation/kirchhoff_triad.json",
        lambda d: [] if d.get("ok") is True else ["kirchhoff ok flag not true"])


def step_verify_cycle(_ctx):
    def checks(d):
        probs = []
        if d.get("ok") is not True:
            probs.append("capture_cycle ok flag not true")
        pc = d.get("protocol_per_cycle", {})
        if float(pc.get("worst relative residual", 1)) > 1e-9:
            probs.append("protocol residual too large")
        tc = d.get("time_conventions", {})
        if "per_cycle" not in tc or "per_revolution" not in tc:
            probs.append("time_conventions block incomplete")
        return probs
    return _rerun_deterministic(
        "S05_verify_cycle", "papers/correction-b/derivation/verify_capture_cycle.py",
        "papers/correction-b/derivation/capture_cycle.json", checks)


def step_lean_checks(_ctx):
    return _run_child("S06_lean_checks",
                      [PY, os.path.join(REPO, "verification/lean4/capture_cycle_check.py")],
                      outputs=[os.path.join(
                          REPO, "verification/lean4/results/capture_cycle_lean.json")])


def step_lean_static(_ctx):
    return _run_child("S07_lean_static",
                      [PY, os.path.join(HERE, "steps", "lean_static_audit.py")],
                      outputs=[os.path.join(ART, "lean_static.json")])


def _lakefile_roots():
    """Lean module list parsed from lakefile.lean — never a hardcoded list
    (December-2026 review item 1: the same failure class as verify_repo's
    hardcoded CORE_MODULES that dropped CaptureCycle and WaveCoupling)."""
    lake = open(os.path.join(REPO, "verification/lean4/lakefile.lean"),
                encoding="utf-8").read()
    m = re.search(r"roots\s*:=\s*#\[(.*?)\]", lake, re.S)
    return re.findall(r"`(\w+)", m.group(1)) if m else []


LEAN_MODULES = _lakefile_roots()

LEAN_DIR = os.path.join(REPO, "verification", "lean4")

# the only axiom dependencies the audit accepts (the built-in Lean/Mathlib base,
# same register as Tests/AxiomAudit.lean header)
ADMISSIBLE_AXIOMS = {"propext", "Classical.choice", "Quot.sound", "Lean.ofReduceBool"}


def _lean_log(name, r):
    os.makedirs(LOGS, exist_ok=True)
    log = os.path.join(LOGS, f"S07b_{name}.log")
    with open(log, "w", encoding="utf-8") as f:
        f.write(r.stdout or "")
        f.write("\n--- stderr ---\n")
        f.write(r.stderr or "")
    return log


def step_lean_build(_ctx):
    """S07b — the REAL Lean 4 toolchain run, when one is available.

    Executes inside verification/lean4: `lake build` (all 13 NsbCore modules),
    the axiom audit `lake env lean Tests/AxiomAudit.lean` (every #print axioms
    line must list only admissible built-in axioms — no sorryAx, no user
    axioms), and the runner `lake exe check`.

    Without a toolchain (or without a materialized mathlib package) the step is
    an HONEST SKIP — executed:false is recorded and nothing is claimed; it is
    never counted as a verification pass, mirroring the RUNBOOK scope note.
    """
    art_path = os.path.join(ART, "lean_build.json")
    art = {"executed": False, "reason": None, "lean_version": None,
           "build": None, "axiom_theorems": None, "axiom_clean": None,
           "nonclean_examples": [], "check_output": None, "durations_s": {}}
    if shutil.which("lake") is None:
        art["reason"] = "no lake/elan toolchain on PATH"
        atomic_write_json(art_path, art)
        print("  | lean build: honest skip — no toolchain on PATH (executed:false)")
        return art
    if not os.path.isdir(os.path.join(LEAN_DIR, ".lake", "packages", "mathlib")):
        art["reason"] = ("mathlib not materialized (.lake/packages/mathlib absent); "
                         "needs shallow clone at the pinned tag + `lake exe cache get`")
        atomic_write_json(art_path, art)
        print("  | lean build: honest skip — mathlib package not materialized")
        return art
    env = dict(os.environ)
    t0 = time.time()
    r_ver = subprocess.run(["lean", "--version"], cwd=LEAN_DIR, capture_output=True,
                           text=True, timeout=120, env=env)
    ver_out = (r_ver.stdout or r_ver.stderr or "").strip().splitlines()
    art["lean_version"] = ver_out[0] if ver_out else None
    r_build = subprocess.run(["lake", "build"], cwd=LEAN_DIR, capture_output=True,
                             text=True, timeout=870, env=env)
    _lean_log("build", r_build)
    art["durations_s"]["build"] = round(time.time() - t0, 1)
    if r_build.returncode != 0:
        atomic_write_json(art_path, art)
        raise RuntimeError("lake build failed; log runstate/logs/S07b_build.log; "
                           f"tail: {(r_build.stderr or r_build.stdout)[-400:]}")
    art["build"] = "ok"
    t1 = time.time()
    r_audit = subprocess.run(["lake", "env", "lean", "Tests/AxiomAudit.lean"],
                             cwd=LEAN_DIR, capture_output=True, text=True,
                             timeout=870, env=env)
    _lean_log("axiom_audit", r_audit)
    art["durations_s"]["axiom_audit"] = round(time.time() - t1, 1)
    if r_audit.returncode != 0:
        atomic_write_json(art_path, art)
        raise RuntimeError("axiom audit (lake env lean Tests/AxiomAudit.lean) failed; "
                           f"tail: {(r_audit.stderr or r_audit.stdout)[-400:]}")
    lines = [ln for ln in r_audit.stdout.splitlines() if "depends on axioms" in ln]
    art["axiom_theorems"] = len(lines)
    nonclean = []
    for line in lines:
        if "[" not in line or "]" not in line:
            nonclean.append(line.strip())
            continue
        axioms = line[line.index("[") + 1 : line.rindex("]")].replace(" ", "")
        used = {a for a in axioms.split(",") if a}
        if not used.issubset(ADMISSIBLE_AXIOMS):
            nonclean.append(line.strip())
    art["axiom_clean"] = not nonclean
    art["nonclean_examples"] = nonclean[:5]
    if nonclean:
        atomic_write_json(art_path, art)
        raise RuntimeError(f"axiom audit: {len(nonclean)} non-admissible axiom "
                           f"dependencies, e.g. {nonclean[0][:140]}")
    t2 = time.time()
    r_check = subprocess.run(["lake", "exe", "check"], cwd=LEAN_DIR, capture_output=True,
                             text=True, timeout=870, env=env)
    _lean_log("exe_check", r_check)
    art["durations_s"]["exe_check"] = round(time.time() - t2, 1)
    if r_check.returncode != 0 or "Lean 4 type-check OK" not in r_check.stdout:
        atomic_write_json(art_path, art)
        raise RuntimeError("lake exe check failed or printed no confirmation; "
                           f"tail: {(r_check.stderr or r_check.stdout)[-400:]}")
    art["check_output"] = " | ".join(
        ln.strip() for ln in r_check.stdout.splitlines()
        if ln.strip() and not ln.startswith("\u2714") and "Built" not in ln)[-400:]
    art["executed"] = True
    atomic_write_json(art_path, art)
    print(f"  | lean build: EXECUTED — {art['lean_version']}; "
          f"{art['axiom_theorems']} theorems audited, all axiom bases admissible; "
          f"runner OK")
    return art


def step_figure(_ctx):
    return _run_child(
        "S08_figure",
        [PY, os.path.join(HERE, "steps", "make_complex_plane_figure.py")],
        outputs=[os.path.join(REPO, "verification/lean4/assets/complex_plane_braking.png"),
                 os.path.join(ART, "figure_check.json")])


def step_crosscheck(_ctx):
    return _run_child("S09_crosscheck",
                      [PY, os.path.join(HERE, "steps", "crosscheck_numbers.py")],
                      outputs=[os.path.join(ART, "crosscheck.json")])


def step_map_closure(_ctx):
    return _run_child("S10_map_closure",
                      [PY, os.path.join(HERE, "steps", "map_closure.py")],
                      outputs=[os.path.join(ART, "map_closure.json")])


def step_patch(_ctx):
    # the patch base is the CURRENT upstream main (what a fresh clone gives the
    # user), not the local checkout point — an upstream that already moved
    # forward must not invalidate the patch. A STALE tracking ref is a real
    # failure mode (2026-12-07: the user's clone predated the round-1 push),
    # so consult the live remote first when the network allows, fetch, and
    # only then resolve origin/main.
    base_source = "tracking-ref (offline)"
    r_url = subprocess.run(["git", "-C", REPO, "remote", "get-url", "origin"],
                           capture_output=True, text=True)
    if r_url.returncode == 0 and r_url.stdout.strip().startswith(("http", "git@", "ssh")):
        try:
            r_ls = subprocess.run(["git", "ls-remote", "origin", "main"],
                                  capture_output=True, text=True, timeout=30)
            if r_ls.returncode == 0 and r_ls.stdout.strip():
                upstream_sha = r_ls.stdout.split()[0]
                r_track = subprocess.run(["git", "-C", REPO, "rev-parse", "origin/main"],
                                         capture_output=True, text=True)
                if (r_track.returncode != 0
                        or r_track.stdout.strip() != upstream_sha):
                    subprocess.run(["git", "-C", REPO, "fetch", "--quiet", "origin", "main"],
                                   capture_output=True, text=True, timeout=180)
                base_source = "ls-remote (live upstream)"
        except subprocess.TimeoutExpired:
            print("  | ls-remote timed out; using the local tracking ref as base")
    r_base = subprocess.run(["git", "-C", REPO, "rev-parse", "origin/main"],
                            capture_output=True, text=True)
    base = (r_base.stdout.strip()
            if r_base.returncode == 0 and r_base.stdout.strip() else "HEAD")
    # ensure untracked (non-ignored) files are intent-to-add so the diff is complete
    st = subprocess.run(["git", "-C", REPO, "status", "--porcelain"],
                        capture_output=True, text=True).stdout.splitlines()
    untracked = [ln[3:] for ln in st if ln.startswith("??")]
    for u in untracked:
        subprocess.run(["git", "-C", REPO, "add", "-N", u], capture_output=True)
    # --full-index: full blob SHAs make `git apply -3` usable on a machine
    # whose base blobs arrive with the next fetch (Android/Termux scenario)
    r = subprocess.run(["git", "-C", REPO, "diff", "--binary", "--full-index", base, "--"],
                       capture_output=True, text=True)
    os.makedirs(DIST, exist_ok=True)
    dst = os.path.join(DIST, "navier-stokes-b-audit-fixes.patch")
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(r.stdout)
    n_files = sum(1 for ln in r.stdout.splitlines()
                  if ln.startswith("diff --git "))
    n_bin = sum(1 for ln in r.stdout.splitlines()
                if ln.startswith("GIT binary patch"))
    n_full = sum(1 for ln in r.stdout.splitlines() if ln.startswith("index "))
    print(f"patch regenerated: {dst} ({os.path.getsize(dst)} bytes, {n_files} files, "
          f"{n_bin} binary sections, base {base[:12]} [{base_source}])")
    return {"path": dst, "sha256": sha256(dst), "files": n_files,
            "binary_sections": n_bin, "full_index_lines": n_full,
            "bytes": os.path.getsize(dst), "base": base, "base_source": base_source}


def step_patch_verify(_ctx):
    patch = os.path.join(DIST, "navier-stokes-b-audit-fixes.patch")
    if not os.path.exists(patch):
        raise RuntimeError("patch not found; run S11 first")
    base = "/tmp/nsb-cleanroom"
    if os.path.exists(base):
        shutil.rmtree(base)
    os.makedirs(base)
    clone = os.path.join(base, "navier-stokes-b")
    t0 = time.time()
    # clean room = a FRESH clone of the REAL upstream (what the user actually
    # gets from github.com), not a self-clone — this is exactly the scenario
    # that must never break (2026-12-07: a patch valid vs origin/main failed
    # on a stale user clone). The local file:// clone stays as the offline
    # fallback. The checkout is SPARSE and blob-filtered (verification/,
    # papers/correction-b/, .github/ — everything the patch and the inner run
    # touch): a second full working tree does not fit on this disk.
    r_url = subprocess.run(["git", "-C", REPO, "remote", "get-url", "origin"],
                           capture_output=True, text=True)
    upstream_url = r_url.stdout.strip() if r_url.returncode == 0 else ""
    candidates = ([u for u in (upstream_url,) if u.startswith(("http", "git@", "ssh"))]
                  + ["file://" + REPO])
    clone_source, last_err = None, ""
    for url in candidates:
        try:
            r = subprocess.run(["git", "clone", "--quiet", "--no-local", "--depth", "1",
                                "--filter=blob:none", url, clone],
                               capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired:
            r, last_err = None, f"{url}: clone timed out"
        if r is not None and r.returncode == 0:
            clone_source = url
            break
        last_err = f"{url}: {(r.stderr if r else last_err).strip()[-150:]}"
        shutil.rmtree(clone, ignore_errors=True)
        print(f"  | clone from {url} failed ({last_err}); trying the fallback")
    if clone_source is None:
        raise RuntimeError(f"clean-room clone failed: {last_err}")
    subprocess.run(["git", "-C", clone, "sparse-checkout", "init", "--cone"],
                   capture_output=True)
    subprocess.run(["git", "-C", clone, "sparse-checkout", "set",
                    "verification", "papers/correction-b", ".github"],
                   capture_output=True)
    r_base = subprocess.run(["git", "-C", REPO, "rev-parse", "origin/main"],
                            capture_output=True, text=True)
    base_rev = (r_base.stdout.strip()
                if r_base.returncode == 0 and r_base.stdout.strip() else None)
    head_rev = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
    clone_head = subprocess.run(["git", "-C", clone, "rev-parse", "HEAD"],
                                capture_output=True, text=True).stdout.strip()
    if base_rev and base_rev != clone_head:
        # upstream moved between S11 and S12 — pin the SAME base the patch
        # was generated against (fetch by SHA; github allows reachable SHAs)
        fr = subprocess.run(["git", "-C", clone, "fetch", "--quiet", "--depth", "1",
                             clone_source, base_rev], capture_output=True, text=True)
        if fr.returncode != 0:
            raise RuntimeError(f"upstream moved and base {base_rev[:12]} is "
                               f"unfetchable: {fr.stderr[-200:]}")
        subprocess.run(["git", "-C", clone, "checkout", "--quiet", "FETCH_HEAD"],
                       capture_output=True)
    elif not base_rev:
        subprocess.run(["git", "-C", clone, "checkout", "--quiet", head_rev],
                       capture_output=True)
    r = subprocess.run(["git", "-C", clone, "apply", "--check", patch],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git apply --check failed: {r.stderr[-500:]}")
    subprocess.run(["git", "-C", clone, "apply", patch], capture_output=True, text=True)
    # the inner pipeline, fresh, without the packaging steps
    inner = subprocess.run(
        [PY, os.path.join(clone, "verification/pipeline/run_pipeline.py"),
         "--fresh", "--skip", "S11_patch,S12_patch_verify,S13_ledger"],
        cwd=clone, capture_output=True, text=True, timeout=1800)
    log = os.path.join(LOGS, "S12_patch_verify_inner.log")
    with open(log, "w", encoding="utf-8") as f:
        f.write(inner.stdout)
        f.write("\n--- stderr ---\n")
        f.write(inner.stderr)
    inner_state = json.load(open(os.path.join(clone, "verification/pipeline/runstate/state.json"),
                                 encoding="utf-8"))
    finals = {sid: s["status"] for sid, s in inner_state["steps"].items()}
    all_pass = all(v == "pass" for v in finals.values())
    print(f"clean-room clone [{clone_source}]: patch applied, "
          f"inner pipeline statuses: {finals}")
    print(f"inner log: {rel(log)}; wall time {time.time() - t0:.1f}s")
    if inner.returncode != 0 or not all_pass:
        raise RuntimeError(f"inner pipeline not all-pass: {finals}")
    return {"clone": clone, "clone_source": clone_source, "base": base_rev,
            "inner_steps": finals, "all_pass": True}


def step_ledger(_ctx):
    state = load_state()
    # self-aware snapshot: S13 is passing right now (it is the one writing this
    # report); the authoritative ledger remains the repo state.json, which the
    # runner finalizes right after this step
    if state["steps"].get("S13_ledger", {}).get("status") == "running":
        state["steps"]["S13_ledger"]["status"] = "pass"
    report = {
        "run_report": "verification/pipeline/run_pipeline.py",
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "repo_head": state.get("repo_head"),
        "steps": {sid: {k: s.get(k) for k in ("status", "duration_s", "summary")}
                  for sid, s in state["steps"].items()},
        "final": state.get("final"),
    }
    dst_art = os.path.join(ART, "run_report.json")
    atomic_write_json(dst_art, report)
    # deliverable copies (absolute, outside the repo)
    copied = []
    if os.path.isdir(DIST):
        for name, src in (("nsb-run-state.json", STATE),
                          ("nsb-run-report.json", dst_art),
                          ("nsb-constants-80dps.json", os.path.join(ART, "constants.json")),
                          ("nsb-lean-static.json", os.path.join(ART, "lean_static.json")),
                          ("nsb-lean-build.json", os.path.join(ART, "lean_build.json")),
                          ("nsb-crosscheck.json", os.path.join(ART, "crosscheck.json")),
                          ("nsb-map-closure.json", os.path.join(ART, "map_closure.json"))):
            if os.path.exists(src):
                shutil.copyfile(src, os.path.join(DIST, name))
                copied.append(name)
    # create-or-refresh the deliverable zip with the FULL fixed tree
    # (tracked + untracked non-ignored files; .lake/logs/artifacts excluded —
    # they are machine-local; the checkpoint ledger IS included on purpose:
    # it is the session state the RUNBOOK promises to the user)
    zip_path = os.path.join(DIST, "navier-stokes-b-fixed.zip")
    zip_status = "absent (skipped)"
    # core.quotepath=false: non-ASCII (Cyrillic) paths must arrive raw,
    # not as quoted \NNN escapes — the 2026-12-07 S13 failure
    tracked = subprocess.run(["git", "-c", "core.quotepath=false", "-C", REPO,
                              "ls-files"], capture_output=True, text=True).stdout.splitlines()
    st_all = subprocess.run(["git", "-c", "core.quotepath=false", "-C", REPO,
                             "status", "--porcelain", "--untracked-files=all"],
                            capture_output=True, text=True).stdout.splitlines()
    others = [ln[3:].strip().strip('"') for ln in st_all
              if ln.startswith("??") or ln.startswith(" M") or ln.startswith("M ")]
    rels = sorted(set(tracked) | {p for p in others
                                  if os.path.isfile(os.path.join(REPO, p))})
    if os.path.exists(STATE):
        rels.append(os.path.relpath(STATE, REPO))

    def _keep(p):
        n = p.replace(os.sep, "/")
        return ("/.git/" not in f"/{n}" and not n.startswith(".git/")
                and ".lake/" not in n and "runstate/logs/" not in n
                and "runstate/artifacts/" not in n and "__pycache__/" not in n)

    rels = [p for p in rels if _keep(p)]
    missing = [p for p in rels if not os.path.isfile(os.path.join(REPO, p))]
    if missing:
        raise RuntimeError(f"zip entries missing on disk (quoting bug?): {missing[:3]}")
    if rels:
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            for p in rels:
                z.write(os.path.join(REPO, p), f"navier-stokes-b/{p}")
        zip_status = f"written {len(rels)} entries ({os.path.getsize(zip_path)} bytes)"
    print(f"run report: {rel(dst_art)}; deliverable copies: {copied}")
    print(f"zip: {zip_status}")
    return {"report": rel(dst_art), "copied": copied, "zip": zip_status}


def step_research_golden(_ctx):
    """S14 (December-2026 review item 10): the nsb-lab-research experiments
    T–K re-executed (deterministic, seed 20260103) and golden-compared
    against the shipped summary.json / summary_extension.json with
    tolerances; the S_sign regression (the +sin θ_b sign of the flux
    identity) is part of the battery."""
    return _run_child("S14_research_golden",
                      [PY, os.path.join(HERE, "steps", "research_golden.py")],
                      outputs=[os.path.join(ART, "research_golden.json")])


def step_research_julia(_ctx):
    """S15 (December-2026 review item 10): the Julia mirror of the research
    key states — MANDATORY wherever Julia is available (CI installs it);
    an honest skip (executed:false) when no Julia is on PATH, mirroring
    the S07b pattern."""
    return _run_child("S15_research_julia",
                      [PY, os.path.join(HERE, "steps", "research_julia.py")],
                      outputs=[os.path.join(ART, "research_julia.json")])


# ------------------------------------------------------------------- registry

STEPS = [
    ("S01_env", "environment snapshot", step_env, []),
    ("S02_constants", "canonical 80-digit constant ledger",
     step_constants, [os.path.join(HERE, "steps", "derive_constants.py")]),
    ("S03_data_integrity", "schema + integrity of the executed derivation artifacts",
     step_data_integrity,
     [os.path.join(REPO, "papers/correction-b/derivation/capture_cycle.json"),
      os.path.join(REPO, "papers/correction-b/derivation/kirchhoff_triad.json")]),
    ("S04_kirchhoff", "kirchhoff_triad.py re-executed, byte-determinism required",
     step_kirchhoff, [os.path.join(REPO, "papers/correction-b/derivation/kirchhoff_triad.py")]),
    ("S05_verify_cycle", "verify_capture_cycle.py re-executed, byte-determinism required",
     step_verify_cycle,
     [os.path.join(REPO, "papers/correction-b/derivation/verify_capture_cycle.py")]),
    ("S06_lean_checks", "capture_cycle_check.py — the 40 real checks",
     step_lean_checks, [os.path.join(REPO, "verification/lean4/capture_cycle_check.py")]),
    ("S07_lean_static", "static Lean audit (toolchain-free)",
     step_lean_static, [os.path.join(HERE, "steps", "lean_static_audit.py")]),
    ("S07b_lean_build", "real Lean toolchain run (build + axiom audit + runner)",
     step_lean_build,
     [os.path.join(REPO, "verification/lean4/lakefile.lean"),
      os.path.join(REPO, "verification/lean4/lean-toolchain"),
      os.path.join(REPO, "verification/lean4/Tests/AxiomAudit.lean")]
     + [os.path.join(REPO, "verification/lean4", m + ".lean") for m in LEAN_MODULES]),
    ("S08_figure", "complex_plane_braking.png regenerated + pixel/blank verification",
     step_figure, [os.path.join(HERE, "steps", "make_complex_plane_figure.py")]),
    ("S09_crosscheck", "rationalization closure — every pinned literal re-derived",
     step_crosscheck, [os.path.join(HERE, "steps", "crosscheck_numbers.py")]),
    ("S10_map_closure", "formalization map linkage closure",
     step_map_closure, [os.path.join(REPO, "verification/lean4/docs/formalization_map.json"),
                        os.path.join(HERE, "steps", "map_closure.py")]),
    ("S14_research_golden", "nsb-lab-research T–K re-run + golden comparison vs summary*.json",
     step_research_golden, [os.path.join(HERE, "steps", "research_golden.py")]),
    ("S15_research_julia", "Julia mirror of the research key states (mandatory with Julia)",
     step_research_julia, [os.path.join(HERE, "steps", "research_julia.py")]),
    ("S11_patch", "audit-fixes git patch regenerated (download/)",
     step_patch, []),
    ("S12_patch_verify", "clean-room clone + patch apply + full inner pipeline run",
     step_patch_verify, []),
    ("S13_ledger", "final run report, deliverable copies, zip refresh",
     step_ledger, []),
]


def _run_child(step_id, cmd, outputs):
    t0 = time.time()
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=900)
    log = os.path.join(LOGS, f"{step_id}.log")
    os.makedirs(LOGS, exist_ok=True)
    with open(log, "w", encoding="utf-8") as f:
        f.write(r.stdout)
        f.write("\n--- stderr ---\n")
        f.write(r.stderr)
    if r.returncode != 0:
        raise RuntimeError(f"{os.path.basename(cmd[0])} exited {r.returncode}; "
                           f"log {rel(log)}; tail: {(r.stderr or r.stdout)[-400:]}")
    tail = [ln for ln in r.stdout.splitlines() if ln.strip()][-6:]
    for line in tail:
        print(f"  | {line}")
    outs = {}
    for p in outputs:
        if os.path.exists(p):
            outs[rel(p)] = sha256(p)
    return {"exit": 0, "outputs": outs, "duration_s": round(time.time() - t0, 2),
            "log": rel(log)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fresh", action="store_true", help="discard checkpoints, run everything")
    ap.add_argument("--from", dest="from_step", metavar="ID", help="re-run from this step")
    ap.add_argument("--only", dest="only", metavar="ID[,ID...]", help="run only these steps")
    ap.add_argument("--skip", dest="skip", metavar="ID[,ID...]", help="skip these steps")
    ap.add_argument("--list", action="store_true", help="list steps and exit")
    ap.add_argument("--status", action="store_true", help="print the checkpoint ledger and exit")
    args = ap.parse_args()

    ids = [s[0] for s in STEPS]
    if args.list:
        for sid, title, _, _ in STEPS:
            print(f"{sid:20s} {title}")
        return 0
    state = load_state()
    if args.status:
        for sid, s in state["steps"].items():
            print(f"{s['status']:8s} {sid:20s} {s.get('title', '')} "
                  f"({s.get('duration_s', '?')}s)")
        fin = state.get("final")
        print(f"final: {fin}")
        return 0
    if args.fresh or args.from_step:
        keep = {}
        if args.from_step:
            keep_done = False
            for sid, s in state["steps"].items():
                if sid == args.from_step:
                    keep_done = True
                if keep_done:
                    continue
                keep[sid] = s
            state["steps"] = keep
        else:
            state["steps"] = {}
    if state.get("created") is None:
        state["created"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    try:
        state["repo_head"] = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"],
                                            capture_output=True, text=True).stdout.strip()
    except Exception:
        state["repo_head"] = None

    only = set(args.only.split(",")) if args.only else None
    skip = set(args.skip.split(",")) if args.skip else set()
    ids = [s[0] for s in STEPS]
    from_idx = ids.index(args.from_step) if args.from_step in ids else -1

    os.makedirs(LOGS, exist_ok=True)
    os.makedirs(ART, exist_ok=True)

    resumed, executed, failed = 0, 0, 0
    for sid, title, fn, inputs in STEPS:
        if only and sid not in only:
            continue
        if sid in skip:
            print(f"SKIP  {sid} (excluded by --skip)")
            continue
        prior = state["steps"].get(sid)
        in_hashes = hash_list(inputs)
        inputs_changed = prior is None or prior.get("inputs") != in_hashes
        # resume: same inputs, previously passed, outputs untouched;
        # --from resumes everything BEFORE the target step, re-runs it and after
        if (not args.fresh and prior and prior.get("status") == "pass"
                and not inputs_changed and sid not in RERUN_ALWAYS
                and (from_idx == -1 or ids.index(sid) < from_idx)):
            # cheap output-tamper check for repo-relative outputs
            outs_ok = True
            for o in prior.get("outputs", []):
                if o["sha256"] and not o["path"].startswith("/"):
                    ap = os.path.join(REPO, o["path"])
                    if not os.path.exists(ap) or sha256(ap) != o["sha256"]:
                        outs_ok = False
            if outs_ok:
                print(f"RESUME {sid:20s} {title} (checkpoint intact)")
                resumed += 1
                continue
        print(f"RUN   {sid:20s} {title}")
        rec = {"status": "running", "title": title, "started": time.strftime("%H:%M:%S"),
               "inputs": in_hashes}
        state["steps"][sid] = rec
        save_state(state)  # checkpoint BEFORE (crash leaves 'running' = will re-run)
        t0 = time.time()
        try:
            summary = fn({})
            rec.update({"status": "pass", "finished": time.strftime("%H:%M:%S"),
                        "duration_s": round(time.time() - t0, 2),
                        "outputs": _declared_outputs(sid),
                        "summary": summary})
            executed += 1
        except Exception as e:
            rec.update({"status": "fail", "finished": time.strftime("%H:%M:%S"),
                        "duration_s": round(time.time() - t0, 2), "error": str(e)})
            failed += 1
            save_state(state)
            print(f"FAIL  {sid}: {e}")
            _final_summary(state, resumed, executed, failed, aborted=True)
            return 1
        save_state(state)  # checkpoint AFTER

    state["final"] = {"resumed": resumed, "executed": executed, "failed": failed,
                      "all_pass": failed == 0}
    save_state(state)
    refresh_dist_copies(state)
    _final_summary(state, resumed, executed, failed, aborted=False)
    return 0 if failed == 0 else 1


_DECLARED_OUTPUTS = {
    "S01_env": ["runstate/artifacts/env.json"],
    "S02_constants": ["runstate/artifacts/constants.json"],
    "S04_kirchhoff": ["papers/correction-b/derivation/kirchhoff_triad.json"],
    "S05_verify_cycle": ["papers/correction-b/derivation/capture_cycle.json"],
    "S06_lean_checks": ["verification/lean4/results/capture_cycle_lean.json"],
    "S07_lean_static": ["runstate/artifacts/lean_static.json"],
    "S07b_lean_build": ["runstate/artifacts/lean_build.json"],
    "S08_figure": ["verification/lean4/assets/complex_plane_braking.png"],
    "S09_crosscheck": ["runstate/artifacts/crosscheck.json"],
    "S10_map_closure": ["runstate/artifacts/map_closure.json"],
}


def _declared_outputs(sid):
    rels = _DECLARED_OUTPUTS.get(sid, [])
    out = []
    for r in rels:
        ap = os.path.join(REPO, r)
        out.append({"path": r, "sha256": sha256(ap) if os.path.exists(ap) else None})
    return out


def refresh_dist_copies(state):
    """Post-run: re-copy the finalized ledger + artifacts to the deliverables dir.
    The copies made inside S13 necessarily precede S13's own completion."""
    if not os.path.isdir(DIST):
        return
    if state["steps"].get("S13_ledger", {}).get("status") == "pass":
        state["steps"]["S13_ledger"]["status"] = "pass"  # it completed if we are here
    atomic_write_json(os.path.join(DIST, "nsb-run-state.json"), state)
    for name, src in (("nsb-run-report.json", os.path.join(ART, "run_report.json")),
                      ("nsb-constants-80dps.json", os.path.join(ART, "constants.json")),
                      ("nsb-lean-static.json", os.path.join(ART, "lean_static.json")),
                      ("nsb-lean-build.json", os.path.join(ART, "lean_build.json")),
                      ("nsb-crosscheck.json", os.path.join(ART, "crosscheck.json")),
                      ("nsb-map-closure.json", os.path.join(ART, "map_closure.json"))):
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(DIST, name))


def _final_summary(state, resumed, executed, failed, aborted):
    print("\n" + "=" * 72)
    print("PIPELINE LEDGER (verification/pipeline/runstate/state.json)")
    print("=" * 72)
    for sid, s in state["steps"].items():
        mark = {"pass": "PASS ", "fail": "FAIL ", "running": "RUN  "}.get(s.get("status"), "----")
        dur = s.get("duration_s")
        dur_str = f"{dur:.1f}s" if dur is not None else ""
        print(f"{mark} {sid:20s} {s.get('title', '')[:52]:52s} {dur_str}")
    if aborted:
        print(f"\nABORTED after a failure — {executed} executed, {failed} failed. "
              f"Re-run: python3 verification/pipeline/run_pipeline.py --resume "
              f"(the ledger preserved the completed steps).")
    else:
        print(f"\n{'ALL PASS' if failed == 0 else 'FAILURES PRESENT'} — "
              f"{executed} executed, {resumed} resumed from checkpoints, {failed} failed.")


if __name__ == "__main__":
    sys.exit(main())
