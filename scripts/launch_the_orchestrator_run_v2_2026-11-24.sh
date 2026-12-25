#!/usr/bin/env bash
# THE START OF B20, THROUGH THE SANDBOX RATHER THAN IN THE LIVE TREE. It also carries a paused run on.
#
# ★★★ WHY v2 EXISTS, AND IT IS NOT A TIDY-UP. v1 called
# `bench/tools/run_simulated_experiment.py` DIRECTLY. Measured: 0 mentions of the
# sandboxed wrapper in v1. Run that way the panel works in the LIVE repository,
# and the runner's own source records what that costs:
#
#   - The runner confines each seat to a disposable worktree and the confinement
#     is VERIFIED WORKING, at 1 main-thread call and 6 per-worker calls. It is
#     NOT SUFFICIENT: a working directory confines RELATIVE paths, seats are
#     handed the ABSOLUTE repository path by `_absolute_target` under the
#     founder's ruling of 2026-08-23, and the Claude command-line route grants
#     Bash, which is a superset of write.
#   - With that confinement in force a seat rewrote the repository target TWICE,
#     at 04:20:52 and 04:22:22, taking a committed 20,605 bytes to 24,834 and
#     25,650. The target-integrity guard cannot see it: it compares a hash
#     BETWEEN rounds and those writes land inside a single round.
#   - The experimental cost against the like-for-like reference on the same
#     target, the run that converged at round 3: 2 of 23 findings escalated,
#     8.7 per cent, Wilson [2.4, 26.8]; on the contaminated run 9 of 11, 81.8
#     per cent, Wilson [52.3, 94.9]. Non-overlapping, Fisher exact p = 4.95e-5,
#     odds ratio 47.2. 3 of 6 seats reported the target mutating unprompted.
#
# THE COMPLETE REPAIR IS NOT TAKEN HERE AND THAT IS DELIBERATE. Resolving the
# absolute path against the sandbox is the real fix and `_absolute_target`
# already accepts a repository root, but the runner's source declines it
# unilaterally because it changes which paths appear in findings, interacts with
# the falsifier retargeting, and touches a founder ruling. That judgement stands.
#
# WHAT THIS SCRIPT CHANGES IS HOW THE RUN IS LAUNCHED, NOT HOW THE HARNESS
# WORKS. Inside the wrapper the whole tree is a throwaway copy with its history
# severed, so an absolute write lands in the copy and cannot reach the real
# target. Verified by reading the wrapper: it passes "$@" through unchanged, so
# every flag below carries; it exports CDSFL_SANDBOX_ROOT, which the runner
# VERIFIES rather than trusts; it seeds canaries; and it sparse-checkouts away
# bench/logs, bench/results and experimental_notes so no seat is handed the
# archive.
#
# ★ IT REFUSES A DIRTY WORKING TREE, and that refusal is correct rather than
# inconvenient: a worktree built from the last commit would not be a copy of
# what is actually being run. So THE BATCH MUST COMMIT BEFORE THIS CAN LAUNCH.
set -u

# ★ ROOT RESOLUTION, REWRITTEN 2026-11-25 -- AND THE FIRST VERSION OF THIS
# COMMENT OVERSTATED THE DEFECT, SO IT IS CORRECTED HERE RATHER THAN QUIETLY
# DROPPED.
#
# The line used to read `cd "$(dirname "$0")/.." || exit 1`. I first wrote that
# this was BROKEN. It was not broken: `apply_batch18_in_order.sh` copies this
# script into `scripts/`, and from there `dirname/..` resolves to the repository
# root exactly as intended -- measured, and the root carries the marker file.
# The line is wrong ONLY when the script is run from where it currently sits,
# the session scratchpad, where `dirname/..` is the session directory. That was
# nonetheless a real defect on the path actually planned, which was to launch the
# dry run BEFORE applying batch 18, and the failure would have been SAFE but
# MISLEADING: the wrapper check below would have reported
# `bench/tools/run_simulated_experiment_sandboxed.sh is missing` when that file
# is present at 11,610 bytes, sending the reader after a missing file rather than
# a wrong working directory. A refusal with the wrong reason is the
# `a fail-safe must not be recorded as a fact` failure wearing a launcher's coat.
#
# SO THE RESOLUTION NOW TRIES BOTH AND KEEPS THE PORTABILITY THE ORIGINAL HAD.
# A bare absolute path would have been a REGRESSION against `dirname`: it stops
# working the moment the repository moves, which is precisely the case `dirname`
# handles. Candidates are tried in order and the first carrying the marker wins,
# so the script is correct in `scripts/` and after a move. From anywhere else it needs
# CDSFL_REPO: with a typed path here, a copy of it elsewhere acted on the original
# repository (2026-12-23).
_marker() { [ -f "$1/experimental_notes/CDSFL_MASTER_TASK_LIST.md" ] \
            && [ -d "$1/bench/tools" ]; }
REPO=""
for _cand in "$(cd "$(dirname "$0")/.." 2>/dev/null && pwd)" "${CDSFL_REPO:-}"; do
  [ -n "$_cand" ] || continue
  if _marker "$_cand"; then REPO="$_cand"; break; fi
done
if [ -z "$REPO" ]; then
  echo "REFUSING: no candidate directory is the CDSFL repository root." >&2
  echo "  Tried the parent of this script's own directory, then \$CDSFL_REPO." >&2
  echo "  A root must carry BOTH experimental_notes/CDSFL_MASTER_TASK_LIST.md" >&2
  echo "  and bench/tools/. Set CDSFL_REPO and re-run." >&2
  echo "  This is reported as a WRONG ROOT and not as a missing wrapper, because" >&2
  echo "  the wrapper check below would otherwise blame a file that is present." >&2
  exit 2
fi
cd "$REPO" || { echo "REFUSING: cannot enter REPO=$REPO" >&2; exit 2; }
echo "repo    : $REPO"

# A run that paused is carried on by naming its folder:
#   bash scripts/launch_the_orchestrator_run_v2_2026-11-24.sh bench/logs/<name>
DIR="bench/logs/orchestrator_sim_$(date -u +%Y%m%dT%H%M%SZ)"
if [ -n "${1:-}" ]; then
  # By NAME: with a slash at the end nothing was carried on, and with a full path a new
  # run wrote over the paused one (both reviewers, 2026-12-23).
  DIR="bench/logs/$(basename "$1")"
  if pgrep -qf -- "--logs?-dir $DIR( |\$)"; then
    echo "REFUSING: $DIR is still running." >&2
    exit 2
  fi
  # Cut off, by a power failure say, it never came home from the copy it ran in.
  CUT="$(cat "$DIR.copy" 2>/dev/null)/$DIR"
  if [ -f "$CUT/checkpoint.json" ]; then mkdir -p "$DIR" && cp -R "$CUT/." "$DIR/"; fi
  if [ ! -f "$DIR/checkpoint.json" ]; then
    echo "REFUSING: $DIR holds no checkpoint.json, so there is nothing to carry on." >&2
    exit 2
  fi
fi
LOG="$DIR.log"                 # beside the folder, which is copied in and out whole
# ★ THE RUN DIRECTORY IS **NOT** CREATED HERE, AND THAT ORDERING IS A FIX.
# It used to read `mkdir -p "$DIR" || exit 1` at this line, BEFORE the wrapper
# and dirty-tree checks below. Measured 2026-11-25: 3 falsification arms of
# this script each created `bench/logs/orchestrator_sim_<STAMP>` and then
# correctly REFUSED to launch, leaving 3 empty directories whose NAMES claim
# an orchestrator arm. `scripts/has_the_bound_orchestrator_been_built_or_run_
# 2026-11-02.py` counts run directories BY NAME, so its `experiment_run`
# answer flipped from NEVER RUN to a list of 3 -- and that refused a commit
# board on a guard, `test_the_never_run_finding_is_unchanged`, which was
# RIGHT. A refusal must leave NO trace: litter from a refused launch is
# indistinguishable downstream from evidence of a real run.
# The directory is created after every check has passed, just before the run.

TIMEOUT=3600                   # set here, never inherited: as in every simulated run since 8 September

# THE TARGET AND ITS BOUNDS COME FROM 1 FILE, CHOSEN WITH THE FOUNDER, 2026-12-23. They
# were typed here (bench/dm/_memory.py, 16 rounds, 6 seats) AND in bench/b20_configs/
# (bench/runner_core.py, 4 rounds, 5 seats), and the 2 disagreed. The file is outside
# `bench/`, so choosing a target does not undo the board's result.
#
# `test_cmd` IS REQUIRED. Without one `_apply_back_gate` returns False for every proposed
# repair, and False means REJECTED: a run that names no test command can promote nothing.
# It must be the tests of the target itself; an unrelated suite cannot see the repair.
#
# `hil_interaction` IS REQUIRED: what a pause must tell him, by his specification of
# 2026-10-19. Without it the record of every pause says MISSING.
SETTINGS="experimental_notes/data/b20_run_settings.json"
if [ ! -f "$SETTINGS" ]; then
  echo "REFUSING: no target has been chosen for this run ($SETTINGS is not there)." >&2
  echo "  The proposals to start from are experimental_notes/data/b20_settings_proposal_*.json." >&2
  exit 2
fi
JSON="$(python3 - "$SETTINGS" <<'PY'
import json, sys
s = {k: v for k, v in json.load(open(sys.argv[1])).items() if not k.startswith("_")}
missing = [k for k in ("test_article", "test_cmd", "max_rounds", "models", "hil_interaction")
           if not s.get(k)]
if missing:
    sys.exit(f"REFUSING: {sys.argv[1]} does not say {', '.join(missing)}")
print(json.dumps(s))
PY
)" || exit 2

WRAPPER="bench/tools/run_simulated_experiment_sandboxed.sh"
if [ ! -f "$WRAPPER" ]; then
  echo "REFUSING: $WRAPPER is missing. v1 ran the panel in the live tree and that" >&2
  echo "is the condition measured to take escalation from 2 of 23 to 9 of 11." >&2
  exit 2
fi

# THE PRECONDITION IS CHECKED HERE TOO, so the refusal names its own reason
# rather than arriving as the wrapper's exit 2 with no context.
DIRTY=$(git status --porcelain -- . ':(exclude)bench/logs')
if [ -n "$DIRTY" ]; then
  echo "REFUSING: the working tree is dirty, so the sandbox would not be a copy" >&2
  echo "of what is being run. Land the batch first. Outstanding:" >&2
  echo "$DIRTY" | head -20 >&2
  exit 2
fi
# So is the start check, or a refused start would leave its folder behind.
python3 scripts/suite_record.py may-start >/dev/null || exit 1

echo "run dir : $DIR"
echo "log     : $LOG"
echo "settings: $JSON"
echo "route   : $WRAPPER  (seats cannot reach the live target from inside it)"
# every check has passed; only NOW does this script leave anything on disk
mkdir -p "$DIR" || { echo "REFUSING: cannot create $DIR" >&2; exit 2; }

CDSFL_RUN_FOLDER="$DIR" nohup bash "$WRAPPER" \
    --settings "$JSON" --hil-review --timeout "$TIMEOUT" \
    >> "$LOG" 2>&1 &
RUNPID=$!
echo "$RUNPID" > "$DIR.pid"
echo "pid     : $RUNPID  (also in $DIR.pid)"

# ARM THE cy WATCHDOG ON THE RUN, so a pulse exists and the Stop gate can read
# the run's state. The pid is passed as its OWN token: a collapsed expansion
# once armed a watchdog on pid 1, which would have reported a dead run as alive
# for ever. 9 hours, because the runner's own limit is 8. Without --outcome-dir it looks
# for the rounds beside the log, where there are none, and calls a finished run 0 rounds.
sleep 2
if [ -n "${RUNPID}" ] && kill -0 "$RUNPID" 2>/dev/null; then
  nohup python3 -u scripts/cy_watchdog_2026-10-02.py \
      --log "$LOG" \
      --pid "$RUNPID" \
      --outcome-dir "$DIR" \
      --pulse-file "$DIR/cy_pulse.json" \
      --interval 60 \
      --heartbeat-minutes 10 \
      --max-hours 9 \
      >> "$DIR.watch.log" 2>&1 &
  echo "watchdog: $! -> $DIR/cy_pulse.json"
else
  echo "WARNING: the run exited within 2 s; not arming a watchdog on a dead pid" >&2
  tail -20 "$LOG" >&2
fi
