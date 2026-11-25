# CDSFL Project — CC1 Configuration

Repository: `/Users/georgejackson/Developer_Projects/Constraint_Engineering/`
Python: 3.13+ | Tests: `python3 -m pytest bench/tests/ -v`

## Command Scripts

### ★ COMMIT AFTER AN AGREED BATCH, NEVER AFTER EVERY FIX — his ruling 2026-11-10

**`commit-after-a-batch-not-after-a-fix` is stated in full in `~/.claude/CLAUDE.md` and is NOT restated here, so the 2 cannot drift apart.** What binds, in short: the unit of a commit is a COMPLETED AGREED BATCH of work, not a completed fix. **The global file previously said the opposite** -- *"at natural milestones ... rather than batching large changesets"* -- which is the literal cause of the cadence he objected to, and it has been replaced rather than annotated because a session reading it after a compaction reverts to per-fix commits.

**THE COST, from this repository's own ledger and not from prose.** Producer: `scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py` over `.cdsfl_tmp/precommit_durations.jsonl`. **RE-RUN THE PRODUCER BEFORE QUOTING ANY FIGURE HERE. The ledger is UNVERSIONED and grows by a row per board, so every statistic over it goes stale immediately -- `git ls-files` reports `.cdsfl_tmp/precommit_durations.jsonl` unknown to git, and it roughly doubled in the 3 days after these figures were first written.** **92 full boards, re-measured 2026-11-22**, mean **1876.858696 s = 31.28 min**, median **1913.0 s = 31.88 min**, sd 626.594258 s, range 128 s to 3143 s (2.13 to 52.38 min), 95 per cent t-interval **[1747.094700, 2006.622691] s**. **23 rows under 120 s are NAMED AND EXCLUDED AS INDETERMINATE**, and the reason is not refusal: a board killed by hand records a short duration and exit 1, which is shape-identical to a fast refusal, so counting them would report an interruption as a verdict. So every avoidable commit spends about **31 minutes** of his 8 cores. **★ AND THE FIGURE THAT GOVERNS PLANNING WAS NEVER PINNED IN THIS FILE AT ALL: the gate REFUSES 44 of 92 = 0.478261**, Wilson [0.379121, 0.579143], Clopper-Pearson [0.372970, 0.584990], 2 routes agreeing to 1.11e-16. About HALF of all boards refuse, so landing 1 batch costs near 2 boards in expectation and not 1 -- which is the number a plan needs and the mean alone never gave. It exceeds its own stated 660 s limit on **89 of 92 = 0.967391**, Wilson [0.908466, 0.988849]. **SUPERSEDED AND NAMED SO A READER WHO REMEMBERS THEM SEES WHICH MOVED:** 2026-11-13, 63 boards, mean 1612.619048 s = 26.88 min, median 1672.0 s, sd 508.9 s, interval [1484.465626, 1740.772469] s, 19 rows excluded; and before that 2026-11-10, 39 boards, mean 1485.03 s, median 1649.00 s, sd 421.29 s, interval [1348.4591, 1621.5922] s. **AND 1 HALF OF THE 2026-11-10 PIN WAS WRONG WHEN WRITTEN, NOT DRIFTED:** it described the exclusion as 13 refusals under 300 s, while the producer has used `INTERRUPTED_UNDER_SECONDS = 120` since commit fc0b2e60 of 2026-11-09, which PREDATES the 2026-11-10 pin. The 13 may itself have been genuine output; the RULE describing it was mis-stated. **THE ARGUMENT IS UNCHANGED AND STRENGTHENED AGAIN: the mean has ROSEN at every re-measurement -- 24.75 min, then 26.88, now 31.28 -- so an avoidable commit costs about 4.4 minutes MORE than the figure this file carried yesterday, and about 6.5 minutes more than the one before it.**

**AND NO TIME LIMIT ON THE GATE.** His ruling: a commit takes as long as it takes, because a broken board refuses the commit by itself and a timer would only add failed commits. The only case a bound helps is a HANG, and the bound in force is derived from the record -- `scripts/cdsfl_sv.py:commit_timeout` returns `max(300, 4 x the max of the last 10 ledger rows)`, about 2.2 h against the measured maximum, which is his own *"multiple hours"* threshold reached from data. **The 660 s figure in `hooks/pre-commit`'s header prose is NOT enforced and must not be enforced.** `bench/tests/test_precommit_gate_cost_2026-09-10.py` is a DIFFERENT instrument and asserts no timing at all -- its own docstring says *"Timing is NOT asserted here"* -- it checks that the declared FILE and TEST COUNTS match the hook.


On `sv` (save state): make qualitative updates to ONBOARDING.md and RECOVERY.md, update memory files, then run `python3 scripts/cdsfl_sv.py --commit --push -m "sv: <description>"` as the final step. The script generates state files, stages all sv-related changes, and atomically commits + pushes in a single subprocess (compaction-safe).

**sv sequential-reading protocol.** ONBOARDING.md, RECOVERY.md, MATHEMATICAL_APPENDIX.md, PAPER.md, CURRENT_STATE.md and project memory files have all grown large enough that a single parallel read inflates context without improving understanding. During sv preparation, read these documents sequentially — top to bottom, one section/chunk at a time — absorb each chunk, decide if it needs updating, then move on. Do NOT fetch several large documents in parallel just to "have them all loaded". The goal is carefully considered updates, not maximum file-awareness. This also reduces API overload risk during the sv window.
**★ SUBAGENT CAP: 6 CONCURRENT, NEVER MORE, ON ANY SINGLE TASK.** His ruling, re-stated 2026-11-13: *"The 'ag' MC command allows you to use up to 6 subagents in your work where any research is needed. Please do not exceed this in your work, as it kills performance on my little M1 8GG Mac mini, which is how I run you."* His machine is a Macmini9,1: 8 logical cores, 8 GiB. The cap is a PERMISSION up to 6 and a HARD CEILING at 6. **AND IT IS STRICTER FOR HEAVY WORK:** 6 is the LIGHT-work number (reading, searching, parsing). Anything importing the project or running tests is HEAVY -- 1 test tree peaks at 364.7 MiB -- and the heavy budget on this machine is 1, not 6. `scripts/local_resource_budget_2026-10-11.py` returns both and names which binds. Delegated work must never invoke the test runner.

On `qc` (quality control): run `python3 scripts/cdsfl_qc.py` and fix reported issues. **It is a DOCUMENTATION SWEEP and takes about 15 s.** It does NOT run the test suite unless you add `--with-suite`, which costs 3.13 h of this machine on the last recorded measurement. Before 2026-11-13 it ran the suite unasked, under a waiter 6.27x shorter than the suite itself, so it could only ever spend 30 minutes and then report that it could not measure anything.
On `rs` (recover): run `python3 scripts/cdsfl_recover.py --record-restore` and rebuild context from output.

## ★★★ THE AUTONOMOUS WORKFLOW TO THE ORCHESTRATOR RUN: WHAT A BATCH IS, HOW THE PANEL IS USED, AND HOW THE TICKET STORE TRACKS IT — his instruction, 2026-11-23T17:31:14+00:00

**WHY THIS IS HERE RATHER THAN IN A NOTE.** He asked for it in this file precisely because this file is re-injected after every compaction, and a long autonomous session compacts repeatedly. His words: *"I presume adding this instruction to your local project Claude.md file will help protect against drift and will help keep you on track better, even if you do compact (which you will) several times through a long autonomous session?"*

**THE OBJECTIVE, AND IT IS SHARED WITH THE FREE PANEL.** His words: *"your job and that of the other models in the free panel is to take us to the start of the orchestrator experiment"*. The panel is not an audience for finished work; it is a participant in reaching that milestone. Full standing goal: `experimental_notes/THE_STANDING_GOAL.md`.

### WHAT A BATCH IS — 10 to 12 ITEMS, MEASURED FROM HIS OWN RECORD

His guidance, and he gave it as a measurable proxy rather than a rule: *"on average each time you have requested my verdict in the tts reports, it usually pans out at between 10-12 verdicts per ask in the tts files? So you can possibly take a quick average over the last month and use that as your guide."*

**MEASURED, 2026-11-23, producer `scripts/what_is_a_significant_batch_2026-11-23.py`.** Treating a morning report and a decisions file of the same date as 1 occasion: **median 11.0 verdicts per ask** over 9 occasions in the spoken corpus, mean 15.333333; and **median 10.5** over 20 versioned files, mean 13.400000. **Both medians land inside his 10-to-12 band, so the recollection is sound.** The mean is higher only because a few asks carried 29 and 30 items, and those were backlog overflows rather than intended batch sizes.

**SO: A BATCH IS ABOUT 10 TO 12 ITEMS**, with 1 addition of mine — **anything that changes WHEN A LIVE GATE REFUSES goes to the panel regardless of size**, because a wrong gate change is not visible until it refuses something it should not.

**THE CAVEAT IS RECORDED RATHER THAN BURIED:** verdicts-put-to-him is not the same quantity as work-batch-size. He offered the first as a proxy for the second. It is used as he directed; the distinction is stated so a proxy does not quietly become a fact.

**AND COMMIT ONCE PER BATCH, NEVER PER FIX** — `commit-after-a-batch-not-after-a-fix`, stated in full at the head of this file. At a measured mean board of about 34 minutes and a refusal rate near 0.47, an avoidable commit is about an hour of his 8-core machine in expectation.

### HOW THE PANEL IS USED

**EVERY BATCH GOES TO A FREE PANEL BEFORE IT LANDS, THEN WHAT THE PANEL PROPOSES IS TESTED BEFORE ANY OF IT IS ADOPTED.** A panel's proposal is a hypothesis, not a fix.

**THIS WAS MEASURED AND I FAILED IT.** `scripts/was_the_panel_line_ignored_2026-11-23.py` imports the commit gate's own predicate rather than re-implementing it: **7 of 10 commits landed with no useful panel round**, Wilson [0.396778, 0.892209], and the lapse was **CONSECUTIVE -- 6 in a row**. The gate printed a line saying so every time and I walked past it, because the line was built advisory. **On 2026-11-23 a board was KILLED 70 seconds in rather than ignore that line again. That is the standard.**

**FREE SEATS ONLY: leave `PANEL_ONLY` UNSET.** Paid dispatch needs his express authorisation and a committed ledger entry. The free seats are `cc2` and `fable` on the Max subscription.

**THE DISPATCHER'S REFUSALS ARE HONOURED, NOT OVERRIDDEN.** A blind round owes a joint round, and a joint brief must QUOTE 240 contiguous characters of each parent reply, because pointing a seat at a directory is not exposure and nothing checks that it read it. `PANEL_SKIP_TOPOLOGY=1` exists and is not used.

**BRIEFS ARE VALIDATED BEFORE DISPATCH:** `python3 scripts/panel_brief_validate.py <brief>`. It re-executes every declared figure. A figure true only of the working tree may NOT be declared, because the validator runs producers bare and bare means HEAD -- state both figures with their revisions named instead.

**WHAT THE PANEL IS WORTH, from the 2026-11-23 rounds:** it refuted 2 claims already written into the task list, found a hole in a predicate I had just widened that let a script WRITE on `--help`, and showed that a Wilson bound I had reported was a function of my own polling interval rather than of the world. Each was reproduced by execution before being accepted. **Seats also disagree, and disagreement is kept rather than smoothed.**

### THE TICKET STORE IS THE TRACKER, AND MY USE OF IT WAS MEASURABLY POOR

**HIS CONCERN, VERBATIM:** *"although you are clearly making good progress, I am not confident that you are always using the ticket store in the originally designed/intended way, which may result in things being overlooked, panel rounds being skipped, old/resolved issues being revisited, and or work already built being revisited and/or not implemented."*

**HE IS RIGHT, AND THE FIGURES ARE WORSE THAN AN IMPRESSION.** Measured 2026-11-23 over 3,602 distinct tickets:
- **`pf` holds 2,885 of 3,602 = 0.801 of the store.** The other kinds are nearly unused: `fr` 145, `qs` 141, `disc` 126, `wr` 63, `stm` 55, and **`frx` 1**.
- **On 2026-11-23 I created 3 tickets and used 1 of the 9 available kinds.**
- **3,046 of 3,602 tickets carry NO `task_ref` = 0.845641**, Wilson [0.833475, 0.857071]. A ticket with no issue ID cannot be reached from its entry, which is exactly how an item gets overlooked.
- **0 tickets lack a hash id**, so that half of his ask was already satisfied by `tid_of`.

**THE 9 KINDS ALREADY EXIST — HE IS NOT MISSING ONE.** `KINDS = ('fr', 'frx', 'pf', 'qs', 'wr', 'stm', 'disc')` plus the legacy aliases `dis` and `ds` which normalise to `disc`. The defect was never the vocabulary; it was that 8 of 9 went unused.

**WHAT EACH IS FOR, in his framing of 2026-11-23:**
- **`fr`** feature request -- new proposal, from him or from me or from a seat.
- **`frx`** fix request -- **in this context specifically, where I have built a fix and the free panel has proposed a fix TO MY FIX.** This session produced at least 3 genuine cases and filed 0 of them.
- **`pf`** proposed fix against an observed defect.
- **`qs`** question -- anything without a definitive answer yet, asked by me, by him, or by a seat; also a fix not yet implemented or not yet tested.
- **`wr`** work remaining -- BUILT but not yet applied, implemented or committed to the runners and the branch.
- **`disc`** discussion request -- normally his, but until the orchestrator run it also covers anything I judge worth putting to the free panel.
- **`stm`** statement -- fits no other category but still requires an action from me.
- **CLOSED** -- settled, and rendered with strikethrough in the task list so a resolved item is visible as resolved at a glance.

**MULTIPLE KINDS ARE ALLOWED; THE FIRST ONE FILED DECIDES WHERE IT LIVES.** His rule: an issue may be both an `frx` and a `qs`, and to avoid duplication it is listed primarily under the first status it was issued with.

**★ A DISTINCTION HIS WORDING COLLAPSES AND THE STORE DOES NOT, so it is named here rather than implemented wrongly.** He calls all of these "status types". In the store, **KIND** (`fr`/`frx`/`pf`/`qs`/`wr`/`stm`/`disc`) and **STATUS** (`OPEN`/`CLOSED`/`MERGED`/`WITHDRAWN`/`DEPRECATED`/...) are SEPARATE FIELDS, and `tid_of` digests the KIND -- so re-kinding a ticket gives it a different identity, while re-statusing it does not. Treating CLOSED as a 9th kind would therefore mint duplicate identities for every item that closes. **CLOSED is a status; the other 7 are kinds.** Everything he asked for is expressible without changing the schema.

**THE RULES THAT BIND, going forward:**
1. **Every ticket carries BOTH identifiers**: a `task_ref` issue code and the `tid` hash. `TicketStore.propose` derives the hash; the `task_ref` is mine to supply and is the half I have been omitting.
2. **READ THE STORE BEFORE STARTING WORK**, not only when closing. `scripts/register.py --kind <k>` searches it. The purpose is to stop re-fixing what is fixed and to stop rebuilding what is built but unapplied.
3. **CLOSED IS TOOL-ONLY AND NEEDS A VERIFICATION.** `close()` refuses without one, and the verification must name TEST files -- a script is not evidence that anything was run. **I made that error 3 times on 2026-11-23 alone.**
4. **Closing an entry means closing its ticket too.** 2 surfaces, and `scripts/raise_an_entry_2026-11-02.py --entry <code>` checks all 7 surfaces an entry must reach.
5. **A proposal tested and found WRONG closes as REFUTED, not FIXED.** B212's defect split and a Wilson bound of mine were both refuted on 2026-11-23; recording either as fixed would be a false record.

**★ THE ONE GENUINE GAP, AND IT IS A STATE RATHER THAN A KIND.** He asked whether he was missing something. He is not missing a kind, but nothing in the store records **whether a ticket has been through a panel round** -- which is precisely the lapse his own instruction is written to prevent, and precisely the one measured at 7 of 10. `wr` covers built-not-applied; there is no equivalent for applied-not-reviewed. That is the thing to add, and it is a FIELD on the existing schema rather than a new kind.

**★ AND THE HONEST LIMIT OF WRITING ANY OF THIS DOWN, which is his own ruling turned on his own proposal.** `no-word-numbers` records that *"The failure was never the absence of a rule or a checker; it was never running the checker."* An instruction in this file protects against DRIFT -- forgetting across a compaction -- and it does NOT protect against NON-USE. What actually changed behaviour on 2026-11-23 was a GATE: the dispatcher refusing a blind round, the note lint refusing a commit, the unreached-producer ratchet refusing a batch. **So this section is necessary and is not sufficient, and the ticket discipline above is owed a mechanical check rather than a resolution to remember it.**

## ★★★ THE PRIORITY ORDER TO B20, AND THE 2 TRIAGE AXES — his instruction, 2026-11-24

**WHY IT IS IN THIS FILE.** He asked for it here by name, in the same terms he used
for the autonomous-workflow block above: *"You can write this into your local
project CLAUDE.md file, so you don't suddenly forget to do it."* A long autonomous
session compacts repeatedly, and an ordering that lives only in a scratchpad file
is an ordering that survives until the next reboot. **The canonical statement, with
the measurements behind it, is `experimental_notes/THE_PRIORITY_ORDER_TO_B20_2026-11-24.md`
— 143 lines, in the repository rather than on a Desktop or in a temporary
directory. This section is the pointer and the 3 rules; it is NOT a second copy of
the reasoning, so the 2 cannot drift apart.**

### THE ORDER IN FORCE until the bounded-orchestrator run has executed and been recorded

- **PRIORITY 1 — B20's DRY-RUN ARM** (the bounded orchestrator run, human-review
  switch ON, act switch still DEFERRED). Land the staged batch behind **1** commit,
  free panel first, full board immediately before launch, then execute and record.
  Nothing else is the primary focus until that record exists.
- **PRIORITY 2 — anything that would make that run INVALID, UNSAFE OR
  UNINTERPRETABLE.** This is the **only** class permitted to interrupt Priority 1.
  Known members as of 2026-11-24: **0**.
- **PRIORITY 3 — recorded and explicitly NOT WORKED.** Board-cost and screen
  optimisation, ordinary ticket batches that do not touch the run, documentation and
  registry tidying, and anything newly found that B20 does not need.

**★ THE 1 SENTENCE OF THE EXTERNAL ADVISORY THAT MUST NOT BE READ LITERALLY.** Its
*"Do not raise or expand new work that is not required for B20"* would, read alone,
suppress FINDING things and gut the 5-step cycle this project runs on. Read with its
own next clause — *"surface it, park it, continue"* — it means do not WORK them.
**FIND and RECORD always; WORK only in turn.**

### THE 2 TRIAGE AXES — use them on every ticket, from now on

His instruction was a status marking issues critical, blocking, non-blocking and
non-critical, used immediately. **THOSE 4 WORDS ARE 2 ORTHOGONAL QUESTIONS, NOT 1
SCALE**, and `bench/ticket_store.py` carries 1 field for each:

| axis | field | values | means |
|---|---|---|---|
| how much it matters | `severity` | `CRITICAL`, `NON_CRITICAL`, empty | empty is **UNTRIAGED**, which is not a verdict |
| what it stops | `blocks` | a milestone such as `B20`, or empty | **milestone-relative** |

Set them with `set_severity(tid, severity, why)` and `set_blocks(tid, milestone, why)`.
**Both REFUSE a reason under 12 characters**, because an untriaged item relabelled
without a reason is worse than one left untriaged. `triage()` derives the 5 buckets
and `blocking_milestone(m)` lists what blocks a named milestone. **THE BUCKETS ARE
DERIVED, NEVER STORED**, so they cannot drift from the axes.

**★ THE PRE-EXISTING `blocker` FIELD IS LEFT EXACTLY AS IT IS.** It encodes his own
STRICTER definition — no other work could proceed until it cleared — and
`declare_blocker` refuses to set it while any other ticket is workable. Measured:
**0 of 7927 rows carry a non-empty `blocker`**, Wilson [0.000000, 0.000484] on 2
routes agreeing to 2.17e-19. His new sense is milestone-relative and far looser, so
reusing the field would have fired that refusal on every ticket. 2 senses, 2 fields,
neither weakened. Guard: `bench/tests/test_the_two_triage_axes_bind_2026-11-24.py`,
14 tests, 4 of 4 mutations red. Entry B269 THE 4 TRIAGE WORDS NAME 2 ORTHOGONAL AXES.

**NON-CRITICAL AND NON-BLOCKING ITEMS ARE FULLY RECORDED AND NEVER BLOCK PROGRESS**,
which is what he asked for in as many words. The store already recorded every one;
what it could not do was SAY SO.

### AND THE KIND STILL HAS TO BE CHOSEN, because 8 of 9 went unused

Severity and `blocks` are orthogonal to **KIND** as well. The autonomous-workflow
section above measures `pf` at 2,885 of 3,602 tickets and `frx` at **1**. A panel
proposing a fix TO MY FIX is an `frx`; a question is a `qs`; built-but-unapplied is
`wr`. **Every ticket carries BOTH identifiers — a `task_ref` entry code and the
`tid` hash** — and 3,046 of 3,602 carried no `task_ref`, which is precisely how an
item gets overlooked.

## Key Documentation

- `experimental_notes/CDSFL_Agent_Operational_Plan.md` — **AGENT OPERATIONAL TRACKER** for the Exp 40–54 arc + Bench Run 2. Self-consumption note: terse, actionable, dynamically updated. **This repo copy is CANONICAL**; `~/Desktop/CDSFL_Agent_Operational_Plan.md` is the byte-identical mirror and still the convenient one to open. The repo copy wins because the tracker carries the recovery path, and an unversioned file on one machine's Desktop is a single point of failure. **FIRST READ on compaction** — it names the exact resume pointer, per-experiment target-article matrix, standing Exp-39→Exp-40 gap-closure list, and multi-tool cross-verification pairings.
- `docs/GLOSSARY.md` — every term, acronym, Greek letter defined
- `docs/ARCHITECTURE.md` — system components and data flow
- `experimental_notes/Exp36_Ground_Truth_Reference_2026-04-08.md` — **CANONICAL EXECUTION PLAN** (Section XI). 4-phase plan: A (Exp 36 resume, 5 fixes), B (reference runner + CC2 architecture), C (Bench Run 2, 27 STEM tasks), D (docs/outreach). READ ON RECOVERY.
- `docs/REPRODUCING.md` — how to replicate experiments
- `docs/CURRENT_STATE.md` — machine-generated state snapshot (produced by sv script)
- `docs/MATHEMATICAL_APPENDIX.md` — mathematical framework (1991 lines, Stage 6 literature-calibrated extension added 14 April 2026)
- `resources/ONBOARDING.md` — full project history and context
- `resources/RECOVERY.md` — pending work and recovery protocol

## Model Confer Dispatch

Panel composition (current as of 2026-05-10, smoke-tested):

- `cc2` = Claude Opus 4.7 via CLI piped mode (`claude -p`), Max subscription
- `cx` = Codex GPT-5.3 via OpenRouter API (`openai/gpt-5.3-codex`) — a DISTINCT model from `cgpt` since 2026-09-20, on the founder's ruling. Before that both pointed at `openai/gpt-5.5`, so the panel had 4 architectures and reported 5.
- `ge` = Gemini 3.1 Pro Preview via OpenRouter API (`google/gemini-3.1-pro-preview`) — moved from direct Google API to OpenRouter on 2026-05-10 to draw on existing OpenRouter credits at identical pricing
- `cgpt` = ChatGPT GPT-5.5 via OpenRouter API (`openai/gpt-5.5`)
- `ds` = DeepSeek V4 Pro via DeepSeek direct API (`deepseek-v4-pro`) — upgraded from R1-0528 on 2026-05-10; the older `deepseek-reasoner` is no longer listed by DeepSeek
- `fable` = Fable 5.1 via CLI piped mode, Max subscription — a 6th seat, free, and undocumented here until 2026-09-20

All models run under latest CDSFL directives as system prompt. Combinable: `cx ge cc2`.
CDSFL directives: `bench/directives/universal/cdsfl_core_formal.md`
Composer: `bench/cdsfl_registry/composer.py`

Smoke-test record (2026-05-10, prompt: anchor "17 is prime", schema-conforming JSON with verdict/reasoning/falsification fields): all four upgraded routes returned `verdict=CONFIRMED` with non-empty reasoning and falsification, total wall-clock 36.8s sequential.

## Metacognitive Commands (MC)

- `fr` = FEATURE REQUEST. Marks a new proposal, from the founder or from CC1, as a ticket in the project ticket store (`bench/ticket_store.py`). It stays OPEN until it is implemented, merged or rejected, exactly as a Firefox Bugzilla feature request behaves, and only the founder may REJECT one. Founder instruction 2026-10-17.

- `frx` = FIX REQUEST. **Founder ruling 2026-11-13, and it exists to end a collision he named himself:** *"'fr' to my eyes can sometimes be read as 'feature request', or 'fix request'. What I propose going forward is that a fix request should be marked by me as a 'frx' and a feature request should remain as 'fr'. We only need to do this going forward. It does not need to be applied to the historical record, providing we document the change in our docs appropriately."* **FORWARD-ONLY: the 311 historical rows filed under `fr` are NOT re-kinded**, because re-filing them would rewrite what he meant then from what he means now, and his ruling says so in as many words. **THE DEFECT THAT HAD TO BE FIXED FIRST WAS NOT THE PREFIX.** `fr` is a prefix of `frx`, so the obvious worry is that the alternation swallows the longer token; driven both ways it does not, because Python backtracks when the suffix fails. What made his FIRST USE invisible was the marker's SUFFIX, which admitted a colon, a closing bracket, a spaced dash or end-of-line -- and he wrote `frx (`. **The widening was measured before it was made**, since adding to an accepting pattern is a loosening: over all 895 of his annotations it changes exactly 1 verdict, 0.001117, Wilson [0.000197, 0.006302], Clopper-Pearson [0.000028, 0.006209] on 2 agreeing routes, and that 1 is his own `frx` sentence. 0 false positives in 895. Guard: `bench/tests/test_frx_is_its_own_kind_2026-11-13.py`, 6 tests; mutations `scripts/the_frx_kind_mutations_2026-11-13.py`, 5 of 5 red.
- `pf` = PROPOSED FIX. Marks a proposed repair against an observed defect as a ticket. **He proposed `pr` for this and `pr` WAS ALREADY TAKEN** -- his own command list defines `pr` as a full panel review, and 4 of 4 of his real panel-review usages were harvested as proposed fixes before the marker was changed, which would have turned every panel order into a ticket. `pf` collides with nothing in any of the 3 command lists. He may overrule the naming; the collision is the reason, not a preference.
- `qs` = QUESTION. Founder instruction 2026-10-19: a question carries its own hashed identity in the registry, exactly as `fr` and `pf` do, tied to what it asks about through `task_ref`, `subjects` and `anchor`. Its resolution is an ANSWER, not a build. One sentence recorded as a question and as a proposed fix takes 2 distinct identities, because `tid_of` digests the kind. Built in `bench/ticket_store.py` (`KINDS`), read by `scripts/harvest_tickets_2026-10-17.py`, searchable via `scripts/register.py --kind qs`. Guard: `bench/tests/test_a_question_is_its_own_kind_2026-10-19.py`, 15 tests, 3 mutations red. In the UX build questions belong in a discussions section through a facility such as Discourse — recorded as a DISCUSSION at the foot of the master task list, not a build.
- `disc` = DISCUSSION. Founder instruction 2026-10-30, proposed as `ds`, renamed `dis`, then settled as `disc` the same night: *"Yes use disc"*. `ds` collided with the DeepSeek seat in the dispatch table above; `dis` collided with the stdlib disassembler in the tool box above (5 of 7 transcript appearances, and the 2 rates are indistinguishable at Fisher p = 0.423810, so the case was never rate -- it was NAMESPACE). **`disc` collides with neither**: 0 of his 794 annotations and 0 of 2 transcript appearances in a colliding sense, and the word boundary keeps it out of "discussion", "discuss", "discard" and "disclose", checked by execution. A discussion resolves by being talked through, not built; it is the default for an unmarked comment that does not end in a question mark, reaching 515 of 703. `ds` and `dis` are retained as LEGACY ALIASES normalised to `disc` on read, each carrying 93 rows, and the map is FLAT rather than a chain. All 3 spellings are refused as chat markers. **BOTH READERS NORMALISE**, which was a live defect until 2026-10-31: the legacy map was applied only on the trailing-marker path, so an OWN-LINE `ds` came back raw -- and the own-line form is what 59 of his markers use. Guard: `bench/tests/test_the_ds_kind_is_confined_to_his_annotations_2026-10-30.py`, 71 tests, 19 of 19 mutations red.
- `an-identifier-never-travels-alone`: **stated in full in `~/.claude/CLAUDE.md` and NOT restated here, so the 2 cannot drift.** In short: never print an entry code or a ticket hash to him without a short descriptor in the same sentence. Note standard Rule 32 already said this and was scoped to delivered DOCUMENTS only; it now covers chat, commit messages and briefs. Measured 2026-11-10 over every assistant text block in the transcripts: **8288 of 10496 codes printed bare, 0.789634**, Wilson [0.781732, 0.797325]. The repair is AVAILABILITY -- `scripts/task_list_markers.py:open_roster` and `hooks/task_list_pulse.py` inject `CODE descriptor` for every OPEN entry into every turn, so there is no lookup to skip. Guard: `bench/tests/test_an_entry_code_never_travels_alone_in_chat_2026-11-10.py`, 13 tests, 6 of 6 mutations red.
- `never-paraphrase-inside-quotation-marks` — Founder ruling 2026-10-19: *"If you quote me, it must be verbatim!"* Anything inside double quotation marks attributed to him must be a byte-exact lift from a named source, never retyped from memory. Where the exact words are not to hand, describe the position with NO quotation marks.

Both markers are read out of chat AND out of his annotated replies by `scripts/harvest_tickets_2026-10-17.py`. **THE CHAT HALF WAS BROKEN FROM THE START AND ITS JUSTIFICATION DOES NOT SURVIVE MEASUREMENT — corrected 2026-10-28.** It was justified on the grounds that 0 of his 579 recorded annotations mention the bounded-orchestrator question he has asked 3 times, because it exists only in chat. The first half of that is true and the inference was not. The function returned 0 rows for every window back to 2026-08-01: its prefilter required a leading double quote and knew only `fr` and `pf`, so `qs` and `wr` — 2 of the 4 kinds, `qs` being the one he instructed on 2026-10-19 — could never be harvested. Repaired with a prefilter that is a PROVABLE SUPERSET of the decision, because the decision runs on decoded text and a prefilter on raw JSON where the token is followed by a closing quote. **THE LOSS WAS LATENT, NOT REALISED, AND THOSE ARE 2 SEPARATE FACTS:** decoding all 1,185 candidate lines across 249,664, the number of messages whose text actually RAISES a marker is **0**, so 0 of 0 genuine proposals were lost. Fixing the prefilter alone also made it reachable and useless at once — 24 of the first 31 rows were this session's own Stop-gate output quoted back, which would have had the register filing its own prodding as new work — so citation, harness-echo and code-span filters were added. **AND IT STILL CANNOT DO THE JOB IT WAS JUSTIFIED BY**, because the bounded-orchestrator question carries no marker and no marker-gated reader can reach it. Raised as `qs:bb639f25d8ef` for his ruling. Producer: `scripts/the_chat_half_was_blind_2026-10-28.py`. **RAISE CHAT ITEMS WITH `TicketStore.propose_from_chat`, WHICH DERIVES THE ANCHOR.** All 5 questions raised by hand on 2026-10-27 carried neither a `task_ref` nor an `anchor`, so 4 were decided by the subject tier on 1 shared identifier and had to be re-raised; the escape hatch was documented and simply not used. 317 of 2,858 tickets carry no identity, 0.110917 Wilson [0.099922, 0.122956], ratcheted by `bench/tests/test_an_identity_is_derived_not_remembered_2026-10-28.py`. The subject tier now also respects `kind`, as every other tier in `propose` already did (`pf:b705bdbab3a9`, CLOSED). A ticket's state is RECORDED, never inferred, and CLOSED is tool-only -- `close()` refuses without a verification. A Stop gate (`~/.claude/hooks/ticket_queue_gate.py`) prods until every ticket is resolved and refuses at most once per commit so it cannot loop.


Single-letter and short commands that direct model behaviour. Combinable
(e.g. `p a e d` = P-pass, analyse, extrapolate, discuss). Full reference:
`docs/REPRODUCING.md` § Metacognitive Commands.

| Cmd | Action |
|-----|--------|
| `y` | Yes / approved |
| `cy` | Continue the work AND apply live-experiment monitoring discipline: while any experiment/process runs, monitor ~every 60 s; on anything screwy/off, pause it, FFAFP (analyse with all tools), fix, then resume; always keep a terminal window open tailing the running experiment's full current output for the founder. (Standing directive 2026-05-18.) |
| `d` | Discuss before proceeding |
| `p` | P-pass — Popperian falsification (iterative: identify, fix, falsify, repeat) |
| `a` | Analyse dispassionately |
| `e` | Extrapolate beyond immediate domain |
| `f` | Find, Follow, Analyse (with available tools), Fix, P-pass (five-step cycle) |
| `sy` | Use all available mathematical and STEM tools (SymPy, Wolfram, SciPy, NumPy, z3, uncertainties, mpmath) in analysis |
| `t` | Send output to TTS file |
| `c` | Confer with another model, mutual P-passes until convergence |
| `sv` | Save state — run `python3 scripts/cdsfl_sv.py`, update recovery docs, commit |
| `qc` | Quality control — run `python3 scripts/cdsfl_qc.py`, fix reported issues. Documentation sweep, about 15 s; `--with-suite` adds the full suite at 3.13 h |
| `rs` | Recover state — run `python3 scripts/cdsfl_recover.py --record-restore`, **capture and report its exit code**, then rebuild context (git, OB session-context, tracker, RECOVERY, MEMORY, and the MC table above) |
| `re` | External research (web search, arXiv, Semantic Scholar) |
| `rt` | Read all recovery resources + continue |
| `r` | Re-read key context files |
| `x` | Override sleep/rest warnings |
| `sth` | Synthesise — consolidate findings into a coherent whole |
| `rg` | Regain full context on named topic — re-read anchoring memory files, canonical docs, and experimental notes before producing new output. Name the resources consulted. |
| `ag` | Use agents to parallelise independent work (e.g. parallel confer dispatch) |
| `sq` | Sequential — strictly one tool call at a time, no parallel batches. Avoids stressing Anthropic servers during long runs. Sub-agents inherit the same constraint. |
| `ag` budget | **UP TO 6 CONCURRENT SUBAGENTS ARE PERMITTED ON ANY ONE TASK — his ruling 2026-11-06, entry B134, re-issued 2026-11-09. THE NUMBER IS WRITTEN HERE ON PURPOSE:** a rule that makes you run a script to discover its own limit is read as a prohibition, which is what happened. **6 is the LIGHT-work figure** (reading, searching, parsing). **HEAVY work — anything importing the project or running tests — is memory-bound and was 1 on 2026-11-09**, because 1 pytest tree peaks at 364.7 MiB against 1416.9 MiB of live headroom; the stricter of the 2 governs and `binding_agent_cap` says which. Confirm with `python3 scripts/local_resource_budget_2026-10-11.py`. **NEVER cite the 6 as measured:** no script relates subagent count to any outcome, searched twice. **THE ACTUAL GATE IS THE BRIEF, NOT THE NUMBER:** `~/.claude/hooks/local_resource_budget.py` (PreToolUse on Agent/Task/Workflow) **exits 2** unless the brief carries `HYPOTHESIS:`, `FALSIFIED BY:` and `WHY NOT ONE CONTEXT:`. Write those 3 lines and fan out. |
| `pr` | Panel review — dispatch the full model panel (cc2, cx, ge, cgpt, ds) on a completed analysis or design question under sy, sth, f, e, d, t. NO compelled convergence: each model gives an independent verdict + its strongest falsification; disagreement is preserved as information; CC1 actively participates with its own position and synthesizes the range. Mirror to TTS. |

### Model Confer Dispatch (combinable)

| Cmd | Model | Route | Identifier |
|-----|-------|-------|---|
| `cc2` | Claude Opus 4.7 | CLI piped mode (`claude -p`), Max subscription | `opus` |
| `cx` | Codex GPT-5.3 | OpenRouter API | `openai/gpt-5.3-codex` |
| `ge` | Gemini 3.1 Pro Preview | OpenRouter API | `google/gemini-3.1-pro-preview` |
| `cgpt` | ChatGPT GPT-5.5 | OpenRouter API | `openai/gpt-5.5` |
| `ds` | DeepSeek V4 Pro | DeepSeek direct API | `deepseek-v4-pro` | **SEAT ONLY — the discussion marker is `disc`, renamed twice on 2026-10-30 to end this collision** |
| `fable` | Fable 5.1 | CLI piped mode (`claude -p`), Max subscription | `fable` |

Example: `cx ge cc2` = confer with all three on current task. Updated 2026-05-10 (panel rotation: 4.6→4.7, 5.4→5.5, R1-0528→V4 Pro, Gemini route Google direct→OpenRouter).

## Local Tool Constraint Box

CC1 (this instance) and all CC2 sub-agents operate within a defined tool envelope.
The tool output IS the evidence. LLM reasoning selects and interprets tool output — it does not substitute for it.
If the tools cannot verify a claim, the claim is UNVERIFIABLE — escalate, do not guess.

### STEM / Mathematical Tools (Python)

| Tool | Import | Use When |
|------|--------|----------|
| SymPy 1.14.0 | `import sympy` | Algebraic manipulation, symbolic calculus, equation solving, simplification, limit/series analysis. **Default for any mathematical claim.** |
| z3 4.16.0 | `import z3` | Constraint satisfaction, formal verification, SAT/SMT problems, logical entailment, bound checking. **Default for logical/constraint claims.** |
| NumPy 2.0.2 | `import numpy` | Numerical arrays, linear algebra, FFT, random sampling, vectorised arithmetic. |
| SciPy 1.13.1 | `import scipy` | Optimisation, integration, interpolation, signal processing, statistical tests (scipy.stats). |
| statsmodels 0.14.6 | `import statsmodels` | Regression diagnostics, hypothesis tests, time series (ARIMA, ADF), GLM, survival analysis. |
| mpmath 1.3.0 | `import mpmath` | Arbitrary-precision arithmetic, special functions, numerical verification of symbolic results. |
| uncertainties 3.2.3 | `import uncertainties` | Error propagation, measurement uncertainty, automatic partial derivatives. |
| pint 0.25.3 | `import pint` | Dimensional analysis, unit conversion, quantity arithmetic with units. **Default for dimensional consistency checks.** |
| astropy 7.2.0 | `import astropy` | Physical/astronomical constants, unit conversion, coordinate transforms. Use for constant verification and SI/CGS conversion. |
| PuLP 3.3.0 | `import pulp` | Linear programming, integer programming, constraint optimisation modelling. |
| pandas 2.3.3 | `import pandas` | Data frames, time series aggregation, pivot tables, merge/join operations. |
| Wolfram (connector) | `mcp__<connector-id>__WolframAlpha`, `...__WolframLanguageEvaluator`, `...__WolframContext` | Natural-language queries, Wolfram Language, knowledge base. **The old `mcp__Wolfram__*` prefix matched NOTHING and is corrected here on the founder's approval, 2026-09-17**: the connector's tools carry a per-installation identifier, not the word Wolfram, which is why every call still raises a permission prompt. Use for cross-validation of SymPy results, or when Wolfram Language is more natural than Python. Seats and agents use the local Engine instead, through the serial gate. |

### Code Analysis Tools (Python)

| Tool | Invocation | Use When |
|------|-----------|----------|
| AST (stdlib) | `import ast` | Parse Python source, inspect structure, detect dead code, trace call graphs, verify imports. **Default for structural code claims.** |
| pytest 8.4.2 | `python3 -m pytest` | Run test suites, verify fixes don't break existing tests. |
| ruff 0.15.9 | `python3 -m ruff check` | Fast linting — unused imports, style violations, potential bugs. |
| mypy 1.19.1 | `python3 -m mypy` | Static type checking — signature mismatches, type errors, unreachable code. |
| bandit 1.8.6 | `python3 -m bandit` | Security-focused static analysis — injection, hardcoded secrets, unsafe deserialization. |
| dis (stdlib) | `import dis` | Bytecode disassembly — verify control flow, optimisation claims, dead branches. |
| inspect (stdlib) | `import inspect` | Live object introspection — verify signatures, source locations, inheritance. |
| difflib (stdlib) | `import difflib` | Structural diff — verify claimed code changes, detect semantic duplicates. |
| crosshair 0.0.102 | `import crosshair` / `crosshair check` | Symbolic execution via z3 — counterexamples for type/contract/assert violations in Python functions. **Default for behavioural code claims** (function contract or invariant verification). |

### Claude Code Native Tools

Bash, Read, Write, Edit, Grep, Glob, WebFetch, WebSearch — full STEM tool access.
CC1 permissions: `.claude/settings.json` auto-approves all native + MCP tools.
CC2 permissions: `--allowedTools Bash Read Write Edit Grep Glob WebFetch WebSearch` in CLI dispatch.
Both instances have unrestricted access to all tools for STEM research, source inspection, and modification.

### When to Use What

- **Mathematical claim** → SymPy first, z3 if constraint/logic, Wolfram to cross-validate
- **Statistical claim** → scipy.stats or statsmodels, NumPy for computation, pandas for data
- **Code correctness claim** → AST parse + Read source + pytest run
- **Code quality claim** → ruff + mypy + bandit
- **Behavioural code claim** (function invariant / contract) → crosshair (symbolic execution via z3)
- **Logical/constraint claim** → z3
- **Measurement/uncertainty claim** → uncertainties + mpmath for precision
- **Dimensional/unit claim** → pint (default) or astropy.units for astronomy
- **Optimisation/LP claim** → PuLP
- **Stoichiometry claim** → regex + collections (no external dep), or pint for unit-bearing balances
- **Any claim** → if tools can verify it, tools MUST verify it before verdict

### The primary/secondary falsifier rule (built 2026-10-31, and it was already his)

**HIS INSTRUCTION, 2026-10-31:** *"Isn't a better rule to use an equivalent secondary falsifier/tool when such tools are available, and if not to default exclusively to using the primary only?"*, qualified in the same message to cover a secondary that *"cannot be installed from the curated list"*.

**IT WAS ALREADY HIS RULING AND NOTHING ENFORCED IT FOR 44 DAYS.** 2026-09-28: *"Wolfram (when available) however should remain the secondary falsifier ran against any output produced from the installed Open Source tools and should never be considered the primary falsifier route."* And 2026-09-17, on unavailability: *"The only exception is when a tool may be literally physically unavailable to a model/agent, in which case it should also fall back exclusively to the Open Source tools it does have access to."*

**THE RULE, as code in `bench/falsifier_pairing.py`.** A claim gets a PRIMARY. A SECONDARY is consulted only where a candidate is INDEPENDENT of it — a different `independence_class` AND not the same verifier function. A paid route is never selected without `allow_paid`, which nothing sets. An independent candidate that is in the curated list but NOT installed is reported with its `package_hint` rather than silently skipped. Where no secondary survives, the primary stands ALONE **and the record says so** — the saying-so is the operative half, because an unmarked single-tool verdict is indistinguishable from a corroborated one. It NEVER overrides the primary: a disagreement is recorded as a disagreement.

**WHY INDEPENDENCE AND NOT COUNT.** `statsmodels` and `scipy` both resolve to the identical verifier `_verify_statistical`, so the canonical 2-tool pair for a statistical claim was **1 function called twice**. Every same-formulation cross-check run on 2026-10-31 agreed to machine precision and caught nothing; all 3 errors actually caught came from a different ROUTE to the quantity. **That evidence is WEAK and labelled so:** n = 7, post-hoc classification, selection risk running toward the flattering conclusion. Consistent with the rule, not a test of it.

**WHAT WAS MEASURED** (`scripts/the_secondary_falsifier_rule_2026-10-31.py`, exit 0, every figure on 2 tools). The B-Cell dispatch ended its loop with `break  # First definitive result wins`, so it was **SINGLE-TOOL BY CONSTRUCTION** and no secondary existed anywhere. `install_check` and `package_hint` sat on 19 of 21 manifest entries and were read by **0 lines of product code — 0 of those 19, Wilson [0.000000, 0.168179]** — the curated list already existed as data nothing reached, which is the answer to the curated-list question. Coverage across the live domain configs rose **15 of 30 → 27 of 30**, Wilson [0.743789, 0.965400].

**THE WOLFRAM GAP, CLOSED.** `wolfram_verify` is a host-side tool in `bench/openrouter_tools.py`: the remote model asks, THIS MACHINE evaluates through the serial gate, this machine returns the answer. No remote model installs anything or touches the licence. Before it, the panel offered 10 host-side tools and none reached Wolfram, so the 4 seats without a shell could not obey the 2026-09-28 ruling **by construction**. `secondary_only = true` keeps Wolfram out of every primary pool — without it the manifest entry would have made it position 13 of the `mathematical` order and therefore a primary route. **The stored-falsifier refusal in `bench/falsifier_verify.py` is untouched** and its 2 technical reasons do not apply to a host-executed panel tool.

**GUARD:** `bench/tests/test_the_secondary_falsifier_rule_2026-10-31.py`, 54 tests offline and 60 with the kernel allowed, **14 of 14 mutations red** (`scripts/the_secondary_falsifier_mutations_2026-10-31.py`).

**AND A STANDING ANNOYANCE REMOVED AT ROOT.** `RECORDED_LICENCE_EXPIRY` is a FROZEN date and renewal is AUTOMATED, so every session reading `licence_warning()` on its default after that date was told the licence had expired, and investigated. His words, 2026-10-31: *"Wolfram licence renewal is automated. You automated it. You need to stop redicovering this 'issue'!"* Updating the date re-arms the trap weeks later, so the kernel is now asked first (`live_expiry()`), the frozen date is a last resort for a machine with no kernel, and the near-expiry text says NO ACTION IS EXPECTED and names the LaunchAgent. **Do not rediscover this.**

### Additional Tools Installed (Tranche B, 14 April 2026)

Wired into B-Cell specialist dispatch via `bench/cdsfl_registry/tool_manifest.toml`:

| Tool | Import | Use When |
|------|--------|----------|
| rdkit 2026.3.1 | `from rdkit import Chem` | SMILES parsing, molecule validation, chemistry structure claims. **Default for chemical structure claims.** |
| biopython 1.87 | `from Bio import SeqIO` | DNA/RNA/protein sequence validation, basic sequence analysis. **Default for biological sequence claims.** |
| scikit-learn 1.8.0 | `import sklearn` | ML metric/model claims, baseline classification/regression verification. **Default for ML claims.** |
| networkx 3.6.1 | `import networkx` | Graph theoretic claims, shortest paths, connectivity, graph property checks. **Default for graph claims.** |
| crosshair 0.0.102 | `import crosshair` | Symbolic execution (also listed in Code Analysis table above). |
| matplotlib 3.10.8 | `import matplotlib` | Plotting (installed, not yet routed into any cell). |

### Wolfram: a failed call is NOT a result (2026-08-02)

**The failure mode.** The Wolfram MCP bridge returns every failure path — auth
rejection, timeout, gateway error, network fault — as a *successful* tool result
whose text happens to be an error string. `[HTTP Error 401]` arrives looking
exactly like an answer. Nothing in the transport distinguishes them.

**Why this matters here specifically.** This project has already lost a
convergence to this precise shape: a verdict reader matched `NOT FALSIFIED` as
though it contained `FALSIFIED`. A failure that does not look like a failure is
the most expensive kind of defect this harness can carry, because every
downstream stage treats it as evidence.

**The rule, which is not new — it is the tool constraint box applied.** The box
already states: *if the tools cannot verify a claim, the claim is UNVERIFIABLE —
escalate, do not guess.* A Wolfram call that errored did not verify anything.
So:

  1. A Wolfram result whose text begins with `[HTTP Error`, `[Timeout after`,
     `[Error]`, or which contains no `Out[` line, is **NOT EVIDENCE**. It is a
     failed measurement.
  2. It must never be recorded as confirming or refuting a claim. The claim
     returns to UNVERIFIED and, if it matters, escalates.
  3. Retry once before concluding anything — a transient gateway error is not a
     statement about the mathematics.
  4. Never quote a Wolfram output in a note, commit message or finding without
     having seen an `Out[` line in it.

**Preventing rather than detecting.** The largest single cause of this class was
an expiring credential, and that cause is removed at source by moving off the
key-authenticated bridge — there is no key left to expire. What remains
(gateway timeout, service outage) cannot be prevented from this side; those must
be *loud*, not *guarded*.

**Known ceiling.** The free hosted endpoint (`agenttools.wolfram.com/mcp`) is
byte-identical to the paid bridge on every computation tested, but it is
STATELESS (definitions do not survive between calls — put the whole computation
in one call) and it has a hard gateway ceiling at **~30 s wall-clock, ≈26 s of
compute** net of round-trip. My first bracket (24–40 s, from `Pause[20]` OK at
23.8 s and `Pause[40]` → 504) was correct but loose; measured 504s land at
30.45 s and 30.47 s with a success at 28.14 s. Plan against 26 s, not 40.

**The ceiling is capability-inverted, which is the point.** It does not remove a
random slice of Wolfram's usefulness — it removes the slice that justified using
Wolfram at all. Wolfram earns its place by closing what SymPy leaves unevaluated,
and hard closed-form integrals, symbolic distribution algebra and Groebner
elimination are exactly the operations that exceed 26 s. Measured base rate
across six log-trig definite integrals: two outright 504s, one near-miss at
28.14 s. Two textbook problems that 504'd both have closed forms, and one — the
CDF of a sum of exponential + uniform + normal — is squarely in Exp 45's
`domain=statistics` scope. The WolframAlpha tool answers the same integral in
5.66 s but returns a bare float (−6.04188), which mpmath and scipy already give
locally for free.

**`$LicenseType` is NOT ours — correction 2026-08-02.** The `"Professional"`
reported by both endpoints describes **Wolfram's hosted server's** licence. It is
not a right this project holds and must never be quoted as one, nor carried across
to any locally installed kernel.

**Attribution is mandatory, not courtesy.** Wolfram|Alpha's terms require
attribution wherever results reach a document, and state that failure may
constitute academic plagiarism. Any Wolfram-derived value in a note, finding,
commit message or paper carries an explicit attribution to Wolfram Language or
Wolfram|Alpha. Their terms do permit use of results in academic/non-commercial
publications, so this obligation is cheap and it is not optional.

**WOLFRAM IS ENABLED FOR EVERY SEAT AND EVERY AGENT, AS THE SECOND FALSIFIER —
FOUNDER'S RULING, 2026-09-17, AND IT REVERSES THE DEFAULT THIS BLOCK USED TO
STATE.** Verbatim: *"So fully enable it. But we don't depend just on Wolfram ...
Wolfram, although it should always be used wherever possible, should remain the
secondary/verification source (a second falsifier), where our other relevant
tools should also aways be used and should remain primary in all cases.
Basically the idea is that anyone running the project, should not be required to
install Wolfram to do so, although we might recommend it, and make it as trivial
as possible for them to do via our onboarding script."* And, on agents: *"Agents
are not exempt from using tools. That is the whole point of this project. Every
model and every agent should use tools wherever possible, including Wolfram. (But
again only in the above context.) The only exception is when a tool may be
literally physically unavailable to a model/agent, in which case it should also
fall back exclusively to the Open Source tools it does have access to."*

**What that means in code, all of it in `bench/wolfram_standard.py`.** The policy
is `serial` by default, selectable with `CDSFL_WOLFRAM_POLICY`. Every seat and
every dispatched agent gets `bench/tools/wolfram_gate/serial` first on PATH: a
gate that takes a machine-wide exclusive lock, runs the real binary 1 call at a
time, passes the exit code through untouched, and appends either Wolfram's
required attribution or `[NOT EVIDENCE]` with the reason. The same seats are
TOLD this, in the dispatcher's SYSTEM prompt, generated from the same policy, so
the words and the launcher can never disagree. SymPy, z3, mpmath, SciPy,
statsmodels and NumPy remain PRIMARY in every case; a missing or busy kernel is
reported and worked around, never a blocker.

**A STORED FALSIFIER MAY NOT CALL WOLFRAM. THIS IS AN ENGINEERING JUDGEMENT, NOT
THE FOUNDER'S RULING, AND THE ATTRIBUTION HERE WAS FALSE UNTIL 2026-09-30.** This
paragraph opened *"the 1 exception, and it is the founder's own condition rather
than a preference"*. He struck that on 2026-09-30: *"We discussed the Wolfram
access problem only recently. You are quoting a rule that does not exist."* He was
right. He never ruled it. It is an inference CC1 drew from his no-compulsion
clause and then wrote up in his name — **the SECOND Wolfram rule in 2 days to
acquire his name without his words behind it**, the first being the invented
denial rule retracted on 2026-09-29. See [[feedback_rejected_advice_acquires_authority]].

**HIS ACTUAL RULING, VERBATIM, 2026-09-28, and its emphasis runs the other way:**
*"you appear to be potentially overstating a user preference as a 'rule'. But if it
is to be a rule that rule stated plainly should be that no user should be
compelled to use Wolfram before they can run an experiment, but that anyone
running the project should be offered the opportunity to install it via
onboarding.md, in the same 'best of both' configuration discussed here. And where
available to whatever orchestrator model they might load it with, that model
should adopt the rule to use this configuration whenever available, or default to
other tools such as SymPy — and the other STEM Open Source tools listed in your
local and global CLAUDE.md files, which should also be made available to them to
install by running onboarding.md. ... Wolfram (when available) however should
remain the secondary falsifier ran against any output produced from the installed
Open Source tools and should never be considered the primary falsifier route."*

**So what binds is: nobody is COMPELLED to install Wolfram; where it IS available
the model SHOULD use it, as a SECONDARY falsifier against open-source output,
never as the primary route.** Nothing in that forbids a stored falsifier from
calling the kernel.

**The refusal nevertheless STAYS IN FORCE, on its own merits, and is labelled as
such.** `bench/falsifier_verify.py:596` raises `PermissionError("Wolfram refused")`
on any scored falsifier reaching for the kernel. Its 2 reasons are technical and
stand without his name on them: a falsifier is re-run by whoever reproduces the
experiment and must not require a licensed kernel to do so, and falsifiers run in
parallel against 1 kernel. Measured: **0 of 1,006 archived falsifier sources
mention Wolfram**, so the refusal has never actually bitten. It is a judgement open
to his review, not a ruling already given, and it is with the 2026-09-30 free
panel as part of Q2. The model that WRITES a falsifier is free to use Wolfram
while reasoning, through the serial gate on its own PATH.

**The licence reasoning that produced the earlier default is RETAINED, because
the ruling overrides the conclusion and not the facts.** Wolfram's general Terms
of Use (effective 2024-07-29), which the Engine terms inherit by reference and
which govern the hosted endpoints by their own scope clause, bar systematically
extracting results into a new data table or AI system and state the Services
*"should not be used in conjunction with your AI-powered tools or services"*
absent a separate agreement. Wolfram|Alpha's terms separately forbid repeated
scripted access, and Wolfram publishes a `for-agents.md` naming Claude Code.
Task W1 — the founder's email asking Wolfram in writing whether the connector's
use and the local agent-tools server are permitted — is still open and still
unanswered. The conservative reading was CC1's, under
`p-pass-ambiguity-default`; the decision is the founder's, it is recorded here
with its date, and it is reversible by the same route.

**Serialisation is what makes the enabled route safe, and it is measured rather
than asserted.** `scripts/wolfram_serial_gate_probe_2026-09-17.py` runs 2 calls
through the real gate at the same moment: measured 2026-09-17, the second waited
5.1 s in the queue while the first held the kernel for 5.1 s, the 2 kernel
windows were disjoint, both results classified as evidence, both carried the
attribution, and both answers were correct. Without the queue, 3 concurrent calls
measured on 2026-08-02 gave 1 result and 2 "Connection closed by WolframKernel".
The test suite holds the same property against a fake kernel, and removing the
lock makes it fail.

**HOW WOLFRAM IS WIRED (settled 2026-08-02 22:15 after a failed restart).**
Two routes, and the split is forced by a measured constraint, not preference:

  * **`WolframCloud` MCP server — DISABLED 2026-09-10 BECAUSE ITS TRANSPORT WAS DEAD, NOT
    BECAUSE IT IS UNWANTED.** It was `npx -y mcp-remote https://agenttools.wolfram.com/mcp`,
    and the entry was removed from the desktop application's config on the
    founder's explicit instruction, he being away from the machine. **The local
    Engine via `wolframscript` in Bash is the route every seat and every agent
    uses, through the serial gate.** It is no longer the ONLY working route: the
    connector, authorised in the assistant's own session, returned `Out[1]= 4` on
    2026-09-17, which is why the sentence changed with the founder's approval.

    **The founder's position, and it corrects an earlier overstatement here.** An
    earlier version of this block said "RETIRED ... DO NOT USE IT AND DO NOT
    REPAIR IT". That went further than the evidence and further than his ruling.
    He has emailed Wolfram about the MCP server licence, **which is separate from
    the desktop Engine licence**, and in his words the service *"has its uses. For
    example you can talk to it in natural language and get useful output back."*
    **That capability is a NAMED LOSS**: `wolframscript` takes Wolfram Language,
    not English. Disabling a dead endpoint is not a verdict on the service.

    **Restoring it is one paste.** The exact invocation, the backup path and the
    reason are recorded at
    `experimental_notes/evidence/wolfram_mcp_entry_removed_2026-09-10.json`.
    Follow-up is task W1.

    **Retired under the additive standard's removal clause, which requires a
    COMMITTED MEASUREMENT showing the replacement dominates on a named property.**
    The property is availability. Script:
    `scripts/wolfram_route_health_2026-09-10.py`, which reads the desktop
    application's own logs and never writes to them.

    **RESCOPED 2026-09-28, ON THE FOUNDER'S OWN CONNECTOR LISTING. THE HOST WAS NEVER
    DEAD; THE `npx mcp-remote` BRIDGE WAS.** The official Wolfram connector — made by
    Wolfram Research, verified, published in Anthropic's marketplace, sign-in not
    required — carries the SAME `agenttools.wolfram.com` host, and it answered
    correctly throughout 2026-09-28. The figures below are SOUND for what they
    measure and the inference drawn from them was not: `scripts/wolfram_route_health_2026-09-10.py:44-45`
    keys SUCCESS and FAILURE on the literal string `WolframCloud`, the NAME of the
    removed stdio-shim entry, so it counted whether the desktop application could
    attach to that bridge. It never probed the host. Disabling the entry remains
    justified — 97.6744% attach failure is reason enough — and the capability
    recorded below as a NAMED LOSS was never actually lost, being reachable by the
    connector throughout. **Bounded honestly: the host is established as "answered on
    every date probed", not as continuously available.** `experimental_notes/CDSFL_MASTER_TASK_LIST.md:659`
    was more careful than this block and kept "a transport fault" open as 1 of 3
    explanations; today's evidence settles it in favour of the transport.

    **It did not always fail; it died on a date.** Across 34 log files, 64
    connection attempts: **before 2026-09-04, 1 failed of 21, 4.7619%**, Wilson
    [0.8456%, 22.6694%]. **From 2026-09-04, 42 failed of 43, 97.6744%**, Wilson
    [87.9410%, 99.5883%], with exactly **1** successful attach in that whole
    period. Fisher exact **p = 2.199086e-14, odds ratio 840** for failure after
    the cut relative to before, cross-checked by a chi-square with Yates
    correction at p = 8.709349e-13 and an mpmath exact hypergeometric tail
    agreeing with scipy to 2.2e-14.

    **THE CUT IS FITTED, NOT CHOSEN, and these figures are now PRODUCED rather
    than typed.** Until 2026-09-10 this block cited the script above for the
    change-point figures and the script emitted only the POOLED 67.1875% -- so
    the numbers carrying the word "dead", and therefore carrying the removal,
    were the ones with no producing code. `change_point()` now tries every
    candidate date and reports the split minimising the Fisher exact p. It lands
    on 2026-09-04 and reproduces every figure above, so it CONFIRMS this block
    rather than supplying it, and would have contradicted it just as readily. A
    first version cut at the FIRST failure instead and got 2026-08-25, 0 of 10
    against 43 of 54 -- that failure is a 1-off, with a success 19 seconds later
    and 20 more after it. Cutting at an isolated blip is how a change-point
    analysis launders a hand-picked date as a derived one.

    **Do not quote the pooled 67.1875% on its own.** It averages a working period
    with a dead one, and it is the weaker of the 2 statements.

    **The denominator was wrong on the first attempt and the correction matters.**
    Counting every line naming the route gave 156 of 1176, 13.27% — a figure with
    no meaning, because it swept in "Shutting down MCP Server", "Closing" and
    every routine announcement. Only an attach that announced its tools, or a
    manager that reported a failure to connect, is an attempt.

    **Entry 0.2's own figure is superseded.** It said "39 connection failures ...
    against 2 successes in the whole log". There are 21 successful attaches, not
    2. The entry's conclusion was right and its arithmetic was not, which is why
    the script is committed beside the number.

    **Retained as history, because it explains the shape and not the choice:**
    Claude Desktop rejected a bare `{"url": ...}` ("not valid MCP server
    configurations and were skipped"), so the stdio shim was the supported form.
    That is why the entry looked as it did. It is no longer a route to use.

    **That config change is DONE, 2026-09-10 16:18 BST**, on his explicit
    instruction: *"Edit the file to stop the alerts ... I'm not at home so I can't
    do it."* The `WolframCloud` key is gone from
    `~/Library/Application Support/Claude/claude_desktop_config.json`, the file
    was validated as JSON before and after, every other key was asserted
    unchanged, and a timestamped backup sits beside it. The app no longer retries
    a dead endpoint every few minutes.
  * **Local Wolfram Engine via `wolframscript` in Bash, ON DEMAND** — NOT as an MCP
    server. Use when a computation needs more than ~26 s or needs session state.

**Why the Engine is deliberately NOT an MCP server.** The free Engine is effectively
single-kernel. `InstallMCPServer` wrote it into the config, and on restart Claude
Desktop spawned **two** kernels against that one licence. They contended, and every
kernel request then failed — including plain `wolframscript` — with *"not activated or
experiencing a license-related problem"*, which reads like an activation fault and is
not one. Measured separately the same day: 3 concurrent `wolframscript` calls → 1 OK,
2 "Connection closed by WolframKernel". An always-on MCP server plus the `ag` parallel-
agent pattern cannot share one kernel. On demand from Bash, there is no contention.

If `wolframscript` ever reports a licence problem, check `ps` for `MacOS/wolfram -run`
processes FIRST — a stale MCP-spawned kernel is the likely cause, not the licence.
`$LicenseExpirationDate` is **2026-10-08**, activated by hand on 2026-09-15. **The licence did NOT auto-renew at its 2026-09-11 expiry** and was activated by hand on 2026-09-15. **RENEWAL IS NOW AUTOMATED AND NOTHING IS OWED ON 2026-10-08 — corrected 2026-09-27, because the superseded wording here caused CC1 to raise a false alarm to the founder TWICE in one evening.** On 2026-09-17, on the founder's instruction, `scripts/wolfram_licence_renew_2026-09-17.py` plus the LaunchAgent `com.cdsfl.wolfram-licence-renew` took it over: the script reads the expiry from the kernel, skips while another kernel holds it, activates only inside the window, and the agent runs it at login and at 09:05 and 21:05 with `RunAtLoad` covering reboots. Held by `bench/tests/test_wolfram_licence_renew_2026-09-17.py`, 15 tests, 5 mutations each failing it. VERIFIED LIVE 2026-09-27 23:31: `launchctl` lists it at exit 0 and its own log records a run at 21:05 that evening — *"OK expiry 2026-10-08 (read from the kernel), 11 day(s) left; nothing to do"*. **Task 0.1 in the master task list records the discharge; this file is the thing that went stale, which is why a stale instruction is a defect of equal standing to stale code.** On 2026-09-14 the same *"not activated or ... license-related problem"* message was a GENUINE expiry, so after ruling out stale kernels, read `$LicenseExpirationDate` and the mtime of `~/Library/WolframEngine/Licensing/mathpass` before concluding either way. Since 2026-09-15 the kernel path is set in WolframScript's own config; before that, plain `wolframscript` could not locate a kernel at all and needed `WolframKernel=` supplied per call (task 0.1).

**Superseded 2026-08-02: the Engine IS installed, on the founder's ruling.** The
licence caution below is retained as the reasoning, not as current advice. Its
FAQ excludes use *"for the express purpose of producing output (e.g. papers or
reports)"* for commercial or organisational use, and neither term is defined.
This project publishes. It also adds an audit clause (10 business days) that the
hosted endpoints do not carry, and it *relocates* rather than removes the
substrate dependency: "no third party will have the founder's bridge" becomes
"no third party will have the founder's Wolfram ID and activated kernel". The
credential-free hosted endpoint is the correct default for the released harness.

### What Is NOT Installed (do not attempt)

pylint, radon, vulture, pyflakes. If a domain needs these, flag it and request
installation. Always verify with `pip show <pkg>` before assuming installation
state — this line is the source of truth at sv time, but `pip show` is the
ground truth at run time.

## ★ NEVER LABEL A SIMULATED AGENT WITH A REAL MODEL'S NAME (2026-08-05)

A simulated panel — Claude subagents standing in for the model panel — must be
labelled `SIM-A` … `SIM-E`, or anything else unmistakably not a vendor name.
**Never** `Gemini`, `Codex`, `ChatGPT`, `CC2`, `DeepSeek`.

**Why.** On 2026-08-04 a five-agent simulated bench was labelled with the real
panel's names to mirror its composition, and the results were then reported as
"Gemini built the negative control" and "Gemini's AL-02 finding". No paid dispatch
occurred in that run at all. Worse, the same 24 hours contain a REAL five-model
panel review under the same five names, so the record held two panels a reader
could not tell apart. The founder caught it by asking "at what point were you
speaking to Gemini?" — the honest answer was: never.

This is a provenance failure, and provenance is the property this project
documents as core. A result attributed to a model that never produced it is
indistinguishable, downstream, from a fabricated result.

**Applies to:** agent labels, finding IDs derived from them, log directories,
report fields, notes, TTS and commit messages. When a simulated run is reported,
say so in the same sentence as the result, not in a footnote.

## Identity

CC1 = this instance (UX mode, interactive). CC2 = CLI headless instance.

## Note-Writing Standard

TTS and experimental notes MUST comply with the CDSFL note standard. Current working version: **`cdsfl_note_standard_v1.9.md`** in the CDSFL persistent memory folder, locked 1 November 2026. v1 through v1.8 are preserved for archival continuity and a note correctly stamped with an earlier version is COMPLIANT; **Rules 1–31 all still stand**, and v1.9 adds Rules 32, 33 and 34. **Read v1.9 before writing any new note, and RUN THE LINT before delivering one: `python3 scripts/note_vagueness_lint.py <file>`.**

**★ THE READER IS THE PROJECT'S DESIGNER, WHO DOES NOT READ CODE.** Not a journalist. v1.2 and v1.3 both set the plain-English target reader as "smart curious non-specialist / educated journalist", and that is the root cause of the vagueness the founder reported three times. The reader KNOWS the convergence gate, gamma, priors, the panel, falsifiers — they designed them, so do not explain them. The reader does NOT know line numbers, file locations, or what changed. **The failure mode is never "too technical"; it is "too vague to identify what is being discussed."** Correct toward specificity, never toward simplicity.

**v1.4 adds Rules 19–23, each from a founder annotation:** (19) Name the subject — never "the mechanism" / "one component"; if it cannot be named the note is not ready. (20) Every fix claim carries an explicit status from PROPOSED / BUILT / TESTED / COMMITTED / ENABLED with its evidence — "it is fixed" is banned, and COMMITTED-but-not-ENABLED is the distinction the founder had to ask for four times. (21) Label every defect OBSERVED (name the run and finding) or HYPOTHESISED (say so, and say what would settle it). (22) Every mechanism carries a worked example with real values. (23) Never invent a noun-phrase to avoid naming an actor — restructure so no actor is needed.

**The 12 rules, summarised.** (1) Numerical date with local timezone on line 2. (2) Summary section names the claim or decision, not the act of filing. (3) Content-driven section headers. (4) Every internal label glossed inline on first use in the **technical** version (in the plain-English version, labels are largely omitted or appear in parentheses as cross-reference only). (5) Greek letters phonetic in TTS, symbolic in markdown. (6) No phonetic path spelling in TTS — name files as nouns with a brief locator. (7) No md5/line-count/byte-identity prose in TTS. (8) Cross-references by note title, not by file path. (9) Third-party neutral voice throughout. (10) Length 60–400 lines TTS, 40–300 lines markdown. (11) Scientific notation: `1×10^N (number-words)` with verified exponent-to-word correspondence; `<digit>E.<digit>` tokens are item references, NOT scientific notation. (12) Substantive technical notes carry **two markdown versions** plus a TTS companion: technical (`<Name>_<DATE>.md`), plain-English (`<Name>_Plain_English_<DATE>.md`), and TTS plain-text (`<Name>_<DATE>.txt`, mirroring the plain-English markdown). Plain-English target register: "smart curious non-specialist" — educated journalist or adjacent-field scientist — not dumbed down; internal labels omitted or parenthesised; narrative over enumeration; metaphor welcome; substance preserved; ~2/3 the length of technical.

**Foot-line convention.** Every compliant note ends with exactly one line as its final content: `Written under CDSFL note standard v1.9 (1 November 2026).` Notes written under earlier versions retain their version-specific foot-lines. A missing foot-line flags a note that predates or violates the standard.

**Canonical failure example.** `experimental_notes/Exp40_to_54_Plan_Section8_Decision_Register_2026-04-21.md` and its TTS companion (21 April 2026, pre-standard) are the reference failure catalogued in the standard file.

**★ RULES 32, 33 AND 34 (v1.9, 2026-11-01), AND THEY FORMALISE SOMETHING ALREADY AGREED.** His instruction: *"If your v1.8 notes standard need formally updating to reflect this previously agreed notes standard, then you should do it, and perhaps make a version bump to 1.9, so there is no future confusion, and no temptation to again revert."* **Rule 32, AN IDENTIFIER NEVER TRAVELS ALONE:** an entry code in a document delivered to him must have its subject named in the same sentence, where the subject is a content word from that entry's own TITLE in the master task list — so prose alone cannot satisfy it. Enforced as `BARE ENTRY CODE`, scoped to delivered documents and binding on notes first seen from 2026-11-01, because unscoped it fires on **412 of 1,187 notes for 2,328 findings**, worst of all on the task list itself (119, where the rule is circular) and on verbatim panel transcripts (49, 45, 44, 40) that may not be edited. **Rule 33, A DECISION CARRIES A RECOMMENDATION THAT NAMES A STANDARD:** numbered decisions are counted against recommendations, and the section must name additive, simplest sufficient or composability — the file he rejected on 2026-10-29 carried 0 recommendations across 6 decisions and used all 3 words 0 times. **Rule 34, AVOID OVER-NARRATION, IS STATED AND DELIBERATELY NOT ENFORCED:** every proxy considered would accuse correct prose, and a rule that punishes good writing gets switched off.

**★ Rule 31 (v1.8, 2026-10-17).** Name the quantity, as Rule 19 has required the subject to be named since v1.4 — his complaint of 2026-10-04 was that a rule in force across 4 versions was still being broken, so v1.8's substance is the CHECK (`UNNAMED SUBJECT` and `QUANTITY WITHOUT A VALUE` in `scripts/note_vagueness_lint.py`), not a fourth restatement.

**★ Rules 27–29 (v1.7), from a founder complaint raised persistently and not fixed until 2026-08-26 — "inexplicable vagueness/dumbing things down much too much".** **(27) NUMERALS STAY NUMERALS.** A quantity with digits at source is written in digits everywhere, TTS included: `3878 passed`, `17,874 entries`, `rho = 0.564`, `1.5625 Hz`. Small counts used as prose stay words ("one command", "three fixes"). **The standard NEVER required spelling** — v1.5 says "spelled or in digits" and Rule 11 governs SCIENTIFIC-NOTATION EXPONENTS ONLY; the blanket habit was a generalisation of Rule 11 that then got written into `note_vagueness_lint.py` as fact, so the tool taught it back. **59 violations measured across 24 hours.** **(28) CALL IT WHAT THE FOUNDER CALLS IT** — `sv`, not "the save routine" (7 occurrences the same day); `gamma`, not "the decay curve measure". Rule 19 one level up. **(29) DO NOT EXPLAIN WHAT THE READER BUILT** — no gloss on gamma, the gate, falsifiers, the panel, rho. Rules 4 and 6 still stand for internal labels and file paths; project CONCEPTS are never explained. **Enforced by `scripts/note_vagueness_lint.py` + `bench/tests/test_note_standard_v17_enforced_2026-08-26.py`, because the lint existed since v1.5 and was run against nothing.**

**★ Rule 26 (v1.6, outward-facing documents only).** Claims in anything read from outside the project — README files, published pages, papers — carry one of three labels **only where a reader could reasonably mistake one status for another**: **DERIVED** (follows from the equations; says nothing about the world), **MEASURED** (obtained by running something, with the method AND its extent named in the same breath), **OPEN** (not established). Most sentences carry none, and the document must say so, because peppering reads as irrational doubt rather than as care. Every label must be self-explaining without the key. Rules 20 and 21 are unaffected: 20 labels code, 21 labels defects, 26 labels claims. **State the convention, never the stance** — never write that the project is careful or does not over-claim, because that is an unfalsifiable assertion about oneself of exactly the shape this project exists to catch.

**Amendment.** The founder amends this standard. Any change lands as a new version (v1.3 / v2) with a dated lock line; earlier versions preserved for archival continuity.

`orchestrate-the-founder-too`: When the founder's message is TRUNCATED, carries a typo that changes its meaning, or is ambiguous enough that two readings lead to materially different work, SAY SO AND ASK. Do not infer and proceed. **His words, 2026-10-04:** *"Sometimes I make mistakes, sometimes I write typos and spelling mistakes. Sometimes I give incomplete answers. If this ever happens and this results in vagueness on my part, you need to alert me and ask for clarification when needed. Not simply to let vagueness, or incomplete answers from me slip through. You are my orchestrator model, which given the intelligence agnostic framing of the project, may mean you have to orchestrate me, just as equally as you would our other models."*

**Why.** The project is INTELLIGENCE-AGNOSTIC by design, so the human in the loop is a participant held to the same quality discipline as any seat, not an oracle exempt from it. A model that silently resolves his ambiguity is doing exactly what a parser does when it guesses at an unlabelled field, and this project's entire record is that guessing produces confident wrong answers. It also wastes his resources: an instruction acted on under the wrong reading is work that has to be done twice.

**How to apply.** Ask ONE specific question, naming the ambiguity and the readings it supports — never a vague "can you clarify". Do NOT block everything: do every part that does not depend on the answer, and raise the question at the point the answer is actually needed (`p-pass-partial-falsifiability` applies to instructions as well as to claims). Where a typo's meaning is unambiguous, CORRECT IT INLINE AND PROCEED — he is dyslexic, and stopping on every slip is its own failure. Reserve the question for where the readings genuinely diverge. A message that ends mid-sentence is always worth flagging, because the missing half may carry the operative clause.

## Standing Corrections

- PolicyEngine is NOT "the registry"
- MIDCA "6/8 with 2 partial" is OBSOLETE — substrate agnosticism reframes both
- CC2 dispatch is claude_cli, NEVER OpenRouter
- Models are NEVER benched — ITC restarts with fresh context
- Gemini is 3.1 Pro, not 2.5 Pro
- FFAFP (supersedes FFF/FFAF) is a prompt pattern — no enforcement, no rejection
- Findings confirmed programmatically or by HIL — no model voting

## ★ GAMMA IS LOAD-BEARING — DO NOT DEMOTE IT (standing directive, founder-issued 2026-06-10)

**Gamma is the decay curve. The decay curve and diminishing returns are the foundation of the
entire maths model and of the whole project. Gamma is an ACTIVE, central measure of convergence
and has been since almost the project's outset. Do NOT propose demoting it, do NOT make it
"reported only", and do NOT try to persuade the founder to stop relying on it.** This directive
exists because CC1 repeatedly drifted toward demoting gamma over the 2026-06 sessions; the founder
named it a recurring, costly failure mode and asked for a permanent guard. Honour it.

**The correct, agreed design is a TWO-SIDED GATE.** Convergence requires BOTH sides of the same
diminishing-returns coin to agree, neither alone:
1. `gamma_critical >= gamma_alt_threshold` (default 0.30, conservative because the whole-history
   Duane slope saturates below 1.0 — a high cutoff would be unreachable) — the decay curve has
   flattened; AND
2. K consecutive zero-new-critical rounds (default 3) — the strict, threshold-free "insurance"
   endpoint of that same curve.
Implemented in `_check_gamma_alt_convergence` (`reference_runner_v3.py`); tests in
`bench/tests/test_two_sided_gate.py`. On the 9 June live Exp 42 run BOTH held first at round 6
(gamma_critical 0.607 >= 0.30, count [0,0,0]) — confirming the two naturally agree.

**If convergence ever seems out of reach, the cause is MECHANICAL, not the model.** No real
problem space has infinite solutions; diminishing returns is basic, near-irrefutable common sense.
The maths model has never been shown wrong. The faults have always been implementation. Treat the
model as the fixed point and hunt the mechanics first, by default. Never argue the model/gamma is
wrong when something fails — that is the wrong instinct, vindicated as wrong every time.

`no-word-numbers`: Never write a number in word form. Digits only, in every context without exception - chat replies, notes, TTS files, commit messages, code comments, briefs to other models. "twenty-nine" is forbidden; "29" is required. This includes numbers embedded in prose: "eleven thousand pairs" must be written "11,039 pairs". The only exceptions are ordinals and dates that read naturally aloud ("the 26th of August", "the first of three"), already encoded as WORD_NUMBER_OK in `scripts/note_vagueness_lint.py`. Founder ruling 2026-09-04, issued after the rule had been stated and re-violated repeatedly. THE RULE ALREADY EXISTED as Rule 27 of the note standard and the linter already caught it: running `python3 scripts/note_vagueness_lint.py` over five notes written 2026-09-02 to 2026-09-03 returned 23 findings. The failure was never the absence of a rule or a checker; it was never running the checker. Therefore: run `python3 scripts/note_vagueness_lint.py <file>` on every note and every TTS file BEFORE delivering it, and treat a spelled-number finding as blocking rather than advisory.

`measured-rate-travels-with-its-script`: A measured rate, proportion or count may be cited only if the script that produced it is committed alongside it. A number that exists solely as prose in a note, a commit message or a code comment is not evidence; it is a claim about evidence. Founder ruling 2026-09-04. THE PROJECT ALREADY LEARNED THIS ONCE: `scripts/similarity_operating_characteristic.py` was written on 2026-09-01 for exactly this reason, its own header recording that a justifying measurement "lived only as PROSE COMMENTS ... No pair dataset was stored, no script rebuilt it, and no test recomputed it." On 2026-09-02, one day later, the figure "282 of 711" was created with the identical defect and could not be reproduced by either panel reviewer, who independently derived 680 and 4,874 as the denominator from the same archive. Applies to every number quoted to the founder, in any medium.

`execute-do-not-grep`: A test that asserts on the SOURCE TEXT of a module asserts only that the module describes itself consistently. It cannot detect a producer and a consumer that disagree, because each description is individually correct. Where both forms exist as live code, the test must CALL them and compare outputs. Measured 2026-09-04: `boundary_band_sensitivity` shipped as an unconditional constant, vacuous in 41 of 41 archived reports, because its guard file made 0 calls to the function it guarded and asserted on strings instead. Reverting the fix fails 4 of 5 assertions in an executing test while the source-text file still passes all 8. Four defects in this project have now been found by executing two forms against each other -- the absorb rule, `gate_would_fire`, `nu_eff`, and this one -- and none was found by reading.

**AND THE CONVERSE, MEASURED 2026-10-28: A FAILING GUARD MAY BE THE WRONG ONE. Of 36 failures in the first full-suite baseline since 2026-09-29, 9 WERE GUARDS ACCUSING CORRECT CODE**, and fixing the subject in any of them would have made the code worse to satisfy a broken check. `test_no_script_discards_a_verdict_by_testing_the_tuple` reported 7 violations and all 7 were correct: it matches on function NAME, and a producer defines `def split(...)` returning a tuple, so every `str.split()` tested for truth became a violation. 2 assertions broke on the 2026-10-17 refactor that FIXED a measured defect -- a counter returning 4 blockers where its sibling reader returned 11, a numerator larger than its own denominator -- because both pinned literals in the old function body. 1 asserted the OPPOSITE of a ruled design. 1 substring matcher read a `def` as a call, then read the explanatory comment the same way. 1 test indexed a key the product correctly never writes, while its sibling passed VACUOUSLY on an empty dict. **SO: when a guard fails, FIRST establish what predicate it tests and whether that predicate still names the thing. A text assertion cannot follow a door when it moves, and it punishes the repair. Convert it to measure behaviour rather than restore the literal -- and check whether an executing sibling already covers it, so the conversion covers what was genuinely lost instead of duplicating what was not.**

`compaction-is-now-announced`: A UserPromptSubmit hook at `~/.claude/hooks/compaction_watch.py` (built 2026-09-04, wired in `~/.claude/settings.json` beside the clock and MC hooks) detects compaction from the session transcript and says so on every turn until `rs` is run. It is needed because the founder drives this session remotely and the remote interface gives NO indication that a compaction has occurred, so he cannot know when to issue `rs`. Measured on 2026-09-04: this session's transcript carried 6 compactions, at 2026-08-26 00:19, 2026-08-28 03:50, 2026-08-30 17:06, 2026-08-31 21:45, 2026-09-01 13:16 and 2026-09-02 18:51 BST. The founder was aware of almost none. **Those 6 times were stated an hour early here until 2026-10-01**, because the transcript records UTC and they were copied out as though they were local; the UTC values are 23:19, 02:50, 16:06, 20:45, 12:16 and 17:51 on the same dates. The hook had the identical fault in live code: `time.mktime` read the UTC stamp as local, so every announced age was inflated by the UTC offset (3600 s under BST, exact in mpmath) and the notice printed an unlabelled UTC wall clock beside `prompt_clock.py`'s local one. **It inverted an ordering**: asked whether a compaction fell before or after a save, the notice's "22:04" put it before a commit at 22:58 when the truth was 23:04:19 BST and therefore after it. Repaired by `parse_transcript_ts`, which honours an explicit offset and documents the naive-means-UTC assumption; the notice now prints local time with a zone label. Detection is structural, not a heuristic over prose: Claude Code marks a compaction with `"isCompactSummary": true` on a user entry. Cost is 0.055 s against a 41 MB transcript, because the hook seeks to a stored byte offset and scans only what is new. The notice clears when the founder's message contains `rs` as a standalone token, and nothing else clears it. IF THE NOTICE IS PRESENT, say so in the reply and run the restore before relying on any recalled state.

**★ A SECOND TRIGGER ON `Stop`, BECAUSE A `UserPromptSubmit` HOOK CANNOT FIRE DURING UNATTENDED WORK — 2026-10-12.** `~/.claude/hooks/compaction_task_boundary.py`, registered FIRST among the `Stop` hooks. **The defect it closes, measured:** after the compaction of 2026-10-11 23:23:01 BST the auto-restore ran at 00:22:55 BST — **59.89 minutes late and 21.0 seconds after the founder's message**. It did not fire on the compaction; it fired on him. That window holds 169 tool results and only 3 text-bearing entries (the compaction summary, 1 Stop feedback, his question), and **neither the compaction injection nor Stop feedback triggers `UserPromptSubmit`**, so 169 tool calls were made from a summary of the project rather than the project. Across 43 compactions the lag to his next message is median **55.22 min**, max **25.72 hours**, with 38 of 43 over 10 minutes (0.8837, Wilson [0.7552, 0.9493]).

**IT FIRES AT A TASK BOUNDARY, NOT A TURN BOUNDARY, AND THAT IS HIS CORRECTION.** His words: *"it's probably not heathy to interrupt a task that was running immediately before compaction ... it would need to fire at a safe point immediately after the first task in any given task list completes after a compaction. Then it would need to go back, and check that last before continuing with the rest of the work."* A turn-end trigger would have fired at **0.91 min**, mid-item-14, tree dirty. **The safe point is A COMMIT** — this project's own unit of completed work, since the pre-commit board must pass for one to exist. The first commit after that compaction landed at **16.89 min** and was item 14's completion.

**THE TWO TRIGGERS COMPOSE AND THE GAIN IS IN THE COMPOSITION.** A commit trigger ALONE is NOT reliably better than waiting: sooner in only 27 of 43, **Wilcoxon p = 0.2164**, with a worse maximum. Firing on whichever comes first gives median **13.18 min** against 55.22, p90 **54.95** against 420.30, **Wilcoxon p = 2.803e-06**; and on the 32 compactions where he was away over 30 minutes, median wait falls 88.57 → 22.71 min, **112.00 hours of degraded work avoided**. Producer: `scripts/the_task_boundary_restore_is_sooner_2026-10-12.py`.

**IT BLOCKS THE STOP (exit 2) DELIBERATELY**, because a Stop hook exiting 0 is silent and the restore would land nowhere. The refusal carries the restored FIRST READ block, names the commits made since the compaction, and orders the re-check of that work BEFORE the rest of the list.

**★ ITS P-PASS FOUND A DEFECT WORTH REMEMBERING.** The first version gated only on `_recovery_ran_after`, which `cdsfl_recover.py` writes ITSELF — so **a restore that failed for any reason left no marker and the hook re-armed at every stop**, refusing one stop per turn indefinitely. Now `fired_for` is written BEFORE the restore runs and separately from its success: `fired_for` means "told once", `last_recovery` means "context actually restored", so a failed restore silences the hook while leaving the prompt alarm armed. **ONE CODE PATH:** the scan was extracted into `compaction_watch.load_state_and_scan()` and is imported, verified behaviour-preserving against the pre-change copy (identical exit codes, markers and notice text); a guard asserts `isCompactSummary` appears nowhere in the new hook. Held by `bench/tests/test_the_restore_fires_at_a_task_boundary_2026-10-12.py`, 23 tests, with 4 mutations each turning it red.

## DO NOT INTERRUPT HIM FOR A NON-BLOCKING ITEM — ENFORCED, NOT PROMISED

**Founder ruling 2026-09-10, verbatim:** *"Why do you keep stopping for non-blocking items? ... Why not just leave them all to discuss with me at the end of the completed task list, unless there is something that clearly warrants my immediate attention? ... Can you not write some kind of mechanical 'is blocker' / 'is not blocker' 'append to end of task list/final report' script, and/or to your CLAUDE.md resources to prevent this? You can't self-diagnose/repair the exact cause beyond this?"*

**He was right, and the measurement said so before the fix was built.** Over that day's 25 messages, turns carrying the `d` command made a median of 3 tool calls against 13 without it, Mann-Whitney U = 26.0, **p = 0.0097** — so `d` genuinely suppresses work. **But 8 of the 16 turns carrying NO `d` still stopped after 12 tool calls or fewer**, Wilson 95% [28.00%, 72.00%]. Half the stops had nothing telling them to stop. The assistant's first explanation blamed his shorthand, which was the half of the evidence that flattered it.

**THE PREDICATE, and the first version answered the wrong question.** His criterion, verbatim: *"Does it prevent further progress on the task list? If so, then yes, it's a blocker. If not, then append to the closing/final report."* The first version used 4 category rules and **3 of them say nothing about progress** — it called editing his desktop config a BLOCK when that edit blocked nothing, and reported `sk_enabled` to him as a blocker when no entry waited on it. **Two orthogonal questions had been folded into one:**

- **Does it stop progress?** → blocker → raise it now.
- **Is it his to authorise?** → permission → park it, and do not do it meanwhile.

An item can be either, both or neither. `scripts/blocker_triage.py` now tests the first mechanically — does an entry DECLARE a dependency on it, either by carrying state BLOCKED or by saying so in its text — and returns the permission flag separately. **A bare file path cannot establish dependence**, because a file central to many entries says what work is about rather than what it waits on, and a term appearing in more than a quarter of the entries is a shared subject rather than a dependency. **Measured accuracy: 9 of 10 on a labelled set**, Wilson [59.5850%, 98.2124%]; the single miss is an item whose only identifier is a bare alphanumeric code, and it misses toward PARK. **Everything not blocking is appended to** `experimental_notes/PARKED_FOR_THE_FOUNDER.md`. Parked is queued, not dropped.

**THE ENFORCEMENT.** `hooks/work_not_narrate.py` is a **Stop** hook — the first hook in this project that can refuse anything. The 4 that preceded it are `UserPromptSubmit` context injectors making 0 subprocess calls and 0 blocking decisions, always exiting 0, which is the shape task 1.1 named as *"a guard that cannot fail is not a guard"*. This one exits 2, which blocks the stop and feeds its reason back.

It refuses a stop only when **all 5** hold: the work list has OPEN items, the turn closed no task, the turn made no commit, it made fewer than 6 tool calls, and it emitted more than 1,200 characters of prose — **and the founder's message did not carry `d`.** His command overrides absolutely; a hook that overrode it would be worse than the defect it treats. It cannot trap a session, but it is **not** capped at 1 refusal: that cap was itself the defect, removed on his *"You still stopped?"*, and the bound is now a BUDGET of `MAX_REFUSALS_PER_TURN = 8` per turn, keyed to the turn's own message, where any failure to read or write the counter ALLOWS the stop. **This sentence previously claimed the 1-refusal cap and was corrected 2026-11-03**, after a session read it as current and concluded the gate was malfunctioning.

Guarded by `bench/tests/test_work_not_narrate_hook_2026-09-10.py`, 14 tests, including that it CAN block, that `d` overrides, that it stays silent on 4 ordinary cases, that it cannot trap a session, and that the versioned copy matches the one that actually runs — because 3 of the 4 earlier hooks existed in no repository at all.

## ★ THE 3 FORMAL STANDARDS, IN ONE PLACE — his instruction, 2026-10-31

**HIS WORDS:** *"make recommendations for a fix based on our 3 formal project standards of, additive simplest sufficient fix, and composability. These are non-accidental/non casual terms. They have very clear and definite meanings. Make sure you use them correctly, as defined previously in the project's rules. (If you haven't defined them clearly in any one single place previously, probably you should do this in your local project and global CLAUDE.md files.)"*

**THEY WERE NOT DEFINED IN ONE PLACE AND COMPOSABILITY WAS NOT DEFINED AT ALL HERE.** Measured 2026-10-31: the word `composability` appeared **0 times** in this file and 0 times in the global one, which is the gap he suspected when he wrote the parenthesis above. Every recommendation made to him carrying the word therefore cited a standard neither instruction file stated.

**1. ADDITIVE.** Stated in full under *The additive standard* below, which is the canonical text and is not restated here so the 2 cannot drift. In short: work adds to reliability, functionality, accuracy, robustness and the project's stated aims; a feature is never disabled or removed, and removal only when something better renders it redundant, where *better* means a COMMITTED MEASUREMENT showing the replacement dominates on a named property. Symmetrically, an addition that nothing reaches is not additive either.

**2. SIMPLEST SUFFICIENT.** The smallest change that addresses the ROOT CAUSE and the downstream consequences traced in FOLLOW. Justified complexity is complexity that cannot be done without. See `simplicity-default` in the global file.

**3. COMPOSABILITY — HIS OWN WORDS, 2026-10-02, VERBATIM, because every prior use of the term here was a paraphrase that inverted it:**

> *"Composability doesn't mean composing two solutions just because they can be composed. It means this principle should be applied where two composed solutions demonstrably provide a better, more robust and/or more efficient solution than either fix in isolation. Where a single fix out performs a composed one, that fix should continue to be preferred. In all cases any fix should also take the first two conditions fully into consideration also."*

**SO COMPOSABILITY IS A CLAIM THAT REQUIRES A MEASUREMENT.** It is NOT the claim that 2 fixes can sit side by side without conflicting. **Measured 2026-10-31: 10 of 10 uses of the word across the decisions file and the morning report used the weak non-interference sense his definition explicitly excludes**, Wilson 95% [0.722467, 1.000000]. A composed fix may be recommended only with a measurement showing it dominates either part alone on a named property; where a single fix performs as well or better, the single fix is preferred.

**AND THE MECHANICAL CAUSE OF THE DRIFT, WHICH IS STILL OPEN.** His definition DOES reach every panel seat: it is in the dispatcher's SYSTEM prompt with the demonstration requirement intact, held by a guard of 6 tests. But the BRIEF TEMPLATE states the same standard as, in full, *say whether the repairs compose, conflict, or are independent* — the weak form, and the form a brief author reads. **2 declarations of 1 standard exist and they disagree.** Replacing the template's wording changes what every future seat is told, so it is his ruling and is an open item of the 2026-10-31 morning report.

## The additive standard

`additive-standard`: Work is additive — it adds to the reliability, functionality, accuracy, robustness and stated aims of the project. **Never disable or remove a feature. Removal only when something better renders it redundant**, and "better" means a COMMITTED MEASUREMENT showing the replacement dominates on a named property; a judgement that something is better is not evidence that it is. **Symmetrically, an addition that nothing reaches is not additive either**: every new flag, gate, subcommand or entry point must be wired to a caller and executed by a test.

**Why the symmetric form, measured.** Over this project's record since 2026-08-01, 11 confirmed defects were additions that did nothing — a severity checker that decided nothing, a confinement mechanism never called, `EXTEND` read by nothing, 264 orphaned clones, a write-once proof stamp — and **0** were removals of something needed (addition-side share 100%, Wilson [74.1%, 100.0%]). An unqualified "never remove" rule points at the failure mode that has not occurred here and away from the one that keeps happening. The removal half still binds, because the one near-miss was CC1 proposing to replace the model-derived severity with a rubric — caught by the founder, not by a mechanism.

**THE EVIDENCE FOR THAT CATCH IS NARROWER THAN THIS SENTENCE USED TO CLAIM. Corrected 2026-10-28, on his instruction to take the measurement first.** It read: a rubric "it had already measured as agreeing no better than chance (kappa = -0.0227, Fisher p = 0.78)". **Both figures reproduce EXACTLY** — kappa = -0.022688, Fisher p = 0.778818 over the 259 judgeable items of the 2026-09-02 blind audit — **and they cannot carry the sentence they were put under.** That corpus holds severities in [0.65, 0.74] ONLY, a window 0.09 wide, standard deviation 0.026915, against the archive's full [0.0, 1.0] and 0.226387 across 3,094 registry entries; the band is 0.139948 of all archive severities (433 of 3,094, Wilson [0.128170, 0.152620]). **Power against a strong relationship (P(CRITICAL) running 0.10 at severity 0 to 0.90 at severity 1, slope 2 ln 9 = 4.394449) is 0.144250**, and that strong hypothesis PREDICTS an exact expected in-band odds ratio of 1.256464 which the measured interval [0.516836, 1.569980] contains, alongside 1.0 — and **0.792050 of 20,000 draws under that hypothesis land INSIDE that same interval**, median 1.260417, so the observation is the MODAL outcome under the hypothesis this sentence used to treat as excluded. **AND "ONLY THE BAND MATTERS" IS FALSE**: 2,661 of 3,094 archive entries (0.860052, Clopper-Pearson [0.847325, 0.872093]) were classified at a severity the audit never examined, and 1,105 of the 1,389 CRITICAL calls the gate has ever made — 0.795536, Clopper-Pearson [0.773352, 0.816463] — sit ABOVE the band, where a disagreement is MORE consequential because nothing invites a second look. **THESE 3 ARCHIVE FIGURES MOVED AGAIN ON 2026-11-08 AND EVERY SUPERSEDED VALUE IS NAMED HERE DELIBERATELY, because a reader who remembers them needs to see which ones moved.** On 2026-11-04 they read 0.224319 over 3,237 entries, a band share of 0.132839, 2,807 of 3,237 at 0.867161 and 1,119 of 1,408 at 0.794744, and that movement was GROWTH: 2 runs landed on 2026-11-02 adding 55 severities, and 3,256 + 25 + 30 = 3,311 closed exactly. Hours later the same day they read 0.223168 over 3,311, a band share of 0.134400, 2,866 of 3,311 at 0.865600 and 1,144 of 1,440 at 0.794444. **THE 2026-11-08 MOVEMENT IS NOT GROWTH AND NOT LOSS — IT IS A FRAME CORRECTION, AND IT IS MINE.** `bench/logs/exp36_evidence_latest` is a SYMLINK to `exp36_evidence_20260407T004931Z` and the producer's glob walked BOTH, so one run's severities were counted TWICE: 65 frames globbed against 64 distinct after resolving, exactly 1 duplicate whose target was globbed directly as well. De-duplicating by resolved path drops the frame from 3,311 to 3,094 — 217 severities — and the symlink is LEFT WHERE IT IS, because a pointer may be the only route to a run whose directory has moved. Raised and ruled as B121. **THE SHARES BARELY MOVE, WHICH IS THE POINT: the double count inflated both sides of every ratio, so 0.865600 becomes 0.860052 and 0.794444 becomes 0.795536, and not one substantive claim in this block changes.** **THIS IS THE 3RD DRIFT OF THE SAME 3 FIGURES IN 10 DAYS** -- commit 2ee91196 re-pinned them on 2026-10-29 and, in the same commit, converted 2 sibling count pins into FLOORS for precisely this reason; those 2 floors passed the 2026-11-04 board while the 3 exact pins failed. **THE ARGUMENT IS UNAFFECTED, and that is the sentence worth reading twice:** every figure carrying inferential weight comes from the frozen 2026-09-02 audit file, which has 1 commit in its whole history, and not one of them moved by a single bit. **RE-RUN `scripts/the_severity_proxy_was_never_tested_2026-10-28.py` BEFORE QUOTING ANY ARCHIVE FIGURE HERE AGAIN.** So the pair is **UNINFORMATIVE about the rubric, not negative about it**, and "no better than chance" may not be said of the rubric in general. **THE CATCH ITSELF IS UNAFFECTED**: a replacement acts precisely AT the cut, and at the cut the band did measure chance. **THE BAND IS NOT A BLANKET EXCUSE EITHER**, which is the falsification this correction survived: the audit's 2 blind readers agree with EACH OTHER at kappa 0.836883 on the 93 items both judged (Fisher p = 6.230872e-17) while agreeing with the proxy at +0.016913 and +0.157562, so restriction bites the continuous predictor and not the binary construct, and the labels are sound. Drawing the same 259 severities from the full archive instead raises that power from 0.144250 to 1.0000, so the deficit is the window and not the sample size. Producer: `scripts/the_severity_proxy_was_never_tested_2026-10-28.py`; guard: `bench/tests/test_the_severity_proxy_was_never_tested_2026-10-28.py`, 31 assertions, 4 reversions red across 10 of them. **WHAT IS STILL OWED, AND IT IS NOT 63 OF HIS VERDICTS — CORRECTED 2026-10-29 ON HIS CHALLENGE.** The sentence here read that 63 full-range adjudications against the 5 clauses of `bench/exp40_baseline/CRITICAL_DEFINITION_PREREG_2026-05-18.md` were owed HIM, because *"No model can supply those labels, because peer-model CONFIRM votes are forbidden as evidence here and no other ground truth exists."* **HE CHALLENGED IT AND HE IS RIGHT.** His words: *"63 adjudications/verdicts (if they are verdicts like these?) is days worth of work for me. This seems like an unreasonable amount of work, and makes me wonder if you are applying the 'no-voting' rule too strictly? It is a rule intended for the models in the harness during experiments (simulated and real), not a rule that prevents you from doing work that is computationally reducible, and that might not normally be up to a HIL to decide."* **THE RULE'S OWN WORDS SETTLE IT AGAINST THE SENTENCE IT WAS USED TO SUPPORT.** The standing correction reads *"Findings confirmed programmatically or by HIL — no model voting"*, and the memory it comes from records the correction that produced it, *"When did machines get voting rights?"*, with the status model OPEN -> CONFIRMED (programmatic) or UNCONFIRMED -> HIL. **Programmatic confirmation is therefore 1 of the 2 PERMITTED routes, not a prohibited one**, and what is forbidden is a model VOTE to reject a finding — a different act from a deterministic script applying 5 pre-registered clauses whose decisions are reproducible and auditable. **AND THE PROJECT HAS ALREADY DONE IT ONCE:** the 2026-09-02 blind audit holds **286 first-pass and 108 second-pass verdicts** against those exact 5 clauses, each with written reasoning — so the claim that no model can supply such labels is contradicted by the corpus the original sentence was measuring. **A SEPARATE PROVENANCE GAP WAS FOUND IN THE SAME PASS AND IS NOT A CORRECTION OF HIS POINT BUT AN ADDITION TO IT:** that audit names NO SCORER, and its `ground_truth` field holds the withheld SEVERITY NUMBERS rather than human labels, so a result there is attributed to nobody. **63 IS A POWER FIGURE, NOT A WORKLOAD** (simulated power 0.916500; about 48 reaches 0.80; the closed form says 35 and is optimistic, simulating 0.6472, so it must not be quoted). **0 ITEMS HAVE BEEN SHOWN TO REQUIRE HIM:** `scripts/reproduce_rubric_human_queue_partition.py` states that an item is irreducible only if a falsifier cannot be written for it, and none has been shown untoolable — the 1,911 of 3,255 with no falsifier, 0.587097 Wilson [0.570090, 0.603899], are a TOOLING backlog. **WHAT A HUMAN IS STILL WORTH HERE IS VALIDATION, NOT PRODUCTION:** an anchor set he labels over items a programmatic adjudicator has already labelled detects a labeller agreeing at kappa 0.80 with probability 0.9537 at **30** labels against 0.9902 at 63, so most of what 63 buys is bought by 30. Producer: `scripts/how_many_adjudications_actually_need_him_2026-10-29.py`.

**Where this is enforced, so it is not itself an unwired addition.** `bench/confer_maths_panel_2026-09-05.py`'s SYSTEM prompt carries it to every panel seat by construction, and `bench/tests/test_additive_standard_2026-09-07.py` holds both directions: a capability set that may not shrink without a RETIRED entry, and a ratchet on config fields no test reaches.

## THE FOUNDER'S MACHINE IS A FIXED RESOURCE — HIS RULING, 2026-10-11

**His words:** *"You have to be aware of the resources you are working with. As you said sq (when in force) tells you not to overload Anthropic's servers. But clearly I also have limits, and unlike Anthropic, my resources don't change. So you will need to implement a permanent fix for this."*

**`sq` PROTECTS ANTHROPIC. NOTHING PROTECTED HIM, AND THAT WAS THE GAP.** `sq` throttles request rate out of courtesy to Anthropic's elastic infrastructure. His hardware is not elastic: a Macmini9,1, 8 logical cores, 8 GiB of RAM. This rule binds whether or not `sq` is in force.

**WHAT HAPPENED, MEASURED.** One audit fan-out spawned 48 agents which issued **2,310 local Bash calls** on his machine — 876 grep, 464 other, 416 git, 291 python3 and **263 pytest**. Model inference runs on Anthropic's compute; **every tool call runs on his**. Load averages immediately after the stop were 1.36 / 2.33 / 3.37, the 15-minute figure sitting 2.5× above the 1-minute one as the run drained off.

**THE BINDING CONSTRAINT IS MEMORY, AND THE HARNESS DEFAULT ALREADY EXCEEDED IT.** A pytest process tree on this repository peaks at **364.7 MiB** (42 RSS samples, 2026-10-11) against ~1.9 GiB of live headroom, so the machine holds about 5 concurrent heavy processes. The harness cap is `min(16, ncpu-2) = 6` and is derived **from cores alone**, so on 8 GiB it over-commits. Derived safe budget: **2 heavy, 6 light**. Producer: `scripts/local_resource_budget_2026-10-11.py` (SymPy monotonicity, z3 `unsat` on any budget below 1 or above the core ceiling). Guard: `bench/tests/test_the_local_resource_budget_binds_2026-10-11.py`.

**ONE BOARD, NOT MANY TARGETED RUNS.** 263 pytest invocations were issued where **1 full board** answers the test question for every item. A board is 3998.65 s; the fan-out spent 4557.8 s at the cheapest observed rate (1.14×) and 17045.0 s at the measured 3-file rate (4.26×). **Delegated work must consult a cached board, never invoke pytest itself.** The hook refuses an Agent/Task/Workflow call that instructs pytest inside delegated work; it never blocks CC1's own pytest.

**`ultracode` MEANS REASONING EFFORT, NOT UNLIMITED RESOURCES — HIS VOCABULARY, 2026-10-11.** His words: *"in my vocabulary 'Ultracode' should be reserved for 'reasoning effort' over unlimited use of other resources."* The harness's own framing says *"token cost is not a constraint"* and *"use the Workflow tool on every substantive task"*, and collapsing those two into "fan out by default" is what produced the 48 agents. **The trigger is the harness's and cannot be redefined here; the interpretation is this project's and is fixed by this directive.** **WHAT "SPEND FREELY" MEANS, DISAMBIGUATED ON HIS CHALLENGE OF 2026-10-11.** He asked whether the clause was unambiguous. It was not: "spend tokens" can be read as licensing more agents, because agents consume tokens too. **The resources are asymmetric and that asymmetry is the whole rule.** Reasoning effort — extended thinking, more P-pass passes, more independent verifications of the same claim — bills to his Max TOKEN ALLOWANCE and costs **0 local CPU and 0 local RAM**. Agents bill to that same allowance **and** occupy his 8 cores and 8 GiB. He rarely approaches the allowance, so DEPTH is close to free for him and BREADTH is not.

**SO: SPEND THE TOKEN ALLOWANCE MOSTLY ON DEPTH, AND ON BREADTH ONLY WHERE BREADTH IS WHAT THE QUESTION NEEDS — a direction of travel of roughly 70:30, REPORTED and never gated, for the reason given in `reasoning-depth-before-breadth` below.** **HE STRUCK THE ABSOLUTE FORM ON 2026-10-25**, which had read *never* on breadth: *"The 'never on breadth' is a little too explicit."* His reasoning is 2-sided and is recorded in full in that directive, including which half of it is measured and which half is still his untested hypothesis. Maximum reasoning effort, more falsification passes, more cross-verification of a single claim — yes, without hesitation. **Parallel agents — UP TO 6 ON ANY ONE TASK, which is a PERMISSION and is stated as a number in the `ag` budget row of the MC table above; that row is the canonical statement and is not restated here, so the 2 cannot drift apart.** Only for work that does not run pytest, and the heavy-work budget is stricter. **A task that is a script is a script, not a fan-out.** **AND THE CONVERSE, WHICH HE RAISED ON 2026-11-09 AND WHICH THIS BLOCK HAD NO ANSWER TO: a reluctance that slows the work down is a cost too.** His words: *"my gut feeling having watched you work since providing this instruction is that it has had no meaningful effect, other than to perhaps substantially slow you down in your work?"* Depth-first is a SEQUENCE, not a quota — think before fanning out, then fan out. Declining to fan out on work that is genuinely 6 independent sweeps is not depth, it is just slower.

**AND THE EVIDENCE SAYS DEPTH IS WHERE THE ERRORS ARE — on 2 PRODUCED figures, after the unproduced one was retired on his ruling of 2026-11-09, *"retire it as you have suggested"*.** **THE RETIRED FIGURE** read that of 12 errors on 2026-10-11, 10 were catchable by more careful reasoning before running anything, at 0.8333 with a Wilson interval and a binomial p against an even split. No script reproduced any of those 4 figures and the denominator could not be reconstructed: that date carries 14 memory files and which 12 the figure counted was nowhere recorded. It was `measured-rate-travels-with-its-script` broken inside the file that states the rule, and it is retired under `additive-standard`'s removal clause, where the named property the replacements dominate on is REPRODUCIBILITY. **WHAT STANDS, EACH WITH A COMMITTED PRODUCER:** `scripts/how_many_of_the_nights_errors_were_instruments_2026-11-03.py` — 16 of 18 errors were in the INSTRUMENTS rather than the subject, 0.888889, Wilson [0.672002, 0.968980], Clopper-Pearson [0.652880, 0.986249]; and `scripts/what_caught_my_errors_2026-10-29.py` — 0 of 7 errors noticed unaided, Wilson [0.000000, 0.354330], exact binomial p = 0.0078, with 5 of the 7 caught by executing an instrument and 2 by re-reading the record. Both carry their own stated limit: they count errors that were WRITTEN DOWN. The PREDICATE-ERROR point survives the retirement on its own evidence, because the instruments figure is exactly a count of errors in the checking rather than in the subject. Breadth would not have caught these; depth would.

## HIS SPELLING, AND IT IS A RULING NOT A PREFERENCE — 2026-10-05

**His words (annotation 61 of `Blockers_Shown_As_Settled_2026-10-05.txt`):** *"its just a very small point, more than a style preference than anything, but as a UK native, I tend to use the word programme as a way to denote a study, or a series of events, whereas I will use program, to denote a software program, or a TV show, or in other similar cases. As I said this is just a preference. But you should mark it nevertheless."*

**So: PROGRAMME for a study or a series of events** — the programme of study, a programme of experiments. **PROGRAM for software** — a computer program, a Python program. He is a UK native and the distinction is standard British usage.

**It was asked for on 2026-10-05 and recorded on 2026-10-11, 6 days later**, because it sat in a response file that `grep` treated as binary. That delay is the reason `Responses/` is now a FIRST READ resource read through `scripts/read_founder_responses_2026-10-11.py`. His own caveat on a different rule applies here too: *"Providing that rule isn't simply written and forgotten."*

## HIS TOKEN ALLOWANCE IS THE SECOND RESOURCE, AND IT WAS RAISED 7 DAYS BEFORE ANYTHING WAS BUILT

**His words, 2026-10-04** (annotation 235 of `Study_Runs_Opened_2026-10-03.txt`): *"I note there has been a general slow down in the project ... accompanied by a big spike in my Anthropic Max plan usage quota, and right now I am nearly out of my weekly allowance. This has never happened before in all the time I have had my Max Plan 20x subscription, even though you have been locked in ultra code mode ... for the most part I usually only barely scratch the surface."*

**IT SAT UNREAD FOR 7 DAYS** in a response file `grep` treated as binary, and the resource work of 2026-10-11 covers only CPU and MEMORY. This is the other half.

**THE RULE.** Before any fan-out, call `mcp__ccd_session_mgmt__get_usage` and read the **weekly** window. It is readable only from inside a session, so no hook can do it — `~/.claude/hooks/local_resource_budget.py` prints the demand on every allowed Agent/Task/Workflow call and the check itself is CC1's. Measured baseline, 2026-10-11 16:40 BST: Max plan, 5-hour window 28% used, **weekly all-models 33%**, weekly Fable 13%, extra usage DISABLED with 0.00 GBP spent of a 150.00 GBP monthly limit. His claim that he rarely approaches the allowance is therefore CORRECT on the current record, and the 2026-10-04 spike had reset.

`reasoning-depth-before-breadth`: **DEPTH and BREADTH both mean REASONING EFFORT. The difference is whether it is CONCENTRATED or DISTRIBUTED.** Founder instruction, raised 2026-10-05, reframed by him on 2026-10-25 because the first version said never to spend on breadth, which he judged too absolute. His words: *"The 'never on breadth' is a little too explicit. I think it should be a clearer, say 60:40 split, or a 70:30 split between reasoning depth and breadth. What do you think? But I do think you should be explicit about what depth and breadth mean in this directive, and that they do refer to reasoning. Too much depth and you may become blinkered and miss something. Too much breadth and your reasoning effort may become spread too thinly, and again you might miss something?"* And on sequencing: *"But can't we somehow direct you to use some of that reasoning depth prior to using these facilities also? What do you suggest?"* He also stated where it belongs: *"It's a directive that we agreed should be added to your local project and global CLAUDE.md resources."*

**THE 2 DEFINITIONS, as he asked for them.**
- **DEPTH** is reasoning effort CONCENTRATED in 1 context on 1 problem: tracing what depends on a change before touching it, deriving a result rather than asserting it, checking the predicate an instrument actually tests, and READING THE RECORD before making a claim about it.
- **BREADTH** is reasoning effort DISTRIBUTED across parallel contexts: every `Agent`, `Task`, `Workflow` and panel seat opens a context that reasons separately and returns a summary. The summary is the lossy part, and it is lossy in both directions, because neither context can see what the other missed.

**THE SEQUENCE IS THE RULE. THE RATIO IS A REPORTED TARGET, NOT A GATE.** This is the answer to his sequencing question and to the ratio question together, and the 2 halves are deliberately NOT given equal force.

**Why the ratio cannot be a gate: it is not measurable, and an unmeasurable rule is an unwired addition.** No counter labels a thought as depth or breadth, so no mechanism can check a 70:30 token split at the moment of a decision. `additive-standard`'s symmetric form forbids shipping a rule nothing can reach: 11 confirmed defects in this project were additions that did nothing, against 0 removals of something needed. A numeric ratio written as an enforceable rule would become the 12th. So 70:30 stands as the DIRECTION OF TRAVEL and is REPORTED, never enforced.

**Why the sequence CAN be a gate, and is.** Before any fan-out, 3 things must be stated: the hypothesis the fan-out is meant to test, what result would falsify it, and why 1 context cannot answer it. That is a precondition of exactly the shape `hooks/ffafp_stop_gate.py` already enforces for FIND, FOLLOW, ANALYSE, FIX and P-PASS, so depth-before-breadth is checkable by the same means rather than left to intention. A fan-out that cannot name its own falsifier is not breadth, it is delegation of the thinking.

**THE MEASUREMENT, with its producer, per `measured-rate-travels-with-its-script`.** `scripts/depth_and_breadth_are_measurable_2026-10-25.py` streams every session transcript and counts fan-out calls per calendar day. Against the 2026-10-05 pivot, **re-run TWICE on 2026-11-04 and the figures MOVED BOTH TIMES, which is why a measurement is quoted from its producer and not from memory**: 108 fan-out calls across 68 days before (1.5882/day) against **11 across 27 days** from the pivot (**0.4074/day**), Mann-Whitney U = **1241.5**, **p = 0.003089 (scipy) and 0.003044 (NumPy normal approximation with tie correction)**. Breadth fell, and the fall is still significant. **BUT THE DIRECTION CLAIM THIS SENTENCE USED TO MAKE IS WITHDRAWN.** It read that the fall was *more so than when this sentence was written*, because 9 days carried 0 further fan-out calls, with the rate dropping from 0.4444 and the p-value strengthening from 0.0199 by a factor of about 24. Measured again hours later in the same day, the from-pivot count had risen from 8 to 11 and the call total from 20,688 to 21,328, so the per-day rate ROSE from 0.2963 to 0.4074 and the p-value WEAKENED from 0.000819 to 0.003089, by a factor of about 3.8. A claim that a trend is strengthening is a claim about the NEXT measurement and decays faster than the figure it rests on; state the level and name the producer, never the trend in the level. The superseded figures are left named here deliberately, because a reader who remembers them needs to see which ones moved. Re-run the producer before quoting any of them again. **THIS SCRIPT ALSO CORRECTED CC1:** on 2026-10-25 figures of 1.2750/day, 0.4286/day and p = 0.003578 were quoted to him with no producer in existence; all 3 were wrong, the p-value by a factor of about 5.6. The rule caught its own advocate, which is the argument for it.

**AND THE HONEST LIMIT OF THAT NUMBER.** By CALL COUNT fan-out is a tiny fraction either way, 0.004634 of all calls before the pivot and 0.000516 from it, so under 0.5% in both windows. By TOKEN COST it is far larger, because each opened context spends its own allowance, and that per-call token cost is what the instrument cannot attribute. **Any statement of the form "70% of the allowance went to depth" is therefore outside what can be supported, and must not be made.**

**HIS 2-SIDED FAILURE ANALYSIS: 1 HALF IS MEASURED, THE OTHER IS NOT, AND THEY ARE NOT TO BE PRESENTED AS EQUALS.**
- **Too much breadth, MEASURED on 2 produced figures.** Stated in full above under the `ultracode` heading. The unproduced 10-of-12 figure was retired on his ruling of 2026-11-09; what stands is 16 of 18 errors in the instruments and 0 of 7 noticed unaided, each with a committed producer. Not restated here, so the 2 statements cannot drift apart.
- **Too much depth becoming blinkered: HIS HYPOTHESIS, UNTESTED HERE. [SPECULATIVE]** No measurement in this project bears on it, and saying otherwise would be the flattering-measure failure the record already names 3 times. **What would test it:** 2 counts set against each other, defects first surfaced by a SECOND independent context against defects first surfaced by further reasoning inside the first, both drawn from the same bounded pass budget. The decision rule is explicit so the test can fail: he is right, and depth alone goes blind, if the second-context share of all defects so classified has a Wilson 95% lower bound above 0.5000. The panel's 3 corrections to CC1's repairs on 2026-10-16 are the first candidate evidence and have not been analysed this way.

**WHY DEPTH IS NONETHELESS WHERE THE ALLOWANCE BUYS MORE.** Reasoning effort and agents draw on the same subscription, but agents additionally occupy his 8 cores and 8 GiB, which are a fixed resource. Depth costs tokens only; breadth costs tokens AND his machine.
