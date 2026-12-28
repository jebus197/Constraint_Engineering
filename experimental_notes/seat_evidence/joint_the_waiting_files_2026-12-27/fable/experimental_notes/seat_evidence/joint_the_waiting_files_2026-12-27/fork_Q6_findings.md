<!-- PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 97b885f5e9d629b2bcd0db42cc2d163e2b36725802d8a52d45c1874bffdf8db1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# Fork Q6 (seat fable), joint_the_waiting_files_2026-12-27 — D(c) the watch gate, D(a) the outside text

FINAL, 21:32Z. `S` = this folder. No pytest, board, run, launcher or Claude program was started; tests were
imported and their functions called by `S/fork_Q6_call_gate_tests.py`. Every stand-in process was killed
(`pgrep -f 'launch_exp42.py|run_simulated_experiment.py'` at the end: 0). Nothing was written to `~/.claude`
(state, logs and marker were scratch paths; live hook sha256 still 7cc18d27d0283e0b).

## D(c) VERDICT
As his machine stands the gate holds NOBODY: it is installed and PARKED. Taken out of parking as dispatched it
refuses FOR EVER once 2 sessions are live, also where nothing runs. Repaired in my copy (not applied to his hook).

### Finding Q6-1 — the gate the brief calls "applied and live" is parked, for a fault that is still in it
Tag (my proposal): NOT-SHOWN-TO-HIM. File: `hooks/cy_monitor_gate.py` — `main()` line 577 (as dispatched),
`spend()` lines 402–424 (as dispatched).

(a) PARKED. `~/.claude/hooks/.cy_monitor_gate_PARKED` exists, dated 2026-11-25 15:42. Its own text:
"Parked on the founder's explicit instruction, 2026-11-25T15:42:34+00:00. WHY. Its state file carries no session
component ... so the per-session ceiling of 180 resets on every alternation between two live sessions. It had
refused 795 times against that ceiling, and 409 of 472 refusals since 2026-11-24. TO UNDO: delete this file."
`main()` returns 0 at its 1st line while the file exists. So item 9 of the brief is true of the FILE (same inode
as the project's copy, 2 links, sha 7cc18d27d0283e0b; registered at `~/.claude/settings.json:57`) and false of its
EFFECT: no stop is refused, for a paid run or any other. The new name `launch_exp42.py` in `_RUNNER_PATTERNS`
is reached by its test (which calls `runner_processes()` directly and is green) and by no Stop event.
The comment added on 2026-12-27 ("this name is the 2nd line, for a run whose watch could not start") describes
a line that is not in force. Nothing on the board shows this.
  `python3 S/fork_Q6_gate_plays.py S/before/cy_monitor_gate.py`, part A (1 stand-in naming the launcher alive):
      his marker /Users/georgejackson/.claude/hooks/.cy_monitor_gate_PARKED: EXISTS
      with his marker in force  : exit 0  stderr=''
      with the marker overridden: exit 2  stderr 1st line='A RUN IS STILL LIVE. `cy` is a standing directive and this stop is refused.'
  The project's own `scripts/the_park_files_actually_bind_2026-11-25.py` states the same of the park file.

(b) THE FAULT IT WAS PARKED FOR IS IN THE DISPATCHED FILE. The state holds 1 `key`, 1 `n`, 1 `sess`, 1 `total`;
the Stop of a 2nd session resets all 4, so neither limit (60 per activity, 180 per session) can bind.
  FALSIFIER through the hook's own entry point, 2 sessions taking turns, 70 Stop events each, nothing running,
  1 stand-in that merely names the launcher: `python3 S/fork_Q6_hook_two_sessions.py <gate>`
    as dispatched: `AssertionError: FALSIFIED: with 2 sessions taking turns the hook refused {'A': 70, 'B': 70}
                    of 70 Stop events each, above its own limit of 60 for 1 activity, while nothing ran`
                    (last line of every refusal: `(cy refusal 1 of 60 for this run)`)
    repaired     : `refused of 70 Stop events: {'A': 60, 'B': 60}` then exit 0 `... Allowing the stop so a session
                    cannot be trapped.` / `NOT FALSIFIED: each session was let go at the gate's own limit`
  Same through `decide()`, 400 Stop events per session (`S/fork_Q6_gate_plays.py`, part C):
                                                    as dispatched            repaired
    1 session, same observation                     {'A': 60}                {'A': 60}
    1 session, disjoint every time                  {'A': 180}               {'A': 180}
    2 sessions taking turns, same observation       {'A': 400, 'B': 400}     {'A': 60, 'B': 60}
    2 sessions taking turns, disjoint every time    {'A': 400, 'B': 400}     {'A': 180, 'B': 180}
    3 sessions taking turns, same observation       {'A': 400,'B': 400,'C': 400}  {'A': 60,'B': 60,'C': 60}
  (complete lists, no interval). 2 live sessions are this project's normal state: this round has 2 seats.

REPAIR (my copy only): `hooks/cy_monitor_gate.py`, sha256 228074e9dc4b50d2, 619 -> 657 lines.
  `spend()` 402–446: each session has its own `key`/`n`/`total` under `by_session`; `act` and `epoch` stay
  shared; a state of the old layout is carried on once; a session not refused for `MAX_PULSE_AGE_HOURS` (36 h)
  is forgotten (by TIME, so no number of sessions taking turns can push one out); the top level still names the
  session that spent last. `_count()` 449–453. `session_spent(sess=None)` 456–468. `decide()` line 484.
  As a diff: `S/fork_Q6_gate_repair.diff` (88 lines); applied again by `S/fork_Q6_apply_gate_repair.py`.
TESTS, in the gate's existing test file (no new file):
  `bench/tests/test_a_shell_naming_the_runner_is_not_a_run_2026-11-08.py` 180–244, class
  `TestASecondSessionDoesNotRenewTheLimits`, 4 tests = 5 cases (sha 026fcb6e5ae5e836; diff `S/fork_Q6_gate_test.diff`).
    on the gate as dispatched: `TOTAL: 0 passed, 5 failed` (e.g. `FAILED: {'A': 220, 'B': 220}`)
    on the repair            : `TOTAL: 5 passed, 0 failed`
  All 4 test files of the gate on the repair (`python3 S/fork_Q6_call_gate_tests.py <4 files>`):
    `TOTAL: 45 passed, 2 failed, 3 skipped, 2 xfailed`. The 2 strict xfails of B209 are still xfailed (no XPASS).
    The 2 failures are of THIS FENCED COPY and fail the same on the dispatched gate (9 passed, 7 failed there):
      `test_a_shell_naming_the_runner_is_not_reported` — `ps` cannot be executed inside the seat's fence
        (`PermissionError: [Errno 1] Operation not permitted: 'ps'`), so `_is_shell` takes its keep-arm;
      `test_the_committed_hook_is_the_one_that_runs` — my copy is not his hook's inode, by intent.
  Deliberate breaks of the repaired gate (`python3 S/fork_Q6_break_the_gate.py`): `4 breaks, 0 lost`
    (launcher's name removed; a session's count not looked up; ceiling read for no session; nobody forgotten).
    They are NOT added to `experimental_notes/data/deliberate_breaks_2026-12-23.json` (not my file).
  `python3 scripts/citation_content_guard_2026-09-10.py` with the repair in place: `OUTSIDE it: 0`, 0/189.
  `scripts/which_cy_refusal_key_survives_2026-11-23.py` still runs to its end on the repair.
WHAT IS NOT MINE TO DO: deleting the marker. It was set on his instruction. The repair is what makes that safe.
ON HIS MACHINE the repaired file must be written IN PLACE (`cp` keeps the inode; `git apply`, `git checkout` and
an editor's save-by-rename do not): otherwise the live hook silently stays the old file and
`test_the_committed_hook_is_the_one_that_runs` turns red. Check: `stat -f '%i %l' hooks/cy_monitor_gate.py ~/.claude/hooks/cy_monitor_gate.py`.

### What counts as a run where nothing runs (marker overridden) — the old pattern, quantified, LEFT
`S/fork_Q6_gate_plays.py` part B, `runner_processes()` of the gate itself:
  REPORTED AS A RUN: python naming the launcher as an argument; `tail -f` on a file of that name; `cat` of a note
  whose name holds the launcher's; `grep` FOR the name; an own script named launch_exp42.py `--dry-run`; a name
  the regex dot lets through (`launch_exp42Xpy`); a stopped (SIGSTOP) python naming it; a SHELL naming it.
  -> 8 of 8 here. The shell row is this fence's doing (`ps` refused); on his machine the shell is dropped, so
     7 of 8 is what I expect there — UNTESTED.
  not reported: editor- and py_compile-shaped stand-ins on `bench/reference_runner_v3.py` (no pattern names the
  runner); a zombie; the hook's own ancestor naming the launcher (hook exit 0; macOS `pgrep` leaves out its own
  ancestors even where `ps` fails).
  It is the same rule `run_simulated_experiment.py` has had since 2026-11-08 ("ANY match counts ... EXCEPT a
  shell"). With the repair each such case costs a session at most 60 refusals; without it, for ever with a 2nd
  session. The refusal names the pids and not their command lines. NEITHER-PARK-IT.
Planted pulses, `python3 S/fork_Q6_gate_pulses.py hooks/cy_monitor_gate.py`, `live_runs()` of the gate itself:
  silent : paid run and its watch both killed (pid gone, never said ended); a pulse 37 h old; a run that said ended
  HOLDS  : the pulse's pid given to another program since (LIVE; WATCH DEAD at 35 h); no pid in the pulse (35 h);
           `written_at` 400 days ahead after a clock step (LIVE); a killed board run (KILLED, by design 2026-12-23)
  -> 5 of 8 planted pulses hold a stop although nothing runs. All 5 are older behaviour; the paid start passes
     `--pid` and its watch writes `ended`, so a paid run adds no new case. NEITHER-PARK-IT.
The gate's own limit, answered: it is a COUNT (60 per activity, 180 per session), never a time; age is the wall
clock of `written_at` (stale after 180 s, ignored after 36 h); state in `~/.claude/hooks/.cy_monitor_gate_state.json`.
  Executed on the repair: state folder not writable -> `(False, 61, 0)`, the stop is allowed; corrupt state or a
  state of a wrong shape -> counting starts again at 1 and binds at 60.
  His live state file reads `{"key": "|e107", "n": 81, "act": ["dir:run1"], "epoch": 107, "sess": "", "total": 81}`,
  written 2026-12-23 17:01 while parked: `main()` cannot have written it, so some direct caller of
  `decide()`/`spend()` ran without `CDSFL_CY_STATE`. Harmless while parked; recorded.
What he is shown when it refuses: nothing. Exit 2 hands the text to the assistant. READ, not executed with a
real Claude program.
UNTESTED: another user's process (by reading, `pgrep -f` has no `-u`, so it would count); anything with `ps`
working; the hook under a real Stop event.

### Finding Q6-2 — after its 12 hours the paid watch writes "ended" into the pulse of a run that is still alive
Tag (my proposal): NOT-SHOWN-TO-HIM. NOT repaired in a file: `scripts/cy_watchdog_2026-10-02.py` is not a file of
this fork and not in changed.diff. Outside the strict question (it is where something DOES run), found on the way.
File: `scripts/cy_watchdog_2026-10-02.py` 920–939 (the give-up, then `write_pulse(..., ended=True, ...)` on EVERY
way out); `bench/tools/run_simulated_experiment.py:528` passes `--max-hours 12` for the paid start too
(`paid_start.prepared` borrows `_start_cy_watchdog`). The gate's own comment says 24 h (`MAX_REFUSALS`).
In a run: a paid run that works longer than 12 h in 1 process has no watch from then on (no stall report, no
heartbeat, no `end_a_runaway`), and its pulse reads `ended: true, verdict: NO_SIGNAL`. The gate skips a pulse
that says ended, so its WATCH DEAD line ("Re-arm the watchdog on it now") cannot be said; if it were not parked it
would fall back on the name and say "... with NO pulse file — a run started before the pulse existed". The only
trace is 1 line in `cy_watchdog.log`. This corrects my own blind statement 8 ("the 12 hours are reports"): read
then, executed now.
  FALSIFIER, the REAL watch program on a stand-in that stays alive, give-up set to about 1 s:
  `python3 S/fork_Q6_watch_gives_up.py hooks/cy_monitor_gate.py`
    watch said: [cy ...] WATCHDOG: giving up after 0.0003 h — re-arm if the run is still expected to be alive
    stand-in still alive: True | pulse: ended=True pid=2825 pid_alive=True verdict=NO_SIGNAL
    gate.live_runs(): live=0 watch-dead=0 | gate.runner_processes() names the stand-in: True
    AssertionError: FALSIFIED: the watch gave up on a run that is still alive and wrote ended=True into its
    pulse, so the gate's WATCH DEAD line cannot be said for it
  PROPOSAL, 1 expression, `S/fork_Q6_watchdog_hunk.diff`: `ended=bool(ended or not pid or not _pid_alive(pid))`.
  On a scratch copy carrying it: `pulse: ended=False ... | gate.live_runs(): live=1` / `NOT FALSIFIED`; and a
  stand-in that really ends still gives `ended=True` on both (`python3 S/fork_Q6_watch_normal_end.py <watch>`).
  NOT RUN: the 11 test files that name the watch program. So it is a proposal and not a delivered repair.
How often: of 98 archived run folders whose name has no "sim", 8 span more than 12 h from the first to the last
answer file (complete list). That span counts pauses and resumes, and 2 of the 8 hold 1 round, so it is an upper
bound of poor quality; a resume starts a fresh watch with 12 h of its own.

## D(a) VERDICT — SOUND. cc2's blind statement 8 HOLDS, clause by clause, on a stand-in
10 of the 13 waiting files name an absolute target outside the project
(`/Users/georgejackson/CDSFL_review_targets/current/<id>.md`, `panel_cwd` its folder); the 3 of exp56 name
`bench/cdsfl_registry/engine.py` and no `panel_cwd` (complete list). `python3 S/fork_Q6_the_13_files_targets.py`:
`10 of 13 name an absolute target outside the project; 10 of 10 are taken as typed` by the runner's own
`repo_relative_target`; `panel_cwd ...: dr-xr-xr-x symlink=False`. Only paths and permission bits were read.
`bench/decomposed_dispatch.py` and `bench/experiment_11_orchestrator.py` join the target with nothing (grep: 0 hits).
PLAYED with a 5-line stand-in below a stand-in staged folder and a 3-file throwaway project, through the real
functions: `CDSFL_SHADOW_LOG_DIR=$(mktemp -d) python3 S/fork_Q6_outside_text_play.py` ->
`NOT FALSIFIED: 0 broken clause(s) []`. Runner lines below are those of the file AS DISPATCHED
(`S/before/reference_runner_v3.py`, sha 5045a86349b1cc20); another fork was editing the working file while I
played, and the 9 functions I played are byte-identical in both (only `_check_hardened_convergence` differs).
Rows, all `ok`:
  1. a staged outside target stays absolute, unchanged; `../` that leaves the staged folder, a folder that only
     BEGINS like it, and `/etc/hosts` are refused (ValueError).
  2. `Path(root) / <absolute>` is the absolute path at the read sites (7617, 7810, 8189, 9105, 9986, 20642,
     21767), so the REAL text is read; `relative_to(REPO_ROOT)` raises and every such site catches it
     (774, 13852, 16504, 20167, 20267; 6648 is guarded by `startswith`) — the catch clauses READ, the raise executed.
  3. `_build_discrimination_overlay`: the changed text lands at `CDSFL_review_targets/current/<name>` in the
     overlay; its twin in another run's folder holds the same text; the REAL text and the real twin are
     unchanged; `_retarget_falsifier` points a test at the overlay whether it writes the path in 1 piece or in 2
     (1 swap each); an absolute target outside the staged folder is refused.
  4. `fix_efficacy._overlay_verdict`: `text as it is: CONFIRMED (1 swap) | corrected text: REFUTED (1 swap)` —
     the test reads the overlay's text and not the real one.
  5. `_materialize_target_into` with (absolute, absolute): the text is laid out by its bare name only.
  6. afterwards the real text and the real twin are byte-identical and nothing was added beside them.
With the paid run's closed list set (`python3 S/fork_Q6_outside_text_under_the_closed_list.py`): an honest test
that opens its staged text by absolute path or by bare name reaches it, and `bench/results` is refused
(`INTEGRITY VIOLATION`). `NOT FALSIFIED`.
RECORDED AND LEFT (NEITHER-PARK-IT):
  a. 9 of the 10 outside targets are not on disk today (`FileNotFoundError`); only exp53's control text is. By
     design: `bench/arc_sequencer.sh` stages exactly 1 text per leg (line 179) and `check_staging` halts on a
     missing one (lines 76–77). A start BY HAND with the text not staged meets no refusal: the aliveness probe
     (runner line 20071) asks every seat first, then `repo_relative_target` (20078) or `read_text` (20165) ends
     in a traceback. READ, not executed (it would be a start).
  b. The staged-folder test is textual (`os.path.normpath`). The same file through another spelling of its
     folder (`/private/var/...` for `/var/...`) is refused with "outside the repository root" (executed). His 10
     files spell the folder exactly as `os.path.expanduser` gives it, so none is affected; a start under another
     HOME would refuse all 10.
  c. My blind note "no waiting file switches the overlay path on" was too strong: the control on a corrected
     copy runs whenever a reviewer SUPPLIES one (`_apply_discrimination_control`, presence-gated), asked or not.
     Played above, it writes nothing outside the overlay.
NOT REACHED in D(a): a fence applied to the reviewer standing in the staged folder (no 2nd fence inside this one);
`_apply_back_setup` with an outside target (13 of 13 files switch it off, the DEFAULT is on); a resume.

## Files changed by this fork
  hooks/cy_monitor_gate.py                                                    (402–468, 484)
  bench/tests/test_a_shell_naming_the_runner_is_not_a_run_2026-11-08.py       (import json; 180–244)
  NOT changed: bench/panel_sandbox.py, bench/tests/test_the_staged_target_root_is_in_scope_2026-11-08.py,
  bench/reference_runner_v3.py (no S/fork_Q6_runner_hunk.diff: no fault that warrants one),
  scripts/cy_watchdog_2026-10-02.py (proposal only: S/fork_Q6_watchdog_hunk.diff).
Before-copies: S/before/cy_monitor_gate.py, S/before/test_a_shell_naming_the_runner_is_not_a_run_2026-11-08.py.
Scripts: fork_Q6_gate_plays.py, fork_Q6_hook_two_sessions.py, fork_Q6_watch_gives_up.py, fork_Q6_watch_normal_end.py, fork_Q6_gate_pulses.py, fork_Q6_call_gate_tests.py,
fork_Q6_break_the_gate.py, fork_Q6_apply_gate_repair.py, fork_Q6_apply_gate_test.py, fork_Q6_outside_text_play.py,
fork_Q6_the_13_files_targets.py, fork_Q6_outside_text_under_the_closed_list.py.

## What would refute me
  Q6-1(a): a Stop event on his machine today that this hook refuses (exit 2) with the marker file in place.
  Q6-1(b): 2 sessions taking turns on the dispatched file where one is let go at 60 — it would show a session
           component in the state that my play does not see.
  D(a):    a function on the path of a paid run that opens the staged text for writing, or joins it with a folder
           by string and not by `Path`/`os.path.join`. I followed the sites `grep` gives for `test_article`,
           `relative_to`, `_STAGED_MIRROR` and `STAGED_TARGET_ROOT`, not every caller of every helper.
