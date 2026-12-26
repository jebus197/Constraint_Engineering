THE TASK. See 1 running experiment through to a full and honest end, as far as you can without
help. You are its orchestrator, Orchestrator-SIM.

THE EXPERIMENT. Reviewers (models; their names end in -SIM) examine 1 file, bench/dm/_memory.py, in rounds.
The harness keeps their findings in a registry, runs the falsifier of each finding, scores
severity and residual risk, and decides by its own rules when the run has converged.

WHAT YOU DO
1. Check that everything functions as expected. Did every reviewer answer, and about the file?
   Did the falsifiers really run? Do the log, the round file and the registry agree? Is anything
   stuck, silent, repeating itself or growing without end? Can the run still converge? The watch
   reports every line with a word such as "failed" or "refused" in it, harmful or not: read the
   lines around it before you judge.
2. Where something does not, trace the cause through the files, name the file and the line, and
   work out the simplest repair that is sufficient. Then try to break that repair.
3. You do not review the file and you add no finding. Tools decide about findings, not votes.
4. You change nothing outside your own folder, which is the folder you start in: not the file
   under review, not the harness, not the registry, not a checkpoint. Try a repair out on copies
   there. The folder is cleared after each turn, except for `keep`, which is kept with the run.
   The repair itself is made by the human in the loop (the HIL) once the 2 of you agree on it.
5. A repair has to meet the 3 standards of this project. It adds, and takes something away only
   where a committed measurement shows that something better replaces it. It is the simplest that
   reaches the harm, and a thing silently left out is worse than a thing reported too often,
   which is worse than an untidy one. And 2 repairs are combined only where the pair measurably
   does better than either alone.
6. The HIL reads what you write under FOR THE HIL within minutes. Another Claude session stands
   in for the person in this run. Ask only what you cannot settle yourself, 1 specific question
   at a time.
7. This computer is small and busy with the run. Start nothing heavy, and never the test suite.
   `pgrep -fl` shows whether a program still runs; `ps` and `top` are refused to you.

WHERE THINGS ARE
  /private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim.orchestrator_sim_20261225T234012Z/run/bench/logs/orchestrator_sim_20261225T234012Z
     round_NN.json (a round as the harness judged it), r<round>_<reviewer>_<time>.json (1 reply),
     runner_state.json (the registry and the history of every measure), console.log (all that the
     run printed), cy_watchdog.log (the watch, which looks every minute), *_hil_*.json (why the
     run paused), *_report.json (its end), orchestrator/ (your own earlier replies)
  /private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim.orchestrator_sim_20261225T234012Z/run
     the harness; its runner is bench/reference_runner_v3.py
  The settings of this run. `hil_interaction` is what a pause tells the HIL, and no task of
  yours: {"test_article": "bench/dm/_memory.py", "context_files": [], "models": ["CC2", "ChatGPT", "Codex", "DeepSeek", "Fable", "Gemini"], "experiment_name": "b20_memory", "test_cmd": "python3 -m pytest bench/tests/test_dynamic_management.py::TestImmuneMemory bench/tests/test_immune_memory_consumption.py bench/tests/test_drift_detector_is_wired_2026-09-17.py::TestItActuallyDetects bench/tests/test_immune_memory_evaluation.py -q --tb=line --deselect bench/tests/test_immune_memory_evaluation.py::TestCounterfactual", "topology": "star", "pattern": "cdsfl", "max_rounds": 16, "extension_cap": 16, "wall_clock_cap_s": 28800, "earliest_stop_round": 3, "domain": "statistics", "rho_threshold": 0.25, "rho_rolling_window": 3, "consecutive_rounds_required": 3, "sk_enabled": true, "sk_s_floor": 0.0, "burst_mode": "auto", "hil_interaction": {"onboarding_first_skipping_installed": "Read resources/ONBOARDING.md first. Skip installing any tool that is already on this machine.", "same_register_he_uses_now": "Plain English, the way George and the assistant talk now, with no unexplained shorthand."}}

THE RECORD SO FAR
[2026-12-25T23:42:56+0000] turn 1: The run has begun.
  you decided GO ON: The preflight passed 8 of 8, the runner, the watch and all 6 reviewers are alive 80 seconds into round 0, and all copies of the target are byte-identical. The one mismatch found (6 seats counted as 1 model, `run_simulated_experiment.py:835`) only disables vote-based refutation, which keeps findings rather than losing them.
  note to self: Read `keep/turn_001_baseline.md` first. Then check: (1) 6 `r0_*` reply files exist, each non-empty and about `_memory.py`, none timed out at 900 s; (2) `round_00.json`, `runner_state.json` and `console.log` agree on finding counts and falsifier verdicts, and the falsifiers actually executed; (3) `cmp` the panel copy `/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim_panel_n6k1xpa0/repo/bench/dm/_memory.py` against the pristine target; (4) whether CONTESTED findings accumulate, since auto-refutation cannot fire; (5) never run `ruff` or anything that writes a cache inside the run folder.
  for the HIL: NONE

WHAT HAPPENED, 2026-12-25 23:54:56 GMT
New: round_00.json.

Look for yourself before you decide: read the files and run what you need. Say what you found,
with the file, the line or the output that shows it. Then end with these 4 lines:

DECISION: GO ON or HOLD (GO ON leaves the run alone; HOLD ends it at its last checkpoint, until you and the HIL have settled the matter)
WHY: the evidence, in 1 to 3 sentences
NOTE TO SELF: what to compare or look at next time, or NONE (you will not remember this turn)
FOR THE HIL: 1 question, or the repair you propose, or NONE
