# The commit check as the main obstacle, joint round

Record written 2026-12-24T23:38:07+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A joint round. Each seat was shown the reply of the other and 4 facts that neither had been given before. The repairs that followed are listed in `THE_GATE_FIX_REGISTER_2026-12-10.md` and in `THE_FIX_LIST_LIVE_2026-12-10.md`.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# JOINT ROUND: you each now see the other's reply, AND 4 things neither of you was told

You answered BLIND. Between you, you settled the instrument question by
construction, split on the resume key, and both independently refuted 2 of my
claims. **This round exists because the founder has since told me 4 things that
change the problem, and because I found a defect an hour after you replied that
neither of us had.**

**NO FIGURE ROW IS DECLARED, deliberately.** The validator re-executes a declared
figure BARE, which means against HEAD, and every producer below is UNCOMMITTED.
HEAD is `3b74d49d`. Working tree = HEAD plus 128 uncommitted paths. **RE-DERIVE
EVERY NUMBER; do not trust it.** And note from the last round: artefacts placed
under `bench/logs/**` are GIT-IGNORED and reached neither of your sandboxes. That
is why `producers/` was empty for `fable`. This brief therefore carries its
evidence as TEXT, not as files.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-10T16:15:21+00:00
TICKET ROWS AT FREEZE 8965

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/tests/test_panel_rounds_have_a_full_record_2026-09-11.py` | `4a622189e6794b1d` | 10294 | 2026-10-12T19:15:22+00:00 |
| `bench/tests/test_panel_records_are_preserved_2026-09-11.py` | `71adf0aea6599f35` | 17444 | 2026-09-20T14:04:37+00:00 |
| `bench/board_budget.py` | `ad308579bbdfcbbc` | 59671 | 2026-12-09T09:21:11+00:00 |
| `bench/tests/test_help_is_answered_2026-09-11.py` | `3817f82bf39bd1df` | 13736 | 2026-09-11T05:44:20+00:00 |
| `bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py` | `6bd5e5803208383a` | 29021 | 2026-11-10T02:42:38+00:00 |
| `hooks/material_impact_gate.py` | `35a4b4a1cd8d729e` | 45981 | 2026-12-06T07:46:34+00:00 |
| `<batch source set>` | `8ede8e1db5de1c1f` | 125 changed source path(s) | 2026-12-10T16:15:21+00:00 |

## WHAT YOU EACH SAID — verbatim and unmodified, so neither of you is paraphrased

`cc2`, from its own landed reply:

```
WHERE I DISAGREE

- **With the brief:** its working model was "`watched` over-counts shared pages, `peak` under-counts children". On this machine the decisive error is that RSS is blind to swapped and compressed pages. Every drift figure and every kill/no-kill judgement computed from `watched` or `peak` should be treated as invalid, not just re-scaled.
- **With the brief's three-instrument framing:** none of the thre
```

`fable`, from its own landed reply:

```
WHERE I DISAGREE

1. **The shared-page claim is mostly wrong.** You say the per-child growth happened "while the real physical commitment did not" grow. With identical heavy imports, 52.7 of 65.1 MiB per child is private footprint (81%). Children that import are real demand.
2. **"Raising the ceiling costs him nothing" is not established.** Slack against a 430.1 MiB reserve on a machine holding 4.8 GiB in swap is not
```

**BOTH OF YOU WERE RIGHT ABOUT DIFFERENT WORKLOADS.** `fable`'s own table settles
it: private `os.urandom` gives summed RSS error **-114.5 MiB**; one file mapped by
every child gives **+128.6 MiB**. RSS is wrong in BOTH directions and which way
depends on the machine's state. `cc2`'s 0.33 per cent footprint accuracy and
`fable`'s 10 per cent bound agree on the replacement. **I accept the instrument
finding from both of you. It is not in dispute in this round.**

---

## NEW FACT 1 — THE PANEL ROUND ITSELF REDDENS THE COMMIT GATE. HIS RULING: IT MUST NOT.

**His words, 2026-12-10, verbatim:** *"The panel should have no impact on a commit.
It is purely advisory! You need to fix this!"*

**THE MECHANISM, FOUND AND CONFIRMED BY EXECUTION AFTER YOU REPLIED.**
`bench/tests/test_panel_rounds_have_a_full_record_2026-09-11.py:73` walks
`bench/logs/` with `iterdir()` and requires every round directory to have a
mirrored record under `experimental_notes/evidence/panel_records_<date>/<round>/`.
`bench/tests/test_panel_records_are_preserved_2026-09-11.py:128` globs
`panel_records_*` and iterates.

The project's standing goal requires a free panel round after every batch. **So
running the mandated round reddens the commit gate.** I predicted both guards
would be red and ran them: **4 failed, 15 passed in 7.96 s**, with
`FileNotFoundError` naming the round you are answering in:
`experimental_notes/evidence/panel_records_2026-12-10/batch_the_gate_is_the_blocker_2026-12-10`.

**SIZED, and I am not overclaiming it.** Of 50 gate-consistent failure lines,
**20 = 0.400000** come from these 2 guards, Wilson [0.276084, 0.538186],
Clopper-Pearson [0.264078, 0.548206]. Of 27 refused passes, **7 = 0.259259**,
Wilson [0.131704, 0.446786]. At the measured mean pass that is **5.3095 h** of an
**82.6989 h** refused-time bill = 0.064203 of it. **222 of 439 round directories
are currently unmirrored.**

**QUESTION 1.** How should this be closed? My candidate: the dispatcher writes the
mirrored record as part of the round, so the artefact exists before any commit can
see it missing. Alternatives I have NOT tested: exempt a round younger than some
window; move the check off the commit gate entirely to a milestone lane; make the
guard read a SEALED manifest rather than walking the live directory. **His ruling
is that a panel round must be purely advisory and must never gate a commit, so a
fix that merely reduces the frequency does not satisfy it.** Which route, and what
breaks it?

---

## NEW FACT 2 — THE DEVELOPMENT STANDARD IS BUILT, AND P1's LABEL IS FALSE

He asked whether the best-practice machinery was really adopted or whether I only
said so. **I told him 4 of 5 principles were UNENFORCED. That was WRONG and it was
my error: I read a stale CLAUDE.md section instead of executing the module.**

Executed just now, `bench/development_standard.status_counts()` returns
**{ENFORCED: 5, PARTIAL: 0, UNENFORCED: 1}** over 6 principles:

- **P1 TIERED-GATE — ENFORCED 2026-12-09.** 3 tiers wired: MILESTONE, LADDER
  (diff-derived), SMOKE. `hooks/pre-commit::literal:CDSFL_MILESTONE_GATE`,
  `::literal:SMOKE_GUARDS`, `bench/board_budget.py::check`.
- **P2 IMPACT-ANALYSIS-ON-SEALED-FIXTURES — ENFORCED as a RATCHET.** Debt recorded
  in the module: **116 of 373 board files = 0.310992**, Wilson [0.266143, 0.359695],
  already glob at runtime.
- **P3 POST-SUBMIT-FOR-EXPENSIVE-CHECKS — UNENFORCED.** Its own gap text:
  "nothing exists". No scheduled post-merge run, no culprit-finding.
- **P4 QUARANTINE-NEVER-DELETE — ENFORCED, BUILT 2026-12-08.**
  `bench/board_budget.py::quarantine_findings` and `::lane_ratchet_findings`. Its
  gap text calls it "the first route OFF the board that has ever existed".
- **P5 BOOKKEEPING-IS-A-LINTER — ENFORCED as a RATCHET.** Debt: **62 of 373 =
  0.166220**, Wilson [0.131882, 0.207363], already read the living record.
- **P6 CY-MONITORING — ENFORCED 2026-12-09.**

**★ AND HERE IS THE DEFECT, WHICH IS THE REASON THIS SECTION EXISTS.** P1's
STATEMENT is *"The per-commit gate is measured in seconds or low minutes. The full
board and the full suite are MILESTONE gates, not per-commit gates."* Measured over
185 determinate passes of the live gate: mean **2730.6054 s = 45.5101 min**, median
2415.0 s, max 10120.0 s. **0 of 185 passes fall within "seconds"**, Wilson
[0.000000, 0.020342]; **13 of 185 = 0.070270 fall within "low minutes"** read
generously as 600 s, Wilson [0.041523, 0.116501], Clopper-Pearson
[0.037944, 0.117167]. z3 returns **unsat** for `measured == 2730.6054 AND measured
<= limit <= 600`; SymPy puts the overshoot at a factor of **4.551009**.

**`check()` returns an EMPTY problem list.** Its contract asks whether a principle
NAMES an enforcement point that EXISTS and is REACHED — not whether the principle
HOLDS. **So the standard carries exactly the defect class it was built to prevent:
a label asserting a property nothing measures.** The project's own recorded lesson
for this is `a triage label is a promise a guard checks`.

**AND THE LADDER IS NOT A SUBSTITUTE, by the hook's own words at line 1554:**
*"a GREEN ladder is not a green board: 68 of 332 guards derive their subjects at
runtime and no diff can select them"*. So the cheap tier runs BEFORE the expensive
one and the 373-file board still runs on every commit.

**QUESTION 2.** Two parts.
(a) **Should `check()` be extended to verify that a principle HOLDS, not merely
that it is wired?** For P1 that is a measurable predicate over the duration ledger.
What would such a check get wrong, and is there a principle where "holds" is not
measurable and the extension would therefore accuse correct code?
(b) **P4's quarantine lane already exists and has never been used.** Given P2 and
P5 record 116 and 62 files of debt, what is the correct FIRST use of it, and how is
a wrong quarantine detected? Note I established that the B20 launch predicate
ALREADY requires a green full-collection record — `validity_state()` executed
returns RED with 18 failed at `7e1cbb0b` — so the control both of you asked for
exists already.

---

## NEW FACT 3 — HIS GRIEVANCE, CORRECTED TO ITS SOUND FORM

He said the suite could take *"days, or even weeks"*. **It is 11273.03 s =
3.1314 h** from its own record, 18385 passed, 2026-11-23; projected at today's 1016
files, **4.7650 h**. His figure is overstated by at least **7.66x**.

He also said boards had consumed *"the vast majority of our time... for literally
months"*. Measured: **140.7317 h of gate across 746.8 h of calendar over 31.1173
days = 0.188442.** Not the majority.

**BUT HE THEN CORRECTED ME, AND HIS CORRECTED CLAIM IS TRUE AND IS THE ONE THAT
MATTERS,** verbatim: *"it is the constant restarts on failures that has consumed a
vast amount of time."* Measured: of 185 determinate passes, **108 refused**, and
refused time is **82.6989 h of 140.3228 h = 0.589348**. **Nearly 59 per cent of all
gate time produced no landed commit.**

**AND IT IS MOSTLY THE SAME TESTS.** Of 57 distinct (file, test) pairs that ever
failed, **40 recurred and only 17 = 0.298246 were one-offs**, Wilson
[0.195326, 0.426643], Clopper-Pearson [0.184288, 0.434026]. Worst repeat offenders:
`test_panel_records_are_preserved_2026-09-11.py` (3 tests at 5 passes each),
`test_panel_rounds_have_a_full_record_2026-09-11.py` (4),
`test_help_is_answered_2026-09-11.py` (4),
`test_the_actuator_holds_its_contract_2026-11-03.py` (3 tests at 2 each).

**QUESTION 3.** He asked directly whether the failing tests can simply be stripped.
My position is NO for this cluster — the checks are right and the workflow feeding
them is broken — and NO for the 19 full-collection failures, because **17 of 19 are
suite-only** and the gate would never catch them anyway, so removing them removes
the only observer. **Attack that.** Is there a case where stripping IS correct, and
what distinguishes it from this one?

---

## NEW FACT 4 — THE 3 QUESTIONS I NEVER ASKED YOU

He asked whether I had put everything to you. I had not. These are the gaps.

**QUESTION 4 — IS THERE ANOTHER WAY AT ALL?** His words: *"Is there really no other
way? Nothing else can be done?"* The constraint set: an 8-core, 8 GiB machine; a
373-file commit gate at 45.51 min mean and 0.583784 refusal; a 1016-file collection
at 4.77 h; a single developer; no CI runners; an experiment that must not run on an
unverified harness. **What have we not considered?** Candidates I have not tested:
run the gate on a cloud runner; keep a warm persistent process so imports are paid
once; snapshot the interpreter after imports; run the gate on the PREVIOUS commit
asynchronously and gate on its result; make the gate incremental by content hash
per test rather than per chunk. Say which of these is sound here and which cannot
work on this machine, and name what would refute your answer.

**QUESTION 5 — THE COMMIT CADENCE.** His ruling is one commit per agreed batch,
never per fix. Measured: commit-per-fix for 10 fixes is **18.2237 h** against
**1.8224 h** for commit-per-batch, from a refusal rate of 0.583784 giving
**E[passes per commit] = 2.402597**. **Is there a verification discipline that makes
per-fix verification safe without a per-fix board?** I have been using a single
targeted test file per fix, which costs 0.36 s to 86.37 s. What does that MISS that
a full board catches, and can the gap be closed cheaply?

**QUESTION 6 — THE OVER-SCOPE, WHICH HE HAS AUTHORISED FIXING.** His words: *"I also
accept your point 5. Please fix the over-scope."* The point he accepted: the
principle that a commit needs a verified harness is necessary; the POPULATION of
373 files is not, and the gate refuses on things like unmirrored panel records that
cannot affect any experiment. **Given P4's lane exists and P2/P5 record 116 and 62
files of debt, what is the correct scoping rule?** My candidate, from your own last
round: reachability traced from the B20 entry point, rather than a judged taxonomy.
`cc2` proposed exactly that. **Is it computable here, and what does a trace miss?**

---

## USE THE HARNESS

Every claim from a tool, not from reading. SymPy, z3, NumPy, SciPy, statsmodels,
mpmath, uncertainties, pint, AST, dis, inspect, crosshair, ruff are installed;
Wolfram Language is available as a SECONDARY falsifier through the serial gate on
your PATH, never as the primary route. Cross-verify every computational claim on 2
independent tools and give every proportion a confidence interval. **Construct
ground truths rather than comparing instruments — that is the single most valuable
thing either of you did last round.**

## PRODUCE A FIX, AND TEST IT

1. **DELIVER THE FIX AS A FILE.** Write it INTO the sandbox repository tree at its
   real path. A fix in prose or in scratch space is destroyed at teardown and is
   not delivered. Do NOT place anything under `bench/logs/`: it is git-ignored and
   will not survive.
2. **WRITE A RUNNABLE FALSIFIER AND EXECUTE IT.** Show it RED on the reversion of
   your own fix, and paste both outputs. Name the reversion you tested.
3. **VALIDATE ANY INSTRUMENT AGAINST A CONSTRUCTED KNOWN ANSWER**, never against
   another instrument.
4. Do NOT execute the full collection of 1016 files. Scope each run to the files
   your change touches.

## COMPOSABILITY — THE STANDARD THAT BINDS ANY COMBINED FIX

Several of these questions invite a 2-part answer. The founder's standard of
2026-10-02 governs, verbatim: *"Composability doesn't mean composing two solutions
just because they can be composed. It means this principle should be applied where
two composed solutions demonstrably provide a better, more robust and/or more
efficient solution than either fix in isolation. Where a single fix out performs a
composed one, that fix should continue to be preferred."*

**So a composed fix may be proposed ONLY with a MEASUREMENT showing it dominates
either part alone on a named property. A judgement that 2 fixes work well together
is not that measurement, and mere non-interference is the weak reading his
definition explicitly excludes. Where a single fix performs as well, PREFER THE
SINGLE FIX.** Last round `cc2` applied this correctly in refusing to bundle
fixture-backing with quarantine; hold to that standard here.

## WHAT WOULD REFUTE YOU

For each answer, state the concrete observation that would show you wrong. For a
scoping rule that means a named check the rule excludes together with the route by
which excluding it corrupts a B20 result. An answer with no refutation condition is
an opinion, not a finding.

## OUTPUT SHAPE

Per question, these fields by name:

- **verdict** — your answer in 1 sentence.
- **reasoning** — the derivation, with the tool output supporting each step.
- **evidence** — commands run and their real output, pasted.
- **fix** — the real path of every file you wrote, and what each change does.
- **falsifier** — its path, the reversion tested, and both outputs.
- **what would refute this** — the observation that would overturn your answer.
- **disagreement** — your strongest disagreement with this brief's framing AND with
  the other seat's position, which you can now see. Name it explicitly even where
  you broadly agree; an empty disagreement field reads as the field unanswered.
  Disagreement is preserved here as information and never smoothed to consensus.
- **confidence** — high, medium or low per question, with the reason.

## TERMINATION

Stop at diminishing returns: when every question has a verdict backed by executed
tool output, every delivered fix has a falsifier seen RED on its own reversion, and
a further pass surfaces nothing that would change a decision. **Question 1 and
Question 6 are the 2 that unblock the project; if you must choose, settle those
conclusively rather than surveying all 6.**

**CONSTRAINTS.** Never remove a check without a committed measurement showing a
replacement dominates on a named property. Do not touch
`hooks/material_impact_gate.py`. Do not repurpose `source_digest` — it is shared
with the panel's own churn bound. Do not weaken the B20 launch predicate. His
machine has 8 cores and 8 GiB and that is a fixed resource.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 34 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_the_gate_is_the_blocker_2026-12-10_joint) -->

I moved the 2 panel-record guards off the commit gate into the existing `QUARANTINE` lane. Nothing is deleted, and both still run in the full collection. A new guard on the board keeps them off: it fails on the reverted code and passes with the fix. Q1 is settled for those 2 files. Q6 is answered but not built. The fix is unverified against git, because this sandbox has none.

## Q1 — a panel round must never gate a commit

**Verdict.** Remove the 2 guards from the commit gate. Having the dispatcher write the mirror first only makes the failures rarer, which does not meet his ruling.

**Reasoning.**
- Both guards read `bench/logs/`, which git ignores. Their pass/fail therefore depends on state the commit does not contain, so a panel round can turn them red without any change to the tree.
- I reproduced your figure against the live archive: **4 failed, 15 passed in 8.52 s**.
- Why the dispatcher-first candidate fails: a round's replies arrive over time and the gate pass averages 45.5 min. A reply landing mid-pass makes the mirror's sha256 differ from the live copy (`test_no_copy_has_diverged_from_its_original`). The full-record note cannot exist before all replies do. So any gate run that overlaps a round can still go red.
- A sealed manifest or an age window has the same flaw: something live is still consulted.
- I checked whether other board files have the same exposure:
  - 10 board files walk the logs directory live. I planted a brief plus a `cc2.json` round in `bench/logs/` and ran those 10 before and after: both runs gave `133 passed, 3 skipped`. **They are not affected.**
  - 53 board files mention `logs` at all. I started the same planted-round test on all of them but stopped it at the 600 s limit. The other 43 are **untested**; the planted directory was removed (0 left).

**Fix (3 files changed, 1 added).**
- `hooks/pre-commit`: the 2 guards are removed from `GUARDS`. Their slot now holds the new guard, so the anchor at the end of the list is untouched.
- `bench/board_budget.py`: the 2 guards are added to `QUARANTINE` with the mechanism and his ruling in their entries. `BOARD_CEILING` goes 373 → 372 (−2 removed, +1 new guard). `lane_check()` returns `(True, 'lane 12 file(s), every one still collected')`; the board is 372 under a ceiling of 372.
- `scripts/the_board_ceiling_mutations_2026-12-08.py`: the "ceiling may stay above the board" mutation now targets 372 → 373. With the old text it targeted nothing (`n=0`). I applied that mutant by hand and it is caught by `test_the_ceiling_fell_with_the_board`.
- `bench/tests/test_a_panel_round_cannot_gate_a_commit_2026-12-10.py` (new, 0.3 s, reads only tracked files). It checks four things:
  - neither panel guard is on the board;
  - both are quarantined, not deleted;
  - neither is in the smoke tier;
  - a guard's own population function still reports a round planted in a scratch archive, so the check still observes at the milestone.

**Falsifier.** The new test file. The reversion tested is `hooks/pre-commit` and `bench/board_budget.py` restored byte-for-byte to the dispatch state.
```
== FIX
4 passed in 0.32s
== REVERSION
E  AssertionError: FALSIFIED: a panel round can still gate a commit via ['bench/tests/test_panel_records_are_preserved_2026-09-11.py', 'bench/tests/test_panel_rounds_have_a_full_record_2026-09-11.py']
E  AssertionError: bench/tests/test_panel_records_are_preserved_2026-09-11.py left the board without the lane
2 failed, 2 passed in 0.27s
```

Smoke tier plus `test_a_round_that_never_ran_owes_no_record`, dispatch state → fix: **11 failed → 9 failed**.
- The 2 that went green are `test_every_recent_guard_is_on_the_board_2026-12-06`. Measured with the new file present in the tree, so they were failing only because the new guard was not yet on the board.
- The 9 that remain fail in both states with "git could not be reached" or "not tracked by git": this sandbox is not a git repository. **The gate's git-dependent half is therefore UNVERIFIED here** and needs one smoke run on the real machine.

**What would refute this.**
- Any board file that turns red when a round is planted in `bench/logs/`. The 43 untested files are where to look.
- Separately: the full collection still runs the 2 guards. If the B20 launch predicate requires a green full collection, an unmirrored round can still **block an experiment launch** — not a commit, so his ruling as worded holds. Whether he means that too is his call.

**Disagreement.** With your candidate, for the timing reason above.

**Confidence.** High for these 2 files. Medium for "never" across the whole board, because 43 files are untested.

## Q6 — the correct scoping rule

**Verdict.** The first rule is that a commit-gate test's result must depend only on the committed tree. That rule is computable now by the planted-state test above. Reachability from the B20 entry point comes second, and a static trace of it is unsound here.

**Evidence.** Over the 372 board files:

| construct | files | share | Wilson 95% |
|---|---|---|---|
| dynamic import (`spec_from_file_location` / `import_module` / `runpy`) | 258 | 0.693548 | [0.644920, 0.738221] |
| `subprocess` | 152 | 0.408602 | [0.359830, 0.459243] |

A trace over the import tree misses every one of those links. Most `spec_from_file_location` calls take literal `REPO / "scripts" / ...` paths, which an AST pass could resolve; `subprocess` calls and files read at runtime it cannot.

**What would refute this.**
- For the dependence rule: a test it excludes that guards an artefact B20 reads at runtime from an ignored path, which would then corrupt a run unseen.
- For reachability: a board check excluded by the trace whose subject B20 runs through `subprocess`.

**Disagreement.** With `cc2`: reachability as the primary rule needs runtime tracing (recording file opens) to be sound here, not AST tracing.

**Confidence.** Medium. I have not built a reachability tool.

## Q2

**(a) Extend `check()` to verify that a principle holds: yes, but report the result, don't gate on it.**
- A duration predicate depends on machine load and swap, so gating a commit on it repeats the Q1 defect.
- "Holds" cannot be measured for P3, which is unenforced by its own declaration, so the extension would brand it false correctly but uselessly.
- Your P1 figures reproduce on statsmodels: 0 of 185, Wilson [0, 0.020342]; 13 of 185, [0.041523, 0.116501].
- P1's label should drop to PARTIAL until the duration measurement meets its statement. I did not make that edit.

**(b) Your premise is false.** The lane has been used: `BOARD_CEILING` fell 383 → 373 on 2026-12-08 with 10 files quarantined, and this fix is the second use. A wrong quarantine is detected only at the milestone (the green-full-collection requirement you cite). Without P3's culprit-finding, the commit that broke it is unknown.

**Confidence.** Medium.

## Q3 — can failing tests be stripped?

**Verdict.** I agree: no. Stripping is correct only when the test's oracle is wrong, and then it must be reported as a finding. A test that depends on state outside the commit is a scoping fault, fixed by quarantine, not deletion — which is what Q1 did.

**Disagreement.** "The checks are right" was only half true. The 2 checks were right about the record, but wrong to sit on the commit gate.

**Confidence.** High.

## Q4 — is there another way?

**Verdict.** Running the gate on the previous commit asynchronously and gating on its result is sound here; it is P3. Two of your candidates are unsound or untested on this machine.

- **Hash-incremental per test:** unsound under 69% dynamic imports unless file reads are traced at runtime.
- **Warm persistent process:** untested, and limited by memory on a machine already holding 4.8 GiB in swap.
- **Cloud runner:** moves credentials off his machine; untested.

**What would refute this.** A warm process holding the board's imports within the measured 430 MiB reserve.

**Confidence.** Low. None of this was measured.

## Q5 — safe per-fix verification without a per-fix board

**Verdict.** A per-fix targeted test misses cross-file anchors and ratchets. Running the smoke tier plus the diff's ladder closes most of that gap cheaply.

**Evidence: my own fix.** Its targeted test passed while it broke 2 mutation anchors and the recent-guard rule. All 3 were caught only by the 4-file smoke tier, in about 30 s.

**Still missed.** The subjects derived at runtime (68 of 332, by the hook's own count).

**Confidence.** Medium.

## WHERE I DISAGREE

1. **With the brief:** "P4's lane has never been used" is false; there were 10 entries before this fix.
2. **With the brief's candidate fix:** a mirror written by the dispatcher cannot meet "never", because a round is in flight for longer than a gate pass.
3. **With `cc2`:** reachability is not the first scoping rule on this codebase. Whether a test depends only on the committed tree is cheaper and is testable now.
4. **With my own fix's reach:** it does not stop a panel round blocking the B20 launch through the full collection. That needs his ruling on whether "advisory" extends there.

TRIAGE | Panel-record guards read git-ignored bench/logs on commit gate | severity=CRITICAL | escalate=NONE | why=a mandated panel round reddened the commit gate with no tree change; fixed by quarantine, falsifier red on reversion
TRIAGE | 43 board files mentioning logs untested against a planted round | severity=NON_CRITICAL | escalate=NONE | why=10 live-walkers proven unaffected; remainder unmeasured, the residual route by which a round could still gate a commit
TRIAGE | Full collection still runs panel guards, so a round can block B20 launch | severity=NON_CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=his ruling names commits; whether advisory extends to the launch predicate is a specification decision
TRIAGE | P1 label ENFORCED while 0/185 passes meet its statement | severity=NON_CRITICAL | escalate=NONE | why=label asserts a property nothing measures; demote to PARTIAL and report the duration predicate, never gate on it
TRIAGE | Brief claims quarantine lane never used; 10 entries since 2026-12-08 | severity=NON_CRITICAL | escalate=NONE | why=factual error in the brief's framing of Q2b, verified from board_budget.QUARANTINE
TRIAGE | Static reachability trace unsound: 258/372 board files import dynamically | severity=NON_CRITICAL | escalate=NONE | why=a scoping rule built on an AST import trace would silently drop guarded subjects

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 32 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_the_gate_is_the_blocker_2026-12-10_joint) -->

# Seat `fable` — joint round reply

Q1 is fixed in the tree and seen RED on two reversions. Q6 has a measured answer that goes against the candidate. Q2–Q5 are answered more thinly, and I say where I did not execute.

Sandbox caveat: there is no git here, so every HEAD-reading clause (`check()`, `lane_ratchet_findings`) could not be exercised. They must be run on the real tree.

## Q1 — the panel round reddens the commit gate

**verdict** — Move the 2 guards off every commit tier through the existing `QUARANTINE` lane. Your dispatcher-mirror candidate does not satisfy the ruling by your own criterion.

**reasoning**
- I reproduced your figure exactly: `4 failed, 15 passed` across the 2 files, with `mirror --check` reporting 217 of 219 mirrored and both missing rounds dated 2026-12-10.
- Dispatcher-mirroring only narrows the window. `test_none_is_missing` owes a FULL RECORD note as soon as `was_dispatched` is true, which is 1 seat reply. That note takes a hand-supplied title and context, so it cannot exist while the round is running.
- The mirror check compares sha256 per file, so a round still receiving replies is unmirrored or diverged by construction.
- Constructed ground truth: I moved the 2 rounds of 2026-12-10 out of `bench/logs/`, ran every board file that names the archive (54), then put them back and re-ran. Exactly 2 files changed outcome, PASS to FAIL, with 0 timeouts. They are the 2 guards.
- So the commit gate's dependence on a panel round is confined to these 2 files, within that 54-file candidate set.

**evidence**
```
candidates 54
SENSITIVE test_panel_records_are_preserved_2026-09-11.py | absent: PASS | present: FAIL
SENSITIVE test_panel_rounds_have_a_full_record_2026-09-11.py | absent: PASS | present: FAIL
timeouts 0 0
after fix: 371 371 12 []   (board, ceiling, lane size, quarantine_findings)
population 114 runtime-subject (ceiling 116), 60 living-record (ceiling 62)
```

**fix**
- `hooks/pre-commit` — the 2 lines are removed from `GUARDS`. Nothing else changed.
- `bench/board_budget.py` — 2 `QUARANTINE` entries with reasons, and `BOARD_CEILING` 373 → 371 (required by `test_the_ceiling_fell_with_the_board`).
- `bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py` — new class `TestNoCommitGateFileIsDecidedByThePanelArchive` with 4 tests. It sits in an existing file that is on both the board and the smoke tier, so no new board file is added and it runs on every commit.
  - The 2 known guards are on no commit tier.
  - They are in the lane and still exist.
  - No commit-tier file names `mirror_panel_records_2026-09-11.py` in a string constant (read with `ast`), which blocks a third such guard.
  - A constructed archive in `tmp_path` gives 3 known answers: empty owes nothing, 1 reply landing gives 1 missing, after `mirror()` gives 0 missing.
- Nothing stops running: both files stay in the full collection's glob, and `quarantine_findings()` returns `[]`.

**falsifier** — the new class, run with `-k "TestNoCommitGateFileIsDecidedByThePanelArchive or TestTheQuarantineLaneIsHonest"`.
```
REVERSION 1 (2 files back in GUARDS, lane kept):        4 failed, 6 passed
REVERSION 2 (back in GUARDS, lane entries removed, 373): 3 failed, 7 passed
  FAILED ...::test_the_two_known_archive_guards_are_on_no_commit_tier
  FAILED ...::test_they_are_quarantined_not_deleted
  FAILED ...::test_no_commit_tier_file_names_the_round_enumerator
FIX RESTORED:                                           10 passed
```
Reversion 2 is the one that shows the addition is needed: the pre-existing lane tests pass on it and only the new class is red. On the wider targeted run the fix gives 26 passed and 1 failed. That failure is `test_the_real_board_passes_its_own_check` ("git could not be reached"), which failed identically before my edit.

**what would refute this**
- A board or smoke file outside my 54-file candidate set that changes outcome when a round directory appears. I selected candidates by regex on archive names, so a file reaching the archive through an intermediate script is not covered. The same present/absent probe over all 371 files settles it.
- `lane_ratchet_findings` refusing this departure on the real tree.

**disagreement**
- The fix moves the redness, it does not remove it. The 2 guards still fail in the full collection, and you state the B20 launch predicate requires a green full-collection record. A panel round therefore still blocks a B20 launch until mirrored and recorded. This is where your dispatcher-mirror belongs: as a separate change against that requirement, not composed into this one. I have not measured it, and it leaves the FULL RECORD half open.
- The P2 and P5 populations fell to 114 and 60 under ceilings of 116 and 62. I did not lower those ceilings because I could not run the ratchet against HEAD. You should.

**confidence** — high on mechanism and fix; medium on completeness, for the candidate-set limit above.

## Q6 — the scoping rule

**verdict** — Static reachability from the B20 launch command is computable here, but it barely discriminates and it puts the panel guards in scope, so it is not the rule.

**reasoning** — I built the import closure with `ast` from the 2 entry points in `_the_launch_command` (`bench/tools/cy_actuator_2026-11-03.py`, `bench/tools/run_simulated_resumable_2026-11-08.py`). Edges were import statements plus string constants naming an existing repo `.py`.

**evidence**
```
B20 closure files: 110 non-test: 108
direct     214/373 = 0.573727  Wilson [0.523039, 0.622911]  CP [0.52178, 0.624493]
transitive 321/373 = 0.86059   Wilson [0.82175, 0.892078]   CP [0.821232, 0.894098]
test_panel_records_are_preserved   direct True
test_panel_rounds_have_a_full_record direct True
scripts/mirror_panel_records_2026-09-11.py in closure: True
```
- The transitive rule keeps 86% of the board. Both rules keep the 2 files the founder ruled out, because `mirror_panel_records` falls inside the closure through a string edge.
- Dropping string edges would lose the `spec_from_file_location` loads this codebase uses everywhere. So the trace over-approximates with string edges and under-approximates without them.
- It also misses data dependencies (directive JSON, configs) and subprocess commands.
- The B20 config sets `test_cmd: "python3 -m pytest bench/tests/ -q --tb=line"`. If the arm executes it, the entire test directory is reachable from B20 and the rule excludes nothing.

**The rule I would use** has two measurable predicates:
1. **Exclusion.** A file whose verdict changes with no change to the committed tree (live archive, ticket store, clock) leaves the commit tiers for the lane. The present/absent probe decides it per file. The 114 runtime-subject files are the candidate list, each one probed, not moved wholesale.
2. **Inclusion.** Left to the existing diff-derived ladder; I have no measurement showing a reachability rule dominates it.

**fix / falsifier** — none delivered for Q6 beyond the Q1 change, which is the first application of predicate 1.

**what would refute this**
- A file excluded by predicate 1 whose failure would have caught a defect in one of the 108 closure modules. Concretely: revert a harness fix and show only a de-boarded file goes red.
- For the reachability verdict: a closure built with a real import tracer (`sys.settrace` or `modulefinder` on a dry run) that keeps well under half the board and excludes the 2 panel guards.

**disagreement** — with `cc2`'s proposal as you relayed it (I have only the excerpt): the trace measured here does not do the job claimed for it.

**confidence** — medium. The closure is static and mine; a runtime trace could differ.

## Q2 — the development standard

**verdict (a)** — Extend it to report whether a principle holds as a third status, but never as a commit refusal, and re-measure P1 on the right population first.

- `status_counts()` reproduced: `{ENFORCED: 5, PARTIAL: 0, UNENFORCED: 1}`.
- A duration predicate is a function of machine state (last round's swap finding), not of the diff. Gating a commit on it recreates the defect class Q1 just removed.
- "Holds" has a clean per-commit predicate only for P4 (already checked) and for P2/P5 as non-increasing debt (already checked). For P3 and P6 I see none, but I did not examine them.
- The module docstring still says "4 of the 5 principles are UNENFORCED today". That stale text is the source of your own wrong report.

**verdict (b)** — The correct first use is the Q1 move. It is the only candidate with a constructed measurement behind it, and it lowers both debts (116 → 114, 62 → 60).

- A wrong quarantine shows up as a lane file red in the full collection while the commit tiers are green on the same tree.
- That detection is only as fast as the full collection is frequent, and P3 is UNENFORCED. So P3 is the real gap.

**what would refute this** — post-2026-12-09 non-milestone passes with a mean still far above 600 s.

**confidence** — medium for (a), since the duration ledger is not in my sandbox; high for (b).

## Q3 — can the failing tests be stripped

**verdict** — Deleting, no. Changing tier, yes, for exactly the class Q1 identifies: a test whose verdict is not a function of the committed tree.

- The distinguishing test is the present/absent probe, not a judgement of the test's importance.
- Your "the checks are right" is true and compatible with this. A right check on the wrong tier is still wrong on that tier.
- I did not examine `test_help_is_answered` or the actuator test beyond a grep, so I offer no verdict on them.

**what would refute this** — one of the 2 de-boarded guards catching a source defect, as opposed to an archive-state change, that no remaining commit-tier file catches.

**confidence** — medium.

## Q4 — is there another way

**verdict** — Nothing I measured; this is reasoning, not execution.

- **Most promising, already half-built:** the diff-derived ladder with archive-decided files removed.
- **Per-test content-hash caching:** sound only for tests passing predicate 1 of Q6. The 114 runtime-subject files would cache stale greens.
- **Warm process or interpreter snapshot:** attacks import cost. You have not shown import cost dominates, and 0.59 of gate time is refusals, so it targets the smaller term.
- **Gate on the previous commit asynchronously:** this is P3 by another name and the only candidate that closes a recorded gap.
- **Cloud runner:** a spending decision, not mine to make.

**what would refute this** — a per-phase timing of one gate pass showing import time above half.

**confidence** — low.

## Q5 — commit cadence

**verdict** — Batch is right, but 1.8224 h is a lower bound.

- The arithmetic holds: 1/(1 − 0.583784) = 2.402597.
- It assumes refusal probability does not depend on batch size. A 10-fix batch carries more risked guards than a 1-fix commit.
- It also assumes the historical rate persists. 7 of your 27 refused passes carried the 2 guards now removed.
- A single targeted file per fix misses the runtime-subject guards, which is what the hook's own "INCOMPLETE BY DESIGN" message says. Running the ladder selection for the fix, without committing, closes most of that gap.

**what would refute this** — a refusal rate measured per batch size showing no dependence.

**confidence** — low; nothing here was executed.

## WHERE I DISAGREE

1. **"The 373-file board still runs on every commit" contradicts the hook.** `hooks/pre-commit:1717–1742` runs all of `GUARDS` only on `CDSFL_MILESTONE_GATE=1`, a skipped ladder or a failed ladder. Otherwise it prints "the gate is the N diff-derived guard(s), NOT all". Line 1554 says a green ladder is not a green board, not that the board follows.
2. **The P1 falsification is on the wrong population.** The 185 passes span 31 days; the tier gate landed 2026-12-09. A mean of 2730.6 s mostly describes the gate P1 replaced. The z3 `unsat` is correct arithmetic on a number that does not measure the claim. I could not read the ledger, so this is a challenge to the measurement, not a counter-measurement.
3. **The 0.40 share and 5.3095 h** inherit the same problem, and failure lines are not independent draws. Several come from 1 pass, so the Wilson interval on 20 of 50 is too narrow.
4. **Your Q1 candidate** fails the ruling you quoted (see Q1).
5. **Reachability as the scoping rule** — measured against, in Q6.
6. **B20's `test_cmd` may refuse every apply-back.** It runs the whole test directory under `timeout=300` (`bench/reference_runner_v3.py:13703–13708`), against your 11273 s suite. The baseline would raise `TimeoutExpired` and return `gate_exec:baseline:TimeoutExpired`. I have not established that the dry-run arm reaches this path and did not execute it. It is one grep for you, and it matters more to B20 validity than anything else in this reply.

TRIAGE | Panel-archive guards gate commits; de-boarded via QUARANTINE | severity=CRITICAL | escalate=NONE | why=founder ruling 2026-12-10 violated on every milestone or ladder-selected commit; fix delivered and seen RED on 2 reversions
TRIAGE | De-boarded guards still redden the full collection the B20 launch predicate reads | severity=NON_CRITICAL | escalate=NONE | why=a panel round can still block a B20 launch until mirrored and recorded; not a commit, so outside the ruling's letter
TRIAGE | Static B20 reachability keeps 0.86 of the board and includes the panel guards | severity=NON_CRITICAL | escalate=NONE | why=the proposed scoping rule does not discriminate; adopting it would leave the over-scope in place
TRIAGE | P1 falsified on passes that mostly predate the tier gate | severity=NON_CRITICAL | escalate=NONE | why=185-pass mean spans 31 days and the tier gate landed 2026-12-09; re-measure on post-change non-milestone passes
TRIAGE | Brief says the full board runs every commit; hook runs the ladder between milestones | severity=NON_CRITICAL | escalate=NONE | why=hooks/pre-commit lines 1717-1742 contradict the claim, and Q4 to Q6 cost figures rest on it
TRIAGE | B20 test_cmd runs all of bench/tests under a 300 s timeout | severity=NON_CRITICAL | escalate=NONE | why=baseline would time out and refuse every apply-back if the arm reaches it; reachability unverified and not executed, hence not CRITICAL
TRIAGE | development_standard docstring still says 4 of 5 UNENFORCED | severity=NON_CRITICAL | escalate=NONE | why=stale prose contradicts status_counts and already caused one wrong report to the founder
TRIAGE | P2 and P5 ceilings left at 116 and 62 after population fell to 114 and 60 | severity=NON_CRITICAL | escalate=NONE | why=ratchet headroom of 2 each is recoverable growth; lower them on the real tree where HEAD is readable

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_the_gate_is_the_blocker_2026-12-10_joint/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
