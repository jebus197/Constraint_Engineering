**Closing report, turn 8 — the run ended by itself at 01:16:43 with exit code 0.**

I accept the end: the run is complete and its verdict is sound. Its end report overstates in three places and its integrity check watched the wrong file; all four are corrected below.

## What I checked this turn

- **The run is over and nothing restarted it.** The runner (pid 59404) is gone, `cy_pulse.json` says `ended: true, verdict: CLEAN`, and there is no `*_hil_*.json`. One watch (pid 59374) and a `tail` are still alive; they follow `--pid 59342` and a log in another folder, so they are not this experiment's. I did not establish what 59342 is.
- **Every reviewer answered, about the file.** There are 36 replies, 6 in each of 6 rounds, each 4,248 to 29,566 characters, and all discuss the target.
- **Report and registry agree.** The registry in `b20_memory_report.json` equals the one in `runner_state.json`: 52 entries, all CLOSED.
- **The convergence holds on either count.** `gate_history` is false, false, false, true, true, true, and the gate fails only above 2 new findings (`reference_runner_v3.py:10078`). The harness counts 0, 0, 1 for rounds 3 to 5; the tool count from my turn-6 probe (not re-run this turn) is 1, 0, 1.
- **The reviewed target did not change.** `run/bench/dm/_memory.py` is still sha `b468f3e0…`, matching the report's `target_hashes` for rounds 0 to 5.
- **The 3 watch lines are harmless.** They quote the console's key-access advisory, which in turn quotes my own files: all 26 of its lines point into `orchestrator/`, none into a reply, round file or registry. I opened no key, but I cannot clear myself, so that advisory is yours to adjudicate.
- **"7 changed file(s)" in the worktree harvest is the runner's own bookkeeping.** It is 6 `bench/fingerprints/*.json` plus `bench/state/immune_memory.json`; no source file is among them. This run's immune memory stays in the sandbox, because `run_simulated_experiment_sandboxed.sh:262-284` copies only `bench/logs/*` home.

## Where the end report says more than the tools show

I re-ran `keep/turn_007_end_audit.py` this turn (7 seconds) and got the same result as last turn.

1. **"52 findings, 52 demonstrated."** All 52 falsifiers do fire on the reviewed target. But 50 are round entries carrying 19 distinct defects, and 2 (`C0048`, `C0049`) are convergence declarations. The closing sweep confirmed those 2 on one seat's falsifier, which demands the opposite of what CLOSED `C0012` and `C0017` demonstrate.
2. **"52 CLOSED."** The vocabulary file defines CLOSED as "a proposed fix was applied to a scratch copy and the falsifier stopped firing". On the folded copy, 39 of the 50 round entries are silent, 6 still fire (`C0008`, `C0011`, `C0016`, `C0029`, `C0037`, `C0051`) and 5 give no verdict.
3. **The fold is not in the report.** 23 fixes were folded, 21 refused and 8 never offered; the log names only 2 of the 21 refusals.

## New this turn: the integrity check watches a file the falsifiers do not open

- **Cause.** `reference_runner_v3.py:21494` hashes `REPO_ROOT / cfg.test_article`. The falsifiers are pointed at the staged copy (`:19897-19902`), which is the report's `target_file` (`:20653`). 44 of the 52 registry falsifiers name that staged folder literally.
- **In the rounds, no harm.** My own comparison of all three copies each turn through round 5 found them identical; the harness could not have said so itself.
- **At the close, the staged file is overwritten.** The fold writes the staged file (`:14150`) and the archive mirror (`:14153-14157`), whose stated purpose (`:13548-13552`) is "evidence of what the models actually reviewed". `target_file` now holds sha `627990be…` while `target_integrity_events` is `[]`.
- **The run folder keeps no copy of the reviewed text.** It has the hash, byte count and line count (`pre_run_target`), but no file or JSON value holds the text. It should be recoverable from commit `f56f3c40` in `legs.jsonl`; I did not open the repository to confirm.

**Repair tried** (`keep/turn_008_staged_hash_trial.py`, using the real `target_hash_event`): after the existing record, in its own `try`, hash the staged copy into its own report keys, and record the hash once more after the fold.

| Case | Today | With the repair |
|---|---|---|
| This run | 6 repo hashes, 0 events | adds 6 equal staged hashes and the folded hash; nothing else moves |
| Staged copy edited before round 2, restored before round 3 | 0 of 2 changes seen | 2 of 2 seen |
| Fold switched off (one path) | 1 event | 1 event, not 2 |
| Staged copy deleted before round 4 | no trace | reports "unreadable"; repo record intact |

**Where it breaks.** Placed before the existing record inside the existing `try`, a missing staged file loses that record for 2 of 6 rounds. An edit put back within one round is seen by neither version.

DECISION: GO ON
WHY: The run completed, all 36 replies are about the file, and the three gate passes hold on either count (harness 0, 0, 1; tools 1, 0, 1; limit 2), with the reviewed target unchanged through round 5. The report's three overstatements and the wrong-file integrity check do not touch the verdict, and this closing report corrects them.
NOTE TO SELF: NONE
FOR THE HIL: Repair proposed for the per-round integrity check in `bench/reference_runner_v3.py`, to be made after this run. After the line that records `target_hashes` (`:21717`), in its own `try`, also hash the staged working copy into separate report keys with the same loud warning on change, and record that hash once more after the closing fold (`:23201`). On this run it adds 6 equal hashes and the folded hash and moves nothing else; on an edit-then-restore of the staged copy it sees 2 of 2 changes where today sees 0 of 2. It breaks if placed before the existing record (a missing staged file then loses that record), and it misses an edit put back within one round. Not tried: whether a test pins the report's keys. It does not put the reviewed text back in the run folder, where the fold overwrites both copies. Separately: the declaration guard (turn 6) and the fold record (turn 7) have no record id yet, and the key-access advisory names only my own files, so it is yours to adjudicate.