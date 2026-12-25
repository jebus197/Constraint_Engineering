<!-- PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b4a3d7e1af83587a4acc481b44facf58b7a2c14685db49584298e23cacce3b5f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# FORK B report (seat `fable`): Question B (the seal) and the played part of Question C

Task: play every end of a run with the test's own driver `PLAYS`, read the 4 records of each end side by side, and attack the seal. No pytest, no board, no launcher. At most 2 runner processes at a time. `E` = this folder. Run every command from the repository root. Runner as dispatched: sha256 `f5d9490d4a0b1e63` (unchanged by me: **I repaired nothing and edited no project file**). Actuator `cb57549321c0c11c` and watchdog `0610dee42aeac39f`, both as dispatched, checked after the last run.

## Verdict, in 6 lines

- **C, a run cut off in its close and carried on: SOUND for 3 of the 4 ends.** Converged, halted (in round 1 and in its last round) and out of rounds: 0 differences in report, saved state and end signal against the run never cut. Closed twice (cut after the sweep's save): 0. With fixes folded back at the close, as B20 has it: see the last section.
- **C, the clock stop: by design another run after a carry-on, and the final report then holds no word of the clock.** NEITHER-PARK-IT.
- **C, the row: every end but a convergence is now logged HOLD, "so the two disagree".** Out of rounds is the plainest case: its reason reads `UNRECORDED_STOP (the round loop exited by a path that names no reason ...)`. The settings file says HOLD is logged for the alarm only. UNINTERPRETABLE as the 2 texts stand together; the row is the parent's file, the sentence is Question E.
- **C, 1 end still logged "DONE ... its watch agrees" that the run itself calls INCOMPLETE: a stall stop.** Off by default (`stall_gamma_termination_enabled=False`, `stall_earliest_round=15`), so B20 cannot meet it. NEITHER-PARK-IT.
- **B(a): SOUND.** 41 kinds of value through the real function and the real chain: the 8 that still stop the seal also stop the report file from being written, so none reaches the seal alone. A real record holds, beyond plain JSON, only the pair that was repaired and 1 int key.
- **B(b): what the seal saw is what is written (0 keys differ in 17 runs), but 9 keys of the report on disk are never sealed, `hil_paused_at` and `stop_reason` among them, and `verify_chain()` does not notice a changed report.** As it always was; NEITHER-PARK-IT.

## What I ran

| command | what it gives |
|---|---|
| `python3 -B $E/qc_play_every_end.py "$PWD" /tmp/x/plays` | 17 run folders, 33 legs; after every leg the 4 records -> `$E/qc_the_4_records_of_every_end.json` |
| `python3 -B $E/qc_uncut_against_cut_and_carried_on.py "$PWD" /tmp/x/plays` | the test's own `_differs` on 10 pairs -> `$E/qc_uncut_against_cut_and_carried_on.json` |
| `python3 -B $E/qc_a_stalled_run_is_recorded_as_done_and_agreed.py "$PWD"` | all 58 archived end signals, and a stall stop's, through the real watch and the real classifier |
| `python3 -B $E/qc_the_close_with_fixes_folded_back.py "$PWD" /tmp/x/foldback` | the close with `apply_fixes_back_enabled=True` |
| `python3 -B $E/qb_which_value_still_stops_the_seal.py "$PWD"` | 41 kinds of value through the real `_floats_to_strings` and `VerificationChain` |
| `python3 -B $E/qb_what_a_real_record_holds_when_it_is_sealed.py "$PWD" /tmp/x/spy` | every type a real record holds at the moment of the seal -> `.json` beside it |
| `python3 -B $E/qb_what_the_seal_covers.py "$PWD" /tmp/x/plays` | report on disk against the sealed record, 17 runs, and 3 deliberate changes -> `.json` beside it |

The driver is `PLAYS`, taken out of `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py` by `ast`. For the ends it does not have I made 7 textual replacements, each asserted to match exactly once (they stand at the top of `qc_play_every_end.py`): `closeU` and `haltU` (converged, halted in round 1, close NOT cut), `haltLU`/`haltL` (halted in round 2, the last), `throughC` and `clockC` (out of rounds, clock stop, cut where the sweep begins), and `<how>!` (start fresh). The row of the watching program is made by the real `read_outcome` and `write_pulse` of `scripts/cy_watchdog_2026-10-02.py`, as its `main` makes the last pulse (lines 934 to 939), and read by the real `read_pulse` and `classify` of `bench/tools/cy_actuator_2026-11-03.py` with the leg's real exit code. All 33 legs ended with the exit code expected. The last row of the 17 runs: 14 HOLD and 3 DONE, the 3 DONE being the 3 convergences.

## QUESTION C: the 4 records of every end

| run, leg | exit | REPORT | SAVED STATE | END SIGNAL | WATCH (`read_outcome`) | ROW (`classify`) |
|---|---|---|---|---|---|---|
| **conv_uncut** 0 `closeU` — converged in round 0, never cut | 0 | 1 round(s); converged_at 0; stop_reason `PLANTED`; convergence_reason `PLANTED`; carried_on_at []; NO PAUSE; swept 2; sealed | converged True; verdict saved: {converged_at 0, convergence_reason PLANTED}; kept registry yes | CONVERGED / `PLANTED` | CLEAN | **DONE**: the run completed and its watch agrees |
| **closed** 0 `close` — converged, CUT where the close begins, carried on | 137 | none | converged True; verdict saved: {converged_at 0, convergence_reason PLANTED}; kept registry no | CONVERGED / `PLANTED` | CLEAN | **HOLD**: the run exited 137, which is a failure and not a pause; a failure is the human's to read, not the actuator's to drive past |
| **closed** 1 `on` | 0 | 1 round(s); converged_at 0; stop_reason `PLANTED`; convergence_reason `PLANTED`; carried_on_at [1]; NO PAUSE; swept 2; sealed | converged True; verdict saved: {converged_at 0, convergence_reason PLANTED}; kept registry yes | CONVERGED / `PLANTED` | CLEAN | **DONE**: the run completed and its watch agrees |
| **swept** 0 `close` — converged, cut where the close begins, cut AGAIN after the sweep was saved, carried on | 137 | none | converged True; verdict saved: {converged_at 0, convergence_reason PLANTED}; kept registry no | CONVERGED / `PLANTED` | CLEAN | **HOLD**: the run exited 137, which is a failure and not a pause; a failure is the human's to read, not the actuator's to drive past |
| **swept** 1 `swept` | 137 | none | converged True; verdict saved: {converged_at 0, convergence_reason PLANTED}; kept registry yes | CONVERGED / `PLANTED` | CLEAN | **HOLD**: the run exited 137, which is a failure and not a pause; a failure is the human's to read, not the actuator's to drive past |
| **swept** 2 `on` | 0 | 1 round(s); converged_at 0; stop_reason `PLANTED`; convergence_reason `PLANTED`; carried_on_at [1]; NO PAUSE; swept 2; sealed | converged True; verdict saved: {converged_at 0, convergence_reason PLANTED}; kept registry yes | CONVERGED / `PLANTED` | CLEAN | **DONE**: the run completed and its watch agrees |
| **halted_uncut** 0 `haltU` — halted by the alarm in round 1, never cut | 0 | 2 round(s); halted at 1; stop_reason `HALTED_IRREDUCIBLE_QUEUE_ALARM`; convergence_reason `HALTED_IRREDUCIBLE_QUEUE_ALARM`; carried_on_at []; NO PAUSE; swept 4; sealed | converged False; verdict saved: {halted True, halted_at_round 1, convergence_reason HALTED_IRREDUCIBLE_QUEUE_ALARM}; kept registry yes | INCOMPLETE / `HALTED_IRREDUCIBLE_QUEUE_ALARM` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='HALTED_IRREDUCIBLE_QUEUE_ALARM'), so the two disagree; a ru… |
| **halted** 0 `halt` — halted in round 1, CUT in its close, carried on | 137 | none | converged False; verdict saved: {halted True, halted_at_round 1, convergence_reason HALTED_IRREDUCIBLE_QUEUE_ALARM}; kept registry no | INCOMPLETE / `HALTED_IRREDUCIBLE_QUEUE_ALARM` | BAD | **HOLD**: the run exited 137, which is a failure and not a pause; a failure is the human's to read, not the actuator's to drive past |
| **halted** 1 `on` | 0 | 2 round(s); halted at 1; stop_reason `HALTED_IRREDUCIBLE_QUEUE_ALARM`; convergence_reason `HALTED_IRREDUCIBLE_QUEUE_ALARM`; carried_on_at [2]; NO PAUSE; swept 4; sealed | converged False; verdict saved: {halted True, halted_at_round 1, convergence_reason HALTED_IRREDUCIBLE_QUEUE_ALARM}; kept registry yes | INCOMPLETE / `HALTED_IRREDUCIBLE_QUEUE_ALARM` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='HALTED_IRREDUCIBLE_QUEUE_ALARM'), so the two disagree; a ru… |
| **haltL_uncut** 0 `haltLU` — halted in round 2 (its LAST), never cut | 0 | 3 round(s); halted at 2; stop_reason `HALTED_IRREDUCIBLE_QUEUE_ALARM`; convergence_reason `HALTED_IRREDUCIBLE_QUEUE_ALARM`; carried_on_at []; NO PAUSE; swept 5; sealed | converged False; verdict saved: {halted True, halted_at_round 2, convergence_reason HALTED_IRREDUCIBLE_QUEUE_ALARM}; kept registry yes | INCOMPLETE / `HALTED_IRREDUCIBLE_QUEUE_ALARM` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='HALTED_IRREDUCIBLE_QUEUE_ALARM'), so the two disagree; a ru… |
| **haltL** 0 `haltL` — halted in its last round, CUT in its close, carried on | 137 | none | converged False; verdict saved: {halted True, halted_at_round 2, convergence_reason HALTED_IRREDUCIBLE_QUEUE_ALARM}; kept registry no | INCOMPLETE / `HALTED_IRREDUCIBLE_QUEUE_ALARM` | BAD | **HOLD**: the run exited 137, which is a failure and not a pause; a failure is the human's to read, not the actuator's to drive past |
| **haltL** 1 `on` | 0 | 3 round(s); halted at 2; stop_reason `HALTED_IRREDUCIBLE_QUEUE_ALARM`; convergence_reason `HALTED_IRREDUCIBLE_QUEUE_ALARM`; carried_on_at [3]; NO PAUSE; swept 5; sealed | converged False; verdict saved: {halted True, halted_at_round 2, convergence_reason HALTED_IRREDUCIBLE_QUEUE_ALARM}; kept registry yes | INCOMPLETE / `HALTED_IRREDUCIBLE_QUEUE_ALARM` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='HALTED_IRREDUCIBLE_QUEUE_ALARM'), so the two disagree; a ru… |
| **whole** 0 `through` — out of rounds (3 of 3), never cut | 0 | 3 round(s); stop_reason `UNRECORDED_STOP (...names no reason...)`; convergence_reason empty; carried_on_at []; NO PAUSE; swept 5; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (...names no reason...)'), so the two disag… |
| **rounds_cut** 0 `throughC` — out of rounds, CUT in its close, carried on | 137 | none | converged False; verdict saved: none; kept registry no | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited 137, which is a failure and not a pause; a failure is the human's to read, not the actuator's to drive past |
| **rounds_cut** 1 `on` | 0 | 3 round(s); stop_reason `UNRECORDED_STOP (...names no reason...)`; convergence_reason empty; carried_on_at [3]; NO PAUSE; swept 5; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (...names no reason...)'), so the two disag… |
| **whole_on** 0 `through` — out of rounds and finished, then carried on by hand | 0 | 3 round(s); stop_reason `UNRECORDED_STOP (...names no reason...)`; convergence_reason empty; carried_on_at []; NO PAUSE; swept 5; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (...names no reason...)'), so the two disag… |
| **whole_on** 1 `on` | 0 | 3 round(s); stop_reason `UNRECORDED_STOP (...names no reason...)`; convergence_reason empty; carried_on_at [3]; NO PAUSE; swept 5; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (...names no reason...)'), so the two disag… |
| **agreed** 0 `agree` — `agree`: 1 round, the state gate says converged (earliest_stop_round 9) | 0 | 1 round(s); stop_reason `UNRECORDED_STOP (...names no reason...)`; convergence_reason empty; carried_on_at []; NO PAUSE; swept 2; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (...names no reason...)'), so the two disag… |
| **clocked** 0 `clock` — stopped by the clock after round 0 | 0 | 1 round(s); stop_reason `WALL_CLOCK_CAP: 6 s had passed, of 0 s allowed, before roun…`; convergence_reason `WALL_CLOCK_CAP: 6 s had passed, of 0 s …`; carried_on_at []; NO PAUSE; swept 2; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `WALL_CLOCK_CAP: 6 s had passed, of 0 s allowed, before roun…` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='WALL_CLOCK_CAP: 6 s had passed, of 0 s allowed, before roun… |
| **clocked_cut** 0 `clockC` — stopped by the clock, CUT in its close, carried on | 137 | none | converged False; verdict saved: none; kept registry no | INCOMPLETE / `WALL_CLOCK_CAP: 6 s had passed, of 0 s allowed, before roun…` | BAD | **HOLD**: the run exited 137, which is a failure and not a pause; a failure is the human's to read, not the actuator's to drive past |
| **clocked_cut** 1 `on` | 0 | 3 round(s); stop_reason `UNRECORDED_STOP (...names no reason...)`; convergence_reason empty; carried_on_at [1]; NO PAUSE; swept 5; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (...names no reason...)'), so the two disag… |
| **clocked_on** 0 `clock` — stopped by the clock and finished, then carried on | 0 | 1 round(s); stop_reason `WALL_CLOCK_CAP: 6 s had passed, of 0 s allowed, before roun…`; convergence_reason `WALL_CLOCK_CAP: 6 s had passed, of 0 s …`; carried_on_at []; NO PAUSE; swept 2; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `WALL_CLOCK_CAP: 6 s had passed, of 0 s allowed, before roun…` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='WALL_CLOCK_CAP: 6 s had passed, of 0 s allowed, before roun… |
| **clocked_on** 1 `on` | 0 | 3 round(s); stop_reason `UNRECORDED_STOP (...names no reason...)`; convergence_reason empty; carried_on_at [1]; NO PAUSE; swept 5; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (...names no reason...)'), so the two disag… |
| **clocked_paused** 0 `clock` — stopped by the clock, carried on, PAUSED in round 1, carried on | 0 | 1 round(s); stop_reason `WALL_CLOCK_CAP: 8 s had passed, of 0 s allowed, before roun…`; convergence_reason `WALL_CLOCK_CAP: 8 s had passed, of 0 s …`; carried_on_at []; NO PAUSE; swept 2; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `WALL_CLOCK_CAP: 8 s had passed, of 0 s allowed, before roun…` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='WALL_CLOCK_CAP: 8 s had passed, of 0 s allowed, before roun… |
| **clocked_paused** 1 `pause1` | 42 | 1 round(s); stop_reason `WALL_CLOCK_CAP: 8 s had passed, of 0 s allowed, before roun…`; convergence_reason `WALL_CLOCK_CAP: 8 s had passed, of 0 s …`; carried_on_at []; NO PAUSE; swept 2; sealed | converged False; verdict saved: none; kept registry no | INCOMPLETE / `WALL_CLOCK_CAP: 8 s had passed, of 0 s allowed, before roun…` | BAD | **RESUME**: the run saved a checkpoint and paused for review, and its process has exited, so a resume cannot collide with a live run |
| **clocked_paused** 2 `on` | 0 | 3 round(s); stop_reason `UNRECORDED_STOP (...names no reason...)`; convergence_reason empty; carried_on_at [1, 2]; paused at [1]; swept 5; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (...names no reason...)'), so the two disag… |
| **paused** 0 `pause1!` — paused in round 1, carried on | 42 | none | converged False; verdict saved: none; kept registry no | none | NO_SIGNAL | **RESUME**: the run saved a checkpoint and paused for review, and its process has exited, so a resume cannot collide with a live run |
| **paused** 1 `on` | 0 | 3 round(s); stop_reason `UNRECORDED_STOP (...names no reason...)`; convergence_reason empty; carried_on_at [2]; paused at [1]; swept 5; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (...names no reason...)'), so the two disag… |
| **carried** 0 `cut0` — cut0, stop1, pause1, cut2, on (the test's own) | 137 | none | none | none | NO_SIGNAL | **HOLD**: the run exited 137, which is a failure and not a pause; a failure is the human's to read, not the actuator's to drive past |
| **carried** 1 `stop1` | 137 | none | converged False; verdict saved: none; kept registry no | none | NO_SIGNAL | **HOLD**: the run exited 137, which is a failure and not a pause; a failure is the human's to read, not the actuator's to drive past |
| **carried** 2 `pause1` | 42 | none | converged False; verdict saved: none; kept registry no | none | NO_SIGNAL | **RESUME**: the run saved a checkpoint and paused for review, and its process has exited, so a resume cannot collide with a live run |
| **carried** 3 `cut2` | 137 | none | converged False; verdict saved: none; kept registry no | none | NO_SIGNAL | **HOLD**: the run exited 137, which is a failure and not a pause; a failure is the human's to read, not the actuator's to drive past |
| **carried** 4 `on` | 0 | 3 round(s); stop_reason `UNRECORDED_STOP (...names no reason...)`; convergence_reason empty; carried_on_at [0, 1, 2]; paused at [1]; swept 5; sealed | converged False; verdict saved: none; kept registry yes | INCOMPLETE / `UNRECORDED_STOP (...names no reason...)` | BAD | **HOLD**: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (...names no reason...)'), so the two disag… |

Not in the table, the same in all 17 final reports: `converged` is absent (see C6), `hil_paused_at_round` is null, the chain verifies.

### Every place where 2 of the 4 records tell a reader different things

**C1. Out of rounds, the plainest end after a convergence: the row says HOLD, "so the two disagree", and the reason says nobody recorded why.** UNINTERPRETABLE (with the settings file as it stands).
- Runs: `whole`, `rounds_cut` leg 1, `whole_on`, `paused` leg 1, `carried` leg 4, `clocked_cut` leg 1, `clocked_on` leg 1, `clocked_paused` leg 2, `agreed`. 9 of the 17 final ends.
- Report: `stop_reason` = `UNRECORDED_STOP (the round loop exited by a path that names no reason; see the run log)`, `convergence_reason` empty. Signal: `INCOMPLETE`, the same reason. Watch: `BAD`. Row, word for word: `HOLD: the run exited cleanly but its watch recorded the end as BAD (status='INCOMPLETE' reason='UNRECORDED_STOP (the round loop exited by a path that names no reason; see the run log)'), so the two disagree; a run that stopped without converging is the human's to read`.
- What a reader is told that is not so: (a) "the two disagree": nothing disagrees, the run played its last round and exited 0; (b) "names no reason": the reason is the round cap, and the runner's own log gives the round-budget advisory for it; (c) `_what_counts_as_success` in both settings files says end (1) is "A verdict of its own, or the last round" and names HOLD for end (3), the alarm, only.
- Since today's HOLD the rule is in fact: **DONE for a convergence, HOLD for every other end** (last round, alarm, clock; 31 + 2 of the 58 archived end signals against 25, see C7's command). By the settings file's own figure 6 of 20 replayed runs end without a verdict of their own within 6 rounds; with the halts, my last round counted 10 of 20 that the watch calls BAD (0.5000, Wilson 0.2993 to 0.7007). About half of B20's possible ends are therefore HOLD rows.
- The runner's `UNRECORDED_STOP` for a round-cap exit is old and is kept on purpose (`reference_runner_v3.py` lines 23211 to 23222, 4 guards), so I changed nothing there. What is new today is the row. Either the sentence in the settings file is corrected (Question E) or the row's reason stops saying "the two disagree" of an end that is not a disagreement. Both are outside my files.
- Also by reading, for whoever rules on HOLD: `bench/tools/run_simulated_experiment_sandboxed.sh` lines 262 to 265 remove the sandbox whenever the exit code is 0, HOLD or not, after the run folder is copied home. "The human's to read" then means the folder at home, not the copy.

**C2. A clock stop that is carried on: the final report holds no word of the clock.** NEITHER-PARK-IT.
- `clocked_cut`, `clocked_on`, `clocked_paused`: leg 0 says `WALL_CLOCK_CAP: 6 s had passed, of 0 s allowed, before round 1 could start` in report, signal, watch and row alike (HOLD). That part of `cc2`'s repair is SOUND.
- Carried on, the leg has a clock of its own (as the comment at line 20824 says) and plays rounds 1 and 2. The final report: 3 rounds, `stop_reason` `UNRECORDED_STOP ...`, `carried_on_at [1]`. `WALL_CLOCK_CAP` stands nowhere in it. For `clocked_on` the first leg's finished, sealed 1-round report, its signal and its chain are replaced. Only the decision log keeps the earlier HOLD row.
- `whole` against `clocked_on`: 0 differences in state and signal; in the report 5, all `immune_memory` (C5). So the carried-on run is the 3-round run, which is right; it only cannot say that the clock stopped it once.
- UNTESTED and for the parent: at a clock stop the run exits 0, so the sandbox script removes the copy. Whether the start script can then carry a clock-stopped B20 on at all, as `_time_limit` in the settings says ("The clock starts again in every carried-on leg"), I did not play: it needs the launcher.

**C3. A pause in a leg that follows a finished leg: 3 of the 4 records still tell the earlier end.** NEITHER-PARK-IT.
- `clocked_paused` leg 1 (exit 42): the report on disk is leg 0's (1 round, `WALL_CLOCK_CAP`, sealed); the signal is leg 0's (`INCOMPLETE`); the watch reads that signal and says `BAD`; the row says `RESUME`, rightly, and since today carries `pulse_verdict: BAD` and the clock's sentence in its evidence. Only after a clock stop that was carried on.

**C4. At every pause the watch's own verdict is `NO_SIGNAL`, "the run recorded no verdict at all".** NEITHER-PARK-IT.
- `paused` leg 0, `carried` leg 2: the run wrote `played_hil_r01.json`, and the row says `RESUME: the run saved a checkpoint and paused for review ...`. The watch looks for `completion_signal.json` and `*_report.json` only. Old; but since today that sentence is copied into the RESUME row as `pulse_detail`, on the 1 path B20 exists to test.

**C5. A run that closes twice completely reports `immune_memory.recorded: false` with an error.** NEITHER-PARK-IT.
- `whole_on`, `clocked_on`, `clocked_paused`: `"experiment 'played' is already recorded in this memory (ingested: ['played']). Re-ingesting would double-count ..."`. The refusal is right. The memory keeps the 1st close: for a clock stop that is 1 round of 3. `swept` (cut before the memory is loaded) says `recorded: true`.

**C6. No report holds `converged`; the saved state and the signal do.** NEITHER-PARK-IT.
- `grep -n 'result\["converged"\]\s*=' bench/reference_runner_v3.py` finds nothing. Line 23250 reads `result.get("converged")`, so the round-budget advisory is logged for a converged run too (`conv_uncut`'s log: 1 such line). A reader of the report has `converged_at` and `convergence_reason` only, and C7 shows why those 2 are not enough.

**C7. `convergence_reason` and `converged_at` are also written for stops that are no convergence, and the watch reads the word.** NEITHER-PARK-IT: B20 cannot meet the case that bites.
- Alarm: `convergence_reason` = `HALTED_IRREDUCIBLE_QUEUE_ALARM`. Clock, since today: `convergence_reason` = `WALL_CLOCK_CAP: ...`; the chain's sealed metadata carries it under that name.
- Stall stop (line 23097): `converged_at` = the round and `convergence_reason` = `STALL_CONVERGED: ...`, while `brain.state.converged` stays False, so the signal says `INCOMPLETE`. `read_outcome` (line 540) finds `CONVERGED` in the reason and no `HALT`: `CLEAN`. The row: `DONE: the run completed and its watch agrees`. That is the sentence today's HOLD was made to end, on the 1 end where the run's own status says otherwise.
- Falsifier `qc_a_stalled_run_is_recorded_as_done_and_agreed.py`, output:
```
58 archived end signals, by (the run's own status, the watch, the row):
    31  ('INCOMPLETE', 'BAD', 'HOLD')
    25  ('CONVERGED', 'CLEAN', 'DONE')
     2  ('BUDGET_EXHAUSTED', 'BAD', 'HOLD')
runs whose own signal does NOT say CONVERGED and that are logged DONE: 0
a stall stop today: status INCOMPLETE, reason 'STALL_CONVERGED: open_ch=3 static 3r, contested=1 static 3r, gamma=0.512 >= 0.5'
  the watch: CLEAN | the row: DONE: the run completed and its watch agrees
FALSIFIED: an end the run itself calls INCOMPLETE is logged as DONE, 'the run completed and its watch agrees'
```
- 0 of 58 archived ends are of this kind (a full count). The stall signal is MADE UP by me from the 2 functions that write it (`_check_stall_convergence` line 12576, `signal_complete`); I did not play a stall stop. A stall stop needs `stall_gamma_termination_enabled=True` (default False) and round 15 (`stall_earliest_round`); neither settings file sets them. The same word stands in burst mode's `BURST_STALL_CONVERGED`; the planner splits neither target.
- Simplest sufficient repair, NOT applied, not my file: `classify` reads `completion_signal.json`'s `status` through the pulse, or `read_outcome` asks `status == "CONVERGED"` first and falls back to the word only when no status is given.

**C8. A run cut off in its close: the end signal is already written.** NEITHER-PARK-IT; `cc2`'s finding 6 of the last round, now executed for all 4 ends.
- `closed` leg 0, `swept` legs 0 and 1: signal `CONVERGED`, watch `CLEAN`, no report, exit 137, row `HOLD: the run exited 137 ...`. `halted`, `rounds_cut`, `clocked_cut` leg 0: signal `INCOMPLETE` with the right reason, no report, HOLD. The row is right in every one. Only the watch's `OUTCOME CLEAN` line is said of a run that has no report.

**C9. The test's `_differs` cannot see another round of convergence.** NEITHER-PARK-IT (a weakness of the test, no fault of the runner).
- Its `_CLOCK` pattern ends in `_at$`, so `converged_at`, `carried_on_at` and `hil_paused_at` are skipped as clock readings. Executed: `_differs({"converged_at": 0}, {"converged_at": 5}) == []`, while `halted_at_round` 1 against 2 is seen. The last 2 are asserted elsewhere; `converged_at` of a carried-on run is asserted for `closed` only. `(?<!converged)_at$` would do. Not applied.

### What is SOUND, with what would have shown otherwise

`qc_uncut_against_cut_and_carried_on.py`, the test's own `_differs`, `merkle_chain` left out as the test leaves it out:

| pair | report | saved state | end signal |
|---|---|---|---|
| converged: never cut / cut where the close begins (`conv_uncut`, `closed`) | 0 | 0 | 0 |
| converged: cut where the close begins / cut again after the sweep (`closed`, `swept`; the test's pair) | 0 | 0 | 0 |
| converged: never cut / cut twice (`conv_uncut`, `swept`) | 0 | 0 | 0 |
| halted in round 1: never cut / cut in its close (`halted_uncut`, `halted`) | 0 | 0 | 0 |
| halted in its LAST round: never cut / cut in its close (`haltL_uncut`, `haltL`) | 0 | 0 | 0 |
| out of rounds: never cut / cut in its close (`whole`, `rounds_cut`) | 0 | 0 | 0 |
| 3 rounds / paused in round 1 and carried on (`whole`, `paused`) | 0 | 0 | 0 |
| 3 rounds / stopped 4 times (`whole`, `carried`; the test's pair) | 0 | 0 | 0 |
| 3 rounds / finished, then carried on by hand (`whole`, `whole_on`) | 5, all `immune_memory` (C5) | 0 | 0 |
| 3 rounds / clock stop after round 0, carried on (`whole`, `clocked_on`) | 5, all `immune_memory` | 0 | 0 |
| clock stop: never cut / cut in its close and carried on (`clocked`, `clocked_cut`) | 108 | 121 | 7: by design it plays on (C2) |

- The halt in the LAST round is the leg of `cc2`'s old falsifier that lost the halt altogether. The test in the file plants the alarm in round 1 only. Played here both ways: `halted True`, `halted_at_round 2`, 3 rounds, `carried_on_at [3]`, signal `INCOMPLETE / HALTED_IRREDUCIBLE_QUEUE_ALARM`, 0 differences.
- The saved state keeps the halt: `report_so_far` holds `halted`, `halted_at_round`, `convergence_reason`, and `converged` is False, at the cut and after.
- `registry_before_the_close` is in the state after every finished close and absent at every cut before the sweep's save. By reading: `_ckpt` is a new dict in every round (line 22766), so a leg that plays a round drops the kept registry and a later carry-on cannot start from a stale one. Played: `clocked_paused` (closed, carried on, paused in round 1, carried on) against `paused`: state 0, signal 0, report 5 (`immune_memory`).
- `hil_paused_at`: `NO PAUSE. ... NO TEST of them.` in the 14 final reports of runs that never paused; `PAUSED 1 time(s) for review, at round(s) [1] on ['PLANTED']` in `paused`, `carried`, `clocked_paused`.
- All 17 final reports are sealed and every chain verifies (a full count).

### The close with fixes folded back, as B20 has it and the rehearsal has not

`apply_fixes_back_enabled` is True by `RunnerConfig`'s default (line 1913) and neither settings file sets it, so B20 folds fixes back at its close. `PLAYS` sets it False. This was my own "what would refute me" of the last round.

`qc_the_close_with_fixes_folded_back.py`: `PLAYS` with `apply_fixes_back_enabled=True, test_cmd="python3 -c pass"`, the finding whose repair was scored set CLOSED at the moment the close asks (nothing in the played data is CLOSED there otherwise: my first attempt folded nothing), and the cut placed where the sweep begins, which is after the fold-back. Output:

```
ab_whole through   exit 0 (as expected) 37.7 s
ab_cutxx throughC  exit 137 (as expected) 38.8 s
ab_cutxx on        exit 0 (as expected) 18.9 s
played_report.json       0 difference(s)
runner_state.json        0 difference(s)
completion_signal.json   0 difference(s)
   apply-back PROMOTE C0002 (round 3): 1 block(s) applied + full suite green      (in all 3 closes)
   working copy run_home/CDSFL_review_targets/run/_types.py holds the fix: True   (in both runs)
NOT FALSIFIED: with fixes folded back, the run cut off in its close and carried on is the same run
```

- Why it holds, by reading: every leg seeds the working copy again from the unchanged target and starts with `applied: []` (line 13592), and the close is the only place that folds back.
- 2 earlier attempts said FALSIFIED and were mine, not the runner's: with fixes folded back the run folder's path stands in every prompt 3 times and the prompt's length is recorded, so 2 folders with names of different length gave 12 differences in `observed_fingerprints` and nothing else. With names of 1 length: 0. Both logs are kept (`/tmp/.../foldback_first_attempt.log`, `foldback_second_attempt.log`; the scratch folder is named in `$E/.forkB_scratch`).
- Recorded only, old: the report of such a run holds no key that says which fixes were folded back (no key with `apply` or `fold` in its name); only the log does.
- **Which reader of findings the legs ran with.** `bench/runner_core.py` was replaced in this copy at 20:59:58 by fork A's repair (sha256 `c23fa9920ad1dfea` as dispatched, `f10acd91ea44a41f` after). Every leg of Question C's table, of the spy and of Question B ran before that, on the file as dispatched. Of this section's last attempt the uncut run began at 20:59:22, with the dispatched reader, and both legs of the cut run began after 21:00:00, with fork A's: 0 differences all the same. The 2nd attempt (20:55:54 to 21:00, all 3 legs on the dispatched reader) gave report 0, signal 0, and in the state only the 12 that were the names' own.
- UNTESTED: a real `test_cmd` under the gate (it would be a pytest), a fix the gate refuses, a pause with fixes folded back.

## QUESTION B: the seal

### (a) Which value that a run can really hold still stops the seal? None that I could find. SOUND.

`qb_which_value_still_stops_the_seal.py`: 41 kinds of value, each in a record that goes through the real `_floats_to_strings`, is appended to a real `VerificationChain` as the runner appends the report, sealed, saved, loaded and verified. Beside it the function as it stood before (typed from the diff) and what `_write_report_json`'s own `json.dumps(..., default=str)` writes.

```
41 values tried. Still refused by the seal: 8
   a key that is a pair / a Path / an Enum; a Counter keyed by pairs   -> TypeError: keys must be str, int, float, bool or None
   an int of 5000 digits                                               -> ValueError: Exceeds the limit (4300 digits)
   a record that holds itself                                          -> ValueError: Circular reference detected
   3000 lists inside each other                                        -> RecursionError
   a value whose str() raises                                          -> RuntimeError
   for each of the 8, the report file: THE FILE CANNOT BE WRITTEN EITHER
Sealed, but as another text than the report file holds: none
```

- So every value that still stops the seal stops `_write_report_json` too (the same `json.dumps`, the same `default=str`), and the round's own save before that. None can reach the seal and be refused there alone.
- NaN, inf, -inf: sealed, as the texts `nan`, `inf`, `-inf`. Sets, bytes, Paths, datetimes, Decimals, dataclasses, Enums, numpy `float32`, `int64`, `bool_` and arrays: sealed, as the text the report file holds. A text of 10 MB and half a surrogate pair: sealed.
- **The old function refused far more than the pair**: also keys of 2 kinds in 1 dict (`TypeError: '<' not supported`, the `sort_keys` of the chain), and every set, Path, datetime and numpy scalar. Going through JSON first repairs all of these at once, and the sealed text equals the file's in all 33 values that are sealed.
- What a REAL record holds at the seal (`qb_what_a_real_record_holds_when_it_is_sealed.py`: the function wrapped, every record walked before it is converted; converged, halted, out of rounds, and the run stopped 4 times and carried on):
```
== whole:through      calls: 9 answers, 1 report, 3 rounds, all converted
       1 x a key of type int     first at <report>/immune_memory/pi_mem/1
       7 x a tuple               first at <round>/sk_pipeline/results/C0002/shipped_verdict_now_shadow
== carried:on         calls: 9 answers, 1 report, 3 rounds, all converted
       1 x a key of type int     first at <report>/immune_memory/pi_mem/1
       3 x a tuple               first at <round>/sk_pipeline/results/C0002/shipped_verdict_now_shadow
```
  Nothing else: no set, no other type, no dict with keys of 2 kinds, no 2 keys that become 1 text, no NaN. The carried-on run has fewer pairs because the rounds it took up from the saved state are lists already.
- **1 thing does not go through the function: the `metadata` of each sealed part** (`round`, `models`, `convergence_reason`, `converged_at`, `total_findings`, `registry_entries`, lines 23848 and 23871). Executed: `metadata={"converged_at": 2.0}` -> `REFUSED TypeError: Float values break cross-platform determinism`. In all 17 played chains these are `str`, `int`, `list` and `None` (173 + 39 + 39 + 117 + 17 + 17 + 17 + 17 values counted), and I found no path that makes one a float. NEITHER-PARK-IT; named so that the next float there is looked for here.
- 2 different records, 1 sealed text, both by construction and neither met in a real record: keys `1` and `"1"` in 1 dict (the report file itself would then hold the key twice), and floats that differ after the 6th digit (the original rule).

### (b) Is what is sealed still what is written, and would the check notice? Yes for what the seal saw; 9 keys it never saw; the check does not notice. NEITHER-PARK-IT, as it always was.

`qb_what_the_seal_covers.py` over all 17 final runs:

- **0 keys differ** between the report on disk and the sealed `experiment_report` record, in 17 of 17 (a full count). The root the report names is the chain's root, and its count of parts is the chain's, in 17 of 17. The report on disk, less the keys added later, hashes to the chain's `payload_hash` in 17 of 17: so a reader CAN hold a report against its seal.
- **9 keys of the report on disk were never seen by the seal**, the same 9 in every run: `claim_ledger`, `finding_catalogue`, `hil_paused_at`, `ladder_empty_deferred_findings`, `merkle_chain`, `non_cure_ledger`, `stop_reason`, `stop_reason_recorded`, `survived_falsification`. They are added to `result` after line 23890.
  - `hil_paused_at` is new today, and it is the field `_what_counts_as_success` names ("If nothing paused, the report says so in hil_paused_at"). The pause records it is read from, `<name>_hil_r*.json`, are not sealed either: the seal takes `r*_*.json`.
  - `stop_reason` is where an out-of-rounds end keeps its only reason. For a clock stop and a halt the same words are sealed as `convergence_reason`.
  - In a run started by the launcher 6 or 7 more keys come after the runner has returned. 2 archived sealed runs on a text, read the same way: `free_run1_directive_whole_20261015T061123Z...` 33 parts, 14 keys never sealed; `leg3_final_shakedown_20261015T220118Z` 41 parts, 15 keys; among them `_simulated`, `_declared_config`, `key_access_advisory`. 0 keys differ in both. So this is how a sealed run has always been, and the repair changed nothing in it.
- **The check does not notice a changed report.** 3 deliberate changes, each on a copy:
```
   untouched copy: the test's check: True | the reader's check: True
   1. report on disk: total_findings 2 -> 102, converged flipped.
      the test's check (root named + verify_chain) notices: False
   2. the reader's check (hash the report again) notices:    True
   2b. only `hil_paused_at` (added after the seal) rewritten to say PAUSED: the test's check notices: False; the reader's check notices: False
   3. the chain's own sealed copy changed: the test's check notices: True
   FALSIFIED: a report changed on disk passes the only check the test makes
```
  `verify_chain()` holds `experiment_chain.json` against itself. It is the only check `test_a_run_that_ends_is_sealed` makes, and By `grep -rn experiment_chain scripts bench hooks` I found no shipped program that holds a report against its chain: the runners that write it, `bench/seal_experiment_logs.py`, 2 falsifier scripts, and `bench/evidence.py`, whose `verify` checks "the underlying chain integrity". Nothing signs the chain either (`attribution: claimed_only`), so the seal shows that a file is whole, not who wrote it.
- For B20 this stops nothing and spoils nothing: no step of B20 reads the seal. But "its report ... is sealed" in `_what_counts_as_success` is true of 65 of the report's 74 keys in a played run, and not of the 1 key that sentence goes on to name.
- Simplest sufficient repair if he wants the sentence true as written, NOT applied (it changes what every later seal holds): move the `hil_paused_at` block (lines 24042 to 24065) above the seal (line 23828). It reads the run folder and `carried_on_at` only, so nothing it needs is made later.

### (c) A run that was carried on, or closed twice. SOUND.

| run | parts | rounds | answers | epochs | verifies | root in report = root in chain |
|---|---|---|---|---|---|---|
| `conv_uncut`, `closed`, `swept` (closed twice), `clocked`, `agreed` | 5 | 1 | 3 | 1 | yes | yes |
| `halted_uncut`, `halted` | 9 | 2 | 6 | 1 | yes | yes |
| `whole`, `rounds_cut`, `whole_on`, `haltL_uncut`, `haltL`, `paused`, `carried`, `clocked_cut`, `clocked_on`, `clocked_paused` | 13 | 3 | 9 | 1 | yes | yes |

- Every close makes a NEW chain and replaces `experiment_chain.json` in 1 move (`save_json`: a temporary file, then `os.replace`). Never 2 epochs, never a part twice: a run cut off and carried on has the parts of the run never cut.
- A run closed twice keeps the 2nd seal only. For `clocked_on` the 1st leg's sealed record (5 parts, 1 round, `WALL_CLOCK_CAP`) is gone once the 2nd close has run; nothing else names its root, so nothing is left pointing at a seal that is no longer there.
- "All 33 parts verified": parts = rounds x (seats + 2) + 1. Mine: 2 seats, 4R + 1 = 5, 9, 13. 6 seats: 8R + 1, which is 33 at 4 rounds. The figure fits a 6-seat run of 4 rounds; the archived `free_run1` also has 33.

## Repairs

None. Nothing I found in my 2 files (`bench/reference_runner_v3.py`, `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`) stops B20, makes it unsafe, makes its result unreadable or reddens a board. Both files are byte for byte as dispatched (`f5d9490d4a0b1e63`, `abfe8578f54145a6`). No break rows are proposed, since nothing was repaired.

What reaches the parent's and Question E's ground, in order of weight:
1. **C1**: every end but a convergence is logged HOLD "so the two disagree"; out of rounds with `UNRECORDED_STOP ... names no reason`; the settings files say HOLD for the alarm only. 9 of my 17 final ends.
2. **C7**: a stall stop would be logged DONE "its watch agrees" against its own `INCOMPLETE`. Unreachable with either settings file.
3. **B(b)**: `hil_paused_at` and `stop_reason` are outside the seal, and no check holds a report against its seal.
4. **C2**: after a clock stop the sandbox is removed at exit 0; whether B20 can then be carried on as `_time_limit` says is UNTESTED.

## Tags, 1 line each

| finding | tag | severity (CDSFL triage) |
|---|---|---|
| C1 out of rounds is logged HOLD, "the two disagree", `UNRECORDED_STOP`; settings say HOLD for the alarm only | UNINTERPRETABLE | NON_CRITICAL if the settings sentence is corrected, else CRITICAL for the reading of B20's row |
| C2 a carried-on clock stop leaves no word of the clock in the final report | NEITHER-PARK-IT | NON_CRITICAL |
| C3 a pause after a finished leg: report, signal and watch still tell the earlier end | NEITHER-PARK-IT | NON_CRITICAL |
| C4 at a pause the watch says "recorded no verdict at all", now copied into the RESUME row | NEITHER-PARK-IT | NON_CRITICAL |
| C5 `immune_memory.recorded: false` with an error after a 2nd complete close | NEITHER-PARK-IT | NON_CRITICAL |
| C6 no report holds `converged`; the advisory reads it | NEITHER-PARK-IT | NON_CRITICAL |
| C7 a stall stop: signal INCOMPLETE, watch CLEAN, row DONE "its watch agrees" | NEITHER-PARK-IT | NON_CRITICAL (off by default) |
| C8 the end signal is written before the close (`cc2` 6, executed) | NEITHER-PARK-IT | NON_CRITICAL |
| C9 the test's `_differs` skips `converged_at` | NEITHER-PARK-IT | NON_CRITICAL |
| B-a a float in a part's `metadata` would still refuse the seal; none found | NEITHER-PARK-IT | NON_CRITICAL |
| B-b 9 keys of the report are outside the seal; `verify_chain()` does not notice a changed report | NEITHER-PARK-IT | NON_CRITICAL |

## UNTESTED / not reached

- Everything under pytest: I called no test function; the fixture `played` was not run as a fixture. My legs follow its order for `carried`, `closed`, `swept`, `halted`, `clocked`; `edited`, `unread` and `last` were not played.
- A stall stop was not played: its signal is made up from the 2 functions that write it (C7).
- A pause and a convergence in 1 round: by reading the pause is asked first (line 22893, before the convergence block at 22940) and the round is not asked again after a carry-on; not played.
- The launcher, the supervisor, the sandbox script: read, not run. Whether a clock-stopped B20 can be carried on (C2). The watch's own loop (`main`) was not run: I called `read_outcome` and `write_pulse` as its lines 934 to 939 do, with `ended=True`.
- A real `test_cmd` in the fold-back gate; a refused fold-back; burst mode; 6 seats.
- B: a run whose report holds half a surrogate pair end to end (the function and the chain seal it; `_write_report_json` then writes U+FFFD and adds `_text_sanitised`, so the file would differ from the seal in those texts: by reading only).
- Timing: a leg took 2 to 44 s here with 2 at a time; the whole of `qc_play_every_end.py` about 4 minutes.
