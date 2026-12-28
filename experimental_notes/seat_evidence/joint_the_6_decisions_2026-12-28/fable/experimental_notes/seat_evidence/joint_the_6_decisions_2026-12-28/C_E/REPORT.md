<!-- PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e0099b4e85e3b71a09f6660f5ab9cd56643b65e5a617f09bdfcfe951b75a2cb8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# Fork of seat `fable`: questions C and E. FINAL, written 10:50 UTC

The 2 private trees used below are still in `/tmp` (path in `$E/scratch_path.txt`): `tree_rev` (patch reversed) and `tree_fwd` (patch on), each without any `.env`.

Paths are relative to the repository root. `$E` = `experimental_notes/seat_evidence/joint_the_6_decisions_2026-12-28/C_E`.
`$P` = `experimental_notes/evidence/the_6_decisions_2026-12-28/runner_waiting_new.patch`.
No pytest runner, board, run, wrapper, launcher or Claude program was started. No `.env`, key, answer key or exam text was opened.

**3 things to know before you read on.**
1. **The real tree is as dispatched for every file I touched.** I put 1 assertion into `bench/tests/test_round_context.py` at 10:45:25 and took it out again at 10:46:03 (sha256 `bbe2d8efc309aa34`, the dispatch stamp), because with it `git apply -R --check $P` failed in the shared tree. It is delivered beside the evidence instead (finding E-2).
2. **8 files changed in the real tree after 10:33, not by me** (the parent seat and its other fork): `bench/score_exam.py`, `bench/tests/test_score_exam.py`, the 4 exam files of experiments 50 and 51, `hooks/cy_monitor_gate.py` and `bench/tests/test_a_shell_naming_the_runner_is_not_a_run_2026-11-08.py`. Everything below was measured on the files as dispatched (10:33 to 10:45) and was not repeated on those later versions. `git apply -R --check $P` in the real tree still exits 0 after those changes (10:49:35).
3. **`bench.launcher_core` was imported, in private copies only.** `test_d9_d11_configs_valid`, `test_arm_declarations_bind`, `test_declared_models_roster` and `test_exp52_factor_switches` import it. I called them only in 2 private trees under `/tmp` that hold 0 `.env` files (`find -name '.env*'` = 0), so no key was loaded. I did not call them in the real tree.

## C1. Does the patch come off and go on again? YES (executed)

Scratch copy of the 34 files the patch names (1 of them, `bench/exp56_configs/d9_same_model_five_instances.json`, is created by it):

```
git apply -R --check $P   exit 0     scratch
git apply -R $P           exit 0     scratch: the state that is committed now
git apply -R --check $P   exit 0     real tree, check only, nothing applied
git apply --check $P      exit 0     scratch, forward again
git apply $P              exit 0
diff -r patched forward_again        no difference, exit 0
```

## C2. Does a text of the committed-now state promise what only the patch brings?

**Decision 1 waits as a whole: HOLDS.** `python3 -B $E/compose_in_a_state.py <tree>` imports the runner OF THAT TREE and composes the 4 carriers (system prompt as `main()` builds it plus the reduced form, the round-1 question, the focus redirect, the last-rounds preamble):

| state | new sentences carried | hold-back phrases carried | `ask_whole` a setting |
|---|---|---|---|
| committed now (private tree, patch reversed) | 0 of 8 | 9 of 9 | False |
| with the patch (tree as dispatched) | 8 of 8 | 0 of 9 | True |

Outputs: `$E/composed_committed_now.txt`, `$E/composed_with_the_patch.txt`. My blind finding F5 is repaired: `cdsfl_core_formal.md`, `bench/dm/_round_context.py` and `bench/tests/test_round_context.py` are all in the patch. The note in section 10 reads "before the change agreed on 2026-12-28 went into use ... Runs on either side of that commit": it dates the AGREEMENT and points at the commit, so it is true on whatever day the patch lands. No repair needed.

**The score's 2 new fields do not wait for the patch.** `persistent_empty_flags` and `secondary_route_usage` are written by the committed-now runner too (lines 23765-23766 in both states).

**`ask_whole`: 0 mentions in the 34 files that land now, in the committed-now state** (`grep -i "ask_whole|asked whole|in parts|way of asking"`: 2 hits, both unrelated). The key, the runner's switch, the glossary sentence and the sentence of the pre-registration all sit in the patch.

**The record of deliberate breaks fits both states.** Committed now: 115 groups, 909 cases, the text to break is in its file in 909 of 909. With the patch: 120 groups, 933 cases, 933 of 933.

### Findings under C (all small; none stops a landing)

**C-a. The design note that lands now names a file only the patch creates.** Tag `NEITHER-PARK-IT`.
`experimental_notes/D9_D11_Experiment_Design_2026-09-05.md:163` (in `lands_now.diff`): "**Arm D**, `d9_same_model_five_instances.json`: 5 instances of `CC2` ... each with a name of its own in the registry and a folder of its own." In the committed-now state `bench/exp56_configs/` holds 3 files and not this one; the names (`CC2_COPIES`) and the folders (`_own` in `_dispatch_single_model_inner`) are in the patch as well. Executed: `ls` of the reversed tree, and `grep -o` of the note (the file is named 1 time, on disk 0 times). No test reads the note for file names (`test_d9_d11_configs_valid`: 76 called, 0 failed in the committed-now state). Simplest repair, NOT applied (the note is CC1's text and is not in the patch): add after the file name "(in `runner_waiting_new.patch` until the runner's part lands)", or move the section "Since 2026-12-28" into the patch.

**C-b. I found nothing that refuses a start of experiment 52 between the 2 landings, and its amended pre-registration lands now.** Tag `NEITHER-PARK-IT` (it would be `WRONG-RESULT` only if a cell were started in between; he paused until 4 January).
In the committed-now state the 5 files of experiment 52 carry the amendment (all 12 faults, the sign test) and no `ask_whole`. The waiting sentence itself says what follows: "cell A would have asked all 5 in parts, cell B only DeepSeek, and cells C and D nobody". `ask_whole` stands in 0 files of the committed-now tree (`$E/ask_whole_in_the_committed_now_tree.txt`), so no check there can ask for it. So the order is: the patch lands BEFORE the first cell of experiment 52 starts. That belongs in the January note in 1 line. No code.

**C-c. 2 wordings that are ahead of or behind the runner.** Tag `NEITHER-PARK-IT`.
- `bench/score_exam.py:189`, docstring of `_specialists`: "the runner used to keep 300 characters". In the committed-now state it still does. And once the patch is in, a WHOLE row of exactly 300 characters with no mark reads NOT KNOWN. That errs to the safe side (None is never a pass) and needs no change.
- `_stop_rule_note` of the 4 exam files (they land now and are not in the patch): "The stricter gate counts them by entry ... until the change kept in experimental_notes/evidence/the_lessons_2026-12-27/ is in the runner". True now. The patch brings a count by place (`quiet_series` in `_check_hardened_convergence`); by reading that is the change the note means (UNTESTED that they are the same), and after the landing the note still says "until".
- `docs/GLOSSARY.md` names `_decomposition_is_futile()` at line 439 in the committed-now state; it is at 655 in both states. The patch corrects it.

## C3. Is everything in the patch that must go into use on the same day? YES

- The 4 texts of decision 1, their test (`test_round_context.py`) and their 2 break cases: all in the patch (table above).
- The runner keeping the evidence whole, its test (`test_the_runner_writes_a_row_in_which_the_specialist_is_known`) and its break case: all in the patch. The scorer's rule for a row of 300 characters lands now and is right in both states.
- `ask_whole`: see C2.

**Tests called directly in both states, no pytest runner** (`$E/call_tests.py`, output `$E/tests_called_in_both_states.txt`). "Committed now" is a private tree with the patch reversed; "with the patch" is the tree as dispatched for the first 2 rows and a private patched tree for the rest.

| test file | committed now: called, failed | with the patch: called, failed |
|---|---|---|
| `test_score_exam.py` (as dispatched, 10:37) | 45, 0 | 46, 0 |
| `test_round_context.py` | 16, 0 | 17, 0 |
| `test_d9_d11_configs_valid_2026-09-05.py` | 76, 0 | 93, 0 |
| `test_exp52_factor_switches.py` | 69, 0 | 78, 0 |
| `test_arm_declarations_bind_2026-09-09.py` | 8, 0 | 10, 0 |
| `test_declared_models_roster_2026-09-09.py` | 9, 0 | 10, 0 |
| `test_cc2v_is_held_constant_across_arms_2026-09-09.py` | 8, 0 | 14, 0 |
| `test_the_hierarchical_mode_has_an_effect_path_2026-10-29.py` | 17, 0 | 22, 0 |
| `test_sim_label_does_not_disable_the_runner_2026-08-30.py` | 8, 0 | 10, 0 |
| `test_exhausted_valve_can_fire_2026-09-17.py` | 4, 0 | 5, 0 |
| `test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py` | 4, 0 | 4, 0 |
| `test_live_spawns_do_not_inherit_operator_config_2026-08-31.py` | 15, 0 | 15, 0 |

Not called by my caller: tests that need the fixtures `runner` (3 + 3) or `operational_text` (15). The first call of `test_the_quiet_run...` (2 failed) and of `test_exp52...` (1 failed) in the private tree failed on my copy, not on the code: it had no `bench/logs` and `bench/tests` was not on the path. Both pass once that is supplied; both outputs are in the file.

NOT CALLED AT ALL, because they start subprocesses or a run: `test_a_simulated_run_can_be_resumed`, `test_capabilities_disabled_by_config`, `test_nothing_simulation_only_reaches_a_paid_run`, `test_panel_cwd_reaches_worker_threads`, `test_the_runner_applies_a_substance_test`, `test_the_staged_target_root_is_in_scope`, `test_todays_producers_run`, `test_arc_containment_gates`, and the gate's 2 test files (question A is not mine).

## E(a). Do the new words bring in remarks that name no fault?

**By the words: no.** Each of the 4 new texts says "fault" or "defect". The sentence that keeps a remark out, "Observations that name no defect (style, naming, micro-optimisation that does not affect correctness) MUST NOT be emitted as findings", stands in the same block of section 10 as the new order. `python3 -B $E/E_the_exclusion_reaches_every_reviewer.py`: of 19 composed prompts (6 models x 3 domains, and the reduced form) 0 carry "Every defect you have seen is filed" without it.

**By the code: nothing tells a filed remark from a filed fault.** `python3 -B $E/E_remarks_and_the_parser.py` feeds 5 stand-in replies to `runner_core.parse_findings`:

```
A  1 fault filed: 1 finding(s) filed
B  1 fault filed, 1 style remark FILED as a LOW finding: 2 finding(s) filed      (the remark at severity 0.1)
C  1 fault filed, the style remark only in prose below it: 1 finding(s) filed
D  no finding filed; a FAULT only mentioned in a remark: 1 finding(s) filed      (Codex_UNSTRUCTURED, severity 0.3)
E  no finding filed; a style remark only: 1 finding(s) filed                     (Codex_UNSTRUCTURED, severity 0.3)
```

- B: a remark a reviewer files is a finding. Only the cells and the falsifier gate stand between it and the count of new findings, and the state rule allows 2 new ones in a round (`reference_runner_v3.py:10239`).
- D and E are NOT new: the parser's last arm (`runner_core.py:1555-1567`) files a reply with no finding, no verdict line and no registry name in it WHOLE, as 1 finding of severity 0.3. So "one that is only mentioned in a remark is counted nowhere" is exact for C and not for D. In the archive, `python3 -B $E/E_unstructured_in_the_archive.py`: 81 of 3241 register entries in 61 runs were filed by that arm (0.0250, Wilson 95% [0.0202, 0.0310]), in 33 of the 61 runs; 24 of the 81 ended CONFIRMED, so the arm finds real faults and must stay.
- Whether reviewers WILL file more remarks under the new words: UNTESTED, it needs a run. What it would cost is in `quiet_when_more_is_filed.txt` (CC1's count, not re-run by me). A run still ends: the loop is bounded by `max_rounds`.

**E-2. The half of the order that keeps remarks out is held by no test.** Tag `WEAKER-TEST` (a gap in a new test, not a test made weaker; `NEITHER-PARK-IT` if you read the regime strictly).
`bench/tests/test_round_context.py::test_no_system_prompt_tells_a_reviewer_to_hold_a_fault_back` (in the patch) asserts the 4 sentences that make reviewers file. Break executed in a private patched tree: "MUST NOT be emitted as findings." turned into "are emitted as findings too." in `cdsfl_core_formal.md`:

```
the test as dispatched, on the broken text:      called 1, failed 0
with 1 assertion added, on the broken text:      called 1, failed 1  (AssertionError: chatgpt_5_4)
with it, text restored, whole file (private):    called 17, failed 0
with it, the tree as dispatched, whole file:     called 17, failed 0
```

Delivered, NOT at the real path: `$E/test_round_context.py.with_the_fork_assertion` (3 lines more; diff in `$E/test_round_context.fable_fork.diff`), and `$E/runner_waiting_new.patch.with_the_fork_assertion`, the waiting patch with that 1 section regenerated. In scratch the regenerated patch reverses (exit 0), goes on again (exit 0) and gives 34 of 34 files equal to the tree with the assertion (`$E/the_regenerated_patch_checked.txt`; after the reverse 33 of 34 equal my 10:33 copy of the committed-now state and the 34th, `test_score_exam.py`, differs by the parent's own edit of 10:45). Why not at the real path: the hunk sits directly behind + lines of `$P`, so with it in the tree `git apply -R --check $P` exits 1 (executed), and the parent works in the same tree. To take it: copy the test file to its real path AND replace `$P` by the regenerated patch, together.

## E(b). A reviewer asked whole whose call fails: is the round usable?

**YES, and the run stops only where nobody answers.** `python3 -B $E/E_a_failed_whole_call.py` (stand-ins for every call):

```
1. ask_whole, whole call fails, backup answers:   routes ['claude_cli', 'openrouter'], asked in parts [], backup use recorded 1, no-answer flags 0
2. ask_whole, whole call fails, backup fails too: routes ['claude_cli', 'openrouter'], asked in parts [], findings 0, reply '__DISPATCH_FAILED__:TimeoutError...', flag {round 3, CC2, secondary_attempted True}
3. ask_whole, no backup configured:               routes ['claude_cli'], asked in parts [], 1 flag
4. without ask_whole, same failure:               asked in parts ['CC2'] first
5. _safety_check: 4 of 5 answered -> None (round goes on); 1 of 5 -> None; 0 of 5 -> 'all_models_failed' (run ends)
6. quiet window of the stricter gate (K = 3, 5 declared): live 5 -> 3, live 4 -> 4, live 3 -> 5, live 1 -> 15, no count -> 3
```

- `cc2` finding 5 HOLDS (re-run, line 1): with `ask_whole` the failed whole call goes to the paid backup with no free attempt in parts before it. It is recorded, and the score names it under `reviewer_rounds_answered_by_the_backup`.
- The round counts. The reviewer's failure mark is kept out of `responses` (`reference_runner_v3.py:14905`), the round goes through every later step, and the stricter gate asks for more quiet rounds while a reviewer is missing (line 6, his instruction of 2026-11-12). Nothing blocks the run: it converges later or ends at `max_rounds`. That agrees with his ruling of 2026-10-07.
- Not played: a whole run with such a round (it would start a run). The steps above are the functions the round loop calls, called 1 by 1.

**E-1. After `--resume` the score shows only the last leg's rounds without an answer and backup answers.** Tag `NOT-SHOWN-TO-HIM`. Pre-existing in the runner; new in what the score says.
`_persistent_empty_flags` and `_secondary_route_usage` are emptied at every start (`reference_runner_v3.py:20702-20703`, comment: "a --resume should report only the resumed leg's fallback usage", 2026-05-22) and are in no checkpoint. `bench/score_exam.py::score` (lands now) prints them as `reviewer_rounds_without_an_answer` and `reviewer_rounds_answered_by_the_backup` with the comment "By the run's own report. The cells of an experiment compare only where both are alike." For a cell that was resumed, the rounds before the resume are missing, so 2 cells can look alike that are not.

FALSIFIER: `python3 -B $E/E_flags_do_not_survive_a_resume.py` (reads the runner's syntax tree; a resume itself was NOT played, it would start a run):

```
_persistent_empty_flags [(12875, 'defined'), (14821, '.append()'), (20703, '.clear()'), (23766, "copied into result['persistent_empty_flags']")]
_secondary_route_usage [(12857, 'defined'), (14802, '.append()'), (20702, '.clear()'), (23765, "copied into result['secondary_route_usage']")]
the 2 report keys are written or read anywhere else in the runner: no
FALSIFIED: emptied at each start, never saved, never restored; a resumed run reports its last leg alone
```

No repair applied. The emptying is his direction of 2026-05-22, so keeping the lists across a resume changes a ruling and is not mine. What needs no ruling: the score says "of the last leg" where the run was resumed. A grep of the runner for `result["resume` and `"resumed_from` finds nothing, so by that reading the report does not say that a run was resumed (not played), and I wrote no code for it. A ticket before the first paid cell of experiment 52 is the right size.

## Not reached

- A run under the new words (E(a), the only thing that shows whether reviewers over-file).
- The relay topology's dispatch under `ask_whole`; the closing sweep and merge arbitration under a failed reviewer.
- Whether the report records that a run was resumed (E-1).
- The 8 test files listed under C3 as not called, and every test that needs the fixtures `runner` or `operational_text`.
- `.claude/CLAUDE.md` and `THE_STANDING_GOAL.md` were searched for names only the patch brings (0 hits) and not read through.
