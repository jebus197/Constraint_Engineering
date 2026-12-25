# THE COMMIT GATE, THE 25 OWED VERDICTS, AND 4 DECISIONS THAT NEED HIM

11 December 2026, 04:32 GMT


## SUMMARY

The commit board has had 10 defects fixed and verified. Of the 25 decisions that
had been waiting on the founder, 15 are now closed, leaving 10, and of those only
4 genuinely need him. A blind panel round that had never run was dispatched, and it
found 2 defects rated CRITICAL in work that had already been reported as verified.
Both were reproduced and repaired. A fan out of 18 readers measured the 10
remaining owed entries, and its adversarial half stopped a wrong edit to the record
before it landed. Nothing has been committed: the whole batch lands behind 1 commit.


## THE 4 DECISIONS THAT NEED HIM

The founder asked for these to be gathered and put to him in this report. He
counted 4, and his count turns out to be right, although not for the reason he gave:
his arithmetic counted entry B186, his proposed 4th formal standard, twice, and a 4th item was found independently in
the measurement pass. The 4 are these.

1. Entry B186 proposes real world applicability as a 4th formal project standard,
alongside the additive standard, simplest sufficient solution, and composability
requiring a measurement. Adopting a 4th standard changes how the project works as a
whole, and the wording is his. It is his own proposal. Both free panel seats route
it to him independently.

2. Entry B224, the local resource hook that let real instructions through, asks whether that hook may be edited. The
founder placed a tripwire on that hook deliberately: a committed guard turns red if
the subagent cap ever appears inside it, so that no edit can arrive without his
permission on record. Both seats classify this as safety.

3. The gate ceiling floor of 2075 mebibytes overrides the founder's own memory
quota, because the ceiling is taken as the larger of the derived value and the
floor. THE DIRECTION OF THIS CONCERN WAS REPORTED TO HIM BACKWARDS AND IS NOW
CORRECTED. It was first put to him as a risk that an environment variable could
LOWER the floor. Both free seats refuted that independently and both are right:
lowering is the SAFE direction, because the floor then falls back toward the derived
ceiling, which is stricter on his memory. RAISING is what bypasses his reserve, and
1 seat demonstrated it by setting the variable to 5500 and watching 5500 take
effect against a quota cap of 769.9 mebibytes. The half that was the orchestrator's
is fixed: the variable can now lower the floor and can never raise it, verified in
both directions. The half that is his remains open, and it now carries the
measurement he needs. The guard that was supposed to make the override safe is
nearly vacuous: it compares the floor plus his reserve against TOTAL memory, so it
only refuses when kernel wired pages exceed 5686.9 mebibytes, and across the whole
measured headroom range the floor alone exceeds available headroom. So the comment
in that module claiming his need is still protected is false by the module's own
numbers. 1 seat declined to write this fix and was right to: it is his own stated
constraint and no model may pick it for him. His guidance of 11 December makes the
question sharper rather than softer, because he asked for the floor set above the
largest peak the board needs, perhaps 3 gigabytes, plus sensible headroom, and the
figure on record as a recommendation is 4096 mebibytes, roughly double a floor
already measured as exceeding his headroom.

4. Recommendation 2 of entry B143, the severity proof door. THIS IS THE 4th ITEM,
AND IT IS A CORRECTION OF BOTH FREE SEATS. Both seats ruled entry B143 stale, on the
ground that the ordinal severity directive of 12 November makes a magnitude weight
inadmissible. That ground is correct, and it reaches recommendation 3 of 3 only. The
entry's own final amendment already records recommendation 3 as rejected by both
seats on 14 November, on 2 independently fatal grounds including the very
measurement theoretic argument they re-gave. So the seats re-derived a conclusion
the entry already carried, and in declaring the whole entry stale they retired
recommendation 2 without addressing it. Recommendation 2 is live in the tree today,
verified by execution: the function severity is proven accepts a reproduction of the
recursive quantity as evidence FOR a severity claim, and it gates a release, while
the proof moves AGAINST the number it licenses at a correlation of minus 0.5538.
Nothing about ordinality bears on that, because it is a question about whether a
proof is ABOUT the severity it licenses, not about severity's scale type.
Repointing it reverses his own convergence repair of 6 October and changes what the
release door admits on 519 entries and what the demotion door admits on 133. That
is a change to how the project certifies a release, which is 1 of the 4 categories
he reserved, and not a hard judgement.


## WHAT THE BLIND ROUND FOUND, AND IT WAS SERIOUS

The founder asked whether a free panel had examined these 25 decisions in both a
blind and a joint run. It had not. 2 joint rounds had run and 0 blind rounds, so the
25 had skipped the independent stage entirely. He caught that. The blind round was
dispatched and both seats answered.

The first finding is rated CRITICAL and it breaks his own ruling of 9 December in
live code. With a green record whose scope was the commit board rather than the full
collection, and an honest quarantine lane, the launch precondition returned true. So
633 of 1016 test files were in no record at all and a milestone launch was released
anyway. His ruling says plainly that no constant, function, field, flag or sentence
may make a board result satisfy a requirement written for the suite. The alias
arrived as CONTROL FLOW rather than as a constant: the cheap lane route added
yesterday returned before the scope condition was ever evaluated, which is why
searching for a named constant would never have found it. Fixed, with a positive
control proving the repair is a scope check and not a blanket refusal.

The second finding was reached by both seats independently. The writer for the lane
record, which was itself yesterday's fix for a reader that had no writer, had 0
callers, no command exposed it, and its only guard asserted on the function's source
text rather than running it. So the fix for an addition nothing reaches was itself
an addition nothing reaches, 1 layer up, and the execute rather than grep rule was
broken by a guard written while citing that rule. Worse, that guard's last assertion
pinned the absence of a caller AS CORRECT BEHAVIOUR, so adding the caller the seats
asked for turned it red: a guard defending the bug. 1 seat also found that the
writer stamped the tree as clean when the version control command FAILED, because an
empty output contains nothing dirty, and that it excluded the panel log directory
from its cleanliness check while 3 of the 12 quarantined files read that directory.
All of it is fixed, the source text test is replaced by a real round trip in a
scratch repository, and the writer now refuses rather than guessing when version
control cannot answer.

Both seats also found that a figure corrected yesterday had reached the written note
and 0 of 3 code files. 7 stale sites carried it, 1 of them a string an operator
reads. All 8 sites now carry the honest figure and name the other as an upper bound.


## 1 FIX APPLIED IN FULL, F16

Anything staged in the panel log directory for a panel seat is invisible to that
seat, because every seat sandbox is built from the version control file list and
that directory is ignored. Proven by execution rather than by reading: a Python file
placed there is dropped, a file whose name contains the word report survives through
an exception rule, and a control placed outside the directory is visible, so the
probe is not vacuous. The existing guard tested EXISTENCE only, while its own
filename promised readability. A new check asks whether a path named in a brief can
actually be read into a sandbox, and it was admitted as a REFUSAL on a measurement
rather than on judgement, because this module's own history demands that: a check
once shipped as a refusal rejected 134 of 139 archived briefs and rejected the
template that defines a valid brief, and was reverted the same day. The new check
fires on 5 of 207 archived briefs, 0.024155, with a Wilson interval of 0.010361 to
0.055288 and an exact interval of 0.007888 to 0.055466 computed on 2 independent
routes agreeing to 1.4 times 10 to the minus 17, against the module's own accepted
rate of 0.126316 for a required check, and the template passes with 0 findings. 6 of
6 mutations turn the guard red. It added 0 new test files, so it adds nothing to the
full suite's running time.


## THE 10 REMAINING OWED ENTRIES, MEASURED

A fan out of 18 readers measured each of the 10 and then tried to refute each
measurement. 2 turned out to be already done and are closed. 2 had their
measurements REFUTED by the adversarial half. 1 is the 4th decision above. 5 remain
live and are the orchestrator's own work.

The adversarial half earned its cost on entry B219, the write outside the repository that can refuse a commit. The measurement proposed
rewriting that entry's text to say a digest is built, naming a script and its board
guard. The refutation showed that the script declares a DIFFERENT entry in its own
documentation, that the other entry is already closed and already carries the full
account, and that the replacement sentence would have been FALSE, because that digest
is 5 hand enumerated paths covering 13 of 114 runtime derived
populations. So the entry's text is true as written and nothing was edited. The
measurement had searched for that digest and never asked which entry owns it.

1 live finding is rated CRITICAL and was driven end to end. 3 models were given
identical findings and identical severities, with no falsifier executed. The only
difference was that the WEAKEST model on every other axis wrote that it had verified
itself. In the control, where nobody self reported, the role assignment did not move.
In the treatment it did: the weakest model took the classifier role from a strictly
stronger 1, purely by asserting it had verified itself. That is model voting inside
the scoring path, which a standing correction forbids. The obvious 1 line repair was
REJECTED on a measurement: conjoining the verified flag with the falsifier verdict
would read empty at all 7 parser sites and would drive a live scoring dimension to 0, which
would be a removal dressed as a repair. The fix is 1 provenance field read by 2
consumers. It is not his, because his own ruling of 8 November already settles it,
but it changes a live scoring path, so it goes to a free panel before it lands and
was deliberately NOT landed tonight.


## ERRORS THE ORCHESTRATOR MADE AND REPORTED

A double replacement rewrote text it had just inserted, leaving a self contradictory
sentence in 5 places, and the check written to catch stale figures PASSED it, because
the broken sentence still contained the words being searched for. A clean lint is not
a reading.

The direction of the memory floor concern was reported backwards, as described above.

A verification script's own substring check claimed a function tested a number when it
only contained that word in its message text. A substring is not a check.

A counter written to catch a lane in which every test skipped returned UNKNOWN for
exactly that case, and was caught by driving it on the observed string it had been
written for. A fix that cannot answer its own motivating input is not a fix.

2 gates refused work this session and both were right. 1 refused a background
launch whose reported exit code would have been the wrong command's, which is how a
refused run gets reported as a success. The other refused a second concurrent test
tree, citing a window server watchdog kill of 29 November in which the founder lost
every open application. A third gate fired twice on TEXT DESCRIBING a gate false
positive rather than on an action, which is recorded as 1 observation and not acted
on.


## WHERE THE BATCH STANDS

10 fixes applied to the commit gate and verified. 15 of the 25 owed verdicts closed,
leaving 10, of which 4 need him. All 69 recorded best practice refusals are now
triaged, with a false positive rate of 28 of 69, 0.405797, Wilson interval 0.297889
to 0.523641. The 2 decision surfaces now agree on all 10 decisions, confirmed by a
constraint solver bijection and by exact set equality on 2 independent routes. All 8
surfaces are reached for every entry touched. Nothing is committed, because the
agreed unit is 1 commit for the whole batch, and no board has been run without his
word.

Written under CDSFL note standard v2.0 (26 November 2026).
