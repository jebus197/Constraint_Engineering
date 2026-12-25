# Handover for the next session: why the same tests keep failing, the cure, and the way to the board

2026-12-23 18:13 GMT. Written because the machine is about to be restarted for a system update, so that the next session can carry on without asking him anything again. The 1 exception is the 2 permissions that a fresh conversation needs typed anew, see *The lock on whole runs*.

## Read this first

1. **The work since 8 December is NOT committed.** Only this note, the figures behind it and the recovery documents went in by themselves, as commit `91debdb8`, pushed at 18:03. The corrections made to this note after that land with the batch. Do not run `git checkout`, `git restore`, `git stash`, `git clean` or `git reset --hard`. Do not run `scripts/cdsfl_sv.py --commit` either: it stages every changed file, so it would land the whole batch.
2. **A verified copy of all of it** is in the newest dated folder of `CDSFL_Safety_Copies`, beside the project folder.
3. **The long form of this note** is `WORKING_SUMMARY_LATEST.md` in that same folder. It names every file touched, every test result and every step owed. Where the 2 differ, this note is newer.
4. **The old conversation survives a restart.** If it can be reopened, use it: the lock on whole runs looks up his go-ahead in the record of the running conversation (see *The lock on whole runs*). A new conversation has to be started in the folder `/Users/georgejackson/Developer_Projects`. The folder `Constraint_Engineering` has a persistent memory of its own, which is almost empty.
5. **If git answers that `index.lock` exists,** the restart cut off a commit. Make sure that no git program is running, then remove `.git/index.lock`. After that, `git add -A` stages the whole batch again.
6. **B20, the bounded orchestrator run, is not launched.** It waits for his explicit instruction, and its target is chosen with him.

## First checks after the restart

```bash
cd ~/Developer_Projects/Constraint_Engineering
git log --oneline -2; git status --porcelain | wc -l
git --version; python3 --version; python3 -m pytest --version
python3 "$(ls -d ../CDSFL_Safety_Copies/*/ | tail -1)check_this_copy.py"
python3 scripts/cdsfl_recover.py --record-restore; echo "exit $?"
```

Before the restart these gave commit `91debdb8`, 510 changed or new files, git 2.50.1 and Python 3.13.3. The 4th line compares the project with the safety copy and must report 0 missing and 0 different. If a commit check has run since the copy was made, the files that carry the minute they were made differ, and that is harmless: `resources/MEMORY_EXCLUSIONS.md`, `experimental_notes/CDSFL_TASK_LIST_ONE_LINE.md` and `experimental_notes/data/output_hashes.json`. If `git` answers that developer tools are missing, the update removed them: he has to run `xcode-select --install`. The old session's scratch folder is emptied by a restart. Its useful files are in the safety copy, under `scratchpad/`. Its helper programs hold the old path, so put the folder back where it was before using them:

```bash
mkdir -p /private/tmp/claude-501/s/120065207919
cp -R "$(ls -d ../CDSFL_Safety_Copies/*/ | tail -1)scratchpad" /private/tmp/claude-501/s/120065207919/
```

## What he has decided, in his own words, all on 23 December

- 08:03, the plan: *"y, go ahead with the revised plan. Again do not stop to narrate to me what you intend to do next"*. It is `experimental_notes/Revised_Plan_To_The_Orchestrator_Run_2026-12-23.md`.
- 09:04, what a finished board is: *"A green board is a green board, surely?"* A failing chunk pauses the run, is repaired, is run again alone, and the run carries on from there. It never goes back to chunk 1.
- 09:29, how far the authority goes: *"I granted you full autonomy, but firmly bounded within the best interests of the project."* The 12-hour window he gave that morning ends at 20:03. He was told that the work goes on after it unless he says otherwise. It stops at B20 in any case.
- 09:36, 1 full suite run after the green board: *"Yes, why not, but under the same cy 'pause at last failed chunk -> repair that chunk -> resume the run from that chunk."*
- 14:25, the top priority: repair the failing tests of the board and the suite *"in such a way that they will remain valid/useful, but would be unlikely to happen again"*, and *"If possible to do it honestly"*. No test may be loosened or silenced.
- 16:55, after reading the diagnosis below: *"y, go ahead with the plan and move that figure."*

## The diagnosis

`python3 scripts/why_the_tests_keep_failing_2026-12-23.py` prints these figures from 2 separate readings of all 176 tests that a saved result names as failing between 1 November and 6 December. No full suite has been run since. The 2 readings name the same cause for 147 of them (kappa 0.777).

**Corrected on 24 December.** The first version of this table gave 67 tests the wrong cause: that they needed him to owe a decision. By the readers' own notes, 65 of them had failed because a new entry of the task list still lacked its write-up, and the program that builds his report then refuses to run. With 1 write-up taken out of a throwaway copy, 64 of the 67 went red, and the step before a run refused to start and named the entry. The other 2 held typed wording.

| Tests | What had gone wrong | The cure |
|---|---|---|
| 112 | A written rule was broken. 65 times it was an entry of the task list without its write-up, 47 times a new or changed file, for example a script that ignored `--help` | The rules are asked before a run and at each commit |
| 36 | No shared cause: a typed number or wording that had moved, a time limit, today's state of the project | A repair of its own, see below |
| 19 | A file made from other files had not been made again | It is made again before a run and at each commit |
| 5 | A real fault in the code | None. These did their work |
| 4 | The test no longer exists | None |

**Why they came back each time.** Each red was cured by editing the 1 test or the 1 file, and the condition that made it red stayed. Another 25 tests, found on 23 December, could not pass on a day when he owes no decision, and they had been repaired that way on 9, 10 and 22 November and on 11 and 12 December, each time his queue got shorter. On 7 November `scripts/what_does_a_new_script_owe_2026-11-07.py` had already found that a commit asks none of the 5 rules that had just refused its new scripts. That was written down and not acted on until 23 December.

**Why it costs so much.** About half of the rule tests are not on the board. A rule broken there lands unseen, and the full suite meets it weeks later, hours into a run.

**What cannot be prevented.** A real fault still stops a run, as it should. So does a cause that nobody has met yet.

## The cure, part by part

**1. The 25 tests that needed him to owe a decision. BUILT, and passing in the project at 18:11: 220 passed, 6 skipped, 0 failed in 12 files.** `bench/tests/_planted_decisions.py` holds the 3 samples. 7 test files use them, beside whatever is live, and 5 more were changed so that owing nothing is a right answer. 1 of those 5 lost its lower bound (`test_a_store_key_is_not_an_identifier_2026-11-07.py`): what that bound caught is now caught on a planted sample, and the reviewers should check that this is so. The programs that list decisions say so in words when nothing is owed. They need his decisions file to be current. The commit check and the step in part 2 make it again: `python3 scripts/build_decisions_file_2026-11-07.py --write --if-changed`.

**2. Files made from others. BUILT, run whole in the project at 17:22: everything in order, in 67 s.** `scripts/ready_for_a_run_2026-12-23.py --rebuild` runs 10 existing programs in the order they depend on each other (`REBUILDS`). Both starters call it before the first chunk: `main()` in `scripts/chunked_suite_2026-11-30.py` and in `scripts/chunked_board_2026-11-30.py`. At each commit `hooks/pre-commit` now makes 3 more files again than before: the line numbers the supervisor cites, his decisions file and the spoken report.

**3. The written rules, asked early. BUILT, ITS LIST IS NOT FILLED.** `--rules` of the same script runs the tests in its `RULES` list, which holds 1 of them, and 2 more for each changed script. `hooks/pre-commit` asks it at each commit that brings a script, a test, a hook or a note, between the marks `# >>> CDSFL rules for new files` and `# <<<`. The 45 candidates are in the safety copy, `scratchpad/rule_ids3.txt`. Time them in 1 go with everything staged, and put in the quick ones so that the whole step stays near 1 minute.

**1 of these rules is broken now, found at 17:43.** `test_source_text_and_neighbour_audit_2026-09-11.py::TestTheCensusIsCurrent::test_the_class_has_not_grown_silently` names 35 tests that only read a program's source text and are not on its approved list. 3 of them were already in the last commit and 32 come with this batch. The check of all written rules earlier that day had left this test out. It is not on the board, so the board would pass, but the full suite would stop on it. Change these tests so that they run the program; do not simply add them to `resources/SOURCE_TEXT_ASSERTION_SET.json`.

**4. Checks that accused correct code. REPAIRED, all 3 pass.** In `bench/tests/test_operational_scripts.py`, the test that imports every script handed each of them its own path as an argument, which caused 22 of the 30 failures found at 15:37. The test for discarded verdicts, in the same file, matched functions by name alone: 9 of its 11 complaints were about correct code. It now works out which function is called, and it still catches all 522 function names of the project that can hand back a verdict, in 5 spellings. `scripts/scripts_are_reached_2026-09-11.py` gives the same answers in 4 s instead of 58 to 121 s.

**Still owed on these 4 parts:**

- 2 new test classes have never been run: `TestTheProjectIsPutInOrderFirst` in `bench/tests/test_the_board_and_suite_are_chunked_2026-11-30.py`, which wants at least 5 rules in the list, and `TestAFaultTheTargetAlreadyHad` in `bench/tests/test_bugzilla_loop.py`. `bench/tests/test_precommit_stage0_order_2026-09-10.py` needs 1 more run, because a heading it looks for was reworded after its last pass.
- The rules step inside the commit check worked inside a real commit check this afternoon: 1 rule and 87 scripts, all in order. That it also REFUSES a commit has not been tried. Do that in a copy, with `git config core.hooksPath hooks` set in the copy. Without that line no check runs at all, and the trial passes without testing anything.
- `hooks/pre-commit` still gives 1 piece of wrong advice after a red chunk (search for `RESUME RATHER THAN RE-RUN`): it points to the other starter, which cuts its list differently, so the chunks that passed would be paid for twice. The right advice is step 6 below.
- A 2nd run of the step must change nothing, and it still does: the 1-line task list and the ledger of memory files carry the minute they were made, so they are written each time. Write them only when something else in them has changed (`scripts/render_the_task_list_as_one_line_each_2026-11-26.py`, `scripts/refresh_memory_ledger_2026-11-07.py`).
- Try it in a fresh clone. A program that refuses there must not stop a stranger from starting the suite. The idea so far is a named way round, `CDSFL_NOT_READY_OK=1`, printed in the refusal.
- Break each repair on purpose and see its test go red. That proof is what makes the word "honestly" true.
- Run every file that ever failed once more, in a copy where everything is committed: the list is `scratchpad/list_every_file_that_failed.txt` in the safety copy. Tests that read `git ls-files` cannot see a new file before it is staged.

## The 34 tests with no shared cure

All 34 were run in the project at 17:01 on 23 December: 29 passed and 5 failed. 1 of the 5 is repaired since, so 4 are left. The table above counts 36: the 2 tests with typed wording joined them on 24 December, and both pass. Their names are in `experimental_notes/data/why_the_tests_failed_2026-12-23.json`, where the cure reads *a repair of its own*. The rule he approved at 16:55: repair those that fail today, give the rest 1 ticket between them.

| Failed today | Why | What to do |
|---|---|---|
| `test_the_process_is_subcritical` | The task list grows faster than it closes | Move the figure, see the next section |
| `test_it_is_within_the_tts_line_limit` and `test_the_report_is_within_the_line_limit` | Both work out the allowed length of the report from the number of decisions he owes, and that is 0 today | The same cure as in part 1. First see what fills the 880 spoken lines: with nothing owed, that may be a real complaint |
| `test_the_constants_still_match_the_installed_binary` | Claude Code is now shipped compiled, so its 2 size limits cannot be read from its program file any more | DONE at 17:16. It is skipped, with that reason, when the program cannot be read, as it already was when no program is installed. It still fails when a readable program has other limits: `scripts/falsify_the_loader_probe_2026-11-25.py`, 8 of 8 cases |
| `test_the_producer_runs_green`, case `the_gate_decides_on_the_pulse_2026-11-22.py` | The script waits for a line of advice from `hooks/cy_monitor_gate.py` and gets none. It shares the hook's live counter, which lets every stop through after 60 refusals, and that counter stands at 81 | Give the script a counter of its own: 1 line in its `advice()`, `env["CDSFL_CY_STATE"]` set to a file in the test's own folder. It also stops the script from writing to the live counter |

**1 more of this kind turned up at 17:16, outside the 176.** `test_a_cycle_raises_rather_than_hanging` used 6 live entries of the task list as its example, and went red because this batch had closed 1 of them. It is on the board, so it would have stopped it. It now plants 6 entries of its own (`test_the_depth_limit_terminates_the_work_2026-11-26.py`, 19 passed). Expect others like it.

The 5 are in `test_task_list_burndown_2026-09-11.py`, `test_the_morning_report_is_generated_2026-10-12.py`, `test_the_runway_is_measured_against_its_own_refusal_2026-11-08.py` and `test_todays_producers_run_2026-11-22.py`.

## What the small commit showed

The first 4 tries to commit this note and the recovery documents by themselves, between 17:20 and 17:40, did not get through. Each stopped on something other than their content, and numbers 1 and 2 here would have stopped the board as well:

1. **1 test failed only inside a commit. REPAIRED.** Git names its own index to every program that a commit starts, and a test of the start script inherited that name. `bench/tests/conftest.py` now keeps git's variables away from all tests, and a new test in `test_a_simulated_run_can_be_resumed_2026-11-08.py` holds it.
2. **`docs/CURRENT_STATE.md` failed its own test. PUT BACK as last committed.** `scripts/cdsfl_sv.py` without `--commit` writes that file without either of the 2 labels which `test_the_sv_gate_saves_locally_2026-11-08.py` asks for. Give that mode a label of its own, or do not use it before the board.
3. The line numbers in 43 files followed the new runner, and the check added those files to the commit. That is right for the batch and wrong for a small commit.
4. Tests of the batch need its new files to be tracked. `git add -N .` makes them known by name without putting them into a commit.

**The 5th try went in, at 18:02, after 12.5 minutes for 48 test files.** The check runs the tests it picks for a small commit twice, first in 1 go and then in chunks of 6 files. That is waste, and it is worth a ticket. A change to it goes to the reviewers first, because it changes a live check.

## The figure that moves from the tests to his report

`test_the_process_is_subcritical` goes red while the task list grows faster than it closes. That is so today: 1.1843 new entries for each entry closed, 95 per cent interval [1.0232, 1.3707], from `scripts/task_list_burndown_2026-09-11.py`. He asked in November for that message to stop, and at 16:55 on 23 December he agreed to the move.

- **Do:** let the test check the calculation on fixed histories, 1 that shrinks and 1 that grows. Print today's figure with its interval in the report (`scripts/morning_report_build_2026-10-12.py`), as a plain line and not as an alarm. Add a test that the line equals what the script says.
- **Do not:** drop the calculation, or the 2 tests beside it.
- **Trap:** the figure is read from the git history of the list, so it changes with a commit. The report must not be treated as out of date after every commit because of it.
- **What is lost, and he knows it:** a growing list no longer stops a run.

## His question about dropping tests: answered, NOT RULED

His words at 16:55: *"I also wonder if ditching any of the failing tests that are superflous and that add nothing to the ability of B20 to run cleanly and honestly and that have no impact on the interpretability of B20 and subsequent experiments could be an option too?"*

The answer: yes for a few, by 1 question. *If this test had been missing, could an experiment have run wrongly, unsafely, or been misread?* If it could, the test stays. If not, and all it does is repeat what a measurement found on some past day, treat it like the figure above: keep the calculation and its fixed samples, show today's value in the report, and stop that value from stopping a run. Nothing is deleted without his yes, because his standards allow a removal only when something measurably better replaces it.

A first reading finds 4 of the 34. All 4 pass today:

- `test_the_never_run_finding_is_unchanged`, on the status report of B20. It demands that B20 has never run, so it goes red on the day B20 runs.
- `test_the_hash_chain_covers_a_minority`, on the share of entries in the memory store that carry a hash.
- `test_the_scan_returns_timestamped_rows_in_both_arms`. It needs session records from before a date in November.
- `test_the_wide_subset_does_not_pay_at_a_measured_catch_rate`, a verdict from a record that grows with each board.

**He has not said yes to these 4.** Put them to the reviewers first, then to him. Most of the 176 were not superfluous: they were sound tests that leaned on something that moves.

## What is left before the board, in order

1. Finish the 4 parts above, the figure, and the other 3 tests that fail today.
2. The check that decides whether a fix is verified (`bench/bugzilla_loop.py`) was repaired from a reviewer's finding. Run its new class, the 8 suite files that drive it (named in the long form under *Fix check*) and `test_fold_fixes_back_folds_at_the_close_2026-10-17.py`.
3. Checks owed in a copy: the launcher's own self-check, a run paused by the old code and carried on by the new (commands in the long form under *Launcher self-check TO DO* and *Carry-on still to do*), and the evidence files of the 14 finished entries (16 of the 20 are in `scratchpad/list_entries.txt`, the other 4 in `scratchpad/list_every_file_that_failed.txt`). The script that then marks those entries, `scratchpad/close_entries.py`, changes the live project wherever it is started from, and does so only with `--write`.
4. A short extra round of the free panel on everything repaired since its joint round, and on the 4 tests above: `cc2` and `fable`, at maximum effort, declared as a joint round of `joint_the_last_review_before_the_board_2026-12-23` with both replies in full. It is started with `scratchpad/launch_panel.sh`, see *PANEL FACTS* in the long form. Nothing in the project changes while it runs. Test what it proposes before adopting it. Then check every repair against the 3 formal standards.
5. The paperwork of the landing: panel records (`scratchpad/records.py`), tickets, the 14 finished entries, item 22 of the fix list (`experimental_notes/THE_FIX_LIST_LIVE_2026-12-10.md`) reworded to what it really closes, derived files last. Delete what was made only for the reviewers: the 2 files `what_changed_*2026-12-23.diff` and the folder `rehearsal_2026-12-23`, all in `experimental_notes/evidence/`.
6. **The board, as part of the landing commit.** The change is so wide that the commit check runs all 370 board files itself. 1 commit, pushed to `sim/shakedown-2026-09-29`. The message comes from a file. The draft is `scratchpad/commit_msg.txt`, and it has to be brought up to date first: it says that every repair was broken on purpose, which is still owed. It has no `Timestamp:` line, because that line is refused when it is more than 15 minutes old at the end of the board. **When a chunk fails, the commit is refused:** repair it, run that chunk alone with the command under `PAUSED AT CHUNK` that contains `CDSFL_CHUNK_ONLY=`, not with the 2 commands printed at the very end, then `git add -A` and the same `git commit` again. It carries on from that chunk by itself.
7. The 13 slow files: `python3 bench/board_budget.py --record-lane`.
8. A notice on his phone when everything except B20's target is ready.
9. 1 full suite run, then its record at once: `python3 scripts/suite_record.py record --log <file>`.
10. Stop. The final report, the reprinted task list, and the discussion of B20's target.

While a board or a suite runs, nothing in the project, the memory folder, the CLAUDE.md files or the Desktop folder may change, except the repair of the chunk that paused.

## The lock on whole runs, and other traps

- **Words of his in the running conversation.** `hooks/chunk_the_board.py` refuses to start a whole board or suite unless line 1 of the command quotes what he typed in that same conversation. In the old one these count: `# BOARD-AGREED: "y, go ahead with the revised plan."` and `# SUITE-AGREED: "Yes, why not, but under the same cy 'pause at last failed chunk"`. **In a fresh conversation neither counts.** He was given 1 message to type there, which holds both permissions. When he has sent it, these lines count: `# BOARD-AGREED: "You have my go-ahead for the board."` and `# SUITE-AGREED: "You also have my go-ahead for 1 full suite run once the board is green."` If a permission is missing, ask for it once and go on with everything that does not need it. The lock does not see a plain `git commit`, and for this batch that starts the board as well, so ask him first there too and put his words on line 1 all the same.
- **B20's start scripts are reserved for him.** Do not write a `B20-AUTHORISED` line, and do not spell their names in pieces to get past the check.
- **Never read, copy or print `.env`.** A plain copy of the project folder takes it along. `scratchpad/sync.sh` in the safety copy leaves it out. Cut such a copy off from GitHub before using it: `git remote remove origin; git config --unset core.hooksPath`. The second command also switches the commit check off in the copy.
- **1 heavy job at a time** on this machine, and never `sympy.solve` on an equation with exponentials or logarithms without a memory limit. That froze the machine on 14 December.
- **The commit check changes files and adds them to the commit.** It corrects the line numbers that notes and scripts cite, and takes each corrected file in whole. With a batch in the tree, look at what is staged after a commit that was refused.
- **The hooks in `hooks/*.py` are the live ones**, through hard links. Write them in place. An editor that replaces the file breaks the link.
- **No new test file.** The board may only shrink, and every new dated test file has to be on it. Put new tests into existing files.

## What waits for him

- B20: which target (both reviewers say `bench/dm/_memory.py` first), how many rounds, the time limit, burst mode, and what counts as success when nothing makes the run pause. The full list is in the long form.
- The 4 tests above that need not stop a run.
- Whether the 3 files with his working preferences stay in the public repository as they are written now (B188, his working preferences published before he had read them).

Written under CDSFL note standard v2.0 (26 November 2026).
