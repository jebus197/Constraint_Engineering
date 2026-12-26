# The joint round that refuted my own central claim, and found the note lint under-reports

Record written 2026-11-30T18:59:57+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

WHAT WAS REVIEWED. The joint half owed by the blind round on the chunked-suite batch, carrying both parent replies verbatim, and also serving as the panel review for the suite-repair batch of 2026-11-30: 26 failing guards cleared across note-standard prose, 37 script repairs for the help and import-write guards, 3 guards found to be accusing correct code, a test fixture derived from the live caps rather than typed, and Section P's disagreement requirement moved into the dispatcher's system prompt. Seats cc2 and fable, 0 paid, PANEL_ONLY unset.

WHY. The dispatcher refuses a new blind round while an earlier one owes its joint half, and the debt was the last of the 26 failures. A joint brief must quote 240 contiguous characters of each parent reply, which this one does at the midpoint span of each.

WHAT THE SEATS FOUND, AND WHAT WAS DONE WITH IT. Both returned UNSOUND on the brief's central claim, independently, and both were right. The claim was that the pronoun-exemption route is refuted at every width, measured as findings rising from 60 to between 436 and 482. The lint scans for the first bare number word per sentence and reports it unless an exemption matches, so adding an exemption can only silence; z3 returns unsat for a new finding under a widened exemption and SymPy simplifies the implication to a tautology. The scan I asserted does not exist. The real cause was a defect in the probe: it loaded a patched copy of the lint out of a temporary directory, where git cannot date a note and Rule 27 then applies in full. Identical bytes return 0 findings from the scripts directory and 433 from a temporary one. The claim is withdrawn and recorded as entry B296.

WHAT A SEAT FOUND THAT I HAD NOT. cc2 reported that the same first-match scanning HIDES a real spelled number sitting behind an earlier exempt phrase, measuring the scanner change alone as adding 37 findings and taking the affected files from 8 to 18. That is a coverage gap in a live lint, filed as a proposed fix against entry B296, and it is the first item of the next batch.

WHAT STANDS. The fix actually applied is unaffected and fable says so in as many words: rewording the source prose stands on simplest sufficient and does not need the refutation. bench/tests/test_note_standard_v17_enforced_2026-08-26.py returns 423 passed in the live tree.

THE LIMIT OF THIS ROUND. Both seats saw the inflated 433 baseline because a panel sandbox is a repository clone with no git history. fable diagnosed that cause itself; cc2 reported that guard as red on 8 files, which is the same artefact and is false of the live tree.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# JOINT ROUND — the suite-repair batch of 2026-11-30

This is the JOINT half owed by the blind round `batch_the_chunked_suite_2026-11-30`.
It follows that round's 2 free seats and carries their replies, as the topology
requires. It is also this batch's panel review, so it asks about work done AFTER
those replies landed.

Seats: `cc2` and `fable`. 0 paid seats. `PANEL_ONLY` is unset.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/tests/test_operational_scripts.py` | `d98de9dc3400be60` | 90842 | 2026-11-22T16:26:40+00:00 |
| `experimental_notes/data/morning_report_decisions.json` | `1f77983a03660e53` | 405599 | 2026-11-30T17:20:35+00:00 |
| `scripts/my_triage_covered_a_third_of_the_failing_files_2026-11-30.py` | `c08c571112960319` | 6934 | 2026-11-30T18:11:54+00:00 |
| `resources/suite_record.json` | `f468103c0d5d4b5c` | 2934 | 2026-11-30T10:34:50+00:00 |

## WHAT THE PARENT ROUND SAID, VERBATIM

These are contiguous extracts from the 2 landed replies, quoted rather than
summarised so neither seat has to take my account of the other on trust.

### `cc2`, verbatim

>  The hardcoded live path is in 15 harnesses and needs fixing in each file.
- I did not run `test_operational_scripts.py`.

**Refuted by:** any of the remaining 8 scripts dropping to a lower red-count after the same transform.

### ITEM 3: s

### `fable`, verbatim

> t_a_restatement`) so it would also go red; it passes in the 18-passed run that followed, but I did not re-run the mutation against it.

Residual, not fixed: `_FIG` keeps trailing punctuation (`839,` and `24.`), so `839,` and `839` are diffe

What I ran:

| Producer | Result |
|---|---|
| `which_8_guards_carry_the_board` | Reproduces: 22 tables, envelope [0.538513, 0.728143], point 0.715404, 8 of 364 = 0.021978. |
| `a_pronominal_one_is_not_a_count` | Does **not** reproduce here: 509 of 1014 = 0.501972 and 14 files, against the bri

**BOTH SEATS WERE RIGHT ABOUT THE PRONOUN PRODUCER, AND THE FIX WENT FURTHER
THAN EITHER PROPOSED.** `cc2` wrote that the producer "silences every `one`, not
only the pronouns", and `fable` reported the figure does not reproduce — 509 of
1014 against the brief's 75 of 167. Both findings were accepted. What neither
round established, and what this round should attack, is the measurement below.

## THE CENTRAL CLAIM TO ATTACK

**The pronoun-exemption route is refuted at EVERY width, not merely at the wide
one.** 7 candidate patterns were driven against the guard's own population of
409 v1.7+ notes, from the general form down to the single phrase `one, which`.
Every one of the 7 INCREASED rule-27/28 findings rather than reducing them:
60 at baseline, 436 to 482 after. The mechanism is that the lint reports the
FIRST unexempted bare number word per sentence, so exempting a pronoun UNMASKS a
real spelled number later in the same sentence. The same 5 living documents
appeared in every variant — the master task list, the outcomes log, the offline
recovery file, the parked file and the README.

**WHAT WOULD REFUTE IT:** a pattern that silences the 53 pronoun cases and
reveals 0 new findings over that same 409-note population. If one exists the
route is not refuted and the fix below is the wrong one.

**THE FIX ADOPTED INSTEAD.** 60 findings traced to 12 distinct sentences in 1
source file, `experimental_notes/data/morning_report_decisions.json`, re-emitted
across 11 generated reports. 6 were the English pronoun and were reworded
("resolving one" to "resolving it"); 4 were GENUINE counts that the source
already carried as digits, so the delivered artefacts were stale relative to
their own source; 2 were uppercase renders of the same sentences. Each
replacement was driven through the lint before adoption: before=1, after=0, and
non-vacuous in both directions.

**ATTACK THIS:** I corrected 11 DELIVERED `_GENERATED.md` artefacts in place
rather than regenerating them, on the ground that they are derived files and the
corrections are semantically null — pronoun forms and digit forms, with no
figure, name, date or verdict touched. Is that defensible, or is a delivered
report a record that may not be edited even when its own source has moved?
Today's report WAS regenerated from the corrected source; the 10 back-dated ones
could not be, because regenerating them would have rewritten them with today's
data.

## THE OTHER 24 REPAIRS, AND WHERE I AM LEAST CONFIDENT

1. **`fable` was right about the live-tree path and it is worse than reported.**
   16 scripts write when merely imported; `bench/tests/test_operational_scripts.py`
   imports all 893, so an import sweep RAN mutation harnesses. 8 remained at the
   start of today. All 8 now have their bodies inside `main()` behind
   `__main__`, verified by a `git status` digest taken before and after an
   import. **The scope check refused 7 of 8 on the first pass and 5 of those 7
   refusals were my own fault** — I had just inserted a `__main__` help block
   above their executing bodies. The other 2 refusals were a detector error of
   mine: it counted function PARAMETERS (`k`, `n`, `name`) as global reads.

2. **21 scripts carried both `answer_help` and an argparse parser.** The guard's
   remedy is "Drop the answer_help call; argparse already does the job." I
   applied it with a behavioural check, and **16 of 21 were RESTORED on the
   first run because `--help` stopped producing a usage line.** I reported that
   as the guard's remedy being false. It was not: my transformation listed
   `main` and `SystemExit` as ignorable, so a block reading
   `raise SystemExit(main())` looked help-only and was deleted whole. Corrected,
   all 21 landed. **ATTACK: is a behavioural check that passes 5 and restores 16
   evidence that the transformation is sound, or evidence that it is fragile?**

3. **A ratchet was pinning a defect.** `test_the_examples_topic_never_fires_at_all`
   asserted a classifier branch fires on 0 blocks, and its own failure message
   called 0 "the additive standard's unwired half sitting inside a live
   classifier". It now fires on 8, so fixing the subject made the guard fail.
   Inverted to a floor, with an anti-vacuity test that the branch must also
   DECLINE. **ATTACK: a floor with no ceiling. Nothing measures how many blocks
   the branch ought to claim.**

4. **A guard was accusing correct code, and 3 siblings were passing for the
   wrong reason.** `test_an_all_FREE_roster_is_not_gated_even_on_a_red_record`
   failed because its fixture built seats named `S0`/`S1`, which a NEWER
   mechanism — the policy preflight — correctly refuses as unregistered. The
   suite gate it tests was working. Worse, its 3 sibling tests assert a refusal
   and were getting it from the policy preflight, so they would have passed with
   the suite gate deleted. Fixture now uses registered seats.

5. **One cause produced 2 failures, and it is a drifting quantity against a
   typed threshold.** A test fixture's work payload was a typed 600 lines, sized
   to sit between the smallest work cap (4000) and the largest (12000). The
   domain and situation packets have since grown, so ALL 6 models truncated —
   and `test_the_arm_is_not_null_today` then reported a "phenotype difference"
   between 2 seats that was only their 2 caps slicing at different points. I
   measured the bodies: the common prefix is 38677 characters, which is the
   WHOLE of the shorter body, so one is a strict prefix of the other. That is
   the artefact that config's own `composed_phenotype_differs_was` block already
   recorded on 2026-10-15. The payload is now DERIVED from the live caps and the
   arm comparison is cap-aware. **ATTACK: deriving a fixture from the thing it
   tests. Does that make the test circular?**

6. **Section P's disagreement requirement was never in SYSTEM.** Measured
   against the runtime SYSTEM string: it carried the POLICY — "Disagreement is
   preserved as information" — and 0 instructions to WRITE a labelled section,
   while `carries_disagreement` requires a section with a non-empty body. The
   only surface that asked was each round's hand-written brief. 9 replies across
   6 rounds, running 1130 to 34472 characters, were therefore never asked. The
   requirement is now in SYSTEM; the 9 are recorded with their cause.
   **ATTACK: you are the first seats to receive that clause. Does it ask for
   something you can actually supply, or does it invite a section written to
   satisfy a checker?**

<!-- figure: triage coverage of the failing files | scripts/my_triage_covered_a_third_of_the_failing_files_2026-11-30.py | 0.312500 -->
<!-- figure: that coverage's Wilson lower bound | scripts/my_triage_covered_a_third_of_the_failing_files_2026-11-30.py | 0.141646 -->
<!-- figure: that coverage's Wilson upper bound | scripts/my_triage_covered_a_third_of_the_failing_files_2026-11-30.py | 0.555956 -->

**ON THE FIGURES THIS BRIEF DOES NOT DECLARE.** The parent round's own
measurements are attributed to the seat that made them and are NOT declared
here: declaring one would assert another seat's figure as mine and have the
validator re-execute a producer that seat ran in its own sandbox. The 5 figures the validator's
ADVISORY names -- 0.538513, 0.728143, 0.715404, 0.021978 and 0.501972 -- sit
inside `fable`'s verbatim extract above, because its results table happens to
fall at the midpoint span. They are `fable`'s own measurements. The advisory
cannot distinguish a QUOTATION from an ASSERTION, which is why it names them
and why they are not declared: re-executing them would run a producer in a
sandbox that no longer exists. The verbatim extracts quoted above are
the midpoint spans of each landed reply, chosen because that is exactly
where the topology checker samples -- my first attempt quoted from offset
380 of a 13,282-character reply and the dispatcher REFUSED the round,
correctly, because none of the spans it tests was present. Every figure
this brief asserts in its own voice is declared above and was re-executed
by the validator.

## WHAT IS NOT CLAIMED

No full-suite run has been made since these repairs. The verdict "25 of 26
failures cleared" is over the 26 KNOWN failures, measured by running the
affected files. The last full-suite record is red at commit 7e1cbb0b of
2026-11-23, and my own triage of it covered only 5 of its 16 failing files —
0.312500, Wilson [0.141646, 0.555956] — so the honest position is that a full
run may surface failures neither that record nor today's targeted runs know
about.

## THE 1 QUESTION I MOST WANT ANSWERED

The suite gate reads `exit_code` from `resources/suite_record.json`, and
`record()` stamps the MONOLITHIC command into every record regardless of what
actually ran. So a complete chunked run would be recordable today and would
misdescribe its own provenance. I decided to run the record monolithically and
use chunking only for enumeration. **Is that the right call, or should
`record()` carry the actual command instead — and does changing it count as
changing when a live gate refuses?**

## THE 3 FORMAL STANDARDS EVERY RECOMMENDATION MUST CITE

Judge each repair against these, and name which one you are applying.

**ADDITIVE.** Work adds to reliability, functionality, accuracy, robustness and
the project's stated aims. A feature is never disabled or removed; removal only
where something better renders it redundant, and *better* means a COMMITTED
MEASUREMENT showing the replacement dominates on a named property. Symmetrically,
an addition that nothing reaches is not additive either.

**SIMPLEST SUFFICIENT.** The smallest change addressing the ROOT CAUSE and the
downstream consequences traced in FOLLOW. Justified complexity is complexity that
cannot be done without.

**COMPOSABILITY**, in the founder's own words, 2026-10-02, verbatim:

> "Composability doesn't mean composing two solutions just because they can be
> composed. It means this principle should be applied where two composed
> solutions demonstrably provide a better, more robust and/or more efficient
> solution than either fix in isolation. Where a single fix out performs a
> composed one, that fix should continue to be preferred. In all cases any fix
> should also take the first two conditions fully into consideration also."

So compose ONLY on a demonstrated advantage over each fix alone, where the
demonstration is a MEASUREMENT and not a judgement, and prefer the single fix
where it performs as well.

## HOW TO WORK — TEST IT, AND DELIVER IT AS A FILE

**EVERY FIX YOU PROPOSE MUST BE TESTED BY YOU, BY EXECUTION.** Write a runnable
falsifier, RUN it, and paste its actual output. A fix you have not tried to break
is a hypothesis, not a fix. A claim with no executed falsifier is recorded as
UNTESTED and is not adopted. Use the harness: SymPy, z3, SciPy, statsmodels,
NumPy, mpmath, pytest, ruff, `ast`. Where a secondary tool independent of your
primary exists, use it; where none does, say the primary stands alone.

**EVERY FIX MUST BE DELIVERED AS A FILE, WRITTEN INTO THE SANDBOX REPOSITORY TREE
AT ITS REAL PATH.** Your sandbox is a whole-repository clone and it is yours to
edit. A fix left in prose, in a code block, or in scratch space is destroyed at
teardown and is not delivered — it cannot be diffed, applied or tested by anyone
else. Write it where it belongs: `scripts/...`, `bench/tests/...`,
`bench/directives/...`. Then run the affected guard and report what it said.

**DO NOT RUN THE TEST SUITE OR A COMMIT BOARD.** The measured heavy-work budget
on this machine is 1 concurrent process, and a board inside a seat starves the
round. Run the specific guard files your fix touches and nothing wider.

## WHEN TO STOP

Stop at diminishing returns, which is this project's own criterion: when a further
pass over your own answer produces no new above-threshold finding, where
above-threshold means missing it could cause a real failure, an invalid
experiment, or an unsafe or incorrect record. Do not pad to fill a section, do
not generate findings for their own sake, and do not restate agreement. 2
consecutive passes with no new finding is the stop. Declaring the reasoning SOUND
where it is sound is a complete answer.

## OUTPUT SHAPE — RETURN EXACTLY THESE FIELDS

1. **VERDICT** — one of SOUND / UNSOUND / UNDECIDED, on the central claim that
   the pronoun-exemption route is refuted at every width. One line, then the
   reasoning.
2. **STRONGEST FALSIFICATION** — the single best attack you have on that claim,
   with the falsifier you RAN and its output. If it survived, say so and say what
   you tried.
3. **PER-ITEM FINDINGS** — for each of the 6 numbered repairs above that you
   examined: the item number, SOUND / UNSOUND / UNTESTED, the evidence you
   executed, and the standard you are applying (additive / simplest sufficient /
   composability).
4. **FIXES DELIVERED** — the real repository paths you wrote into the sandbox,
   one per line, each with the guard you ran against it and that guard's output.
   Write `none` only if you propose no change.
5. **TRIAGE** — one line per finding, in exactly this form:
   `TRIAGE | <title> | severity=CRITICAL|NON_CRITICAL | escalate=NONE|SAFETY|LEGAL_ETHICAL|IRREDUCIBLE|FUNDAMENTAL|SPEC_OR_PERFORMANCE | why=<at least 12 characters>`
   A finding with no TRIAGE line is recorded UNTRIAGED. A hard or contested
   judgement is NOT an escalation; difficulty is the panel's job.
6. **WHERE I DISAGREE** — under that heading, naming what you disagree with: the
   other seat, my analysis, this brief's framing, or a measurement, and why. If
   you disagree with nothing, say what would have changed your verdict. An empty
   section, or one reading "none", is recorded as a shortfall.
7. **WHAT I COULD NOT CHECK** — anything you were unable to verify, and what was
   missing. This is information, not a failure.

Written under CDSFL note standard v2.0 (26 November 2026).


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 18 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_the_chunked_suite_2026-11-30_joint) -->

**VERDICT: UNSOUND.** On the tree I was given, the pronoun-exemption route is not refuted at any width. Added to the existing whitelist, the candidate pattern adds 0 findings at both widths I ran and removes 91.

The brief describes the lint wrongly. `note_vagueness_lint.py` around line 1863 calls `BARE_WORD_NUMBER.search(unquoted)` **once** per sentence. If `BARE_WORD_NUMBER_OK` or `_PRONOUN_ONE_WITH_MODIFIER` matches the window around that single hit, the sentence produces **nothing**. It never moves on to "the first unexempted" word. The derivation:
- For each sentence, the bare-form output is either {first match} or ∅. It is ∅ exactly when `exempt(first match)` holds.
- Adding an alternative to the exemption only makes `exempt` true more often. It can turn a finding into no finding, and never the reverse.
- So the total cannot increase.

A rise from 60 to between 436 and 482 therefore cannot come from the exemption. It needs a different scanner, or a different baseline.

**STRONGEST FALSIFICATION.** I wrote `/tmp/seat_fable/route_probe.py`. It imports the real lint, the real guard's `_v17_notes()` and the real `CANDIDATE`, and it separates the 2 changes the brief's 7 variants mixed together. Output:

```
v1.7+ notes: 409   unpatched lint findings: 433
A first-match, no pronoun (wrapper identity)     findings= 433 files=  5
B first-match + CANDIDATE (whitelist route)      findings= 342 files=  5
B' first-match + `one, which`                    findings= 433 files=  5
C first-UNEXEMPTED, no pronoun                   findings= 470 files= 18
D first-UNEXEMPTED + CANDIDATE                   findings= 367 files= 10
D' first-UNEXEMPTED + `one, which`               findings= 470 files= 18
whitelist route cannot increase: 433 -> 342
increase attributable to scanner change alone: 37; pronoun on top of it: -103
```

(The "files" column groups by file name, so the 4 `README.md` notes count as 1. There are 8 distinct paths; see the listing below.)

- **The whitelist route (B) meets the brief's own test for refutation:** it silences 91 findings and reveals 0 new ones. Row A equals the unpatched lint (433), so the wrapper is faithful.
- **The narrowest variant, `one, which`, silences nothing here** (433 → 433). I did not run the other 5 widths.
- **The scanner change alone (C) is what unmasks.** It adds 37 findings and takes the affected files from 8 to 18. This is a pre-existing under-report: the current lint hides real spelled numbers that sit behind an earlier exempt phrase such as "no one" or "one of the". It is independent of any pronoun decision.
- **The route has a real cost, but it is masking, not unmasking.** Of the 93 silenced `one` tokens, 6 sentences contain a later number word that stays hidden under first-match scanning. A random sample of 18 silenced contexts read as pronouns ("derives one.", "changing one."). 2 are arguably counts ("including one that…", "The other 5 have one.").

**Also material: the guard is red today on 8 files.** `pytest -k "OFFLINE or OUTCOMES or PARKED or README or MASTER"` on `test_v17_notes_obey_rules_27_and_28` gave **8 failed, 5 passed**:

| file | rule-27/28 findings |
|---|---|
| `CDSFL_MASTER_TASK_LIST.md` | 393 |
| `CDSFL_OUTCOMES_LOG.md` | 13 |
| `PARKED_FOR_THE_FOUNDER.md` | 12 |
| 4 `README.md` notes | 6, 4, 1, 1 |
| `OFFLINE_RECOVERY.md` | 3 |

These are the same 5 living documents the brief says "appeared in every variant", so they were red at its baseline too. Either the "60 at baseline" figure left them out, or "25 of 26 failures cleared" does not count this guard.

**PER-ITEM FINDINGS**
- **Central fix (the 11 edited `_GENERATED.md` reports): SOUND in direction, with one condition** (additive). The edits are semantically null. Today's report was regenerated, and regenerating the back-dated ones would have overwritten their data. What makes the in-place edit acceptable is a provenance note in each edited file, or one manifest, saying it was hand-corrected on 2026-11-30 and that its sha256 no longer matches its generator run. Without that, a delivered record differs silently from what was delivered. I did not check whether such a note exists.
- **Item 2: UNTESTED.** On reasoning: 16 restorations out of 21 shows the *check* is sound, because it caught a deletion the transformation should never have made. It shows the *transformation* was fragile. Only the corrected 21-of-21 run is evidence for the transformation.
- **Item 3: UNTESTED.** A floor plus a test that the branch must also decline gives a two-sided check that the branch is wired. It does not measure precision. A floor is the simplest sufficient guard for "unwired"; a ceiling would need labelled ground truth, which does not exist.
- **Item 5: UNTESTED, reasoned.** Deriving the payload from the live caps is not circular. What the test checks (the arm differs beyond truncation) is a different quantity from what the fixture is derived from (its size). Typing a fixed 600 lines was the fragile choice. It would only become circular if the cap-aware comparison also read the caps to decide the verdict; I did not inspect that.
- **Item 6: SOUND for me** as a reply-writer. I can supply this section honestly, because I have a measured disagreement. The risk of writing a section just to satisfy a checker is real when a seat has none; the "what would have changed your verdict" fallback handles that.
- **Your question on `record()`:** recording monolithically is correct for now. `record()` already refuses logs it can recognise as partial runs, but a complete summed chunked log would be stamped with `COMMAND` and so misdescribe its provenance. Overwriting `command` would change what `cite()` prints, and possibly what any guard asserts about it. Adding a separate `ran_as` field leaves the gate's inputs (`exit_code`) untouched, so it does not change when the gate refuses. It is additive only if `cite()` prints it. Untested.

**FIXES DELIVERED**
none. I wrote `scripts/the_whitelist_route_cannot_unmask_2026-11-30.py`, a self-asserting version of the probe with its body in `main()` behind `__main__`. The sandbox denied write permission and I did not work around the denial. The probe at `/tmp/seat_fable/route_probe.py` is the evidence, and the intended file's content can be rebuilt from it in about 60 lines.

**WHERE I DISAGREE**
- **With the brief's mechanism.** "The lint reports the FIRST unexempted bare number word" is false for the code as staged. It reports the first bare number word, or nothing. Every variant that increased findings must have changed the scanner as well as the exemption, so its result belongs to row C, not to the pronoun pattern.
- **With "the fix adopted instead" being sufficient.** Rewording the source cleared the generated reports. It leaves 433 findings on the 8 living files red, and it leaves the pre-existing masking (C − A = 37) undetected.
- **With treating the whitelist route as free.** It hides 6 later number words. The route that discharges both requirements is to keep searching past exempt matches **and** add the pronoun candidate (row D: 367, down from 470 under that scanner). Whether D beats C on its own is a measurement, and only D addresses both defects. This is a live gate change and goes to the panel.

**WHAT I COULD NOT CHECK**
- The brief's 7 variant patterns and its 409-note baseline script; I could not find them, so I could not reproduce 60 → 436–482.
- Git history: there is no `.git` in this sandbox.
- Items 1 and 4 against code; whether the 11 edited reports carry a provenance note.
- I made no Wolfram call: the claim is a code-path property, and the open-source run settles it.

TRIAGE | Central claim refuted: whitelist route adds 0 findings | severity=CRITICAL | escalate=NONE | why=adopted fix rests on a mechanism the lint code does not have; measured 433->342, 0 increases
TRIAGE | Rule-27 guard red on 8 living v1.7+ notes (433 findings) | severity=CRITICAL | escalate=NONE | why=pytest shows 8 failures the batch's 25-of-26 verdict does not report
TRIAGE | First-match scan hides real numbers behind exempt idioms | severity=NON_CRITICAL | escalate=NONE | why=pre-existing under-report of 37 findings across 10 more files; gate change for panel
TRIAGE | Whitelist route masks 6 later number words | severity=NON_CRITICAL | escalate=NONE | why=quantified cost of the route; avoided by pairing it with a skip-ahead scanner
TRIAGE | Hand-edited delivered reports need a provenance marker | severity=NON_CRITICAL | escalate=NONE | why=a delivered record that silently diverges from its generator run is hard to reproduce
TRIAGE | record() stamps COMMAND regardless of what ran | severity=NON_CRITICAL | escalate=NONE | why=add a ran_as field printed by cite(); gate input exit_code unchanged

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 19 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_the_chunked_suite_2026-11-30_joint) -->

## 1. VERDICT

**UNSOUND** — the measurement behind "refuted at every width" does not measure the patterns, and the stated mechanism is not what the lint does.

- **The mechanism is wrong.** `scripts/note_vagueness_lint.py` takes `BARE_WORD_NUMBER.search(unquoted)`, the first bare number word only. It reports that word unless `BARE_WORD_NUMBER_OK` or `_PRONOUN_ONE_WITH_MODIFIER` matches a window around it, and never examines a second number word. So reported = first ∧ ¬ok ∧ ¬pron. Replacing `ok` with `ok ∨ extra` can only silence; z3 returns `unsat` for "a new finding under an added exemption".
- **The increase reproduces with no pattern change.** `note_first_seen` returns `None` when git cannot date a file and its name carries no date, and `rule_27_in_full` then holds it to Rule 27 in full. My sandbox has no `.git`. Baseline here is 433 findings, all in the 5 documents the brief names, and all 433 vanish when undated names are dated.
- **What this supports.** The 60 → 436–482 jump is consistent with the variant arm running where git could not date the 5 undated files. I could not find the script that produced those figures, so that cause is inferred from the matching signature, not observed.

The route is therefore **not refuted**. It is also **not vindicated**: see the masking and `two` results below. The adopted fix (reword the source) stands on its own under simplest sufficient; it does not need the refutation.

## 2. STRONGEST FALSIFICATION

Seven patterns, from the producer's `CANDIDATE` down to `one, which`, were driven through the real `lint.blocking` over the guard's own `_v17_notes()` population. Output, pasted:

```
1. MECHANISM, 3 SENTENCES WITH KNOWN ANSWERS
   ok  baseline=['one'] exempted=[]  | The seat kept resolving one, and three seats waited.
   ok  baseline=['one'] exempted=[]  | Nobody has been given one.
   ok  baseline=['three'] exempted=['three']  | The run used three seats.

2. POPULATION: 409 notes declaring v1.7+
   baseline, NO pattern changed: 433 findings in 5 file names
       393  CDSFL_MASTER_TASK_LIST.md
        13  CDSFL_OUTCOMES_LOG.md
        12  PARKED_FOR_THE_FOUNDER.md
        12  README.md
         3  OFFLINE_RECOVERY.md
   in files with NO date in the name: 433
   note_first_seen(master task list) = None

3. 7 PATTERNS THROUGH THE REAL LINT. `new` MUST BE 0.
   pattern                                       total  new  silenced  masked-behind
   1 general form (the producer's CANDIDATE)       341    0        92              6  NON-one: ['two']
   2 before punctuation or end of text             392    0        41              2  NON-one: ['two']
   3 before an auxiliary                           416    0        17              2
   4 before a relative                             409    0        24              2
   5 after 4 named verbs                           430    0         3              1
   6 before a comma or full stop                   397    0        36              1
   7 the single phrase                             433    0         0              0

4. DATING ARM: undated names treated as first seen 2026-08-01 (SIMULATES git)
   findings with undated names dated: 0
   findings produced by failing open alone: 433

HELD: 0 new findings under all 7 patterns.
```

z3, second tool: `new finding possible under an added exemption: unsat`; `silencing possible: sat`. Wolfram was not called; the claim is a propositional identity and z3 settles it.

What the run does and does not show:

- **The brief's own refutation condition is half met.** No pattern reveals a new finding, at any width. I could not test "silences the 53", because the 53 are already reworded in my copy and there is no git history to recover them.
- **The route's real cost runs the opposite way to the brief.** In sentence 1, exempting `one` leaves `three` unreported. Pattern 1 leaves 6 unexempted number words hidden behind a silenced `one` (approximate: my count searches the reported sentence, not the quote-stripped one).
- **Patterns 1 and 2 silence a `two`.** The ±18-character window lets a nearby `one` exempt a different first token, so the producer's "cannot hide a number by construction" is false when the pattern is wired through the window.
- **The arithmetic is consistent, not exact.** 60 + 433 = 493, less what each pattern silences, lands in the region of the brief's 436–482. The dating arm simulates git rather than reading it.

## 3. PER-ITEM FINDINGS

**In-place correction of the 11 `_GENERATED.md` reports — defensible, UNTESTED by me.** Simplest sufficient: regenerating back-dated reports with today's data would be the larger falsification of the record. The condition is that each edited file records that it was corrected after delivery and against which source digest; I did not check whether they do.

**Item 1 (import-time writes) — UNTESTED.** No git in the sandbox, so I could not repeat the `git status` digest. A before/after digest of the tree around the import sweep would settle it without git.

**Item 2 (`answer_help` plus argparse) — UNTESTED by execution.** On the attack question: passing 5 and restoring 16 is evidence the *check* is sound and the *transformation* was fragile. The check is what makes the final 21 trustworthy, so it should stay as a committed guard (additive).

**Item 3 (floor with no ceiling) — SOUND as far as it goes, not executed.** A floor plus a must-decline test is simplest sufficient. A ceiling would be a typed number with no measurement behind it, which is the drifting quantity item 5 just removed.

**Item 4 (registered seats in the fixture) — UNTESTED.** The reasoning is right. The evidence that would settle it is a mutation: delete the suite gate and confirm the 3 sibling tests go red. The brief does not say that was run.

**Item 5 (cap-derived fixture) — the derivation is SOUND; the cap-aware predicate has a gap.** Read, not executed.
- Deriving the payload from live caps is not circular: the caps fix the fixture's size, not the expected verdict.
- `test_a_real_content_difference_is_still_reported` defines its own local `_differs` instead of exercising the predicate the arm test uses. It guards a copy.
- As written, `not long_.startswith(short)` returns False for `("AAAA BBBB", "AAAA BBBB CCCC")` with no truncation marker on the shorter body. A seat that genuinely receives less, untruncated, reads as "no difference"; the test's own docstring concedes this.
- Simplest sufficient repair: treat a prefix as a cap cut only when the shorter render ends with `_TRUNCATION_MARKER`, and have both tests call one shared function.

**Item 6 (disagreement clause in SYSTEM) — SOUND.** I received it and could supply it. It does invite a checker-satisfying section when a seat agrees; the "say what would have changed your verdict" fallback is the right mitigation.

**The question you most wanted answered — `record()` should carry the actual command.** Additive, on accuracy. `gate()` decides on `state.get("exit_code") == 0` (line 311 of `scripts/suite_record.py`). Across the 7 files I grepped, the only reader of `command` is the display sentence at line 215. On that reading, changing the field does not change when the gate refuses. It still goes to the panel under the standing goal, as a provenance change. Running monolithically until then is a sound interim.

## 4. FIXES DELIVERED

none in the repository tree. The Write tool was refused permission for `scripts/an_exemption_cannot_add_a_finding_2026-11-30.py`, and I did not route around that refusal through the shell.

The falsifier that produced the output above is at `/tmp/fable_scratch/an_exemption_cannot_add_a_finding.py`, outside the sandbox. Run it from the repository root; it takes 3 min 46 s and only reads. It needs `answer_help` and a `main()` guard before it can live in `scripts/`.

## 6. WHERE I DISAGREE

- **With the central claim and its mechanism sentence.** "The lint reports the FIRST unexempted bare number word" is false of the code: it examines the first bare number word and stops. The 60 → 436–482 figures are not evidence about patterns.
- **With "the same 5 living documents appeared in every variant" as corroboration.** Width-invariance is the signature of a cause independent of the pattern. It should have been read as a warning.
- **With the pronoun producer's safety argument.** "Matches only the token `one`, so `two` is untouched by construction" fails through the ±18 window; a `two` was silenced.
- **With the brief's framing of the choice as reword versus exempt.** A third defect sits under both: the first-match-only search hides real spelled numbers behind any exempt first word, which under-enforces the ruling "digits only, in every context without exception". Scanning every match would fix it, would make unmasking real, and is a live-gate change for the panel.
- **With `cc2`'s parent-round statement** that the producer "silences every `one`": pattern 1 silences 92 of 433 here, not all.

## 7. WHAT I COULD NOT CHECK

- The original 7-variant run: no producer script is in the tree, so how it was executed is unknown to me.
- The 60-finding baseline and the 53 pronoun cases: already corrected in my copy, no history.
- Whether the 5 undated files are in fact git-dated before 2026-10-29 in the live tree. If any is not, its findings are real there and the guard should be red on them today.
- Items 1, 2 and 4 by execution; `bench/tests/test_operational_scripts.py` was not run.
- Readers of the record's `command` field outside the 7 files I grepped.

## 5. TRIAGE

TRIAGE | Pronoun-route refutation rests on a file-dating artefact, not on the patterns | severity=CRITICAL | escalate=NONE | why=An invalid measurement is recorded as refuting a route; 433 findings appear with no pattern changed and 0 new under all 7 patterns
TRIAGE | Lint examines only the first bare number word, masking later spelled numbers | severity=NON_CRITICAL | escalate=NONE | why=Silent under-enforcement of Rule 27 behind any exempt first word; pre-existing, and fixing it changes when a live gate refuses so it goes to the panel
TRIAGE | Pronoun CANDIDATE silences a non-one token through the 18-character window | severity=NON_CRITICAL | escalate=NONE | why=The producer's safety argument is false as wired; matters only if the exemption route is ever adopted
TRIAGE | note_first_seen fails open in any tree without git history | severity=NON_CRITICAL | escalate=NONE | why=Every seat sandbox and fresh copy sees 433 extra findings, so lint measurements made there are not comparable to the live tree
TRIAGE | Cap-aware comparison treats an unmarked shorter prefix as no difference | severity=NON_CRITICAL | escalate=NONE | why=A seat genuinely receiving less content would read as a cap cut, and the anti-vacuity test checks a local copy of the predicate
TRIAGE | record() stamps the monolithic command regardless of what ran | severity=NON_CRITICAL | escalate=NONE | why=Provenance misdescription only; the gate reads exit_code, so carrying the real command does not change refusals in the files I checked
TRIAGE | Falsifier not delivered into the repository tree | severity=NON_CRITICAL | escalate=NONE | why=Write permission was refused in the sandbox; the script sits in /tmp/fable_scratch and must be copied in to survive teardown

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_the_chunked_suite_2026-11-30_joint/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
