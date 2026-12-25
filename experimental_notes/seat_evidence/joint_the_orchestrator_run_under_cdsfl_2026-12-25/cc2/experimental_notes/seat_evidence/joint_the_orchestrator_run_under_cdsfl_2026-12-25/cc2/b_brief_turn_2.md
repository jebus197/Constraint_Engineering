<!-- PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 458d9af72e1ac02b72676199d258f95c75ab93bec7bc9fa6385ccea7e7860240
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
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

WHERE THINGS ARE
  /private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/tmpebe6niv2/run
     round_NN.json (a round as the harness judged it), r<round>_<reviewer>_<time>.json (1 reply),
     runner_state.json (the registry and the history of every measure), console.log (all that the
     run printed), cy_watchdog.log (the watch, which looks every minute), *_hil_*.json (why the
     run paused), *_report.json (its end), orchestrator/ (your own earlier replies)
  /private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel__ea4n0t_/repo
     the harness; its runner is bench/reference_runner_v3.py
  The settings of this run: {"test_article": "bench/dm/_memory.py", "context_files": [], "models": ["CC2", "ChatGPT", "Codex", "DeepSeek", "Fable", "Gemini"], "experiment_name": "b20_memory", "test_cmd": "python3 -m pytest bench/tests/test_dynamic_management.py::TestImmuneMemory bench/tests/test_immune_memory_consumption.py bench/tests/test_drift_detector_is_wired_2026-09-17.py::TestItActuallyDetects bench/tests/test_immune_memory_evaluation.py -q --tb=line --deselect bench/tests/test_immune_memory_evaluation.py::TestCounterfactual", "topology": "star", "pattern": "cdsfl", "max_rounds": 16, "extension_cap": 16, "wall_clock_cap_s": 28800, "earliest_stop_round": 3, "domain": "statistics", "rho_threshold": 0.25, "rho_rolling_window": 3, "consecutive_rounds_required": 3, "sk_enabled": true, "sk_s_floor": 0.0, "burst_mode": "auto", "hil_interaction": {"onboarding_first_skipping_installed": "Read resources/ONBOARDING.md first. Skip installing any tool that is already on this machine.", "same_register_he_uses_now": "Plain English, the way George and the assistant talk now, with no unexplained shorthand."}}

THE RECORD SO FAR
[2026-12-25T19:37:02+0000] turn 1: The run has begun.
  you decided GO ON: the pause is the review the settings ask for.
  note to self: compare gamma
  for the HIL: NONE
[2026-12-25T19:37:02+0000] THE HIL, say: I am here.

WHAT HAPPENED, 2026-12-25 19:37:02 GMT
The run has ended with exit code 42: the run paused for a person (HIL review at round 2).

Look for yourself before you decide: read the files and run what you need. Say what you found,
with the file, the line or the output that shows it. Then end with these 4 lines:

DECISION: GO ON or HOLD (GO ON carries the run on from its checkpoint; HOLD leaves it standing until the HIL has answered you)
WHY: the evidence, in 1 to 3 sentences
NOTE TO SELF: what to compare or look at next time, or NONE (you will not remember this turn)
FOR THE HIL: 1 question, or the repair you propose, or NONE
