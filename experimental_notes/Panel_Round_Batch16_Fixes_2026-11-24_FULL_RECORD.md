# The joint panel round on the 3 repairs that unblocked batch 16, 2026-11-24

Record written 2026-11-24T13:30:39+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

WHAT WAS REVIEWED

The 3 repairs that unblocked batch 16, put to the 2 free panel seats on
2026-11-24 under the standing instruction that every batch goes to a free panel
before it lands and that what the panel proposes is tested before any of it is
adopted. The seats were cc2 and fable, both on the Max subscription. PANEL_ONLY
was left unset deliberately, so no paid seat was dispatched and the round cost
0; paid dispatch needs express authorisation and a committed ledger entry,
and neither exists for this round.

WHY A SECOND ROUND ON THE SAME BATCH

Batch 16 had already been through a free panel, recorded as the round of
2026-11-24 at 07:10, and the commit gate's own predicate counted 2 reviewed
rounds since the current HEAD. So the gate was satisfied and no further round was
owed to it. The round was dispatched anyway, on a narrower rule: anything that
changes when a live gate refuses goes to the panel regardless of size, because a
wrong gate change is not visible until it refuses something it should not. One of
the 3 repairs rewrites a guard class that sits on the commit board, so it falls
squarely inside that rule.

WHAT THE 3 REPAIRS ARE

The fourth commit board on this batch ran 340 guards for 3,237.79 seconds and
refused with 3 failures. The failing set was recorded and differenced against the
previous board's manifest rather than compared by count, because 2 runs each
reporting the same number of failures may share all of them or none: 5 of the
previous board's 6 were fixed and stayed fixed, 1 carried over, and 2 were new.

The first repair concerns a producer that estimates what a cheap pre-flight
subset of guards is worth. It tested whether the share of refusals such a
subset would need to catch, 0.985008 for the wider of the 2 candidates, falls
below unity -- which asks whether that share is reachable -- and printed the
answer under wording that asks whether it pays. Those are different questions,
and the verdict flipped between them with no change to any code, because the
denominator of that fraction, the refusal rate multiplied by the mean board
duration, grew from 897.63 to 1060.04 seconds as the board slowed and began
refusing more often. The same producer was also reporting a finding about the world through its
exit code, where the guard reading it treats any exit code other than 0 as the
producer having failed to run.

The second repair concerns a module loader. It registered a module in Python's
module table before executing it, which is necessary, and did not undo that when
execution failed, leaving an empty module under a real module's name. A guard 333
positions later in the board's order imported that name, received the empty
module, and raised an attribute error. It passed in isolation and inside a
93-guard ladder and failed on 2 full boards, which is why no narrower run
reproduced it.

The third repair is to the guard class that reads the first producer, which
previously asserted a direction its own docstring claimed was stable. The direction is what
drifted.

WHY THE ROUND MATTERS MORE THAN ITS VERDICTS

The brief named 5 targets and attacked the reasoning behind each repair rather
than asking for confirmation. 3 of the targets are attacks on the author's own evidence: whether a weakly estimated catch rate was substituted for a better
estimated one to restore a preferred verdict; whether competing processes run
during the measured board contaminated a figure in the direction that supports
the author's own claim; and whether a pre-registered falsification criterion
requires 2 observations outside the entire historical range and is therefore
close to unfalsifiable. The standing rule is that a panel's proposal is a
hypothesis and not a fix, so each finding is reproduced by execution before
anything is adopted or rejected.

WHAT WAS DONE WITH THE FINDINGS

Both seats returned on all 5 targets. cc2 gave 3 UNSOUND, 1 SOUND with a framing
objection, and 1 UNDECIDED. fable gave 2 SOUND, 1 SOUND and incomplete, and 2
UNSOUND. They disagree on target 1, and that disagreement is preserved rather
than smoothed: cc2 holds that the repair substituted a weakly estimated quantity
in a direction favouring its own verdict, while fable judged the arithmetic sound
on 3 independent routes, its own SciPy computation and Wolfram Language agreeing
with the producer to the last printed digit. The Wolfram figures are attributed
to Wolfram Language, as its terms require.

BOTH SEATS INDEPENDENTLY REFUTED TARGET 3, BY DIFFERENT ATTACKS, AND BOTH WERE
RIGHT

The target was a guard class rewritten hours earlier to assert what does not
drift. cc2 applied that class's own mutation discipline and replaced the
break-even denominator with the pass rate where the refusal rate belongs. All 5
tests stayed green. It then derived the blind spot rather than sampling it: the 2
candidate costs are fixed, so their ratio is 8.5139 under any denominator, and
the asserted verdict pair tolerates any multiplicative denominator error between
0.8958 and 1.9942 times the truth. The inversion lands at 0.9836 times, inside
that window. Of the 5 tests, 4 asserted only that headings were present. The
class docstring claimed the arithmetic was cross-checked on 2 routes; no test read
that line, so the claim was false.

The sting cc2 identified is the part worth recording. The producer's own SymPy
route DETECTED the mutant, printing an agreement of 1.61e-02 where a correct
computation agrees to 5.33e-11, 8 orders of magnitude apart, and nothing read it.
That is an addition reaching nothing, inside a guard written to prevent another
instance of the same failure.

Reproduced by execution before anything was adopted: the mutation left the class
at 5 passed, and the producer's agreement figures moved exactly as cc2 reported.

fable attacked the same target differently, with a producer that computes nothing
and asserts its answers. That defeated the first repair as well. Reading the
2-route agreement catches a WRONG computation, because the routes then disagree;
it cannot catch a BYPASSED one, because an absent computation makes the 2 routes
agree trivially. Measured: the hardcoded mutant passed 7 of 7 after the first repair.

3 REPAIRS WERE MADE, EACH TESTED AGAINST BOTH SEATS' ATTACKS

The class now reads the producer's 2-route agreement and binds it below 1e-9; it
CALLS break_even directly on 3 known inputs, comparing against a differently
grouped expression and against SymPy exact rationals, with an anti-vacuity check
that the function responds to its refusal-rate argument at all; and it recomputes
the printed verdict from the producer's own printed figures. Clean, the class is 8
passed. Against cc2's inversion, 2 failed. Against a rate-ignoring arithmetic, 2
failed. Against a hardcoded verdict contradicting its own figures, 2 failed. The
producer was restored byte-identically after every one of those tests.

1 RESIDUAL LIMIT IS STATED IN THE TEST ITSELF RATHER THAN LEFT TO BE FOUND

A hardcoded verdict that currently AGREES with the arithmetic is indistinguishable
from a computed one in any test that reads output, including the new one. fable's
exact mutant is of that kind and still passes 8 of 8. What makes such a mutant
detectable is its inputs moving, and the gate's duration ledger moves by 1 row
per board. The full
repair is to extract the comparison into a callable function so it can be called
rather than read, and that is recorded as owed rather than performed in a
changeset whose commit board is pending.

THE OPERATOR MODIFIED THE TREE DURING THE ROUND, AND THE DISPATCHER SAID SO

2 canonical files were modified while the seats were working: the guard class
under review and the parked-items file. The dispatcher detected both, recorded
that no seat is shown to have touched them, and noted that the operator's own
edits are the ordinary cause. That is correct. The seats worked in sandbox copies
throughout, and the guard edits were made AFTER cc2's finding had been reproduced,
which is the required order: a panel proposal is tested before it is adopted. The
record names it so that a later reader does not have to infer it.

A DEFECT IN THE BRIEF ITSELF, RAISED BY A SEAT

cc2 observed that the excerpts quoted from the parent blind round concern a
different target set. That is accurate. The dispatcher requires 240 contiguous
characters of each parent reply and samples interior positions to check it; the
excerpts were selected to satisfy that check by position, and landed on
unrelated material. The requirement was met and its purpose was not. A joint
brief should quote the parent's reasoning ON THE TARGETS IN FRONT OF IT, chosen by
reading, not by offset.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — the 3 repairs that unblocked batch 16

Round: free seats only, `cc2` and `fable`. `PANEL_ONLY` is unset. 2026-11-24.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `.cdsfl_tmp/precommit_durations.jsonl` | `1c8aea1d42ab435a` | 16040 | 2026-11-24T11:52:24+00:00 |
| `scripts/what_a_cheap_preflight_is_worth_2026-11-17.py` | `7e78d04fda39b75f` | 10526 | 2026-11-24T12:00:28+00:00 |
| `bench/tests/test_the_nineteen_producers_run_2026-11-17.py` | `0b34211dd6329636` | 13693 | 2026-11-24T12:00:18+00:00 |
| `scripts/build_decisions_file_2026-11-07.py` | `1e08200e340e5cd0` | 63404 | 2026-11-24T12:15:52+00:00 |
| `bench/tests/test_a_failed_load_leaves_no_shell_2026-11-24.py` | `331e2cec814e5da9` | 7527 | 2026-11-24T12:15:50+00:00 |
| `scripts/record_the_failing_set_2026-11-22.py` | `782b05fe407a1a06` | 7401 | 2026-11-22T02:37:33+00:00 |
| `scripts/collapse_the_duplicated_amendments_2026-11-24.py` | `b749bbd16f73350f` | 8091 | 2026-11-24T07:45:18+00:00 |

## REVISION WARNING, READ BEFORE REPRODUCING ANYTHING

HEAD is `b968c85c`. The 3 repairs are STAGED AND UNCOMMITTED, because the commit
board refused 4 times and these repairs are what unblock it. So a producer run in
this tree executes the REPAIRED code while `git show HEAD:<path>` shows the
broken code. Where a figure matters, RUN THE PRODUCER YOURSELF and quote what you
saw; do not accept a number typed in this brief. Several quantities here are read
from `.cdsfl_tmp/precommit_durations.jsonl`, which is UNVERSIONED and gains a row
per board, so they drift between your run and mine. Report a drift as a drift.

## REQUIRED SECTION 1 — The question

**Are these 3 repairs correct, or has each one moved a goalpost rather than fixed
a defect?** Artefacts, by path:

- `scripts/what_a_cheap_preflight_is_worth_2026-11-17.py` — repaired producer
- `bench/tests/test_the_nineteen_producers_run_2026-11-17.py` — its rewritten guard
- `scripts/build_decisions_file_2026-11-07.py` — `_load`, repaired
- `bench/tests/test_a_failed_load_leaves_no_shell_2026-11-24.py` — new guard

Board attempt 4 ran 340 guards and refused on 3 failures. The failing set was
recorded and DIFFERENCED against the previous board's manifest with
`scripts/record_the_failing_set_2026-11-22.py`, because a count cannot be
differenced: 2 runs each reporting N failures may share N or 0. Of the previous
board's 6, 5 were fixed and stayed fixed, 1 carried over, and 2 were new.

## REQUIRED SECTION 2 — Use the harness

**Form your answer by RUNNING the instruments, not by describing them.** Each
command below is the evidence; prose about it is not.

    python3 scripts/what_a_cheap_preflight_is_worth_2026-11-17.py
    python3 scripts/record_the_failing_set_2026-11-22.py --help
    python3 -m pytest -q bench/tests/test_a_failed_load_leaves_no_shell_2026-11-24.py
    python3 -m pytest -q bench/tests/test_the_nineteen_producers_run_2026-11-17.py
    git show HEAD:scripts/build_decisions_file_2026-11-07.py | sed -n '55,62p'

**The instrument that bears on target 1 is `gamma`, the decay curve, and it bears
on it by analogy that may not hold — state whether it does.** The pre-flight
argument is a diminishing-returns argument: a cheap subset of guards catches most
refusals, and widening it costs more than it returns. `gamma` is this project's
measure of exactly that shape, and the two-sided gate requires BOTH a flattened
curve and K consecutive empty rounds rather than 1 threshold. **The pre-flight producer uses a SINGLE threshold at unity.** Say whether a two-sided criterion of the same
form as the gate's would have survived the drift that broke the single one, and
whether `gamma` on the ladder's own catch history is computable at all at the
sample sizes available.

## REQUIRED SECTION 3 — Produce a fix, and test it

A finding without a fix is incomplete. **A fix without a runnable falsifier you
have EXECUTED is a hypothesis, not a fix.** Report the exact command and the
output you saw.

**Deliver every fix as a FILE, written INTO the sandbox repository tree at its
real path.** A fix described in prose is not delivered, and a fix written to
scratch space is destroyed when the sandbox is torn down: 2 earlier rounds
returned 0 source files while both seats reported writing working code.

**COMPOSABILITY, as the founder defines it.** 3 repairs are in play and they may
interact. Compose 2 of them ONLY on a DEMONSTRATED advantage over each alone,
where the demonstration is a MEASUREMENT and not a judgement, and PREFER THE
SINGLE FIX wherever it performs as well. Reporting merely that the repairs
compose, conflict or are independent is the weak non-interference reading his
definition explicitly excludes, and it does not answer this section.

### TARGET 1 — is the viability predicate sound, or did I move the goalposts?

The producer tested whether the break-even rate falls below unity and PRINTED
that as `can pay for itself`. Reachability is not viability: a break-even
just under unity is reachable and obliges the subset to catch nearly every
refusal there is, which no guard selection in this project has ever done. The repair compares break-even against a
MEASURED catch rate of 3 of 5 instead, and reports both bounds of its interval.

**ATTACK IT.** That catch rate is n = 5 AND post-hoc: the guard subset was chosen
after seeing which guards failed. I used a weakly-estimated quantity to restore a
verdict that a better-estimated quantity had overturned. Is that a flattering
substitution? What should a viability predicate compare against instead — and is
there an argument that no threshold comparison belongs in this producer at all?

### TARGET 2 — does restoring the previous module mask a real defect?

`_load` registered a module in `sys.modules` before executing it and did not undo
that on failure, leaving an EMPTY module under the real name `task_list_markers`;
a guard 333 positions later imported that name and raised an `AttributeError`.
The repair records any previous module and RESTORES it on failure.

**ATTACK IT.** Restoring makes a failed load invisible downstream. Is there a
caller that NEEDS to know the table was disturbed? Does restoring hide a genuine
double-registration — 2 different files legitimately loaded under 1 name — that
popping would have exposed? And is the root defect that `entry_states(root)`
loads a ROOT-SPECIFIC module under a GLOBAL name at all, which no cleanup fixes?

### TARGET 3 — is `TestThePreflightArithmeticHolds`, as rewritten, now vacuous?

The class that failed asserted a DIRECTION while its docstring claimed no figure
was pinned. The direction is what drifted. The rewrite asserts the 2 questions
staying separated, a 2-route cross-check, the stated post-hoc limit, a declared
expiry, and the exit code reporting whether the producer RAN.

**ATTACK IT.** A guard asserting a producer's own output strings asserts only
that the producer is self-consistent, which is `execute-do-not-grep` in a new
costume. Which of those assertions survives the producer being rewritten to
compute something WRONG while printing the same headings? One of my own
assertions was found green on a deleted line by mutation, because it tested a
substring that 2 printed lines satisfied. Apply that same test to the others.

### TARGET 4 — a contamination I introduced into my own evidence

Entry B218 claims the board's per-guard cost grows, and now has a correlation
test over the durations ledger. **I ran competing pytest processes INSIDE board
attempt 4**, which lengthens it and so inflates its per-guard cost — the
direction that SUPPORTS my own claim. I flagged that row rather than excluding
it.

**ATTACK IT.** Is flagging sufficient or must the row come out? And is a
per-guard trend distinguishable from a change in what gets recorded, when the
window begins at the moment a `guards` field first appeared in the ledger at all?

### TARGET 5 — a criterion that may be unfalsifiable

My first falsification test for that trend had NO POWER: a single new point moves
a rank correlation by at most 1 position, so every swept value gave an identical
coefficient. A bisection also returned its own search floor as a threshold that
does not exist. The replacement requires 2 CONSECUTIVE fast boards.

**ATTACK IT.** The per-guard figure I pre-registered as `fast` sits BELOW every
per-guard cost in the ledger's whole history -- run the producer and read its own
range to see by how much. A criterion requiring 2 observations outside the entire
historical range may be close to unfalsifiable, which is the defect it was written
to cure.

## REQUIRED SECTION 4 — What would refute you

Before concluding on each target, state what evidence would OVERTURN YOUR OWN
answer. A verdict with no stated refutation condition is an opinion, and will be
recorded as one.

## REQUIRED SECTION 5 — Output shape

Return, per target, field by field:

- `target` — 1 to 5
- `verdict` — SOUND, UNSOUND, or UNDECIDED, and nothing else
- `reasoning` — why, in your own words
- `falsifier` — the exact command you ran
- `falsifier_output` — what it printed, quoted
- `refutation_condition` — what would overturn your verdict
- `fix_path` — the repository-relative path of any file you wrote, or `none`
- `figure_drift` — any figure in this brief that your run did not reproduce, with
  both values and the revision each came from

### Disagreement with the brief's own framing

**This section is REQUIRED of every seat and may not be empty.** State, per
target, where you disagree with the reasoning in this brief -- not merely with my
conclusion, but with how I have framed the question. A previous round used the
word 0 times across both seats and left the disagreement detector nothing to
read; the briefing repair that fixed that is being measured again on this round.
Agreement on every target is an acceptable answer ONLY if you say what evidence
would have made you disagree.


## REQUIRED SECTION 7 — THE JOINT HALF: what the other seat said on the blind round

**This round is the JOINT round of `panel_batch16_20261124T071000Z`, which both of
you answered BLIND.** The dispatcher refused to send it as a second blind round
and it was not overridden. Pointing a seat at a log directory is not exposure and
nothing checks that it read it, so each reply is QUOTED here verbatim.

### cc2's blind reply, quoted verbatim from its interior (22553 chars in all)

At about 25 per cent through its reply:

```
oducible** — it is the first 92 determinate rows, window 2026-11-08T22:13:13Z → 2026-11-22T08:00:02Z — so it is a stale window, not a typed figure.

**Target 4.** Premises from B244: classifier A says 20 of 37 HIS; classifier B says **37 of 37** HIS. Then `disagreements = 37 − 20 = 17` by arithmetic, and every disagreement must be (A=MINE, B=HIS) with probability 1. "17 of 17 in one direction" is not an observation; it is an algebraic consequence of B being constant. No dataset with a constant second rater can produce a mixed result, so the sign test's alternative is unfalsifiable and its p-value measures nothing. The quoted `1.525879e-05` is exactly `2⁻¹⁶` (SciPy and Wolfram Language agree to 20 digits). McNemar exact returns the *same* value becaus
```

At about 50 per cent through its reply:

```
s for a condition that can never hold. A hang reported as healthy.
1 failed, 5 passed in 10.60s
```
**Declared substitution.** `ps` is denied in this sandbox (`PermissionError: [Errno 1] Operation not permitted: 'ps'`), so the subject's `_cpu_seconds` returns `None` for every pid here and the file falls back to `psutil.Process.cpu_times` for the *read* while parsing the *threshold* and reusing the *decision rule* from the subject's source. On a machine where `ps` is permitted it exercises the real reader unchanged. Incidentally: under confinement the subject reports `STALLED ... (CPU time unavailable)` — fail-loud, the safe direction, so not a defect.

**(d) `scripts/is_the_pre_board_ladder_worth_its_cost_2026-11-24.py`** (8,642 B) — the missing prod
```

### fable's blind reply, quoted verbatim from its interior (17882 chars in all)

At about 25 per cent through its reply:

```
n 8 of 44 guards). The same epistemic state gets opposite fail-safe directions depending on *where* the ignorance arises. Constructable state: one mode-000 file in the memory folder. Second half: with no sidecar and no `--record` caller, "later runs report only the surfaces whose digest has changed" has never once been true on a real run — the bounding mechanism the module's docstring says prevents "the ladder stops being bounded" is dead code.

**Target 3.** Per attempt: with ladder, E[cost] = L + (1−cq)·B; without, B. Ladder pays iff **cq > L/B**. The brief's rule sets c = 1 silently, which B241's own measurement refutes (board found 5, ladder found 2). With c = 2/5 Wilson [0.117621, 0.769276] and q = 58/119 = 0.487395 Wilson [0.399397, 0.576181]: 
```

At about 50 per cent through its reply:

```
ts are invisible to both the gate and the board as instrumented; GUARDS line 702 now covers this one instance only.

# falsifier

All paths repo-relative; all commands run from the sandbox repo root; outputs pasted verbatim (tails).

1. **`bench/tests/test_the_lossless_check_cannot_fail_2026-11-24.py`** (6 tests: identity fuzz, executed loss case, contiguity fix accepts real shape / refuses quoted and interleaved shapes) + fix in **`scripts/collapse_the_duplicated_amendments_2026-11-24.py`** (`collapse_line` with contiguity refusal).
   `python3 -m pytest -q -p no:cacheprovider bench/tests/test_the_lossless_check_cannot_fail_2026-11-24.py` → `6 passed in 0.27s`
   Post-fix dry-run on the live list: `python3 scripts/collapse_the_duplicated_amendments_
```

**WHAT IS ASKED OF THE JOINT HALF.** You both returned WRONG on target 1, by
different routes. State, in the light of the other seat's reasoning as quoted
above: where you now agree with it, where you still do not, and whether anything
in it changes a verdict you gave blind. **A joint round whose seats simply repeat
their blind positions has added nothing**, and an unchanged verdict is a
legitimate answer only if you say what in the other reply you considered and why
it did not move you. The full replies are in that round's directory if you want
more than these excerpts; the excerpts are here so that nothing depends on your
having gone to look.

## REQUIRED SECTION 6 — Termination

Stop on diminishing returns: stop when a further pass produces no new finding
above the real-world-consequence threshold, and **state how many passes you ran.**
Do not pad to a round number of findings. A target you judge UNDECIDED on the
evidence available is a legitimate answer and is preferred to a guess.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 38 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel panel_batch16fixes_20261124T130557Z) -->

Three passes run. Writing up.

---

# Panel reply — `fable`, batch 16 joint round, 2026-11-24

**Sandbox has no `.git`.** `git show HEAD:...` cannot run here, so I could not read any pre-repair revision. Everything below is measured against the dispatched tree, whose 7 digests I recomputed and which match the stamp table exactly.

Wolfram ran (local kernel, exit 0, numeric output) and is cited where used.

---

## TARGET 1

- **`target`** — 1
- **`verdict`** — UNSOUND
- **`reasoning`** — The repair fixes the right conflation and then substitutes a quantity that is wrong in **two independent ways, both pointing toward the verdict being restored**. (a) **The catch rate is a third object's.** 3-of-5 is the *derived ladder's*; the producer itself says so. It is applied **identically to both candidates**, yet 16 files ⊇ 4 files, so `catch_wide ≥ catch_narrow` by monotonicity. One number for a set and its subset is incoherent independently of how well it is estimated — so the answer to "is that a flattering substitution?" is **yes, and worse than the brief admits**: not merely weakly estimated, but measured on neither candidate. (b) **The denominator is the wrong expectation.** Catching a refusal skips a board *that would have refused*, so the saving is `E[dur | refused]`, not `E[dur]`. Measured over 121 rows: refused 2302.92 s, passed 1975.30 s, all 2137.75 s — refusals run **longer** here, so every break-even was overstated. Both biases push the same way as the conclusion. The derivation `L + (1−rc)B < B ⟺ c > L/(rB)` is correct; only the `B` plugged in is wrong. **Verdict direction survives** (wide 0.914363 still ≫ 0.6) — but the producer's *expiry* claim does not: corrected headroom is **1.0362**, not the printed **1.1163**, a **3.2× overstatement** of how much growth remains before the wide verdict flips. **What a viability predicate should compare against: nothing, in this producer.** A threshold needs a catch rate measured *prospectively on the same subset*; none exists, and n=5 post-hoc on a different subset cannot supply one. So yes — **no threshold comparison belongs here.** Report break-even with its interval and stop; that is the quantity that needs no catch-rate estimate, which the producer's own docstring already argues.
- **`falsifier`** — `python3 scripts/what_a_cheap_preflight_is_worth_2026-11-17.py` (before/after patch) and `wolframscript -code '{1044.15/0.882379, 0.495868*2302.92, (1044.15/0.882379)/(0.495868*2302.92), (1044.15/0.882379)/(0.495868*2137.75)}'`
- **`falsifier_output`** — pre-patch: `break-even 0.115693` / `0.985008`; `must reach 1183.33 s against 1060.04 s today, a further factor of 1.1163`. Post-patch: `mean board GIVEN REFUSED 2302.92 s`; `break-even 0.107396` / `0.914363`; `against 1141.94 s today, a further factor of 1.0362`. Wolfram Language (local Wolfram Engine): `{1183.3350521714592, 1141.94433456, 1.0362458277157682, 1.1163097843822696}`.
- **`refutation_condition`** — A measurement showing refused boards are *shorter* than passed boards (reversing bias b), **or** a prospective catch rate measured on the 4-file subset itself. If the 16 files are not a superset of the 4, the monotonicity argument in (a) dies — the producer never names either file list, so I could not check this, and it is the weakest link in my own answer.
- **`fix_path`** — `scripts/what_a_cheap_preflight_is_worth_2026-11-17.py` (refusal-conditional denominator)
- **`figure_drift`** — `1060.04 s` → **`1141.94 s`** once the denominator is corrected (same revision, same ledger). Ledger row count 121, not the 92 in `cc2`'s quoted window.

---

## TARGET 2

- **`target`** — 2
- **`verdict`** — UNSOUND
- **`reasoning`** — Restoring is the *right* answer to the failure path, and the 6-case guard is good work (the `BaseException`/`SystemExit` case is a real catch). But the brief's own third question answers itself in the affirmative, **and I executed it**: `entry_states(root)` loads a root-specific file under the global name `task_list_markers`, and on the **success** path no cleanup clause runs because nothing failed. With a tmp root holding a 3-line `parse_entries` returning `[]`, `entry_states(tmp)` returned `{}` — *indistinguishable from the failure return* — and `sys.modules['task_list_markers']` became the tmp file, with a later bare `import task_list_markers` answering with the impostor. This is **worse than the defect repaired**: the absent-file route crashed with `AttributeError`; this route returns wrong entries with no symptom. The committed guard's `test_the_real_module_name_survives_a_bad_root` covers only the absent case. On the brief's other two questions: restoring does **not** mask anything a caller needs, because `entry_states` swallows the exception anyway — the information was already gone before `sys.modules` was touched; and popping would **not** have exposed a legitimate double-registration either, since a genuine double-registration lands on the success path, which neither popping nor restoring touches. Secondary, below my materiality threshold and **not** fixed: `_load` leaks one `sys.path` entry per call (grew by 5 over 5 calls) — duplicate identical entries change resolution not at all, only lookup cost.
- **`falsifier`** — `python3 -m pytest -q -p no:cacheprovider bench/tests/test_a_root_scoped_load_never_takes_the_global_name_2026-11-24.py` run against pre-fix and post-fix code
- **`falsifier_output`** — Pre-fix: `3 failed, 1 passed in 0.23s`. Post-fix: `4 passed in 0.34s`. Committed guard unaffected: `6 passed in 0.19s`. **Unplanned corroboration:** during the pre-fix run *pytest's own reporting plugin* broke on the poisoned name — `could not map failures to task-list entries: cannot import name 'unsupported_done_entries' from 'task_list_markers' (/private/.../pytest-8060/test_two_different_foreign_roo0/b/scripts/task_list_markers.py)`. The defect reached a third consumer live, inside the run that was testing for it.
- **`refutation_condition`** — Evidence that no caller ever passes a `root` that both differs from `REPO` and holds a `scripts/task_list_markers.py`. I did not audit every call site; if the success path is unreachable in practice, this drops to a latent defect and the committed repair is sufficient.
- **`fix_path`** — `scripts/build_decisions_file_2026-11-07.py` (root-scoped module name; the global name is **kept** when `root is REPO`, so the production path is byte-identical and the committed restore stays as the failure-path defence) and `bench/tests/test_a_root_scoped_load_never_takes_the_global_name_2026-11-24.py`
- **`figure_drift`** — none

---

## TARGET 3

- **`target`** — 3
- **`verdict`** — UNSOUND — vacuous with respect to the arithmetic, which is what the class is named for
- **`reasoning`** — I applied the brief's own mutation test and **the class survived a semantic inversion**. Replacing `cost_s / (mean_board_s * refusal_rate)` with `(1.0 - refusal_rate)` — the **pass** rate where the **refusal** rate belongs — left all 5 tests green. **Derived, so the blind spot is bounded rather than anecdotal:** the two costs are fixed, so `wide/narrow = 1044.15/122.64 = 8.5139` under any denominator; the asserted verdict pair needs `narrow ≤ 0.230724` and `wide > 0.882379`, i.e. `narrow ∈ (0.103640, 0.230724]`. True value 0.115693 ⟹ **any multiplicative denominator error in (0.8958×, 1.9942×) passes every assertion** — a factor-of-two blind spot, and the inversion lands at 0.9836× inside it. Answering the brief's question directly: of the 5, **four assert nothing about arithmetic at all** (`REACHABILITY`/`VIABILITY` present, `DRIFT:` present, `a further factor of` present, `NOT MEASURED:` present, both `point opposite ways` lines present — all survive any wrong computation that keeps the headings). The fifth pins exact verdict strings, which is the drift the rewrite claims to have removed: it was **relocated and documented, not removed**. And the docstring's claim that "the arithmetic is cross-checked on 2 routes" is among "WHAT IS ASSERTED HERE" is **false** — no test reads it. The sting: **the producer's sympy route detected the mutant** (`agrees to 1.61e-02` against `5.33e-11` clean, 8 orders of magnitude) and **nothing read it**. That is the founder's named failure mode — an addition nothing reaches, this project's record being 11 such defects against 0 harmful removals.
- **`falsifier`** — mutate `break_even`, then `python3 -m pytest -q -p no:cacheprovider bench/tests/test_the_nineteen_producers_run_2026-11-17.py -k TestThePreflightArithmeticHolds` and `... bench/tests/test_the_preflight_cross_check_actually_decides_2026-11-24.py`
- **`falsifier_output`** — Committed class vs mutant: `5 passed, 18 deselected in 7.37s`. My guard vs mutant: `1 failed, 2 passed in 1.50s` → `test_the_two_routes_agree_to_float_noise`. Both green unmutated: `13 passed in 2.01s`. Producer digest restored to `7e78d04fda39b75f` before patching.
- **`refutation_condition`** — A test in that class that fails under *any* denominator error inside (0.8958×, 1.9942×). If one exists and I misread it, the class is not vacuous. I read all 5 and ran the mutation rather than relying on the reading.
- **`fix_path`** — `bench/tests/test_the_preflight_cross_check_actually_decides_2026-11-24.py`
- **`figure_drift`** — none

**Composability, as the founder defines it.** The named property is *detects a wrong break-even formula*. **Guard alone: kills the mutant** (measured). Producer-side exit enforcement alone would also kill it. Composed: still one kill — **no measured advantage over the single fix, so I delivered the single fix only.** Separately, my T1 and T3 fixes *do* compose with a measured advantage on a *different* named property — *margin on the pessimistic claim*. At `cc2`/my blind figure of 2-of-5 (Wilson lower 0.117621), the uncorrected narrow break-even 0.115693 clears it by **1.6%**; corrected, 0.107396 clears it by **8.7%**. The T1 correction makes the verdict the T3 guard protects **5× more robust**, and the committed class stays green with both in (`5 passed, 18 deselected in 7.97s`) — so the pair is justified, not merely coexistent.

---

## TARGET 4

- **`target`** — 4
- **`verdict`** — SOUND on the contamination; the "per-guard" framing is the weak part
- **`reasoning`** — **Flagging is sufficient, and that is a measurement, not a courtesy.** Excluding board attempt 4 moves Kendall tau from **+0.4532 (p = 4.009e-04)** to **+0.4339 (p = 9.446e-04)** and Spearman from +0.6670 to +0.6415. The conclusion is unchanged, so the row is not load-bearing and the honest flag is the right call — and the contaminated row ranks **25th of 29**, not 29th, so it is not even the extreme point. Had exclusion flipped the sign or crossed p = 0.05, the row would have had to come out. On the second question: within the window the *recording* is constant (all 29 rows carry `guards`), so the trend is distinguishable from a recording change — but it is **not distinguishable from the plain duration trend**, and that is the defect in the framing. `guards` moves 330 → 339, a **2.7%** range, while `seconds` moves far more; consequently `seconds` tau is **+0.4828** against per-guard **+0.4532**. Normalising by a quantity that varies 2.7% is near-inert, so "the board's per-guard cost grows" carries essentially no information beyond "the board gets slower," which `why_is_the_board_getting_slower_2026-11-23.py` already establishes at p = 2.697e-34 on 121 rows. B218 as worded claims more than its instrument separates.
- **`falsifier`** — `scipy.stats.kendalltau` / `spearmanr` over `seconds/guards`, `guards` and `seconds` for the 29 rows of `.cdsfl_tmp/precommit_durations.jsonl` carrying a `guards` field, with and without the final row
- **`falsifier_output`** — `rows with guards: 29 of 121 (24.0%)`; `window: 2026-11-22T17:41:07Z -> 2026-11-24T11:52:24Z`; `per-guard Kendall tau +0.4532 p=4.009e-04`; `guards count Kendall tau +0.7411 p=6.406e-07`; `seconds Kendall tau +0.4828 p=1.479e-04`; excluding last row `per-guard Kendall tau +0.4339 p=9.446e-04`; `contaminated row per-guard 9.6224 ; rank 25 of 29`
- **`refutation_condition`** — Exclusion flipping the sign or pushing p above 0.05 would force the row out. A window in which `guards` varies widely (say 100 → 400) would make the per-guard normalisation informative and rescue the framing.
- **`fix_path`** — none (the contamination needs no code change; the framing needs a wording change to B218, which is the founder's to make)
- **`figure_drift`** — Brief says attempt 4 **"ran 340 guards"**; the ledger row for `b968c85c` records **`guards: 339`**, while `why_is_the_board_getting_slower_2026-11-23.py` prints `guards on the board NOW: 340`. Same revision, two values — a 340-guard board recorded as 339, or a guard added after the row was written.

---

## TARGET 5

- **`target`** — 5
- **`verdict`** — UNDECIDED
- **`reasoning`** — **The artefact is not in the dispatched tree.** `grep -rnE "FAST_|fast_board|2 consecutive|two consecutive|consecutive_fast"` over `scripts/` and `bench/` returns no pre-registered per-guard threshold and no two-consecutive-boards criterion; `why_is_the_board_getting_slower_2026-11-23.py` prints no per-guard figure and no `fast` cut. I will not rule on code I cannot read, and the brief instructs me to run the producer rather than accept its numbers. **On the substance, as described, the worry is correct and I can bound it.** Per-guard cost over all 29 recorded boards spans **8.0181 to 10.0091 s/guard** (median 8.8822, 5th percentile 8.0785). At any threshold at or below the historical minimum, **0 of 29** boards qualify; the Clopper–Pearson 95% upper bound on a single board qualifying is **0.119445**, so two consecutive is bounded by **0.014267** under independence. **And independence is the optimistic assumption.** The measured trend is *upward* (tau +0.4532), so P(falling below the all-time minimum) **decreases as data accumulates**: the criterion is made progressively less satisfiable by the very trend it was written to falsify. A test whose power is driven toward zero by its own alternative hypothesis is not a replacement for a test with no power — it is the same defect with a longer horizon.
- **`falsifier`** — `grep -rnE "FAST_|fast_board|2 consecutive|two consecutive|consecutive_fast" scripts/ bench/`; then `proportion_confint(0, 29, method="beta")` over the per-guard series
- **`falsifier_output`** — grep: no per-guard threshold or two-consecutive criterion in `scripts/` or `bench/`. `n=29 min=8.0181 p5=8.0785 median=8.8822 max=10.0091 s/guard`; `T=8.0181 ... 0 of 29 historical boards below it`; `0 of 29 ... Clopper-Pearson [0.000000, 0.119445] -> P(2 consecutive) <= 0.014267`
- **`refutation_condition`** — Producing the criterion's source would move this to SOUND or UNSOUND immediately. If the pre-registered figure sits *above* 8.0181 — say at the median — the criterion is ordinarily satisfiable and my bound does not apply. If it is expressed as a *relative* cut (e.g. below the trailing 10-board mean) rather than an absolute one, the trend argument dissolves entirely.
- **`fix_path`** — none
- **`figure_drift`** — The brief says "run the producer and read its own range"; **no dispatched producer prints a per-guard range.** I computed it from the ledger directly: 8.0181–10.0091 s/guard, n = 29 of 121 rows.

---

## REQUIRED SECTION 4 — refutation conditions

Stated per target above, in `refutation_condition`. The two I consider genuinely exposed: Target 1 depends on 16 files ⊇ 4 files, which **neither the producer nor the brief states** and I could not verify; Target 2 depends on some caller actually passing a foreign root that holds a task-list file, which I did not audit.

---

## Disagreement with the brief's own framing

**Target 1.** The brief frames this as a trade between a well-estimated and a weakly-estimated quantity — "I used a weakly-estimated quantity to restore a verdict." That framing concedes too little and so points at the wrong repair. The defect is not that n = 5 is small; it is that the quantity belongs to **a third object** and is applied to a set and its own subset at the same value. A sample of 500 measured on the derived ladder would be equally inadmissible for the 4-file subset. Framing it as an estimation-quality problem invites the fix "get more data," when the correct fix is "measure the right object or drop the comparison."

**Target 2.** The brief asks three questions and buries the decisive one third. "Is the root defect that `entry_states(root)` loads a root-specific module under a global name at all" is not a coda to the restore-versus-pop debate — it **subsumes** it. Restore and pop are two answers to a question that should not arise. I disagree with any ordering that makes the naming defect the afterthought, because that ordering is what let a repair ship covering six failure cases and zero success cases.

**Target 3.** The brief asks "which of those assertions survives the producer being rewritten to compute something **wrong**." That phrasing suggests the answer is a subset. Measured, it is **near-total**: four of five assert nothing about arithmetic, and the fifth has a factor-of-two blind spot. More importantly the brief does not ask the question its own evidence raises — *why did the working second route not decide?* The producer computes the mutant-killer and discards it. That is a bigger finding than the guard's vacuity and the brief's framing has no slot for it.

**Target 4.** The brief asks whether flagging is "sufficient or must the row come out," as if that were a matter of principle. It is a matter of measurement, and I made it: exclusion moves tau by 0.019. My disagreement is with the implied standard — contamination that does not move the conclusion is correctly flagged, and a rule requiring removal regardless would discard evidence to buy an appearance of rigour, which is the inverse of the additive standard.

**Target 5.** The brief says "run the producer and read its own range." No dispatched producer prints that range. Instructing a seat to read a figure off an instrument that does not emit it is the same category as the finding under review: a check nobody executes. I had to compute the range from the ledger, which means the brief's own evidential route was untested before dispatch.

**What would have made me agree** where I did not: for Target 1, a stated superset relation plus a prospectively measured catch rate for the 4-file subset; for Target 3, one assertion on the sympy agreement — which is exactly the fix I delivered, and it is three lines.

---

## REQUIRED SECTION 7 — the joint half

**On `cc2`'s reply.** The quoted excerpts are from a *different* target set (B244 classifiers, a sign test on 17 of 17, `scripts/is_the_pre_board_ladder_worth_its_cost_2026-11-24.py`) — that is the `panel_b14_b17` round, not batch 16's targets 1–5. So the excerpts do not bear on target 1 as this brief numbers it, and I say so rather than manufacture a convergence. **What does transfer is `cc2`'s method, and it changed how I worked this round.** Its core move — *"17 of 17 in one direction is not an observation; it is an algebraic consequence of B being constant,"* so *"the alternative is unfalsifiable and its p-value measures nothing"* — is structurally identical to what I found on target 3: a verdict that is an algebraic consequence of fixed inputs rather than a measurement. I derived the (0.8958×, 1.9942×) blind band instead of merely reporting the surviving mutant **because** that excerpt demonstrates that showing a test *cannot* discriminate beats showing it *failed once*. Credit where due. I also adopt its declared-substitution discipline: my `ps`-free equivalent is the no-`.git` disclosure at the top.

**On my own blind reply, which is the one that moves a verdict.** My blind round derived the same cost model the repaired producer uses — `E[cost] = L + (1−cq)·B`, pays iff `cq > L/B` — and flagged that "the brief's rule sets c = 1 silently," which is precisely the reachability/viability conflation this repair addresses. **So the repair's direction is one I independently reached, and I now agree with it more than I did blind.** But I measured the ladder at **2 of 5**, and the repaired producer uses **3 of 5**, both cited to the same ladder. One of those is wrong and the brief does not acknowledge the discrepancy. **I tested whether it matters, and it does not:** at 2-of-5 (Wilson [0.117621, 0.769276]) both candidates keep their verdicts at both bounds, so my blind figure would not have overturned the repair's conclusion. **That refutes my own expectation** — I ran it expecting the narrow subset's pessimistic claim to collapse at 2-of-5, and it survives, with 1.6% margin uncorrected and 8.7% corrected. I record the discrepancy as an unresolved provenance question, not as a defect in the verdict, and it is the one place where my blind position got *weaker* on contact with the evidence.

**Target 1 verdict, unchanged at UNSOUND, by a different route than blind.** Blind, I objected to `c = 1`. The repair fixes that. I now object to the *replacement* — wrong object, and the wrong expectation in the denominator. Nothing in either reply moved me off UNSOUND, but the reason is new and the old reason is now satisfied, which is the only honest form an unchanged verdict can take here.

---

## REQUIRED SECTION 6 — Termination

**Three passes.** Pass 1 ran the dispatched instruments and the ledger. Pass 2 was adversarial: the break-even mutation, the `_load` success-path probe, the per-guard exclusion test. Pass 3 built and falsified the fixes both ways. A fourth pass surfaced only the `sys.path` leak, which I measured (grew by 5 over 5 calls) and judged **below** the §6 real-world-consequence threshold — duplicate identical `sys.path` entries change resolution not at all — so I did not fix it and I am not reporting it as material. That is the diminishing-returns stop: one pass, one immaterial observation.

**Three UNSOUND, one SOUND-with-a-framing-objection, one UNDECIDED.** The three repairs are not goalpost-moves in intent — each identifies a real defect and moves in the right direction. Two of them stop short of the defect's actual boundary: target 2's repair covers six failure cases and zero success cases on the same function, and target 3's rewrite relocates a drifting assertion while leaving a factor-of-two arithmetic blind spot that the producer's own second instrument already detects. Target 1's repair trades a reachability error for a cross-object substitution, and its stated expiry headroom is 3.2× too generous.

**Four files written into the sandbox tree at their real paths:**

| path | what |
|---|---|
| `scripts/build_decisions_file_2026-11-07.py` | root-scoped module name in `entry_states`; global name retained for `root is REPO`, so the production path is byte-identical and the committed restore is kept |
| `bench/tests/test_a_root_scoped_load_never_takes_the_global_name_2026-11-24.py` | 4 tests; fails 3/4 pre-fix, passes 4/4 post-fix |
| `scripts/what_a_cheap_preflight_is_worth_2026-11-17.py` | refusal-conditional denominator; corrects the stated expiry headroom 1.1163 → 1.0362 |
| `bench/tests/test_the_preflight_cross_check_actually_decides_2026-11-24.py` | 3 tests; kills the mutant that all 5 committed assertions passed |

All green together (`13 passed`), and the committed guard class stays green with both producer fixes in (`5 passed, 18 deselected`). Nothing was disabled, weakened, skipped or removed.

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 66 recorded tool call(s).

<!-- verbatim-begin: fable (panel panel_batch16fixes_20261124T130557Z) -->

All evidence is in hand. Three passes ran: (1) instruments + artefact reads, (2) falsifiers, (3) fixes + guards + mutant kills + byte-identical restores. A fourth re-examination pass produced nothing new above the materiality threshold — terminating there.

---

# PANEL REPLY — fable seat, `panel_batch16fixes_20261124T130557Z`

**Declared substitutions.** This sandbox has no `.git`, so `git show HEAD:scripts/build_decisions_file_2026-11-07.py` cannot run; the pre-repair behaviour is instead witnessed by the attempt-4 board log on disk (`.cdsfl_tmp/board_durations_20261124T115224Z.log` names all 3 failures, including the census `AttributeError` and the old `test_the_wide_subset_is_refused_on_arithmetic`). All 7 dispatch sha256 stamps recomputed and **matched exactly**. Wolfram ran (local kernel) as second falsifier; result attributed below to Wolfram Language.

---

## TARGET 1 — viability predicate

- **verdict**: SOUND
- **reasoning**: The arithmetic reproduces on 3 independent routes (producer's numpy/sympy, my SciPy, Wolfram Language: wide break-even 0.985009, narrow 0.115694, Wilson for 3/5 = [0.230724, 0.882379]). The attack — n=5, post-hoc, flattering substitution — **fails on the direction**, and I proved it rather than judged it: the joint verdict pair (narrow pays at the Wilson LOWER bound ∧ wide fails at the UPPER bound) is invariant over k ∈ {2, 3, 4} of 5. My own blind reply used c = 2/5 from B241; the repair uses 3/5; **the verdicts are identical at both**, so the dispute over which measurement is right is immaterial to the conclusion. The wide-fails half holds for every k except 5/5. A threshold comparison does belong here: it compares two *measured* quantities at their interval bounds with a declared expiry, which is the correct form for a drifting-quantity verdict. The real residue is provenance: "entry B251" exists nowhere in the task list, so the 3-of-5 constant violates `measured-rate-travels-with-its-script` — a defect in evidence discipline, not in the predicate.
  **The gamma question, answered as asked: the analogy does not hold.** Gamma is the Duane NHPP depletion exponent over rounds of review of *one* artefact with a finite defect pool (docs/GLOSSARY.md); the pre-flight argument is a cross-sectional cost curve over guard-subset *width*, where each board is a new artefact and nothing depletes. And it is not computable at these sample sizes: a log-log regression on a 5-observation catch history has df = 3; on a synthetic monotone history I measured slope SE 0.106, 95% CI [0.387, 0.978] — wider than the entire gap between the gate's advisory (0.30) and terminate (0.45) tiers, so even where it computes it cannot discriminate them. **A two-sided criterion of the gate's form would NOT have survived the drift**: two-sidedness defends against noise oscillating around a threshold, and this drift is monotone (board-duration Kendall tau 0.771, p ≈ 5e-36) — it would have delayed the flip, not prevented it. The repair's actual form (interval-bound robustness + printed expiry margin) is the right replacement; a gamma-form gate here would be false rigour.
- **falsifier**: `python3 scripts/what_a_cheap_preflight_is_worth_2026-11-17.py`; `python3 /tmp/t145_analysis.py`; `wolframscript -code '...'`
- **falsifier_output**: producer: `narrow : pays at the point estimate True, and at the LOWER bound True / wide : pays at the point estimate False, and at the UPPER bound False`. Sensitivity: `k=2: narrow_lower_pays=True wide_upper_fails=True … k=4: True True; k=5: wide_upper_fails=False`. Wolfram Language: `{0.9850087709039878, 0.1156936030873582, {0.230724, 0.882379}}`.
- **refutation_condition**: a committed catch-rate measurement of 0 or 1 of 5 (narrow half unproven) or 5 of 5 (wide half overturned); or a producer for B251 showing a k outside {2,3,4}.
- **fix_path**: `bench/tests/test_the_preflight_output_matches_its_own_arithmetic_2026-11-24.py` (also serves target 3; binds printed figures to computation)
- **figure_drift**: none — 121 rows, 0.495868, 0.985008 reproduced exactly against the stamped ledger.

## TARGET 2 — `_load` restore-on-failure

- **verdict**: SOUND — and incomplete, with the gap confirmed by execution and repaired.
- **reasoning**: Restoring masks nothing: the invisibility downstream is produced by `entry_states`' own `except Exception: return {}`, which is its documented contract ("a missing marker file costs a flag and never the file") — no caller needs to know the table was disturbed, because the empty dict *is* the signal. Nor does restoring hide a legitimate double-registration: nothing in the tree loads two different files under `task_list_markers` on purpose. **But the brief's third attack question is the live one, and the answer is yes**: the root defect is loading a root-specific file under a global name, and the staged repair covers only the path that *raises*. I demonstrated by execution that a **successful** `entry_states(tmp_root)` against a root carrying its own valid `task_list_markers.py` replaces the real module in `sys.modules` permanently — the same 333-guards-later poisoning, through the door the repair did not close. Fixed: non-canonical roots now load under a path-digest-derived private name; the canonical root's behaviour is byte-identical (additive; the staged guard's 6 tests still pass unmodified).
- **falsifier**: `python3 /tmp/t2_success_poison.py` (pre-fix, then post-fix); `python3 -m pytest -q bench/tests/test_a_successful_load_cannot_shadow_the_real_name_2026-11-24.py bench/tests/test_a_failed_load_leaves_no_shell_2026-11-24.py`; `python3 -m pytest -q bench/tests/test_his_copy_carries_the_entrys_status_2026-11-21.py`
- **falsifier_output**: pre-fix: `FALSIFIED: a successful entry_states(tmp_root) replaced the real task_list_markers in sys.modules; … (module file: /var/folders/…/tmp2rk65yc_/scripts/task_list_markers.py)`. Post-fix: `clean: success path does not poison the global name`; `10 passed in 0.30s`; `19 passed in 56.26s`.
- **refutation_condition**: a demonstration that some caller requires `entry_states(non-canonical root)` to warm the global name, or that `task_list_markers.py` self-imports by its global name (checked: it does not).
- **fix_path**: `scripts/build_decisions_file_2026-11-07.py` (edited in place) + `bench/tests/test_a_successful_load_cannot_shadow_the_real_name_2026-11-24.py`
- **figure_drift**: B250 cites `scripts/the_failed_load_mutations_2026-11-24.py` ("3 of 3 mutations red") — **absent from the tree**.

## TARGET 3 — is the rewritten guard class vacuous?

- **verdict**: UNSOUND
- **reasoning**: Answered by mutation, not by reading: I replaced the producer with a mutant that **computes nothing** — no ledger read, no arithmetic, hardcoded booleans under the same headings — and all 5 tests of `TestThePreflightArithmeticHolds` passed (`5 passed in 0.46s`). So the brief's suspicion is exact: *none* of the assertions — separation, direction-at-bounds, expiry, exit code, post-hoc limit — survives the producer being rewritten to compute wrongly while printing the same strings. It is `execute-do-not-grep` in a new costume: the subprocess is executed, but what is asserted of it is string self-consistency. The compensating control B249 claims ("5 of 5 mutations red", `scripts/the_preflight_viability_mutations_2026-11-24.py`) is **not in the tree**, so nothing on the board catches this mutant. The class is not worthless — the exit-code contract and direction-as-printed are real regression surfaces — but the load-bearing property, that the printed verdict *is* the arithmetic, was unguarded. Fix delivered: an in-process guard recomputing the break-evens from the module's own `determinate_rows()`/`break_even()` and requiring the printed figures to match to 1e-5 — green on the real producer, red on the mutant, no figure pinned (expected values move with the ledger).
- **falsifier**: mutant swap + `python3 -m pytest -q "bench/tests/test_the_nineteen_producers_run_2026-11-17.py::TestThePreflightArithmeticHolds"` + byte-identical restore; then same probe against the new guard.
- **falsifier_output**: against mutant: `5 passed in 0.46s`; restore `sha256 7e78d04fda39b75f…` (matches dispatch stamp). New guard: real producer `1 passed in 2.12s`; mutant `1 failed in 0.20s`.
- **refutation_condition**: production of the missing mutation harness showing a compute-nothing mutant red on the board as staged; or a demonstration that my mutant fails some other board guard (it does fail `test_a_no_argument_producer_runs_clean`'s needle? No — it prints `break-even`, so it passes that too; the refutation would need a different mechanism).
- **fix_path**: `bench/tests/test_the_preflight_output_matches_its_own_arithmetic_2026-11-24.py`
- **figure_drift**: B249's "5 of 5 mutations red" has no producer on disk to reproduce.

## TARGET 4 — the contaminated row

- **verdict**: SOUND
- **reasoning**: Flagging versus excluding is settled by computing the exclusion, which neither flag nor removal alone does. Over the 29 ledger rows carrying a `guards` field: Kendall tau 0.4532 (p 4.01e-04) with all rows; 0.4339 (p 9.45e-04) without the flagged 11:52:24 row; **0.3043 (p 4.38e-02) excluding every ≥3000 s board of 2026-11-24**. The per-guard growth survives even the harshest exclusion, so the contaminated row does not carry the conclusion and flagging was sufficient *for the direction* — though the flag alone was an assertion, and it is now a measurement (producer delivered). On the window confound: within the uniformly-recorded window alone the trend is positive and significant, so the per-guard trend **is** distinguishable from a change in what gets recorded — by refusing to reach outside that window, which the producer now states as its limit. The recorded `guards` values run 330→339 (not flat), so per-guard normalisation is doing real work.
- **falsifier**: `python3 scripts/the_per_guard_trend_survives_exclusion_2026-11-24.py`; `python3 -m pytest -q bench/tests/test_the_exclusion_producer_runs_2026-11-24.py`
- **falsifier_output**: the three tau/p lines above; `the positive trend survives exclusion at alpha 0.05: True`; `2 passed in 1.14s`.
- **refutation_condition**: an exclusion set, justified on contamination evidence I have not seen, under which tau's p exceeds 0.05 — the strict variant is already at 0.044, so one more legitimately excluded long board could overturn this.
- **fix_path**: `scripts/the_per_guard_trend_survives_exclusion_2026-11-24.py` + `bench/tests/test_the_exclusion_producer_runs_2026-11-24.py`
- **figure_drift**: brief: attempt 4 "ran 340 guards"; its ledger row records `guards: 339` (the hook counts 340 *now* — two instants, two values). B249: attempt 4 "refused after 3,237.79 s"; the ledger row records 3262 s (pytest phase vs whole board, presumably — both exist, neither is labelled).

## TARGET 5 — the replacement criterion

- **verdict**: UNSOUND
- **reasoning**: The ledger's own per-guard range is [8.0181, 10.0091] s/guard and the last 5 boards sit at 9.27–9.65. Any "fast" figure below 8.0181 — which the brief states the pre-registered figure is — requires **2 consecutive all-time records** to fire. That criterion tests "the growth reversed below everything ever observed", not "the growth stopped"; under the measured monotone trend it is unfalsifiable in exactly the practical sense the first test was, but in the opposite direction: the rank test had no power against a continuing trend, this has no power to *detect a stop*. I could not find the pre-registered figure or the criterion anywhere in the tree (no staged artefact carries it), so the claim also lacks a producer — reported as an absence, not an error. Fix delivered: `stopped()` — 2 consecutive boards each below the median of the 10 preceding — which fires readily under exchangeability (each board is below that median with probability ≈ 1/2) and never on a monotone rise; both properties executed, not asserted.
- **falsifier**: `python3 /tmp/t145_analysis.py` (range, last-5); `python3 -m pytest -q bench/tests/test_the_exclusion_producer_runs_2026-11-24.py::test_the_stop_criterion_fires_on_no_growth_and_not_on_growth`
- **falsifier_output**: `per-guard range [8.0181, 10.0091] s/guard … last 5: [9.6084 9.5331 9.2725 9.649 9.6224]`; criterion test passed (fires on flat series, silent on growing).
- **refutation_condition**: the pre-registered figure turning out to sit *inside* the historical range (the brief's claim that it sits below all history is the premise of my verdict and I could not independently verify it); or a named mechanism by which a genuine fix would plausibly produce 2 consecutive sub-8.018 boards, which would restore the original criterion's power.
- **fix_path**: `stopped()` in `scripts/the_per_guard_trend_survives_exclusion_2026-11-24.py`, executed by its test
- **figure_drift**: the criterion and its pre-registered figure exist in no staged artefact I could find — only in this brief.

---

## Composability (as the founder defines it)

The three repairs were tested for composed advantage, and **in one place composition is demonstrated, by measurement**: the T2 restore-on-failure repair and my success-path fix compose — the falsifier run matrix is (neither: fails on failure-path AND success-path), (staged repair alone: `FALSIFIED` on success-path), (both: `clean` + 10 guards green) — neither alone closes both doors on the same mechanism, and the measurement is the pre/post falsifier output quoted under target 2. Everywhere else the single fix is preferred and composition is declined: the T3 arithmetic-binding guard performs as well alone as any rewrite of the staged class (mutant red, real green), so the staged class is left untouched; the T4/T5 producer stands alone. No composed fix was adopted on coexistence grounds.

## Disagreement with the brief's framing (required, per target)

1. **T1**: the brief frames `gamma` as "this project's measure of exactly that shape". It is not — gamma is a *temporal depletion* exponent over rounds on one artefact; the pre-flight question is a *cross-sectional* cost curve over subset width with no depleting pool. The analogy fails at the object level before sample size is even reached, and the two-sided-gate question inherits the category error: the gate's form answers noise, this defect was trend.
2. **T2**: "Restoring makes a failed load invisible downstream" locates the invisibility on the wrong line — `entry_states`' own `except Exception: return {}` is what makes failure silent, by documented design. The restore changes *nothing* about visibility.
3. **T3**: the brief groups all five assertions as candidates for the same vacuity. They are not one class: the exit-code assertion is an interface contract, not a grep; the vacuity is confined to arithmetic-vs-output, which is why the right fix binds those two rather than rewriting the class.
4. **T4**: "is flagging sufficient or must the row come out" is a false dichotomy — the correct instrument is the sensitivity analysis reporting both, which neither option alone is. I answered the question the evidence supports rather than choosing a horn.
5. **T5**: "which is the defect it was written to cure" — no: the first test had no power against a *continuing* trend; the replacement has no power to detect a *stopped* one. Opposite error directions, and conflating them invites curing one by reinstating the other.

## REQUIRED SECTION 7 — the joint half

On the blind round's target 1 I used **c = 2/5** (B241's board-found-5/ladder-found-2) where the repair uses 3/5. Having now computed the full k-sensitivity: **the verdict pair is identical at 2/5 and 3/5** (both interval bounds), so the disagreement between my blind figure and the repair's is immaterial to the direction — my blind route was wrong about which measurement governs, and it would not have mattered. That is the concrete thing the joint half changed: I withdraw the implication that the c-value choice was load-bearing.

On cc2's quoted reasoning: its blind target-4 arithmetic **verifies** — 2⁻¹⁶ = 1.52587890625e-05 exactly, and with a constant second rater all 17 disagreements are one-directional by algebra, so the sign test's alternative is indeed unfalsifiable; I adopt that argument wholesale, and it sharpened my own practice this round (target 5 is the same genus: a test whose rejection region the data-generating process cannot reach). I also adopt cc2's window discipline — "the first 92 determinate rows, window X→Y — a stale window, not a typed figure" — which is why my figure_drift entries carry windows. **Where I still disagree with cc2**: its aside that the watchdog's `STALLED … (CPU time unavailable)` under confinement is "fail-loud, the safe direction, so not a defect". B245's own record shows a false STALLED instructs a pause on *healthy* work and "a false positive is how a correct rule stops being enforced" — fail-loud is only safe where a human reads it; under automation it is the costly direction. That disagreement is preserved, not resolved. Nothing in cc2's excerpts moves any verdict above; the c-value withdrawal is the one change, and it was forced by my own computation, prompted by the juxtaposition.

## REQUIRED SECTION 6 — termination

**3 passes run** (instruments+reads; falsifiers; fixes+guards+mutant-kills+restores), plus a convergence re-examination that surfaced nothing new above the real-world-consequence threshold. Material findings: 2 (T2 success-path pollution, CONFIRMED and fixed; T3 guard vacuity against a compute-nothing mutant, CONFIRMED and fixed), plus 2 evidence-discipline absences (both cited mutation harnesses and "entry B251" missing from the tree). Files delivered into the sandbox tree: 4 new (`bench/tests/test_a_successful_load_cannot_shadow_the_real_name_2026-11-24.py`, `bench/tests/test_the_preflight_output_matches_its_own_arithmetic_2026-11-24.py`, `scripts/the_per_guard_trend_survives_exclusion_2026-11-24.py`, `bench/tests/test_the_exclusion_producer_runs_2026-11-24.py`) and 1 edit (`scripts/build_decisions_file_2026-11-07.py`). Every staged artefact under review restored byte-identical to its dispatch stamp except the one deliberately repaired, and every delivered test executed green in this session.

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/panel_batch16fixes_20261124T130557Z/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
