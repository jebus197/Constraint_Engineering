# The orchestrator run under CDSFL alone, blind round

Record written 2026-12-25T20:17:00+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A blind round at maximum reasoning effort, on the 2 free seats, dispatched at 17:19 on 25 December 2026 and finished at 18:09. Neither seat saw the answer of the other. It covered what had been changed for the bounded orchestrator run (B20) since the green full suite of that morning: every model the run starts works under the CDSFL text alone, a stand-in orchestrator decides whether the run goes on, the stand-in reviewers work behind a write protection, and every reviewer's test reaches its own finding.

**The verdict on the work under review.** Both seats found faults that no test had shown, and each found some that the other missed. `cc2`: a link that the orchestrator keeps between 2 turns made every later turn fail after it had already decided, so a HOLD was never carried out; and 1 archived finding was judged by a test written for a registry entry. `fable`: the orchestrator was told at the top of every turn what the experiment hopes to see; and a word of the human in the loop, written while the end of a failed leg was still being recorded, opened nothing.

**What was adopted, after testing.** 15 points, some in a shorter form than the seat's and some in a wider one. The purpose of the experiment stands neither in the orchestrator's brief nor, in words that hope for a result, in any file of the run. What the human in the loop writes is heard from the moment a run ends, also while a turn is still going on. Every start writes down which commit it ran on. A HOLD before the 1st checkpoint is told what it costs. A program ended for its memory wakes the orchestrator. The staged copy of the file under review is closed to it. The limit for 1 answer is back at 3,600 seconds, the value of the earlier runs. All 6 stand-in reviewers get the whole text, where 4 of them had a cut one. Tests that stand together below the last finding go to nobody. A critical finding left without a test is handed to another reviewer, who is asked to write it.

**What was not adopted.** The smaller points are recorded in 5 tickets, among them that a stored test may overwrite the file under review in the run's own copy; no archived test does so. 1 point was refuted by looking: folders of September are still in the temporary folder after the restart of 23 December.

**Where the 2 seats differ.** On whether the reviewers run under the "full" text. `cc2` found the condition met; `fable` counted that 4 of the 6 receive a pattern cut to the length of the real model whose name they bear, and kept it so. The cut was taken away, because George's words are "the full CDSFL system prompt". The other half of `fable`'s point, that no reviewer receives the operational text, did not hold: the runner appends it after the cut.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — THE ORCHESTRATOR RUN UNDER CDSFL ALONE: THE LAST CHANGES BEFORE THE BOARD

Round: `blind_the_orchestrator_run_under_cdsfl_2026-12-25`. Free seats only (`cc2`, `fable`),
**MAX reasoning effort**. **BLIND**: answer alone. 1 joint round follows, and no other.

**HIS INSTRUCTIONS, verbatim.** 2026-12-25, 13:05: *"y, go with the immune memory as B20's
target. Launch it under full cy monitoring, which means monitor on a 60 second cadence and watch
for any issues. If any are spotted, pause and fix the issues in place and then resume. Remember
the point of this experiment is mostly to see how the orchestrator behaves and if it can work
mostly unsupervised, or with minimal HIL intervention"*. Same message: *"our orchestrator in this
experiment is to run exclusively under the full CDSFL system prompt, and not anything else. (As
should the simulated subagents for this experiment.)"* At 16:02: *"Remember for direct reference
how our other experiments have run. You shouldn't be looking to create any substantially new
methodology. Any meaningful divergence should be justified."* And 2026-12-23: *"Finally make sure
any fixes you produce on your own are also checked with the panel."*

**WE NEED CODE, NOT A TRIAGE.** Where you find a fault, deliver the repaired file. A repair of
yours is tested and then taken as you wrote it, or it becomes a ticket. Where you find no fault,
say what you ran that would have shown it.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-25T17:19:29+00:00
TICKET ROWS AT FREEZE 10275

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/dm/_memory.py` | `b468f3e0dd5754ef` | 20605 | 2026-09-17T16:27:57+00:00 |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `5ce27f03da58f243` | 178180 | 2026-12-25T16:51:56+00:00 |
| `bench/runner_core.py` | `5eef53fc25f7c396` | 115089 | 2026-12-25T16:49:31+00:00 |
| `scripts/where_each_test_went_2026-12-25.py` | `de8096ac7cccfbe3` | 7865 | 2026-12-25T17:08:39+00:00 |
| `experimental_notes/data/whose_test_is_it_2026-12-25.json` | `38273de66ebe4fd8` | 51516 | 2026-12-25T17:08:27+00:00 |
| `bench/tools/orchestrator_sim.py` | `c5a833fde625cc84` | 15264 | 2026-12-25T17:10:29+00:00 |
| `bench/tools/cy_actuator_2026-11-03.py` | `a10727405e767cd1` | 28758 | 2026-12-25T14:24:21+00:00 |
| `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `320a2663b3f9ac60` | 49676 | 2026-12-25T14:45:15+00:00 |
| `bench/tools/sim_dispatch_shim.py` | `edf3b1bbaa631fee` | 34085 | 2026-12-25T15:26:53+00:00 |
| `bench/immune_agents.py` | `43eadf3951907a53` | 285033 | 2026-12-25T14:36:07+00:00 |
| `bench/cdsfl_registry/composer.py` | `80405129dfb3b3ac` | 121070 | 2026-12-25T13:52:44+00:00 |
| `bench/tools/run_simulated_experiment.py` | `2900f09b3e07a02f` | 78177 | 2026-12-25T15:26:53+00:00 |
| `bench/tools/run_simulated_experiment_sandboxed.sh` | `9da69e703632ac33` | 14133 | 2026-12-25T15:38:45+00:00 |
| `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh` | `fc07a141de607cfd` | 10920 | 2026-12-25T17:15:41+00:00 |
| `experimental_notes/data/b20_settings_proposal_memory.json` | `507b0856b039053b` | 7000 | 2026-12-25T16:06:43+00:00 |
| `<batch source set>` | `9973bfa8d31b53b4` | 26 changed source path(s) | 2026-12-25T17:19:45+00:00 |

## ★★★ YOUR TIME, READ THIS FIRST

An attempt is cut off after 5,400 s, and an answer that is not finished by then is lost. **Begin
to write your answer after 50 minutes at the latest**, with whatever you have. Work in the order
A to F and say what you did not reach.

## ★★★ THE MATERIAL-IMPACT REGIME IS IN FORCE

B20 is the orchestrator run: 6 stand-in reviewers examine `bench/dm/_memory.py`, a stand-in
orchestrator watches the run and decides at every event whether it goes on, and another Claude
session stands in for the human in the loop (the HIL). Only a finding that would stop B20 running
or completing, breach his condition for it, make it unsafe or make its result unreadable is FIXED
now, and with it anything that would turn the board red without a fault in the code. Everything
else is RECORDED and LEFT. **Tag EVERY finding `BLOCKS-B20`, `UNINTERPRETABLE`,
`REDDENS-THE-BOARD` or `NEITHER-PARK-IT`.**

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED

From `joint_the_ends_of_a_run_2026-12-24`, after testing in a copy:

- **All 3 repairs of `fable` were taken as written:** a broken stream in the words of today's
  Claude program, a declared convergence under a plain-word name, 5 sentences of the settings.
- **`cc2`'s proof that every error notice of the Claude program ends with exit code 1** was
  repeated with the signed-in program and holds.
- 11 smaller points became tickets. The board and the full suite then passed on those files.

## WHERE EVERYTHING IS

Your copy has no git history. Everything changed since that green suite, 20 files, is in
`experimental_notes/evidence/changed_for_the_orchestrator_run_2026-12-25.diff`. **Start there.**
Every repair was broken on purpose and each break was noticed; the breaks are rows of
`experimental_notes/data/deliberate_breaks_2026-12-23.json`, 549 in all. The replies and
the records of the earlier runs are in `bench/logs/` of your copy.

## QUESTION A — WHOSE TEST IS IT?

Every finding carries a runnable test, the runner runs it, and its result, not anybody's word,
decides the finding. On its first real trial the stand-in orchestrator refused to accept the end
of an archived run and named the cause: the reader of the replies (`bench/runner_core.py`,
`_attach_falsifiers`) often gave a test to another finding, or to none. It is right, over the
whole archive. Now a labelled block belongs to the finding named directly after its label, else to
the finding whose opening line stands last above it, and the 3 older steps are the fallback.

MEASURED by `scripts/where_each_test_went_2026-12-25.py`. 6 readers who saw neither answer assigned
165 blocks of archived replies (`experimental_notes/data/whose_test_is_it_2026-12-25.json`). In
simulated runs the old way was right on 25 of 81 (0.3086, Wilson 95 per cent 0.2186 to 0.4160) and
the new one on 119 of 121 (0.9835, 0.9417 to 0.9955); in live runs 17 of 24 and 38 of 38. In the
simulated archive 1,011 of 1,108 findings have a test now, and 557 had 1 before.

**ATTACK:** (a) The worst case is a test handed to the WRONG finding, because nothing shows it.
Find 1, in the archive or in a realistic reply of your own making. (b) Find a test the old way
gave rightly and the new one loses. (c) Later rounds: a test addressed to a registry entry
(`FALSIFIER: C0012`), 2 tests under 1 finding, a corrected copy beside a test, an id with an
addition, a reply that quotes the target or another reviewer. (d) A run now runs up to twice as
many tests. What does this do to the time and memory of a round, to the alarm that halts a run
when more than 2 critical findings have no runnable test, and to severity, S_k, rho and gamma? Is
a threshold that he ruled on (gamma 0.41) read differently now, and if so, what must he be told?

## QUESTION B — THE ORCHESTRATOR, AND THE LOOP THAT CARRIES OUT ITS WORD

`bench/tools/orchestrator_sim.py` (new) is 1 turn of it. `conduct` in
`bench/tools/cy_actuator_2026-11-03.py` wakes it at the start and end of every leg, at each round,
at alerts of the watch and at a word of the HIL, and carries out GO ON or HOLD. His words for the
role, 2026-10-17: *"more or less identical to your current role 'outside' of the harness, when you
monitor experiments under our full cy protocol, so that it could run largely autonomously
throughout an experiment"*. The 1st real turn took 792 s and 51 commands and ended with HOLD, all
4 lines readable. 5 whole runs with made-up answers were played over the real start route.

**ATTACK:** (a) With a made-up `orch` and a made-up child, as in
`bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py`, go through the orders in which a
round, an alert, a word of the HIL, `--stop`, an unreadable answer and the end of the run can come,
also while a turn is on. Is there an order in which the loop waits for ever, ends a healthy run,
carries on a run that must stand, or loses a word of the HIL? (b) `end_run` ends a family of
programs. Can it hit something that is not the run's, or leave a part of the run alive that goes
on writing? (c) `JOB` and `ANSWER`: is anything in them wrong, missing or leading? Would you know
from them what to do in the 5 most likely troubles of a run, and does any sentence tell the
orchestrator what we hope to see? (d) Can his question, whether it works "mostly unsupervised", be
answered afterwards from what the run leaves behind? Name the missing record, if 1 is missing.

## QUESTION C — EXCLUSIVELY UNDER THE CDSFL SYSTEM PROMPT

5 kinds of call: the 6 reviewers and the short calls of the runner
(`bench/tools/sim_dispatch_shim.py`: `seat_command`, `under_cdsfl`), the 4 calls of the immune
stages (`bench/immune_agents.py`: `_ask_claude`), the orchestrator (`system_prompt`), all under the
pattern `cdsfl` of `bench/cdsfl_registry/composer.py`, which is `four_layer` without its 1st layer,
a published method of Meta. Captured requests show the CDSFL text and, beside it, only what no
switch removes: a line with the program's version, 1 sentence, about 950 characters of facts and
short working rules, the descriptions of the tools.

**ATTACK:** (a) Follow every path from `bench/tools/run_simulated_experiment.py` through
`run_experiment` and the immune pipeline: is there a model call in a B20 run that goes another way,
or that gets its instructions from anywhere else? (b) Is there a passage in what a reviewer or the
orchestrator is sent that comes from Meta's method or from the operator's private instructions, or
that contradicts the CDSFL text? (c) `JOB` is my text. Is any of it more than the task, so that it
would amount to a 2nd system prompt?

## QUESTION D — THE FENCE

In 3 of 24 archived simulated runs a stand-in changed the very file all of them were reviewing.
Now `_fenced` starts each of them in the panel's copy, and the kernel refuses every write into that
copy, the run's tree and the copy under review, and every read of what the others have answered.

**ATTACK**, from the text of the rules, because no fence can be started inside your own: (a) a way
a stand-in or the orchestrator can still change the file under review, the registry, a checkpoint
or the project; (b) the other direction, which costs findings: something an honest reviewer needs
that is now refused, so that its test fails here and is thrown away.

## QUESTION E — THE SAME PLACE FOR EVERY LEG, AND A REPAIR IN MID-RUN

Every stored test is run again in every round, and some name files by their whole path. Carried on
in a new copy, such a test found nothing, and its confirmed finding became an error. So
`bench/tools/run_simulated_experiment_sandboxed.sh` now gives a named run 1 place on every leg. If
a program has to be repaired in mid-run, the run is ended at its last checkpoint, the repair is
made and tested in the project, passes the board and the 13 slow files (you both rejected a cheaper
rule on 24 December), and `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh` carries the run on
by its folder's name.

**ATTACK:** (a) Is there a way in which the 2nd leg reads something of the 1st that is no longer
true, or loses something? (b) The rounds before the repair were judged by other code than the
rounds after it. Can a reader of the report, or of the folder, tell which round was judged by which
version, and what the repair was? If not, deliver the smallest record that says it.

## QUESTION F — SETTINGS, AND EVERY DIVERGENCE FROM THE EARLIER RUNS

`experimental_notes/data/b20_settings_proposal_memory.json`: 16 rounds, no stop before round index
3, 3 quiet rounds, 8 hours, statistics, both stop gates, as in the earlier runs on this file. What
differs, and why: (1) the orchestrator, his wish; (2) the CDSFL text as the only system prompt and
the pattern `cdsfl`, his condition; (3) pauses for a person are switched on, or the orchestrator
would have nothing to decide; (4) the fence, question D; (5) `test_cmd` is wider than theirs, so
that a wrong repair is noticed; (6) a named run has 1 place, question E; (7) a reviewer may take
5,400 s, theirs had 900 or 3,600; (8) the reader of tests, question A.

**ATTACK:** which of the 8 has no sound reason, and which 9th have I not named? Compare the
configuration in a report of the runs of 2026-11-02 (`bench/logs/`, `study_run1b_rerun*` and
`severity_bounds*`) with what B20's settings file gives the runner.

**ONLY WITH TIME LEFT:** what would make us say after the run that we should have seen it before?
Run it.

## THE STANDARDS A REPAIR IS JUDGED BY

1. **Additive:** nothing removed unless a committed measurement shows the replacement is
   better; nothing added that no caller reaches and no test executes.
2. **Simplest sufficient:** *sufficient* means it reaches the consequence the fault has for the
   person using it, ordered: something he is never shown, then a visible over-report, then
   cosmetics.
3. **Composability is a claim that needs a measurement.** Otherwise prefer the single repair.

## RULES FOR YOUR COPY

- **Run things.** A claim you did not execute is labelled UNTESTED.
- **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** His machine has 8 GiB and 2 of you.
  Import a test module and call its functions yourself where a question needs it.
- **Do not run the start script, the wrapper, the run program or the supervisor on this
  project**, here or in your copy, and start no Claude program that would use his allowance.
- Never open, print or copy `.env` or any key. Work step by step, 1 command at a time.
- **DELIVER EACH FIX AS A FILE** at its real path in your sandbox repository tree. Every fix is
  TESTED by a falsifier you have EXECUTED; give its output. Put your test scripts under
  `experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/`.
- **Add no new test file**: put a test into the file that already covers the subject.
- **The instrument for this round is Wilson:** any proportion you report carries its Wilson
  interval, unless it was counted over a complete list.

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new. Do not report style. After the
joint round comes the board: then only a finding that would stop B20, spoil its result or redden
the board without a fault is worked.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — for each question A to F, 1 line: SOUND, REPAIRED BY ME, or BROKEN, and the
  1 command that shows it.
- `## Findings` — each with: title; tag; severity on the software scale; file and function; the
  falsifier you ran and its output; the path of the repaired file in your copy.
- `## Disagreement` — your strongest disagreement with this brief.
- `## What would refute me` — for your 3 most consequential claims, the observation that would
  overturn each.
- `## Before B20` — 1 line: the 1 thing you would still check before the start, if there is any.
- `## Not reached` — every question or part you did not finish.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 68 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel blind_the_orchestrator_run_under_cdsfl_2026-12-25) -->

## Verdict

- **A: REPAIRED BY ME.** `python3 experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/falsifier_a1_c0028_test_goes_to_f013.py` prints `F013 gets C0028's test: True … FALSIFIED` on the shipped reader. With `repaired/bench` first on the path it prints `F013 gets its own test: True` and exits cleanly.
- **B: REPAIRED BY ME** (1 defect). `python3 …/falsifier_b1_a_kept_link_silences_the_orchestrator.py shipped` gives `[(1,'HOLD',''), (2,None,"Error: …File exists…"), (3,None,…)]` and FALSIFIED. With `repaired` it gives `[(1,'HOLD',''),(2,'HOLD',''),(3,'HOLD','')]`. I found no order that waits for ever. My ordering analysis is a reading of the code plus 2 scenarios through the existing harness.
- **C: SOUND for his condition, on what I traced.** The rendered reviewer prompt (CC2 and Fable byte-identical, 41,202 chars, sha `252f4556a31d`) has 0 hits for certificate, premise, Layer 4, four layer, semi-formal or Meta. The brief describes it wrongly (see Disagreement).
- **D: NOT REACHED.** I name 1 untested path under Findings.
- **E: (a) SOUND by reading; (b) BROKEN, not repaired by me.** `grep -n '(commit\|start_release' bench/tools/run_simulated_experiment_sandboxed.sh` shows the commit is written only to the wrapper's stdout (`bench/logs/<name>.log`) and to `$RUN/.cdsfl_tmp/`. Neither is in the folder or the report, and `RUNNER_VERSION = "v3.2"` is a constant.
- **F: SOUND, with 1 divergence the brief does not name:** gamma 0.41 now, against 0.30 in the September runs on this file.

## Findings

**1. A link left in `keep` makes every later orchestrator turn lose its decision.** Tag: UNINTERPRETABLE. Severity: CRITICAL on the software scale.
- **Where:** `bench/tools/orchestrator_sim.py`, `_turn`. The copy-back `shutil.copytree(work/"keep", kept, dirs_exist_ok=True, symlinks=True)` cannot overwrite a link that is already there. The link comes back into `work/keep` on the next turn, and `copytree` raises `shutil.Error … [Errno 17] File exists`.
- **What it does:** the reply file is written before the copy-back, but `ask` catches the exception and records the turn with `decision None`. That happens again on every later turn. `conduct` treats None as "go on", so a HOLD is never carried out. Each failed turn also leaves its work folder behind: the count went 89→91 in my run.
- **How it is reached:** the orchestrator is told "this computer is small" and to try repairs "on copies" in `keep`. Either `ln -s` or `cp -R` of a tree that contains links gets there.
- **Falsifier:** `falsifier_b1_a_kept_link_silences_the_orchestrator.py`, output above. It imports the real module by path.
- **Limit of my test:** the fence is left out of the probe, because inside my sandbox `sandbox-exec` returns `sandbox_apply: Operation not permitted`. The copy-back does not pass through the fence.
- **Repair:** `keep` is replaced, not merged. It is copied to `keep.new`, the old one is removed, and `keep.new` is renamed into place.
- **P-pass:** `b3_replace_does_not_delete_through_a_link.py` gives `['HOLD','HOLD','HOLD'] | target intact: True | link kept: True`.
- **Test added** to `test_the_actuator_holds_its_contract_2026-11-03.py`: `test_a_link_it_kept_does_not_cost_the_next_turn`. Run by `b2_run_the_new_turn_test.py`: it fails on the shipped module with the `File exists` error and passes on the repaired one. The existing `test_it_looks_decides_and_remembers_by_its_record` passes on both.
- **Files:** `repaired/bench/tools/orchestrator_sim.py`, `repaired/bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py`, and `repair_b1_orchestrator_keep.patch`.

**2. A paragraph about a registry entry is read as part of the reply's last finding, so F013 is judged by C0028's test.** Tag: NEITHER-PARK-IT, with the repair supplied. Severity: NON_CRITICAL.
- **Where:** `bench/runner_core.py`, `_SECTION_OPENS_RE`, used by `_tests_by_place`.
- **The case:** in `study_run1b_2026-10-03…/r2_gemini-sim`, the paragraph `**C0028** — mine…` opens no section, so its bare-labelled test belongs to F013. The rule in `_attach_falsifiers` that puts the test under a bare label first then ranks it above F013's own test, which sits under a described label. This is the brief's case (a): a test handed to the wrong finding, silently.
- **Repair:** a line that opens with a registry id in bold followed by —, – or : now opens a section owned by that entry. The test then goes to nobody.
- **Measured against the alternatives:**

| reader | archive, 2,281 replies (complete count) | judged blocks |
|---|---|---|
| shipped | — | simulated 119/121, live 38/38 |
| broader pattern | fixes F013, loses 2 right tests | — |
| first-block-first (P) | fixes F013 | loses 2 live |
| **narrow pattern (delivered)** | **exactly 1 test changes: F013's, to its own** | **simulated 121/122, live 38/38** |

- **Tests:** all 28 tests of `TestEveryTestReachesItsOwnFinding` pass on the repaired reader, including the guard over the archive. The shipped reader fails only my new test.
- **Files:** `repaired/bench/runner_core.py`, `repaired/bench/tests/test_falsifier_described_block_2026-09-09.py`, and `repair_a1_runner_core.patch`.
- **(b)** I found no test that the old reader gave rightly and the repaired one loses.

**3. Neither the folder nor the report says which commit judged which round.** Tag: UNINTERPRETABLE once a repair is made in mid-run. Severity: NON_CRITICAL.
- **What I checked:** `round_NN.json` has no version or commit field. The record can be rebuilt only by hand, from the `sandbox … (commit X)` lines in `bench/logs/<name>.log`.
- **Smallest record:** in `conduct`, give each row written at the end of a leg two fields. `"release"` is the text of `cwd/.cdsfl_tmp/start_release.txt`, which names the commit. `"rounds"` is the list of round files present at the end of the leg. Then the rounds of leg k are the difference from leg k−1, and the repair is the diff between the two commits. **I did not deliver this.**

**4. The instrument files the worst case under harmless names.** Tag: NEITHER-PARK-IT. Severity: NON_CRITICAL.
- **Where:** `scripts/where_each_test_went_2026-12-25.py` and the test `test_no_block_that_people_judged_goes_to_another_finding`. The test asserts only that "to another finding" is 0.
- **How it hides:** P2-11 is a block the readers judged to belong to no finding, which the reader handed to F013; it is counted as "no test, yet handed over". P1-21 is F013 itself, holding C0028's test; it is counted as "its finding has another of its tests", because `score()` only checks that the finding has *some* test.
- **Denominators:** `share()` leaves out lost blocks. Over all judged blocks (2 tools agree on every interval):

| reader | simulated | live |
|---|---|---|
| old | 25/125 = 0.2000 [0.1393, 0.2786] | 17/40 = 0.4250 [0.2851, 0.5780] |
| shipped | 119/125 = 0.9520 [0.8992, 0.9778] | 38/40 = 0.9500 [0.8350, 0.9862] |
| repaired | 121/125 = 0.9680 [0.9206, 0.9875] | — |

The conclusion stands; the stated precision does not.

**5. A(d): the halting alarm and gamma now read a different input.** Tag: NEITHER-PARK-IT, but he must be told. Severity: NON_CRITICAL.
- 4 of the 14 archived reports on `_memory.py` ended `HALTED_IRREDUCIBLE_QUEUE_ALARM` (a complete list).
- Findings that carry a test go from 557 to 1,011 of 1,108, so the alarm's input (critical findings with no runnable test) shrinks. A B20 that does not halt is no evidence of a better panel.
- Gamma's threshold of 0.41 is unchanged. Its critical-decay input now passes through about 1.8 times as many verdicts, in a direction I did not measure.
- About 1.8 times as many re-runs per round follows arithmetically. Time and memory: **UNTESTED**.

**6. A 9th divergence:** the September runs on this file used gamma 0.30; B20 inherits the runner default of 0.41 (`reference_runner_v3.py:1854`), as the 2026-11-02 runs did. Tag: NEITHER-PARK-IT. The rest of the 2026-11-02 convergence configuration (rho 0.25, window 3, 3 consecutive rounds, earliest stop 3) matches; the pattern changes from `four_layer` to `cdsfl`, which is divergence (2).

**7. D, UNTESTED:** every stored test is re-run each round by `falsifier_verify.reverify_falsifier`, outside the kernel fence. It is guarded only by `scan_falsifier_source` and `_install_observer`. I did not establish whether a test that writes into the run's tree or the copy under review is refused. Tag: NEITHER-PARK-IT, a pre-existing path.

**8. B, UNTESTED:** `heard` is set only in the wait after a run has ended. A word of the HIL that arrives in the last minute before a failed run ends is shown to the orchestrator but does not satisfy G6, so the loop errs toward holding. Tag: NEITHER-PARK-IT.

**9. B(c):** `JOB` says that most watch lines "are the harness doing its work". That is an unmeasured prior toward GO ON. The rest of `JOB` is task: the 3 standards govern the repairs it proposes. Tag: NEITHER-PARK-IT.

**If the board requires a row in `deliberate_breaks` for each repair,** both repairs need one. Each break was effectively executed: the shipped code is the broken state, and the new tests fail on it.

## Disagreement

### WHERE I DISAGREE
- **With question A's framing and its guard.** The wrong-finding case was already inside the brief's own 165-block measurement, filed under 2 harmless labels, and the guard on the board checks only the label that cannot hold it. "0 to another finding" was true only by category.
- **With C's sentence that all 5 kinds of call run "under the pattern `cdsfl` of composer.py".** `_ask_claude` and `under_cdsfl` send `cdsfl_core_formal.md` plus `cdsfl_operational.md` and never call the composer. His condition still holds: CDSFL text only, with `--setting-sources ""`. But the report to him should say this as it is.

## What would refute me

1. **B1:** the new test passing on the shipped module under the real fence on his machine, or the fence refusing `os.symlink` in the work folder. Either makes the mechanism unreachable.
2. **A1:** a reply, archived or from B20, in which a finding's own test stands below a `**C0xxx** —` line inside its own section. The repair would then take a right test away; over the archive there are 0.
3. **E1:** any field per round or per leg (in `round_NN.json`, `runner_state.json` or the report) that names the commit or the code digest. `target_hashes` hashes the target, not the code.

## Before B20

Check whether `reverify_falsifier`'s observer refuses a stored test's write into `$RUN/bench/logs/<name>` and into the copy under review. It is the one path where code a reviewer wrote runs every round outside the kernel fence.

## Not reached

- **B(a):** I traced the orders by reading and ran only 2 harness scenarios.
- **B(b):** `end_run` was read only. A grandchild re-parented to launchd before the `ps` snapshot survives; the SIGKILL pass goes to every pid in the snapshot. Both UNTESTED.
- **C(a):** the full path trace from `run_simulated_experiment.py`.
- **D:** everything except Finding 7.
- **E(b):** the code for the record.
- **F:** `test_cmd` and the reviewer timeout were not compared with the earlier runs.
- **"Only with time left":** not reached.

TRIAGE | Kept link silences every later orchestrator decision | severity=CRITICAL | escalate=NONE | why=copytree merge raises File exists on every later turn, so HOLD is recorded as no decision and never carried out
TRIAGE | Registry-entry paragraph gives C0028's test to F013 | severity=NON_CRITICAL | escalate=NONE | why=silent wrong verdict, 1 finding in 2,281 archived replies; narrow repair changes only that finding
TRIAGE | No record of which commit judged which round | severity=NON_CRITICAL | escalate=NONE | why=after a mid-run repair the report shows one runner_version; the commit survives only in the log beside the folder
TRIAGE | Measurement files the worst case under harmless labels | severity=NON_CRITICAL | escalate=NONE | why=guard counts only 'to another finding'; P2-11 and P1-21 are the wrong-finding harm under other names
TRIAGE | Halting alarm and gamma read a different input now | severity=NON_CRITICAL | escalate=NONE | why=about 1.8 times as many findings carry a test, so halts are not comparable with 4 of 14 earlier reports
TRIAGE | Unnamed 9th divergence: gamma 0.41 versus 0.30 | severity=NON_CRITICAL | escalate=NONE | why=September runs on _memory.py used 0.30; B20 inherits the runner default 0.41
TRIAGE | Stored tests re-run outside the kernel fence | severity=NON_CRITICAL | escalate=NONE | why=UNTESTED: reverify_falsifier runs reviewer code with runner rights, guarded by a scan and an observer only
TRIAGE | HIL word just before a failed end does not open G6 | severity=NON_CRITICAL | escalate=NONE | why=UNTESTED reading: heard is set only in the post-run wait, which errs toward holding
TRIAGE | JOB primes the orchestrator to discount alerts | severity=NON_CRITICAL | escalate=NONE | why=an unmeasured prior that most watch lines are the harness doing its work leans toward GO ON
TRIAGE | Brief misdescribes 2 of 5 call kinds as composer cdsfl | severity=NON_CRITICAL | escalate=NONE | why=_ask_claude and under_cdsfl send the 2 raw CDSFL files; the condition holds, the description does not

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 151 recorded tool call(s).

<!-- verbatim-begin: fable (panel blind_the_orchestrator_run_under_cdsfl_2026-12-25) -->

## Verdict

Paths are relative to my copy, `/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel_62tmwa0l/repo`. `$E` is `experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25`, which also holds the dispatched versions as `*_as_dispatched.*.txt`.

- **A — REPAIRED BY ME** (a parked fault; take it or ticket it). `python3 $E/A_guard_by_hand.py $E/runner_core_as_dispatched.py.txt` gives `39 passed, 2 failed, 1 left out`; with no argument `41 passed, 0 failed, 1 left out`.
- **B — REPAIRED BY ME.** `python3 $E/B_conduct_orders.py $E/cy_actuator_as_dispatched.py.txt` gives `{"order1": true, "order2": true}` (true means falsified); with no argument both are false.
- **C — SOUND on "nothing else"; BROKEN on the word "full"** (words repaired, code untouched). `CDSFL_UNDER_PYTEST=1 python3 -c "import sys;sys.path[:0]=['.','bench'];from bench.tools.sim_dispatch_shim import R;[print(s,len(R._compose_for_model(s,'cdsfl','statistics').rendered_text)) for s in ('CC2','Fable','ChatGPT','Gemini','Codex','DeepSeek')]"` gives 41202, 41202, 40760, 40760, 38760, 36760.
- **D — REPAIRED BY ME.** `python3 $E/D_orchestrator_fence.py $E/orchestrator_sim_as_dispatched.py.txt` gives `FALSIFIED: the orchestrator can write into the copy the reviewers are handed`; with no argument `held`.
- **E — REPAIRED BY ME.** `python3 $E/E_wrapper_by_hand.py test_every_start_says_which_commit_it_ran_on` gives `1 passed, 0 failed`; with the dispatched wrapper in place it fails on a missing `legs.jsonl`.
- **F — BROKEN at (7), and the list of differences is incomplete; nothing in code to repair.** `python3 $E/F_reply_durations.py` gives `over 3,600 s: 0 of 174, Wilson 95% [0.0000, 0.0216]`.

## Findings

Severity is the panel's 2-level software triage level; I scored no numeric vector. Every falsifier below was run on the dispatched file and on the repaired file.

**1. The orchestrator is told what the experiment hopes to see of it.** `UNINTERPRETABLE`. Severity (CRITICAL, software triage).
- **Where:** `bench/tools/orchestrator_sim.py`, `_turn`.
- **Derivation:** the start script passes every setting whose key does not begin with `_` and requires `hil_interaction`. `_turn` printed all of it into every brief. Its `purpose_of_the_experiment` reads "To see how the orchestrator behaves and whether it can see a run through mostly unsupervised, with little help from the human in the loop."
- **Consequence:** how little it asks of the HIL is then no finding about it, and this cannot be undone after the run. That the line changes its behaviour is [SPECULATIVE]; that it was shown is measured.
- **Falsifier:** `python3 $E/BD_orchestrator_tests_by_hand.py $E/orchestrator_sim_as_dispatched.py.txt` gives `FAILED test_it_is_not_told_what_the_experiment_hopes_to_see … 0 passed, 2 failed`; repaired `2 passed, 0 failed`.
- **Fix:** only that 1 line is left out of the brief. The other 2 lines of `hil_interaction` and every other setting are shown as before; `began_with.json` and the pause records still hold it.
- **P-pass:** the wrapper test that reads `turn["settings"]` still passes. The role text "as far as you can without help" is untouched.
- **Repaired file:** `bench/tools/orchestrator_sim.py`; test in `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py`.

**2. A word of the HIL written in the wait after a leg ends is read and does not open the run.** `UNINTERPRETABLE` (worst case `BLOCKS-B20`). Severity (NON_CRITICAL, software triage).
- **Where:** `bench/tools/cy_actuator_2026-11-03.py`, `conduct`.
- **Derivation:** after a leg ends, `conduct` waits in `settled_pulse` for up to `PULSE_STALE_SECONDS = 180` s. The turn about the end shows the orchestrator every word not yet shown, but as dispatched it was told "carried on only after the HIL has answered you" and `heard` started False.
- **Trace:** leg exits 1, the HIL writes during the wait, the orchestrator reads it and says GO ON, nothing starts. The run stands until a second word or `hil_s` (6 h), then ends.
- **Consequence:** the count of HIL words, which is what B20 measures, grows by 1 by construction, and a GO ON is on record that was not carried out.
- **Falsifier (dispatched):** `exit code 1 | legs started 1 | turns 2 … said GO ON after reading it; carried on: False -> FALSIFIED`.
- **Falsifier (repaired):** `exit code 0 | legs started 2 | turns 3 … carried on: True -> held`.
- **Fix:** the number of words is taken when the leg has ended; a word since then counts as heard and the end turn is told `STANDS`.
- **P-pass:** a word written while the leg still ran does not open it (`test_a_word_written_before_the_end_does_not_open_it`), and both cases of `test_only_the_human_opens_a_run_that_failed_or_was_ended` pass.
- **Repaired file:** `bench/tools/cy_actuator_2026-11-03.py`.

**3. Before the first checkpoint the orchestrator is told that HOLD "ends it at its last checkpoint".** `UNINTERPRETABLE`. Severity (NON_CRITICAL, software triage).
- **Where:** same file, `conduct`, constant `ALIVE`.
- **Falsifier (dispatched):** `legs [[], ['--resume']] | checkpoint.json there: False … told: GO ON leaves the run alone; HOLD ends it at its last checkpoint … -> FALSIFIED`.
- **Consequence:** a HOLD in round 0 loses everything answered so far, and the orchestrator decided it on a false statement of the cost.
- **Fix:** while no `checkpoint.json` exists it is told `NOTHING_SAVED`: "HOLD ends it, and it has saved no checkpoint yet: it could not be carried on, the HIL would have to start it anew…".
- **Falsifier (repaired):** `-> held: it was told what HOLD costs before a checkpoint exists`.
- **Not repaired:** the carry-on after such a HOLD is still started with `--resume` and refused with exit 2. That is loud and lands with the human (parked as P3).

**4. A program the watch ends for memory does not wake the orchestrator.** `UNINTERPRETABLE`. Severity (NON_CRITICAL, software triage).
- **Where:** same file, `ALERTS`.
- **Derivation:** since 2026-12-23 `end_a_runaway` in `scripts/cy_watchdog_2026-10-02.py` kills a seat's program over the limit and writes `MEMORY: ended pid …`. `ALERTS` named 6 kinds and its comment names 4 as "all is well"; `MEMORY` was in neither.
- **Consequence:** on an 8 GiB machine the watch can act on the run without the orchestrator being shown it, which biases "faults it noticed before the HIL did".
- **Falsifier:** `python3 $E/B_guard_by_hand.py $E/cy_actuator_as_dispatched.py.txt` gives `FAILED test_a_program_the_watch_ended_for_memory_wakes_it` and `9 passed, 3 failed` (the 3 new tests); repaired `12 passed, 0 failed`.
- **Fix:** 1 word in the pattern. Alerts still wake it only every `alerts_s = 600` s.

**5. The orchestrator's fence leaves the staged copy under review writable.** `UNINTERPRETABLE` (low probability). Severity (NON_CRITICAL, software triage).
- **Where:** `bench/tools/orchestrator_sim.py`, `_turn`, the call of `panel_sandbox.confine`.
- **Derivation:** the reviewers' fence (`sim_dispatch_shim._fenced`) closes `R._staged_root()`; the orchestrator's closed only the run tree and the `--keep-off` trees.
- **Falsifier (dispatched):** `closed to the orchestrator: [<repo>, '/the/project']`, `the copies under review are staged below: /Users/georgejackson/CDSFL_review_targets`, `FALSIFIED`.
- **Falsifier (repaired):** the staged root is in the list, `held`.
- **Limit:** the falsifier reads the list handed to `confine`. I started no fenced program, so the kernel's refusal itself is UNTESTED.
- **Repaired file:** `bench/tools/orchestrator_sim.py`; test `test_the_copy_under_review_is_closed_to_it_as_well`.

**6. Nothing records which commit each start of the run ran on.** `UNINTERPRETABLE`. Severity (NON_CRITICAL, software triage).
- **Where:** `bench/tools/run_simulated_experiment_sandboxed.sh`, the `if [ -n "$FOLDER" ]` block.
- **Derivation:** his instruction "pause and fix the issues in place and then resume" makes a 2nd start on another commit the expected case. Neither the folder nor the report said which rounds each commit judged.
- **Falsifier (dispatched):** `FileNotFoundError: …/project/bench/logs/r/legs.jsonl`, `0 passed, 1 failed`.
- **Falsifier (repaired):** `5 passed, 0 failed` (the 4 existing tests of the class and the new one), with the real wrapper and real supervisor in the guard file's tiny throwaway git project.
- **Fix:** 1 row per start in `legs.jsonl`: time, leg, commit, rounds judged before, short hashes of the commits since the leg before. A failure to write it prints a WARNING and does not stop the start.
- **P-pass:** my first version stored commit subjects. A subject can match 2 `SUSPECT_PATTERNS` of `bench/key_access_forensics.py` (run: 3 patterns match with subjects, only the `LIST_LITERAL` helper with hashes), so hashes only.
- **Read, not executed:** the run program accepts an existing folder at a fresh start (`logs.mkdir(parents=True, exist_ok=True)`).
- **Repaired file:** the wrapper; test in `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`.

**7. Tests that stand together below the last finding: one is handed to the wrong finding.** `NEITHER-PARK-IT`. Severity (NON_CRITICAL, software triage).
- **Where:** `bench/runner_core.py`, `_tests_by_place`.
- **Falsifier (dispatched):** `python3 $E/A_attacks.py` on the dispatched reader gives `1 appendix, bare labels: F001 old=F001 new=- | F002 old=- new=F001`, and the same with `FALSIFIER for F001:`.
- **Falsifier (repaired):** both `new=-`. The test is lost, which is seen, instead of judging the wrong finding, which is not.
- **Frequency:** 0 of 1,984 archived replies have this layout, Wilson 95% [0.0000, 0.0019]; among stand-ins 0 of 504, [0.0000, 0.0076].
- **Cost of the repair on the archive:** `1984 replies with a label and a finding, 4500 findings, 2142 with a test since the repair / findings whose test the repair changes: 0`. `--judged` gives the brief's figures before and after it (simulated 119/121, live 38/38).
- **Why parked:** nothing archived needs it. But pattern `cdsfl` is new, so the archive is another population; the after-run check is `$E/A_archive_scan.py` over B20's replies.
- **Repaired file:** `bench/runner_core.py`; tests in `bench/tests/test_falsifier_described_block_2026-09-09.py`.

**8. γ's threshold was fitted on findings judged under the old reader.** `NEITHER-PARK-IT`: tell him, change nothing. Severity (NON_CRITICAL, software triage).
- **Where:** `bench/reference_runner_v3.py`, `gamma_alt_threshold = 0.41`.
- **Derivation (read, UNTESTED by a run):** 0.41 was fitted on 30 live gate-fire points whose verdicts came from the old reader (live 17/24 right then, 38/38 now). The new reader gives many more findings a test, so the settled critical series γ is computed from changes.
- **Count not in a kept output file:** stand-in findings holding a test, 557 before and 1,011 of 1,108 now.
- **Consequence:** B20's end round is not comparable with the 8 earlier runs through γ. Fewer criticals without a test should also make the irreducible-queue halt, which ended 2 of those 8, rarer.

**9. "Full" is true of the core text only.** `NEITHER-PARK-IT`; if "full" is read to include the pattern and the operational text, the tag is `BLOCKS-B20`. Severity (NON_CRITICAL, software triage).
- **Where:** `bench/reference_runner_v3.py:14316`, `_compose_for_model(base_model_label(mc.label), …).rendered_text`.
- **Measured for `cdsfl`:**

| Seat | Characters | Pattern layers present |
|---|---|---|
| CC2, Fable | 41,202 | all, uncut |
| ChatGPT, Gemini | 40,760 | cut inside the 1st layer; the other 2 missing |
| Codex | 38,760 | none |
| DeepSeek | 36,760 | none |

- **Also measured:** for Codex and DeepSeek `four_layer` gives the same lengths and the same layer flags. None of the 6 gets the operational text; the orchestrator, the short calls and the immune calls do.
- **Read:** 1 sentence of the withdrawn layer still stands in every round's task text (`reference_runner_v3.py:20559`): "State premises explicitly, derive conclusion through concrete evidence."
- **No other route found:** the shim replaces the 3 dispatch seams and `_ask_claude` is the only Claude start in `immune_agents.py`.
- **Fix (words only):** `_system_prompt` in `experimental_notes/data/b20_settings_proposal_memory.json` now says all of this; runner-facing keys unchanged (checked: `True`). `b20_run_settings.json` is not in my copy; the sentence belongs there too.

**10. 5,400 s has no reason beside it, and which model answers each seat is not said.** `NEITHER-PARK-IT`. Severity (NON_CRITICAL, software triage).
- **Where:** `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh` (`TIMEOUT=5400`); settings keys `_time_limit`, `_seats`.
- **Measured:** `13 run folders, 174 replies with a duration … median 313.1 s | 95th of 100 996.9 s | longest 1561.7 s | over 900 s: 10 | over 3,600 s: 0 of 174`.
- **Read:** with `STALL_ATTEMPTS = 3` a hanging seat holds a round 4.5 h instead of 3 h.
- **Not said beside the settings:** `_seats` says "6, as in the earlier runs" and is silent that since 2026-10-07 the seats are answered by `DEFAULT_LADDER` (3 by `claude-opus-4-8`, 1 by `opus`, 2 by `fable`). POST now gates the start, where the run of 2 November passed `--ignore-post`.

**Parked, all `NEITHER-PARK-IT`, all (NON_CRITICAL, software triage):**
- **P1.** The reader loses a right test when a heading, a quoted `FINDING:` line or an envelope inside a finding names another id (`A_attacks.py` cases 4, 6, 8: `old=F001 new=-`), or when `GEMSIM_` is not stripped.
- **P2.** `F201` and `F201_B` are parsed as 1 id (case 5).
- **P3.** `--resume` after a HOLD with no checkpoint is refused with exit 2.
- **P4.** A broken line in `hil.jsonl` or `decisions.jsonl` raises in `conduct` outside its `try` (read, UNTESTED).
- **P5.** The start script's outer watch is armed on the home folder, which stays empty until the copy comes home, so its heartbeats say 0 rounds throughout (read, UNTESTED).
- **P6.** `end_run` cannot see a program whose parent has gone (read; `ps` is refused in my fence, UNTESTED).
- **P7.** A running leg's checkpoint lives only under `$TMPDIR` until it comes home (UNTESTED).

**Retracted after checking:**
- A POST failure on "capability ladder climbs" was my own call with bare seat names. With the names the run program passes it is `8 of 8 checks passed`, the route probe not consulted.
- A resume does not reset folded repairs: they fold only at the close.
- D(b): importing `bench.dm._memory` and a save/load round trip made `0` openings the fence would refuse.

## Disagreement

### WHERE I DISAGREE

- **With the brief's framing of B20 as able to show "mostly unsupervised" as built (strongest).** The measured model was told that hoped result at the top of every turn (finding 1). The regime "fix only what stops or blinds the run" does not name confounds that cannot be repaired afterwards; this is one.
- **With the settings' sentence that the change of pattern is how the reviewers run "under the full CDSFL system prompt".** It reaches 2 reviewers whole, 2 in part and 2 not at all, and no reviewer has the operational text. Two of his instructions pull apart here ("full" against "as our other experiments have run"). I kept the earlier method and made the sentence true.
- **With the brief's statement that the copy under review is closed to the stand-ins.** It was closed to 6 of the 7.
- **With `_status`: "each difference that is left has its reason beside it".** 5,400 s has none, and the seat models are not mentioned.
- **With reading A's 119/121 as covering wrong assignments.** The figure is right and reproduces, but a lost test and a test handed to the wrong finding are different errors. In 1 layout the new reader makes the second where the old one, by position, was right.

## What would refute me

1. **Finding 1:** a `turn_001_brief.md` from a start by the dispatched start script that lacks "mostly unsupervised". As to consequence: a paired run with and without the line showing the same rate of HOLD and of words for the HIL.
2. **Finding 2:** the dispatched `conduct` starting a 2nd leg after GO ON when the HIL's only word falls between the leg's end and the end turn. Mine shows `legs started 1`.
3. **Finding 9:** the `--system-prompt` of a Codex-SIM findings call in a real run containing "Find-Follow-Analyse". I measured the composer and read the call site; I did not capture a live seat command.

For finding 7: any B20 reply of the appendix layout un-parks it; any archived finding whose right test the repair removes refutes the repair (0 of 4,500 found).

## Before B20

Take the repairs in `orchestrator_sim.py`, `cy_actuator_2026-11-03.py` and the wrapper, copy the `_system_prompt` sentence into `b20_run_settings.json`, and give 5,400 s a reason or go back to 3,600 s; nothing else I found stops the run.

## Not reached

- **What I did run, and where:** no pytest, no board, no Claude program. The wrapper and the supervisor ran only inside the guard file's throwaway git project with a made-up launcher and orchestrator. `conduct` ran in-process against a scripted orchestrator in temp folders.
- **`end_run`, `_living`, `started`:** not executed; `ps` is refused inside my fence. B(b) is reading only.
- **A real fenced start and the hard-link route past the fence:** UNTESTED.
- **POST's route probe:** not run, as it would start Claude. Whether the route is authenticated on his machine is [VERIFY:current].
- **`test_the_script_counts_a_known_case_rightly`:** left out; it needs pytest's captured output.
- **Reply durations:** an earlier inline count over a wider set gave 199 replies, longest 1,869.6 s, 0 over 3,600 s. Only the 174-reply script is kept.
- **Not measured:** round time or memory under the new reader; a re-fit of γ.
- **Mutants:** none beyond dispatched against repaired.
- **"Only with time left":** only two parts done — POST with B20's seat names, and the new record against the forensic patterns.
- **Wolfram:** used once, to cross-check Wilson intervals already computed with statsmodels and SciPy (which agree to 1e-9). Wolfram Language (local Wolfram Engine, via wolframscript) returned {0, 0.00756} for 0 of 504 and {0, 0.00193} for 0 of 1,984. 0 of 174 was not sent to it.

**Fingerprints of delivered files (sha256, first 16):**

| File | Fingerprint |
|---|---|
| `bench/runner_core.py` | `266c8d6660307bed` |
| `bench/tools/orchestrator_sim.py` | `1f6d9103cfa253d3` |
| `bench/tools/cy_actuator_2026-11-03.py` | `907d952b36c7cfa5` |
| `bench/tools/run_simulated_experiment_sandboxed.sh` | `2b08acc396ccd6d2` |
| `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `4ee4dd2db172347d` |
| `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py` | `0738c0834cdcb6b9` |
| `bench/tests/test_falsifier_described_block_2026-09-09.py` | `fa2c230cd6726926` |
| `experimental_notes/data/b20_settings_proposal_memory.json` | `db3a375b62f6b457` |

On finding 9 I hesitated over `escalate`: it concerns his own word "full". I wrote NONE because the settings sentence now tells him and nothing is asked of him.

TRIAGE | Orchestrator is told the hoped-for result in every brief | severity=CRITICAL | escalate=NONE | why=the measured model is shown "mostly unsupervised" each turn; the confound cannot be removed after the run; 1 line left out, tested
TRIAGE | HIL word in the wait after a leg ends does not open the run | severity=NON_CRITICAL | escalate=NONE | why=GO ON is said and nothing starts; costs a 2nd HIL word or 6 h and inflates the measured count; repaired and tested
TRIAGE | HOLD before the first checkpoint is described falsely | severity=NON_CRITICAL | escalate=NONE | why=orchestrator decides on a false cost and round 0 is lost; now told nothing is saved; repaired and tested
TRIAGE | MEMORY line of the watch does not wake the orchestrator | severity=NON_CRITICAL | escalate=NONE | why=watch kills a seat's program unseen by the orchestrator on an 8 GiB machine; 1 word added to ALERTS with a test
TRIAGE | Orchestrator fence leaves the staged copy under review writable | severity=NON_CRITICAL | escalate=NONE | why=6 of 7 stand-ins were closed off from it; staged root added to the closed trees; low probability; tested
TRIAGE | No record of which commit each start ran on | severity=NON_CRITICAL | escalate=NONE | why=fix-in-place-and-resume mixes 2 code states in 1 run; legs.jsonl added by the wrapper; tested in a throwaway project
TRIAGE | Appendix layout hands a test to the wrong finding | severity=NON_CRITICAL | escalate=NONE | why=0 of 1,984 archived replies have the layout; repair withholds the test and changes 0 of 4,500 archived findings; may be ticketed
TRIAGE | Gamma threshold 0.41 was fitted under the old reader | severity=NON_CRITICAL | escalate=NONE | why=B20's gate is not on the footing of the fit; a sentence for the founder, no code change before the run
TRIAGE | Full CDSFL prompt holds for the core text only | severity=NON_CRITICAL | escalate=NONE | why=4 of 6 reviewers get a cut pattern and none the operational text, as in every earlier run; the settings sentence now says so
TRIAGE | 5,400 s timeout has no reason and seat models are unnamed | severity=NON_CRITICAL | escalate=NONE | why=0 of 174 earlier replies exceeded 3,600 s; the reason or the old value belongs beside the settings
TRIAGE | P1 reader loses a right test when a heading names another id | severity=NON_CRITICAL | escalate=NONE | why=a visible loss in constructed cases 4, 6 and 8; net effect of the new reader stays strongly positive
TRIAGE | P2 F201 and F201_B parsed as one finding id | severity=NON_CRITICAL | escalate=NONE | why=parser fault that predates this change; not seen to alter a verdict; ticket
TRIAGE | P3 resume after a HOLD without a checkpoint is refused | severity=NON_CRITICAL | escalate=NONE | why=fails loudly with exit 2 and lands with the human; the orchestrator is now warned beforehand
TRIAGE | P4 broken line in hil.jsonl or decisions.jsonl raises in conduct | severity=NON_CRITICAL | escalate=NONE | why=read only and untested; would leave the run without its supervisor; ticket with a test
TRIAGE | P5 outer watch reports 0 rounds during a sandboxed run | severity=NON_CRITICAL | escalate=NONE | why=armed on the home folder, which is empty until copy-home; read only; the HIL should watch the copy's folder
TRIAGE | P6 end_run cannot see a program whose parent has gone | severity=NON_CRITICAL | escalate=NONE | why=read only; ps is refused in the seat's fence so it was not executed; ticket
TRIAGE | P7 running leg's checkpoint lives only under TMPDIR | severity=NON_CRITICAL | escalate=NONE | why=untested concern that a restart may clear it before it comes home; ticket

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/blind_the_orchestrator_run_under_cdsfl_2026-12-25/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
