#!/bin/bash
# Run a simulated experiment against a DISPOSABLE COPY of the repository.
#
# Founder ruling 2026-09-01: "A simulation is exactly that. It runs in its own
# sandbox with a copy of the current/most recent repo to work on, not the live
# repo itself."
#
# WHY THIS AND NOT A read-only TARGET. Making the target file read-only was
# measured on 2026-09-01 and blocks only three of four write routes: python
# open('w'), a shell redirect and `git checkout --` are all refused, but
# `sed -i` UNLINKS AND RECREATES the file, so it rewrites the content anyway.
# Permissions on a file cannot protect it when the directory is writable.
#
# WHY RUNNING FROM INSIDE THE COPY IS THE WHOLE FIX. Both harnesses derive their
# root from __file__ (reference_runner_v3.py:154, run_simulated_experiment.py:30)
# and repo_relative_target normalises every target against that root. Launching
# the runner from inside the worktree therefore redirects the target, the panel's
# inherited working directory and every derived path in one move, with no new
# path plumbing to get wrong.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO"

DIRTY=$(git status --porcelain -- . ':(exclude)bench/logs')
if [ -n "$DIRTY" ]; then
  echo "REFUSING: the working tree is dirty, so a HEAD worktree would not be a" >&2
  echo "copy of what you are actually running. Commit or stash first:" >&2
  echo "$DIRTY" >&2
  exit 2
fi

# MAY AN EXPERIMENT START ON THIS HARNESS? Asked HERE, in the real repository, because
# the copy made below has no history to match a record against. The answer goes with it.
RELEASE="$(python3 scripts/suite_record.py may-start)" || {
  echo "REFUSING: no sandbox was made and nothing was started." >&2; exit 1; }

TMP="${TMPDIR:-/tmp}"           # by name: `mktemp -t` ignores TMPDIR on macOS
SANDBOX="$(mktemp -d "${TMP%/}/cdsfl_sim.XXXXXXXX")"
# A NAMED RUN STANDS IN THE SAME PLACE ON EVERY LEG. A finding's stored test names the file by
# its whole path and is run again in every round. In a new place it found nothing, and a
# confirmed finding went to the human as an error. A copy kept from the leg before is moved
# aside: --force, because git still remembers the place when that leg was cut off early.
FOLDER="${CDSFL_RUN_FOLDER:-}"
if [ -n "$FOLDER" ]; then
  PLACE="${TMP%/}/cdsfl_sim.$(basename "$FOLDER")"
  [ ! -e "$PLACE" ] || mv "$PLACE" "$SANDBOX.earlier"
  mv "$SANDBOX" "$PLACE"
  SANDBOX="$PLACE"
fi
WT="$SANDBOX/repo"
echo "    sandbox  $WT  (commit $(git rev-parse --short HEAD))"
# PATHSPEC STAGING, NOT A PLAIN WORKTREE (founder ruling 2026-09-01).
#
# THE BLINDING WAS DEFEATED BY CONSTRUCTION. A plain `git worktree add` carries
# every TRACKED file, and bench/logs holds the archived reports. Measured on this
# repository: a reviewer's sandbox exposed 149 run directories, 54 report JSONs,
# 325 experimental_notes files and 29,899 severity values -- including exp45's 12
# criticals WITH their exact severities. The agents are armed with Bash, Read,
# Grep and Glob (sim_panel_agents.py:104), so the answers to the experiment were
# sitting in the reviewers' working directory, readable.
#
# Every sim-versus-real severity comparison made before this was measured through
# that hole, so the -0.132 offset may be an anti-anchoring artefact rather than a
# calibration gap. Found by CC2 in panel review; it cited this script's own
# comment ("THE WHOLE ARCHIVE CAME WITH THE WORKTREE") as the evidence.
#
# Sparse-checkout excludes the answer surfaces while keeping everything the run
# needs. Verified: run directories 149 -> 0, reports 54 -> 0, notes 325 -> 0,
# severities 29,899 -> 0, with target, runner, directives and launcher all
# present and 455 python files checked out.
git worktree add --force --no-checkout --detach "$WT" HEAD >/dev/null 2>&1 || {
  echo "FATAL: could not create the sandbox worktree" >&2; exit 1; }
GITDIR="$(git -C "$WT" rev-parse --git-dir)"
git -C "$WT" sparse-checkout init --no-cone >/dev/null 2>&1
cat > "$GITDIR/info/sparse-checkout" <<'SPARSE'
/*
!/bench/logs/
!/bench/results/
!/experimental_notes/
SPARSE
git -C "$WT" checkout HEAD >/dev/null 2>&1 || {
  echo "FATAL: sparse checkout failed" >&2; exit 1; }
# The runner WRITES its run directory under bench/logs, which the exclusion has
# just removed. Recreate it empty: the run needs the directory, never its history.
mkdir -p "$WT/bench/logs"

# REFUSE TO RUN IF THE BLINDING DID NOT TAKE. A sandbox that silently keeps the
# answers is worse than no sandbox, because the resulting numbers look clean.
# COUNTED PER DIRECTORY, AND ONLY OVER DIRECTORIES THAT EXIST.
#
# THE DEFECT THIS REPLACES KILLED EVERY RUN, SILENTLY, AND HAD DONE SINCE THE
# GUARD WAS WRITTEN. The old form was a single `find` over both paths. The sparse
# checkout has just EXCLUDED experimental_notes, so that path does not exist, so
# `find` exits non-zero; `set -o pipefail` propagates it and `set -e` kills the
# script -- after the "sandbox" line and before the "blinded" line, with the
# find's own stderr sent to /dev/null. Two launches on 2026-09-01 produced a
# one-line log and no process, and looked like the harness killing a background
# job. Reproduced directly: exit 1, echo never reached.
#
# So the control that makes this sandbox trustworthy had never once let a run
# start. That is the third latent control found this day, and the only one whose
# failure mode was to abort the thing it was guarding.
#
# bench/results is now counted too. The sparse checkout excludes it and the old
# check never looked at it, so a leak there would have passed unnoticed.
LEAKED=0
for _p in "$WT/bench/logs" "$WT/bench/results" "$WT/experimental_notes"; do
  [ -d "$_p" ] || continue
  _n=$(find "$_p" -type f 2>/dev/null | wc -l | tr -d ' ')
  LEAKED=$((LEAKED + _n))
done
if [ "$LEAKED" != "0" ]; then
  echo "FATAL: blinding failed -- $LEAKED answer-surface file(s) present in the sandbox" >&2
  git worktree remove --force "$WT" >/dev/null 2>&1; exit 1
fi
# SEVER THE HISTORY, NOT JUST THE WORKING TREE.
#
# THE BLINDING WAS DEFEATED A SECOND TIME, BY A DIFFERENT ROUTE, and the first
# repair hid it. Sparse checkout removes the answer files from the WORKING TREE.
# It does not touch history, and a linked worktree's .git file points straight at
# the main repository's object store. Measured 2026-09-01 from inside a sandbox
# that had just printed "blinded: 0 files":
#
#     git -C "$WT" show HEAD:bench/logs/exp45_..._report.json
#       -> 39 entries, 39 severities, 12 critical (>=0.7)
#       -> exact values 0.82, 0.80, 0.80, 0.80, 0.80, 0.78, 0.78, 0.78
#
# The panel agents carry Bash. exp45 is the reference outcome this simulation is
# compared against, so its answer key was one `git show` away in every run to
# date, including the run that converged at round 4 that day. The file-counting
# guard could never see this: it counts files in a tree the files were deliberately
# removed from.
#
# The run therefore happens in a PLAIN COPY with no git linkage at all. That also
# unblocks canary seeding later: canary_seeding.seed() refuses a target inside a
# git work tree, for exactly this reason -- `git diff` returns the planted set at
# precision 1.000, no key required.
RUN="$SANDBOX/run"
mkdir -p "$RUN"
tar -C "$WT" --exclude=.git -cf - . | tar -C "$RUN" -xf -
rm -f "$RUN/.git"
git worktree remove --force "$WT" >/dev/null 2>&1 || true

# REFUSE TO RUN IF HISTORY IS STILL REACHABLE. A guard that only counts files
# already passed this sandbox once while the whole archive was readable.
if [ -e "$RUN/.git" ]; then
  echo "FATAL: the run directory still carries git linkage" >&2; exit 1
fi
if git -C "$RUN" rev-parse --git-dir >/dev/null 2>&1; then
  echo "FATAL: git history is still reachable from the run directory -- the" >&2
  echo "       archive can be read with 'git show' regardless of the checkout" >&2
  exit 1
fi
echo "    blinded: 0 files across bench/logs, bench/results and experimental_notes"
echo "    severed: no .git, no reachable history"
mkdir -p "$RUN/.cdsfl_tmp"
printf '%s\n' "$RELEASE" > "$RUN/.cdsfl_tmp/start_release.txt"

# A NAMED RUN FOLDER, bench/logs/<name>, set by the orchestrator run's start script. One
# that already holds a checkpoint is a run that paused: it is carried into this NEW copy,
# so the rest of the run works on whatever was repaired during the pause.
if [ -n "$FOLDER" ]; then
  set -- "$@" --logs-dir "$FOLDER"
  if [ -f "$REPO/$FOLDER/checkpoint.json" ]; then
    cp -R "$REPO/$FOLDER" "$RUN/bench/logs/"
    set -- "$@" --resume
    echo "    carrying on the run in $FOLDER"
  fi
  # WHICH CODE JUDGED WHICH ROUND: 1 line for every start. After a repair the run is carried on
  # by another commit than judged its first rounds.
  mkdir -p "$RUN/$FOLDER"
  printf '{"at": "%s", "commit": "%s", "rounds_before": %d}\n' "$(date +%Y-%m-%dT%H:%M:%S%z)" \
    "$(git rev-parse HEAD)" "$(find "$RUN/$FOLDER" -maxdepth 1 -name 'round_*.json' | wc -l)" \
    >> "$RUN/$FOLDER/legs.jsonl"
  # Where the start script fetches it from if this run is cut off before the copy back below.
  echo "$RUN" > "$REPO/$FOLDER.copy"
fi

# CANARY SEEDING (optional, off unless CDSFL_CANARY_CATALOGUE names a catalogue).
#
# WHY IT MATTERS HERE. The 2026-09-01 run converged as CRITICAL_QUIESCENCE with a
# VACUOUS CURVE -- zero critical findings across the whole run. That is
# convergence by absence, and on its own it CANNOT distinguish "the target is
# genuinely clean" from "the panel is dead". Seeded defects with known ground
# truth are the discriminator: if the panel finds them, the silence on everything
# else is informative; if it misses them, the silence means nothing.
#
# Seeding happens AFTER the history is severed, and that ordering is load-bearing:
# canary_seeding.seed() refuses a target inside a git work tree, because git diff
# returns the planted set at precision 1.000 with no key required.
#
# The manifest is answer-key material and is written OUTSIDE the sandbox and
# outside the repository. It never enters the tree the panel can read.
if [ -n "${CDSFL_CANARY_CATALOGUE:-}" ]; then
  CANARY_OUT="$(python3 - "$RUN" "$CDSFL_CANARY_CATALOGUE" <<'SEEDPY'
import json, pathlib, sys
run, catalogue = pathlib.Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, str(run / "bench"))
from canary_seeding import load_catalogue, seed

canaries = load_catalogue(catalogue)
target = run / "bench" / "dm" / "_memory.py"
clean = target.read_text(encoding="utf-8")
seeded, manifest = seed(clean, canaries, target_path=target)
missing = [c.id for c in canaries if c.replace not in seeded]
if missing:
    raise SystemExit(f"FATAL: canaries did not seed: {missing}")
import ast
ast.parse(seeded)                     # a syntax error would be reviewed instead
target.write_text(seeded, encoding="utf-8")
key = pathlib.Path.home() / "CDSFL_keys" / f"manifest_{run.parent.name}.json"
key.parent.mkdir(parents=True, exist_ok=True)
key.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(f"{len(canaries)}|{key}")
SEEDPY
)" || { echo "FATAL: canary seeding failed" >&2; exit 1; }
  echo "    seeded:  ${CANARY_OUT%%|*} canaries into bench/dm/_memory.py"
  echo "    key:     ${CANARY_OUT##*|}  (outside the repo, never in the sandbox)"
fi

RC=0
# DECLARE THE SANDBOX TO THE RUNNER.
#
# The runner confines the panel to a disposable git worktree so a seat's
# relative writes cannot reach the live target, and REFUSES to run when it
# cannot create one. Inside this sandbox it never can: the history was severed
# above, deliberately, so that `git diff` cannot hand a seat the planted set.
#
# Two correct safety mechanisms that deadlock. This variable is how the runner
# tells "I am already inside a disposable copy, so build the confinement by
# copying instead" from "I am in the live repository and must refuse". It names
# the directory rather than being a bare flag, so the runner can VERIFY it
# matches its own root instead of trusting the claim.
export CDSFL_SANDBOX_ROOT="$RUN"
# And where it was copied from: the stand-ins (`sim_dispatch_shim`) are kept out of there.
export CDSFL_ORIGINAL_ROOT="$REPO"

if [ -n "$FOLDER" ]; then
  # WATCHED BY THE ORCHESTRATOR, a stand-in model under the CDSFL prompt: it is woken at every
  # event and its word is carried out. It can write neither into this copy nor into $REPO.
  ( cd "$RUN" && python3 bench/tools/cy_actuator_2026-11-03.py --log-dir "$FOLDER" \
      --orchestrator fable --keep-off "$REPO" \
      python3 bench/tools/run_simulated_experiment.py "$@" ) || RC=$?
else
  ( cd "$RUN" && python3 bench/tools/run_simulated_experiment.py "$@" ) || RC=$?
fi

# EXTRACT BEFORE TEARDOWN (founder, 2026-08-30: "sandboxes should be deleted
# after we are done with them and after you have extracted fixes, not before").
# TWO DEFECTS, both found 2026-09-01 before this ever ran to completion.
#
# 1. THE TRAILING SLASH. `for d in .../*/` yields paths ending in "/", and
#    `cp -R src/ dest/` copies the CONTENTS of src into dest rather than the
#    directory itself. Measured: report.json landed directly in dest/ instead of
#    dest/run_a/. Across a whole logs tree that scatters every run's files loose
#    into bench/logs, colliding on every same-named file, last one winning.
#
# 2. THE WHOLE ARCHIVE CAME WITH THE WORKTREE. bench/logs holds TRACKED report
#    and runner_state files, so a HEAD worktree checks out every archived run --
#    148 directories here. Copying them all back is at best 148 pointless
#    overwrites and at worst the scatter above applied to the entire archive.
#    Only directories the RUN created are new; everything else already exists
#    canonically and must be left alone.
COPIED=0
SKIPPED=0
if [ -d "$RUN/bench/logs" ]; then
  for d in "$RUN"/bench/logs/*/; do
    [ -d "$d" ] || continue
    name="$(basename "${d%/}")"
    # The named folder is this run's own, so it goes back even when it already exists.
    if [ -e "$REPO/bench/logs/$name" ] && [ "bench/logs/$name" != "$FOLDER" ]; then
      SKIPPED=$((SKIPPED+1))
      continue
    fi
    cp -R "${d%/}" "$REPO/bench/logs/" || continue
    COPIED=$((COPIED+1))
    [ "bench/logs/$name" != "$FOLDER" ] || rm -f "$REPO/$FOLDER.copy"      # it is home
  done
fi
echo "    extracted $COPIED new run director(ies); left $SKIPPED existing one(s) alone"

if [ "$RC" -eq 0 ]; then
  git worktree remove --force "$WT" >/dev/null 2>&1 || true
  rm -rf "$SANDBOX"
  echo "    sandbox removed"
else
  echo "    sandbox KEPT for inspection (exit $RC): $RUN" >&2
fi
exit "$RC"
