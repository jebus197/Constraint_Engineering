# Assessment — B20_Orchestrator_CDSFL_Advisory_2026-12-25

Advisory: `experimental_notes/advisories/B20_Orchestrator_CDSFL_Advisory_2026-12-25.txt`, a copy of the file attached to the founder's message of 25 December 2026, 13:05 GMT
Assessed: 25 December 2026
Assessor: CC1 (Claude Opus 5.6), on the founder's instruction of 2026-12-25

The founder's words, verbatim: "Also see the attached Gemini Web advisory to this effect, which you
should also implement as needed. But in short, our orchestrator in this experiment is to run
exclusively under the full CDSFL system prompt, and not anything else. (As should the simulated
subagents for this experiment.)"

## How this advisory is mechanised

B20, the bounded orchestrator run, starts a model in 5 places. Each of them now receives the CDSFL
text as its system prompt and nothing else that the project can choose, and each is held by a test
that calls the code and looks at what would be sent. The reviewers and the orchestrator (1 and 4
below) receive all of it: the core, the text for the subject area, the pattern and the operational
directive. The short calls and those of the immune stages (2 and 3) receive the core and the
operational directive.

1. The 6 stand-in reviewers, `bench/tools/sim_dispatch_shim.py`. The CDSFL text used to reach them
   as an ordinary message, under the instructions the Claude program brings along. For 4 of the 6 it
   was also made to fit the real model of that name: ChatGPT and Gemini lost half of the pattern,
   Codex and DeepSeek all of it, and some of DeepSeek's sentences were reworded. A stand-in is a
   Claude model, so all 6 now get the same whole text, word for word.
2. The short calls of the runner: writing a missing falsifier, the closing sweep, the verification
   and the arbitration. They handed over 1 line of their own or nothing. That line now opens the
   question, and these calls have the CDSFL text as their system prompt as well.
3. The 4 calls of the immune stages, `bench/immune_agents.py`. They went past the stand-in route
   and loaded the operator's own instruction files, hooks and memory.
4. The orchestrator, `bench/tools/orchestrator_sim.py`, which did not exist as a model before. The
   prepared run had a program in its place that wrote down what it would have done.
5. The interaction pattern: `cdsfl` in `bench/cdsfl_registry/composer.py`, 3 layers without the
   first layer of `four_layer`, which is Meta's reasoning method. A run chooses it in its settings.

The tests are the classes `TestEveryModelWorksUnderCDSFLAlone` and
`TestAStandInLeavesWhatIsUnderReviewAlone` in
`bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py` and the file
`bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py`. The deliberate faults in
`experimental_notes/data/deliberate_breaks_2026-12-23.json` show that these tests notice when a part
is taken away again; `scripts/break_it_on_purpose_2026-12-23.py` replays them.

## What no setting takes out

The Claude program adds a few things to every request whatever it is told: a line with its version,
the sentence "You are a Claude agent, built on Anthropic's Claude Agent SDK.", a block of facts
(folder, operating system, model, date, the address of the account) with some short working rules,
and the descriptions of the tools a call may use. So "exclusively" is true of every instruction that
the project can choose, and not of these.

## Section 1 — EXECUTIVE DIRECTIVE — ADOPTED

The Meta half of the founder's ruling of 25 November 2026 is withdrawn by his message of
25 December. Its other half stands: the orchestrator is Fable on the free route, with the CDSFL
system prompt as its core system prompt, in a run like any other simulated experiment.

## Section 2 — CONTEXT & RATIONALE — ADOPTED, REFINED

The conclusion is adopted and the reason is corrected on 1 point. The advisory argues against Meta's
Personal Agent Protocol, a protocol for dealings between consumers and businesses. That protocol was
never part of this harness: its name occurs in no program that a run loads and in no directive.
What stood in the prepared run was a different text from Meta, its structured reasoning method
(premises, execution trace, formal conclusion), as layer 1 of the pattern `four_layer`, and 1 line
in every reviewer's question that named it. Both are out of a run that chooses the pattern `cdsfl`.

The parts the section lists as CDSFL's own were in the harness and stay: falsification, the
classification into HARD and SOFT constraints, the tools of the constraint box in the immune
pipeline, the residual risk with its break-even point, the feedback channel (section 17) and the
divergence directive (section 18) of `bench/directives/universal/cdsfl_operational.md`.

1 cost is stated here because the section does not name it. 7 of the 8 earlier simulated runs on
the same file used `four_layer`, and in those 7 the core reached the reviewers only as a list of its
settings and 5 rules of conduct, 2,503 characters for 27,000. Since 15 October 2026 it goes out
whole, by the founder's ruling of the day before. So a difference between B20 and them may come from
the pattern or from the text. What each run handed over is measured in
`experimental_notes/evidence/what_the_reviewers_were_told_2026-12-25/`.

## Section 3 — OPERATIONAL IMPACT & REBUILD AUTHORIZATION — ADOPTED

A partial rebuild was enough. New or changed: the 5 places above, the loop that wakes the
orchestrator and carries out its word (`bench/tools/cy_actuator_2026-11-03.py`, guarantee G6), the
write protection of `bench/panel_sandbox.py`, which now also closes the copy under review, and the
start route, which gives a run the same place each time it is carried on. The orchestrator's first
real trial also found a fault that all earlier runs share, and it was repaired: the reader of the
replies often gave a reviewer's test to another finding, or to none (`bench/runner_core.py`,
measured by `scripts/where_each_test_went_2026-12-25.py`).
Unchanged: the round loop, the 2 stop gates, the falsifier gate, the scoring, the immune pipeline's
rules and the sealed record.

The rebuild ended the start permission of the morning of 25 December, because a start is allowed
only on files that the board and the slow test files have passed on.

## Section 4 — REQUIRED NEXT STEPS FOR ORCHESTRATOR — ADOPTED

1. Purge: done, as described under section 2.
2. Bind: done. The orchestrator's system prompt is composed by the registry's composer for its seat
   and followed by the operational directive, as for the reviewers.
3. Verify that the parts are intact: checked, and seen at work in 7 dress rehearsals of whole runs
   with made-up answers, the last 2 with every repair in, and in single calls to real models. The
   immune stages ask their questions and read the answers, 13 of 13 in the single calls (Wilson
   0.7719 to 1.0000), which they had not done in the runs since 28 October. The feedback of section
   17 stands in the reviewers' questions from round index 1 on. The divergence directive of section
   18 stands in every question for findings. The sealed record is written at the end of each run,
   with 1 Merkle root over its records.
4. Confirm readiness: the free panel has reviewed the rebuild in 2 rounds, 1 blind and 1 joint, and
   its repairs are in. The board, 370 test files, is the check of the commit that carries this text,
   and the 13 slow test files ran before it, both on the founder's word of 25 December, 22:22 GMT.
   Whether both were green on exactly the present files is answered by `python3
   scripts/suite_record.py may-start`; the start command asks the same and refuses otherwise.

Written under CDSFL note standard v2.0 (26 November 2026).
