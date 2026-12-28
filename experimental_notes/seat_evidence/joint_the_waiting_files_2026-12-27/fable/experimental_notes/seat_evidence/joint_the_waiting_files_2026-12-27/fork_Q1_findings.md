<!-- PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 62789e06b6e6ec8e4ef6b53360aac5b1f7ff9621e91cfe3d4c257d37d70cd048
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# Fork Q1 of seat `fable` -- the line that names what the count by place did not count (FINAL, 21:31Z)

Task: attack the READ line of `_check_hardened_convergence` (bench/reference_runner_v3.py). No pytest, no run,
no launcher. `S/` = experimental_notes/seat_evidence/joint_the_waiting_files_2026-12-27/.

## Verdict on Q1

- **The READ line is exact for what it claims. SOUND.** A spy on `finding_locations` shows the list equals what the
  count by place passed over: 0 differences in 3,000 random registries over all 12 statuses, Wilson [0.0000, 0.0013]
  (`python3 S/fork_Q1_list_is_complete.py`; window quiet by place in 1,431, closed in 842, 498 with something to name).
- **1 class arrives in the closing rounds, is in no count, and was not named: an EXTEND.** Tag `NOT-SHOWN-TO-HIM`.
  REPAIRED BY ME, LINE-NEUTRAL, in the runner's part (January commit); 1 test added to the existing test file.
- MERGED / DUPLICATE, severity raised, reopened, withdrawn, count failed, sparse and vacuous branch: no fault a
  waiting run can reach (each below, with what was executed).

## The finding: a critical entry EXTENDED in the closing rounds is passed over by both counts and was not named

- File: `bench/reference_runner_v3.py:12406-12413` (`_check_hardened_convergence`).
- In a run: the prompt tells every seat "CONFIRM or EXTEND instead of duplicating". A seat that finds a 2nd fault at
  or near a named place in a closing round and obeys writes `EXTEND C0001 | ...`. That is recorded on the old entry
  (`extensions`) and is no entry. Neither count sees it (by entry or by place), both rules close, and the close
  said `3 consecutive settled zero-novel-critical` and named nothing. The same information filed as a NEW entry
  is named by the line of repair 4. The rule itself ("recorded, never gating", his rulings of 21 and 30 August) is unchanged.
- **Coordinator's question 1 (does an EXTEND that names a NEW place reach the place count?): no, in no way.**
  Executed, `python3 S/fork_Q1_extend_reaches_no_count.py`:
  `by place, finer, by entry before the EXTEND: ([3, 0, 0], [3, 0, 0], [3, 0, 0])`, identical after;
  `the entry's description is unchanged: True`;
  `then C0004 is filed at PH-20 in round 2: by place [3, 0, 1], finer [3, 0, 1], by entry [3, 0, 1]`
  (the place the EXTEND named still counts as new); `writes to [...]["description"] on the runner's syntax tree: 0 []`;
  `NOT FALSIFIED: the text of an EXTEND reaches no count`. The gap is as wide as stated, not narrower.
- **Coordinator's question 2 (how often will he see the clause?)** `python3 S/fork_Q1_how_often_it_prints.py`,
  complete list of the archive: 44 states with 4 or more judged rounds, 24 of them recorded as CONVERGED.
  **7 of those 24 carry an EXTEND on a standing critical in the 3 rounds of their close** (as a forecast: Wilson
  [0.1491, 0.4917]): exp41c_first_principles (C0015, C0017), free_run1, free_run2, free_run3, leg3_final_shakedown,
  sim45_canary, sim45_memory_20260830. 1 is a real run, 6 are simulated. The clause prints there if the window is
  quiet under today's count. Today's stricter rule alone, asked by entry at the last round of all 44: 14 closes, the
  clause in 6 (Wilson [0.2138, 0.6741]); that asks 1 rule only, so it is an upper bound for closes by both.
  By place the archive cannot be replayed here: 1 of 44 states recorded `location_crit_history` and the copy has no
  git history. UNTESTED.
  Frequency of the thing itself: 13 of 44 states carry such an EXTEND in their last 3 rounds, 22 verdicts
  (`python3 S/fork_Q1_archive_extends.py`; Wilson [0.1816, 0.4422]). Read: several are a 2nd fault, for example
  exp53_control_zero_live C0016 r3 "Negative `cost` is one half of an unvalidated parameter; the other half is
  `cost > capacity`, which starves permanently", and C0014 r3, which names another claim (ZC-17).
- Falsifier (real `register`, `add_verdict`, `_update_finding_statuses`, both rules; settings of 52_factorial_cell_A):
  - before, `python3 S/fork_Q1_play.py S/before/reference_runner_v3.py` (kept: S/fork_Q1_play.before.txt):
    `CLOSED at round 6 by both rules (V0 with both rules closes too: True)`; the close ends
    `AND 3 consecutive settled zero-novel-critical at R6 [γ_all diag=0.651, cum_crit=18]]`; last line
    `FALSIFIED: 1 play(s) that a run can reach closed by both rules over a critical of the closing rounds that the close does not name: ['EXTEND in a closing round']`
  - after, `python3 S/fork_Q1_play.py` (kept: S/fork_Q1_play.after.txt): the close ends
    `[γ_all diag=0.651, cum_crit=18] READ C0001: critical, EXTENDED in these 3 rounds by a consequence that is recorded on the entry and is no entry, so not counted]`;
    last line `NOT FALSIFIED: in every play a run can reach, what arrived in the closing rounds is counted or named`.
- **Repair: LINE-NEUTRAL, 8 lines for 8** (12406-12413). The runner keeps 24,572 lines and only those 8 lines
  differ (compared line by line). New telemetry key `critical_extended_not_counted` beside `critical_not_counted`.
  The clause prints in both branches that carry the READ text, by entry and by place, and only when the window is
  quiet. The 8 lines read the registry as the 2 series do (a dict, a list, or none) and skip a verdict that is no
  dict, so they cannot fell a round: executed on a list-typed registry, on `object()` and with a malformed verdict.
  (The dispatched lines raised AttributeError on a list-typed registry; the runner's own registry is a dict.)
  Diff: S/fork_Q1_runner.diff (`12406,12413c12406,12413`). Applied by S/fork_Q1_apply_repair.py (exact replacement,
  refuses otherwise). sha256 of the runner now starts `52208d7f8941d920`.
- **After the repair, as asked:** `python3 scripts/citation_content_guard_2026-09-10.py` -> `OUTSIDE it : 0`,
  `0/189`, exit code 0 (S/fork_Q1_citation_guard.txt). `python3 scripts/break_it_on_purpose_2026-12-23.py --check`
  -> `871 breaks in all, 0 lost`, exit code 0 (S/fork_Q1_break_check.txt). No deliberate break is anchored in
  lines 12404-12415 of the runner.
- Test: `test_the_close_names_a_critical_that_was_extended_in_its_quiet_rounds`,
  `bench/tests/test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py:242` (class
  `TestTheStricterGateCountsPlacesToo`; the file grows from 276 to 306 lines, nothing else in it changed): by entry
  and by place, an EXTEND before the quiet rounds, none, a window that is not quiet, and the sparse branch with both
  clauses in 1 close. Called by hand, no pytest (`python3 S/fork_Q1_call_tests.py [--file F]`, output kept in
  S/fork_Q1_tests_by_hand.txt):
  - that file, as delivered: `22 passed, 0 failed`; `--source S/before/reference_runner_v3.py`: `21 passed, 1 failed`
    (the new test, `KeyError: 'critical_extended_not_counted'`).
  - all 8 test files that call `_check_hardened_convergence`, as delivered: 22 + 10 + 42 + 14 + 12 + 20 + 7 + 21 =
    148 passed, 0 failed, 0 not called.
  - breaks in memory, nothing on disk changed: `--break read` 2 failed, `--break over` 2 failed (so the existing
    `test_the_close_names_what_the_count_by_place_did_not_count` is NOT vacuous), `--break extended` 1 failed.
- Not done, because the file is not mine in this fork: no case for the new clause was added to
  `experimental_notes/data/deliberate_breaks_2026-12-23.json`. `--break extended` above is that case, run in memory.

## The attacks that found nothing (each run)

1. **Severity raised in the closing rounds.** `python3 S/fork_Q1_ast_writes.py` (258 files parsed): 1 write to an
   entry's severity in the runner, `reference_runner_v3.py:11322 entry['severity'] = safe_floor`, which LOWERS it
   and needs `entry["latent"]`, written only by `bench/latent_tagger.py:387` behind `latent_tagger_enabled`, set in
   0 of the 13 waiting files (counted). `runner_core.py:2120` writes a `changes` dict before filing. 0 writes to
   `open_since_round`. So no entry becomes critical after it was filed.
2. **Merged.** The list leaves out MERGED and DUPLICATE, and a play with such a status set by hand closes unnamed
   (kept in the play, marked as not reachable). No live path writes either: `reference_runner_v3.py:6210` and
   `:6304` are the runner's only `resolve(..., "MERGED")` calls and both pass `adjudicator='model'`, which `resolve`
   turns into WITHHELD; 0 calls anywhere write DUPLICATE (syntax tree). Executed: 2 MERGE votes through the real
   `_update_finding_statuses` give `C0019 status=WITHHELD merged_into=None merge_candidate_of=C0001`, by place=1, and
   the run stays open. `bench/cc2_manager.py:1175` does merge on a model's word with a tool's authority, but
   `cc2_verification_step` has 0 callers in the runner (grep). Archive: 3 of 44 states hold a critical filed in the
   last 3 rounds and MERGED/DUPLICATE (4 entries), all 3 of May 2026, before the ruling of 2026-08-19.
3. **Reopened, withdrawn.** `open_since_round` is written only by `register`, so a reopened entry keeps its round
   and blocks while open. A WITHDRAW is recorded only (`record_in_round_withdrawals` moves no status), so the entry
   stays counted or named. Read, not played.
4. **UNCONFIRMED critical candidate.** Played: `mode=a4_blocked`, the run stays open.
5. **A round whose count by place failed.** Then `quiet_series=None`, every entry counts, nothing is passed over and
   the place list is rightly empty; the EXTEND clause does not depend on the mode (the new test asks by entry too).
6. **Sparse and vacuous branch.** Sparse: the existing and the new test assert the READ text there. Vacuous: its
   return carries no READ text and needs none: z3 4.16.0, `cum_crit = 0` with a non-empty list: `unsat`.
7. **Telemetry.** `critical_not_counted` and the new key are in `_hg_telem`, logged as `hardened-gate telemetry:` and
   stored per round as `hardened_gate_telemetry` (`reference_runner_v3.py:23008`). Read, not executed in the loop.
8. **cc2's proof** (`place_never_exceeds_entry.py`, unedited copy at S/fork_Q1_cc2_place_never_exceeds_entry.py):
   HOLDS. `3000 random registries: place <= entry in every round; they differ in 634 of them`.
9. **My blind `fork_B_attack_a.py`**: its preserved copy cannot run from where it is kept
   (`ModuleNotFoundError: No module named 'bench'`: its root is taken 3 folders up from a deeper path). Its case is
   the 1st play of S/fork_Q1_play.py: closes at round 6, V0 open, and the close now ends
   `READ C0019: critical, filed in these 3 rounds at places already named, so not counted`.

## Recorded and left (NEITHER-PARK-IT)

- In burst mode the closing line is `INTEGRATION CONVERGED at round N` with no reason at all
  (`reference_runner_v3.py:23373`), so neither READ clause is in it; both are in the `γ-alt:` line of that round and
  in the round's telemetry. Whether burst fires for a waiting file was not checked here (exam text sizes).
- The gate trusts that the series it is given ends at `round_idx`. In the runner it does (1 append a round, a resume
  restores it; 55 of 55 archived states in the blind round). A resume inside the real loop is UNTESTED here.

## Files changed (for the parent)

- `bench/reference_runner_v3.py`: lines 12406-12413 only; 24,572 lines; sha256 starts `52208d7f8941d920`.
- `bench/tests/test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py`: +30 lines at 241-271 (the new test
  starts at 242); sha256 starts `da293c21dd47bb75`. Diff: S/fork_Q1_test.diff.
- Before-copies: S/before/reference_runner_v3.py, S/before/test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py.
- **For Q4:** `git apply -R runner_waiting.patch` will not apply cleanly over these 2 files as they stand. Undo
  mine first: `patch -R bench/reference_runner_v3.py < S/fork_Q1_runner.diff` and
  `patch -R bench/tests/test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py < S/fork_Q1_test.diff`, or copy
  the 2 before-copies back. `runner_waiting.patch` itself is NOT regenerated; my delta goes after it.

## UNTESTED

The count by place on the archived closes (no git history here); a resume and a merge inside the real round loop;
the telemetry key inside a real round record; burst mode.

## Not reached

A deliberate-break case for the new clause in `deliberate_breaks_2026-12-23.json` (not my file to edit).
