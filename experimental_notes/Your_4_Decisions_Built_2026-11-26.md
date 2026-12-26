# The 4 decisions of 26 November, built

26 November 2026, Greenwich Mean Time.

## Attribution

The spoken companion marks authorship inline: `* ` for the orchestrator model's prose, `#` for the founder's comments, per Rule 35 of note standard v2.0. This rendering uses headings and tables instead.

## Summary

All 4 decisions he returned are acted on: **3 built, tested and mutation-verified; the 4th audited and deliberately not done**, for a reason the audit itself produced rather than a wait for him. **6 of his 20 verdicts closed. Nothing committed** — 1 batch, per his commit ruling.

| # | decision | state | evidence |
|---|---|---|---|
| 1 | asterisk convention | **settled by him** | already enforced; 15 tests, 7 of 7 mutations red |
| 2 | depth limit + parentage | **BUILT** | 11 tests, **10 of 10** mutations red |
| 3 | replace the frozen cut | **BUILT** | 19 tests, **9 of 9** mutations red; **0 of 7,465** archived decisions move |
| 4 | shrink the task list | **AUDITED, not done** | 174 readers found; **144 of 174** touch prose |

## Decision 2 — the depth limit, derived not chosen

Each entry can now record the entry whose working produced it; a depth follows; an entry deeper than the limit **escalates** through the existing triage route rather than being worked. Nothing is closed or deleted by exceeding it.

**The limit is 3.** It is the largest depth whose expected total on-path work — **10.7546 items from the 2 live on-path founders** — stays inside the strict end of the only numeric band he has given for list size, 12 to 20. z3 returns **unsat** for any larger D at that end. The loose end would admit 5; the strict end was taken because overshooting is the failure the limit exists to stop. Producer: `scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py`.

**Why a depth limit rather than more scoping:** a truncated process has a finite expected total for *every* offspring mean, where scoping only helps if the mean happens to be low.

| D | expected total per founder | finite at m = 50? |
|---|---|---|
| 1 | 2.201201 | yes |
| 2 | 3.644086 | yes |
| 3 | **5.377280** | yes, 127551 |

Cross-checked on SymPy (closed form `m³+m²+m+1`) and z3 (`unsat` for the total being non-positive or non-monotone in `m`).

**Additive, verified not assumed:** all 418 existing markers carry no parent and all 418 still parse, because the field is optional in exactly the shape the existing `responded:` field uses. The list stays coherent at 418 entries, 0 problems.

**3 refusals make the walk safe:** a self-parent, a dangling parent, and — the one neither refusal can catch while each edit is made separately — a **longer cycle**, which raises rather than returning a number. That matters because `hooks/task_list_pulse.py` imports this module every turn, and a hang there is worse than any wrong answer.

Wired into `check()`, which already runs on every board and every turn — so no new surface and no hook edit. *The first mutation run showed 9 of 10; the green one was a defect in my mutation, which removed a message tail while the asserted word sits earlier.*

## Decision 3 — the cut is the domain's

The frozen number is gone from **all 7** live severity sites: the runner's constant, the evidence ledger, 5 defaulted parameters in `convergence_location.py`, and a bare `sev >= 0.7` that **refuted B191's own claim** that no bare literals remained.

| domain | scale | critical level | derived cut |
|---|---|---|---|
| software / cs_software / code | CVSS v4.0 | High, begins at 7.0 of 10 | **0.70** |
| engineering | AIAG-VDA FMEA 1–10 | 7 | 0.70 |
| biology | CTCAE, 5 grades | Grade 3 | 0.60 |
| chemistry | GHS, 5 categories, **inverted** | Category 2, position 4 of 5 | 0.80 |
| statistics, physics, mathematics, information_science, cross_domain | none, with a reason | — | **no cut** |

**The inversion needs no special case:** GHS's own declaration lists its least-severe category first, so the ordinal position is correct by construction. A higher-is-worse assumption would have put the cut 2 bands too loose.

**`None` is not `False`.** A caller reading no-cut as not-critical converges having decided nothing — the vacuous convergence already measured here. The guard asserts the third outcome exists and is distinguishable; the mutation making it `False` goes red.

**The root of the confusion, now named in the code:** the frozen 0.7 *is* CVSS High (7.0) divided by 10, applied to every domain whether or not it uses CVSS. Exactly right for software, arbitrary everywhere else.

**Archive impact, measured before trusting it:** across 7,465 archived severities, **0 decisions move** in the default domain, Wilson [0.000000, 0.000514], Clopper-Pearson [0.000000, 0.000494], agreeing to 1.08e-19. Biology would make **+980** critical and chemistry **−1,376** — evidence the per-domain cut discriminates rather than renaming a constant.

**Stated limit:** 0 of 377 archived findings carry a scale name; every severity is a bare float. Applying a domain's cut assumes the finding was scored on that scale. The directive now tells each seat its scale and level; nothing checks the reply used them. **That gap is his new runway item.**

## His new runway item

Recorded as the runway's first stage, gated on this batch landing **and** the orchestrator experiment completing, bundled with the remaining specialist-cell build-outs as he directed. **The bundle is not arbitrary:** the 3 outstanding cells are physics, chemistry and biology — 3 of the 4 domains whose critical level is absent or a named rank. That overlap is measured; **dominance of the bundle over either half alone is not measured and is not claimed.**

It sits physically at the foot of the runway file because that file's opening is byte-frozen by a guard — the same reason his own ordering block sits there.

## Decision 4 — why the audit refused the shrink tonight

| count | source |
|---|---|
| **47** | B256's own claim |
| 110–165 | reported to him on 25 November |
| **174** | measured: 2 hooks, 66 guards, 106 producers |

So B256 understated by **3.7x** and my own range still understates by between about 1.06 and 1.58.

**144 of 174 touch the prose body** — 0.827586, Wilson [0.764544, 0.876476], Clopper-Pearson [0.763109, 0.880547]. Only 15 read the heading and marker alone.

**The design the audit selects is not deletion:** reduce each settled entry to heading plus marker, prose to the dated archive already generated. Every entry still parses, all 418 markers stay, and the prose stays citable in a tracked file.

**What the audit cannot settle, and is why it is not done tonight:** a reader that word-searches the file finds fewer hits and **does not fail**. Only executing all 144 before and after shows that — board-scale. Stacking it on an already-large uncommitted changeset would produce a refusal attributable to neither change. **Sequenced as its own batch: a judgement, under his standing goal, not a wait for him.** Filed as `wr:fc7f3d2b58bc`.

## Still open

**14 of 20.** The status vocabulary and store consolidation, both answered by the joint round and owed an implementation plus a test; the shrink; and the orchestrator experiment, now unblocked on the severity side.

The panel's 2 further findings are filed and unbuilt: `workable()` counts questions, statements and discussions as work (**36 of 167**), and the task list and ticket store name different on-path sets (**2 against 15**), which must reconcile to 1 predicate before any scoped stop means anything.

## CORRECTION, ADDED 05:40 GMT THE SAME MORNING, AFTER A SECOND FREE PANEL ROUND

* 2 claims above were refuted by the panel and are withdrawn here rather than quietly edited out, because the superseded wording is what a reader who saw the earlier version will remember.

* FIRST, THE DEPTH LIMIT IS NOT DERIVED. The paragraph above says the limit of 3 is derived rather than chosen, and that a constraint solver returns unsatisfiable for any larger depth. Both halves fail. The value moves with the number of starting items: at the band's strict end it would be 6 with 1 starting item, 3 with 2, 2 with 3, and 1 with either 4 or 5. So 1 extra starting item changes the answer, while 3 sits in the code as a typed figure that nothing recomputes. And the solver step proved nothing at all, because it was handed conclusions already worked out in ordinary code and then asked whether any depth could exceed the largest of those same conclusions. The answer could only ever be no. The step now builds the arithmetic in exact fractions and lets the solver do the work, where it could disagree and does not. The value 3 is kept, but it is corroborated at the present count rather than derived once and for all, and a test now executes the producing script and fails if the typed figure and the derived one ever diverge.

* SECOND, THE DEPTH LIMIT COULD NOT FIRE ON ANYTHING WHEN THAT PARAGRAPH WAS WRITTEN. 0 of 418 task entries recorded a parent, every depth was therefore 0, and no command existed to record a parent. A limit nothing can feed is the exact failure the project's additive standard names, and the record holds 11 earlier defects of that shape. A set-parent command now writes the chain and refuses a self-reference, an unknown parent and a cycle, and a chain of 5 entries built through that command alone fires the limit at depth 4.

* THIRD, THE ARCHIVE FIGURES FOR THE DOMAIN CUT ARE SUPERSEDED AND THE CONCLUSION DRAWN FROM THEM IS REVERSED. The paragraph above gives 980 more critical findings for biology and 1,376 fewer for chemistry over 7,465 archived severity scores, and reads them as evidence that the per-domain boundary genuinely discriminates. Measured over the full archive of 36,928 scores the figures are 4,747 more and 6,573 fewer. More importantly, the discrimination is not valid. None of those scores was produced on a chemical or clinical scale, and the same clinical grade converts to either 0.600 or 0.500 under 2 conversions that both preserve the ordering, with the biology boundary of 0.6 falling between them. So a domain boundary cannot be compared against a plain number at all. The boundary is now resolved from each run's own domain and recorded in the run result, and acting on it is switched off until findings carry both a value and the name of the scale it was measured on, which is the item placed at the front of the remaining runway.

* The claim that 0 decisions move in the default domain stands unchanged and was never in doubt. It is the only one of these figures that describes what the gate actually does today.

Written under CDSFL note standard v2.0 (26 November 2026).
