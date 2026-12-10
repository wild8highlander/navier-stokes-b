#!/usr/bin/env bash
#
# apply_and_push.sh — apply and push the b-bridge Research No.3 artifacts
# (branch research/no3-joint-universality) to wild8highlander/navier-stokes-b.
#
# The branch is built ON TOP of research/no2-b-response (which already
# carries Research No.1/No.2). The package carries the 4 changed/new files
# byte-for-byte (see MANIFEST.sha256). Idempotent: on an already-applied
# tree it reports "nothing to commit" and proceeds to the PR step only.
#
# Usage:
#   ./apply_and_push.sh [REPO_DIR] [options]
# Options:
#   --dry-run   do everything except commit / push / PR
#   --no-push   skip git push (local commit only)
#   --no-pr     skip pull-request creation
#   -h, --help  this help
#
set -euo pipefail

BRANCH="research/no3-joint-universality"
BASE="research/no2-b-response"
PKG_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$PKG_DIR/files"

REPO_DIR=""
DRY_RUN=0
NO_PUSH=0
NO_PR=0

die() { echo "ERROR: $*" >&2; exit 1; }
info() { echo "==> $*"; }

usage() { grep '^#' "$0" | sed -n '2,20p'; exit 0; }

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --no-push) NO_PUSH=1 ;;
    --no-pr)   NO_PR=1 ;;
    -h|--help) usage ;;
    -*) die "unknown option: $1" ;;
    *)  if [ -z "$REPO_DIR" ]; then REPO_DIR="$1"; else die "unexpected argument: $1"; fi ;;
  esac
  shift
done

[ -d "$SRC_DIR/research_col_smar" ] || die "package broken: $SRC_DIR not found"
command -v git >/dev/null || die "git not found"

REPO_DIR="$(cd "$REPO_DIR" && pwd)"
git -C "$REPO_DIR" rev-parse --is-inside-work-tree >/dev/null 2>&1 \
  || die "$REPO_DIR is not a git repository"

REMOTE_URL="$(git -C "$REPO_DIR" remote get-url origin 2>/dev/null || true)"
echo "$REMOTE_URL" | grep -q "navier-stokes-b" \
  || die "origin ($REMOTE_URL) does not point at navier-stokes-b"

info "repository: $REPO_DIR"
info "origin:     $REMOTE_URL"

# ---- dry-run needs no remote state -----------------------------------------
if [ "$DRY_RUN" -eq 1 ]; then
  info "dry-run: files that would be copied into the worktree:"
  (cd "$SRC_DIR" && find . -type f -printf '  %p\n' | sort)
  info "dry-run: nothing fetched, committed, pushed."
  exit 0
fi

# ---- fetch remote state ----------------------------------------------------
info "fetching origin ($BRANCH, $BASE)..."
REMOTE_HAS_BRANCH=0
if git -C "$REPO_DIR" fetch origin "$BRANCH" >/dev/null 2>&1; then
  REMOTE_HAS_BRANCH=1
else
  git -C "$REPO_DIR" fetch origin "$BASE" >/dev/null 2>&1
fi

if [ "$REMOTE_HAS_BRANCH" -eq 1 ]; then
  info "remote branch $BRANCH exists — checking it out"
  git -C "$REPO_DIR" checkout "$BRANCH" >/dev/null 2>&1 \
    || git -C "$REPO_DIR" checkout -B "$BRANCH" "FETCH_HEAD"
  git -C "$REPO_DIR" merge --ff-only "FETCH_HEAD" >/dev/null 2>&1 || true
else
  info "remote branch $BRANCH absent — creating it from origin/$BASE"
  git -C "$REPO_DIR" checkout -B "$BRANCH" "FETCH_HEAD"
fi

# ---- copy files (relative to package files/ root) ---------------------------
info "copying package files into the worktree..."
N_COPIED=0
while IFS= read -r rel; do
  cp -f "$SRC_DIR/$rel" "$REPO_DIR/$rel"
  N_COPIED=$((N_COPIED + 1))
done < <(cd "$SRC_DIR" && find . -type f -printf '%P\n' | sort)
info "copied $N_COPIED files"

# ---- stage exactly these paths ---------------------------------------------
git -C "$REPO_DIR" add -- research_col_smar/code/python/03_joint_universality.py \
                              research_col_smar/code/python/03_joint_universality.md \
                              research_col_smar/code/python/p3c_joint_universality.json \
                              research_col_smar/code/python/README.md

if git -C "$REPO_DIR" diff --cached --quiet; then
  info "worktree already matches the package — nothing to commit"
else
  git -C "$REPO_DIR" diff --cached --stat
  COMMIT_MSG="b-bridge No.3: joint universality of (C_s, C_K) — theorems J1-J4 (all_pass=true, pinned protocol)"
  info "committing: $COMMIT_MSG"
  git -C "$REPO_DIR" commit -m "$COMMIT_MSG"
fi

# ---- push -------------------------------------------------------------------
if [ "$NO_PUSH" -eq 1 ]; then
  info "--no-push given: skipping git push"
else
  info "pushing $BRANCH to origin..."
  git -C "$REPO_DIR" push -u origin "$BRANCH"
fi

# ---- pull request -----------------------------------------------------------
COMPARE_URL="https://github.com/wild8highlander/navier-stokes-b/compare/$BASE...$BRANCH"
if [ "$NO_PR" -eq 1 ]; then
  info "--no-pr given: open the PR manually at $COMPARE_URL"
elif command -v gh >/dev/null 2>&1; then
  info "creating pull request via gh..."
  gh pr create --repo wild8highlander/navier-stokes-b \
               --base "$BASE" --head "$BRANCH" \
               --title "Research No.3 (b-bridge): joint universality of (C_s, C_K) — theorems J1-J4" \
               --body-file "$PKG_DIR/PR_TEMPLATE.md" \
    || info "gh pr create failed (permissions?) — open the PR manually: $COMPARE_URL"
else
  info "gh CLI not found — open the PR here:"
  info "$COMPARE_URL"
  info "title and body are ready in PR_TEMPLATE.md"
fi

info "done."
