# PANEL RECORD. THE DEPTH LIMIT AND THE DOMAIN CUT

26 November 2026, 05:01 GMT.

ATTRIBUTION. Every paragraph in this file opens with an asterisk and a space, marking it as written by the orchestrator model. Any paragraph opening with a hash symbol is a comment by the project founder. This is the convention he asked for on 25 November 2026, so that the 2 voices can never be confused.

* SUMMARY

* A free panel of 2 seats reviewed a batch of work covering 2 things: a termination condition for the development process, and the replacement of a frozen severity cut with a boundary that follows the subject domain. Both seats confirmed all 4 of the defects the brief asked about. Both seats also found defects the brief never mentioned. Every claim was then reproduced by running it in the live project before any repair was accepted, and 1 of the panel's findings was partly refuted by that testing. The most important outcome is that the panel refuted the orchestrator's own first repair, which would have silently changed thousands of past decisions on an invalid basis.

* WHAT THE PANEL WAS ASKED

* The batch had already been built. It added a depth limit, which stops work that spawns work that spawns work beyond 3 generations, and it replaced a fixed critical severity boundary of 0.7 with a boundary taken from each scientific domain's own published severity scale. Both changes alter when a live gate refuses something, so under the project's standing rule they go to a panel regardless of size. The 2 seats were the 2 free seats available on the existing subscription. No paid dispatch occurred and no money was spent.

* THE FIRST FINDING. THE DOMAIN NEVER REACHED THE GATE

* Both seats found this independently, which is the strongest form of agreement available here because neither could see the other's work.

* The replacement had been built and wired to exactly 1 of 9 domains. The boundary was computed once when the program loaded, using the default domain of software, and the domain actually chosen for a run was never consulted. A run on chemistry therefore used the software boundary of 0.70 when the published chemical hazard scale puts its critical level at 0.80. A run on statistics used 0.70 when statistics declares no severity scale at all and the correct answer is that no numeric boundary exists. So the founder's ruling that the boundary is a property of the domain was not actually in force in any run.

* The repair routes the run's own domain into the boundary at startup, through a function the project already used for exactly this purpose, so no new mechanism was needed.

* THE SECOND FINDING, AND IT REFUTED THE REPAIR

* The first version of that repair assigned the domain boundary straight onto the live gate. 1 seat then showed that doing so would move thousands of past decisions with no valid basis behind the move.

* Measured over 36,928 archived severity scores, enforcing the biology boundary would add 4,747 critical classifications and enforcing the chemistry boundary would remove 6,573. None of those scores was ever produced on a chemical or clinical scale. They are plain numbers between 0 and 1, supplied by models that were never asked which scale they were using.

* The reason this is not admissible is a test the project already applies to itself. A clinical severity scale has 5 grades, and grade 3 is its critical level. Converting grade 3 to a number between 0 and 1 can be done 2 ways that both preserve the ordering: dividing by 5 gives 0.600, and spreading the grades evenly across the interval gives 0.500. The biology boundary of 0.6 calls the first of those critical and the second not critical. So the same clinical grade lands on either side of the boundary depending on an arbitrary choice that nothing records.

* The conclusion is that a domain boundary cannot be compared against a plain number at all. Enforcing it would have replaced a wrong answer with a different wrong answer and attached the founder's name to it.

* WHAT WAS DONE INSTEAD

* The boundary is now resolved from the run's domain on every run, and recorded, but acting on it is switched off by default. The run's own output record carries 4 new facts: the domain's boundary, the boundary the gate actually used, whether the 2 differ, and whether enforcement was on. So the gap is visible in every result rather than hidden, and nothing removed works any differently than before.

* Enforcement waits on findings that carry both a value and the name of the scale it was measured on. That is the item the founder placed at the front of the remaining project runway on 25 November 2026. It is now a measurable gap rather than a gap that was merely owed.

* THE THIRD FINDING. A LIMIT THAT COULD FIRE ON NOTHING

* The depth limit was built, tested and reported, and it could not fire on any input the project is able to produce.

* Measuring the live task list: 0 of 418 entries recorded a parent, every entry therefore had a depth of 0, there was no command to set a parent, and the only code that could write one was its own test. The limit was real, correct and unreachable.

* This is the exact failure the project's additive standard names in its symmetric form: an addition that nothing reaches is not additive. The record holds 11 earlier defects of that shape. This would have been the 12th.

* The repair adds a command that records which entry produced which, refusing a self-reference, an unknown parent and a cycle. A chain of 5 entries was then built through that public command alone, and the limit fired on the fifth at depth 4, exactly as designed.

* THE FOURTH FINDING. A ROUTE THAT DID NOT EXIST

* When an entry exceeded the limit, the message told the reader it would be escalated to the founder through a particular triage script. That script contains 0 references to depth. All 8 of its references to a parent are about operating system processes, an unrelated meaning of the same word. The named route did not exist.

* The route that does exist is the report itself, which the commit gate runs and which is injected into every working turn. It was wired correctly from the start. Only the sentence describing it was false. The message now names the real route, and a test asserts that the false one never returns.

* WHAT THE TESTING REFUTED

* 1 finding was reported as a silent loss of information and turned out not to be silent. A task entry whose optional fields are written in a different order fails to parse, and the whole marker is lost. That much is true. But the checker already reports the entry and fails, so the commit gate would refuse it. The loss was detected all along.

* What was genuinely wrong was the diagnosis. The message said the entry had no marker, when in fact it had a marker that could not be read. Those need different repairs, and a reader following the old message would have looked for a missing line instead of a misordered one. The message now distinguishes the 2 cases, and the strict parsing was deliberately kept, because an existing test pins that strictness on purpose and loosening it would have retired a guard written to hold this very gap shut.

* A DEFECT IN THE ORCHESTRATOR'S OWN REASONING

* 1 seat showed that a formal verification step supporting the depth limit proved nothing at all. The step asked a constraint solver whether any depth greater than the chosen one could still fit inside the target, but it handed the solver conclusions already computed in ordinary code, and the chosen depth was defined as the largest of exactly those conclusions. The answer could only ever be no. It restated its own input.

* The step has been rewritten so the solver computes the arithmetic itself in exact fractions. It now returns the same verdict, but it could have disagreed, which is the only condition under which agreement means anything.

* The same seat showed that the value 3 is not a derived constant. With 1 founding item the limit would be 6, with 2 it is 3, with 3 it is 2, and with 4 or 5 it is 1. 1 extra starting item changes the answer, and the figure was typed into the code where nothing recomputes it. 2 further inputs to the derivation were also typed rather than read, and 1 of them had already gone out of date. Those now come from the task list on every run. The value 3 is retained, but it is now described as corroborated at the present count rather than derived once and for all.

* 1 MORE DEFECT, IN A RULE WRITTEN THE SAME NIGHT

* The attribution convention described at the top of this file is detected by a pattern that was accidentally case insensitive. Any line beginning with the word attribution opted a file into the convention, and the licence terms of a mathematics tool this project uses require exactly such a line beside every value it produces. So a licence obligation was doubling as an opt-in.

* Measured across 767 project notes, 4 were opted in by accident, a rate of 0.005215 with a 95 per cent confidence interval of 0.002030 to 0.013332 on 2 independent calculation routes. 3 of those 4 are verbatim panel transcripts, which may not be edited to escape a rule. All genuine declarations use capital letters and are unaffected, so the repair removes all 4 accidents and loses none of the real ones.

* An interval quoted in an earlier draft of this record was typed from memory and was wrong in the fourth decimal place. The producing script is now committed beside the figure, which is the project rule that exists for precisely this reason.

* STATUS

* 10 defects were repaired. 1 panel finding was partly refuted. 1 of the orchestrator's own repairs was refuted by the panel and replaced. Every repair was verified by running it, and every repair is held by a test that was shown to fail when the repair is removed. The work is not yet committed at the time of writing.

Written under CDSFL note standard v2.0 (26 November 2026).
