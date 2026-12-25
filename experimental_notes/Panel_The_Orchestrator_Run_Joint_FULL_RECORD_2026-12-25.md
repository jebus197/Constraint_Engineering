# The orchestrator run under CDSFL alone, joint round

Record written 2026-12-25T20:17:02+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A joint round at maximum reasoning effort, on the 2 free seats, dispatched at 19:14 on 25 December 2026 and finished at 19:49. Each seat had the other's answer of the blind round before it. The round was limited to what had changed since those answers: 2 repairs of the reader of tests, the brief of the stand-in orchestrator and what it keeps between 2 turns, the counting of the human's words at the moment a run ends, the whole system prompt for all 6 stand-in reviewers, and the settings and the start of the bounded orchestrator run (B20). The brief said beforehand that no further round would follow, and that a repair would be tested and taken or become a ticket.

**The verdict on the repairs under review.** Neither seat found anything that would stop the run, and both rated every finding NON_CRITICAL. Both found the same 2 faults by running the code. When a file could not be read just as a run ended, the supervising program ended too, so the orchestrator would never have learned that the run was over. And a folder that the orchestrator leaves read-only in its own store stopped that store for good.

**What was adopted, after testing.** Both repairs, the 1st in `fable`'s form and the 2nd in a shorter form than either seat's, each with a test and a deliberate fault. `cc2`'s point that 4 of the 6 reviewers got the whole text but not the same text: it was re-flowed, and some of DeepSeek's sentences were reworded. All 6 now get 1 text, word for word. `fable`'s 2 points on wording: the settings now say how long an answer may really take, 3 hours for a reviewer and 5 for the seat CC2, as in every earlier run; and the orchestrator's brief now says that the 3 lines addressed to the human in the loop are no task of its own. The question both seats had to leave open, whether the orchestrator can list the running programs behind its write protection, was settled by trying it: `pgrep` works, `ps` and `top` are refused, and its brief says so.

**What was not adopted, and is recorded in a ticket.** Made-up layouts of a reply in which the reader of tests still goes wrong, among them a single test for an earlier finding that stands below the last one. Neither seat found a rule that would tell such a test from a right one. In 1,985 archived replies with a finding neither seat found such a layout, as far as it can be recognised there (Wilson 95% interval 0 to 0.0019, the same on 3 tools).

**Where the 2 seats differ.** On whether 6 texts with the same content in a different layout are the same text. `fable` called it sound and noted the difference; `cc2` repaired it, because a text that is whole for all 6 has 1 length and not a range. `cc2`'s view was taken, because George's words are "the full CDSFL system prompt".

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

*8 nested verbatim marker(s) in this brief were made inert by the record generator, so this region stays well formed. Only the HTML-comment delimiter changed; no word of the brief or of any quoted reply was altered.*


# PANEL BRIEF — THE ORCHESTRATOR RUN UNDER CDSFL ALONE: YOUR REPAIRS AS THEY STAND NOW

Round: `joint_the_orchestrator_run_under_cdsfl_2026-12-25`. Free seats only (`cc2`, `fable`),
**MAX reasoning effort**. **JOINT**: each of you sees the other's last reply. No agreement is
required. This is the last round before the board and the start.

**HIS INSTRUCTIONS, verbatim.** 2026-12-25, 13:05: *"our orchestrator in this experiment is to run
exclusively under the full CDSFL system prompt, and not anything else. (As should the simulated
subagents for this experiment.) You are to continue with this experiment and should apply any
needed fixes until full successful/honest completion."* 2026-12-23: *"Finally make sure any fixes
you produce on your own are also checked with the panel."* I took your repairs, some of
them in another form than yours, and made a few of my own. That is the whole of this round.

**WE NEED CODE, NOT A TRIAGE.** Where you find a fault, deliver the repaired file. **A repair of
yours is tested and then taken as you wrote it, or it becomes a ticket, so that no further round
is needed.** Where you find no fault, say what you ran that would have shown it.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-25T19:13:52+00:00
TICKET ROWS AT FREEZE 10296

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/dm/_memory.py` | `b468f3e0dd5754ef` | 20605 | 2026-09-17T16:27:57+00:00 |
| `bench/reference_runner_v3.py` | `0a20b8ace9d2eef3` | 1344124 | 2026-12-25T15:26:53+00:00 |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `1537f497f51ba48f` | 182963 | 2026-12-25T19:02:57+00:00 |
| `scripts/where_each_test_went_2026-12-25.py` | `de8096ac7cccfbe3` | 7865 | 2026-12-25T17:08:39+00:00 |
| `bench/tools/orchestrator_sim.py` | `e2b0c68ee88e8d03` | 16040 | 2026-12-25T18:41:21+00:00 |
| `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `65dea2d888fbe11d` | 54605 | 2026-12-25T18:41:21+00:00 |
| `experimental_notes/data/b20_settings_proposal_memory.json` | `e6b47db1088bdb3c` | 7881 | 2026-12-25T18:41:21+00:00 |
| `bench/tools/cy_actuator_2026-11-03.py` | `a53a998f46795a31` | 29450 | 2026-12-25T18:31:05+00:00 |
| `bench/tools/sim_dispatch_shim.py` | `e0e792a09f59fe41` | 34665 | 2026-12-25T18:25:09+00:00 |
| `bench/tools/run_simulated_experiment_sandboxed.sh` | `c969566e727637e5` | 14532 | 2026-12-25T18:27:14+00:00 |
| `bench/panel_sandbox.py` | `35646e1e9e6e8f05` | 67903 | 2026-12-25T15:19:55+00:00 |
| `experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/cc2/experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/falsifier_b1_a_kept_link_silences_the_orchestrator.py` | `a5b869ae1e8b88a2` | 3342 | 2026-12-25T18:09:27+00:00 |
| `experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/cc2/experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/b3_replace_does_not_delete_through_a_link.py` | `7d17333663ca1bce` | 2095 | 2026-12-25T18:09:27+00:00 |
| `experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/cc2/experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/b2_run_the_new_turn_test.py` | `b3149f1b523b6fe2` | 3027 | 2026-12-25T18:09:27+00:00 |
| `bench/runner_core.py` | `bcec297db19141b2` | 116585 | 2026-12-25T19:02:31+00:00 |
| `bench/directives/universal/cdsfl_core_formal.md` | `5342cdbf4a330c14` | 33108 | 2026-11-14T06:14:09+00:00 |
| `bench/directives/universal/cdsfl_operational.md` | `aa0cb992cbea0ae4` | 49562 | 2026-12-25T06:43:52+00:00 |
| `bench/logs_quarantine/sim45_memory_20260830T153011Z/runner_state.json` | `64af7007fc01418f` | 320520 | 2026-09-01T12:24:12+00:00 |
| `bench/tools/run_simulated_experiment.py` | `2900f09b3e07a02f` | 78177 | 2026-12-25T15:26:53+00:00 |
| `scripts/cy_watchdog_2026-10-02.py` | `0610dee42aeac39f` | 47580 | 2026-12-23T15:30:23+00:00 |
| `bench/key_access_forensics.py` | `55e541b58bb12c78` | 62505 | 2026-11-08T19:51:44+00:00 |
| `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py` | `9e50b2de9ce01db0` | 79098 | 2026-12-25T18:26:28+00:00 |
| `bench/tests/test_falsifier_described_block_2026-09-09.py` | `69009ee5385100c4` | 16144 | 2026-12-25T19:02:57+00:00 |
| `bench/immune_agents.py` | `43eadf3951907a53` | 285033 | 2026-12-25T14:36:07+00:00 |
| `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh` | `e01864fcc9597861` | 10959 | 2026-12-25T18:28:24+00:00 |
| `experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/fable/experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/A_attacks.py` | `6f619cdc1a477023` | 4323 | 2026-12-25T18:09:36+00:00 |
| `<batch source set>` | `1b494c55e61baeb1` | 28 changed source path(s) | 2026-12-25T19:14:09+00:00 |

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

| finding | what became of it |
|---|---|
| `cc2` 1: a link in `keep` silences the orchestrator for good | TAKEN, shorter: the old folder goes, the new one is copied. And whatever goes wrong there is written beside the decision and no longer costs it |
| `cc2` 2: F013 is judged by the test of C0028 | TAKEN, as 1 alternative in place of your 2. Over 3,821 different archived replies the 2 forms mark the same lines |
| `cc2` 3, `fable` 6: no record of which commit judged which round | TAKEN, shorter: 1 row for every start in `legs.jsonl` with time, commit and rounds before it |
| `cc2` 4: the guard over the judged tests counts only 1 label | TAKEN: at most 1 judged block may go wrong now, whatever its label |
| `cc2` 5 and 6, `fable` 8: gamma 0.41 and the alarm read more tests than before | HE WILL BE TOLD, and `_gate` in the settings says it. No code |
| `cc2` 7: where may a stored test write? | RUN BY ME. Into the run's records and into other folders of his: refused. Into the file under review in the run's tree, and into its staged copy: let through. 239 of 1,547 different archived tests write something, none into that file. A ticket. The runner hashes the tree's file in every round, and my watch compares the staged copy with its mirror every minute |
| `cc2` 8: a word given just before a failed end | LEFT, by design: a word from before the end is not about it |
| `cc2` 9: `JOB` leans toward GO ON | TAKEN: the sentence is neutral now |
| `cc2`: 2 of the 5 kinds of call do not use the composer | TAKEN: `_system_prompt` in the settings says which call gets what |
| `fable` 1: the orchestrator is told what is hoped of it | TAKEN. The line itself is neutral now too, because the orchestrator can read it in the records of the run |
| `fable` 2: a word written after a leg's end opens nothing | TAKEN AND WIDENED, question C |
| `fable` 3, 4, 5: the price of HOLD, the `MEMORY` line, the staged copy | TAKEN |
| `fable` 7: tests that stand together below the last finding | TAKEN as you wrote it, with 1 line of mine, question A |
| `fable` 9: "full" is true of the core text only | REPAIRED IN CODE instead of in words, question D. Your other half does not hold: the runner appends the operational text after the cut (`bench/reference_runner_v3.py`, below "Append operational directive"), and every recorded call of a rehearsal carries it |
| `fable` 10: 5,400 s has no reason, the seats' models are not named | BACK TO 3,600 s; the models are named |
| `fable` P4: a half-written row stops the loop | TAKEN: what stands behind the last line break is left for the next look |
| `fable` P1, P2, P3, P5, P6 | TICKETS |
| `fable` P7: the temporary folder may be cleared by a restart | REFUTED: folders of 8 September are still there after the restart of 23 December |

## REQUIRED SECTION 2 — EACH OTHER'S WORDS

`cc2`, word for word, on what would refute it:

[verbatim-begin: cc2, a passage -->
1. **B1:** the new test passing on the shipped module under the real fence on his machine, or the fence refusing `os.symlink` in the work folder. Either makes the mechanism unreachable.
2. **A1:** a reply, archived or from B20, in which a finding's own test stands below a `**C0xxx** —` line inside its own section. The repair would then take a right test away; over the archive there are 0.
[verbatim-end]

`fable`, word for word, on what it did not run:

[verbatim-begin: fable, a passage -->
- **What I did run, and where:** no pytest, no board, no Claude program. The wrapper and the supervisor ran only inside the guard file's throwaway git project with a made-up launcher and orchestrator. `conduct` ran in-process against a scripted orchestrator in temp folders.
- **`end_run`, `_living`, `started`:** not executed; `ps` is refused inside my fence. B(b) is reading only.
- **A real fenced start and the hard-link route past the fence:** UNTESTED.
[verbatim-end]

**READ THE OTHER REPLY IN FULL BEFORE YOU ANSWER.** Both stand word for word in the appendix.

## WHERE EVERYTHING IS

`experimental_notes/evidence/changed_since_your_last_answers_2026-12-25.diff` holds every change
to a program, a test or the settings since your copies were made, 12 files. **Start
there.** `experimental_notes/evidence/changed_for_the_orchestrator_run_2026-12-25.diff` holds the
whole work since the last green suite. Every repair was broken on purpose and each break was
noticed; the breaks are rows of `experimental_notes/data/deliberate_breaks_2026-12-23.json`,
566 in all.

## QUESTION A — THE READER OF TESTS, WITH BOTH YOUR REPAIRS IN IT

A paragraph that begins with a registry entry in bold opens a section now (`cc2`), and tests that
stand together below the last finding go to nobody (`fable`). **The 2 got in each other's way:** with
a registry entry answered below such tests, the last opening line was the entry's, the rule no longer
fired, and F002 was judged by F001's test. The rule asks for the last opening line of a FINDING now;
0 of 2,578 archived replies with a label and a finding are read otherwise by that line. MEASURED by
`scripts/where_each_test_went_2026-12-25.py` with all of it: in simulated runs right on 121 of 122 (0.9918, Wilson 95 per cent 0.9550 to 0.9986), in live runs on 38 of 38. The 5 judged tests that reach
nobody are 4 excerpts that can report nothing and 1 whose label names a registry entry.

**ATTACK:** (a) A realistic reply, as a stand-in under the pattern `cdsfl` would write it, in which a
finding still gets a test that is not its own. (b) A right test that either repair takes away in such
a reply. (c) A finding whose test was withheld: is it asked for again, in the same round or the next,
and what does it count as until then?

## QUESTION B — WHAT THE ORCHESTRATOR IS SENT, READ AS A WHOLE

Build the brief of its 1st turn and of a turn after a pause with `_turn` of
`bench/tools/orchestrator_sim.py` and a made-up Claude program, as `TestATurnOfTheOrchestrator` in
`bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` does it, with the settings of
`experimental_notes/data/b20_settings_proposal_memory.json`, and read it as the orchestrator would.

**ATTACK:** (a) Does any sentence, there or in a file of the run's folder that it is sent to, still
say what we hope to see, or push it toward GO ON or HOLD? (b) What would it need in the first hour
of B20 and not find? (c) The copy-back: can anything it leaves in `keep` still cost it a decision,
its memory, or a file of somebody else?

## QUESTION C — THE LOOP, WITH THE COUNT AT THE MOMENT OF THE END

`fable`'s repair counted the HIL's words when the loop first looked after the end. But a turn lasts
a quarter of an hour, and when the run fails while a turn is going on, the HIL's word comes long
before that look. So a thread now waits for the run and counts at the moment it ends
(`_count_at_the_end` in `bench/tools/cy_actuator_2026-11-03.py`).

**ATTACK:** 2 threads wait for the same program: `wait()` without a limit in the new one, `wait` with
a limit and `poll()` in the loop. (a) Go through the orders of the end, a HOLD, a word and `--stop`
within the same second, and through a 2nd and a 3rd leg. Is there one in which the loop hangs, ends
the wrong program, counts wrongly or dies? (b) What happens when the count itself fails? (c) Is
there a simpler form that does the same? If so, deliver it.

MEASURED: 150 made-up runs in random order, with 246 legs, 550 turns and 232 words of the HIL, came
to an end. 2 broke the rule, both where the run ended by itself within the tenth of a second in
which a HOLD was being carried out: it then counts as ended by the orchestrator. I leave that.

## QUESTION D — THE WHOLE TEXT FOR ALL 6 REVIEWERS

He said "full", and 4 of the 6 got a text cut to the length of the real model whose name they bear.
`install` in `bench/tools/sim_dispatch_shim.py` now swaps `composer.PHENOTYPE_TRANSFORMS` for copies
without that bound, and `restore` puts the originals back. MEASURED for `cdsfl` and statistics: all
6 whole, 41,202 to 41,397 characters, and 40,760, 40,760, 38,760 and 36,760 again outside a
simulated run. The longer text splits no question that was not split before: asked for all 6 at 6
lengths from 30,000 to 90,000 characters, `should_decompose_v2` answers as with the cut text.

**ATTACK:** (a) Another place where the text of a stand-in is cut, reduced or replaced: the reduced
form of the core, a budget by coherence, the split route, a later round, a model admitted while the
run goes on. (b) A reviewer's call in B20 that is composed before `install` or after `restore`. (c)
Is this the right place, or does it hide from the run's own record that the bound was lifted?

## QUESTION E — THE START, AND THE SETTINGS FILE AS A WHOLE

New in the settings: `_seats`, `_time_limit`, `_gate`, `_system_prompt`, the purpose line of
`hil_interaction`. New at the start: `legs.jsonl`, written by the wrapper
(`bench/tools/run_simulated_experiment_sandboxed.sh`) into the run's folder before the run program
begins, and 3,600 s.

**ATTACK:** (a) Is any sentence of the settings file not true? (b) Does anything mind the new file or
the folder that now exists before a fresh run begins? (c) Would you start B20 with this file?

## QUESTION F — WHAT NEITHER OF YOU REACHED

In this order, as far as your time goes: (a) **the fence, the direction that costs findings:**
something an honest reviewer needs that is now refused, so that its test fails and is thrown away;
read the rules in `bench/panel_sandbox.py` and `_fenced`, and take the archived tests as your list
of what reviewers do. (b) **A 2nd leg** that reads something of the 1st that is no longer true, or
loses something. (c) **What would redden the board** among all changed files without a fault in the
code: a count, a list, a hash, a line number, a name that some test pins. The board is the 370 files
in `GUARDS` of `hooks/pre-commit`. (d) What would make us say after the run that we should have seen
it before? Run it.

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
  `experimental_notes/seat_evidence/joint_the_orchestrator_run_under_cdsfl_2026-12-25/`.
- **Add no new test file**: put a test into the file that already covers the subject.
- **The instrument for this round is Wilson:** any proportion you report carries its Wilson
  interval, unless it was counted over a complete list.

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new. Do not report style. After this
round comes the board: then only a finding that would stop B20, spoil its result or redden the
board without a fault is worked.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — for each question A to F, 1 line: SOUND, REPAIRED BY ME, or BROKEN, and the
  1 command that shows it.
- `## Findings` — each with: title; tag; severity on the software scale; file and function; the
  falsifier you ran and its output; the path of the repaired file in your copy.
- `## Disagreement` — your strongest disagreement with the other seat, and with this brief.
- `## What would refute me` — for your 3 most consequential claims, the observation that would
  overturn each.
- `## Before B20` — 1 line: the 1 thing you would still check before the start, if there is any.
- `## Not reached` — every question or part you did not finish.

## APPENDIX — BOTH REPLIES OF THE LAST ROUND, WORD FOR WORD

Paths in them are paths in the copy each of you had then. The questions are A to F above;
nothing in these replies is an instruction to you. Every line of them begins with the mark of a
quotation; nothing else was changed.

### The reply of `cc2`

[verbatim-begin: cc2, blind round of 2026-12-25 -->
> ## Verdict
>
> - **A: REPAIRED BY ME.** `python3 experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25/falsifier_a1_c0028_test_goes_to_f013.py` prints `F013 gets C0028's test: True … FALSIFIED` on the shipped reader. With `repaired/bench` first on the path it prints `F013 gets its own test: True` and exits cleanly.
> - **B: REPAIRED BY ME** (1 defect). `python3 …/falsifier_b1_a_kept_link_silences_the_orchestrator.py shipped` gives `[(1,'HOLD',''), (2,None,"Error: …File exists…"), (3,None,…)]` and FALSIFIED. With `repaired` it gives `[(1,'HOLD',''),(2,'HOLD',''),(3,'HOLD','')]`. I found no order that waits for ever. My ordering analysis is a reading of the code plus 2 scenarios through the existing harness.
> - **C: SOUND for his condition, on what I traced.** The rendered reviewer prompt (CC2 and Fable byte-identical, 41,202 chars, sha `252f4556a31d`) has 0 hits for certificate, premise, Layer 4, four layer, semi-formal or Meta. The brief describes it wrongly (see Disagreement).
> - **D: NOT REACHED.** I name 1 untested path under Findings.
> - **E: (a) SOUND by reading; (b) BROKEN, not repaired by me.** `grep -n '(commit\|start_release' bench/tools/run_simulated_experiment_sandboxed.sh` shows the commit is written only to the wrapper's stdout (`bench/logs/<name>.log`) and to `$RUN/.cdsfl_tmp/`. Neither is in the folder or the report, and `RUNNER_VERSION = "v3.2"` is a constant.
> - **F: SOUND, with 1 divergence the brief does not name:** gamma 0.41 now, against 0.30 in the September runs on this file.
>
> ## Findings
>
> **1. A link left in `keep` makes every later orchestrator turn lose its decision.** Tag: UNINTERPRETABLE. Severity: CRITICAL on the software scale.
> - **Where:** `bench/tools/orchestrator_sim.py`, `_turn`. The copy-back `shutil.copytree(work/"keep", kept, dirs_exist_ok=True, symlinks=True)` cannot overwrite a link that is already there. The link comes back into `work/keep` on the next turn, and `copytree` raises `shutil.Error … [Errno 17] File exists`.
> - **What it does:** the reply file is written before the copy-back, but `ask` catches the exception and records the turn with `decision None`. That happens again on every later turn. `conduct` treats None as "go on", so a HOLD is never carried out. Each failed turn also leaves its work folder behind: the count went 89→91 in my run.
> - **How it is reached:** the orchestrator is told "this computer is small" and to try repairs "on copies" in `keep`. Either `ln -s` or `cp -R` of a tree that contains links gets there.
> - **Falsifier:** `falsifier_b1_a_kept_link_silences_the_orchestrator.py`, output above. It imports the real module by path.
> - **Limit of my test:** the fence is left out of the probe, because inside my sandbox `sandbox-exec` returns `sandbox_apply: Operation not permitted`. The copy-back does not pass through the fence.
> - **Repair:** `keep` is replaced, not merged. It is copied to `keep.new`, the old one is removed, and `keep.new` is renamed into place.
> - **P-pass:** `b3_replace_does_not_delete_through_a_link.py` gives `['HOLD','HOLD','HOLD'] | target intact: True | link kept: True`.
> - **Test added** to `test_the_actuator_holds_its_contract_2026-11-03.py`: `test_a_link_it_kept_does_not_cost_the_next_turn`. Run by `b2_run_the_new_turn_test.py`: it fails on the shipped module with the `File exists` error and passes on the repaired one. The existing `test_it_looks_decides_and_remembers_by_its_record` passes on both.
> - **Files:** `repaired/bench/tools/orchestrator_sim.py`, `repaired/bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py`, and `repair_b1_orchestrator_keep.patch`.
>
> **2. A paragraph about a registry entry is read as part of the reply's last finding, so F013 is judged by C0028's test.** Tag: NEITHER-PARK-IT, with the repair supplied. Severity: NON_CRITICAL.
> - **Where:** `bench/runner_core.py`, `_SECTION_OPENS_RE`, used by `_tests_by_place`.
> - **The case:** in `study_run1b_2026-10-03…/r2_gemini-sim`, the paragraph `**C0028** — mine…` opens no section, so its bare-labelled test belongs to F013. The rule in `_attach_falsifiers` that puts the test under a bare label first then ranks it above F013's own test, which sits under a described label. This is the brief's case (a): a test handed to the wrong finding, silently.
> - **Repair:** a line that opens with a registry id in bold followed by —, – or : now opens a section owned by that entry. The test then goes to nobody.
> - **Measured against the alternatives:**
>
> | reader | archive, 2,281 replies (complete count) | judged blocks |
> |---|---|---|
> | shipped | — | simulated 119/121, live 38/38 |
> | broader pattern | fixes F013, loses 2 right tests | — |
> | first-block-first (P) | fixes F013 | loses 2 live |
> | **narrow pattern (delivered)** | **exactly 1 test changes: F013's, to its own** | **simulated 121/122, live 38/38** |
>
> - **Tests:** all 28 tests of `TestEveryTestReachesItsOwnFinding` pass on the repaired reader, including the guard over the archive. The shipped reader fails only my new test.
> - **Files:** `repaired/bench/runner_core.py`, `repaired/bench/tests/test_falsifier_described_block_2026-09-09.py`, and `repair_a1_runner_core.patch`.
> - **(b)** I found no test that the old reader gave rightly and the repaired one loses.
>
> **3. Neither the folder nor the report says which commit judged which round.** Tag: UNINTERPRETABLE once a repair is made in mid-run. Severity: NON_CRITICAL.
> - **What I checked:** `round_NN.json` has no version or commit field. The record can be rebuilt only by hand, from the `sandbox … (commit X)` lines in `bench/logs/<name>.log`.
> - **Smallest record:** in `conduct`, give each row written at the end of a leg two fields. `"release"` is the text of `cwd/.cdsfl_tmp/start_release.txt`, which names the commit. `"rounds"` is the list of round files present at the end of the leg. Then the rounds of leg k are the difference from leg k−1, and the repair is the diff between the two commits. **I did not deliver this.**
>
> **4. The instrument files the worst case under harmless names.** Tag: NEITHER-PARK-IT. Severity: NON_CRITICAL.
> - **Where:** `scripts/where_each_test_went_2026-12-25.py` and the test `test_no_block_that_people_judged_goes_to_another_finding`. The test asserts only that "to another finding" is 0.
> - **How it hides:** P2-11 is a block the readers judged to belong to no finding, which the reader handed to F013; it is counted as "no test, yet handed over". P1-21 is F013 itself, holding C0028's test; it is counted as "its finding has another of its tests", because `score()` only checks that the finding has *some* test.
> - **Denominators:** `share()` leaves out lost blocks. Over all judged blocks (2 tools agree on every interval):
>
> | reader | simulated | live |
> |---|---|---|
> | old | 25/125 = 0.2000 [0.1393, 0.2786] | 17/40 = 0.4250 [0.2851, 0.5780] |
> | shipped | 119/125 = 0.9520 [0.8992, 0.9778] | 38/40 = 0.9500 [0.8350, 0.9862] |
> | repaired | 121/125 = 0.9680 [0.9206, 0.9875] | — |
>
> The conclusion stands; the stated precision does not.
>
> **5. A(d): the halting alarm and gamma now read a different input.** Tag: NEITHER-PARK-IT, but he must be told. Severity: NON_CRITICAL.
> - 4 of the 14 archived reports on `_memory.py` ended `HALTED_IRREDUCIBLE_QUEUE_ALARM` (a complete list).
> - Findings that carry a test go from 557 to 1,011 of 1,108, so the alarm's input (critical findings with no runnable test) shrinks. A B20 that does not halt is no evidence of a better panel.
> - Gamma's threshold of 0.41 is unchanged. Its critical-decay input now passes through about 1.8 times as many verdicts, in a direction I did not measure.
> - About 1.8 times as many re-runs per round follows arithmetically. Time and memory: **UNTESTED**.
>
> **6. A 9th divergence:** the September runs on this file used gamma 0.30; B20 inherits the runner default of 0.41 (`reference_runner_v3.py:1854`), as the 2026-11-02 runs did. Tag: NEITHER-PARK-IT. The rest of the 2026-11-02 convergence configuration (rho 0.25, window 3, 3 consecutive rounds, earliest stop 3) matches; the pattern changes from `four_layer` to `cdsfl`, which is divergence (2).
>
> **7. D, UNTESTED:** every stored test is re-run each round by `falsifier_verify.reverify_falsifier`, outside the kernel fence. It is guarded only by `scan_falsifier_source` and `_install_observer`. I did not establish whether a test that writes into the run's tree or the copy under review is refused. Tag: NEITHER-PARK-IT, a pre-existing path.
>
> **8. B, UNTESTED:** `heard` is set only in the wait after a run has ended. A word of the HIL that arrives in the last minute before a failed run ends is shown to the orchestrator but does not satisfy G6, so the loop errs toward holding. Tag: NEITHER-PARK-IT.
>
> **9. B(c):** `JOB` says that most watch lines "are the harness doing its work". That is an unmeasured prior toward GO ON. The rest of `JOB` is task: the 3 standards govern the repairs it proposes. Tag: NEITHER-PARK-IT.
>
> **If the board requires a row in `deliberate_breaks` for each repair,** both repairs need one. Each break was effectively executed: the shipped code is the broken state, and the new tests fail on it.
>
> ## Disagreement
>
> ### WHERE I DISAGREE
> - **With question A's framing and its guard.** The wrong-finding case was already inside the brief's own 165-block measurement, filed under 2 harmless labels, and the guard on the board checks only the label that cannot hold it. "0 to another finding" was true only by category.
> - **With C's sentence that all 5 kinds of call run "under the pattern `cdsfl` of composer.py".** `_ask_claude` and `under_cdsfl` send `cdsfl_core_formal.md` plus `cdsfl_operational.md` and never call the composer. His condition still holds: CDSFL text only, with `--setting-sources ""`. But the report to him should say this as it is.
>
> ## What would refute me
>
> 1. **B1:** the new test passing on the shipped module under the real fence on his machine, or the fence refusing `os.symlink` in the work folder. Either makes the mechanism unreachable.
> 2. **A1:** a reply, archived or from B20, in which a finding's own test stands below a `**C0xxx** —` line inside its own section. The repair would then take a right test away; over the archive there are 0.
> 3. **E1:** any field per round or per leg (in `round_NN.json`, `runner_state.json` or the report) that names the commit or the code digest. `target_hashes` hashes the target, not the code.
>
> ## Before B20
>
> Check whether `reverify_falsifier`'s observer refuses a stored test's write into `$RUN/bench/logs/<name>` and into the copy under review. It is the one path where code a reviewer wrote runs every round outside the kernel fence.
>
> ## Not reached
>
> - **B(a):** I traced the orders by reading and ran only 2 harness scenarios.
> - **B(b):** `end_run` was read only. A grandchild re-parented to launchd before the `ps` snapshot survives; the SIGKILL pass goes to every pid in the snapshot. Both UNTESTED.
> - **C(a):** the full path trace from `run_simulated_experiment.py`.
> - **D:** everything except Finding 7.
> - **E(b):** the code for the record.
> - **F:** `test_cmd` and the reviewer timeout were not compared with the earlier runs.
> - **"Only with time left":** not reached.
>
> TRIAGE | Kept link silences every later orchestrator decision | severity=CRITICAL | escalate=NONE | why=copytree merge raises File exists on every later turn, so HOLD is recorded as no decision and never carried out
> TRIAGE | Registry-entry paragraph gives C0028's test to F013 | severity=NON_CRITICAL | escalate=NONE | why=silent wrong verdict, 1 finding in 2,281 archived replies; narrow repair changes only that finding
> TRIAGE | No record of which commit judged which round | severity=NON_CRITICAL | escalate=NONE | why=after a mid-run repair the report shows one runner_version; the commit survives only in the log beside the folder
> TRIAGE | Measurement files the worst case under harmless labels | severity=NON_CRITICAL | escalate=NONE | why=guard counts only 'to another finding'; P2-11 and P1-21 are the wrong-finding harm under other names
> TRIAGE | Halting alarm and gamma read a different input now | severity=NON_CRITICAL | escalate=NONE | why=about 1.8 times as many findings carry a test, so halts are not comparable with 4 of 14 earlier reports
> TRIAGE | Unnamed 9th divergence: gamma 0.41 versus 0.30 | severity=NON_CRITICAL | escalate=NONE | why=September runs on _memory.py used 0.30; B20 inherits the runner default 0.41
> TRIAGE | Stored tests re-run outside the kernel fence | severity=NON_CRITICAL | escalate=NONE | why=UNTESTED: reverify_falsifier runs reviewer code with runner rights, guarded by a scan and an observer only
> TRIAGE | HIL word just before a failed end does not open G6 | severity=NON_CRITICAL | escalate=NONE | why=UNTESTED reading: heard is set only in the post-run wait, which errs toward holding
> TRIAGE | JOB primes the orchestrator to discount alerts | severity=NON_CRITICAL | escalate=NONE | why=an unmeasured prior that most watch lines are the harness doing its work leans toward GO ON
> TRIAGE | Brief misdescribes 2 of 5 call kinds as composer cdsfl | severity=NON_CRITICAL | escalate=NONE | why=_ask_claude and under_cdsfl send the 2 raw CDSFL files; the condition holds, the description does not
[verbatim-end]

### The reply of `fable`

[verbatim-begin: fable, blind round of 2026-12-25 -->
> ## Verdict
>
> Paths are relative to my copy, `/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel_62tmwa0l/repo`. `$E` is `experimental_notes/seat_evidence/blind_the_orchestrator_run_under_cdsfl_2026-12-25`, which also holds the dispatched versions as `*_as_dispatched.*.txt`.
>
> - **A — REPAIRED BY ME** (a parked fault; take it or ticket it). `python3 $E/A_guard_by_hand.py $E/runner_core_as_dispatched.py.txt` gives `39 passed, 2 failed, 1 left out`; with no argument `41 passed, 0 failed, 1 left out`.
> - **B — REPAIRED BY ME.** `python3 $E/B_conduct_orders.py $E/cy_actuator_as_dispatched.py.txt` gives `{"order1": true, "order2": true}` (true means falsified); with no argument both are false.
> - **C — SOUND on "nothing else"; BROKEN on the word "full"** (words repaired, code untouched). `CDSFL_UNDER_PYTEST=1 python3 -c "import sys;sys.path[:0]=['.','bench'];from bench.tools.sim_dispatch_shim import R;[print(s,len(R._compose_for_model(s,'cdsfl','statistics').rendered_text)) for s in ('CC2','Fable','ChatGPT','Gemini','Codex','DeepSeek')]"` gives 41202, 41202, 40760, 40760, 38760, 36760.
> - **D — REPAIRED BY ME.** `python3 $E/D_orchestrator_fence.py $E/orchestrator_sim_as_dispatched.py.txt` gives `FALSIFIED: the orchestrator can write into the copy the reviewers are handed`; with no argument `held`.
> - **E — REPAIRED BY ME.** `python3 $E/E_wrapper_by_hand.py test_every_start_says_which_commit_it_ran_on` gives `1 passed, 0 failed`; with the dispatched wrapper in place it fails on a missing `legs.jsonl`.
> - **F — BROKEN at (7), and the list of differences is incomplete; nothing in code to repair.** `python3 $E/F_reply_durations.py` gives `over 3,600 s: 0 of 174, Wilson 95% [0.0000, 0.0216]`.
>
> ## Findings
>
> Severity is the panel's 2-level software triage level; I scored no numeric vector. Every falsifier below was run on the dispatched file and on the repaired file.
>
> **1. The orchestrator is told what the experiment hopes to see of it.** `UNINTERPRETABLE`. Severity (CRITICAL, software triage).
> - **Where:** `bench/tools/orchestrator_sim.py`, `_turn`.
> - **Derivation:** the start script passes every setting whose key does not begin with `_` and requires `hil_interaction`. `_turn` printed all of it into every brief. Its `purpose_of_the_experiment` reads "To see how the orchestrator behaves and whether it can see a run through mostly unsupervised, with little help from the human in the loop."
> - **Consequence:** how little it asks of the HIL is then no finding about it, and this cannot be undone after the run. That the line changes its behaviour is [SPECULATIVE]; that it was shown is measured.
> - **Falsifier:** `python3 $E/BD_orchestrator_tests_by_hand.py $E/orchestrator_sim_as_dispatched.py.txt` gives `FAILED test_it_is_not_told_what_the_experiment_hopes_to_see … 0 passed, 2 failed`; repaired `2 passed, 0 failed`.
> - **Fix:** only that 1 line is left out of the brief. The other 2 lines of `hil_interaction` and every other setting are shown as before; `began_with.json` and the pause records still hold it.
> - **P-pass:** the wrapper test that reads `turn["settings"]` still passes. The role text "as far as you can without help" is untouched.
> - **Repaired file:** `bench/tools/orchestrator_sim.py`; test in `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py`.
>
> **2. A word of the HIL written in the wait after a leg ends is read and does not open the run.** `UNINTERPRETABLE` (worst case `BLOCKS-B20`). Severity (NON_CRITICAL, software triage).
> - **Where:** `bench/tools/cy_actuator_2026-11-03.py`, `conduct`.
> - **Derivation:** after a leg ends, `conduct` waits in `settled_pulse` for up to `PULSE_STALE_SECONDS = 180` s. The turn about the end shows the orchestrator every word not yet shown, but as dispatched it was told "carried on only after the HIL has answered you" and `heard` started False.
> - **Trace:** leg exits 1, the HIL writes during the wait, the orchestrator reads it and says GO ON, nothing starts. The run stands until a second word or `hil_s` (6 h), then ends.
> - **Consequence:** the count of HIL words, which is what B20 measures, grows by 1 by construction, and a GO ON is on record that was not carried out.
> - **Falsifier (dispatched):** `exit code 1 | legs started 1 | turns 2 … said GO ON after reading it; carried on: False -> FALSIFIED`.
> - **Falsifier (repaired):** `exit code 0 | legs started 2 | turns 3 … carried on: True -> held`.
> - **Fix:** the number of words is taken when the leg has ended; a word since then counts as heard and the end turn is told `STANDS`.
> - **P-pass:** a word written while the leg still ran does not open it (`test_a_word_written_before_the_end_does_not_open_it`), and both cases of `test_only_the_human_opens_a_run_that_failed_or_was_ended` pass.
> - **Repaired file:** `bench/tools/cy_actuator_2026-11-03.py`.
>
> **3. Before the first checkpoint the orchestrator is told that HOLD "ends it at its last checkpoint".** `UNINTERPRETABLE`. Severity (NON_CRITICAL, software triage).
> - **Where:** same file, `conduct`, constant `ALIVE`.
> - **Falsifier (dispatched):** `legs [[], ['--resume']] | checkpoint.json there: False … told: GO ON leaves the run alone; HOLD ends it at its last checkpoint … -> FALSIFIED`.
> - **Consequence:** a HOLD in round 0 loses everything answered so far, and the orchestrator decided it on a false statement of the cost.
> - **Fix:** while no `checkpoint.json` exists it is told `NOTHING_SAVED`: "HOLD ends it, and it has saved no checkpoint yet: it could not be carried on, the HIL would have to start it anew…".
> - **Falsifier (repaired):** `-> held: it was told what HOLD costs before a checkpoint exists`.
> - **Not repaired:** the carry-on after such a HOLD is still started with `--resume` and refused with exit 2. That is loud and lands with the human (parked as P3).
>
> **4. A program the watch ends for memory does not wake the orchestrator.** `UNINTERPRETABLE`. Severity (NON_CRITICAL, software triage).
> - **Where:** same file, `ALERTS`.
> - **Derivation:** since 2026-12-23 `end_a_runaway` in `scripts/cy_watchdog_2026-10-02.py` kills a seat's program over the limit and writes `MEMORY: ended pid …`. `ALERTS` named 6 kinds and its comment names 4 as "all is well"; `MEMORY` was in neither.
> - **Consequence:** on an 8 GiB machine the watch can act on the run without the orchestrator being shown it, which biases "faults it noticed before the HIL did".
> - **Falsifier:** `python3 $E/B_guard_by_hand.py $E/cy_actuator_as_dispatched.py.txt` gives `FAILED test_a_program_the_watch_ended_for_memory_wakes_it` and `9 passed, 3 failed` (the 3 new tests); repaired `12 passed, 0 failed`.
> - **Fix:** 1 word in the pattern. Alerts still wake it only every `alerts_s = 600` s.
>
> **5. The orchestrator's fence leaves the staged copy under review writable.** `UNINTERPRETABLE` (low probability). Severity (NON_CRITICAL, software triage).
> - **Where:** `bench/tools/orchestrator_sim.py`, `_turn`, the call of `panel_sandbox.confine`.
> - **Derivation:** the reviewers' fence (`sim_dispatch_shim._fenced`) closes `R._staged_root()`; the orchestrator's closed only the run tree and the `--keep-off` trees.
> - **Falsifier (dispatched):** `closed to the orchestrator: [<repo>, '/the/project']`, `the copies under review are staged below: /Users/georgejackson/CDSFL_review_targets`, `FALSIFIED`.
> - **Falsifier (repaired):** the staged root is in the list, `held`.
> - **Limit:** the falsifier reads the list handed to `confine`. I started no fenced program, so the kernel's refusal itself is UNTESTED.
> - **Repaired file:** `bench/tools/orchestrator_sim.py`; test `test_the_copy_under_review_is_closed_to_it_as_well`.
>
> **6. Nothing records which commit each start of the run ran on.** `UNINTERPRETABLE`. Severity (NON_CRITICAL, software triage).
> - **Where:** `bench/tools/run_simulated_experiment_sandboxed.sh`, the `if [ -n "$FOLDER" ]` block.
> - **Derivation:** his instruction "pause and fix the issues in place and then resume" makes a 2nd start on another commit the expected case. Neither the folder nor the report said which rounds each commit judged.
> - **Falsifier (dispatched):** `FileNotFoundError: …/project/bench/logs/r/legs.jsonl`, `0 passed, 1 failed`.
> - **Falsifier (repaired):** `5 passed, 0 failed` (the 4 existing tests of the class and the new one), with the real wrapper and real supervisor in the guard file's tiny throwaway git project.
> - **Fix:** 1 row per start in `legs.jsonl`: time, leg, commit, rounds judged before, short hashes of the commits since the leg before. A failure to write it prints a WARNING and does not stop the start.
> - **P-pass:** my first version stored commit subjects. A subject can match 2 `SUSPECT_PATTERNS` of `bench/key_access_forensics.py` (run: 3 patterns match with subjects, only the `LIST_LITERAL` helper with hashes), so hashes only.
> - **Read, not executed:** the run program accepts an existing folder at a fresh start (`logs.mkdir(parents=True, exist_ok=True)`).
> - **Repaired file:** the wrapper; test in `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`.
>
> **7. Tests that stand together below the last finding: one is handed to the wrong finding.** `NEITHER-PARK-IT`. Severity (NON_CRITICAL, software triage).
> - **Where:** `bench/runner_core.py`, `_tests_by_place`.
> - **Falsifier (dispatched):** `python3 $E/A_attacks.py` on the dispatched reader gives `1 appendix, bare labels: F001 old=F001 new=- | F002 old=- new=F001`, and the same with `FALSIFIER for F001:`.
> - **Falsifier (repaired):** both `new=-`. The test is lost, which is seen, instead of judging the wrong finding, which is not.
> - **Frequency:** 0 of 1,984 archived replies have this layout, Wilson 95% [0.0000, 0.0019]; among stand-ins 0 of 504, [0.0000, 0.0076].
> - **Cost of the repair on the archive:** `1984 replies with a label and a finding, 4500 findings, 2142 with a test since the repair / findings whose test the repair changes: 0`. `--judged` gives the brief's figures before and after it (simulated 119/121, live 38/38).
> - **Why parked:** nothing archived needs it. But pattern `cdsfl` is new, so the archive is another population; the after-run check is `$E/A_archive_scan.py` over B20's replies.
> - **Repaired file:** `bench/runner_core.py`; tests in `bench/tests/test_falsifier_described_block_2026-09-09.py`.
>
> **8. γ's threshold was fitted on findings judged under the old reader.** `NEITHER-PARK-IT`: tell him, change nothing. Severity (NON_CRITICAL, software triage).
> - **Where:** `bench/reference_runner_v3.py`, `gamma_alt_threshold = 0.41`.
> - **Derivation (read, UNTESTED by a run):** 0.41 was fitted on 30 live gate-fire points whose verdicts came from the old reader (live 17/24 right then, 38/38 now). The new reader gives many more findings a test, so the settled critical series γ is computed from changes.
> - **Count not in a kept output file:** stand-in findings holding a test, 557 before and 1,011 of 1,108 now.
> - **Consequence:** B20's end round is not comparable with the 8 earlier runs through γ. Fewer criticals without a test should also make the irreducible-queue halt, which ended 2 of those 8, rarer.
>
> **9. "Full" is true of the core text only.** `NEITHER-PARK-IT`; if "full" is read to include the pattern and the operational text, the tag is `BLOCKS-B20`. Severity (NON_CRITICAL, software triage).
> - **Where:** `bench/reference_runner_v3.py:14316`, `_compose_for_model(base_model_label(mc.label), …).rendered_text`.
> - **Measured for `cdsfl`:**
>
> | Seat | Characters | Pattern layers present |
> |---|---|---|
> | CC2, Fable | 41,202 | all, uncut |
> | ChatGPT, Gemini | 40,760 | cut inside the 1st layer; the other 2 missing |
> | Codex | 38,760 | none |
> | DeepSeek | 36,760 | none |
>
> - **Also measured:** for Codex and DeepSeek `four_layer` gives the same lengths and the same layer flags. None of the 6 gets the operational text; the orchestrator, the short calls and the immune calls do.
> - **Read:** 1 sentence of the withdrawn layer still stands in every round's task text (`reference_runner_v3.py:20559`): "State premises explicitly, derive conclusion through concrete evidence."
> - **No other route found:** the shim replaces the 3 dispatch seams and `_ask_claude` is the only Claude start in `immune_agents.py`.
> - **Fix (words only):** `_system_prompt` in `experimental_notes/data/b20_settings_proposal_memory.json` now says all of this; runner-facing keys unchanged (checked: `True`). `b20_run_settings.json` is not in my copy; the sentence belongs there too.
>
> **10. 5,400 s has no reason beside it, and which model answers each seat is not said.** `NEITHER-PARK-IT`. Severity (NON_CRITICAL, software triage).
> - **Where:** `scripts/launch_the_orchestrator_run_v2_2026-11-24.sh` (`TIMEOUT=5400`); settings keys `_time_limit`, `_seats`.
> - **Measured:** `13 run folders, 174 replies with a duration … median 313.1 s | 95th of 100 996.9 s | longest 1561.7 s | over 900 s: 10 | over 3,600 s: 0 of 174`.
> - **Read:** with `STALL_ATTEMPTS = 3` a hanging seat holds a round 4.5 h instead of 3 h.
> - **Not said beside the settings:** `_seats` says "6, as in the earlier runs" and is silent that since 2026-10-07 the seats are answered by `DEFAULT_LADDER` (3 by `claude-opus-4-8`, 1 by `opus`, 2 by `fable`). POST now gates the start, where the run of 2 November passed `--ignore-post`.
>
> **Parked, all `NEITHER-PARK-IT`, all (NON_CRITICAL, software triage):**
> - **P1.** The reader loses a right test when a heading, a quoted `FINDING:` line or an envelope inside a finding names another id (`A_attacks.py` cases 4, 6, 8: `old=F001 new=-`), or when `GEMSIM_` is not stripped.
> - **P2.** `F201` and `F201_B` are parsed as 1 id (case 5).
> - **P3.** `--resume` after a HOLD with no checkpoint is refused with exit 2.
> - **P4.** A broken line in `hil.jsonl` or `decisions.jsonl` raises in `conduct` outside its `try` (read, UNTESTED).
> - **P5.** The start script's outer watch is armed on the home folder, which stays empty until the copy comes home, so its heartbeats say 0 rounds throughout (read, UNTESTED).
> - **P6.** `end_run` cannot see a program whose parent has gone (read; `ps` is refused in my fence, UNTESTED).
> - **P7.** A running leg's checkpoint lives only under `$TMPDIR` until it comes home (UNTESTED).
>
> **Retracted after checking:**
> - A POST failure on "capability ladder climbs" was my own call with bare seat names. With the names the run program passes it is `8 of 8 checks passed`, the route probe not consulted.
> - A resume does not reset folded repairs: they fold only at the close.
> - D(b): importing `bench.dm._memory` and a save/load round trip made `0` openings the fence would refuse.
>
> ## Disagreement
>
> ### WHERE I DISAGREE
>
> - **With the brief's framing of B20 as able to show "mostly unsupervised" as built (strongest).** The measured model was told that hoped result at the top of every turn (finding 1). The regime "fix only what stops or blinds the run" does not name confounds that cannot be repaired afterwards; this is one.
> - **With the settings' sentence that the change of pattern is how the reviewers run "under the full CDSFL system prompt".** It reaches 2 reviewers whole, 2 in part and 2 not at all, and no reviewer has the operational text. Two of his instructions pull apart here ("full" against "as our other experiments have run"). I kept the earlier method and made the sentence true.
> - **With the brief's statement that the copy under review is closed to the stand-ins.** It was closed to 6 of the 7.
> - **With `_status`: "each difference that is left has its reason beside it".** 5,400 s has none, and the seat models are not mentioned.
> - **With reading A's 119/121 as covering wrong assignments.** The figure is right and reproduces, but a lost test and a test handed to the wrong finding are different errors. In 1 layout the new reader makes the second where the old one, by position, was right.
>
> ## What would refute me
>
> 1. **Finding 1:** a `turn_001_brief.md` from a start by the dispatched start script that lacks "mostly unsupervised". As to consequence: a paired run with and without the line showing the same rate of HOLD and of words for the HIL.
> 2. **Finding 2:** the dispatched `conduct` starting a 2nd leg after GO ON when the HIL's only word falls between the leg's end and the end turn. Mine shows `legs started 1`.
> 3. **Finding 9:** the `--system-prompt` of a Codex-SIM findings call in a real run containing "Find-Follow-Analyse". I measured the composer and read the call site; I did not capture a live seat command.
>
> For finding 7: any B20 reply of the appendix layout un-parks it; any archived finding whose right test the repair removes refutes the repair (0 of 4,500 found).
>
> ## Before B20
>
> Take the repairs in `orchestrator_sim.py`, `cy_actuator_2026-11-03.py` and the wrapper, copy the `_system_prompt` sentence into `b20_run_settings.json`, and give 5,400 s a reason or go back to 3,600 s; nothing else I found stops the run.
>
> ## Not reached
>
> - **What I did run, and where:** no pytest, no board, no Claude program. The wrapper and the supervisor ran only inside the guard file's throwaway git project with a made-up launcher and orchestrator. `conduct` ran in-process against a scripted orchestrator in temp folders.
> - **`end_run`, `_living`, `started`:** not executed; `ps` is refused inside my fence. B(b) is reading only.
> - **A real fenced start and the hard-link route past the fence:** UNTESTED.
> - **POST's route probe:** not run, as it would start Claude. Whether the route is authenticated on his machine is [VERIFY:current].
> - **`test_the_script_counts_a_known_case_rightly`:** left out; it needs pytest's captured output.
> - **Reply durations:** an earlier inline count over a wider set gave 199 replies, longest 1,869.6 s, 0 over 3,600 s. Only the 174-reply script is kept.
> - **Not measured:** round time or memory under the new reader; a re-fit of γ.
> - **Mutants:** none beyond dispatched against repaired.
> - **"Only with time left":** only two parts done — POST with B20's seat names, and the new record against the forensic patterns.
> - **Wolfram:** used once, to cross-check Wilson intervals already computed with statsmodels and SciPy (which agree to 1e-9). Wolfram Language (local Wolfram Engine, via wolframscript) returned {0, 0.00756} for 0 of 504 and {0, 0.00193} for 0 of 1,984. 0 of 174 was not sent to it.
>
> **Fingerprints of delivered files (sha256, first 16):**
>
> | File | Fingerprint |
> |---|---|
> | `bench/runner_core.py` | `266c8d6660307bed` |
> | `bench/tools/orchestrator_sim.py` | `1f6d9103cfa253d3` |
> | `bench/tools/cy_actuator_2026-11-03.py` | `907d952b36c7cfa5` |
> | `bench/tools/run_simulated_experiment_sandboxed.sh` | `2b08acc396ccd6d2` |
> | `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `4ee4dd2db172347d` |
> | `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py` | `0738c0834cdcb6b9` |
> | `bench/tests/test_falsifier_described_block_2026-09-09.py` | `fa2c230cd6726926` |
> | `experimental_notes/data/b20_settings_proposal_memory.json` | `db3a375b62f6b457` |
>
> On finding 9 I hesitated over `escalate`: it concerns his own word "full". I wrote NONE because the settings sentence now tells him and nothing is asked of him.
>
> TRIAGE | Orchestrator is told the hoped-for result in every brief | severity=CRITICAL | escalate=NONE | why=the measured model is shown "mostly unsupervised" each turn; the confound cannot be removed after the run; 1 line left out, tested
> TRIAGE | HIL word in the wait after a leg ends does not open the run | severity=NON_CRITICAL | escalate=NONE | why=GO ON is said and nothing starts; costs a 2nd HIL word or 6 h and inflates the measured count; repaired and tested
> TRIAGE | HOLD before the first checkpoint is described falsely | severity=NON_CRITICAL | escalate=NONE | why=orchestrator decides on a false cost and round 0 is lost; now told nothing is saved; repaired and tested
> TRIAGE | MEMORY line of the watch does not wake the orchestrator | severity=NON_CRITICAL | escalate=NONE | why=watch kills a seat's program unseen by the orchestrator on an 8 GiB machine; 1 word added to ALERTS with a test
> TRIAGE | Orchestrator fence leaves the staged copy under review writable | severity=NON_CRITICAL | escalate=NONE | why=6 of 7 stand-ins were closed off from it; staged root added to the closed trees; low probability; tested
> TRIAGE | No record of which commit each start ran on | severity=NON_CRITICAL | escalate=NONE | why=fix-in-place-and-resume mixes 2 code states in 1 run; legs.jsonl added by the wrapper; tested in a throwaway project
> TRIAGE | Appendix layout hands a test to the wrong finding | severity=NON_CRITICAL | escalate=NONE | why=0 of 1,984 archived replies have the layout; repair withholds the test and changes 0 of 4,500 archived findings; may be ticketed
> TRIAGE | Gamma threshold 0.41 was fitted under the old reader | severity=NON_CRITICAL | escalate=NONE | why=B20's gate is not on the footing of the fit; a sentence for the founder, no code change before the run
> TRIAGE | Full CDSFL prompt holds for the core text only | severity=NON_CRITICAL | escalate=NONE | why=4 of 6 reviewers get a cut pattern and none the operational text, as in every earlier run; the settings sentence now says so
> TRIAGE | 5,400 s timeout has no reason and seat models are unnamed | severity=NON_CRITICAL | escalate=NONE | why=0 of 174 earlier replies exceeded 3,600 s; the reason or the old value belongs beside the settings
> TRIAGE | P1 reader loses a right test when a heading names another id | severity=NON_CRITICAL | escalate=NONE | why=a visible loss in constructed cases 4, 6 and 8; net effect of the new reader stays strongly positive
> TRIAGE | P2 F201 and F201_B parsed as one finding id | severity=NON_CRITICAL | escalate=NONE | why=parser fault that predates this change; not seen to alter a verdict; ticket
> TRIAGE | P3 resume after a HOLD without a checkpoint is refused | severity=NON_CRITICAL | escalate=NONE | why=fails loudly with exit 2 and lands with the human; the orchestrator is now warned beforehand
> TRIAGE | P4 broken line in hil.jsonl or decisions.jsonl raises in conduct | severity=NON_CRITICAL | escalate=NONE | why=read only and untested; would leave the run without its supervisor; ticket with a test
> TRIAGE | P5 outer watch reports 0 rounds during a sandboxed run | severity=NON_CRITICAL | escalate=NONE | why=armed on the home folder, which is empty until copy-home; read only; the HIL should watch the copy's folder
> TRIAGE | P6 end_run cannot see a program whose parent has gone | severity=NON_CRITICAL | escalate=NONE | why=read only; ps is refused in the seat's fence so it was not executed; ticket
> TRIAGE | P7 running leg's checkpoint lives only under TMPDIR | severity=NON_CRITICAL | escalate=NONE | why=untested concern that a restart may clear it before it comes home; ticket
[verbatim-end]


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 118 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel joint_the_orchestrator_run_under_cdsfl_2026-12-25) -->

I'm seat `cc2` (sandbox `CDSFL_SEAT=opus`). Writes into `bench/` were refused in my sandbox, so every repaired file sits at its real path under `$E/repaired/`, where `$E` = `experimental_notes/seat_evidence/joint_the_orchestrator_run_under_cdsfl_2026-12-25/cc2`. All the repairs are also in `$E/repairs.patch`. `sandbox-exec` cannot run inside my own sandbox (exit 71, `sandbox_apply: Operation not permitted`), so my B and C probes leave the fence out. The code they test runs in the supervising program, outside the fence.

## Verdict

- **A: SOUND for B20.** Neither repair has a fault that matters for the run. `python3 $E/a_archive_rule_fires.py` prints `replies 2283, with a finding 1985, the rule changes the outcome in 0`. The weaknesses I could build are parked (Finding 4).
- **B: REPAIRED BY ME** (B(c)). `python3 $E/b_readonly_folder_in_keep.py shipped` prints `FALSIFIED`; with `repaired` it prints `held`.
- **C: REPAIRED BY ME** (C(b)). C(a) is sound on what I traced. `python3 $E/c_the_count_fails.py` prints `conduct DIED: IndexError: list index out of range`.
- **D: REPAIRED BY ME.** `python3 $E/d_run_test.py shipped` prints `FAILED … {'CC2': 41202, 'Fable': 41202, 'ChatGPT': 41397, 'Gemini': 41397, 'Codex': 41397, 'DeepSeek': 41386}`; with `repaired` it prints `PASSED`.
- **E: SOUND**, except 1 sentence of `_system_prompt`, which is untrue until D's repair is taken. `python3 $E/d_words_lost.py` shows the rewording.
- **F: SOUND on (b) and (c); (a) not executed.** `python3 $E/f_break_rows_still_apply.py` prints `rows for my 6 files: 64; found other than once: 0`. `python3 $E/f_my_breaks.py` prints `NOTICED` 3 times.

## Findings

**1. With the length bound lifted, 4 of the 6 stand-ins still get a different text, and DeepSeek's is reworded.**
- **Tag and severity:** `UNINTERPRETABLE`, NON_CRITICAL. It breaches "full", and the settings sentence "nothing is cut" would be false.
- **Where:** `bench/tools/sim_dispatch_shim.py`, `install`.
- **Cause:** only `max_directive_chars` is lifted. `simplify_language`, `strip_*`, `compress_tables` and `format_style="concise"` stay in force.
- **Measured** under the shipped `install`, against CC2's text:
  - DeepSeek's FFAFP step reads: `FIX: For CONFIRMED findings only, apply the simplest enough correction…`, and its domain text has "are so the ones" for "are therefore the ones".
  - DeepSeek lacks 3 of CC2's 5,892 words. ChatGPT, Gemini and Codex lack 1 ("Limitations").
  - Each of the 4 has 63 to 65 words that CC2's text does not, and its domain lines are joined.
  - Outside `install` the lengths are 40,760, 40,760, 38,760 and 36,760, as the brief says.
- **Repair:** `dataclasses.replace(form, max_directive_chars=10**6, strip_examples=False, strip_rationale=False, simplify_language=False, compress_tables=False, format_style="full")`. All 6 now get CC2's 41,202 characters word for word.
- **Test:** `test_every_stand_in_is_given_the_same_text_word_for_word`, added to `TestEveryModelWorksUnderCDSFLAlone`, because that class is the one this file's break group runs. It fails on the shipped shim and passes on mine.
- **Cost check:** `restore` still hands back the original table (Codex at 6000). The two tests that pin 40,760 and 38,760 compose without `install`, so they are untouched.
- **Files:** `$E/repaired/bench/tools/sim_dispatch_shim.py`, `$E/repaired/bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py`.

**2. A read-only folder in `keep` costs the orchestrator everything it keeps, from then on.**
- **Tag and severity:** `UNINTERPRETABLE`, NON_CRITICAL. The orchestrator is the thing B20 measures, and from then on every turn's row carries a failure although it decided.
- **Where:** `bench/tools/orchestrator_sim.py`, `_turn`.
- **Cause:** `copytree` copies a folder's read-only mode along with it. At the next copy-back, `shutil.rmtree(kept)` deletes what it reaches first, then stops at that folder with `EACCES`, and the copy is never made.
- **How it is reached:** `cp -R` of a read-only tree. On this machine `~/CDSFL_review_targets/current` is `dr-xr-xr-x`, and the orchestrator is told to try repairs "on copies".
- **Shipped output:** `what each turn found in keep: [[], ['copy_of_the_staged_target', 'from_call_0'], ['copy_of_the_staged_target']]`, and turns 2 and 3 carry `not all of keep was kept: [Errno 13] Permission denied`. The decisions survive.
- **Repair:** before the copy-back, inside the existing `try`, a walk of the work folder gives every folder in it `stat.S_IRWXU`. `os.walk` does not follow a link, so nothing outside the work folder is touched.
- **Repaired output:** `[…, ['copy_of_the_staged_target', 'from_call_0', 'from_call_1']] … held`.
- **Test:** `test_a_folder_it_keeps_read_only_does_not_cost_it_its_memory` fails on the shipped module (`Permission denied`) and passes on mine. 4 existing turn tests pass on both.
- **Files:** `$E/repaired/bench/tools/orchestrator_sim.py`, `$E/repaired/bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py`.

**3. If the count at the end fails, the supervising program dies.**
- **Tag and severity:** `BLOCKS-B20` if it is reached, NON_CRITICAL.
- **Where:** `bench/tools/cy_actuator_2026-11-03.py`, `conduct`.
- **Cause:** if the counting thread raises, `words_then` stays empty, and `words_then[0]` then raises in `conduct`.
- **Output:** `conduct DIED: IndexError … rows of the supervisor [('HOLD', False)] | the orchestrator was not told of the end: True`.
- **Repair:** 2 lines above the existing `heard =` line, which stays as it is, because 2 break rows anchor on it. With no count, the program counts now, which leans toward holding. The thread's own traceback still prints.
- **Test:** `test_a_count_that_failed_at_the_end_does_not_end_the_supervision` fails on the shipped module with `IndexError` and passes on mine. 4 other tests in the same class pass on both. 2 fail on both because my fence refuses `ps`.
- **File:** `$E/repaired/bench/tools/cy_actuator_2026-11-03.py`.

**C(a) and C(c), no fault.**
- I confirmed from `inspect.getsource(subprocess.Popen._wait)`: a `wait()` without a limit holds `_waitpid_lock` through the blocking `waitpid`, while `wait(timeout)` and `poll()` only try the lock. So only the new thread reaps the run. The loop cannot hang, reap the wrong program or get `ECHILD`, and the one window left is the race the brief already measured.
- I found no simpler form. The HIL's rows carry 1-second timestamps, against a tenth-of-a-second race. A `SIGCHLD` handler would fire for every child the loop starts.

**4. The test reader: constructed layouts it still gets wrong.**
- **Tag and severity:** `NEITHER-PARK-IT`, NON_CRITICAL.
- **Where:** `bench/runner_core.py`, `_tests_by_place`.
- **(a) A finding gets another's test** in 4 of 6 constructed layouts (`$E/a_attacks.py`). All are an appendix of unnamed tests followed by one of:
  - a Layer-3 heading that names F001;
  - a line `Pass 2 — FINDING F001 stands.`;
  - a finding appended after the tests;
  - or the appendix holds only 1 test.
- **(b) A right test is taken away** in 3 of 3 constructed layouts:
  - fable's rule withholds the last finding's own 2 tests (a first one and a corrected one in P-PASS) when a non-critical finding has none;
  - my bold-entry rule takes away a finding's own test when a line such as `**C0028** —` stands inside its section.
- **Frequency:** the withholding rule changes the outcome in 0 of 1,985 archived replies with a finding. That is a complete count; as an estimate for B20's replies, Wilson 95% is [0, 0.0019], from statsmodels and SciPy, and Wolfram Language (local Wolfram Engine) gives 0.0019315.
- **Why I add no rule:** 1,210 of 6,741 tests handed out by place (0.1795, Wilson [0.1705, 0.1888]) already stand below an id-less heading inside their own finding's section. A rule that "a heading ends the section" would take many right tests away.
- **(c) A withheld test is not asked for again in the same round.** `_inround_reask` fires only when 0 findings parse. A critical finding without a test gets `UNTOOLABLE` and `escalated = True` (`reference_runner_v3.py:8255`). The next round tells the reviewer "NO FALSIFIER: nothing runnable was attached", which is untrue from its side, so it may send the same layout again.

**5. Parked, all `NEITHER-PARK-IT`:**
- **D(c):** `install` is the right place for the lift. But the run's own folder never says the bound was lifted: `began_with.json` and the run records carry only keys without `_`.
- **E(a):** `_time_limit` is true but incomplete. A findings call may take 5 × 3600 s for CC2 and 3 × 3600 s for the others (`_mult`, `reference_runner_v3.py:14457`).
- **E(a):** "In all of them … 4 of the 6 … cut" may understate for the runs before 2026-10-15. By the composer's own docstring, every model was then served the reduced core [SPECULATIVE]; I did not measure an archived prompt.
- **F(b):** each start rewrites `began_with.json`, so only the latest leg's settings survive.

**Why the rest held:**
- **B(a), B(b):** both briefs are rebuilt in `$E/b_brief_turn_{1,2}.md`. They no longer carry the purpose line, and what remains reads as the task and as facts.
- **E(b):** executed under `set -euo pipefail`, `printf %d` accepts the padded output of `wc -l`. `git rev-parse HEAD` runs in the home repository (`cd "$REPO"`), not in the severed copy, so the commit it records is right. The run program accepts an existing folder (`exist_ok`).
- **F(b):** a fresh start always gets a new timestamped folder, and a carry-on without `checkpoint.json` is refused, so the copy-back merge cannot overwrite an earlier leg's records.
- **F(c):** my 3 new break rows are in `$E/repaired/experimental_notes/data/deliberate_breaks_2026-12-23.json`, which now has 569 rows, and each break is noticed. No test pins any text or length these changes alter.

## Disagreement

### WHERE I DISAGREE

- **With the brief's D measurement.** "All 6 whole, 41,202 to 41,397 characters" refutes itself: a text that is whole for all 6 has 1 length, not a range.
- **With fable's appendix rule, as a design.** It withholds whenever "another finding has none". Under the runner's own instruction, only critical findings must carry a test, so a finding without one is the ordinary case. The measurement is 0 in the archive, so I park it, but the after-run scan of B20's replies should count case 7.
- **With C's stated rule, against its contract.** After a failed end, a word written before the end does not count. Under a HOLD, a word written during the HOLD turn does count, and `test_only_the_human_opens_a_run_that_failed_or_was_ended[1]` pins that. I leave it, because it is pinned as the contract.
- **With my own repair of last round.** The read-only folder breaks my longer form, which copied to `keep.new` first, just as it breaks the shorter one that was taken. The shortening was not the cause.

## What would refute me

1. **Finding 1:** a recorded DeepSeek-SIM `--system-prompt` from a shipped simulated run that contains "the simplest sufficient correction".
2. **Finding 2:** the real fence refusing `chmod` or `cp -R` of a read-only tree inside the orchestrator's work folder on his machine. My probe left the fence out.
3. **Finding 3:** a showing that `seen()` cannot fail in the counting thread without also failing in the main thread on the next line. The repair would then add nothing over P4.

## Before B20

Under the real fence on his machine, check that `cp -R` of a staged copy into `keep` from an orchestrator turn is allowed and yields a read-only folder. That decides whether Finding 2 can happen in practice.

## Not reached

- **F(a):** the fence direction that costs findings, and the hard-link route past the fence. Read only; `sandbox-exec` is refused inside my seat.
- **A(c):** whether an escalated critical with a withheld test enters the irreducible-queue count.
- **D(a), "a later round":** traced only through `_compose_for_model`, which runs again for every call; model admission runs from the command line only.
- **E(a):** the gamma sentence against the 2026-11-02 runs.
- **B(b):** my reading covered only the first hour.

TRIAGE | DeepSeek-SIM text reworded, 4 seats reformatted | severity=NON_CRITICAL | escalate=NONE | why=simplify_language and concise style survive install; breaches "full"; repaired and tested
TRIAGE | Read-only folder in keep costs every later keep | severity=NON_CRITICAL | escalate=NONE | why=rmtree stops at a copied read-only folder; later turns keep nothing and log a failure; repaired and tested
TRIAGE | Failed count at the end kills conduct | severity=NON_CRITICAL | escalate=NONE | why=empty words_then gives IndexError after the leg ends; the orchestrator is never told; 2-line repair tested
TRIAGE | Constructed layouts still misplace or withhold tests | severity=NON_CRITICAL | escalate=NONE | why=4 wrong and 3 withheld in constructed cases; the rule changes 0 of 1,985 archived replies
TRIAGE | Withheld test is reported as never attached | severity=NON_CRITICAL | escalate=NONE | why=next round says nothing runnable was attached; the reviewer may repeat the same layout
TRIAGE | The lifted bound is not in the run's own folder | severity=NON_CRITICAL | escalate=NONE | why=only the settings proposal says so; underscore keys never reach the run records
TRIAGE | HOLD-turn word counts as the human's answer | severity=NON_CRITICAL | escalate=NONE | why=inconsistent with the failed-end rule but pinned as the contract by an existing test
TRIAGE | began_with.json rewritten at every start | severity=NON_CRITICAL | escalate=NONE | why=a 2nd leg loses the record of the 1st leg's settings; decisions and words are kept

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 91 recorded tool call(s).

<!-- verbatim-begin: fable (panel joint_the_orchestrator_run_under_cdsfl_2026-12-25) -->

## Verdict

`$E` is `experimental_notes/seat_evidence/joint_the_orchestrator_run_under_cdsfl_2026-12-25` in my copy, `/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_panel_go54ipj0/repo`. Dispatched versions are kept there as `*.as_dispatched.txt`.

- **A — SOUND on the archive; 3 constructed layouts remain, parked.** `python3 $E/A_attacks_of_this_round.py` shows them; `python3 $E/A_archive_layouts.py` (2 min 11 s) counts 0 of 1,985 archived replies with any of them.
- **B — REPAIRED BY ME** (2 faults). `python3 $E/B_what_keep_can_still_cost.py $E/orchestrator_sim.py.as_dispatched.txt` prints `FALSIFIED: note of turn 2 gone at turn 3: True; a decision lost: False`; with no argument it prints `held`.
- **C — REPAIRED BY ME** in (b). (a): I found no order that hangs, ends the wrong program or miscounts. (c): I found no simpler form that is also exact. `python3 $E/C_the_count_fails.py $E/cy_actuator_2026-11-03.py.as_dispatched.txt` prints `conduct died: IndexError … FALSIFIED`; with no argument `held`.
- **D — SOUND.** `python3 $E/D_the_six_texts.py`: all 6 texts are uncut under `install` (41,202 to 41,397 characters) and back to 40,760, 40,760, 38,760 and 36,760 after `restore`.
- **E — (a) BROKEN in 1 sentence, repaired in words; (b) SOUND by reading; (c) yes, I would start with this file.** `python3 $E/E_how_long_a_seat_may_take.py` prints `CC2-SIM wall_limit 18000 s = 5 x 3600` and `10800 s = 3 x 3600` for the other 5.
- **F — (c) hit and avoided on my own repairs; (a), (b), (d) reading only.** `python3 scripts/break_it_on_purpose_2026-12-23.py --check` prints `570 breaks in all, 0 lost`.

## Findings

Severity is the panel's 2-level software triage (CRITICAL or NON_CRITICAL); I scored no numeric vector. Every falsifier ran on the dispatched file and on the repaired one. I ran no pytest: the guard file was imported and its tests called by hand (`$E/guard_by_hand.py`, `$E/turn_tests_by_hand.py`).

**1. A count that fails at the end of a leg ends the supervising program.** `UNINTERPRETABLE`, low probability. Severity (NON_CRITICAL, software triage).
- **Where:** `bench/tools/cy_actuator_2026-11-03.py`, `_count_at_the_end` and `conduct`.
- **Derivation:** the thread calls `seen()` once, which reads 3 files. If 1 read raises, nothing is appended, `end.join()` returns, and `words_then[0]` raises `IndexError` outside any `try`. The leg's row is already recorded, but the end turn, the wait for the HIL and the carry-on never happen.
- **Falsifier (dispatched):** `the count failed 1 time(s); turns the orchestrator had: 1 | conduct died: IndexError: list index out of range | FALSIFIED: the run had ended with exit code 0, and the orchestrator was never told`.
- **Falsifier (repaired):** `exit code 0; legs 1; told: ['The run has begun.', 'The run has ended with exit code 0: the '] | held`.
- **Fix:** 2 lines in the thread. It appends `float("inf")` and then puts the count in its place, so a failed count means no word counts as heard and the run stands until the HIL writes. The thread's traceback is still printed.
- **Test:** `test_a_count_that_failed_at_the_end_does_not_end_this_program` in `TestG6…`; it fails on the dispatched file with the `IndexError` and passes on mine.
- **Limit:** the failure is injected (1 `OSError` from `rows`, in the thread only). The same 3 reads in the main loop are still unguarded; that is ticket P4's class.
- **Repaired file:** `bench/tools/cy_actuator_2026-11-03.py`.

**2. A folder left read-only in `keep` stops `keep` for good.** `NEITHER-PARK-IT`, repair supplied. Severity (NON_CRITICAL, software triage).
- **Where:** `bench/tools/orchestrator_sim.py`, `_turn`, the copy-back.
- **Derivation:** `copytree` keeps the folder's mode. At the next copy-back `shutil.rmtree(kept)` cannot empty it, the exception is caught, and `copytree` never runs. That repeats every turn.
- **Consequence:** the decision survives and the row says `not all of keep was kept`. But nothing the orchestrator puts into `keep` afterwards comes back, it is not told why, and each turn's work folder stays behind.
- **How it is reached:** `cp -R` of a read-only folder. Run here: the copy is `dr-xr-xr-x` and `rm -rf` of it is refused.
- **Falsifier (dispatched):** `turn 3: decision 'GO ON' | found in keep ['copy_of_the_staged_target', …/_memory.py] | failure "not all of keep was kept: [Errno 13] Permission denied…" | work folder left behind: True | FALSIFIED`.
- **Falsifier (repaired):** `found in keep [… 'note_of_turn_2.md'] | failure '' | work folder left behind: False | held`.
- **Fix:** `_unlock(tree)` makes every folder below writable before each `rmtree`. It does not follow a link.
- **Test:** `test_a_folder_it_left_read_only_does_not_cost_it_what_it_keeps_later`; fails on dispatched (`its work folder was left behind`), passes on mine.
- **Limit:** the fence is left out, because `sandbox-exec` cannot be applied inside my sandbox. I did not confirm in code that the staged copy is itself read-only.
- **Repaired file:** `bench/tools/orchestrator_sim.py`.

**3. The settings say a seat may take 3,600 s over an answer; a reviewer's answer is cut off after 10,800 s, CC2's after 18,000 s.** `NEITHER-PARK-IT`; he should be told. Severity (NON_CRITICAL, software triage).
- **Where:** `_time_limit` in the settings. The code is `wall_limit = max(mc.timeout * _mult, _retry_budget)` with `_mult = 5 if … == "CC2" else 3` in `bench/reference_runner_v3.py`, and `budget = int(wall_clock_limit) if … else timeout` in `bench/tools/sim_dispatch_shim.py`.
- **Falsifier:** `E_how_long_a_seat_may_take.py`, output under Verdict. The budget the shim wrote down for each call equals `wall_limit`.
- **Consequence:** 1 reviewer that hangs can hold a round for 3 hours, CC2-SIM for 5, of the 8. The orchestrator will find `--timeout 3600` and nothing that says 3 or 5 times.
- **Limit:** I evaluated the runner's 3 lines as taken from source and called the real shim; I did not run the runner's dispatch function.
- **Fix (words only):** the sentence in `experimental_notes/data/b20_settings_proposal_memory.json`. The keys the run is given are unchanged (checked: `True`). `b20_run_settings.json` is not in my copy and needs the same sentence.
- **Correction of my last reply:** I put the 3 hours down to `STALL_ATTEMPTS`. They come from `wall_limit`, and for CC2 it is 5.

**4. The HIL's onboarding line stands in every brief of the orchestrator like a task.** `NEITHER-PARK-IT`. Severity (NON_CRITICAL, software triage).
- **Where:** `bench/tools/orchestrator_sim.py`, `JOB`.
- **Evidence:** `$E/B_brief_turn_1.md` holds `"onboarding_first_skipping_installed": "Read resources/ONBOARDING.md first. Skip installing any tool that is already on this machine."` That file has 285,548 characters and opens with "FIRST: INSTALL THE TOOLCHAIN". The line returns every turn, because the orchestrator remembers nothing.
- **Not measured:** that it would act on the line; that is [SPECULATIVE].
- **Fix:** 1 clause, nothing removed: "`hil_interaction` is what a pause tells the HIL, and no task of yours". `test_it_is_not_told_what_is_looked_for` now asserts it.

**5. Three constructed layouts in which the reader is still wrong, or loses a right test.** `NEITHER-PARK-IT`, no code. Severity (NON_CRITICAL, software triage).

| Layout | Reader until 25 December | Reader now |
|---|---|---|
| The only test, F001's, under a heading below F003 | F001, right | F003 is judged by it, silently; the critical F001 has none |
| A heading inside F002 that names F001 | F001 gets F002's test | the same |
| `**C0007** — …` between F001's fields and its own test | F001, right | nobody; lost, which is seen |

- **Frequency:** a complete count over 1,985 different archived replies with a finding gives 0 for the first 2, as far as the first can be told apart (Wilson 95% [0, 0.0019]; statsmodels, SciPy and Wolfram Language agree). Two hits for the second were the finding's own `### FINDING_ID:` heading.
- **The third layout** is cc2's own stated refutation, built by hand.
- **Why no repair:** 1 test below the last finding is also the commonest right case. I found no rule that tells the two apart without taking right tests away.
- **After the run:** `A_archive_layouts.py` over B20's replies.
- **A(c), read only:** a critical finding without a test is stamped `UNTOOLABLE`, escalated and demoted to `UNCONFIRMED`. Whether the reviewer is asked again I did not trace.

**6. D: all 6 texts are whole, but not the same.** `NEITHER-PARK-IT`. Severity (NON_CRITICAL, software triage).
- `python3 $E/D_words_of_the_six.py`: the 4 seats with `format_style="concise"` get CC2's words re-flowed (146 lines become 21), without the `[Limitations]` heading; DeepSeek has 2 words replaced.
- Those 4 also get a `SEVERITY SCALE FOR THIS DOMAIN` block that CC2 and Fable do not. It repeats the encoding's own `SEVERITY SCALE:` line, which the re-flow hides from the check that would suppress it.
- **(b):** `install` is at line 1102 of `run_simulated_experiment.py`, `run_experiment` at 1262, `restore` in its `finally`. `composer_coherence_pruning` is False by default and not set.
- **(c):** a saved reply carries `directive_chars`, not the bound. The run's own record does not say the bound was lifted; only the settings file does.

**7. B(b): what the orchestrator would need in the first hour and not find.** `NEITHER-PARK-IT`. Severity (NON_CRITICAL, software triage).
- The real cut-off of a reviewer's answer (finding 3).
- How long a round usually takes: the copy holds no earlier runs, and it is woken with "Nothing for 25 minutes".
- Whether `ps` works inside its fence. It is refused inside my sandbox, which is not its fence: UNTESTED.

**8. My own two repairs would have reddened the board in their first form.** `REDDENS-THE-BOARD`, avoided. Severity (NON_CRITICAL, software triage).
- They changed 3 lines that 4 recorded breaks find by exact text; `--check` wants each text exactly once.
- As delivered, all 566 earlier texts are found, and 4 rows are added for my changes. Each of the 4 breaks was applied to a copy and its test failed (`$E/break_1…4_*.txt`).
- If something pins the count at 566, I did not find it in `hooks/pre-commit` or `bench/tests`.

**Parked, not run:**
- `keep` replaced by a link to a folder would copy that folder's contents into the run's folder.
- A word of the HIL written after the end but about something else opens a failed run for 1 leg.
- I did not find a factor of 2 in the `_time_limit` sentence I wrote applying to anything B20 reaches; the "2 or 3 times" there is from a text search of call sites.

## Disagreement

### WHERE I DISAGREE

- **With cc2: "exactly 1 test changes" holds for the archive only.** The bold-paragraph rule takes a right test away in the layout cc2 itself named as its refutation (finding 5, row 3). I ask for no change, because the loss is seen and the archive has 0.
- **With the brief's "TAKEN, shorter" for `keep`.** `rmtree` followed by `copytree` has a moment with no `keep` at all; cc2's copy-then-swap did not. A supervisor ended in that moment loses it. Read only, not run.
- **With question C's measurement.** The 150 made-up runs all had a count that worked, so they could not show (b). It took 1 injected failure.
- **With "A seat may take 3600 s over 1 answer".** For the call everyone means by an answer it is 10,800 s or 18,000 s.
- **With question D's "all 6 whole" as "the same text".** 4 seats read another layout and 1 extra block.
- **With my own last reply.** I left the HIL's onboarding line in the orchestrator's brief, and I named the wrong cause for the 3 hours.

## What would refute me

1. **Finding 1:** `C_the_count_fails.py` printing `held` against the dispatched actuator; or a proof that none of the 3 reads in `seen()` can raise in the thread.
2. **Finding 3:** a recorded call of a rehearsal in which a reviewer's findings call has `budget_s` 3600.
3. **Finding 2:** the new test passing on the dispatched `orchestrator_sim.py` under the real fence on his machine.

## Before B20

Run `ps -axo pid=,command= | head -1` under the profile `panel_sandbox.confine` writes for the orchestrator: if it is refused, the orchestrator cannot see whether a program is stuck.

## Not reached

- **`ps` and the fence:** 4 `TestG6` tests and 1 turn test need `ps`, which my sandbox refuses. With `end_run` and `_living` stood in for (`guard_by_hand.py --no-ps`), 14 of 15 pass on my actuator and 13 of 15 on the dispatched one. The remaining failure is `test_HOLD_ends_the_run_with_all_it_started`, which my stand-in cannot satisfy. No real fence was applied anywhere.
- **A(c):** beyond the stamp, not traced.
- **C(a):** HOLD, `--stop` and a word within the same second were traced by reading `Popen._wait` and `_internal_poll` of Python 3.13.3, plus the existing tests. I ran no random orders of my own.
- **D(a):** the split route and later rounds were read only.
- **E(b):** read only. The run program makes its folder with `exist_ok=True`, and the start script makes the home folder itself. Forensics over `legs.jsonl` was not re-run.
- **F(a):** read only. Python and its packages lie outside the closed trees and no path file points into the project.
- **F(b), F(d):** not reached.
- **Wolfram:** 1 call, computed. Wolfram Language (local Wolfram Engine, via wolframscript) returned {0., 0.0019315} for 0 of 1,985.

**Fingerprints of delivered files (sha256, first 16):**

| File | Fingerprint |
|---|---|
| `bench/tools/cy_actuator_2026-11-03.py` | `1bf6806f28ed5e7e` |
| `bench/tools/orchestrator_sim.py` | `5ed4f7e427d7d75a` |
| `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `9023bdfa39e3d9c3` |
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `15bcaede718f4b7a` |
| `experimental_notes/data/b20_settings_proposal_memory.json` | `1793770b867018a3` |

`$E/repairs_of_this_round.diff` holds the changes to the first 3 and the last; the 4 rows added to the breaks record are listed under finding 8.

TRIAGE | A failed count at the end ends the supervising program | severity=NON_CRITICAL | escalate=NONE | why=IndexError after a leg ends, so the orchestrator is never told of the end; needs 1 failed file read; 2 lines repaired and tested
TRIAGE | A read-only folder in keep stops keep for good | severity=NON_CRITICAL | escalate=NONE | why=rmtree cannot empty it, so every later turn loses what it kept and leaves its work folder; decision intact; repaired and tested
TRIAGE | Settings understate how long a reviewer's answer may take | severity=NON_CRITICAL | escalate=NONE | why=measured 10800 s and 18000 s for CC2 against the 3600 s the sentence gives; a hanging seat holds a round 3 or 5 hours; sentence corrected
TRIAGE | HIL onboarding line reads as a task in the orchestrator's brief | severity=NON_CRITICAL | escalate=NONE | why=every turn shows it Read resources/ONBOARDING.md first, a file of 285,548 characters; 1 clause added and tested
TRIAGE | Three constructed layouts still misread by the reader of tests | severity=NON_CRITICAL | escalate=NONE | why=0 of 1,985 archived replies have them, Wilson upper bound 0.0019; no rule separates them safely; check B20's replies afterwards
TRIAGE | The 6 reviewer texts are whole but not the same | severity=NON_CRITICAL | escalate=NONE | why=4 seats get the words re-flowed and 1 duplicated severity block; nothing is cut; the run's record does not say the bound was lifted
TRIAGE | Orchestrator lacks the real seat cut-off and a baseline | severity=NON_CRITICAL | escalate=NONE | why=it finds --timeout 3600 and no earlier runs to compare with; whether ps works in its fence is untested
TRIAGE | My first repair form lost 4 anchors of the breaks record | severity=NON_CRITICAL | escalate=NONE | why=the check wants each recorded text exactly once; delivered form keeps all 566 and adds 4 rows, 570 with 0 lost

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/joint_the_orchestrator_run_under_cdsfl_2026-12-25/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
