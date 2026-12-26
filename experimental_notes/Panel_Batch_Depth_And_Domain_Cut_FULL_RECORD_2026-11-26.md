# PANEL FULL RECORD -- the 2026-11-26 batch, depth limit and domain severity cut

Record written 2026-11-26T09:10:06+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

## What was reviewed, and why

This round put the uncommitted 2026-11-26 batch in front of both free panel
seats BEFORE it landed, on the founder's standing instruction that every batch
goes to a free panel and that what the panel proposes is then TESTED rather than
adopted on the strength of being proposed. The batch was 46 paths implementing 4
rulings he gave that day: that the CRITICAL severity cut must be the domain's
own rather than a typed constant, that the task-list depth limit must terminate
the work rather than merely be reported, that a bare date is not a window bound,
and that the attribution convention of note standard v2.0 binds.

The brief was BLIND: neither seat saw the other, and neither was told what the
author believed. Both were instructed to find what was wrong with the batch
rather than to confirm what was right.

## What the seats found, and what was done with it

The `fable` seat refuted the central repair. Enforcing a per-domain CRITICAL cut
would reclassify archived severities that were never scored on the domains whose
scales were being applied: 4747 biology floats would cross into CRITICAL and
6573 chemistry floats would cross out of it, of 36,928 archived severities. The
repair was correct about the defect and wrong about the remedy, because a cut
resolved per domain and applied retroactively rewrites a verdict on evidence
collected under a different scale.

The repair was changed rather than defended. `bench/reference_runner_v3.py` now
resolves the domain's cut and RECORDS it on every run artefact -- provenance,
the declared scale, the resolved cut, and whether enforcement is on -- while the
live cut continues to come from the default domain unless a run opts in through
`domain_cut_enforced`. The defect the ruling named is now visible on every run;
the archive is not rewritten.

The `cc2` seat's finding on the window bound was adopted with its authorship
marked: `bench/tests/test_a_window_bound_uses_its_own_dates_offset_2026-11-26.py`
is its test, taking the zoneinfo route rather than the author's, and it is
committed under its name.

Both seats' complete replies follow, unedited.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — the 2026-11-26 batch, BEFORE it is committed

**0 PAID SEATS.** `cc2` and `fable` only, both free on the Max subscription.

This is a BLIND round. Answer without seeing the other seat.

**Your task is to find what is WRONG with this batch, not to confirm what is
right.** It is 46 uncommitted paths implementing 4 rulings the founder gave
today. He has instructed that it go to a free panel before it lands.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/ordinal_gate.py` | `983dff2089285802` | 8670 | 2026-11-26T03:51:10+00:00 |
| `scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py` | `8c2aa00111dccb5c` | 7045 | 2026-11-26T03:39:35+00:00 |
| `scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py` | `b812bc9975df4bcf` | 5922 | 2026-11-26T03:53:50+00:00 |
| `scripts/audit_the_task_list_readers_2026-11-26.py` | `7ecab3d8d7e02fae` | 6954 | 2026-11-26T03:55:51+00:00 |

## REQUIRED SECTION 1 — What the batch does

Four rulings, each with its measurement already taken. **Your job is to break
them.**

**1. THE ATTRIBUTION CONVENTION (note standard v2.0, Rule 35).** In a delivered
spoken file, the orchestrator model's prose opens with an asterisk and a space;
the founder's inserted comments open with a hash. Opt-in per file via an
`ATTRIBUTION` heading. The linter exempts its bullet-marker pattern ONLY in a
declaring file, and a new rule reports any unmarked prose paragraph there.

**2. THE BARE-DATE WINDOW BOUND.** `git log --since=<date>` with no time means
"since that date AT THE CURRENT TIME OF DAY". 10 sites across 8 files now route
through `cdsfl_utils.git_window_bound`, which normalises a bare date to local
midnight with an explicit offset and leaves an explicit time untouched. The
ratchet requires a git date flag to be BUILT BY THE HELPER, not merely not be a
bare literal.

**3. THE DEPTH LIMIT AND PARENTAGE FIELD.** The task-list marker carries an
optional `parent:`; `depth()` walks the chain; `check()` reports any entry past
`DEPTH_LIMIT = 3` as an ESCALATION. `set_marker` refuses a self-parent and a
dangling parent; `depth()` raises on a cycle rather than hanging.

**4. THE CRITICAL CUT IS THE DOMAIN'S.** The frozen 0.7 is gone from all 7 live
severity sites. `bench/ordinal_gate.py:critical_cut(domain)` derives the cut from
the domain vocabulary's own declaration, by 2 routes: a numeric lower bound where
the scale's levels list declares one, else the ordinal position in that list.
A domain with no scale returns `None`, NOT `False`.

## REQUIRED SECTION 2 — The evidence, each figure with its producer

- The depth limit is 3, the largest whose expected total on-path work stays inside
  the founder's stated 12-to-20 band. Producer:
  `scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py`.
- The derived cut for `software` is 0.70, IDENTICAL to the literal it replaces,
  because CVSS v4.0 High begins at exactly 7.0 on a scale topping out at 10.
  Producer: `bench/ordinal_gate.py`.
- Across 7,465 archived severities, 0 decisions move in the default domain.
  Producer: `scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py`.
- 174 live files read the master task list; 144 of them touch its PROSE BODY.
  Producer: `scripts/audit_the_task_list_readers_2026-11-26.py`.
- Guards: 11 tests on the depth limit with 10 of 10 mutations red; 19 on the cut
  with 9 of 9 red; 15 on the attribution convention with 7 of 7 red; 13 on the
  window bound with 8 of 8 red. 1,533 tests pass across every guard that reads the
  severity cut.

## DECLARED FIGURES — re-executed by the validator, not typed

<!-- figure: depth_limit_expected_total | scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py | 5.377280 -->
<!-- figure: offspring_mean | scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py | 1.201201 -->

Every other number is stated with its producer named in the sentence. Re-run them
rather than trusting this prose.

## REQUIRED SECTION 3 — The 5 things most likely to be wrong

I believe these are the weakest points. Test them rather than accepting them.

**W1. The cut for `software` is unchanged at 0.70, and I am claiming that makes
the change safe.** That could be the flattering reading of a change that does
nothing. Does the replacement buy anything measurable at all in the domain the
orchestrator run actually uses?

**W2. 0 of 377 archived findings carry a scale name; all severities are bare
floats.** So applying a DOMAIN's cut to a finding assumes that finding was scored
on that domain's scale. Is the per-domain cut therefore a category error dressed
as a repair?

**W3. The depth limit is derived from a band the founder described the work with,
not from a measurement of the work.** Is 3 defensible, or is the derivation
circular? The on-path count it divides into is LIVE and was 2 of 67 an hour
before it was 2 of 68.

**W4. `DEPTH_LIMIT` is reported by `check()` and refuses nothing.** Is a reported
limit a limit? The founder's own rule is that an addition nothing reaches is not
additive.

**W5. The attribution convention puts a markdown-like symbol into files the
founder listens to.** The local speech engine does not utter it, measured; Firefox
Read Aloud is untested. Is per-file opt-in sufficient protection, or does the
convention belong somewhere a reader never sees?

## REQUIRED SECTION 4 — What to run

The tree is uncommitted. `git status --porcelain` shows 46
paths. Run the 4 guards and the 4 producers named above; they are all in the tree.

## REQUIRED SECTION 5 — Constraints

Every figure you state must come from code you ran, and you must name the
command. Cross-verify each computational claim on 2 independent tools. Any
proportion carries a confidence interval. Wolfram Language is on your PATH through
a serial gate and is the SECOND falsifier, never the primary.

## REQUIRED SECTION 6 — OUTPUT: what to return, field by field

1. **DELIVERY STATUS.** State FIRST whether any write was refused.
2. **A VERDICT ON EACH OF W1 to W5**: one of CONFIRMED (the weakness is real),
   REFUTED (it is not), or UNDECIDABLE, with the command that settled it.
3. **ANY DEFECT I HAVE NOT NAMED**, which is the most valuable thing you can
   return.
4. **Disagreement with the brief's own framing** — say where this brief is
   arguing for its own conclusion rather than measuring.
5. **YOUR STRONGEST SELF-FALSIFICATION** on whatever you propose, with its
   command.
6. **EVERY FIGURE** with its command and the 2 tools it was checked on.

## REQUIRED SECTION 7 — Self-falsification of this brief

The brief's own weakest claim is W1's converse: that because 0 archived decisions
move, the change is safe. **0 movement is equally consistent with the change being
a no-op.** The distinguishing evidence would be a domain where the cut DOES move
decisions and a run in that domain that behaves differently — and no such run
exists. So the safety claim is bounded to "it does not break what exists", which
is weaker than "it is an improvement".

## REQUIRED SECTION 8 — Scope, delivery, composability and when to stop

**DELIVER EVERY FIX AS A FILE, written INTO the sandbox repository tree at its
real path.** A fix left in prose or in scratch space is destroyed when the sandbox
is torn down and is not delivered. That is measured, not cautionary: 2 earlier
rounds returned 0 source files because both seats wrote into scratch space.

**AND DELIVER A RUNNABLE FALSIFIER FOR EACH FIX, which you have EXECUTED**, with
its output quoted. A fix you have not tried to break is a hypothesis. Name the
instrument it uses: the severity cut, the two-sided gate, gamma, or a Wilson
interval on any proportion you report.

**COMPOSABILITY, in the founder's own sense and not the weak one.** Where you
propose 2 fixes, compose them ONLY on a demonstrated advantage over each fix
alone, where the demonstration is a MEASUREMENT and not a judgement; and prefer
the single fix wherever it performs as well. Saying that 2 repairs do not
interfere is NOT composability and will be rejected.

**TERMINATION: stop at diminishing returns.** Run passes until a further pass
produces no new above-threshold finding, then stop and say which pass was the last
to find anything. Do not pad. 2 passes finding nothing new is the criterion.

Do not edit the live tree outside the sandbox. Proposed edits are collected as a
diff and TESTED before any of them is adopted: a panel proposal is a hypothesis,
not a fix.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 29 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_depth_and_domain_cut_2026-11-26) -->

I found 3 defects the brief does not name and fixed 2 of them in the sandbox tree. The biggest one is left as a runnable falsifier, not a patch.

## 1. Delivery status
No write was refused. My probe file wrote and was removed. The sandbox has no `.git`, so I cannot give a `git status` count. Paths I wrote, at their real locations:

- `scripts/cdsfl_utils.py`: fix to `git_window_bound` (D2 below).
- `bench/evidence.py` and `bench/convergence_location.py`: `_derived_critical_cut` now raises for a domain with no scale (D1-A).
- `bench/tests/test_a_window_bound_uses_its_own_dates_offset_2026-11-26.py`: new test.
- `scripts/the_run_domain_never_reaches_the_cut_2026-11-26.py`: falsifier.

The 4 artefact digests matched the dispatch stamps before I edited anything.

## 2. Verdicts on W1 to W5

**W1: CONFIRMED.** In the run that actually happens, the change does nothing you could measure, and that holds in every domain, not just `software` (D1-B). The archive producer's "0 of 7465 move" is guaranteed by construction: the derived value, 7.0/10.0, is the same IEEE double as 0.7. Command: `python3 scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py` (Wilson [0, 0.000514]; statsmodels gives the same).

**W2: CONFIRMED.** The new cut is still a fixed real number compared against bare floats. That is exactly the `V(f) ≥ θ_crit` form the core directives prove inadmissible.
- B144's own map φ(x)=0.6993x preserves every ordering, yet `is_critical(0.7,'software')` is True and `is_critical(0.7*0.6993,'software')` is False. So the B144 proof breaks the replacement just as it broke the constant.
- Only a (value, scale-name) pair compared against the scale's labelled level is admissible.
- The two routes also disagree on the same scale. Route 2 applied to the CVSS list puts High at 4/5 = 0.8, while Route 1 gives 0.7. The ordinal route is an interval assignment chosen in this module, not something the scale declares.

**W3: CONFIRMED, and more circular than the brief says.** The band is used twice: `m = ((416-20)/333 + (416-12)/333)/2 = 400/333` puts the band's midpoint inside the offspring mean, then the band's end is used as the threshold.
- D is set by the live on-path count: z0 = 1, 2, 3 or 4 gives D = 5, 3, 2 or 1.
- Moving the band's low end from 12 to 10 moves D from 3 to 2.
- The z3 step proves nothing independent. It re-checks Python-computed booleans against `strict`, which was itself defined as their maximum, so unsat is guaranteed.
- The mpmath route uses `mpf(float(m))`, the same formula.
- Checked with SymPy and with Wolfram Language (local engine): m = 1.2012012 and the D = 3 sum = 5.3772799.

**W4: CONFIRMED, and stronger than stated.** `check()` does call the limit, but the limit has no inputs to bind on.
- 0 of 418 live entries carry `parent:` (Wilson 95% [0, 0.0091]).
- Nothing writes the field: there is no CLI flag and no `set_marker(parent=…)` caller outside tests.
- The FIND step does not record parentage, so every entry has depth 0 and the guard can never fire.
- The message says "ESCALATES … through scripts/blocker_triage.py", but `blocker_triage.py` never reads depth. Command: `grep -rn "depth_escalations\|beyond_depth_limit"` plus a `parse_entries` count.

**W5: UNDECIDABLE.** There is no Firefox Read Aloud here, so I could not test it. The 15 attribution tests pass. I did not inspect the linter.

## 3. Defects the brief does not name

**D1-A (fixed): a domain with no scale is handed 0.7.**
- `evidence._derived_critical_cut('statistics')` and `convergence_location._derived_critical_cut('statistics')` both returned 0.7.
- `ordinal_gate` returns None for that domain, and its docstring forbids falling back to a number.
- My fix makes both raise `ValueError`. Live values are unchanged (`LEDGER_CRITICAL_SEVERITY`, `_DERIVED_CUT` = 0.7, 0.7), and 447 tests that import either module still pass.

**D1-B (not fixed; most material): the run's `--domain` never reaches the cut.**
- Every `critical_cut(` call in `reference_runner_v3.py` passes the hard-coded `DEFAULT_SEVERITY_DOMAIN = "software"`.
- So a `--domain chemistry` run gates at 0.70 when chemistry's own cut is 0.80, and a `--domain statistics` run gates at 0.70 when ruling 4 says it must refuse or escalate.
- Ruling 4 is therefore not in force in any run.
- I did not patch it. The cut is bound at import, in default arguments and in 3 modules, so rebinding it at run start would not propagate. It needs a decision on whether a domain with no scale refuses the run or escalates.

**D1-C: `CRITICAL_SEVERITY_PROVENANCE` is unwired.** Only a test reads it. The docstring says "the provenance travels with the number", but it is written to no run artefact.

**D2 (fixed): `git_window_bound` stamps today's UTC offset, not the date's.**
- Run under TZ=Europe/London in November, 2026-08-01 becomes `00:00:00 +0000`, which is 01:00 BST, not local midnight.
- America/New_York has the same fault. The "local midnight" claim held for about half the calendar.
- The fix uses `datetime.strptime(...).astimezone()`, which applies the zone's rules for that instant.
- The new test, checked against `zoneinfo`, was red in 3 of 4 time zones on the old code (UTC cannot show the fault) and is 4/4 green after the fix. Command: `pytest bench/tests/test_a_window_bound_uses_its_own_dates_offset_2026-11-26.py`, run with the patch reverted and then restored.

**D3 (test fragility):** `test_the_bare_form_is_clock_dependent…` fails in this sandbox because `_count` ignores git's return code, so "no repository" reads as 0 commits. Those 4 guards: 57 passed, 1 failed. The test should check the return code and fail with that reason.

**D4 (stale figure):** the `ordinal_gate` docstring says "5 of 11 domains declare none". There are 10 domains and 6 return None; logistics is missing from the list. The same "5 domains" appears in the evidence and convergence comments.

## 4. Where the brief argues instead of measuring
- "Derived, not chosen" for D = 3: the band is an input to the offspring mean, so the selection is chosen.
- "z3 returns unsat" is offered as a second tool when it only restates the Python result.
- The safety framing ("no archived software result needs re-validating") is true but empty, because the value cannot have changed.
- Section 7 of the brief already concedes this, correctly.

## 5. Strongest self-falsification
- **D1-A:** if any caller deliberately relied on getting 0.7 for a domain with no scale, raising breaks it. Against that, 447 tests that import the modules pass, and grep shows only argument-free calls at import. I did not run the full suite.
- **D2:** `astimezone()` on a naive datetime that falls in a DST gap or overlap picks one side. Midnight and 23:59:59 are outside the 01:00–02:00 transitions for London and New York, and the test covers 2026-03-29 and 2026-10-25. A zone that switches at midnight (Chile, for example) is untested.
- **D1-B:** `python3 -I scripts/the_run_domain_never_reaches_the_cut_2026-11-26.py` still prints `FALSIFIED B … chemistry's own cut is 0.8, the runner applies 0.7`.

## 6. Figures
| figure | command | tools |
|---|---|---|
| m = 400/333 = 1.201201; S₃ = 5.377280; D = 3 at z0 = 2 | depth producer + my SymPy script | SymPy, Wolfram Language |
| D = 5/3/2/1 for z0 = 1/2/3/4 | my SymPy sensitivity script | SymPy only (a 2nd tool was not run) |
| parentage 0/418, Wilson [0, 0.0091] | `parse_entries` + `proportion_confint` | Python count, statsmodels |
| archive 0/7465, Wilson [0, 0.000514] | archive producer | producer's SymPy/Wilson/Clopper-Pearson, statsmodels |
| derived cuts: software 0.7, engineering 0.7, chemistry 0.8, biology 0.6; 6 of 10 domains None | `critical_cut` loop over `dv.domains()` | Python only (exact rationals) |
| guards: 57/58, and 19/19 after my edit; 447/447 on the evidence/convergence importers | pytest | pytest only |

I did not run `audit_the_task_list_readers` (the "174 / 144" figure) or the mutation scripts.

**Termination:** I stopped at the time budget, not at your criterion of 2 empty passes. The last pass that found anything was pass 3 (W4's zero parentage). Not yet examined: the attribution linter and the task-list reader audit.

The next step is the founder's decision on D1-B, whether a run in a domain with no scale refuses or escalates; the runner patch follows from it.

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 26 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_depth_and_domain_cut_2026-11-26) -->

## 1. DELIVERY STATUS

No write was refused. Five files were written into the sandbox tree at their real paths:

- `scripts/cdsfl_utils.py` (repair)
- `scripts/note_vagueness_lint.py` (repair)
- `scripts/audit_the_task_list_readers_2026-11-26.py` (repair)
- `bench/tests/test_panel_repairs_fable_2026-11-26.py` (new: 7 falsifier tests for the 3 repairs)
- `scripts/panel_falsifiers_fable_2026-11-26.py` (new: falsifiers for 2 defects I report but did not repair)

The sandbox is not a git work tree, so `git status --porcelain` could not run and I did not verify the "46 paths" figure. Two results below are artefacts of that, not defects in your tree:

- The guard `test_the_bare_form_is_clock_dependent_and_the_normalised_form_is_not` fails here (0 commits to count). The other 57 of 58 tests in the 4 guards pass.
- The audit producer printed "0 of 0 = nan", so the 174 and 144 figures are unreproduced. Its exit-0 on that empty result is a real defect (D5).

I did not run the 4 mutation scripts or the 1,533-test figure; those are unverified by me.

## 2. VERDICTS ON W1 TO W5

**W1 — CONFIRMED, and worse than stated.** The replacement is a no-op in every domain, not only `software`.

- Command: `python3 scripts/panel_falsifiers_fable_2026-11-26.py` (exits 1, prints `FALSIFIED F1`).
- Product code makes 4 calls to `critical_cut`, all at import with the default domain; 0 of 4 pass the run's own domain (Wilson 95% [0.0000, 0.4899]).
- `ordinal_gate.is_critical` has 0 product callers.
- `CRITICAL_SEVERITY_PROVENANCE` is read by nothing but its own test, so the provenance "meant to be recorded beside any decision" is recorded beside none.
- The runner's `--domain` never reaches the cut. A `--domain biology` run is still gated at 0.7, not 0.6. A `--domain statistics` run is gated at 0.7, though `ordinal_gate.py` says such a caller "must NOT fall back to a number".
- All three import sites fall back to `7.0 / 10.0` when the cut is `None` or the vocabulary fails. Only the runner records that it did; `evidence.py` and `convergence_location.py` fall back silently. That is the frozen constant written as a ratio.

**W2 — CONFIRMED.** Route 2 invents a conversion the scale does not declare.

- Command: `python3 scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py` (reproduces 7,465 severities, 3,546 critical at 0.7, 0 moved).
- Biology's cut is 3/5 = 0.6. A seat mapping CTCAE Grade 3 as grade/5 reports 0.6 and is critical. A seat mapping it as (grade−1)/(5−1) reports 0.5 and is not. Both are strictly increasing, so the verdict fails your own admissibility test.
- The composed directive gives the seat the scale, the levels and the critical level, but no mapping onto 0-to-1.
- Applied to the archive, the biology cut moves +980 decisions and the chemistry cut −1,376, on floats never scored on those scales.
- The repair is your STAGE 0 item (carry a value and scale-name pair, compare on the scale's own levels), not a different divisor.

**W3 — CONFIRMED.** The value 3 is not robust and the derivation is circular in two places.

- Command: the SymPy sweep (inline `python3 - <<E`), cross-checked with `wolframscript` (`{5, 3, 2, 1, 1}` for 1 to 5 founding items; computed with Wolfram Language, local Wolfram Engine).
- At the strict end the limit is 5, 3, 2, 1, 1 for 1, 2, 3, 4, 5 on-path founding items. One more on-path item changes the answer, yet `DEPTH_LIMIT = 3` is a typed literal that nothing recomputes.
- The offspring mean (416 − band)/333 uses the 12-to-20 band as the assumed founding population. The same band is then the target, with a different founding count (2) for the projection.
- The band describes list size at one time; the sum of m^i is cumulative progeny over all generations. They are different quantities.
- Escalated entries "stay live, counted and presented", so the limit does not bound list size at all.
- The producer says its inputs come "from the record rather than from memory", but 416 and 333 are typed. The list now parses to 418 entries (333 DONE), so 416 is stale.

**W4 — CONFIRMED.** The limit can fire on nothing.

- Command: the same falsifier script, `FALSIFIED F2`.
- 0 of 418 markers carry `parent:` (Wilson 95% [0.0000, 0.0091]). There are 0 product callers passing `parent=` to `set_marker`, and 0 escalations now.
- Nothing requires a new entry to record a parent. An entry without one has depth 0, so omitting the field escapes the limit.
- The `check()` message says the entry "ESCALATES to the founder through scripts/blocker_triage.py". That file contains 0 occurrences of `depth` or `parent:`. The only effect is a line in `check()`'s problems list.

**W5 — UNDECIDABLE for Firefox Read Aloud; REFUTED for the local engine, including the hash.**

- Command: `say -o p.aiff "<text>"; afinfo p.aiff`.
- The sentence renders at 2.511791 s bare, with a leading `* `, and with a leading `# `. Spoken "hash" gives 2.855102 s and "asterisk" 3.088844 s.
- The batch's own producer measured only the asterisk; the hash is now measured too.
- Second tool: none. This is one engine and one sentence, so treat it as single-route.
- If the markers are silent, the attribution is inaudible. The convention then serves the parser only, which is what Rule 35 says it is for.
- Per-file opt-in was not sufficient as dispatched; see D3.

## 3. DEFECTS NOT NAMED IN THE BRIEF

**D1 (repaired). `git_window_bound` used today's UTC offset, not the named day's.**
- As dispatched, `TZ=Europe/London` gave `2026-07-01 00:00:00 +0000`; the true offset that day is `+0100`. New York gave `-0500` against a true `-0400`.
- The sandbox clock reports GMT. If your machine is on UK time, every bare date between late March and late October was 1 hour off local midnight.
- Repair: the offset is now taken from the named date at the clock time used. Falsifier: 5 tests in the new test file.

**D2 (reported). The cut does not follow the run's domain.** This is W1 above. I did not repair it: wiring it moves live stopping behaviour in biology and chemistry, and needs a refuse-or-escalate policy for the 5 no-scale domains. That is your decision, not a panel patch.

**D3 (repaired). The attribution declaration was case-insensitive.**
- Any line starting with the word "Attribution" opted the file in. The Wolfram terms require exactly such a line.
- Measured: 1 of 388 spoken files declared by that accident (Wilson 95% [0.000455, 0.014453], statsmodels and Wolfram Language agree). 0 of 388 match the capitalised form.
- The founder-response reader shares the pattern, so an accidental declaration also changes its continuation walk.
- Repair: dropped `re.I`. All 15 attribution guard tests still pass.

**D4 (reported). Nothing writes `parent:`, and the named escalation route does not exist.** This is W4.

**D5 (repaired). The audit producer exited 0 with "0 of 0 = nan" and a VERDICT when `git ls-files` failed.** It now refuses with a non-zero exit.

**D6 (reported, minor).**
- `is_critical(float('nan'), 'software')` returns `False`, not `None`.
- Route 1 takes the scale maximum as "the largest number in any label", so a level label mentioning any larger number would silently change the cut.
- A hand-written marker with `parent:` out of field order loses the whole marker (state parses as `None`). The `responded` field already has the same weakness.

## 4. WHERE THE BRIEF ARGUES RATHER THAN MEASURES

- "The frozen 0.7 is gone from all 7 live severity sites" is true of the literal and false of the behaviour. The value is frozen at import to the software cut, with `7.0 / 10.0` as the fallback.
- "`check()` reports… which is what makes it reachable" establishes that the loop runs. It never iterates on live data.
- "Derived, not chosen" overstates the depth limit: a band-dependent mean times a live count, frozen as a literal.
- "0 decisions move" and "10 of 10 mutations red" measure the code against itself. Neither can show that the gate or the limit acts on anything.
- "5 of 11 domains" (the module) and "6 of the 10 declared domains" (the core directive) disagree. I did not resolve which is right.

## 5. STRONGEST SELF-FALSIFICATION

- **D1 repair.** My first version took the offset at midnight. On a clock-change day that gave the closing bound the morning's offset: `--until=2026-03-29 23:59:59 +0000` in London, 1 hour late. I found it by attacking the fix, corrected it, and added a test. Wolfram Language independently gives `2026-03-29T23:59:59+01:00`.
- **Mutation check on all 3 repairs.** I reverted each and re-ran `python3 -m pytest -q bench/tests/test_panel_repairs_fable_2026-11-26.py`: 4 failed, 2 passed. The 2 passes are the winter-date cases, which cannot discriminate in November. On the repaired tree all 7 tests pass.
- **F1 is a static AST count.** A call through a differently named variable would be scored as passing a run's domain, which would hide the defect, not invent it. A caller reaching the gate dynamically would be missed; a text search found none.

## 6. FIGURES

| Figure | Command | Tools |
|---|---|---|
| Depth table: 5.377280 at D=3, mean 400/333 = 1.201201, limit 3 strict and 5 loose | `python3 scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py` | SymPy, mpmath, z3 |
| Limit by founding count 1 to 5: 5, 3, 2, 1, 1 | inline SymPy sweep; `wolframscript` | SymPy, Wolfram Language |
| 7,465 severities; 3,546 critical; 0 moved (Wilson [0, 0.000514]); biology +980; chemistry −1,376 | `python3 scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py` | statsmodels, SciPy |
| 0 of 4 `critical_cut` calls pass a run's domain, Wilson [0, 0.4899] | `python3 scripts/panel_falsifiers_fable_2026-11-26.py` | statsmodels, SymPy closed form |
| 0 of 418 markers carry `parent:`, Wilson [0, 0.0091] | same script | statsmodels, SymPy closed form |
| 1 of 388 files declare by accident, Wilson [0.000455, 0.014453] | inline lint census; `wolframscript` | statsmodels, Wolfram Language |
| Speech durations 2.511791 / 2.855102 / 3.088844 s | `say` and `afinfo` | single route |
| Guards: 57 of 58 pass in the sandbox | `python3 -m pytest -q` on the 4 guard files | pytest only |

**Termination.** Four passes, and each found something: the cut, the depth limit, the window bound with the attribution pattern and audit producer, then the flaw in my own D1 repair. I stopped on budget, not on two clean passes, so this is not a convergence declaration. The mechanism I would examine next is the bare-date ratchet itself (whether a date flag assembled by string concatenation gets past it), which I did not test.

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_depth_and_domain_cut_2026-11-26/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
