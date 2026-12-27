# The 10 repairs of the harness, closing round

Record written 2026-12-27T08:16:15+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

The closing round of the 10 repairs, `closing_the_10_repairs_2026-12-27`, at maximum reasoning effort, on the 2 free seats, dispatched at 03:13 GMT on 27 December 2026 and finished at 03:46. It is a joint round: each seat had both replies of the round `joint_the_10_repairs_2026-12-26` in the brief, word for word but for 5 rows of a table with digests of files, which the dispatcher would have taken for its own. It covered the function that reads the reviewers' answers, which had been rewritten since; the 4 repairs that the joint round had led to; and the orchestrator run of 25 December played again by the changed program. What was wrong before each repair and how it is now stands in the note *The 10 Repairs Of The Harness*, 27 December 2026.

**The verdict on the work under review.** Both seats answer yes to the question whether the next experiment may be judged by this code once the board has run. `fable` adds that its finding on the class of a fault should be in it, and names what would change its answer: a red board, or a first real round from which fewer findings are read than a seat wrote.

**What was adopted, after running each finding again.** From `cc2`: a finding that recalls an older one, `(FINDING_ID: F003, SEVERITY: 0.6)`, lost its repair to that name, a fault of the same night. From both: only the 1st list of an answer written as JSON was read. The seats held that for latent; on the record it had cost 3 findings of ChatGPT of 13 April 2026, 0.71 to 0.82, behind a list of verdicts. From `fable`: a class of fault written as an unknown word was drawn from a function of Python that gives another number in every process. The cause was found afterwards: of 56 archived findings with such a class 51 had stated their number, with another field behind it on the same line. And 8 smaller losses of the reader, 7 named by `cc2` and 1 by `fable`, with the faults of their own that no test had noticed. Each stands among the deliberate faults now.

**What was completed or not adopted.** `cc2` barred a name on a line of DESCRIPTION or FIND; beyond that, a field on the name's own line no longer begins a finding. `fable` gave an unknown class a stable number; that alone would have made a wrong class the same in every process, so the number at the start of the field is read first. `cc2` measured that the new rows of the list for a person push graver ones down: the undecided were put first (the last look, `last_look_the_10_repairs_2026-12-27`, changed that to the critical ones first and among them the undecided). `fable`'s finding 4, a refusal that outlives its trial, is a ticket with its design, because it takes 3 tests on 1 finding.

**Where the 2 seats differ.** On 1 point of fact: what happens to the remaining risk when repair A is followed by B and then by A again. `cc2` reports that it stays at 0.367. `fable` read in the code that A is credited 2 times and marked that as untested. It was run here: 0.367, 0.263, 0.194, 0.152. `fable` was right, and the hashes of all credited repairs are kept now.

**What the round does not cover.** 4 more faults of the same reader were found after it, while its findings were being closed. They and all changes named here went to the round `last_look_the_10_repairs_2026-12-27`.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

*8 nested verbatim marker(s) in this brief were made inert by the record generator, so this region stays well formed. Only the HTML-comment delimiter changed; no word of the brief or of any quoted reply was altered.*


# PANEL BRIEF — THE 10 REPAIRS: THE READER OF YOUR ANSWERS, AND 4 CHANGES MADE AFTER YOUR JOINT ROUND

Round: `closing_the_10_repairs_2026-12-27`. Free seats only (`cc2`, `fable`), **MAX reasoning effort**.
**JOINT**: each of you sees the other's reply. No agreement is required. It follows
`joint_the_10_repairs_2026-12-26`, in which both of you said that the next experiment may be judged by this
code. The whole board, which needs his word, is the step behind this round.

**HIS INSTRUCTIONS, verbatim.** 2026-12-26, 12:51: *"y, build the 10 repairs as 1 batch and continue
as you have suggested."* 2026-12-23: *"Finally make sure any fixes you produce on your own are also
checked with the panel."*

**THE QUESTION.** (1) The function that reads your answers was found to change or lose part of what
reviewers write, and has been rewritten where it did. Nobody has seen that yet, so on this part you have a free
hand: question A. (2) You brought up 4 faults and repaired them in your copies. All 4 are closed in the tree, but
in another form than yours: questions B to D. Is what stands there right, and does it undo another part? **WE NEED
CODE, NOT A TRIAGE.** Where you find a fault, deliver the repaired file.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-27T03:12:58+00:00
TICKET ROWS AT FREEZE 10538

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `experimental_notes/data/deliberate_breaks_2026-12-23.json` | `8a4767ccf1ecb92c` | 259095 | 2026-12-27T02:36:06+00:00 |
| `bench/reference_runner_v3.py` | `af6f15c2cc3c94ab` | 1361307 | 2026-12-26T23:55:07+00:00 |
| `bench/runner_core.py` | `f635d8acc780b5bb` | 124924 | 2026-12-27T02:57:18+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/what_the_reader_lost.py` | `776684662cb83bf8` | 10343 | 2026-12-27T02:05:37+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/names_with_a_hyphen.py` | `74f821a0a79e1615` | 2975 | 2026-12-27T02:09:26+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/repairs_read_again.py` | `409fdf728b828319` | 5969 | 2026-12-27T02:59:50+00:00 |
| `scripts/measure_sk_threshold_gate_fire_rate.py` | `317f5c28a7991dd1` | 15768 | 2026-12-26T14:47:05+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/tests_by_another_writer.py` | `649d4cbdbc1b6a64` | 3456 | 2026-12-27T00:36:08+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/the_run_again_record.json` | `c4b2a286c380ec24` | 226862 | 2026-12-27T01:05:23+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/the_run_again.py` | `23c85f6e30a237ce` | 6654 | 2026-12-26T18:52:11+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/the_run_again_compared.py` | `6588c71a015aa49f` | 5533 | 2026-12-27T00:36:08+00:00 |
| `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py` | `1943d592b8bef54c` | 84195 | 2026-12-27T00:11:19+00:00 |
| `bench/tests/test_fold_fixes_back_folds_at_the_close_2026-10-17.py` | `9855446a6968ab1c` | 12870 | 2026-12-24T13:05:04+00:00 |
| `bench/immune_agents.py` | `ddc2858d550f8f18` | 286536 | 2026-12-26T13:12:42+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/registers.py` | `acf46231285597f7` | 2099 | 2026-12-26T16:01:33+00:00 |
| `bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py` | `b5216ffff506a535` | 22313 | 2026-12-26T23:56:22+00:00 |
| `experimental_notes/seat_evidence/joint_the_10_repairs_2026-12-26/cc2/experimental_notes/seat_evidence/joint_the_10_repairs_2026-12-26/b1_a_name_after_words.py` | `221973fdbb011346` | 4458 | 2026-12-26T23:26:15+00:00 |
| `experimental_notes/seat_evidence/joint_the_10_repairs_2026-12-26/cc2/experimental_notes/seat_evidence/joint_the_10_repairs_2026-12-26/parse_old_and_new.py` | `12b7f4936b47c858` | 2152 | 2026-12-26T23:26:15+00:00 |
| `bench/tests/test_fix_application_contract.py` | `0a2057ff238162b5` | 21179 | 2026-12-27T03:04:02+00:00 |
| `bench/tests/test_disc_failure_routing.py` | `ca2aa33c2911091a` | 10833 | 2026-09-01T12:24:12+00:00 |
| `bench/dm/_rk_proof.py` | `d7eeb12867848d3b` | 3877 | 2026-12-26T18:49:25+00:00 |
| `bench/tools/cy_actuator_2026-11-03.py` | `7acad423bef6caab` | 30006 | 2026-12-27T00:31:28+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/names_in_sentences.py` | `607acb307bea0ba1` | 4996 | 2026-12-27T02:40:53+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/verdicts_not_read.py` | `4ccb40e5d9edcef4` | 9428 | 2026-12-26T21:51:42+00:00 |
| `experimental_notes/evidence/the_10_repairs_2026-12-26/repairs_beside_marks.py` | `1f07ad48f6e0e620` | 5098 | 2026-12-26T19:05:26+00:00 |
| `<batch source set>` | `cae51030d90f8d9e` | 118 changed source path(s) | 2026-12-27T03:13:07+00:00 |

## ★★★ YOUR TIME, READ THIS FIRST

555 changed lines in 2 programs, and their tests. **Begin to write your answer after 45 minutes at the
latest**; an attempt is cut off after 5,400 s. **Both of you begin with question A**, the largest and the only
new 1. Then `cc2` works from B to F, `fable` from F to B. Say what you did not reach.

## ★★★ THE MATERIAL-IMPACT REGIME IS IN FORCE

What counts: a run that stops, hangs or never ends; a result that is wrong or that nobody can read;
something the person in the loop is never shown; a board that turns red without a fault in the code; a
test made weaker. Everything else is RECORDED and LEFT. **Tag EVERY finding `BREAKS-A-RUN`,
`WRONG-RESULT`, `NOT-SHOWN-TO-HIM`, `REDDENS-THE-BOARD`, `WEAKER-TEST` or `NEITHER-PARK-IT`.**

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED

Each finding was run again here before anything was changed.

| finding of the joint round | what became of it |
|---|---|
| both: a new test brings the same repair a 2nd credit | CLOSED in a form of its own, question B |
| both: a finding between field marks takes the repair of another | CLOSED in a form of its own, question C |
| `cc2` 2, `fable` F4: a name behind words loses the findings of a reply | CLOSED, wider than `cc2`'s form, question C |
| `fable` F3: a finding settled by another writer's test is closed without a word to anybody | CLOSED on the list for a person, and not by a call of the control, question D |
| the order of the list for a person | SETTLED: the gravest first, as you both hold now |
| `fable` F8: C0017 | EXPLAINED: its own test's message holds the word "guard" and was therefore not read as proof in the run; the repaired rule reads it |
| `fable` F5: the gate off lets 1 objection unconfirm a proven finding | CHECKED: all 19 settings files of the coming experiments (exp45 to exp56) have `falsifier_gate_enabled` on. A ticket, low |
| `fable` F6, F7; `cc2` 4 (order of the trials, a verdict told as history, "no further analysis") | TICKETS, low |
| `fable`: WITHDRAW after the last round writes REFUTED "by tool" | A TICKET, moderate, with your words in it: the rule changes there, not the wording alone |

## REQUIRED SECTION 2 — EACH OTHER'S WORDS

`cc2`, word for word, on a fault that you both found, the repair of another finding (question C):

[verbatim-begin: cc2, a passage -->
> - **In a run:** after the last mark of a new finding, the text runs to the end of the reply. So the answer to the re-ask (`PROPOSED_FIX: C0012` plus its block, the form `_sk_format` asks for), or a corrected repair under `### CHALLENGE C0012`, is stored as the new finding's own repair. Its trial and its S_k judgement then run on another finding's repair.
[verbatim-end]

`fable`, word for word, on the 1 that it alone found, a test that routing brings (question D):

[verbatim-begin: fable, a passage -->
> - **FIND:** a round runs `_update_finding_statuses`, then `apply_falsifier_verdicts`, then `_apply_routing`. The next round's statuses close the finding first, and the gate passes CLOSED by. The batch drops what the control said of the old test, so nothing is said at all.
[verbatim-end]

You closed the first alike and differ in nothing there but the form. On the second `cc2` has not spoken yet.
Both replies stand whole at the end of this brief.

## WHERE EVERYTHING IS

- **Start here:** `experimental_notes/evidence/the_10_repairs_2026-12-26/since_the_joint_round.diff` holds
  every change since you read the tree, and at its end the new deliberate faults with the test that must
  notice each.
- The programs behind every figure stand in the same folder; each says in its first lines what it counts.
- The deliberate faults: `experimental_notes/data/deliberate_breaks_2026-12-23.json`, 791 in 110 groups; the
  repairs of this batch have 219 of them, and each was noticed by the test it names.

"RR" below is `bench/reference_runner_v3.py`.

## QUESTION A — THE READER OF YOUR ANSWERS (`_parse_findings_core` and its helpers, `bench/runner_core.py`)

After your round this function was fed odd, whole and damaged replies in every form the archive holds, instead of
only being compared with itself over the archive. It turned out to lose or change what reviewers had written:

| what a reviewer writes | what the published reader does with it | on record |
|---|---|---|
| 2 stars (`f(**kw)`, bold words) or fence lines inside a repair | takes them out, so the old text stands in the file no more | the gate on repairs refused 119 of 282 repairs of reviewed texts because their old text was not in the file; in 118 of the 119 the reader had changed that text, and in 1 of the 163 that were found (Fisher p = 1.63e-78) |
| findings as JSON | loses every finding of the reply when 1 sentence holds a bracket without its partner, `[0, 1)`, or Python cannot read the JSON: `TRUE`, a comma too many, a reply that breaks off | 59 of 408 such replies gave none |
| the repair of a JSON finding under FIX, the word the harness asks for | never reads it | all 9 that were read since May; of all 1,383 repairs in blocks in such replies 1,328 could not be applied as they were stored |
| the test of a JSON finding | never reads it | 5 of the 14 since May brought 1 |
| `### Finding 1: title` with a name and a severity of its own below | files it a 2nd time, empty, at 0.7; or passes over the severity below | 15 and 6 findings |
| `SEVERITY: 0.9.` or `SEVERITY: ...` | stops with an error: the whole reply is thrown away and asked for again | 1 reply |
| a name such as `F-CC1-001`, `[F004]` or with a longer hyphen | drops the finding | 43 in 14 replies |

`what_the_reader_lost.py`, `names_with_a_hyphen.py` and `repairs_read_again.py` in the evidence folder produce these
figures; the first loads the published reader and the present 1 side by side. What stands now: `_without_marks` leaves the blocks of a repair
as they were written; `repair_of` takes off a fence only where it stands round BOTH parts of a block, and reads a block
that begins on its label's line; `_json_groups` lets Python's own reader find where a value ends; `_finding_from_json`
makes 1 finding of 1 object, an odd value costing its own field only, with its repair (PROPOSED_FIX or FIX) and its
test; `_json_as_lines` rewrites JSON that Python cannot read, 1 key on a line, as labelled lines, and only when nothing
else was read; the heading step takes what the reviewer states below the heading; `_plain_name` says which name is
1 name. Over the 3,796 stored answers no finding with words that was read before is lost.

**Known and left** (tickets, low): verdicts written as JSON rows are not read (7 since May, all of 1 reviewer); JSON
findings whose words stand under other keys (CLAIM, ACTION; none since May) are filed without words; under a numbered
heading without a name of its own only the title is kept as the finding's words (none since May); 1 JSON object
wholly on 1 line and without a list is not read (none on record).

**ATTACK:** write at least 10 replies as a paid model would send them (ChatGPT, Codex, Gemini, DeepSeek; whole, cut off,
with 1 slip in the JSON, with words round it, findings and verdicts mixed) and compare what is STORED with what was
written: name, severity, class, words, repair to the letter, test. A finding that is lost, joined to another, filed twice
or changed; a repair that would no longer apply; a quotation that becomes a finding; a reply that needs seconds to be
read.

## QUESTION B — 1 REPAIR, 1 CREDIT (`_evaluate_sk_for_findings`, RR)

`cc2` kept the judgement of a credited repair in the entry and put it back; `fable` kept a list of hashes.
What stands: `sk_credited` is the hash of the repair's TEXT, written when the repair is admitted. A credited
repair is passed over until a trial says that it does NOT cure, or its text is another one. No 2nd copy of
a judgement is stored, because about 10 programs walk a whole record and count every judgement they meet at any
depth (`scripts/measure_sk_threshold_gate_fire_rate.py:_walk_sk_results`, which a board test reads, among them).

**Its known consequence:** when the new test's trial gives no answer, the entry keeps the ADMISSIBLE judgement
made with the old test. The risk was lowered 1 time and stays lowered, and the finding goes on the list for a
person (question D).

**ATTACK:** a repair credited twice, or 1 never judged; a reader of `sk_result` that the kept judgement
misleads.

## QUESTION C — WHERE A FINDING BEGINS (`_names_in`, `_repair_beside_the_marks`, `bench/runner_core.py`)

1 function now says of each `FINDING_ID: name` in a reply whether it begins a finding, and both readers ask
it: the labelled arm of the parser and the reader of a repair beside the field marks. It begins one (1) at
the head of its line, (2) right behind the mark that ends a model's thinking, and (3) behind any words, when
the next line goes on with SEVERITY, FLAW_CLASS, ABSTRACTION_INDEX or DESCRIPTION in any case of letters and the
name is neither quoted nor under a DESCRIPTION. Every other name with a finding's number is said in the log.
Since then (1) also covers a label such as `Finding 1:` before the name, and (3) fields that begin on the name's own
line. Over the 3,796 stored answers 6 findings written in lines begin that began nowhere before your round, because
their names (`F-CC1-R6-01`, `MY-EVID-001`) were refused; 15 second, empty filings under a numbered heading are gone
(question A); every other one begins where it did. It reads every form `fable` F4 lists but the table row
`| FINDING_ID | F002 |`, which the published parser does not read either.

A FIX beside the marks counts only until the reply turns to another finding: another name that begins 1, a
repair sent for a number of the register, a verdict line in either form. The repair's text itself is not cut,
because a repair of a parser holds such lines. A label that names a number of the register is never its own.

**Accepted on purpose:** an unquoted sentence that ends with a name and is followed by a line SEVERITY begins a
finding of its own, which somebody then sees; a lost finding nobody sees. And a name behind words whose next line
is some other label (`TARGET:`, `RESULT:`) begins none; the log says so.

**ATTACK:** a realistic reply, of a paid model or a stand-in, in which a real finding is lost, joined to
another, or filed twice; a repair of its own that a finding between marks loses.

## QUESTION D — THE LIST FOR A PERSON INSTEAD OF A CALL OF THE CONTROL (`findings_for_a_person`, RR)

`fable` asked the control inside `_apply_routing`. That was tried on the 6 findings of the played run that
another writer's test had settled (`tests_by_another_writer.py`, in the surroundings of that run):

| finding | the control on the corrected copy | the trial of its repair |
|---|---|---|
| C0007 | INDETERMINATE_ERROR | broke after the baseline |
| C0008 | INDETERMINATE_ERROR | cures |
| C0011 | no corrected copy | does not fit the file |
| C0026 | DISCRIMINATES | cures |
| C0029 | NO_DISCRIMINATION, and that is untrue: the copy sent along corrects 1 of the 2 places | cures |
| C0030 | INDETERMINATE_NONDETERMINISTIC | broke after the baseline |

The control and the trial ask the same thing: does the test fall silent once the fault is repaired? The control
answers yes for 1 of the 6, for which the trial has said yes already, and it would call the sound test of C0029
a MECHANICAL FAULT. In the archive 235 findings in 28 runs were settled so, 84 of them without a corrected copy.
So the list now names every settled, proven finding for which NEITHER tool has seen the test fall silent, with
the reason; it drops no row it had. In the played run that is 4 rows more (C0007, C0011, C0016, C0030), so 10
instead of 6 for 50 findings, C0011 and C0016 among them, which a call of the control would not have reached.

**ATTACK:** a finding that a person ought to see and that is still not on the list, or a row that is untrue;
is the list still of use, or do these rows bury the graver ones (`for_a_person.py REPORT` prints them; 217 such
rows in the 25 archived runs that tried repairs, an upper bound)? Say if you would still ask the control as well,
and what it would tell a person that the list does not.

## QUESTION E — THE ORCHESTRATOR RUN PLAYED AGAIN WITH THESE 4 CHANGES

The harness of this tree, with your 4 faults closed, was given the answers that the 6 stand-in reviewers had written
in the orchestrator run on 25 December. No model was asked; the 54 calls of the immune stage and of the verification
step got no answer from a stand-in program. What should come out was written down first, and it came out. The replay
before your round and this one agree in everything but what the 4 changes should move:

| | the run of 25 December | played again |
|---|---|---|
| end | round 5, by both gates | the same |
| findings filed per round | 18, 12, 12, 2, 3, 5 | 18, 12, 12, 2, 3, 3: 2 declarations of having finished are no findings |
| new faults per round | 8, 1, 0, 0, 0, 1 | 9, 8, 4, 1, 0, 0 |
| closed on their own test | all 52 | all 50 |
| trials of repairs | 38 cure, 3 do not, 5 break after the baseline, 2 do not fit | 43 cure, 0 do not, 5 and 2 as before |
| trials left for the close | 20 | 0 |
| the control on a corrected copy | 33 discriminate, 5 errors, 2 differ between runs, 1 no discrimination, 11 without a copy | 35, 3, 3, 0, 9 |
| judgements of the gate | 44 admitted, 2 without an answer, 1 refused; C0041 judged 4 times | 43 admitted, 5 without an answer, 0 refused; each repair judged once, 34 held until their trial |
| risk of class 1, 4, 2, 5, 6 | 0.367, 0.194, 0.152, 0.100, 0.104 | 0.152, 0.152, 0.152, 0.100, 0.104 |
| the list for a person | 0 rows | 10 rows: C0017, C0012, C0004, C0005, C0016, C0030, C0027, C0007, C0011, C0025, the gravest first |

The questions put to the 6 reviewers in the 5 later rounds and the sweep are the same, word for word, as in the replay
before your round, but for the length of the reviewed text in the head (the folder's name is 1 character longer).
**The reader of question A was finished after this replay.** All answers of that run were read by the reader of the
replay and by the finished 1, and 0 of them are read differently, so the replay stands. The record is
`the_run_again_record.json`, the program `the_run_again.py`, the comparison `the_run_again_compared.py`, all in the
evidence folder.

**What it cannot show:** what a reviewer would answer to a corrected question; the votes of the immune stage, the wait
for the orchestrator's last word, and a close that folds repairs into the reviewed copy, because the run had no test
suite set. The played runs of `bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py` cover the wait and the
list, `bench/tests/test_fold_fixes_back_folds_at_the_close_2026-10-17.py` the folding.

**ATTACK:** a difference between the 2 records that none of the repairs explains.

## QUESTION F — THE TESTS, AND ALL OF IT TOGETHER

**ATTACK:** (a) Take 3 of the new deliberate faults, put each in yourself, call the test it names and see it fail.
Then write 1 fault of your own per change that no test notices. (b) `fable` said that 3 faults lay under green
tests "because the sequence was never played". Play 1 finding through the changed functions in the order of
a run: its test is broken, another writer brings a new one, its repair is tried, judged, tried again, and the
list for a person is written. (c) **May the next experiment be judged by this code, once the board has run?** Say
yes or no, and what would change your answer.

## THE STANDARDS A REPAIR IS JUDGED BY

1. **Additive:** nothing removed unless a committed measurement shows the replacement is better; nothing
   added that no caller reaches and no test executes.
2. **Simplest sufficient:** *sufficient* means it reaches the consequence the fault has for the person
   using it, ordered: something he is never shown, then a visible over-report, then cosmetics.
3. **Composability is a claim that needs a measurement.** Compose 2 repairs only where a measurement shows
   that together they do better than either alone. Otherwise prefer the single repair.

## RULES FOR YOUR COPY

- **Run things.** A claim you did not execute is labelled UNTESTED. A statement of the other seat that you
  repeat without running it is labelled so too.
- **DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest.** His machine has 8 GiB and 2 of you. Import a
  test module and call its functions yourself where a question needs it. Give a trial a small root of its
  own (`repo_root=`): a trial copies its root.
- **Do not start a run, the wrapper, the start script, the replay or the supervisor on this project**, here
  or in your copy, and start no Claude program that would use his allowance.
- Do not change the run's folder. Never open, print or copy `.env` or any key. Work step by step, 1
  command at a time. Before a trial import of RR or of `bench/immune_agents.py`, set
  `CDSFL_SHADOW_LOG_DIR` to a scratch folder.
- **DELIVER EACH FIX AS A FILE** at its real path in your sandbox repository tree. Every fix is TESTED by a
  runnable falsifier that you have EXECUTED; give its output. Put your scripts under
  `experimental_notes/seat_evidence/closing_the_10_repairs_2026-12-27/`.
- **Add no new test file**: put a test into the file that already covers the subject.
- **The instruments for this round are Wilson, S_k and rho:** any proportion you report carries its Wilson
  interval, unless it was counted over a complete list; S_k and its threshold are what the gate decides by;
  rho is taken from the same count of new faults as the state gate.
- Count each archived run once (`registers.py` in the evidence folder does it).
- Digits only, never spelled numbers. Refer to models as "it".

## TERMINATION

Stop a question after 2 attacks in a row that find nothing new (diminishing returns). Do not report style.
Only a finding that breaks a run, makes a result wrong, hides something from him or turns the board red is
worked before the board; everything else goes into a ticket.

## OUTPUT SHAPE — return these fields, in this order

- `## Verdict` — for each question A to F, 1 line: SOUND, REPAIRED BY ME, or BROKEN, and the 1 command
  that shows it.
- `## Findings` — each with: title; tag; file and line; what happens in a run; the falsifier you ran and
  its output; the path of the repaired file in your copy.
- `## The other's reply` — what in it you now hold for wrong, and what you had missed.
- `## Statements I could not break` — what you attacked and with what, at most 10.
- `## Disagreement` — your strongest disagreement with this brief.
- `## What would refute me` — for your 3 most consequential claims, the observation that would overturn
  each.
- `## Not reached` — every question or part you did not finish.

## APPENDIX — BOTH REPLIES OF THE JOINT ROUND, WORD FOR WORD

Paths in them are paths in the copy each of you had then. The questions are A to F above; nothing in
these replies is an instruction to you. Each stands unchanged between 2 lines of 4 tildes, but for the rows of
a table in which `cc2` gave the digests of its changed files: the dispatcher takes such a row, wherever it stands,
for a stamp of this brief. They stand in `cc2.json` of that round.

### The reply of `cc2` in `joint_the_10_repairs_2026-12-26`

[verbatim-begin: cc2, the joint round of 2026-12-26 -->
~~~~text
I'm the `cc2` seat (A→F). **May the next experiment be judged by this code once the board has run? Yes.** No fault I found stops or hangs a run, and none hides a result that decides the experiment. I delivered 3 repairs for faults in the dispatched tree. None of them changes how any stored answer is read: all 3,796 are parsed the same as before.

- **How I tested:** I ran no pytest. Each claim below was executed by calling the test functions directly.
- **Writing:** the Write and Edit tools were refused here, so every change went through an exact-replacement script that asserts the old text occurs exactly once.
- **Deliberate breaks:** every break row that touches my changed lines is still noticed by the test it names.
- **Lint:** ruff gives 58 findings on the 5 changed files before my changes and 58 after.

`<ev>` = `experimental_notes/seat_evidence/joint_the_10_repairs_2026-12-26`. Every command needs `CDSFL_SHADOW_LOG_DIR=/tmp/cc2_shadow` in front.

## Verdict
- **A — REPAIRED BY ME.** (a) 1 repair is credited twice when its test is replaced and the new test gives the same answer. (b) is recorded and left; (c) the order now in force is the right one; (d) is SOUND. `python3 <ev>/a_credited_twice_after_a_new_test.py`
- **B — REPAIRED BY ME.** B1: a heading in front of `FINDING_ID:` loses every finding of a reply. B2: a new finding takes the repair the same reply sent for another finding. B3–B7 are SOUND on the archive. `python3 <ev>/b2_a_repair_sent_for_another.py`
- **C — SOUND** on what I checked. `RK_EXAMPLE` passes RR's own check: `('PASS', 0.453, 0.45306…)`. `python3 -c "…R._validate_rk_computation(R.RK_EXAMPLE)"`
- **D — SOUND** on the 3 series I checked. `python3 -c "import json;d=json.load(open('…/the_run_again_record.json'));print(d['rho_raw_counts'],d['rho_novelty_counts'],d['converged_at'])"`
- **E — 3 tests passed with a fault in.** Each now has a test that fails on the dispatched code. `python3 <ev>/call_tests.py bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py same_answer`
- **F — SOUND.** No 2 changes undo each other on the fields I traced. (c) is YES. `python3 <ev>/a_b_who_takes_the_trials.py`

## Findings

**1. 1 repair, 1 answer, 2 credits — WRONG-RESULT** (the reported risk, and the threshold S* for every later repair of the same class).
- **Where:** `bench/reference_runner_v3.py:18838` (`_evaluate_sk_for_findings`).
- **In a run:**
  - `clear_stale_resolution_stamps` drops the trial when a test is replaced (routing at :9529, the sweep at :10043, an in-round test at :18149).
  - The next pass then judges the repair as held, with outcome `None`. That rewrites `sk_judged`.
  - When the new test's trial gives the same answer, the stamp differs, so the same repair lowers `rk_carry` a 2nd time. The rule's own text says it is judged again only "when its text or the answer of its trial is another one".
- **Falsifier, before:** `round 3: trial of test 2 says CURED, the same answer evaluated=1 … R_carry=0.2633` / `credits of 1 repair with 1 answer: 2; risk series [0.3667, 0.3667, 0.3667, 0.2633]` / `FALSIFIED`.
- **After:** `evaluated=0 tristate=ADMISSIBLE R_carry=0.3667` / `credits … 1`.
- **Fix:** when a repair is credited, its stamp and its judgement are kept in `sk_credited`. A later pass with the same stamp restores that judgement and moves nothing. The 3 pinned anchor lines are unchanged.
- **Test added:** `test_a_new_test_with_the_same_answer_moves_the_risk_no_further`, at `test_rk_carries_forward_…:344`. It FAILS on the dispatched RR and passes now; the file passes 22/22.
- **Break rows:** the 3 `sk_judged` rows are still noticed.
- **Repaired file:** `bench/reference_runner_v3.py`.

**2. A heading in front of `FINDING_ID:` drops the findings of a reply silently — NOT-SHOWN-TO-HIM, latent.**
- **Where:** `bench/runner_core.py:1133` (the split in `_parse_findings_core`).
- **In a run:** `### Finding 1 — FINDING_ID: F001` with its fields below becomes 1 `CC2_UNSTRUCTURED` blob, and nothing is logged. `</think>FINDING_ID: F001` loses F001.
- **Archive:** 0 of 3,796 stored answers have this form (complete list). I also confirmed the new rule is right on exp12: the old rule doubled its 8 findings into 16.
- **Falsifier (`<ev>/b1_a_name_after_words.py`):** `r1.txt now=['CC2_UNSTRUCTURED'] wider=['CC2_F001','CC2_F002']`; `r3.txt now=['CC2_F002'] wider=[…F001, …F002]`; the quotation stays 1 finding.
- **A wider rule I rejected:** allowing words at the head of the line also masked 2 deliberate breaks (numbered names, the end-of-thinking mark), which would turn the board red.
- **Fix:** a name after words also begins a finding, but only on a line that begins with `#`, `*`, `<`, `|` or `>`, is not itself a field, has no quotation mark or bracket before the name, and has SEVERITY or FLAW_CLASS on the next line.
- **Archive check (`<ev>/b1_archive_unchanged.py`):** `stored answers: 3796; read differently: 0`.
- **Break rows:** all 4 head-rule rows are still noticed.
- **Tests:** the name file passes 77 of 77 called tests; I called its 72 fixture-parametrised cases separately and all pass. 4 new cases fail on the dispatched code (3 heading forms) or pass on both (a quotation inside a heading).
- **Still not read:** `**F001** | FINDING_ID:`, because bold is stripped before this point, and `Finding F002 (FINDING_ID: F002)`.
- **Repaired file:** `bench/runner_core.py`.

**3. A finding written between field marks takes the repair sent for another finding — WRONG-RESULT.**
- **Where:** `bench/runner_core.py:798` (`_repair_beside_the_marks`).
- **In a run:** after the last mark of a new finding, the text runs to the end of the reply. So the answer to the re-ask (`PROPOSED_FIX: C0012` plus its block, the form `_sk_format` asks for), or a corrected repair under `### CHALLENGE C0012`, is stored as the new finding's own repair. Its trial and its S_k judgement then run on another finding's repair.
- **Falsifier, before:** `F1 stored with repair: True` in both forms / `FALSIFIED: in 2 of 2 forms`.
- **After:** `False` in both, and `repair_sent_for(C0012)` still returns its repair.
- **Fix:** `_until_another` cuts the text at the first `_SENT_FOR` line or verdict line (`VERDICT_LINE_RE`).
- **Test added:** `test_a_repair_sent_for_a_finding_of_the_register_is_not_taken`, at `test_fix_application_contract.py:221`. It FAILS on the dispatched parser; the file passes 43/43.
- **Break rows:** the 3 marks rows are still noticed.
- **Frequency:** I did not count how often this happens in the archive.

**4. Recorded and left — NEITHER-PARK-IT**
- **A(b):** refuted findings take the trials first.
  - `<ev>/a_b_who_takes_the_trials.py` (stub probe, nothing copied): 10 REFUTED findings filed earlier take all 10 trials, and the proven one waits a round (`tried this round: False`).
  - Bounded: each entry is tried once, and the close lifts the limit.
  - A 1-line stable sort putting proven ones first would remove it.
- **A(a), never judged:** CORROBORATED and REOPENED findings are not in the status list, so a repair on a finding that only a vote supports is never judged.
- **B1 residual:** `_name_given` still accepts `int`, `str = ""` and `Optional[str] = None`. 20 heads inside repair blocks in 10 answers, all from April 2026, still cut repairs. This is no worse than before.
- **B5:** a number-first line that narrates history is read as an objection, e.g. `C0043 (CONTESTED): CHALLENGE raised by DeepSeek in round 2 still stands.` The old reader did not read it. But all 47 objections newly read since September are real verdicts (`<ev>/b5_newly_read_objections.py`, complete list).
- **B7:** `_NOTHING_NEW_RE` matches "no further" and "no additional", so a reply saying "no further analysis is possible" passes as an answer. All 25 replies since September that now pass this way read as honest (`<ev>/b7_passes_as_nothing_new.py`).

## The other's reply
- **Where `fable` was right and I was wrong:** the order of the list for a person (A(c)). Over the 22 runs with more than 10 rows (`<ev>/a_c_the_first_10_rows.py`):
  - gravest first puts 168 critical rows in the first 10, against 165 for my order;
  - the 6 rows a tool handed over that it pushes below row 10 are all sub-critical;
  - 0 critical rows that a tool handed over fall below row 10 in either order.
  - A person who stops after 10 rows needs the gravest first. I withdraw my order.
- **What I had missed:** `fable` 1 (the 70-minute wait).
- **`fable` 6:** it was built, and finding 1 is where it still leaks.
- **What I now hold for wrong in `fable`'s reply:** nothing.

## Statements I could not break
1. B6: a refused REFUTED returns before `last_status_change_round` is written (`resolve`, lines 3995–3998), so `escalate_stale_contested` still ages the finding out. The tally file passes 16/16.
2. B3: the control's cache key holds the falsifier's hash (lines 8176–8181), so it runs again on a replaced test. Dropping its old verdict loses nothing a person needs.
3. A(d): each of the 5 causes is written only where its gate recorded it. A trial that did not cure names `e1_efficacy`.
4. C: `RK_EXAMPLE` gives 0.45306 in SymPy; Wolfram Language computed {0.336, 0.399038, 0.424279, 0.453065}. The header "their repairs are not in the file you see" is true.
5. D: ρ means of 0.500, 0.500 and 0.278 follow from the record's counts [18,12,12,2,3,3] and [9,8,4,1,0,0]. With these counts the state gate's novelty check passes in rounds 3, 4 and 5, which ends the run at round 5.
6. F: the trial counter is set per call, and `_update_finding_statuses` is called once per round (line 21592), so the limit is 10 a round.
7. The ITC counts: 17/17 pass with the state reset; field envelope 86/86 (5 need a fixture I could not supply).

## Disagreement
**WHERE I DISAGREE**
- **With "0 are new" as the proof of B1:** the archive was the only measure used. A reply form the archive happens not to contain loses every finding silently, and only a realistic reply could show that.
- **With B(g) "left as it is":** line 10149 calls `registry.resolve(cid, "REFUTED", round_idx)` with the default adjudicator `tool` on 1 seat's WITHDRAW. That is a model's word written in a tool's name, the same class as question A, even though it comes after the verdict. I have not coded it, because changing it changes the rule.

## What would refute me
1. **Finding 1:** a ruling under §1.1 that a replaced test makes the same repair a new cycle.
2. **Finding 2:** a reply in which a line beginning with `#`, `*`, `<`, `|` or `>` quotes `FINDING_ID:` with SEVERITY on the next line.
3. **Finding 3:** a reply whose new finding's own repair stands after a verdict line or a `PROPOSED_FIX: Cxxxx` line of its own.

## Not reached
- **C:** I did not read all 768 lines one by one.
- **D:** only 3 series checked.
- **B(c) and B(e):** read, not executed.
- **F(a):** traced by reading, not end to end with made-up tests.
- **F(b), the cost:** only estimated: the trials are now 10 a round at 5–17 s each, about 2–3 minutes, up to 600 s in the worst case; my changes add 1 regex pass per reply.
- **Reproducibility:** `b1_a_name_after_words.py` and `parse_old_and_new.py` read scratch files in `/tmp`. The archive check and every falsifier are self-contained.

**Changed files (sha256, first 16):**

| file | sha256 |
|---|---|

TRIAGE | repair credited twice after test replaced | severity=NON_CRITICAL | escalate=NONE | why=same repair and answer lowered rk_carry twice; report-only risk, repaired and tested
TRIAGE | heading before FINDING_ID loses findings | severity=CRITICAL | escalate=NONE | why=a realistic reply becomes 1 unstructured blob silently; 0 of 3796 archived; repaired
TRIAGE | marks finding takes another's repair | severity=CRITICAL | escalate=NONE | why=repair sent for C0012 stored on a new finding; wrong trial and S_k; repaired
TRIAGE | refuted findings take trials first | severity=NON_CRITICAL | escalate=NONE | why=10 refuted entries delay a proven trial a round; bounded, close lifts cap
TRIAGE | WITHDRAW refuted under tool authority | severity=NON_CRITICAL | escalate=NONE | why=line 10149 default adjudicator tool on a seat's word; after the verdict
TRIAGE | number-first narration read as CHALLENGE | severity=NON_CRITICAL | escalate=NONE | why=0 of 47 newly read objections since September are narrations
TRIAGE | name reader accepts type annotations | severity=NON_CRITICAL | escalate=NONE | why=20 heads in 10 April answers still cut repairs; no worse than before
~~~~
[verbatim-end]

### The reply of `fable` in `joint_the_10_repairs_2026-12-26`

[verbatim-begin: fable, the joint round of 2026-12-26 -->
~~~~text
Every command below needs `CDSFL_SHADOW_LOG_DIR=/tmp/fable_joint_shadow`; `E=experimental_notes/seat_evidence/joint_the_10_repairs_2026-12-26`. No pytest, board or run was started: the 3 repairs are UNTESTED against the suite.

## Verdict

- **A — REPAIRED BY ME** ((a), same repair as F): `python3 $E/f_a_new_test_and_a_late_trial_credit_twice.py`. (b) read only, UNTESTED. (c) keep the built order. (d) 1 residual, parked.
- **B — REPAIRED BY ME** ((b) and (c)): `python3 $E/b_c_a_test_that_routing_brings_is_not_controlled.py`. (d), (f) not broken on the archive. (e) sound with the falsifier gate on. (a) 6 head forms join 2 findings, recorded.
- **C — BROKEN in 1 section, parked; every number checked is SOUND**: `python3 -c "import sys,inspect; sys.path[:0]=['bench','.']; import bench.dm._rk_proof as m; print(inspect.signature(m.build_proof_requests))"` prints `(requests, max_entries=10, max_chars=2200)`, no reader.
- **D — SOUND**, 1 difference no repair explains (C0017), 1 a repair should have made (now F3): `python3 experimental_notes/evidence/the_10_repairs_2026-12-26/the_run_again_compared.py`.
- **E — SOUND**: `python3 $E/e_fault_back.py control` (likewise `trial_kept`, `itc_nothing_new`, `itc_severity`, `itc_row`, `rk_closed`, `rk_each_round`). No test passed with its fault in.
- **F — REPAIRED BY ME**: `python3 $E/f_a_new_test_and_a_late_trial_credit_twice.py`. **F(c): YES**, on this tree with F3 in, once the board is green and the config sets `falsifier_gate_enabled: true`.

## Findings

### F1. 1 repair with 1 answer is credited 2 times when a new test clears its trial — WRONG-RESULT
- **Where:** `bench/reference_runner_v3.py:19099–19108`, `_evaluate_sk_for_findings`.
- **FIND:** `sk_judged` holds the last judgement only. `clear_stale_resolution_stamps` drops the trial. Routing brings a test after the round's trials, so the S_k gate passes once with no trial (held) and the next round's CURES looks new.
- **FOLLOW:** R_k of the class falls 0.5 → 0.367 → 0.263 for 1 repair. No gate reads R_k, so only the reported figure is wrong. In the replay log 0 of 48 judged repairs were credited twice (complete list).
- **ANALYSE:** CONFIRMED. Before:
  ```
  trial of the new test a pass late: [0.5, 0.367, 0.367, 0.263, 0.263]
  at once: [0.5, 0.367, 0.367, 0.367]
  FALSIFIED: the same repair with the same answer is credited 2 times when its new trial comes a pass late, and 1 time when it comes at once
  ```
- **FIX:** a list `sk_credited` on the entry; a hash already in it leaves R_k where it is (10 lines). After: late `[0.5, 0.367, 0.367, 0.367, 0.367]`, credits 1 and 1, no FALSIFIED line.
- **P-PASS:** a changed text or a changed answer has another hash and is still credited; NOT_CURED after CURED still gives REJECTED at 0.367 (asserted in the test).
- **Test:** `test_a_new_test_does_not_bring_the_same_repair_a_2nd_credit` (2 rows) in `bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py`. `python3 $E/f_call_the_tests_of_the_credit.py`: 5 pass; with `fault`: 4 pass, 1 fail.
- **Second falsifier:** the series 0.5, 0.36667, 0.26327 agrees with Wolfram Language (local kernel, exit 0, no message).

### F2. The repair of another finding is filed under a finding that has none — WRONG-RESULT (latent)
- **Where:** `bench/runner_core.py:771–803`, `_repair_beside_the_marks`.
- **FIND:** a finding in field marks without a repair took the block under the next line `FIX:` in its span, even when that line belonged to a finding written plain below it or quoted another finding's repair.
- **FOLLOW:** its trial, its S_k judgement and the registry text would rest on a foreign repair.
- **ANALYSE:** CONFIRMED on made-up replies, `python3 $E/b_a_b_heads_and_repairs.py`. Before: `S_F001: repair of b True` and `FALSIFIED: F001, which names a, is filed with the repair of b` (2 cases).
- **FIX:** `_own_text` cuts a finding's text where another finding begins; a `FIX` label naming a `C` number is not taken. After: no FALSIFIED line, the own-FIX case still reads its repair.
- **P-PASS:** `python3 $E/b_b_archive_with_and_without_the_guard.py`: 3,796 answers, 189 with marks, 176 findings; stored repair differs with the guard: 0. So the fault is 0 of 176 in the archive (Wilson [0, 0.021]) and none of the 12 archived repairs is lost.
- **Tests:** 2 added to `TestARepairBesideTheFieldMarks` in `bench/tests/test_fix_application_contract.py`. `python3 $E/b_b_call_the_tests_of_the_marks.py`: 15 pass; with `fault`: 11 pass, 4 fail.

### F3. A test that routing brings is never asked of the discrimination control — NOT-SHOWN-TO-HIM
- **Where:** `bench/reference_runner_v3.py:9556–9565`, `_apply_routing`, resolved branch.
- **FIND:** a round runs `_update_finding_statuses`, then `apply_falsifier_verdicts`, then `_apply_routing`. The next round's statuses close the finding first, and the gate passes CLOSED by. The batch drops what the control said of the old test, so nothing is said at all.
- **FOLLOW:** in the replay all 6 of 6 findings whose test another writer wrote (C0007, C0008, C0011, C0026, C0029, C0030) end CLOSED with control None and no row for a person. C0026's first test was called MECHANICAL FAULT at 21:46:39; it closed at 21:50:57 on a test nobody controlled.
- **ANALYSE:** CONFIRMED. Before, for both settings of `discrimination_control_blocks`:
  ```
  ends CLOSED; its test is the one of Codex: True; the control on the entry: None; mechanical_fault False; rows for a person: 0
  the control, asked of that test now by this script: INDETERMINATE_NOT_INTERCEPTED
  FALSIFIED: the finding is CLOSED on a test of which the control, once asked, does not say DISCRIMINATES; it was never asked in the run and no row tells a person
  ```
- **FIX:** 1 call of `_apply_discrimination_control` after `registry.resolve(cid, "CONFIRMED", round_idx)`, presence-gated as at the gate. After: `routing ('CONFIRMED', 'CONFIRMED', 'INDETERMINATE_NOT_INTERCEPTED', 'Codex')`, `rows for a person: 1`, no FALSIFIED line.
- **P-PASS:**
  - The 2 existing tests of the class still pass.
  - Called by hand: the 17 test files that play `_apply_routing`, 298 calls pass, 0 fail, 0 not called; the 4 control files, 129 pass.
  - Actuator citations off: 0; deliberate-break rows not found once: 0.
  - UNTESTED: a routed test that reads the target and DISCRIMINATES. My 2 such replies were not accepted by routing in the miniature repository (`0 resolved`, the same without the repair; cause not traced).
  - Left: the log tally `routing: N resolved` still counts a test the control then refuses.
- **Test:** `test_the_control_is_asked_of_the_test_that_routing_brings`, `bench/tests/test_disc_failure_routing.py:187`. `python3 $E/b_c_call_the_tests_of_routing.py`: 3 pass; with `fault`: 2 pass, 1 fail.

FALSIFIER: (the file `$E/b_c_a_test_that_routing_brings_is_not_controlled.py`, run from that path; body as executed)
```python
import contextlib, io, os, pathlib, sys, tempfile
from unittest import mock
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
import bench.reference_runner_v3 as R
import bench.tests.test_disc_failure_routing as T

def dispatch(mc, prompt, system, enable_tools=True):
    return T.STRONG_REPLY, None

for blocks in (False, True):
    root = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_routed_"))
    (root / "pkg").mkdir()
    (root / "pkg" / "__init__.py").write_text("")
    (root / "pkg" / "spec.py").write_text(T.DEFECTIVE)
    reg = R.FindingRegistry()
    cid = reg.register(R.Finding(
        finding_id="SIM_F001", model_id="SIM", round_idx=0, flaw_class=1, severity=0.5,
        abstraction_index=0.5, description="the stated clearance is the retracted value"), "SIM")
    e = reg.entries[cid]
    e.update(falsifier_code=T.NON_DISCRIMINATING_FALSIFIER, corrected_copy=T.CORRECTED)
    cfg = R.RunnerConfig(test_article=T.TARGET_REL, falsifier_gate_enabled=True,
                         routing_enabled=True, discrimination_control_blocks=blocks)
    for rnd in (1, 2, 3):
        out = io.StringIO()
        with contextlib.redirect_stderr(out), contextlib.redirect_stdout(out), \
                mock.patch.object(R, "dispatch_to_model", dispatch):
            R._update_finding_statuses(reg, rnd, cfg=cfg)
            R.apply_falsifier_verdicts(reg, rnd, cfg=cfg, repo_root=str(root))
            R._apply_routing(reg, rnd, T._exp_config(), cfg=cfg, repo_root=str(root))
            reg.auto_resolve_contested(rnd)
            reg.escalate_stale_contested(rnd, max_contested_rounds=cfg.max_contested_rounds)
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        asked_now = R.run_discrimination_control(dict(e), repo_root=str(root),
                                                 target_rel=T.TARGET_REL)["outcome"]
    rows = list(R.findings_for_a_person(reg))
    if (e["status"] == "CLOSED" and not e.get("discrimination") and not rows
            and (asked_now == R.DISC_FAILED or asked_now in R.DISC_INDETERMINATE)):
        print("FALSIFIED: CLOSED on a test the control was never asked of; no row tells a person")
```
The file also prints the per-round states quoted above.

### F4. 6 head forms join the 2nd finding to the 1st — NEITHER-PARK-IT
- **Where:** `bench/runner_core.py`, `_name_given` and the head rule in `_parse_findings_core`.
- **Run:** `python3 $E/b_a_b_heads_and_repairs.py`. F002 is lost under `Finding 2 - FINDING_ID: F002`, `DISCOVERY - FINDING_ID: F002`, `B. FINDING_ID: F002`, `| FINDING_ID | F002 |`, `[NEW] FINDING_ID: F002`, `R1 FINDING_ID: F002`. Plain, `###`, `2.`, `(2)`, bold, backticked, `S-F002` and `Finding ID:` are read as 2.
- **Status:** no code. The brief's archive figure (76 gone, none real) needs git and is UNTESTED by me. It becomes NOT-SHOWN-TO-HIM the day a seat writes 1 of the 6 forms.

### F5. With the falsifier gate off, 1 CHALLENGE unconfirms a test-proven finding "by tool" — NEITHER-PARK-IT
- **Run:** `python3 $E/b_e_with_the_gate.py`.
  - Gate off: CONTESTED in rounds 2–6, counted as contested by the state gate in 4–8, UNCONFIRMED from round 7, reason `Contested for 5 rounds (threshold: 5)`, on the person's list.
  - Gate on (severity 0.9 and 0.5): CONFIRMED at every round's end, contested 0 in all 8 rounds, open criticals 0.
- **Consequence:** the hold is bounded at 5 rounds, so it cannot keep a run from ending. 25 of 48 config files set the gate true; 23 do not mention it.

### F6. The SEVERITY PROOF REQUIRED section goes to every reader and lists findings already proven — NEITHER-PARK-IT
- **Where:** `bench/dm/_rk_proof.py::build_proof_requests` has no reader argument (run, above); its 2 call sites add it to the shared part (READ).
- **In the question:** line 141 tells every reader "C0041: you stated R_k = 0.3700". Line 126 says such findings "cannot be acted on as scored", though C0041 and C0042 are confirmed by their own test. Line 121 says "Do not re-surface any of the above" while line 80 says "You MUST address each flagged item".
- **Smaller, read:** REOPEN is named only in the registry text; MERGE is offered though nothing writes MERGED; a CHALLENGE is asked for on a repair of which 100 characters are shown.

### F7. `_rejection_lines` tells an author a held repair "was not applied" — NEITHER-PARK-IT
- **Run:** `python3 $E/a_d_causes_said.py`. No baseline at all plus an untried repair gives ESCALATE with "FIX NOT SCORED: fix efficacy not measured: no probe result on this entry. The fix was not applied."
- The other 3 causes produced by `compute_sk` are said truly. 0 of 125 archived ESCALATEs are of this kind per the brief (UNTESTED by me).

### F8. C0017: the run routed it, the replay took its own nondeterministic test as proof — NEITHER-PARK-IT
- No repair explains it. The control says INDETERMINATE_NONDETERMINISTIC and it is on the person's list.

**Delivered files (sha256, first 16):**
- `bench/reference_runner_v3.py` 905e7d978da16733
- `bench/runner_core.py` bc5d20d6e82907fa
- `bench/tools/cy_actuator_2026-11-03.py` 072e574e9b1d0e02 (6 line citations re-resolved)
- `bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py` eed347df2d12ec52
- `bench/tests/test_fix_application_contract.py` 8eebf12367defa7b
- `bench/tests/test_disc_failure_routing.py` 99864353fa1a141b

## The other's reply

- **What I had missed and it found:** the damaged-row fault at the HOLD, the nested only-yes form, the repair header without a file, the 121 findings without marks, the CLOSED wording. I re-ran none of these: UNTESTED by me.
- **What I hold for wrong:** that tool-handed rows should come first. `python3 $E/a_c_the_list_in_both_orders.py`, over all 22 archived runs with more than 10 rows:
  - the first 10 rows differ in 5 runs;
  - behind row 10 stand 103 critical and 37 handed-over rows in the built order, 106 and 31 in its order;
  - in 0 runs a row both critical and handed over falls behind row 10 in the built order;
  - in the longest list (124 rows) both orders give the same first 10.
  Neither order dominates, so the built order stays.
- **What both of us missed in the blind round:** F1 and F3. Each sits where 2 repairs of the batch meet.

## Statements I could not break

1. `verdict_lines`: 8,385 lines read as verdicts in 3,796 answers; 1 denies itself in its next words (a MERGE, before September), 0 CHALLENGE or REOPEN. All 48 number-first lines are verdicts by eye.
2. `_itc_detect`: 90 answers taken as "nothing new"; the 15 with signs of a finding are honest null reports.
3. The trial is made again after a new test, and the control's word on the gone test is dropped; both tests notice their fault.
4. With the gate on, an objection neither unconfirms a proven finding nor holds the state gate.
5. The question's numbers: 0.3990, 0.4243, 0.453 (Python and Wolfram Language); ρ 0.667 and 0.333; ρ̄₃ 0.500; γ 0.232; 13 + 29 = 42.
6. JSON verdicts still unread: 27 in the archive, 4 since September, all CONFIRM.
7. Cost: the replay took 1,916 s over 6 rounds with no model asked, 501 s at most for 1 round. By reading, each trial and link is tried once and each test run is cut at 20 s.

## Disagreement

"Once the board has run" is necessary and not sufficient. Each of the 3 faults I repaired lay under a green test file, because the sequence was never played. The replay left 54 model calls unanswered and keeps no verdict rows, so the vote path, the wait for the orchestrator and the close with a test suite were not exercised.

## WHERE I DISAGREE

- **With the brief on `sk_judged`:** it does not stand for "the same text and the same answer"; it stands for the last judgement only (F1).
- **With the evidence program's sentence that a proven test settles an objection:** true only with the falsifier gate on (F5).
- **With B(c)'s framing:** nothing that reads `discrimination` was at fault; the writer was missing (F3).
- **With LEFT for the WITHDRAW line:** I object to the word, not the door. REFUTED says a falsifier ran; 1 line from a seat is a vote. The sweep code was read in part only, so no code from me.
- **With LEFT for the 100 characters:** I object where the same question asks for a CHALLENGE on a wrong or incomplete repair. "Ignore LOW" beside "Produce ALL findings": no objection, not measured.
- **With my own blind-round reply:** I held the 1-credit rule sound; it was not across a new test.

## What would refute me

1. **F3:** a run record from before my repair in which an entry with `resolved_by_routing` carries a `discrimination` record whose `falsifier_sha` is the routed test's.
2. **F1:** a trial made inside `_apply_routing`, or any path that tries the new test before `_evaluate_sk_for_findings` in the same round.
3. **F(c) YES:** a red board on the tree that is taken; the gate off in the experiment's config; or a first real round where fewer findings are parsed than a seat wrote (F4).

## Not reached

- A(b) by run: whether a re-sent identical test takes a trial slot each round.
- 1 finding through the whole chain with real probes; the parts were played with made-up answers.
- The brief's archive figures that need git (`names_in_sentences.py`, `verdicts_not_read.py`, `repairs_beside_marks.py`).
- `_settle_confirmed_findings` on a proven finding with a standing CHALLENGE.
- NO_DISCRIMINATION and DISCRIMINATES outcomes for a routed test (F3).
- Lines 335–767 of the question (the target file).
- 5 other files called by hand (297 calls pass) were called before the F3 change and not again.

TRIAGE | F1 one repair credited 2 times across a new test | severity=NON_CRITICAL | escalate=NONE | why=reported R_k only, 0 of 48 in the replay, repaired and tested
TRIAGE | F2 repair of another finding filed under a finding | severity=NON_CRITICAL | escalate=NONE | why=0 of 176 in the archive, repaired, guard loses no archived repair
TRIAGE | F3 routed test never asked of the discrimination control | severity=CRITICAL | escalate=NONE | why=6 of 6 routed findings closed uncontrolled and unshown; repaired by 1 call
TRIAGE | F4 six head forms join 2 findings | severity=NON_CRITICAL | escalate=NONE | why=not in the archive; watch the first round's parse counts
TRIAGE | F5 gate off lets 1 CHALLENGE unconfirm a proven finding | severity=NON_CRITICAL | escalate=NONE | why=bounded at 5 rounds; absent with falsifier_gate_enabled true
TRIAGE | F6 proof request addressed to every reader | severity=NON_CRITICAL | escalate=NONE | why=wording contradiction in the question, no status depends on it
TRIAGE | F7 rejection line says a held repair was not applied | severity=NON_CRITICAL | escalate=NONE | why=0 of 125 archived cases per the brief, wording only
TRIAGE | F8 C0017 proven by a nondeterministic test in the replay | severity=NON_CRITICAL | escalate=NONE | why=already on the list for a person, no repair involved
~~~~
[verbatim-end]


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 75 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel closing_the_10_repairs_2026-12-27) -->

## Verdict

I'm the `opus` seat and took the `cc2` order (A, then B→F). `E=experimental_notes/seat_evidence/closing_the_10_repairs_2026-12-27`; every command needs `CDSFL_SHADOW_LOG_DIR=/tmp/opus_shadow`. I ran no pytest, board or run. Write/Edit were refused, so every change went through a script that asserts the old text occurs exactly once. The dispatched copies are in `/tmp/opus_orig`.

- **A — SOUND** for what the rewrite added: the JSON arms, `_without_marks`, fences in `repair_of`, the severity under a heading.
  - 13 replies in the forms paid models send. Mismatched: published reader 12, joint reader 10, dispatched tree 9, with my repair 8.
  - All 8 left are stored equally wrong by the joint and published readers, so they are old faults, not new ones. They are recorded below.
  - Command: `python3 $E/a_replies_as_paid_models_write_them.py` (add `--joint` or `--published` for the older readers).
- **B — SOUND**, and I added 1 test for a gap: `python3 $E/f_faults_of_my_own.py credit`.
- **C — REPAIRED BY ME** (`_names_in`): `python3 $E/call_tests.py bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py begins_no_finding --source runner_core=/tmp/opus_orig/runner_core.py`
- **D — SOUND**: `python3 $E/f_b_one_finding_in_the_order_of_a_run.py --strong`
- **E — SOUND on what I could check**: `python3 experimental_notes/evidence/the_10_repairs_2026-12-26/the_run_again_compared.py`
- **F — (a)** all 3 deliberate faults I put in were noticed; 5 faults of my own were noticed by no test. **(b)** the played sequence behaves as designed. **(c) YES.** Command: `python3 $E/f_faults_of_my_own.py`

## Findings

**1. A recalled name on a DESCRIPTION line starts a finding and takes the real finding's repair — WRONG-RESULT, NOT-SHOWN-TO-HIM. This is a regression against the joint-round reader.**
- **Where:** `bench/runner_core.py:686`, `_names_in`. The cause is the new rule that a field on the name's own line makes a name behind words start a finding.
- **The reply:** `DESCRIPTION: the same off-by-1 as my round-1 finding (FINDING_ID: F003, SEVERITY: 0.6), now in g as well.` followed by `PROPOSED_FIX:`.
- **In a run:**
  - The sentence starts F003 there, so F003 receives the rest of F007's block, including its repair.
  - F007 is stored without its repair, so its trial and its S_k judgement never happen, and no log line says so.
  - In a later round `S_F003` matches the seat's own older finding through `lookup_alias(model, name)`. It is then absorbed into that finding as a vote, or registered carrying another finding's repair.
  - The brief's "accepted on purpose" assumes a spurious finding is only an extra one. Here a real finding loses something as well.
- **Falsifier, before:**
  - `dispatched [('Codex_F007', 0.8, ''), ('Codex_F003', 0.6, '<<<< SEARCH m.py | return h() + 1 | ==== REPLACE | return h() | >>>>')]`
  - The test file on the dispatched reader: `FAIL test_a_name_quoted_in_a_sentence_or_in_code_begins_no_finding {'words': 'the same off-by-1 as my round-1 finding (FINDING_ID: F003, SEVERITY: 0.6)…'}: ValueError too many values to unpack (expected 2)` / `28 passed, 1 failed`.
  - The joint-round reader read this reply correctly; the published reader had the same fault.
- **After:** `repaired [('Codex_F007', 0.8, '<<<< SEARCH m.py | return h() + 1 | ==== REPLACE | return h() | >>>>')]` / `29 passed, 0 failed`.
- **Fix:** "stands under DESCRIPTION" now means anywhere on a line that begins with a DESCRIPTION or FIND label: `(?:["'`“]|^\W*(?i:DESCRIPTION|FIND)\b.*)$`. It covers both the same-line rule and the next-line rule.
- **Checks:**
  - Stored answers read differently by the dispatched and repaired readers: 0 of 3,758 (`python3 $E/a_archive_read_the_same.py`, whole list).
  - Whole vendor test file: 180 of 180 cases pass. `test_fix_application_contract.py`: 92 of 92.
  - All 14 deliberate faults of the group "a name in a sentence or in code begins no finding" are still noticed.
- **Changes beyond the reader:**
  - 2 rows of the deliberate-break file pointed at the changed line, so I rewrote them to the new line. Leaving them would redden the board.
  - 2 test cases added. The 2nd puts a quotation off the DESCRIPTION line, so the quotation-mark fault is not hidden by my wider rule.
- **Repaired files:**
  - `bench/runner_core.py` (`e3059d19c37ad778`)
  - `bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py` (`1e57ad1bcdbe4838`)
  - `experimental_notes/data/deliberate_breaks_2026-12-23.json` (`ec45a930bc78a5fc`)

**2. 8 replies stored wrong by all 3 readers — NEITHER-PARK-IT, except where marked.** Each was checked with `a_replies_as_paid_models_write_them.py`.
- **(a) Repairs that no longer fit.** `_normalise_field_labels` (`runner_core.py:1831`) rewrites `**WARNING:**` to `WARNING:` inside repair blocks.
  - So a repair of a markdown text no longer fits the file: `repair does not apply to the file: 'None'`.
  - The batch's own test uses `**Safe:**`, which this step never touches.
  - Exposure: 2 of 8,175 archived blocks, and 0 lines in the 3 reviewed texts (`python3 $E/a_bold_labels_inside_repairs.py`).
- **(b) The rule for JSON Python cannot read is narrower than the brief says** (`:1406`). It needs `"severity"` on the line straight after `"finding_id"`.
  - With a `title` in between, a JSON reply with 1 comma too many becomes 1 unstructured finding.
  - JSON broken on 1 line is not read either.
- **(c) A real finding replaced, with no log line — NOT-SHOWN-TO-HIM.** This has existed since 2026-12-24 (`:812`, a tie goes to the JSON).
  - A labelled finding whose test quotes `[{"FINDING_ID": "F009", …, "DESCRIPTION": "x"}]` is replaced by F009.
  - It needs a target that is a parser, so it is latent for markdown targets.
- **(d) Names `F-1` and `F-2`** are dropped with no log line, and the reply becomes 1 unstructured finding.
- **(e) 2 JSON lists:** the 2nd list's findings are lost.
- **(f) Filed twice.** `### Finding 1:` followed by a `**Location:**` line before the finding's own name files the finding twice, the 2nd copy at 0.7.
- **(g) Only the title as words.** A numbered heading whose finding has no name of its own keeps only the title, so the FIND text is lost. The brief knows this one.

**3. Faults no test notices — NEITHER-PARK-IT; 1 now covered** (`python3 $E/f_faults_of_my_own.py`).
- **Broken JSON in small letters:** making the rule at `:1406` upper-case only is unnoticed: 92 passed.
- **Repair beside the marks:** `max(turns)` instead of `min` at `:958` is unnoticed: 92 passed. Every test case has only 1 turn.
- **The list:** dropping a proven finding whose control says NO_DISCRIMINATION, or whose trial broke after the baseline (RR `:5923`), is unnoticed. The file gives 80 passed and 2 failed, and the 2 failures are `tmp_path` cases my stand-in for pytest cannot supply.
- **Credit:** removing `sk_credited` at the refusal (RR `:19153`) credits the same repair twice when trials go CURED, then NOT_CURED, then CURED. The 22 dispatched tests stay green.
  - I added `test_a_refused_repair_is_not_credited_again_when_a_later_trial_cures` (`test_rk_…:364`): `23 passed` as the code stands, `22 passed, 1 failed` with the fault in.
  - My 1st version of this fault sat in the other REJECTED branch, which the sequence never reaches, so it proved nothing. I corrected it.
  - Repaired file: `bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py` (`57256c0b3b78bd31`).

**4. The new rows of the list for a person — NEITHER-PARK-IT** (`python3 $E/d_do_the_new_rows_bury_the_graver.py`).
- Over the 55 archived runs, each once: 647 new rows in 36 runs. 430 of them are in 11 runs that tried no repair, where every proven finding becomes a row.
- They push 18 of 89 critical older rows below row 10, in 7 runs (whole list).
- Every row is still on the list and the gravest come first. I judge the list still of use.

## The other's reply
- **Wrong in `fable`'s joint reply:** "No gate reads R_k". In the replay log S* rises with the carried risk of the class: S*=0.505 at R 0.500, 0.620 at 0.367, 0.735 at 0.263. So a 2nd credit raises the threshold for every later repair of that class. This is read from the log, not from the code.
- **What the joint `cc2` reply had right that the tree dropped:** its narrower rule, a name behind words only on a line beginning `#`, `*`, `<`, `|` or `>`, would not have cut F007. The wider rule in the tree needs finding 1's exclusion.
- **On `fable`'s F3, where `cc2` had not yet spoken:** the finding is right. In my F(b) play the routed test closes the finding, the control is never asked, and the list gives the row with the trial's reason. I would not also ask the control. On the 6 routed findings it says yes only where the trial already had (1 of 6), and it would call C0029's sound test a MECHANICAL FAULT. The list's row does not show whether a corrected copy silences the test, but the trial asks the same question. Composing the 2 needs a measurement, and none shows an advantage.

## Statements I could not break
1. JSON: an interval `[0, 1)` in the words, a reply cut off, verdicts and companion rows. My cases 1, 2 and 8 are stored exactly as written.
2. The archive is read the same with my repair: 0 of 3,758 answers.
3. 1 repair, 1 credit: repairs A, then B, then A again with the same answer leave the risk at 0.367.
4. Speed: at most 1.75 s for adversarial replies of 56–88 KB (`a_time_to_read.py`).
5. 3 of the new deliberate faults (a 2nd credit; a proven finding nobody saw silenced passed over; a bracket in a sentence) are each noticed by their named test.
6. F(b): own test fails the control, then a routed test, a trial "not intercepted", the S_k held, no credit (R stays 0.5), and 1 honest row on the list.
7. E: every difference `the_run_again_compared.py` prints maps to a named change. The risk of each class follows the S* schedule in the log, with a floor of 0.100.

## Disagreement
**WHERE I DISAGREE**
- **With the brief's acceptance in C** of a sentence that starts a finding: the cost is not only "a finding somebody sees", because the real finding loses its repair (finding 1).
- **With "over the 3,796 stored answers … not lost" as the proof:** the archive does not contain this form. Only made-up replies showed the regression.
- **With the brief's account of what JSON is now read:** `_json_as_lines` is reached only when `"severity"` follows `"finding_id"` on the very next line (finding 2b).

## What would refute me
1. **Finding 1:** a realistic reply whose 2nd finding's `FINDING_ID` stands on a DESCRIPTION or FIND line of the 1st and must start a finding there, or any stored answer read differently by my repair.
2. **D is sound:** a proven, settled finding keeping a CURES trial made with an old test that routing replaced without `clear_stale_resolution_stamps`.
3. **F(c) YES:** a red board, or a deliberate-break row that no longer finds its line. I rewrote 2 and checked all 14 in that group.

## Not reached
- **B:** the ~10 programs that walk a record (`_walk_sk_results`).
- **D:** `test_a_simulated_run_can_be_resumed_2026-11-08.py` was not called with my list faults in. What the control would add was not measured on the archive.
- **E:** the previous replay's record is not in my copy, so I made no replay-against-replay comparison.
- **F(b):** a routed test that reads the target. Routing refused it in the small root, as it did for `fable`; the cause is not traced.
- **A:** Gemini's object form whose rows carry no names of their own.
- **Wolfram:** not called. No claim here is a derivation.

TRIAGE | recalled name on DESCRIPTION line starts a finding | severity=CRITICAL | escalate=NONE | why=cuts a real finding and gives its repair to a spurious one, no log; regression against joint reader; repaired, 0 of 3758 archive answers changed
TRIAGE | bold upper-case label rewritten inside repair blocks | severity=NON_CRITICAL | escalate=NONE | why=repair no longer fits; 2 of 8175 archived blocks, 0 in reviewed texts
TRIAGE | broken-JSON recovery needs severity straight after finding_id | severity=NON_CRITICAL | escalate=NONE | why=title in between or 1-line JSON gives 1 unstructured finding; same in older readers
TRIAGE | quoted JSON row in a test replaces the real finding on a tie | severity=NON_CRITICAL | escalate=NONE | why=silent replacement since 2026-12-24; needs a parser as target
TRIAGE | names F-1, 2nd JSON list, heading before own name | severity=NON_CRITICAL | escalate=NONE | why=old losses and a double filing, equally wrong in the joint and published readers
TRIAGE | 5 own faults noticed by no test | severity=NON_CRITICAL | escalate=NONE | why=test gaps in the broken-JSON rule, marks, list and credit; credit gap now closed by an added test
TRIAGE | new list rows push older criticals below row 10 | severity=NON_CRITICAL | escalate=NONE | why=18 of 89 critical older rows in 7 of 36 runs; still listed, gravest first

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 93 recorded tool call(s).

<!-- verbatim-begin: fable (panel closing_the_10_repairs_2026-12-27) -->

`E` = `experimental_notes/seat_evidence/closing_the_10_repairs_2026-12-27`. Every command needs `CDSFL_SHADOW_LOG_DIR=/tmp/fable_closing_shadow` in front. I started no pytest, board or run; tests were called by hand, so my changes are UNTESTED against the suite.

## Verdict

- **A — REPAIRED BY ME** (3 changes in `bench/runner_core.py`; the rewrite itself loses nothing I could find): `python3 $E/a_the_class_of_an_unknown_word.py`
- **B — SOUND on credits, 1 stale judgement parked**: `python3 $E/f_b_one_finding_played.py`
- **C — SOUND on what I attacked, 2 leftover forms parked**: `python3 $E/c_marks_and_turns.py`
- **D — SOUND; I withdraw my call of the control**: `python3 $E/d_e_the_archive_and_the_record.py`
- **E — SOUND**: `python3 experimental_notes/evidence/the_10_repairs_2026-12-26/the_run_again_compared.py`
- **F — SOUND; (c) YES**: `python3 $E/f_fault_in_memory.py row "numbered heading takes nothing" "a finding with a name of its own is filed twice"`

## Findings

### 1. A finding's class, written as a word the reader does not know, differs in every process — WRONG-RESULT
- **Where:** `bench/runner_core.py:542`, `_parse_flaw_class`. It returned `abs(hash(key)) % 8 + 1`, and Python's `hash()` of a string changes per process.
- **In a run:** a run that is resumed, replayed or read again files the same word under another class. The class is the key of `rk_carry` and of the memory, and through R of the threshold S*.
- **On record:** 2 readings of the 3,796 stored answers by the same reader gave 66 findings another class, in 20 answers of 13 runs, 41 of them since September (complete list). The run of 25 December is not among them, so the replay stands.
- **Falsifier, before:** `the class of FLAW_CLASS: security, read in 4 processes: ['3', '1', '7', '2']` / `FALSIFIED: the same reply gets another class in another process`.
- **After:** `['1', '1', '1', '1']`, no FALSIFIED line. The delivered reader, run in 2 processes with 2 hash seeds: 0 of 3,796 answers read differently.
- **Fix:** 1 line, `sum(key.encode("utf-8")) % 8 + 1`. No earlier mapping is lost, because there never was a stable one.
- **Test added:** `test_a_class_in_a_word_the_reader_does_not_know_is_the_same_in_every_process`, `bench/tests/test_deepseek_header_adapter.py:164`. With `hash()` put back on disk it fails (`['3', '1']`); the file was restored to the same sha256.
- **Repaired file:** `bench/runner_core.py`.

FALSIFIER: (`$E/a_the_class_of_an_unknown_word.py`, body as executed)
```python
import os, pathlib, subprocess, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_closing_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
REPLY = "FINDING_ID: F001\nSEVERITY: 0.8\nFLAW_CLASS: security\nABSTRACTION_INDEX: 0.4\nDESCRIPTION: the key is logged in clear.\n"
CHILD = ("import sys; sys.path[:0]=[%r, %r]; import bench.runner_core as rc; "
         "print(rc.parse_findings('ChatGPT', 0, %r)[0].flaw_class)" % (str(REPO / "bench"), str(REPO), REPLY))
got = [subprocess.run([sys.executable, "-c", CHILD], capture_output=True, text=True,
                      env={**os.environ, "PYTHONHASHSEED": str(seed)}).stdout.strip() for seed in (1, 2, 3, 4)]
print("the class of `FLAW_CLASS: security`, read in 4 processes:", got)
if len(set(got)) > 1:
    print("FALSIFIED: the same reply gets another class in another process")
```

### 2. A 2nd JSON list of findings in 1 reply is not read — NOT-SHOWN-TO-HIM, latent
- **Where:** `bench/runner_core.py:1041–1057`, the JSON step of `_parse_findings_core`. The 1st list that held a finding ended the reading.
- **In a run:** `## Critical` with its list and `## Other` with its list, or 2 lists under 2 keys of 1 object, lose every finding of the 2nd list. Nothing is logged.
- **On record:** 1 archived answer has 2 such lists, and it quotes them as test data. So 0 real losses in 3,796.
- **Falsifier (`python3 $E/a_replies_1.py`, replies 2 and 3), before:** `2 two lists in 1 reply [ChatGPT] 1 finding(s)`; after: `3 finding(s)`, each repair to the letter.
- **Fix:** every list is read. A later list adds only a row that states its own name, not yet filed, and has words. That keeps out the archived quotation and a list inside a finding.
- **Tests:** 2 forms added to `FORMS` and `test_a_later_list_adds_only_what_it_states_anew`, `bench/tests/test_fix_application_contract.py:272`. 2 faults of mine in that line make them fail.
- **Residual:** quoted lists with distinct names and words can now outnumber the findings a reply declares in lines. No archived answer does.

### 3. A long row of `<` costs seconds — NEITHER-PARK-IT, repaired because your attack names it
- **Where:** `bench/runner_core.py:866`, `_without_marks`.
- **Measured:** 12 rows of 80 `<` in 121,063 characters took 24.05 s; now 0.67 s. No archived answer has a row of 20 or more.
- **Fix:** 1 look-behind, `(?<!<)`. It finds the same blocks: over the archive only the class of finding 1 differs between the dispatched reader and mine.
- **Test:** `test_a_long_row_of_marks_does_not_cost_seconds`, same file, line 187, bounded on processor time (8 s) so a busy machine does not fail it. This hunk and its test can be dropped without touching the others.

### 4. A refusal is kept after the trial that gave it is gone — WRONG-RESULT, latent, NOT repaired
- **Where:** `bench/reference_runner_v3.py:18857–18860`.
- **In a run:** a credited repair, then a 2nd test whose trial says NOT cured (REJECTED), then a 3rd test whose trial says CURES. The repair is passed over as credited, so the entry keeps REJECTED. `_rejection_lines` and the evidence bundle read that.
- **Falsifier output:** `at the end: status CLOSED, last trial FIX_CURES_ITS_OWN_FALSIFIER, kept judgement REJECTED, credits 1, rows for a person: []` / `FALSIFIED: the kept judgement says REJECTED and the last trial says FIX_CURES_ITS_OWN_FALSIFIER`.
- **Why no code:** it needs 3 tests on 1 finding; the replay has 0 trials that do not cure. The 3 lines are the `old` text of 3 deliberate-fault rows, and the repair needs a path that judges again without a 2nd credit. I would not write that blind into RR before the board.
- **Design for the ticket:** pass a credited repair over only while its kept judgement is ADMISSIBLE; when judged again, leave R where it is.

### 5. Recorded and left — NEITHER-PARK-IT
- **A, cut-off JSON:** with a key between name and severity (`"finding_id"`, `"title"`, `"severity"`) the whole reply is 1 unstructured block (`a_replies_1.py`, replies 4 and 7). 0 lost on record since May. A wider trigger would also fire on quoted code such as `"finding_id": f.finding_id,`.
- **A, heading:** `### Finding 1: title`, a sentence, then `FINDING_ID: F001` files F001 twice (`a_replies_2.py`, reply 8). 0 on record.
- **A, repair in words:** a `PROPOSED_FIX:` in words on the last line of a finding is not stored. The pattern is unchanged by this batch.
- **A, cost:** 16 archived answers take over 1 s, 7.8 s at most, all in `extract_falsifiers`, which this batch did not touch.
- **A, UNTESTED:** `repair_of` strips the indentation of the 1st line of old and new text. I did not test a repair that changes that indentation.
- **C:** a marks finding whose own `FIX:` stands behind a verdict line loses it, without a log line (C2). A plain `FIX:` under a sentence naming C0012 is taken as its own (C4).
- **D:** 6 of 1,017 archived closed-and-proven findings have a control that says DISCRIMINATES and a trial that says the stored repair does NOT cure. They get no row.
- **B:** a refusal after a credit leaves the risk lowered (sequence B: 0.367, REJECTED, 1 row for a person).

**Delivered (sha256, first 16):** `bench/runner_core.py` 16c5258cb3a82ae2; `bench/tests/test_fix_application_contract.py` ca5929dd67a41edd; `bench/tests/test_deepseek_header_adapter.py` 0bde6f908d86e40e. RR is unchanged.

**Checks on the delivered tree:**
- 271 deliberate-fault rows on the changed files still find their text exactly once; actuator citations off: 0.
- By hand, 13 test files: 562 calls pass. 2 tests skip themselves. 3 calls in the simulated-run file fail (my sandbox refuses a nested `sandbox-exec` in 2; in the 3rd a patched resolver was left installed). I did not re-run those 3 on the dispatched tree.
- ruff reports 5 findings on the 3 files, none on my lines.
- Rows for the deliberate-faults file are in `$E/rows_for_the_deliberate_breaks.json`; I did not write them into it.

## The other's reply

- **What I now hold for wrong in it:** nothing I ran contradicts it. Its "what would refute me 3" (a finding's own repair behind a verdict line) is the form C2 above: accepted on purpose, and it does lose that repair.
- **What I had missed and it had:** the heading before `FINDING_ID:`. The tree now reads all 3 of its forms.
- **Where I was wrong last round:** asking the control inside `_apply_routing`. Your table shows it says yes for 1 of 6 and calls C0029's sound test a fault. The list reaches C0011 and C0016, which my call would not have.
- **What we both missed:** finding 1. It showed only when the archive was read twice.

## Statements I could not break

1. No worded finding, repair or test read at the joint round is lost by the rewrite. Compared with the joint-round reader (the diff reversed): 15 findings gone, all empty 2nd filings; 0 repairs gone; 0 tests gone, 5 gained.
2. A repair is stored to the letter with `**kw`, bold words and a fenced listing inside it (replies 1, 8, 9 and 10: labelled, text fence, Aider form, JSON).
3. 1 credit in all 4 played sequences (CURES again, NOT cured, trial breaks, NOT cured then CURES).
4. The replay's record: 4, 4, 4, 23 and 8 admitted repairs per class give 0.152053, 0.152053, 0.152053, 0.100000 and 0.104220 by RR's own `compute_rk`, equal to the record. ADMISSIBLE stands exactly where the trial says CURES (43 and 43).
5. The comparison program prints every figure of your table that I checked.
6. The reason "no repair of it was tried" is never untrue on record: 0 of 1,017 closed-and-proven findings have a trial with an outcome and no detail.
7. Fisher p = 1.63e-78: SciPy gives 1.6308e-78. Computed with Wolfram Language (local kernel, exit 0, no message), the tail for 118 and 119 is 1.63082e-78; my call returned twice that because I had put a factor 2 into it.
8. The 3 deliberate faults I put in are noticed: a bracket in a sentence (4 calls fail), marks taken out of repairs (16 fail), a named finding filed twice (3 fail).
9. My own faults against B (3) and D (2) are all noticed.

## Disagreement

**WHERE I DISAGREE**
- **With "0 of them are read differently, so the replay stands":** that comparison ran 2 readers in 2 processes. It held only because the run of 25 December has no class written as an unknown word. On 13 other runs the same comparison would have shown differences that no repair explains.
- **With "its known consequence" in B:** it names only the trial without an answer. The stronger case is a trial that says NOT cured: the risk stays lowered and the refusal then outlives its trial (finding 4).
- **With the tests of A and C:** 2 faults of mine pass every test in the files named for them. Bold marks kept in the words of a JSON finding pass `test_fix_application_contract.py`. `FIND` dropped from the fields a name behind words may be followed by passes that file and the names file. Whether another file of the suite notices them is not tested.
- **With my own finding 3:** by your regime it is a ticket. I changed the tree for it anyway.

## What would refute me

1. **Finding 1:** a stored answer that the delivered reader gives 2 classes under 2 values of `PYTHONHASHSEED`, or a consumer that needs the old per-process value.
2. **F(c) YES:** a red board on this tree; a first real round in which fewer findings are parsed than a seat wrote; or a run whose replies declare more findings in lines than in the JSON lists they quote and lose them to the lists.
3. **Finding 4 as latent:** an archived finding whose test was replaced 2 times with trials NOT cured and then CURES.

## Not reached

- **F(c): YES**, once the board is green on the tree that is taken. Finding 1 should be in it: a resumed run would otherwise file 1 word under 2 classes.
- The brief's figures that need git (`what_the_reader_lost.py`, `names_with_a_hyphen.py`, `repairs_read_again.py`, `repairs_beside_marks.py`): my copy is no repository. My comparison is against the joint-round reader, not the published one.
- D: `for_a_person.py REPORT` and the 217 rows were not run. I did not judge whether the new rows bury the graver ones beyond the replay's 10, where the gravest stands first.
- B: a resume between credit and new trial; a repair text that goes A, B, A (by reading it is credited 2 times for A, UNTESTED).
- C: the 3,796-answer claim for `_names_in` only through my 2-reader comparison.
- F(b): played with made-up trial answers and no real probe; routing and the control were not in the sequence.
- 43 tests of the simulated-run file need fixtures I could not supply.

TRIAGE | class of an unknown word differs per process | severity=CRITICAL | escalate=NONE | why=66 archived findings got another class on a 2nd reading; class keys risk and S*; repaired and tested
TRIAGE | 2nd JSON list of findings not read | severity=NON_CRITICAL | escalate=NONE | why=0 real losses in 3796 archived answers; realistic form; repaired with guards and tests
TRIAGE | long row of marks costs 24 seconds | severity=NON_CRITICAL | escalate=NONE | why=no archived answer has such a row; 1 look-behind, same blocks found
TRIAGE | refusal kept after its trial is gone | severity=NON_CRITICAL | escalate=NONE | why=needs 3 tests on 1 finding; lines pinned by 3 fault rows; ticket with design
TRIAGE | cut-off JSON with a key between name and severity | severity=NON_CRITICAL | escalate=NONE | why=0 on record since May; reply is filed as 1 visible unstructured block
TRIAGE | numbered heading, words, own name files twice | severity=NON_CRITICAL | escalate=NONE | why=0 on record; the 2nd filing is visible, an over-report
TRIAGE | own FIX behind a verdict line is lost | severity=NON_CRITICAL | escalate=NONE | why=accepted on purpose in the brief; no log line says so; ticket
TRIAGE | control yes and trial no gives no row | severity=NON_CRITICAL | escalate=NONE | why=6 of 1017 archived proven findings; the gate refuses that repair anyway
TRIAGE | 2 own faults pass the named test files | severity=NON_CRITICAL | escalate=NONE | why=bold in JSON words and FIND behind a name are not pinned by the files named

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/closing_the_10_repairs_2026-12-27/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
