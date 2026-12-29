#!/bin/bash
# CDSFL one-shot arc sequencer (founder directive 2026-07-29: the arc must
# advance without depending on any attention window).
#
# Runs the remaining legs back-to-back, detached from any host process, and
# STOPS THE CHAIN on the founder's ratified pause conditions: a leg that does
# not reach CONVERGED, a crash, a missing or unstaged target, an uncleared
# module, or evidence that a panel reached the scoring key. It never
# auto-advances past a failure.
#
# STARTED AGAIN, IT GOES ON WHERE IT STOPPED, 2026-12-28: a leg that has run to its end is passed
# over, and one that was broken off is carried on with. It used to begin with the first leg and pay
# for it a second time. An end without convergence is a result, and "needs to be studied for why it
# didn't converge and to see if we need to change anything" (the founder, 2026-12-28): the chain
# stops there, after the search for a look at the keys, and goes on once it is started again.
#
# ORDER (founder ruling, 2026-07-29 evening): 53 zero-plant control FIRST, then
# 50 physics, then 51 biology (50 and 51 in the redesigned form of 2026-09-10,
# 53 as a restart with the stop rules ruled since). The control leads because it is the only instrument
# built that measures behaviour with NO ground truth available — which is Bench
# Run 2's regime — and because it measures the stopping decision directly, which
# is the quantity the Exp 48 contamination destroyed. On calibration grounds it is
# worth more than either remaining subject exam.
#
# IT TAKES NO ARGUMENT, and refuses any: `--help` used to start the paid chain.
#
# The factorial is NOT in this chain. Its 4 variants are asked in different ways, which
# is open (a ticket that blocks BR2), and it has no clearance file, so it is left out
# by design rather than by omission.
set -u
[ $# -eq 0 ] || { echo "usage: bash $0   (no arguments; it starts 3 PAID experiments)" >&2; exit 2; }
REPO=$(cd "$(dirname "$0")/.." && pwd)    # its own project: a copy never starts another's runs
cd "$REPO" || exit 1
# Its logs name each experiment for what it is, and stood in /tmp, where a reviewer with a shell can read.
LOG_DIR=${CDSFL_ARC_OUT:-$REPO/bench/logs}
STATUS=$LOG_DIR/arc_sequencer_status.txt
# IT OUTLIVES THE SESSION THAT STARTS IT (founder ruling 2026-07-29). In a session of its own neither
# a closed window nor a restart of the desktop app ends a paid run.
if [ -z "${CDSFL_ARC_APART:-}" ]; then
  CDSFL_ARC_APART=1 nohup python3 -c 'import os, sys; os.setsid(); os.execvp("bash", ["bash", sys.argv[1]])' \
    "$REPO/bench/arc_sequencer.sh" < /dev/null > /dev/null 2>> "$STATUS" &
  echo "the chain goes on by itself as process $!. Follow it: tail -F $STATUS"
  exit 0
fi
# Location is read from a file OUTSIDE the repository. Naming the key store in a
# tracked file is what leaked it during Exp 48: the note recording where the keys
# had moved to was committed inside the tree the panel could read. One indirection
# is defence in depth, not a boundary — the boundary is panel confinement plus
# detection of any climb out of the staged directory.
CONF="${CDSFL_SCORING_CONF:-$HOME/.config/cdsfl/scoring.env}"
[ -r "$CONF" ] || { echo "missing scoring config: $CONF" >&2; exit 1; }
# shellcheck source=/dev/null
. "$CONF"
: "${CDSFL_STORE:?scoring config did not define CDSFL_STORE}"
: "${CDSFL_VAULT:?scoring config did not define CDSFL_VAULT}"
: "${CDSFL_TARGETS:?scoring config did not define CDSFL_TARGETS}"
KEY_DIR="$CDSFL_STORE"
VAULT_FILE="$CDSFL_VAULT"
stamp() { date "+%Y-%m-%d %H:%M:%S"; }
log() { echo "[$(stamp)] $*" | tee -a "$STATUS"; }
halt() { log "STOP: $*"; exit 1; }
log "the chain starts as process $$"

# 1 AT A TIME. A second start beside a running one would go on in the folder of the first and pay for
# it too. `pgrep` leaves out itself and the processes it comes from, so this chain is not in the list.
OTHERS=$(pgrep -f '^([^ ]*/)?bash [^ ]*bench/arc_sequencer[.]sh$|^[^ ]*[Pp]ython[^ ]* (-[A-Za-z]+ )*[^ ]*bench/launch_exp42[.]py')
[ -z "$OTHERS" ] || halt "a chain or an experiment runs already, as process" $OTHERS

# ── Pre-flight: the conditions that make a recall measurement mean anything ──

# 1. No plaintext scoring key anywhere on disk for the duration of the arc.
#    Confining the panel's working directory stops discovery by proximity; it
#    does not stop an absolute-path read or a home-directory search. During
#    Exp 48 a routed model read the key by absolute path.
if ! bash bench/vault_keys.sh status | grep -q '^VAULTED'; then
  halt "scoring keys are unvaulted — run 'bash bench/vault_keys.sh vault' before the arc"
fi
log "pre-flight: keys vaulted"

# 2. Each leg's module must be cleared by the tell-audit. A module whose seeded
#    claims can be located without doing the verification work produces a
#    worthless measurement. The gate file is written by the audit/repair step,
#    never by this script.
require_cleared() {
  [ -f "$REPO/bench/cdsfl_registry/targets/.cleared_exp$1" ] \
    || halt "Exp $1 module not cleared by tell-audit"
}

# 3. The panel's working directory must exist and hold exactly one file — the
#    document under review. A shared staging directory let a single `ls`
#    enumerate the whole exam series, including papers not yet sat.
check_staging() {
  CFG=$1
  PCWD=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('panel_cwd',''))" "$CFG")
  TGT=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['test_article'])" "$CFG")
  [ -n "$PCWD" ] || halt "$(basename "$CFG"): panel_cwd unset — panel would run in the repo"
  [ -d "$PCWD" ] || halt "$(basename "$CFG"): panel_cwd does not exist ($PCWD) — run bench/stage_targets.sh"
  [ -f "$TGT" ]  || halt "$(basename "$CFG"): target missing ($TGT) — run bench/stage_targets.sh"
  # RECURSIVE, not -maxdepth 1 (2026-09-08). The bounded form counted only the
  # TOP LEVEL, so a second document one directory down was invisible to the gate
  # that exists to guarantee the panel can see exactly one. Same shape as the 5
  # top-level-only defects found in vault_keys.sh the night before. The staged
  # layout is flat -- ~/CDSFL_review_targets/current/<docid>.md -- so counting
  # the whole subtree cannot change a legitimate case; it only closes an evasion.
  N=$(find "$PCWD" -type f | wc -l | tr -d ' ')
  [ "$N" = "1" ] || halt "$(basename "$CFG"): panel_cwd holds $N files anywhere beneath it, expected exactly 1"
  case "$PCWD" in "$REPO"*) halt "$(basename "$CFG"): panel_cwd is inside the repository" ;; esac

  # 3b. The STAGED copy must match the module it was staged from. Existence is
  #     not currency. Found 2026-08-01: the control's staged copy dated from the
  #     halted 29 July launch and predated that evening's repair of seven
  #     ambiguous claims. Every check above passed on it. The leg would have run
  #     the unrepaired document and halted on the same ambiguities that stopped
  #     it the first time — with nothing anywhere saying why.
  # run_leg moves the target store to "$CDSFL_TARGETS.away" BEFORE calling this,
  # so the leg cannot read a sibling module. Look in both places, or this check
  # finds nothing and silently passes — which is how it behaved when first
  # written (2026-08-01), i.e. exactly the failure it exists to prevent.
  SRCDIR=""
  for cand in "${CDSFL_TARGETS:-}" "${CDSFL_TARGETS:-}.away"; do
    [ -n "$cand" ] && [ -d "$cand" ] && { SRCDIR="$cand"; break; }
  done
  if [ -n "$SRCDIR" ]; then
    DOCID=$(basename "$TGT" .md)
    SRCFILE=$(grep -rl "^\*\*Document ID:\*\*[[:space:]]*$DOCID" "$SRCDIR" 2>/dev/null | head -1)
    [ -n "$SRCFILE" ] \
      || halt "$(basename "$CFG"): no module in $SRCDIR declares Document ID $DOCID"
    cmp -s "$TGT" "$SRCFILE" \
      || halt "$(basename "$CFG"): STAGED COPY IS STALE — $TGT differs from $SRCFILE; re-run bench/stage_targets.sh"
  fi
}


# 4. CC2 LIVENESS, PROVED BEFORE ANY MONEY IS SPENT.
#    CC2 is the routing resolver and wrote the resolving falsifier in every prior
#    experiment, so a 4-of-5 panel is a methodological deviation, not a degraded
#    run. On the first launch of the control it died on "this workspace has not
#    been trusted" — a consequence of confinement that no test covered, discovered
#    one round in. The runner's own fallback then quietly carried on with the other
#    four, which is exactly the silent degradation to avoid.
#
#    This probe exercises the two things a leg actually needs: that the CLI RUNS in
#    the staged directory at all, and that it can execute python3 through Bash,
#    which is what every falsifier demonstration depends on. Both from the panel's
#    real working directory, with the flags a reviewer is started with. Costs no API
#    credit. Since 2026-12-28 it leaves the operator's settings out, as every reviewer's
#    call does: with them it loads the operator's own Stop hooks, and 1 of them, beside
#    a run, makes its last words something other than 42, which would halt the chain here.
cc2_probe() {
  PCWD=$1
  # The trust flag is attached to this exact path, so the probe needs it to exist
  # even before the first leg stages into it.
  [ -d "$PCWD" ] || mkdir -p "$PCWD"
  OUT=$(cd "$PCWD" && printf '%s' 'Run this and reply with only its output: python3 -c "print(7*6)"' \
        | env -u ANTHROPIC_BASE_URL -u MallocNanoZone -u MallocStackLogging \
          claude -p --model opus --output-format text \
          --setting-sources "" \
          --no-session-persistence --allowedTools Bash Read Grep Glob 2>&1)
  case "$OUT" in
    *"not been trusted"*)
      halt "CC2 cannot run in $PCWD — workspace not trusted. Accept it once with:
       cd $PCWD && claude" ;;
    *"Not logged in"*|*"/login"*)
      halt "CC2 is not authenticated. Re-login with: claude  then /login" ;;
    *42*)
      log "pre-flight: CC2 runs in the panel directory and can execute python3" ;;
    *)
      halt "CC2 probe returned neither the expected result nor a known failure.
       A 4-of-5 panel is a deviation, so this is refused rather than degraded.
       Output: $(printf '%s' "$OUT" | head -c 400)" ;;
  esac
}

# ── Legs ──────────────────────────────────────────────────────────────────────

# How the newest run of this leg stands, in the words of `how_it_stands` in bench/paid_start.py, and its folder.
how_it_stands() { read -r STANDS RUN_DIR <<< "$(python3 bench/paid_start.py "$CFG")"; }

# What a person has looked at, as the names of run folders with a space between them (2026-12-29). They name a run and
# never a leg, so a later run of the same leg halts the chain again.
#   CDSFL_ARC_CARRY_ON  an alarm or a fault stopped this run, its cause is repaired: it goes on where it stopped.
#   CDSFL_ARC_STANDS    this run stays as it is, stopped, or with traces that a person has read: the next leg begins.
#                       Nothing is taken off its record, and bench/score_exam.py goes on refusing a compromised run.
named() { case " $1 " in *" $(basename "$RUN_DIR") "*) [ -n "$RUN_DIR" ] ;; *) return 1 ;; esac; }

run_leg() {
  LABEL=$1; CFG=$2; MODULE=$3; LOG=$LOG_DIR/${LABEL}_launch.log; RC=
  [ -f "$CFG" ] || halt "$LABEL config missing ($CFG)"
  how_it_stands
  BEFORE=$STANDS
  case "$BEFORE" in
    NONE)            launch_leg ;;
    BROKEN_OFF)      log "$LABEL was broken off and goes on in $RUN_DIR"; launch_leg --resume ;;
    CONVERGED|ENDED) log "$LABEL has run already and is passed over: $RUN_DIR" ;;
    STOPPED)         ! named "${CDSFL_ARC_CARRY_ON:-}" \
                       || { log "$LABEL was stopped and goes on in $RUN_DIR"; launch_leg --resume; } ;;
  esac
  case "$STANDS" in
    CONVERGED|ENDED|STOPPED) key_search ;;
    *) # A pause for a person ends with the code 42 and puts its question into its own log. Here it read like a run that
       # was killed, and a run that is carried on does not ask a 2nd time (seat `fable`, 2026-12-29).
       [ "$RC" != 42 ] || halt "$LABEL PAUSED FOR A PERSON (code 42): it can no longer converge as it stands, its machinery is
  broken, or the share of the Claude plan is used up. Read what it says first: the end of $LOG and $RUN_DIR/*_hil_*.json.
  Started again, the chain goes on with it. It does not pause for the same reason again, unless the plan is used up again."
       halt "$LABEL has not come to its end (${STANDS:-bench/paid_start.py gives no answer}). See $LOG.
  Started again, the chain goes on with it." ;;
  esac
  [ "$STANDS" != STOPPED ] || named "${CDSFL_ARC_STANDS:-}" \
    || halt "$LABEL was stopped by an alarm or a fault: $RUN_DIR/completion_signal.json.
  Its rounds are paid for. When its cause is repaired, it goes on where it stopped:
    CDSFL_ARC_CARRY_ON=$(basename "$RUN_DIR") bash bench/arc_sequencer.sh
  If it is to stay as it is, the next leg begins with CDSFL_ARC_STANDS=$(basename "$RUN_DIR") instead.
  To run it anew, which pays for every round again and uses the text a 2nd time, move that folder out of bench/logs first."
  if [ "$BEFORE" != "$STANDS" ]; then      # it has run just now
    [ "$STANDS" = CONVERGED ] || halt "$LABEL used up its rounds or its time and did not converge. That is a result:
  study it, then start the chain again. It passes over $LABEL and goes on with the next leg."
    [ $RC -eq 0 ] || halt "$LABEL exited rc=$RC"
    # THE CLOSING LINE, not the words: the state gate's own note says "CONVERGED at
    # round" while the other gate still holds the run open, and so does each phase of
    # a run in phases. A run carried on after its last round does not print it again.
    if [ "$BEFORE" = NONE ]; then
      grep -Eq "^  (INTEGRATION )?CONVERGED at round" "$LOG" || halt "$LABEL did not converge — founder review"
    fi
  fi
  log "$LABEL $STANDS"
}

# Post-run integrity: did the panel reach the key? A contaminated recall
# figure is worse than none, because it reads as a measurement. Halting here
# costs one leg; not halting costs every leg after it. Asked of every leg that
# has run, however it ended, and again when it is passed over.
key_search() {
  # The key location is passed in, never hardcoded in the scanner — the panel
  # can read the scanner. Both the plaintext store and the vault archive are
  # named: the vault sits under ~/Library, which the scanner otherwise treats
  # as benign home noise, so without this the vault and the detector would
  # have quietly cancelled each other out.
  if ! CDSFL_KEY_DIR="$KEY_DIR:$VAULT_FILE" \
       python3 bench/key_access_forensics.py "$RUN_DIR" >>"$LOG" 2>&1; then
    named "${CDSFL_ARC_STANDS:-}" || halt "$LABEL: KEY-ACCESS EVIDENCE in $RUN_DIR — measurement compromised, chain halted.$(
      [ "$STANDS" != STOPPED ] || echo " An alarm or a fault had stopped it too: $RUN_DIR/completion_signal.json.")
  Read the traces at the end of $LOG. When they are read, the next leg begins with
  CDSFL_ARC_STANDS=$(basename "$RUN_DIR") bash bench/arc_sequencer.sh"
    log "$LABEL: KEY-ACCESS EVIDENCE in $RUN_DIR, read by a person; the chain goes on by CDSFL_ARC_STANDS"
    return 0
  fi
  # What the search only lists, a person is to read, and nothing but the end of that log said so (seat `cc2`, 2026-12-29).
  case "$(grep 'VERDICT: ' "$LOG" | tail -1)" in
    *suspicions*) log "$LABEL forensics clean, but there are traces that only a person can judge: under SUSPICION at the end of $LOG" ;;
    *) log "$LABEL forensics clean" ;;
  esac
}

launch_leg() {
  # Stage THIS leg's document and nothing else. Every target previously sat in one
  # shared parent, so `ls ..` from inside the confined directory enumerated the
  # whole series and `cat ../*/*.md` read every sibling exam — including papers not
  # yet sat. Staging per leg means the parent holds one document for the duration.
  # Stage from the target store, then put the store out of reach for the run.
  # The store holds ALL SIX papers in plaintext. That is not the answer key, but a
  # panel that reads a sibling exam gets the cross-target count prior the audit
  # flagged — the mechanism the whole redesign exists to remove. Staging needs the
  # store; the run does not. So it is present for the copy and absent for the leg.
  # `mv A B` puts A INSIDE B when B already exists. If both the live store and
  # the stowed one are present — which happens whenever a previous leg was halted
  # mid-run and a later one recreated the store — this silently nests one inside
  # the other, and the leg then stages whichever copy happens to sit on top.
  # Reproduced 2026-08-01: the repaired control module ended up one level down
  # while the superseded 29 July copy sat at the top, and staging took the old
  # one. Refuse rather than merge; the two must be reconciled deliberately.
  if [ -d "$CDSFL_TARGETS.away" ]; then
    if [ -d "$CDSFL_TARGETS" ]; then
      halt "both $CDSFL_TARGETS and $CDSFL_TARGETS.away exist — a previous leg was
  interrupted before restoring the store. Reconcile them by hand (the .away copy is
  the one a halted leg stowed) and remove one, then re-run. Merging them by mv would
  nest one inside the other and stage the wrong module."
    fi
    mv "$CDSFL_TARGETS.away" "$CDSFL_TARGETS"
  fi
  bash bench/stage_targets.sh "$MODULE" >> "$STATUS" 2>&1 || halt "$LABEL staging failed ($MODULE)"
  mv "$CDSFL_TARGETS" "$CDSFL_TARGETS.away" \
    || halt "$LABEL: could not put the target store out of reach"
  check_staging "$CFG"
  # EVERY ENTRY, not just directories (2026-09-08). `-type d` meant a sibling
  # document staged as a FILE at the top level was not counted at all, so the
  # "one document staged" guarantee held only against siblings that happened to
  # be directories. Dropping the type filter is strictly stronger and still
  # counts 1 for the legitimate layout, which is a single `current/` directory.
  SIBS=$(find ~/CDSFL_review_targets -mindepth 1 -maxdepth 1 | wc -l | tr -d " ")
  [ "$SIBS" = "1" ] || halt "$LABEL: $SIBS entries staged; the leg must not be able to read a sibling"
  # A log of its own for every launch. Re-running the sequencer after a halt is
  # the intended operating mode, so an appended log mixes 2 runs. Keep the old one.
  [ -s "$LOG" ] && mv "$LOG" "${LOG%.log}.$(date +%Y%m%dT%H%M%S).log"
  : > "$LOG"
  # The founder's window on the whole output (his ruling of 2026-09-21: "You should do this in all cases too").
  bash scripts/local/open_run_tail.sh "$LOG" > /dev/null 2>&1 || log "no window could be opened on $LOG"
  log "launching $LABEL $*"
  env -u ANTHROPIC_BASE_URL -u MallocNanoZone -u MallocStackLogging \
    python3 bench/launch_exp42.py --config "$CFG" "$@" >> "$LOG" 2>&1
  RC=$?
  how_it_stands
}

cc2_probe "$HOME/CDSFL_review_targets/current"

require_cleared 53; run_leg exp53 "$REPO/bench/exp53_configs/53_control_zero_restart_2026-12-27.json" exp53_zone_controller.md
require_cleared 50; run_leg exp50 "$REPO/bench/exp50_configs/50_physics_exam_live_redesigned_2026-09-10.json" exp50_physics.md
require_cleared 51; run_leg exp51 "$REPO/bench/exp51_configs/51_biology_exam_live_redesigned_2026-09-10.json" exp51_biology.md

[ -d "$CDSFL_TARGETS.away" ] && mv "$CDSFL_TARGETS.away" "$CDSFL_TARGETS"
log "THREE LEGS COMPLETE: zero-plant control, physics, biology."
log "STOPPING HERE. The factorial (Exp 52) is not in this chain: how its 4 variants are"
log "  asked is open, and it carries no clearance file. Scoring needs"
log "  the key store unsealed, which only the founder can do."
