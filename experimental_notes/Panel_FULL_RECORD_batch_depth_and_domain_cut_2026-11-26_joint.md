# The joint panel round on the depth limit and the domain cut

Record written 2026-11-27T01:19:37+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

WHAT WAS REVIEWED, AND WHY THIS ROUND WAS ON THE CRITICAL PATH. The joint half of the blind round on the recursion depth limit and the domain severity cut. The batch panel for the naming-run triage had been refused by the dispatcher because this round still owed its joint half, and the subject of that debt, the depth limit and the domain cut, sat inside the very change set awaiting commit. So the debt was not beside the work, it was in front of it. The brief was built to the locked template, carries both blind replies verbatim as the jointness detector requires, and declares 6 figures the validator re-executes. The validator refused it twice before it went out, once for 3 missing required sections and once because a producer printed a figure with a unit glued to the digits, so a figure declared as a number could not be matched against its own output.

THE FINDING NEITHER BLIND REPLY NOR THE ASSISTANT HAD SEEN. cc2 reported that the domain-cut enforcement switch was a dead switch. The wiring function read the flag by attribute lookup with a default of False, and the run artefact recorded a field named for it, but the configuration dataclass carried no such field across its 101 fields and the launcher carried no flag, so the only thing that had ever set it was a test double. An opt-in that cannot be opted into is the addition-nothing-reaches half of the project's additive standard, and the brief itself had described enforcement as off by default, which implies a way to turn it on that did not exist.

REPRODUCED BEFORE ADOPTION, because a panel proposal is a hypothesis and not a fix. The field was confirmed absent from the dataclass fields, both product readers were confirmed to be attribute lookups that could only ever return False, and the launcher's help output was confirmed to print no such flag. All 3 checks agreed with the seat.

THE OTHER SEAT'S FINDING, WHICH DECIDED THE DEFAULT. fable measured that enforcing the domain cut moves 4747 additional critical calls on biology and 6573 fewer on chemistry across 36,928 archived severities, and that none of those floats was ever scored on a clinical or chemical hazard scale. It then gave the reason the comparison is inadmissible: a grade of 3 out of 5 maps to 0.600 under 1 order-preserving map and 0.500 under another, both strictly increasing, and the biology cut of 0.6 separates them. So a domain level cannot be compared against a bare float until the finding declares which scale and which map produced it. The default therefore stays off, and the guard pins that as hard as it pins the switch's existence.

A SEAT WITHDREW ITS OWN FIX ON THE OTHER SEAT'S EVIDENCE. cc2 stated that its blind fix was an inadmissible comparison and withdrew it. That is the joint round working as designed: a position moved by evidence rather than by deference.

WHAT WAS DONE WITH THE FINDINGS. The switch was made throwable in both directions by 3 insertions, and the guard hardens the seat's own version in 2 places. The seat had restored a mutated module global by calling the wiring function again with a fresh configuration, which is itself a mutation and assumes the default still yields the session's starting value, so the fixture now captures the real value and restores it in teardown. The seat's launcher test only checked that the help output contains the flag, which a flag that parses but is never passed would satisfy, so the parser is now executed and the threading asserted separately with its source-text boundary stated rather than hidden. The record sits in entry B279 of the master task list, and the closing board then required a further repair recorded as B281: adding the field broke a guard 3 modules away that requires every boolean configuration field to carry a reasoned judgement, and the honest judgement forced a real effect record and a detector rather than the cheaper label.

1 ITEM IS GENUINELY THE FOUNDER'S AND IS NOT RESOLVED HERE. cc2 disagreed with the brief's framing in terms the assistant accepts. The brief had called the fallback for a domain declaring no severity scale a third answer that needs no decision, and the seat answered that it is a decision: an undeclared domain gates at a default level with a label, and that decision was taken by the assistant. It costs nothing today only because enforcement is off and the fallback value equals the default, and the refuse-versus-escalate question returns unchanged the moment anyone enforces on such a domain. The seat's own triage line marks it a specification question. It is recorded against the ticket that carries it and stamped for the founder.

WHAT WAS NOT ADOPTED, AND WHY. 1 seat's additional proposals are left in the harvest, because that seat's substantive reply was lost. Its recorded response is 1,130 characters holding only an addendum although it ran 1,087.9 seconds across 22 tool calls, and its verdicts and triage lines appear nowhere in the round, since the tools log holds call previews only. Its code survives in the proposals diff and in the sandbox harvest, so the work is not gone, but adopting a change whose rationale was not recorded would be taking it on trust. That is a defect in the panel dispatcher rather than in the seat: a final message can replace the substantive reply and the dispatcher records only the last one. It is recorded as a question against the panel dispatcher, and it is the 2nd time this shape has appeared.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — JOINT ROUND on `batch_depth_and_domain_cut_2026-11-26`

This is the JOINT half of the blind round `batch_depth_and_domain_cut_2026-11-26`.
In the blind half each of the 2 free seats answered WITHOUT seeing the other.
Both replies are reproduced BELOW IN FULL, verbatim. Read the other seat's
actual words before you answer.

**Disagreement is INFORMATION and is preserved. There is no compelled
convergence: do NOT move toward the other seat to be agreeable. Change your
position only where its EVIDENCE moves you, and say which evidence did. Where
you still disagree, say so and say what would settle it.**

**0 PAID SEATS.** `cc2` and `fable` only, both free on the Max subscription.

## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. If an
artefact has changed since, a seat's reading of it was correct against the state
below. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/reference_runner_v3.py` | `a3d17880544342cf` | 1290717 | 2026-11-26T04:44:25+00:00 |
| `bench/ordinal_gate.py` | `593f3eb29a0d683f` | 10093 | 2026-11-26T05:04:57+00:00 |
| `bench/evidence.py` | `4fc68ae431ce6f34` | 52925 | 2026-11-26T04:34:10+00:00 |
| `bench/convergence_location.py` | `2ed6bc3e965a082a` | 68793 | 2026-11-26T04:34:10+00:00 |
| `scripts/cdsfl_utils.py` | `85ed63be9fc3b6a9` | 54396 | 2026-11-26T04:35:50+00:00 |
| `scripts/note_vagueness_lint.py` | `f957736fe1ddabe0` | 107774 | 2026-11-26T05:04:51+00:00 |
| `scripts/audit_the_task_list_readers_2026-11-26.py` | `5c8e1af430cfb9f8` | 8340 | 2026-11-26T05:05:03+00:00 |
| `scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py` | `36e74ec2a61445f5` | 10465 | 2026-11-26T04:58:22+00:00 |
| `scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py` | `b812bc9975df4bcf` | 5922 | 2026-11-26T03:53:50+00:00 |
| `scripts/task_list_markers.py` | `27d7c516e1fd32fa` | 64180 | 2026-11-26T16:23:01+00:00 |

## WHAT HAPPENED AFTER THE BLIND ROUND, AND WHY THIS ROUND IS NOT A FORMALITY

**You agreed on the material finding, independently, from different evidence.**
`cc2` reported it as D1-B and called it the most material thing it found;
`fable` reported it as W1 and D2. Both said the run's `--domain` never reached
the cut, so the founder's ruling that the CRITICAL cut is a domain property was
in force in NO run. Both of you declined to patch it. Both said the same thing
about why: it needs a refuse-or-escalate policy for the domains that declare no
scale, and that is the founder's decision rather than a panel patch.

**It has since been built, and the dilemma you both deferred turned out to have
a third answer that needs no decision at all.** `_resolve_run_cut(domain)` in
`bench/reference_runner_v3.py:10558` resolves the cut from THIS run's domain.
A domain with no declared scale is NOT refused and is NOT escalated: it gets the
CVSS fallback so the run still works -- removing a working `cross_domain` run
would breach the additive standard -- and the third element of the return,
`declared`, is False with a provenance string reading "THE GATE IS NOT
DOMAIN-VALIDATED FOR THIS RUN."

Executed across 7 domains before this brief was written:

```
software         cut=0.7  declared=True
chemistry        cut=0.8  declared=True
biology          cut=0.6  declared=True
engineering      cut=0.7  declared=True
statistics       cut=0.7  declared=False   FALLBACK: declares no severity scale
nonsense_domain  cut=0.7  declared=False   FALLBACK
(empty)          cut=0.7  declared=True    falls back to the default domain
```

**AND YOUR OWN DISAGREEMENT DECIDED THE SHAPE OF IT.** The first version of that
fix assigned the domain cut straight onto the live threshold -- which is what
`cc2` proposed. `fable`, in the same round, showed that doing so moves thousands
of archived decisions on an INVALID basis: over 36,928 archived severities the
biology cut moves +4747 CRITICAL calls and the chemistry cut -6573, and not one
of those floats was ever scored on CTCAE or GHS. So enforcement is now OFF BY
DEFAULT, and the run artefact records 3 fields instead --
`critical_severity_domain_declared`, `critical_severity_domain_cut` and
`critical_severity_domain_cut_enforced` -- so a reader of a result can see the
divergence rather than having it silently applied. `_resolve_run_cut` is reached
from 4 product call sites, not from tests only.

**Your other 5 proposals were adopted and each was re-tested by execution, not
taken on trust:**

| proposal | seat | state now, verified by running it |
|---|---|---|
| `_derived_critical_cut` must raise for a no-scale domain | cc2 D1-A | ADOPTED — both modules raise `ValueError` |
| `git_window_bound` must use the named date's offset | both | ADOPTED — `2026-07-01` gives `+0100` under `TZ=Europe/London` |
| the attribution declaration must be case-sensitive | fable D3 | ADOPTED — `re.I` is gone |
| the audit producer must refuse an empty population | fable D5 | ADOPTED — no longer prints `nan` |
| `is_critical(nan)` must return None, not False | fable D6 | ADOPTED — returns `(None, reason)` naming NaN specifically |

## WHAT THIS ROUND ASKS

**J1. Does the opt-in resolution survive your own objection, or is it a dodge?**
Enforcement is off by default and the divergence is recorded. `cc2`: your fix was
to wire it; does `fable`'s +4747 / -6573 measurement move you? `fable`: your
objection was that the floats were never scored on those scales; does recording
the divergence without enforcing it answer you, or does an unenforced cut mean
the founder's ruling is still not in force?

**J2. Is `declared=False` reachable by any reader who matters?** It is written
into the run artefact at `bench/reference_runner_v3.py:20048`. Attack that: find
a reader that consumes it and acts, or show that nothing does and it is an
addition nothing reaches -- which would be the same defect one level up.

**J3. The depth limit. You both said `DEPTH_LIMIT = 3` is not robust** -- `cc2`
gave D = 5, 3, 2, 1 for 1 to 4 on-path founding items, `fable` gave 5, 3, 2, 1, 1
for 1 to 5, and both said the derivation is circular because the 12-to-20 band is
both an input to the offspring mean and the target. You agree. So state the
smallest change that makes it honest: a derived limit recomputed from the live
count, a declared assumption, or removal. Name the one you would ship and why
the other 2 are worse.

**J4. `fable` measured 416 and 333 as TYPED and 416 as stale** (the list parses to
418, now 422). `cc2` did not report this. `cc2`: confirm or refute it by
execution. If it holds, does it change your W3 verdict?

**J5. What did you BOTH miss?** You each found defects the other did not: `cc2`
found `CRITICAL_SEVERITY_PROVENANCE` unwired and the stale "5 of 11 domains"
figure; `fable` found the case-insensitive attribution declaration, the audit
producer's `nan`, and the marker field-order weakness. Read the other's list and
say which of its items you now think is the most serious, and whether any of
them interacts with one of yours.

## DECLARED FIGURES — re-executed by the validator, not typed

<!-- figure: generator share of the failures | scripts/the_2026-11-26_batch_figures.py | 0.692308 -->
<!-- figure: share of all 89 problems cleared | scripts/the_2026-11-26_batch_figures.py | 0.955056 -->
<!-- figure: roster characters emitted at 8 words | scripts/the_2026-11-26_batch_figures.py | 3682 -->
<!-- figure: reached before the new guard | scripts/the_2026-11-26_batch_figures.py | 0.986652 -->
<!-- figure: reached after the new guard | scripts/the_2026-11-26_batch_figures.py | 1.000000 -->
<!-- figure: the frozen critical cut the domain rule replaced | scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py | 0.7000 -->

## REQUIRED SECTION 2 — Use the harness

Form your answer by RUNNING things. A seat that returns prose about a repair
without having executed anything has not answered.

**The instrument that bears on this round is the SEVERITY MODEL and the
two-sided gate behind it.** `bench/ordinal_gate.py:critical_cut` and
`is_critical` are the live route; `bench/evidence.py` and
`bench/convergence_location.py` share `_derived_critical_cut`, which now RAISES
for a domain with no declared scale. Run
`python3 scripts/what_the_domain_cut_changes_on_the_archive_2026-11-26.py` for
the archive effect, and call `_resolve_run_cut` directly for the per-domain cuts.

**The expectation this brief commits to, so you can refute it:** every item in
this round concerns the GATE'S SPECIFICATION rather than any committed
experimental result, and the model should therefore return NON_CRITICAL for each.
If you find one whose failure would invalidate a committed MEASUREMENT, the model
should return CRITICAL and that is a finding against this brief.

`nu` and `S_k` do not bear on this round and you are not expected to invoke them;
say so if you disagree.

## REQUIRED SECTION 3 — Produce a fix, and test it

A finding without a fix is incomplete, and a fix without a runnable falsifier you
have EXECUTED is a hypothesis. Report the command and the output.

**Deliver every fix as a FILE, written INTO the sandbox repository tree at its
real path.** Prose is not delivery, and scratch space is destroyed at teardown.
Rounds 5 and 6 of 2026-09-10 returned 0 source files for exactly that reason
while both seats reported writing working code.

**Composability as the founder defines it.** J3 puts 3 candidate repairs of the
depth limit in play. Compose ONLY on a DEMONSTRATED advantage over each part
alone, where the demonstration is a MEASUREMENT and not a judgement, and prefer
the single fix wherever it performs as well. Asking merely whether the repairs
conflict or are independent is the weak non-interference form his definition
explicitly excludes.

## REQUIRED SECTION 4 — What would refute you

Before concluding, state what evidence would overturn your own answer. Name the
file, the command and the output that would change your mind. A verdict with no
refutation condition is an opinion.

## REQUIRED SECTION 5 — Output shape

Return these fields, named, in this order:

1. `MOVED` — for each of J1 to J5, did the other seat's EVIDENCE move you, and
   which evidence specifically. `no` is a complete answer when it is true.
2. `VERDICT` — per J1 to J5.
3. `FALSIFIER` and `FALSIFIER_RESULT` — the command you ran and what you saw.
4. `FIX` — the path you wrote into the sandbox tree, for anything unsound.
5. `DISAGREEMENT` — your strongest remaining disagreement, with the other seat
   AND with this brief's own framing, as a FIELD and not as prose elsewhere. A
   round that reconciles is the one most likely to converge by deference, and
   deference is not evidence. If you have none, write `DISAGREEMENT: none` and
   say why.
6. `STILL_UNSETTLED` — what this round could not decide, and what would.

Then one line per finding in exactly this shape, because it is parsed:

TRIAGE | <short title> | severity=CRITICAL|NON_CRITICAL | escalate=NONE|SAFETY|LEGAL_ETHICAL|IRREDUCIBLE|SPEC_OR_PERFORMANCE|FUNDAMENTAL | why=<at least 12 characters>

## REQUIRED SECTION 6 — Termination

Stop on DIMINISHING RETURNS: when a further pass over J1 to J5 produces no new
finding above the real-world-consequence threshold, and **state how many passes
you ran**. A finding is above threshold if missing it could cause a wrong
measurement, a guard that passes work it has not checked, or a gate recorded as
domain-validated when it is not.

Cap: 3 passes. Do not nitpick and do not police style. Both of you stopped on
budget last time rather than on this criterion; say which you stop on this time.

---

# THE 2 BLIND REPLIES, IN FULL

## Seat `cc2` — verbatim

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

---

## Seat `fable` — verbatim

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

## Seat: cc2

Route `claude_cli`, 22 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_depth_and_domain_cut_2026-11-26_joint) -->

## J1–J5: joint round, seat `cc2`

**`domain_cut_enforced` had no producer, so the opt-in in J1 could not be opted into.** The brief says domain-cut enforcement is "off by default", which implies a way to turn it on. There was none. `wire_module_mirrors` reads it with `getattr(cfg, "domain_cut_enforced", False)`. `RunnerConfig` had no such field, and neither `reference_runner_v3.py run` nor `bench/tools/run_simulated_experiment.py` had a flag for it. The only thing that ever set it was the test double in `test_the_cut_is_the_domains_not_a_constant_2026-11-26.py:248`. That is an addition nothing reaches, the same class as the 11 earlier ones. I fixed it.

### 1. MOVED
- **J1: yes.** Two pieces of `fable`'s evidence moved me. First, the archive shift (+980 / −1,376 over 7,465 floats, +4,747 / −6,573 over 36,928). Second, CTCAE Grade 3 maps to 0.600 under `grade/5` and to 0.500 under `(grade−1)/4`. Both maps are strictly increasing, and they land on opposite sides of the 0.6 cut. My blind fix (apply the domain cut straight to the live threshold) was therefore an inadmissible comparison, and I withdraw it.
- **J2: no.** `fable` made no claim on this.
- **J3: partly.** We already agreed. Re-running the producer moved both of us: our blind-round tables are now stale too (below).
- **J4: yes, confirmed by execution.** The producer now reads its counts from the list (422 / 346, with a comment crediting `fable`), and its old comment records the typed `416, 333` it replaced. The rationale comment on `DEPTH_LIMIT` in `scripts/task_list_markers.py` still carried "416 entries created and 333 closed", 1.201201, 5.377280 and 10.7546. My W3 table (5, 3, 2, 1) was computed on the same stale 400/333.
- **J5: no.** I rank `fable`'s items below; none of them changes my own findings.

### 2. VERDICT
- **J1: SOUND IN DESIGN, broken in wiring (now fixed).** Recording the divergence without enforcing it is the honest position: a bare float carries no scale, so it cannot be compared with a domain's level. To answer `fable` directly: the founder's ruling is **still not in force** in any run. The record now says so in `critical_severity_provenance` ("NOT ENFORCED: … awaits findings carrying a (value, scale) pair"). That is a truthful record of a ruling that cannot yet be enforced, not a dodge. Before my fix, though, the opt-in was a dead switch.
- **J2: NO READER ACTS ON `declared=False`, and nothing needs to yet.**
  - `grep` finds `critical_severity_domain_declared` only in the writer at line 20048 and in one test. `runner_mode_detection.py` and every script under `scripts/` ignore it.
  - It is still not the same defect one level up, because the field changes no behaviour in any configuration. An undeclared domain resolves to 0.7, which equals the default-domain cut, so the live gate is identical whether enforcement is on or off.
  - That means no run is gated on an undeclared basis while recording itself as validated. The field is accurate documentation for a human reader.
  - It becomes material only once enforcement on an undeclared domain should *refuse*, and that is the next point.
- **J3: SHIP THE DECLARED ASSUMPTION.** Keep `DEPTH_LIMIT = 3`. Relabel it as an assumption that the producer corroborates at 2 on-path founding items, and state its refutation condition (the producer's strict-end answer at the live count is no longer 3). Type no live figures in the comment.
  - **Recomputing it live is worse.** The circularity would then run every turn, and the parameter would move with the very state it bounds. At 422 / 346, z0 = 1 already gives 6 rather than 5. A stopping rule that is not stationary is not a stopping rule.
  - **Removing it is worse.** That breaches the additive standard: no measured replacement dominates it.
  - **Composing them is worse.** A live check that turns red when the literal drifts is the live-derived option by the back door, and it would make a flaky test. No measurement shows the composition beating the single fix.
  - The real limitation is W4, not the number: 0 of 422 entries carry `parent:`, so the limit binds on nothing until the FIND step writes parentage.
- **J4: CONFIRMED.** It strengthens my W3 verdict rather than changing it. Even the corroboration was a snapshot. Live sensitivity is 6, 3, 2, 1, 1 for z0 = 1 to 5, with m = 203/173 (SymPy; Wolfram Language, local engine, gives `{6, 3, 2, 1, 1}`).
- **J5:**
  - **Most serious of `fable`'s items:** the case-insensitive attribution declaration (D3). It silently changed the founder-response reader's continuation walk, so it corrupted a reader and not just a lint.
  - **Interaction:** `fable`'s D5 (audit producer reporting "0 of 0 = nan" on a failed `git ls-files`) and my blind D3 (`_count` ignoring git's return code) are one defect class: a missing repository is read as an empty population.
  - D5 is fixed. Mine is not: `test_a_bare_date_is_not_a_window_bound_2026-11-26.py` still fails here with all counts at 0.
  - **What we both missed:** the dead enforcement switch above.

### 3. FALSIFIER and FALSIFIER_RESULT
```
python3 scripts/the_domain_cut_enforcement_cannot_be_turned_on_2026-11-26.py
before: field=False flag=False … chemistry: cut=0.8 live=0.7 enforced=False
        FALSIFIED: enforcement is reachable only from a test double …  exit=1
after:  field=True … exit=0
pytest bench/tests/test_the_domain_cut_enforcement_has_a_producer_2026-11-26.py
        + test_the_cut_is_the_domains_not_a_constant_2026-11-26.py → 36 passed
mutation (field removed) → 2 failed, 1 passed; restored → 3 passed
python3 scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py → 422/346, m=203/173, D=3 strict, sensitivity 6,3,2,1,1
SymPy sweep: (416,333)→[5,3,2,1,1]; (422,346)→[6,3,2,1,1]; Wolfram Language → {6, 3, 2, 1, 1}
pytest on depth-limit + marker + figure-producer tests: 52 passed, 2 failed
```
The 2 failures are in `test_task_list_figures_have_producers_2026-09-10.py` and concern the A8 figure's producer and `git ls-files`. I did not snapshot `task_list_markers.py` before editing, so I could not rerun those tests against the original. My edit touches only the `DEPTH_LIMIT` comment, and the failure text points at the missing `.git`, not at that comment.

### 4. FIX
- `bench/reference_runner_v3.py`: added the `RunnerConfig.domain_cut_enforced: bool = False` field.
- `bench/tools/run_simulated_experiment.py`: added a `--domain-cut-enforced` flag, passed into `RunnerConfig`, following the `--severity-spec` pattern.
- `bench/tests/test_the_domain_cut_enforcement_has_a_producer_2026-11-26.py`: new test file with 3 guards.
- `scripts/the_domain_cut_enforcement_cannot_be_turned_on_2026-11-26.py`: the falsifier.
- `scripts/task_list_markers.py`: rewrote the `DEPTH_LIMIT` rationale as a declared assumption. The stale typed figures are gone and the value stays 3.

### 5. DISAGREEMENT
- **With the brief:** the fallback is not "a third answer that needs no decision". It *is* a decision: an undeclared domain gates at CVSS 0.7 with a label, taken by the assistant. It costs nothing today only because enforcement is off and 0.7 equals the default. Once someone runs `--domain statistics --domain-cut-enforced`, the question of whether to refuse, escalate or fall back comes straight back.
- **Also with the brief:** "4 product call sites" are 2 sites with 2 calls each, and lines 20048 and 20055 call `_resolve_run_cut` twice for the same domain. That is a minor point.
- **With `fable`:** I hold that the unenforced-but-recorded state answers its validity objection. If `fable` holds that an unenforced ruling is a ruling not in force, we agree on the facts and differ only on whether that is acceptable pending STAGE 0. I say it is.

### 6. STILL_UNSETTLED
- **The refuse / escalate / fall back policy for enforced runs on undeclared domains.** It is settled either by the founder ruling on ruling 4 or by STAGE 0 (findings carrying a (value, scale) pair).
- **Whether the FIND step will write `parent:`.** Until it does, the depth limit binds on nothing. Settled by 1 or more live entries carrying `parent:`, plus a `check()` run that reports a depth escalation.
- **I did not re-verify the brief's claim that both modules raise `ValueError` for a no-scale domain.**

### What would refute me
- **The dead-switch finding:** a product launcher passing `domain_cut_enforced` that my grep missed. `grep -rn domain_cut_enforced bench/tools bench/*.py` showing a non-test producer in the original tree would refute it.
- **J2:** any script that reads `critical_severity_domain_declared` from a run JSON and branches on it.
- **J3:** a measurement showing a live-derived limit bounds list size better over the task-list history.

### Termination
I ran 2 passes over J1–J5. Pass 2 found nothing new above the threshold, so this time I stopped on diminishing returns, not budget. On the brief's expectation: none of these items invalidates a committed measurement, so all are NON_CRITICAL, as the brief predicted. `nu` and `S_k` do not bear on any of them.

TRIAGE | domain_cut_enforced had no producer (dead opt-in) | severity=NON_CRITICAL | escalate=NONE | why=the opt-in was only settable by a test double; no committed result depends on it; now wired through RunnerConfig and the launcher flag
TRIAGE | declared=False has no acting reader | severity=NON_CRITICAL | escalate=NONE | why=the live gate is identical either way because the undeclared fallback 0.7 equals the default cut; the field is accurate documentation
TRIAGE | DEPTH_LIMIT rationale typed stale figures and claimed derivation | severity=NON_CRITICAL | escalate=NONE | why=live sensitivity is 6,3,2,1,1 at 422/346; relabelled as a declared assumption with a refutation condition
TRIAGE | fallback for undeclared domains under enforcement is a deferred policy | severity=NON_CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=refuse vs escalate vs fallback under enforcement is the founder's ruling 4, not dissolved by labelling
TRIAGE | missing git read as empty population (_count) | severity=NON_CRITICAL | escalate=NONE | why=test fragility in no-repository sandboxes; same class as fable's audit-producer nan, which is already fixed

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 22 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_depth_and_domain_cut_2026-11-26_joint) -->

The wider test selection I left running was stopped at its time limit and produced no output, so it verified nothing. I replaced it with a narrower run, and that caught one failure my own edit had caused.

**ADDENDUM to FALSIFIER_RESULT**

- **What broke:** `test_the_severity_spec_decides_when_promoted_2026-10-15.py::test_the_config_actually_moves_the_mirror` failed. It holds a declared set, `MIRROR_KEYS`, of every key `wire_module_mirrors` may return, and my new `critical_cut_notice` key was not in it.
- **Repair:** I added `critical_cut_notice` to `MIRROR_KEYS` in that file, with its reason, as the guard's own message instructs. No assertion was loosened.
- **Result now:** every test file that references `wire_module_mirrors`, `DEPTH_LIMIT` or `depth_escalations`, plus `test_critical_prereg_citation.py`, gives 91 passed.

**ADDENDUM to FIX**

- `bench/tests/test_the_severity_spec_decides_when_promoted_2026-10-15.py` — one key added to `MIRROR_KEYS`.

**Still not run:** the full suite, and `test_build_acceptance_commissioning…parent`, whose earlier failure I have not diagnosed. No verdict or triage line changes.

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_depth_and_domain_cut_2026-11-26_joint/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
