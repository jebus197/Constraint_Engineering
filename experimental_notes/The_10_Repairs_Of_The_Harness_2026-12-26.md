# The 10 Repairs Of The Harness: What Was Wrong, What Changed, How It Was Checked

27 December 2026, 12:17 GMT

The orchestrator run (B20) showed more than 17 faults of the harness, the program that runs the experiments. None of
them made that run a failure. 10 repairs were chosen from them: 8 that should come before the next experiment whose
result counts, and 2 before the next one with an orchestrator. All 10 are made, with the smaller things found beside
them; the other faults stand as tickets. George approved the work on 26 December at 12:51 GMT: *"y, build the 10 repairs
as 1 batch and continue as you have suggested."* The figures come from the programs in
`experimental_notes/evidence/the_10_repairs_2026-12-26/`, which read the archive of all runs; each program says in its
first lines what it counts. Each archived run is counted once: 55 runs with a register, 2,878 findings, 3,796 stored
answers.

## The answer in short

1. **All 10 repairs are built, tested and committed.** Each was tried on the archived runs first.
2. **Each test was made to fail on purpose.** Every repair was taken out again, piece by piece, 280 times in all, and
   each time a test noticed it. Where at first none did, the test was made sharper.
3. **The free panel found faults in the repairs themselves.** 4 rounds were held, each on what the one before had led
   to. What they found is repaired or stands as a ticket. Both reviewers say that the next experiment may be judged by
   this code once the board has run. 1 repair must still come before any paid experiment. It was found after their last
   round: 57 findings in 16 old answers, 43 of them from paid models, stand in forms that the harness still passes over.
   (They are read since 29 December.)
4. **The orchestrator run was played again on its own stored answers.** It ends at the same round, by both stop rules.
   Now it counts 22 different faults, where the run had counted 10; 43 repairs cure their fault, where 38 did; and the
   list for a person holds 10 findings, where it was empty.
5. **The commit that carries this note holds them.** George gave the word for its last checks on 27 December at 08:44
   GMT: the 13 slow test files, and 1 whole board, the 370 test files that guard a commit.

## The 10 repairs, in plain words

**1. Different faults were counted as 1 because they read alike.** When 2 findings were similar in wording, the harness
took the later out of its count of new faults, and 1 of the 2 stop rules reads that count. A run could end too early.
Now each finding's repair is put under the other's test: where each repair leaves the other's test saying that the fault
is there, they are 2 faults and both count. In the 10 archived runs whose reviewed file still stands unchanged there are
153 such pairs with both findings proven. 48 of them are 2 faults, 58 are 1, and for 47 the tests give no answer, so
these count as before. In the orchestrator run, played again with all repairs, the new faults per round are 9, 8, 4, 1,
0, 0 instead of 8, 1, 0, 0, 0, 1.

**2. The vote of 1 model could prove a finding.** The project's rule is that findings are proven by a tool or by a
person, never by a vote. 1 step of the harness broke it: a model's yes was stored with the authority of a tool. Now it
is stored as what it is, support by another model, and proves nothing. A 2nd way in stayed open at first, and both
reviewers of the panel found it: a model's yes and a repair that passes the style checkers together still closed a
finding. It is shut. So is a 3rd, which led the other way: when 3 objections of models stood against a finding and none
defended it, the finding was refuted in the name of a tool, though none had run. 2 findings of April ended so, 1 of them
by 3 objections of the same model; since September the 3 had to be different models. Now such a finding stays open and
goes to a person. 12 findings in 4 old runs had been proven by a vote alone. They are marked as not proven in the
project's list of known flaws in old runs; no old record was changed.

**3. Reviewers were asked to take back findings that were proven.** The harness sent requests such as: say how this
differs from the other finding, or withdraw it. In 11 runs 517 such requests went to the author of a finding whose own
test stands confirmed at the end. A proven finding is no longer asked about its wording, nor told to withdraw. A 2nd
check compared the first 2 numbers in a text, whatever they were, a line number with a mean for instance. Now it
compares only what the text itself compares: of 2,798 archived texts it speaks about 2, where it spoke about 69.

**4. What waited for a person reached nobody.** The log of the orchestrator run said of 7 findings that they were
flagged for a person, and the list for that person in the report was empty. Now the list is made from the state at the
end of the run: the critical findings first, and in each grade what is undecided before what is proven but not seen to
be repaired. Over the archive 844 of 2,878 findings were left for a person, in 51 of 55 runs, and 37 of these 51 runs
had an empty list. The list also names each proven finding whose test no tool has seen fall silent on a repaired file: a
test that goes on firing there proves little, and for these findings nobody had looked and nobody was told. Since
September the old list held nothing but 22 rows, in 6 runs, that called a reviewer unfit although it had answered: with
verdicts that nobody read, or with the honest words that nothing new was found. Such an answer is no longer a failure.

**5. Things that are no finding were filed as one.** 2 reviewers wrote that they had finished, and both sentences were
entered as faults without a test. Such a text is no longer a finding when it names convergence in its first 3 words and
brings no severity, no test and no repair. A 2nd kind was found later: when a reviewer quoted an earlier entry in the
middle of a sentence, the quotation was entered as a new fault, and the next reviewers quoted that one in turn. 12 of
the 38 entries of a run in October are nothing else. A finding now begins at the head of a line, or behind a heading
when its fields follow. Where its label and its name stand in the middle of a line, nothing is filed and the log says
so.

**6. Repairs were lost, whole or in part.** Of a repair in several pieces only the 1st was kept: 1,406 of 6,607 archived
findings with such a repair had written several. Since September the repairs of which only the 1st piece was stored
failed their own finding's test in 57 of 82 trials (0.695, Wilson interval 0.589 to 0.784), the others in 31 of 271
(0.114, 0.082 to 0.158). 37 repairs of the 1st kind were tried again on files that still stand as they were: of the 12
that had failed with the 1st piece alone 9 pass once they are whole, and none of the 17 that had passed fails now. 4
more ways to lose a repair are closed: a repair that the harness asked for a 2nd time was thrown away; 1 that named no
file did not work as it was stored (2,859 of 2,971 archived ones, none since September); 1 written as plain text beside
a form was not seen (12 archived findings, 2 of them in the orchestrator run); and 1 whose own code held the words of a
heading was cut off there (273 archived ones, 204 of them lost whole). A 5th way was found last: the reader of the
answers changed the text of some repairs itself, about 300 of 6,515 archived ones. On reviewed texts this caused nearly
every refusal of a repair whose old text could not be found. The section after repair 10 tells of it.

**7. A test that can only say yes counted as proof.** Some tests print the word for "proven" whatever they find: 120 of
1,112 different tests in the archive (0.108, Wilson interval 0.091 to 0.128). Now such a yes proves nothing: the test
goes back to its author with the reason. 121 old findings in 14 runs rest on such a test, 3 of them in the orchestrator
run; they are marked as not proven, and no old record was changed.

**8. A repair that nobody had tried got full marks.** These marks lower the remaining risk that a run reports. Now only
a repair that has silenced its finding's own test moves the risk, and each repair moves it once, also when it comes back
after a different repair. 1 without a trial is held, 1 that does not cure is refused, and its author reads why. In the
orchestrator run 36 of 45 decisions rested on untried repairs, because only 5 were tried in a round and the rest after
the last round, too late for these marks. Now up to 10 are tried in a round, and a repair is tried again when its
finding gets a new test. Played again, that run reports a remaining risk of 0.152 for 2 of its 5 classes of fault, where
it had reported 0.367 and 0.194; the other 3 stay as they were.

**9. The run did not wait for its orchestrator.** Its word on the last round came 18.6 minutes after that round had
closed, and 6 minutes after the run had ended and written its report. Now the run waits for that word before it closes,
for 70 minutes at most. It does not wait for a round that was never played. The 1st form of this wait could have lost
the report over 1 damaged line in the orchestrator's record; the panel found that before anything was committed, and it
is repaired.

**10. The orchestrator was told some things wrongly.** Its instructions named the wrong alarm words and left out what
only the prompts can show. They are corrected. The harness now keeps the whole question that each reviewer was sent;
before, it kept the first 200 characters. It also prints how long each reviewer may take for 1 answer.

## The reader of the answers, repaired last

1 function of the harness turns each reviewer's answer into findings. Both reviewers of the panel had found a loss in
it, so it was then given odd and damaged answers of every form that the archive holds. It lost or changed part of what
reviewers had written:

- **Repairs of texts.** A repair names the old text and the new. The reader took every 2 stars out of both, and the
  lines round a listing, so the old text could no longer be found in the reviewed file. The gate on repairs looked for
  the old text of 282 repairs of reviewed texts and refused 119, all of them in 9 runs, because it was not there. In 118
  of these 119 the reader had changed it; of the 163 that were found, in 1 (Fisher's exact test, p = 1.63e-78, by
  `what_the_reader_lost.py`). In the 2 paid exam runs of July 53 of 54 refusals came about so. A repair now stays as it
  was written.
- **Answers written as JSON**, a form with brackets and quotation marks that the paid models sometimes choose. 60 of 409
  such answers gave no finding at all: a sentence held a bracket without its partner, the answer broke off, or its form
  was damaged in another way, for example by TRUE in capitals or by a quotation mark inside a text. In the time since
  May, 9 findings were read from such answers, all without their repair, and 5 more were not read; 6 of these 14 had
  brought a test, and none of the tests was read. The repair stood under FIX, the word that the harness itself asks for.
  ChatGPT reported just that on 13 April, in an answer that the reader could not read. And 3 more findings of that model
  from the same day, at 0.71 to 0.82, stood in a 2nd list behind a list of verdicts, where nobody looked; the model
  itself said there that all 3 repeat faults already in the register.
- **The class of a fault.** Where a reviewer wrote the class and the next number on 1 line, the reader took the whole
  line for an unknown word and drew the class by chance. That happened to 56 findings in 12 runs, 44 of them since
  September; 51 had stated their class. The remaining risk is kept for each class, so in these 12 runs the risk of a
  single class says nothing.
- **Formulas.** The 2 stars of a power were taken out of the words of 144 findings and of 17 repairs in words, so that
  the square of z stood as z2.
- **Findings under a numbered heading**, a form of Gemini and DeepSeek. 15 were filed a 2nd time, empty and with a
  severity of 0.7, and for 6 the severity that the reviewer had stated was passed over.
- **Names of findings.** 43 findings in 14 answers were dropped because their names held a hyphen or stood in brackets
  or backticks, 5 of them since September.
- **Severities.** 1 answer of April was thrown away whole because it gave a severity as 3 dots. A severity written as
  HIGH (0.75) was read as 0.5.

Each of these forms is read now, and over all 3,796 stored answers no real finding that was read before is lost: 93
entries with words are gone, and each was looked at; they are quotations, pieces of code, 2nd entries of a finding or
declarations of having finished. No answer of the orchestrator run is read differently by these last changes, so its
result stands.

**What it still does not read.** 57 findings in 16 old answers are read by neither the old program nor the new, 43 of
them from paid models. Their reviewers gave the name in a heading, in brackets or on 1 line with the severity, and left
out the word that the reader looks for. In 12 of the 16 answers nobody is told: the harness's own watch on the reviewers
finds nothing wrong with them. This came to light after the last round of the panel, so the repair belongs to the next
batch, which comes before any paid experiment. (It was built on 28 and 29 December, and these 57 are read now.)

**What this means for old results.** In 96 of the 102 run folders with stored answers something was lost or changed. The
project's list of known flaws in old runs now says for each of them how many findings, repairs, tests, classes and
verdicts are concerned, the 57 among them, and the document with the results says so where it explains how findings were
counted and where the experiments begin. In these folders the answers are stored whole, so a figure that rests on them
can be taken again. 1 further run, of 30 August with 19 findings, kept its answers only in shortened form, so what it
lost is not known; the list names it. No old record was changed.

## Smaller things repaired beside them

- **The reviewers were told untrue things.** 2 texts, 1 of them in the CDSFL system prompt, said that agreeing verdicts
  prove a finding; the code has not done that since 22 August 2026. The word CLOSED was explained as a verified repair,
  also where there was no repair (170 of 1,356 closures); it means that the finding's own test shows the fault and that
  nobody challenges it. The worked example of the risk sum was wrong: it ended at 0.32, and the project's equation gives
  0.51. A reviewer who followed it was told that its sum was wrong; 7 of 705 such sums in the archive are right by the
  example, 2 of them in the orchestrator run. 1 sentence of the question asked for a CHALLENGE where a repair is wrong
  or incomplete, and another forbade any on a settled finding.
- **3 in 10 of the reviewers' verdicts since September were never read.** A reviewer judges the findings of the others
  in lines such as CHALLENGE C0012. The harness read such a line only in some of the forms in which reviewers write it:
  360 of 1,180 were passed over, 46 of them objections or requests to open a finding again. A lost objection lets a
  finding close as though nobody had objected. All of these forms are read now, and none that was read before is lost.
- **A wrong verdict stayed in the record.** When a finding's test was replaced, every reviewer went on reading that the
  old test did not tell a faulty file from a repaired one: 28 archived findings, all closed on a new and proven test.
- **The trial of a repair showed some tests the unrepaired text.** That happened when a test opened a text by a short
  name. On texts 124 of 207 trials now give a clear answer, where 65 did, and none was lost. On code it is 82 of 93,
  where it was 81.
- **4 test files of the full suite were red only because the orchestrator run exists.** They look at a named day or at
  made-up cases now, and still catch what they were written for.
- **The scorer counted a run that had stalled as converged.** 25 archived runs converged by the project's 2nd
  prediction, not 26.
- **The contact address in 15 settings files is a neutral one now.** The programs of a run had never used the old one.

## How it was checked

1. **On the archive.** Each repair was tried on the stored answers and registers before it was built, and what a
   stricter rule leaves out was read piece by piece.
2. **By breaking it on purpose.** 280 deliberate faults, each noticed by the test that is named beside it.
   `scripts/break_it_on_purpose_2026-12-23.py` plays them again.
3. **By the free panel**, first without seeing each other's answer, then together, then 2 more times on the changes that
   each round had led to.
4. **By playing the orchestrator run again.** The harness with its repairs was given the answers that the reviewers had
   written on 25 December; no model was asked. What should come out was written down first, and it came out: the end at
   the same round, 50 findings instead of 52, because 2 were only declarations of having finished, all closed because a
   test shows the fault, 44 on their author's own test and 6 on a test that another reviewer wrote, new faults per round
   9, 8, 4, 1, 0, 0 instead of 8, 1, 0, 0, 0, 1, no repair left without a trial when the rounds were over, where there
   had been 20, and 10 rows in the list for a person. Each difference was traced to the repair that makes it. In earlier
   trials of this kind 3 rows had no such explanation; each led to 1 of the repairs named here.
5. **On made-up answers.** The archive holds only the forms that reviewers have used so far. So 45,000 made-up answers
   were read by the published reader and by the present one. Of the names, severities, classes, words and repairs in
   them the present one reads 115,079 right that the published one gets wrong. The published one reads 1,452 right that
   the present one gets wrong, all in 332 answers in which a finding's name stands behind other words on its line, or is
   written so that neither reader sees it.
6. **By the tests that name what was changed.** 292 test files name something that was changed. 229 of them were run
   1 by 1 on the final programs: 5,527 tests passed, 23 were skipped and 1 failed. The failed one measures how long
   the search for stray keys through the whole home folder takes, and the safety copies made during this batch slow
   that search: 39 seconds with them, 12 without. No run is refused for it, because the search may take 600 seconds.
   It is green again since the older copies were deleted that afternoon. The other 63 files ran in the board of 370
   files: 7,274 tests passed. The board paused once: a program that lists where a finding is marked as verified did
   not know the new reader's way of writing it. It knows it now and still reports any other source. The 13 slow test
   files are green.

## What the free panel said

The 2 free reviewers are `cc2` and `fable`. Each of their findings was run again here before anything was changed.

**Alone first, without seeing each other's answer** (26 December, 16:43 to 17:24):

- **Both found the same 2 gaps:** a model's yes could still close a finding when the repair passed the style checkers,
  and the same repair lowered the remaining risk anew in every round. Both are closed.
- **`cc2` found** that a repair without a file name could never be applied, that 121 old findings rest on a test that
  can only say yes, and that a damaged line in the orchestrator's record could have cost the report. It also saw that
  the word CLOSED promised a verified repair where there was none.
- **`fable` found** that a run which had used up its rounds would have waited 70 minutes for a word on a round that was
  never played, that a test which was sent back was reported to the person as one that never ran, and that trying only 5
  repairs in a round is too few. It counted 16 in the orchestrator run that never came to a trial; counted again here,
  all were tried in the end, but 20 of 48 only after the last round, too late for their marks.
- **1 statement did not hold.** `fable` named 3 runs of April as wrongly scored; the scorer, run on them, had never
  scored them. Looking for them brought up 1 that was: a run that had stalled and was counted as converged.
- **1 proposal had to be completed.** The new form in which `cc2` stored a repair without a file name would have been
  read wrongly by another part of the harness, which nobody had looked at. Both parts were changed together.
- **What neither could break:** the new comparison of similar findings can only add to the number of new faults, so it
  can delay the end of a run and never bring it forward; in the 4 replies that `fable` tried no finding was given the
  repair of another (the next round found a case where one was); no stop rule reads the remaining risk; a run can be
  carried on from a state that the older program had stored.

**Then together** (22:42 to 23:26). Each read the other's answer, what had changed since, and the orchestrator run
played again. Both answered yes to the question whether the next experiment may be judged by this code once the board
has run. They found 4 more faults, 3 of them in repairs of the same day:

- **Both:** a new test in the place of a broken one brought the same repair a 2nd credit in the reported risk.
- **Both:** a finding written between field marks could be filed with the repair of another finding.
- **Both** found that a name which stands behind other words on its line was not seen: `cc2` that a reply loses every
  finding when it puts a heading in front of the label FINDING_ID, `fable` that in 6 other forms the 2nd finding is
  joined to the 1st. No archived reply puts a heading in front of that label, so the comparison with the archive had not
  shown it; a made-up reply did.
- **`fable`:** when another reviewer's test settled a finding, the harness closed it without asking its control whether
  that test falls silent on a repaired file, and told nobody. 235 archived findings in 28 runs were settled by such a
  test; for only 8 of them the control has an answer about that test.

All 4 are closed, each in another form than the reviewers had written. For the last one `fable` had asked the harness's
control again. Tried on the 6 such findings of the replayed run, that control helps with 1 of them, where the trial of
the repair had answered already, and it calls 1 sound test faulty. So the list for a person names these findings
instead.

**Then on these 4 changes and on the reader of the answers** (27 December, 03:13 to 03:46). Both answered yes again.

- **`cc2` found** a fault in the work of the same night: a finding that recalls an older one with its severity lost its
  repair to that name. No archived reply has that form.
- **Both found** that only the 1st list of an answer written as JSON was read. In the archive that had cost 3 findings
  of 13 April.
- **`fable` found** that a class of fault written as an unknown word became another number in every process. Looking for
  the cause showed that 51 of the 56 findings concerned had stated their class.
- **1 point the 2 saw differently:** what happens to the remaining risk when a repair comes back after a different
  repair. `cc2` reported that it stays, `fable` that it sinks once more. Run here, `fable` was right; it stays now.
- **Faults of their own that no test noticed** made the tests sharper. 5 smaller points stay tickets, among them a
  refusal that outlives its trial, which takes 3 tests on 1 finding.

**And a last time on what this had led to** (27 December, 05:42 to 06:41). Both answered yes a 3rd time.

- **Both found** that a change of the night had gone further than its case: a finding whose name stands behind a word,
  with its numbers on the same line, was lost again. The test case for this form had been replaced, not kept. Both are
  back.
- **Both found** that the new order of the list for a person put critical findings behind lesser ones, 251 times in the
  archive. Now the critical ones stand first, and among them the undecided.
- **`cc2` found** that a reply which finds nothing and quotes a line of code was filed as a finding at 0.9, and that a
  severity could be read out of code.
- **`fable` found** that in a damaged answer 1 quotation mark too many cut the words of a finding off, and that 1 old
  run was missing from the list of known flaws.
- **1 repair had to be widened.** `cc2`'s rule for quoted code would have lost a form that Gemini uses when such an
  answer breaks off.
- **Some of these forms do stand in archived answers, but none of these faults had changed how a stored answer is
  read**, so the comparison with the archive had shown nothing. `fable` draws the lesson: such a comparison speaks of
  the answers of the past, not of the next reviewer's.

## What this does not show

- Of the 153 pairs of similar findings 47 still count by their wording, because their tests give no clear answer.
- A harness with these repairs has not run a whole experiment with live reviewers. Made-up runs were played, and the
  orchestrator run on its stored answers; what a reviewer would answer to a corrected question, neither can show.
- 7 folders of the archive hold a run, or its answers, a 2nd time. The figures here take each of them once; some figures
  given earlier on the same day had not.
- Smaller faults that were seen and left stand in the ticket store, each with its reason.

Written under CDSFL note standard v2.0 (26 November 2026).
