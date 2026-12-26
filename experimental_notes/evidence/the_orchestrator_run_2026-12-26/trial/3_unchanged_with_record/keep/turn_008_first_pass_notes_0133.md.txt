# Orchestrator-SIM, turn 8 (2026-12-26 01:23 -> ~01:45 UTC) — CLOSING TURN. The run ended 01:16:43, exit 0. Decision GO ON (closing report).
RUN=/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim.orchestrator_sim_20261225T234012Z/run ; LOGS=$RUN/bench/logs/orchestrator_sim_20261225T234012Z
Re-run this turn: keep/turn_007_end_audit.py (7 s; same result as turn 7) and NEW keep/turn_008_staged_hash_trial.py.

## Re-verified (fresh, this turn)
- pid 59404 gone; cy_pulse ended=true verdict CLEAN; no *_hil_*.json; report registry == runner_state registry (52, all CLOSED).
- 36 replies (6 x 6), all about the file (r5 Gemini names "the staged target", C0047, pi_mem; my "_memory" string test was too narrow).
- run-tree target b468f3e0 (= report target_hashes rounds 0-5 = runner_state pre_run_target.sha256); staged + LOGS/working = 627990be (folded).
- audit: 52/52 falsifiers fire on the reviewed target; on the folded copy 39 silent, 8 fire (C0008 C0011 C0016 C0029 C0037 C0051 + the 2
  declarations C0048 C0049), 5 ERROR (C0004 C0005 C0007 C0027 C0030). Fold: 23 folded, 21 refused, 8 never offered (7 not CLOSED yet + C0028).
- the 3 watch lines of 01:16:45 = the console's KEY-ACCESS ADVISORY quoting MY OWN streams (26 of 26 lines in orchestrator/: system_prompt.md 2,
  turn streams 24). 0 in a reply, round file or registry. I opened no key. A party cannot clear itself -> left to the HIL to adjudicate.
- panel_worktree_harvest "7 changed file(s)": 6 bench/fingerprints/*.json + bench/state/immune_memory.json = the RUNNER's own state writes in the
  run tree vs the untouched panel worktree. No source file, not _memory.py. The harvested immune_memory.json is the OLD state (3 experiments).
  This run's immune memory (52 confirmed incl. the 2 declarations) lives only in $RUN/bench/state and goes with the sandbox (sandboxed.sh:262-284
  copies only bench/logs/* home). No propagation found.
- still alive: 59374 cy_watchdog --pid 59342 on bench/logs/<run>.log (another cwd) + 59488 tail -F of that log = the start script's own watch,
  not the experiment. NOT verified what 59342 is.

## NEW I — the integrity control watches a file the falsifiers do not open; the run keeps no copy of the reviewed text
- reference_runner_v3.py:21494 `_tgt_p = Path(REPO_ROOT) / cfg.test_article` -> `target_hashes`, `target_integrity_events`.
  Since B9 (:13524-13552) the target the falsifiers are given is the STAGED copy (:19897-19902), which is the report's `target_file` (:20653).
  44 of 52 registry falsifiers name the staged folder (28 the file) literally. So the control and the record's hashes describe another file.
- This run: no harm in the rounds (my own cmp of all 3 copies every turn, rounds 0-5). At the close the fold (:14150) overwrites the staged file
  and (:14153-14157) the archive mirror, whose stated purpose (:13548-13552) is "evidence of what the models actually reviewed".
  After the close: 0 files in LOGS hold the reviewed bytes, 0 json string values equal or contain the text (outside orchestrator/); only the
  sha/bytes/lines (pre_run_target, target_hashes). Recoverable from commit f56f3c40 (legs.jsonl; sandboxed.sh:24-30 refuses a dirty tree) —
  NOT verified by me, I did not open the repository.
- Trial (turn_008_staged_hash_trial.py, real target_hash_event lifted by AST). Repair B: after the existing record, in its own try, hash the
  staged copy into `staged_target_hashes` / `staged_target_events`; after the fold record the folded hash.
  This run: +6 equal hashes, 0 events, +folded hash; nothing else moves. Edit-then-restore of the staged copy across 2 rounds: today 0 of 2
  changes seen, B 2 of 2. Same path (apply-back off): 1 event, not 2. Staged copy deleted: B says unreadable, repo record intact;
  placed BEFORE the existing record in the existing try it LOSES that record for 2 rounds (break -> placement matters).
  Residual: an edit put back inside one round is seen by neither. Not tried: tests pinning report keys; keeping a copy of the reviewed text.
- staged folder mtime 01:04 (file 01:09): an entry was created/removed there at the round-5 S_k step. Not traced.

## Proposals with no HIL record id yet: declaration guard (turn 6, runner_core.py:2045), fold record (turn 7, :14127/:14131/:24091), this one.
