# Statements a repair or ruling since October has made false

Read on 27 December 2026 at commit `ffa0f57d` by 1 independent reader, BEFORE the corrections of the same day. Every quoted text was checked against the cited lines by a program. What was corrected afterwards and what was left stands at the end. Dated notes, archives, transcripts and the frozen beginning of the runway file are left out.

Counts: 77 statements at 117 places in 32 files: 72 new, 5 already known; read in an experiment by every reviewer 4, only by an orchestrator 20, by no model 53; in the 2 rule files only the owner may change 4; of weight for a paid run 29.

What is true now: both stop rules must agree (8 November); decay curve 0.41 or more (27 October); 3 quiet rounds (27 October); the stricter stop check is the default (5/17 October); gamma gates in a small pool too (8 October); fixes are folded in once after the last round, on by default (11/17 October); burst mode auto (6 October); the ladder of models is used to its end (6 October); a model's vote confirms nothing (26 December); every run counts as critical from 0.70; B20 took place on 25/26 December and ended after 6 rounds.

## Of weight for a paid run, or read by a model in an experiment

| file:line | the words as they stand | what is true now | who reads it | rule file, owner only | new or known |
|---|---|---|---|---|---|
| bench/reference_runner_v3.py:1957-1960 | "pool is too small for a stable slope the gate falls back to the count-based zero-novel-critical criterion alone ... reported, not" | Since 8 October gamma gates in a small pool too, wherever it can be computed (:12498-12520). B20 ended as 'sparse pool, gamma GATED'. | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:1994-2001 | "into a PER-RUN working copy that the NEXT round reviews ... Default OFF." | Fixes are folded in once, after the last round (1 caller, :23487), and that is on by default (:2010). The file under review does not change during the rounds. Lines :2002-2009 below it say so. | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:2110-2125 | "the DEFAULT IS DELIBERATELY UNCHANGED. ... Leaving the default at 2 ... is NOT built" | The default is 0 = the whole ladder since 6 October (:2151), and the order of the models is measured in the run's first round (bench/routing.py:576-625). The lines :2131-2150 below it say so. | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:2415-2416 | "0.30, the convergence gate's cutoff" | 0.41 since 27 October (:1945). | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:7537<br>bench/reference_runner_v3.py:8181-8182<br>bench/reference_runner_v3.py:20161-20163 | "rewrites the reviewed target between rounds"<br>"rewrites the reviewed target between ... rounds"<br>"so promoted fixes accumulate and the error space can exhaust" | Folding happens only after the loop since 17 October (:23487); nothing rewrites the target between rounds. The first 2 stood in B20's orchestrator turns 2 and 8. | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:10725-10737<br>bench/reference_runner_v3.py:22603-22604<br>bench/reference_runner_v3.py:22622-22625<br>bench/reference_runner_v3.py:22628-22634 | "THIS DOES NOT CHANGE THE DECISION, AND THAT IS DELIBERATE. ... the run stops where it always would have."<br>"The decision above is UNCHANGED: whether the state gate may stop a run"<br>"ruling_owed ... HIS ruling; the decision here is unchanged"<br>"The more permissive criterion decided. Recorded, not changed: ... is his ruling." | He ruled on 8 November and it is built: both rules must agree (`both_gates_agree`, :10300, called at :22839), so the run is held OPEN. The last 2 places are written into the run's log and its saved record (`state_vs_count`, :23026). | a person who watches or reads a run; in an experiment an orchestrator | no | new |
| bench/reference_runner_v3.py:10802-10807<br>bench/reference_runner_v3.py:10824 | "IS REPORTED, NEVER A TRIGGER OR BLOCKER ... is DELETED"<br>"relying on the OR with the state gate" | Gamma is an active condition again since 10 June, at 0.41 since 27 October, and the 2 rules are joined by AND since 8 November. The first stood in B20's orchestrator turn 2. | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:12384-12386 | "the slope is unreliable ... reported but NOT gated and closure rests on (C) alone" | Contradicted by the ruling of 8 October in the same function (:12498-12520): gamma gates wherever it can be computed. | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:20819<br>bench/runner_core.py:465-480 | "SEVERITY: 0.0 to 1.0 (1.0 = critical)"<br>"SEVERITY: 0.0 to 1.0 (1.0 = critical)" | The run counts as critical from 0.70 (:11546), and no text a reviewer gets says so. Since November the directive also asks for a (value, scale-name) pair, 'never a bare number' (cdsfl_core_formal.md:483). An OLD line, not made false by a repair, but the repairs left it standing. | a model in an experiment (every reviewer) | no | new |
| bench/reference_runner_v3.py:22590-22593 | "continuous decay-curve ... threshold-free convergence" | Gamma is a condition with a threshold (0.41), not a diagnostic. Logged in every round; stood in B20's orchestrator turns 2 to 8. | a person who watches a run; an orchestrator | no | new |
| bench/reference_runner_v3.py:22637-22639<br>bench/reference_runner_v3.py:22791-22792 | "Fires SOLELY on K consecutive rounds with zero ... is deleted ... reported, never a trigger"<br>"via the OR while the state gate would have blocked on them" | Quiet rounds AND the decay curve, and then AND the state rule (:22839). | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/dm/_round_context.py:136-144 | "Shift emphasis from surfacing new ... Verify applied fixes are correct (via S_k when possible). ... Close genuine duplicates with MERGE verdicts. ... Only then file new DISCOVERY findings ... The goal this phase is CONVERGENCE, not exhaustive search." | No fix is applied while a run lasts, and a MERGE verdict closes nothing (runner :6277-6315). The same prompt says 'Produce ALL findings. Do not hold back.' (:20879) and 'their repairs are not in the file you see' (_round_context.py:87). Sent in the last 3 rounds of `max_rounds` (runner :21229-21235); B20 ended after 6 of 16 and never got it. | a model in an experiment (every reviewer) in the last 3 rounds allowed | no | new |
| bench/directives/biology/biology_natural_world.txt:7-14<br>bench/directives/biology/biology_genetics.txt:6-8<br>bench/directives/biology/biology_zoology.txt:6-13 | "SEVERITY SCALE: CTCAE v5.0 grade, critical at Grade 3. ... CTCAE v5.0, published 2017-11-27, confirmed current 2026-11-12"<br>"CTCAE v5.0 grade ... confirmed current 2026-11-12"<br>"CTCAE v5.0 grade ... CTCAE v5.0 (2017)" | Corrected to v6.0 on 14 November in the project's own list (domain_manifest.toml:260, :264: 'That is false'), not in these 3 texts. Grade 3 itself did not change. Of the 5 paid reviewers all read v5.0, and Codex, Gemini and ChatGPT read both versions in 1 prompt, because the check at composer.py:950 looks only at the beginning of a line. | a model in an experiment (every reviewer) of the biology exam (exp51) | no | new |
| bench/launch_exp42.py:21-22 | "GAMMA UNCHANGED + NOT DEMOTED ... gamma_alt_threshold=0.30, telemetry/ ... advisory, trigger-not-blocker" | 0.41 since 27 October, and an active condition. | a person or the session that prepares a run; no model in an experiment | no | new |
| bench/launch_exp42.py:95-99<br>bench/launch_exp42.py:111-116 | "hardened_gate_enabled ... unspecified"<br>"Convergence pass condition ... pass_condition" | The dry run prints what the settings FILE says, or 'unspecified', and a free text of that file as the 'pass condition'; the values the run will use (`runner_cfg_preview`, :103) are not printed. Neither rule of 8 November is named. | a person or the session that prepares a run; no model in an experiment | no | new |
| bench/launch_exp42.py:138-151 | "convergence_reason" | Returns 0 when any `convergence_reason` stands, also for a run that was HALTED or whose extension STALLED (runner :23160-23182, :23437-23438). | a person or the session that prepares a run; no model in an experiment | no | new |
| bench/arc_sequencer.sh:5-9<br>bench/arc_sequencer.sh:197<br>bench/arc_sequencer.sh:222 | "STOPS THE CHAIN on ... not reach CONVERGED"<br>"grep -q "CONVERGED at round" "$LOG""<br>"$LABEL CONVERGED" | Since 8 November the words 'CONVERGED at round' also stand in the log of a run that went on ('Convergence: STATE_CONVERGED at round N', 'HELD OPEN'). A run that was halted later passes the check if 1 such line stands in its log (the launcher returns 0 for it, launch_exp42.py:138-151): it is written down as CONVERGED and the next paid run starts. Played: right in 2 of 6 cases, wrong in all 4 in which the run had not converged. | a person or the session that prepares a run; no model in an experiment | no | new |
| docs/REPRODUCING.md:334-343 | "converged at round 5, status ... gamma_critical=0.336 >= 0.3 ... reference_runner_v3.py:2833-3035" | That run ended under July's rule. Since 8 November both rules must agree: with the same findings today's runner stays open at round 5 and ends at round 6 at the earliest, and 0.336 is below 0.41. The code stands at :10758, :12371 and :10300. | a person | no | new |
| docs/REPRODUCING.md:248-250 | "and the exact convergence pass condition" | The dry run prints a free text of the settings file, not the condition the run will use. | a person | no | new |
| resources/ONBOARDING.md:3052-3054<br>resources/ONBOARDING.md:3128-3131 | "It converged at round 5 of 6 with 48 findings"<br>"If Experiment 46 does not converge, or converges on a materially different finding set, the reproducibility claim fails on your run." | Sends the reader to a PAID run and tells him to read a later round or an open end as a failed reproduction, which today's stop rule makes likely with identical findings. | a person | no | new |
| docs/ARCHITECTURE.md:119-125<br>docs/ARCHITECTURE.md:135 | "Two independent mechanisms run every round ... the current terminal condition ... default 0.30"<br>"HARDENED_CONVERGED ... opt-in only" | 2 rules must agree since 8 November (runner :10300, :22839); the threshold is 0.41; the stricter stop check is on by default since 17 October; the stall detector ends no run by default (:2033). The list of end states lacks the halt by the review queue and calls the used-up rounds BUDGET_EXHAUSTED. | a person | no | new |
| docs/GLOSSARY.md:642<br>docs/GLOSSARY.md:1039-1045 | "terminal convergence condition ... default 0.30"<br>"raising its required run from 3 to 7 on the founder's ruling is what reduced that rate" | 0.41, and the state rule must agree too. The quiet window went back to 3 on 27 October by his ruling; 7 is what the 12 waiting files still hold (F1). | a person | no | new |
| docs/MATHEMATICAL_APPENDIX.md:1147-1156 | "HAS BEEN SINCE ... (default 0.30) ... gamma_critical < 0.30 ... returns False" | 0.41 since 27 October. It also does not say that the state rule must agree (8 November). | a person; reviewers are sent to this appendix by name (cdsfl_core_formal.md:681), not to this paragraph | no | new |
| experimental_notes/RUNWAY_to_BR2_2026-08-18.md:1014 | "From 2026-11-26 the convergence gate is the ordinal form ... a run there would count 0 criticals and converge having decided nothing ... An experiment in any of those 5 domains is therefore uninterpretable until this stage lands" | The run counts from 0.70 in every domain (runner :11544-11546); in physics 3 of 4 trial findings (0.95, 0.8, 0.7, 0.6) counted. The true gap is another: a biology reviewer is told 'critical at Grade 3', which is 0.60 or 0.50 on the scale from 0 to 1 (both ways are named in the runner's own comment, :11533-11536), and the run counts neither as critical. | a person or the session that prepares a run; no model in an experiment | no | new |
| experimental_notes/RUNWAY_to_BR2_2026-08-18.md:865-867 | "NEXT ... Engineering owed ... NONE." | The settings file of Experiment 53 (bench/exp53_configs/53_control_zero_live.json) still holds the older stop values: stricter stop check off (:23), 0.3 (:28), burst off (:47). It has 2 aborted archived runs, so the known list of 12 files and the test planned for it leave it out; the same holds for exp48, 49, 55 and 46. | a person or the session that prepares a run; no model in an experiment | no | new |
| experimental_notes/THE_STANDING_GOAL.md:85-92 | "in force until the bounded orchestrator run is ready ... then on to the remaining runway ... Everything else is yours." | The run took place on 25/26 December, so what is next on 'the remaining runway' is paid. This text goes before the main session with every message he writes and has no word on money; the operational plan :5 has ('each only on his express word'). | the main session, with every message; no model in an experiment | no | new |
| experimental_notes/CDSFL_Agent_Operational_Plan.md:1027<br>experimental_notes/CDSFL_Agent_Operational_Plan.md:1053-1055<br>experimental_notes/CDSFL_Agent_Operational_Plan.md:1078 | "SCHEDULED ITEMS"<br>"Re-run Exp 48 and 49 under the new design ... wait for the simulated run. Costs money. ... only once the simulated run is clean"<br>"The simulated run itself. ... Held for his return" | The simulated run took place, so 2 paid items now read as due. The first page (:5) says that nothing new starts before he says so. | a person or the session that prepares a run; no model in an experiment | no | new |
| .claude/CLAUDE.md:1307-1312 | "default 0.30 ... Implemented in ... _check_gamma_alt_convergence" | 0.41 since 27 October. By default `_check_hardened_convergence` decides, joined with the state rule by `both_gates_agree` (runner :10300, :22839). | a person or the session that prepares a run; no model in an experiment | yes | new |
| .claude/CLAUDE.md:145-150<br>.claude/CLAUDE.md:1398<br>.claude/CLAUDE.md:1408<br>.claude/CLAUDE.md:68 | "until the bounded-orchestrator run has executed and been recorded ... B20's DRY-RUN ARM ... Nothing else is the primary focus until that record exists."<br>"PRIORITY 1 ... finishing B20"<br>"While B20 is open"<br>"take us to the start of the orchestrator experiment" | The run took place on 25/26 December and is recorded, so the order has met its own end. No order for the time after it stands here. | a person or the session that prepares a run; no model in an experiment | yes | new |

## Small

| file:line | the words as they stand | what is true now | who reads it | rule file, owner only | new or known |
|---|---|---|---|---|---|
| bench/reference_runner_v3.py:198 | ""gamma_alt_threshold", 0.30" | The setting always exists and is 0.41 (:1945); the fallback 0.30 is never used. | nobody but a reader of the code | no | already known |
| bench/reference_runner_v3.py:1742-1744 | "36 archived configs still pin a value and NONE is live" | 12 files of experiments that have not run (exp50 x2, 51 x2, 52 x5, 56 x3) pin 7. | a person; in an experiment only an orchestrator, which may read the runner | no | already known |
| bench/reference_runner_v3.py:1913 | "Fires when EITHER gamma >= gamma_alt_threshold OR" | The decay curve AND the quiet rounds must hold, and the state rule must agree as well (:22839). | a person; in an experiment only an orchestrator, which may read the runner | no | already known |
| bench/reference_runner_v3.py:1951 | "Default OFF" | The stricter stop check is on by default (:1748, :1961). | a person; in an experiment only an orchestrator, which may read the runner | no | already known |
| bench/reference_runner_v3.py:2025-2029 | "gamma REPORTS, it never TRIGGERS termination. ... BUDGET_EXHAUSTED" | Gamma is an active condition of the stop rule (0.41 or more). The end state is called ROUNDS_USED_UP since 24 December (:23443-23447). | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:2096-2101 | "Default OFF: byte-identical ... (vote-based) behaviour until an experiment opts in." | A model's vote confirms nothing since 26 December, whatever this switch says (:6454-6465). | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:2263-2266 | "SEPARATE mechanism keyed on `max_directive_chars`" | It is keyed on `spec_chars` since 15 October (bench/cdsfl_registry/composer.py:878-893), and no reviewer gets it. | nobody but a reader of the code | no | new |
| bench/reference_runner_v3.py:2550-2551 | "exits with code 42 after each round" | Since 11 October each round is only weighed, and the run pauses on evidence alone (:23184-23219). | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:3551<br>bench/reference_runner_v3.py:4843<br>bench/reference_runner_v3.py:10480 | "BUDGET_EXHAUSTED"<br>"BUDGET_EXHAUSTED"<br>"BUDGET_EXHAUSTED" | The end state is called ROUNDS_USED_UP since 24 December (:23443-23447). | nobody but a reader of the code | no | new |
| bench/reference_runner_v3.py:11519-11523 | "THE RUN'S OWN DOMAIN DECIDES THE CUT, from 2026-11-26. ... puts the ruling in force everywhere" | The domain's level is only recorded. Every run counts from 0.70 whatever its domain (:11544-11546; `domain_cut_enforced` False, :2313). Lines :11526-11543 below it say so. | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/reference_runner_v3.py:20075 | "Convergence: state-based, earliest R" | Both stop rules must agree. Printed at the start of every run; stood in B20's orchestrator turns 1, 2 and 6. | a person who watches a run; an orchestrator | no | new |
| bench/reference_runner_v3.py:2156-2157<br>bench/reference_runner_v3.py:12328-12330<br>bench/reference_runner_v3.py:22418-22420<br>bench/reference_runner_v3.py:22477<br>bench/reference_runner_v3.py:22526-22527 | "that one promotes it to the COUNT side of the two-sided gate"<br>"THIS SERIES GATES whenever ... feeding the COUNT side of ... the two-sided gate"<br>"series GATES ... becomes the COUNT side"<br>"alt convergence"<br>"FEEDS the COUNT side of the" | Untrue whenever the stricter stop check is on: that gate counts by its own entry series (F1g). | a person; in an experiment only an orchestrator, which may read the runner | no | already known |
| bench/convergence_location.py:322-323<br>bench/convergence_location.py:495-496 | "THIS is the series that feeds the count side of the two-sided ... gate"<br>"the COUNT side of ... the two-sided gate" | Same fault as the row above (F1g), in 2 places the known list does not name. | nobody but a reader of the code | no | new |
| bench/dm/_round_context.py:5-8 | "applied fixes" | The summary now says the opposite (:87): the repairs are not in the file the reviewer sees. | nobody but a reader of the code | no | new |
| bench/arc_sequencer.sh:18-19<br>bench/arc_sequencer.sh:233 | "Its target is an open founder question"<br>"is an open founder question" | The target is set in all 5 files of Experiment 52 (52_factorial_cell_A.json:4) and his ruling of 16 October unblocked it (runway :292-297). What is missing is only the clearance file `.cleared_exp52`. | a person or the session that prepares a run; no model in an experiment | no | new |
| bench/launcher_core.py:278-280<br>bench/launcher_core.py:293-294 | "no config in the repository carries it"<br>"none of which carries any of them" | The 5 files of Experiment 52 carry them (52_factorial_cell_A/B/C/D.json:53-56, 52_factorial_live.json:52). | nobody but a reader of the code | no | new |
| bench/ordinal_gate.py:42-45 | "it must NOT fall back to a number" | The runner does fall back: 0.70 in every domain without a scale (:11102-11106, :11544-11546). | nobody but a reader of the code | no | new |
| bench/routing.py:78-81 | "would burn one of the 2 capped rungs" | There is no cap since 6 October (runner :2151). | a person; in an experiment only an orchestrator, which may read the runner | no | new |
| bench/round_budget.py:62-64 | "convergence ... gate's thresholds (0.30 soft, 0.45 hard)" | Those 2 numbers belong to 1 stage of the state rule; the curve's threshold is 0.41. Ambiguous rather than wrong. | nobody but a reader of the code | no | new |
| bench/tools/run_simulated_experiment.py:877-878<br>bench/tools/run_simulated_experiment.py:909-911<br>bench/tools/run_simulated_experiment.py:361 | "the ... dataclass default is 2."<br>"not in the dataclass default, which ... stays at 2"<br>"rungs beyond the 2nd" | The default is 0 = the whole ladder since 6 October (runner :2151), for the paid runs too. | nobody but a reader of the code | no | new |
| bench/tools/run_simulated_experiment.py:862-863 | "reference_runner_v3.py:2308" | The setting stands at :2554 now. | nobody but a reader of the code | no | new |
| hooks/material_impact_gate.py:522-528 | "START of B20" | B20 took place on 25/26 December. Printed to the session at every refusal. A hook: only on the owner's word. | a person or the session that prepares a run; no model in an experiment | no | new |
| docs/REPRODUCING.md:153-154 | "(9,097 lines)" | 24,572 lines. | a person | no | new |
| resources/ONBOARDING.md:2841 | "9,097 lines" | 24,572 lines. | a person | no | new |
| resources/ONBOARDING.md:2926-2929 | "CC and CX carry the founder's cognitive methodology directives (CLAUDE.md) into all conditions." | No reviewer loads either CLAUDE.md since 31 August (`--setting-sources ""`, bench/experiment_11_orchestrator.py:1600-1617). | a person | no | new |
| resources/ONBOARDING.md:2994 | "OUTSTANDING_QUEUE_to_BR2.md ... the live work queue" | Superseded on 21 September by the master task list. | a person or the session that prepares a run; no model in an experiment | no | new |
| resources/ONBOARDING.md:315 | "v1.8" | v2.0 since 26 November. | a person or the session that prepares a run; no model in an experiment | no | new |
| docs/ARCHITECTURE.md:21<br>docs/ARCHITECTURE.md:289-290 | "9,097 lines"<br>"evaluates all 5 conditions ... primary + stall detector both run" | 24,572 lines; the state rule and the curve rule must agree. | a person | no | new |
| docs/GLOSSARY.md:292<br>docs/GLOSSARY.md:626<br>docs/GLOSSARY.md:1029-1034 | "Primary termination mechanism. ... all five conditions"<br>"terminate (gamma at least 0.45, fires STALL_CONVERGED)"<br>"It converges only on the CONJUNCTION of" | None of the 3 entries says that both rules must agree; the stall detector ends no run by default (runner :2033). | a person | no | new |
| docs/GLOSSARY.md:532 | "reference_runner_v3.py:1562" | The number stands at :1745 now. | a person | no | new |
| docs/GLOSSARY.md:677-678 | "once fold-fixes-back moves to the close of a run" | It moved there on 17 October. | a person | no | new |
| docs/GLOSSARY.md:717 | "the ladder currently demotes only" | The order is measured in the run's first round and goes both ways (bench/routing.py:576-625). | a person | no | new |
| docs/GLOSSARY.md:856-859 | "the composer prunes optional content until it is under" | Cutting by budget is off by default since October (runner :2267). | a person | no | new |
| docs/GLOSSARY.md:870-874 | "Tracked as task B8" | That task was retired on 17 October. | a person | no | new |
| README.md:399 | "honours per-model coherence budgets" | Cutting by budget is off by default since October (runner :2267); 1 of 7 text patterns is missing from the list (`cdsfl`, composer.py:1333, the one the orchestrator run used). | a person | no | new |
| docs/ux/ORCHESTRATOR_ROLE_SPECIFICATION_DERIVED_2026-10-29.md:27 | "gamma_critical >= 0.30" | 0.41, and the state rule must agree. | a person | no | new |
| docs/ux/PROVENANCE_AND_WHAT_IT_SETTLES.md:71 | "entry B20 remains deferred where he placed it" | It took place on 25/26 December. | a person | no | new |
| experimental_notes/RUNWAY_to_BR2_2026-08-18.md:859 | "THE NEXT RUNWAY TASK" | STAGE 0, written later in the same file (:990), 'comes before every other runway item'. | a person or the session that prepares a run; no model in an experiment | no | new |
| experimental_notes/CDSFL_Agent_Operational_Plan.md:1812<br>experimental_notes/CDSFL_Agent_Operational_Plan.md:1862<br>experimental_notes/CDSFL_Agent_Operational_Plan.md:1922 | "OUTSTANDING_QUEUE_to_BR2.md ... it is the live queue"<br>"Live work queue is"<br>"The authoritative sequence is" | Superseded on 21 September by the master task list. | a person or the session that prepares a run; no model in an experiment | no | new |
| experimental_notes/CDSFL_Agent_Operational_Plan.md:1843<br>experimental_notes/CDSFL_Agent_Operational_Plan.md:1889<br>experimental_notes/CDSFL_Agent_Operational_Plan.md:1855 | "v1.2"<br>"v1.2"<br>"4922 lines" | Note standard v2.0 since 26 November; the runner has 24,572 lines. | a person or the session that prepares a run; no model in an experiment | no | new |
| experimental_notes/CDSFL_MASTER_TASK_LIST.md:14<br>experimental_notes/CDSFL_MASTER_TASK_LIST.md:1366 | "what is owed is the 2 switches"<br>"what is owed is the 2 switches" | The switches were built and the run took place on 25/26 December (6 rounds, converged). The entry is marked DONE (:1367) and names no run folder. | a person or the session that prepares a run; no model in an experiment | no | new |
| experimental_notes/CDSFL_MASTER_TASK_LIST.md:260 | "RUN THIS BEFORE ANYTHING ELSE IN THIS FILE" | An order of 20 September, overtaken. | a person or the session that prepares a run; no model in an experiment | no | new |
| resources/RECOVERY.md:3887-3895 | "reference_runner_v3/detached_launch/launch_exp ... nothing is running" | The search does not contain the name of the simulated runner's program, so a simulated run is not seen. | a person or the session that prepares a run; no model in an experiment | no | new |
| resources/RECOVERY.md:5703 | "universal.toml" | Its stop values (`max_rounds = 5`, `stop_rule = "counting_plus_verify"`) reach no run and no prompt. | a person or the session that prepares a run; no model in an experiment | no | new |
| resources/NEW_SESSION_HANDOVER.md:3 | "Resume from here immediately; do not wait to be asked." | Written on 4 November, overtaken by the newest block of RECOVERY.md. | a person or the session that prepares a run; no model in an experiment | no | new |
| bench/directives/universal/cdsfl_core_formal.md:5 | "cdsfl_core.txt ... prose only" | The runner loads this formal file. Older than October. | a model in an experiment (every reviewer) | no | new |
| .claude/CLAUDE.md:262-300 | "7 FROZEN CUTS SURVIVE IN LIVE CODE" | Measured on 26 November and repaired since: a search of the named files finds 0 today. | a person or the session that prepares a run; no model in an experiment | yes | new |
| the operator's general rule file (not in this repository):463 | "For CDSFL the live queue is experimental_notes/OUTSTANDING_QUEUE_to_BR2.md" | Superseded on 21 September by the master task list. | a person or the session that prepares a run; no model in an experiment | yes | new |

## Settings files outside the 12 known ones that still hold the older stop values

bench/exp53_configs/53_control_zero_live.json (:23, :28, :47), bench/exp55_configs/55_v3_control.json (:23, :28, :49), bench/exp48_configs/48_chemistry_exam_live.json (:23, :28, :47), bench/exp49_configs/49_engineering_exam_live.json (:23, :28, :47), bench/exp46_configs/46_stage6_locationkey_live.json (:23, :28, :49). Experiment 53 is the first paid leg of bench/arc_sequencer.sh (:227); the operational plan (:1053) has 48 and 49 down for a paid repeat; ONBOARDING sends a person to a paid repeat of 46.

## Read or searched and found right

- README.md (all but :399)
- START_HERE.md
- ARCHIVE.md
- PAPER.md
- docs/CURRENT_STATE.md
- docs/EXPERIMENTAL_RESULTS.md
- docs/BENCH_RUN_1_ANALYSIS.md
- docs/EXTENDED_RATIONALE.md
- FOUNDERS_NOTES.md
- WORKING_DIRECTIVES.md
- PROOF_AND_FALSIFIER_DEFINITION.md
- COGNITIVE_MODE_PROFILES.md
- COMPLIANCE_FRAMEWORK.md
- SPEC_single_model_integration.md
- 11 small README files
- experimental_notes/OUTSTANDING_QUEUE_to_BR2.md (marked as a record as a whole)
- experimental_notes/EXPERIMENT_RUN_LEDGER.md
- bench/directives/universal/cdsfl_operational.md (life of a finding, section 7.1)
- bench/directives/universal/cdsfl_core_formal.md (all but :5)
- bench/directives/universal/hil_interaction_spec_2026-12-09.md
- all other domain texts under bench/directives (22 name a scale; only biology's 3 disagree with the project's list)
- the 44 log and report texts of the runner that name the stop rule (all but the ones in the table)
- bench/tools/orchestrator_sim.py
- bench/tools/sim_dispatch_shim.py
- bench/hil_review_trigger.py
- bench/insect_brain.py
- bench/experiment_11_orchestrator.py
- bench/dm/_feedback.py
- bench/cdsfl_registry/engine.py
- bench/detached_launch.sh
- the watch programs
- the free texts of the settings files exp50 to exp56 (nothing beyond the known `_convergence_criteria`)

## What became of them on the same day

**Corrected:** every statement of weight for a paid run but the 2 below, those in `docs/`, `README.md`, `resources/ONBOARDING.md` and
`resources/NEW_SESSION_HANDOVER.md` with the exceptions below, and the 3 oldest pointers in the operational plan. The ones
inside `bench/reference_runner_v3.py` are part of `runner_waiting.patch` in this folder and go in with it. The runway file
is frozen in its first 849 lines, so its corrections stand in a block at its end.

**Left, of weight, read by every reviewer:** the severity line (`bench/reference_runner_v3.py:20819`,
`bench/runner_core.py:471`), which belongs to the severity work of STAGE 0, and the line about MERGE verdicts in the advice
for the last 3 rounds (`bench/dm/_round_context.py:142`). Both stand on the ticket for this table.

**Left, small, on the same ticket:**

- `docs/ux/ORCHESTRATOR_ROLE_SPECIFICATION_DERIVED_2026-10-29.md:27`, `docs/ux/PROVENANCE_AND_WHAT_IT_SETTLES.md:71`
- `resources/ONBOARDING.md:315` (the number of the note standard; 2 tests hold the old text)
- `experimental_notes/CDSFL_Agent_Operational_Plan.md:1027, :1812, :1843, :1855, :1862, :1889, :1922`
- `experimental_notes/CDSFL_MASTER_TASK_LIST.md:14, :260, :1366`; `resources/RECOVERY.md:3608, :3887, :5703`
- comments in `bench/ordinal_gate.py:42`, `bench/routing.py:78`, `bench/round_budget.py:62`, `bench/dm/_round_context.py:5`,
  the start of the simulated runs at `:361, :862, :877, :909`, `bench/directives/universal/cdsfl_core_formal.md:5`, and in
  the runner at `:2096, :2263, :2550, :11519`
- the text of a live gate, `hooks/material_impact_gate.py:523`
- the 2 rule files and `experimental_notes/THE_STANDING_GOAL.md:85`, which only the founder may change

Written under CDSFL note standard v2.0 (26 November 2026).
