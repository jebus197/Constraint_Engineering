<!-- PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b4173a960d638877671c0d5e1bb279a71b374b786c3580d407a958cae3a8f300
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# fork_A — QUESTION A, THE SETTINGS FILES (seat `fable`, fork)

STATE: COMPLETE, written 20:30 UTC. Scripts: `fork_A_*.py` in this folder. Each needs `CDSFL_SHADOW_LOG_DIR`
set to a scratch folder and is run from the repository root. No pytest, no run, no launcher, no exam text opened
(for the staged folder only names, sizes and modes were read with `stat`).

## VERDICT

- A(a) the 3 values: SOUND — `python3 experimental_notes/seat_evidence/blind_the_waiting_files_2026-12-27/fork_A_fields.py`
- A(a) another key: 1 FAULT, REPAIR DELIVERED AS A PATCH (not applied: it is 1 line of the runner, and the runner
  was being edited by others at 20:23) — `python3 .../fork_A_falsifier_arbitration_asks_an_undeclared_seat.py`
- A(b) typed or removed: TYPING IS RIGHT; the test that holds them had 1 gap, REPAIRED BY ME —
  `python3 .../fork_A_falsifier_refused_start.py bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py`
- A(c) exp56: SOUND, it can answer its question — `python3 .../fork_A_c_earliest_round.py`

## FILES I CHANGED OR DELIVER

| path | what |
|---|---|
| `bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py` | REPAIRED: `_has_archived_run` (exact name and a reviewer's answer), 1 test added in the same file |
| `.../fork_A_before_test_the_quiet_run_is_seven.py.orig` | the file as dispatched |
| `.../fork_A_arbitration_panel.patch` | 1 line of `bench/reference_runner_v3.py` (the arbitration panel), NOT APPLIED, tested on a scratch copy |

Nothing else in the tree was changed. No settings file was changed.

---

## A(a) — THE 3 VALUES: SOUND

Command: `python3 .../fork_A_fields.py` (real runner imported; `build_runner_config_from_dict` cut out of
`bench/launcher_core.py` with `ast`, so the paid keys are not loaded).

Counted over the complete list of 13 files (the 12 that wait and `53_control_zero_restart_2026-12-27.json`):

    3 values in force: hardened=True thr=0.41 quiet=3 | ok=True        13 of 13
    keys whose value in force differs from the file: {}                 13 of 13
    keys that are no RunnerConfig field (not underscore): ['take_up_slack_enabled'] in the 10 files of exp50-53
        (the alias, launcher_core.py:222-225; routing_enabled in force: True), [] in the 3 of exp56

Constants: `REQUIRED_QUIET_RUN = 3` (reference_runner_v3.py:1745), `HARDENED_GATE_DEFAULT = True` (:1748),
`gamma_alt_threshold: float = 0.41` (:1945). No typed key is dropped on the launcher path.

CAN EACH START? Command: `python3 .../fork_A_a_can_each_start.py` (real `repo_relative_target`,
`resolve_target_kind`, `preflight_target_machinery`, `_confine_seat_command`; a scratch `.md` in a scratch folder of
mode 555 stands in for every staged text):

    counted over the complete list of 13 files:
      target string accepted: 13 | preflight refusals: 0 | fence accepted by paid_start's rule: 13 | files naming an unknown seat: 0
      S_k typed true and forced off by the runner (prose): 8 files (50 and 51 originals, exp52's 5, the restart)
      files left in the staged stand-in after the fence was built: ['STAND-IN-00.md']

So `sk_enabled: true` on a prose text, the cause named for the halted control of 2026-08-01, is overridden by the
runner (reference_runner_v3.py:20239) in all 8 files that type it; `target_kind` absent resolves to prose.

A 4TH VALUE WAS CHANGED AND THE BRIEF NAMES 3. `burst_mode` went from "off" to "auto" in the 2 files of exp50 and in
the restart against its parent (`_stop_rule_note` says so; `changed.diff` has `-"burst_mode": "off"` 2 times).
If "auto" fires, `burst_planner.phase_convergence_overrides` REPLACES typed stop settings
(`consecutive_rounds_required` 3 -> 2, `gamma_telemetry_only_until` 20 -> 2). Command: `python3 .../fork_A_burst.py`:

    5 seats (exp50-53, d9_multi_model_panel): burst fires from 265,001 characters of target on
    d9_single_model_with_agents: burst fires from 517,001 characters | d11_seat_contrast: from 265,001
    exp56 target engine.py, 22,761 characters: fires = False for all 3 arms

The staged text of exp53 is 24,135 bytes (`stat`, not opened): no burst. The texts of exp50, 51 and 52 are not
staged here and I did not read their sizes: UNTESTED for them. `wc -c` on each before its start settles it
(below 265,001 characters nothing changes).

WHAT I TRIED AND COULD NOT BREAK, in the settings files:
- `wall_clock_cap_s` 21,600 against 16 rounds, now that both rules send more runs to the cap. From the reports of
  the archive (numbers only): exp44 took 13,266 s in all for 13 rounds, its rounds 848, 692, 1244, 1055, 692, 800,
  732, 610, 739, 563, 745, 340, 452 s; exp49 8,171 s for 7; exp48 6,061 s for 6. Rounds get shorter, not longer.
  16 rounds at exp44's pace come to about 15,100 s, 70% of the cap. Read from the reports, not a run: an estimate.
- `gamma_telemetry_only_until` 20 with `max_rounds` 16 or 8: `_check_gamma_gate` returns (telemetry, passed) for
  every round (reference_runner_v3.py:5642), so the older gamma threshold never blocks the state rule.
- `stall_gamma_terminate` 1.01 and `stall_gamma_termination_enabled` absent (default false): no stall ending by gamma.
- `immune_memory_consume_rk0` absent in 13 of 13: no cell of exp52 and no control inherits a prior.
- `fingerprint_scope` in force "experiment" in 13 of 13: no stand-in's fingerprint reaches a paid run.
- `exhausted_round_threshold` 6 in exp56 with 8 rounds: reachable (the most is 7), no clamp.
- every key of every file reaches the run: 0 keys dropped except the alias (above).

### FINDING A1 — an armed merge arbitration asks a seat that the file does not declare
Tag: NOT-SHOWN-TO-HIM (and it makes the restart's instrument differ from the exams it is compared with). NON_CRITICAL.

- Where: `bench/reference_runner_v3.py:20765`, `"panel": list(exp_config.models)`; reached through the key
  `merge_arbitration_enabled: true` in 8 waiting files: exp52's 5, `53_control_zero_restart_2026-12-27.json`
  (the FIRST leg of `bench/arc_sequencer.sh`, line 234), and the 2 superseded originals of exp50 and exp51.
- What happens in a run: the roster of the orchestrator has had 6 seats since 2026-09-20 (Fable). These files declare
  5. When a finding is deferred 2 times, the runner asks ALL 6 for a vote, majority 3. Fable is a command-line seat:
  it uses his allowance, it is not in `models`, and `paid_start` leaves it out of `reviewers` in `start_*.json`
  (its filter is `m.label in cfg.models`). exp48 and exp49 ran when the roster had 5, so "instrument identical to
  the seeded exams" (the restart's `_comment`) no longer holds for this step. exp56's own `_merge_arbitration_note`
  describes exactly this fault and avoids it by switching the key off; the redesign did the same for exp50 and 51;
  exp52 and the restart were not reached by either.
- Falsifier (the panel expression is CUT OUT of `run_experiment` with `ast`, the dispatcher is the real
  `bench.merge_arbitration.dispatch_merge_arbitration`, the call itself is a stand-in):
  `python3 .../fork_A_falsifier_arbitration_asks_an_undeclared_seat.py`

      the runner's own expression for the arbitration panel: list(exp_config.models)
      52_factorial_cell_A.json  declares 5 seats; arbitration asked 6: ['CC2', 'Fable', 'Codex', 'ChatGPT', 'Gemini', 'DeepSeek']; undeclared: ['Fable']
      53_control_zero_restart_2026-12-27.json  declares 5 seats; arbitration asked 6: [...]; undeclared: ['Fable']
      FALSIFIED: in 8 waiting file(s) an armed arbitration asks a seat the file does not declare      (exit 1)

  With the 1 line changed on a scratch copy of the runner (`... <path of the patched copy>`):

      the runner's own expression for the arbitration panel: _declared_models(exp_config, cfg)
      ... arbitration asked 5: ['CC2', 'Codex', 'ChatGPT', 'Gemini', 'DeepSeek']; undeclared: []
      clean: no waiting file's arbitration asks an undeclared seat                                   (exit 0)

- Repair: `fork_A_arbitration_panel.patch`, `"panel": _declared_models(exp_config, cfg)` — the function that
  routing and the sweep have used since 2026-09-09 for this same fault. It belongs with `runner_waiting.patch`.
  WHY NOT THE FILES: switching `merge_arbitration_enabled` off in 6 files disables a feature in frozen
  pre-registrations; the 1 line removes the cause and disables nothing.
- HOW OFTEN it is reached in a run I did not measure: UNTESTED. It needs a finding deferred 2 times with 2 or more
  candidates, and the reports of the 10 archived runs of exp44 to exp55 carry no key that records an arbitration.
  The roster itself is executed: CC2 and Fable are `claude_cli`, the other 4 are paid routes.
- Not done: a test in the suite for it (it needs a home beside `test_declared_models_roster_2026-09-09.py`;
  my falsifier is the body of that test).

### RECORDED AND LEFT (NEITHER-PARK-IT), all in the settings files
1. `apply_fixes_back_enabled: false` is typed in 13 of 13 against the default ruled on 2026-10-11. Consequence: no
   repaired copy at the end. No pass mark reads one, and exp56 gives its reason (`_apply_fixes_back_note`).
2. `immune_memory_enabled: false` in exp56's 3 files against the default ruled on 2026-10-11. The reason in
   `_immune_memory_note` (the 2nd arm inherits the 1st arm's findings) is not what this switch does: it RECORDS at the
   end (reference_runner_v3.py:23977); inheriting is `immune_memory_consume_rk0`, false and absent in 13 of 13
   (:19668). Consequence: exp56 records no tallies. UNTESTED beyond those 2 call sites.
3. `_redesign_2026_09_10.the_original_is_untouched` in the 2 redesigned files says the original "has NOT been
   edited". Since 2026-12-27 it has been (its `_stop_rule_note`). A sentence that became untrue.
4. exp56 `_panel_cwd_note` says the folder is "UNSET ... a code run legitimately needs this repository". Since
   2026-12-27 `paid_start.prepared` gives the seat an empty folder with a fence. Untrue in force. FOR THE PARENT (C):
   I found no place that tells that seat where the project is (no `--add-dir`, no PYTHONPATH in the dispatch), and
   arm A of exp56 IS "1 seat with native shell tools". Also `if cfg.panel_cwd:` (reference_runner_v3.py:20130) now
   runs the vault check for a code run too: without `~/.config/cdsfl/scoring.env` it refuses with "a plaintext
   scoring key is on disk". Both read, not executed: UNTESTED.
5. In the state in which the runner still counts by entry, `_convergence_criteria` says "location-keyed" and the
   stricter gate is not; `_stop_rule_note` says exactly that and names the condition, so the file is truthful.
   "which is the stricter way": true as counts on the archive (14 of 45 against 17); whether every close by entry is
   also a close by place I did not check (fork B's question). UNTESTED.

### FOR THE PARENT (E, C): 2 facts that came out of A
- STEPS says of `repair_check_fails_already`: "no settings file of a paid run names one". Counted over all 48 files
  under `bench/exp*_configs`: 22 NAME a `test_cmd` (exp39 to exp47, among them `42_composer.json`, the launcher's
  own usage example), 13 leave it out, 13 type "" or null. Of the 13 that wait, 0 name one. The reason is true of
  the waiting files and false as written.
- `experimental_notes/data/deliberate_breaks_2026-12-23.json` names the settings-files test 0 times. My 6 breaks of
  it (5 values, 1 new file) are in `fork_A_b_test_holds.py`; I did not add them to the record, because its
  program would have to be run to prove an entry and I may run no pytest.
- `~/CDSFL_review_targets` holds, beside `current`, the folders `logs`, `orchestrator_sim_20261225T234012Z`,
  `leg3_final_shakedown_20261015T220118Z`, `free_run3_no_spec_...`. A reviewer standing in `current` reaches them with
  `ls ..` unless the start goes through the chain, whose staging clears them (names only read).

---

## A(b) — TYPED VALUES AND A TEST, OR REMOVE THE 3 KEYS: TYPING IS RIGHT

Commands: `python3 .../fork_A_b_test_holds.py`, `python3 .../fork_A_b_arms_and_archive.py`
(the real test module imported, its functions called directly).

- As dispatched: 7 of 7 tests of the file GREEN. Waiting files by the test's own rule: 26, of which 13 type at
  least 1 of the 3 values; those 13 are exactly the 12 and the restart.
- 5 deliberate breaks on scratch copies (1 value, 1 file; exp56, exp52, exp50, exp51, the restart): 5 of 5 RED.
- A new file `exp57_configs/57_new.json` that types `hardened_gate_enabled false`: RED. The test globs
  `exp*_configs/*.json`; there is no fixed list.
- THE BRIEF'S REASON, PLAYED. Cell A of exp52 has run; then the quiet run is ruled 4:

      values TYPED  : RED ... ('50_physics_exam_live.json', 'gamma_alt_consecutive_zero_crit', 3, 4) ... (every file that waits)
      keys REMOVED  : RED: no file of an experiment still to run was looked at; this test has gone blind
      keys REMOVED, constant NOT changed: RED: no file of an experiment still to run was looked at; this test has gone blind

  With the keys removed the test gives the same answer whether the constant moved or not, so it cannot tell the 2
  states apart: a later arm would run under another rule without a word. Removal is simpler and NOT sufficient. It is
  also a removal with no committed measurement that it is better (the additive standard). And a frozen
  pre-registration that does not state its stop rule states less than before.
- IT DEPENDS ON THE ARCHIVE (for E). `bench/logs` is ignored by git. With an empty archive the test is RED and lists
  the archived files of exp40 on as overruling; with no `bench/logs` it raises `FileNotFoundError`. The older tests
  of the file behave alike ("this test has gone blind"), so this is the file's standing convention; on his machine
  the archive is there. It depends on no clock. It starts nothing and pays for nothing.

### FINDING A2 — a START that asked nothing took a file out of the test's reach (REPAIRED BY ME)
Tag: WEAKER-TEST. NON_CRITICAL.

- Where: `bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py`, `_has_archived_run` (line 87 as
  dispatched): any folder in `bench/logs` whose name BEGINS with `experiment_name` made the file "already run".
- What happens: `paid_start.prepared` makes the run's folder before anything is asked. A start that is then refused
  (a dead route, the vault, an untrusted folder: the first launch of the control died that way,
  `bench/stage_targets.sh` property 4) leaves
  `exp53_control_zero_restart_<time>/`. From then on the test leaves the file alone, so the reason given for typing
  ("a typed value turns the test red") fails for exactly the arm whose start was tried. A rehearsal under a longer
  name does the same. It is the lesson the brief lists for `--resume` ("a longer name that begins alike was taken for
  the run"), in the test.
- Falsifier: `python3 .../fork_A_falsifier_refused_start.py <test file>` (real runner constants, real test function,
  a stand-in archive with the real folder names, a scratch copy of the files in which the restart types false and 0.3):

      BEFORE (.../fork_A_before_test_the_quiet_run_is_seven.py.orig):
        FALSIFIED: the restart's file types hardened false and gamma 0.3 after a refused start, and the test is green   (exit 1)
      AFTER (the repaired file):
        the test said: these files wait and overrule his rulings ... ('53_control_zero_restart_2026-12-27.json', 'hardened_gate_enabled', False, True) ...
        clean: the test names the file                                                                              (exit 0)

- The repair: a run is a folder named exactly `<experiment_name>_<8 digits>T<6 digits>Z` that holds the answer of a
  reviewer who is no stand-in (`r*_*.json` without `-sim_` in its name). The stand-ins are excluded because
  `run_simulated_experiment.py:712` takes `experiment_name` from the same settings file, so a rehearsal of a waiting
  file lands in a folder of exactly its name; over the 3,689 answer files of the archive the marker `-sim_` names 638,
  the same 638 as any looser reading, and 0 of 95 folders mix the 2 kinds. Measured on the real archive before changing anything (`fork_A_b_arms_and_archive.py`,
  `fork_A_after_repair.py`): 48 settings files; archived by the old rule 22, by the new rule 22, class differs: [].
  All 32 run folders of that exact form hold such an answer (32 of 32).
- After the repair, against the real tree and archive (`python3 .../fork_A_after_repair.py`): 8 of 8 GREEN
  (the 7, and the added `test_a_start_that_asked_nothing_is_not_a_run`). The 5 deliberate breaks: still 5 of 5 RED.
  The added test (a refused start, a rehearsal with stand-ins, a longer name: none is a run; 1 paid answer: a run)
  on the OLD rule: RED; on the repaired rule: GREEN (`python3 .../fork_A_new_test_is_not_vacuous.py`).
- The sibling `bench/tests/test_archived_runs_are_marked_not_edited_2026-10-11.py` has a rule of its own (the
  experiment's number). It asks another question (`burst_mode` "off") and no waiting file types "off": left alone.

---

## A(c) — exp56, `max_rounds` 8, BOTH RULES NEED 6: IT CAN STILL ANSWER ITS QUESTION

Command: `python3 .../fork_A_c_earliest_round.py` (the real `_check_state_convergence`,
`_check_hardened_convergence`, `both_gates_agree` on a synthetic register; identical for the 3 arms):

    max_rounds=8 extension_cap=8 earliest_stop_round=3 consecutive_rounds_required=3 gamma_alt_earliest_round=3 quiet=3 thr=0.41 max_novel_findings=2
    BEST CASE, 9 criticals in round 0, nothing after (full curve): both agree at round index 5 = round number 6 of 8 [full]
    BEST CASE, 3 criticals in round 0 (sparse pool): round index 5 [sparsity_gamma_gated]
    BEST CASE, 0 criticals, 3 low findings in round 0 (vacuous curve): round index 5 [vacuous_curve_converged]
    the LAST new critical entry falls in round index k -> both agree at index:   {1: 5, 2: 5, 3: 6, 4: 7, 5: None}
    the LAST round with 3 new findings of low severity falls in round index k -> {1: 5, 2: 5, 3: 6, 4: 7, 5: None}
    the same with the quiet rounds given by place (V1):                          {1: 5, 2: 5, 3: 6, 4: 7, 5: None}

WHY 6: the state rule is silent before index 3 (`earliest_stop_round`) and needs 3 passes in a row
(`consecutive_rounds_required`): indices 3, 4, 5. The stricter check could agree at index 3; the state rule decides.
`extension_cap` 8 equals `max_rounds` 8, so there is no extension (reference_runner_v3.py:23417). Slack: 2 rounds.
1 disturbance at index 3 or 4 is absorbed; a new critical, OR a round with more than 2 new findings of ANY severity,
at index 5 or later, and the arm cannot converge. `exhausted_round_threshold` 6 is reachable (7 is the most).

CAN IT ANSWER? Yes. Its pre-registered PRIMARY measure is the count of distinct criticals, by place, whose falsifier
the runner re-ran and CONFIRMED, and the subset condition between arms; neither needs convergence, and the sweep runs
on a round-cap exit too (:23820). "Rounds to terminal verdict" is SECONDARY and will read 8 where an arm does not
converge. What the file gets wrong is its expectation: `fail_condition` calls a non-convergence "assumed MECHANICAL".
On the archive it is the expected ending: both rules agree within 8 rounds in 1 of 23 real runs under V1 (exp49 at 7;
0.0435, Wilson [0.0077, 0.2099]) and in 0 of 23 under V0 (Wilson [0.0000, 0.1431]). These are LOWER bounds: a run
that the rule of its day stopped earlier cannot show a later agreement. NEITHER-PARK-IT; say it to him before the arms
run, so that 3 round-cap exits (launcher exit code 1 each) are not read as 3 mechanical faults.

THE SAME FIGURE FOR exp50 AND exp51, AND HERE IT IS NOT COSMETIC. Tag: NOT-SHOWN-TO-HIM. Their pass mark demands
that the run converges ("the two-sided gate closes normally", "PREDICTION: convergence within budget", 16 rounds).
The brief measures the repair with the OLDER check alone (23 of 53). Since his ruling of 2026-11-08 both rules must
agree, and the brief's own table then gives, for the 23 real runs: V1 3 of 23 at any round (0.1304, Wilson
[0.0454, 0.3213]) and 2 of 23 within 16 rounds (exp44 at 13, exp49 at 7; 0.0870, Wilson [0.0242, 0.2680]); V0, the
state the runner is in until the patch of January, 1 of 23 at any round (exp33 at 18) and 0 of 23 within 16
(Wilson [0.0000, 0.1431]). Same caveat: lower bounds. The 3 values are right; `_stop_rule_note` ("7 ... so the run
could hardly have converged") does not say that with 3 and both rules the archive's rate is still about 1 in 10.
No file needs changing for this; he needs the figure before he reads a failed 4th conjunct as a specialist's failure.
