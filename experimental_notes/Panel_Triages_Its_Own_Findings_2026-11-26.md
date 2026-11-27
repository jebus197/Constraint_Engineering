# The panel now triages its own findings

**Date:** 26 November 2026. Companion to the spoken delivery
`~/Desktop/CDSFL_tts/Panel_Triages_Its_Own_Findings_2026-11-26.txt`, re-rendered
rather than copied.

## The question that was asked, and the answer

The founder's instruction of 26 November contained a question with a question
mark: whether the panel-review models and the experiments already generate their
own severity rating, *"as you claimed they already do?"*. It was checked rather
than affirmed, and the answer was no.

Across the project's entire panel history, **0 of 338 seat replies carried a
severity the seat itself chose**, Wilson 95% [0.000000, 0.011238],
Clopper-Pearson [0.000000, 0.010855], the upper bound agreeing on 2 independent
routes to 1.73e-18. Producer:
`scripts/the_seats_triage_their_own_findings_2026-11-26.py`.

The cause was never visible from inside the dispatch path. The output contract
each seat receives listed 6 numbered fields and not 1 was a severity, and both
brief builders contained the string `severity` exactly 1 time each — in both
cases a comment naming a *different* brief's filename. No seat had ever been
asked.

Severity did reach the ticket store, on **198 of 3726 tickets = 0.053140**,
Wilson [0.046387, 0.060814]. Every one was stamped after the fact by CC1 reading
a reply, never by the seat that found the defect.

## Where the original claim was right

The claim was correct about the **experiments** and wrong about the **panel**,
and the instruction treats the 2 as 1 thing. A reference run does produce
severities — the archive's 36,928 scored values and
`CRITICAL_SEVERITY_THRESHOLD` in `bench/reference_runner_v3.py`. A panel seat
produced none.

## What was built

| layer | where | why there |
|---|---|---|
| the ask | `SYSTEM` in `bench/confer_maths_panel_2026-09-05.py` | 1 brief builder exists *per round*, hand-authored, so a rule in a builder reaches exactly 1 round |
| the format | literal marker `TRIAGE \| … \| severity=… \| escalate=… \| why=…` | a parser reading severity from prose is a text classifier over a living record, measured 2026-11-23 as wrong on 3 of 22 items in both directions |
| the 3rd axis | `escalation`, `escalation_why` on `Ticket` | severity is how much it matters, `blocks` is what it stops, this is who settles it |
| the partition | `his_queue()` / `my_queue()`, and `workable()` excludes his | an item awaiting his ruling cannot be worked here however much effort is spent |
| the visibility | `hooks/ticket_queue_gate.py` prints his queue on every refusal | an escalation set inflated to open the gate is visible in the message it would hide behind |

Guard: `bench/tests/test_the_seats_triage_their_own_findings_2026-11-26.py`, 26
tests. Mutations: `scripts/the_triage_axis_mutations_2026-11-26.py`, **7 of 7
red**.

## 5 categories, not 4, and the 5th is deliberate

His 26 November message and the standing goal each name 4 categories whose
decisions are his, and 3 coincide exactly: safety, legal-ethical, genuine
computational irreducibility. **The 4th differs.** The standing goal says *"a
fundamental change in how CDSFL works as a whole"*; the 26 November message says
*"negatively impact the systems performance and it's core objectives and
specification"*.

Those are not the same predicate — a fundamental change may be an improvement
carrying no negative impact, while a performance regression need not be
fundamental. Both are present, as `FUNDAMENTAL` and `SPEC_OR_PERFORMANCE`, so
nothing either reading would send him is withheld. The divergence is raised for
him rather than resolved by guess.

## A mutation found a gap in the guard

Reverting each layer in turn, 6 of 7 reversions turned the guard red. The 7th
did not, and the gap was real: removing the instruction sentence from `SYSTEM`
left the guard passing on 25 tests, because every assertion checked the **format
line**, which lives in a separate string literal and survived. A seat would have
received a pipe-delimited format with nothing telling it to fill 1 in. The
assertion was added; the harness now reports 7 of 7 red.

## 4 instrument defects found while landing the batch

1. **`ticket_id` and `ticket_ref` read the `task_ref` field only**, while
   `TicketStore.by_task_ref` resolves through the field *or* an alias note. **27
   of 3727 tickets = 0.007244**, Wilson [0.004984, 0.010520], are alias-only —
   and B20, the goal entry, is among them. Fixed with the alias as a *fallback*,
   never an override: measured across all 423 known entry codes, **422 resolve
   byte-identically, 1 gap filled, 0 changed**.
2. **A `frx` count pinned at 1 on a growing corpus.** He has used the marker 11
   times, each a distinct annotation, including his own "this is my first use"
   note. Replaced by a floor plus a fixed anchor on that first use — strictly
   stronger, and consistent with the floor its own sibling assertion already
   used.
3. **A roster leak test matched a bare substring.** `"C1 "` occurs inside the
   descriptor *"make CC1 a CDSFL-bounded model"*, so a DONE entry was reported
   as leaking into the open roster while **not 1 of 68 rows** had a code starting
   with C. Replaced by a row-code anchor, and the sibling test with the same
   weakness in the false-*pass* direction was repaired too.
4. **An oracle built on a stale premise about a file format.** Detailed below.

## The oracle that called his words the report's

`survey()` in
`scripts/his_commonest_annotation_was_read_as_a_heading_2026-11-08.py` builds its
ground truth on the premise that a line present in the surviving generated
original must be the report's. That premise predates Rule 35 of the note
standard, which made `#` his marker *inside* a report: the morning report now
renders each decision as `* ` prose followed by his verdict on a `#` line.

So his own words appeared in the generated original and were classified as
report prose. The producer reported precision **80 of 82 = 0.975610** and printed
*"The rule is too loose and must be narrowed before use."* The rule was not too
loose — the oracle was wrong, and the instrument was about to be narrowed to
agree with mistaken ground truth, which would have discarded his annotations to
make a measurement look right.

The fix exempts any line the report itself attributes to him. It was falsified
before adoption, and the falsifier found a real counter-case: of 7 `#` lines
across 701 originals, 2 in `FORMAT_TEST_Asterisks_2026-11-03.txt` genuinely are
report prose. That file has no response file, so the oracle never consults it.
Precision became **82 of 82 = 1.000000**, Wilson [0.955249, 1.000000].

## What is flagged rather than fixed

- **`hooks/ticket_queue_gate.py` has been paused on his own instruction since 29
  October** — 28 days in which it prodded about nothing. Resuming takes his
  explicit word, so it is left paused.
- **A FALSE BLOCKER I RAISED AND WITHDREW THE SAME HOUR, recorded rather than
  quietly deleted.** The 2 free panel seats were reported dead on a probe
  returning `alive=False`. They are ALIVE: `call_claude_cli` answers `'Ready!'`
  in 2.3 s and 2.1 s, and `probe_seat` returns `alive=True` on attempt 1 of 1.
  The fault was in MY probe script, which put only the repository root on
  `sys.path` while the seat caller lazily imports
  `from experiment_11_orchestrator import call_claude_cli` and needs `bench/`
  there too. The import raised instantly, counted as a failed attempt, and gave
  `alive=False` **in 0.0 seconds** -- and 0.0 s across 3 attempts was the tell,
  which I read as an instant refusal by the CLI rather than an instant failure in
  my own harness. Entry B270 in this project's list is *a working route was
  reported as a blocker*; I cited B270 as the reason to re-measure and then
  committed it anyway. The ticket is CLOSED with both executions as its
  verification. **The panel is available and no batch is blocked.**
- **3 surfaces now decide what reaches him** — a triage script writing to a
  parked-items file, the task-list roster, and the store's `escalation` field.
  That consolidation is existing entry B234 and was not invented here.

## The path to the orchestrator run

All 4 components of the bounded orchestrator are built, measured by execution.
The experiment has never run, confirmed on 3 independent predicates that agree
on 0.

What is genuinely absent is a loop that **acts** on the watchdog's events
unattended. Its stated precondition — that `probe()` return the events it
emitted and the mid-run pulse carry the latest — reads as owed in entry B20, but
**reading the module rather than the entry shows both halves were built on
2026-11-03**: `probe()` returns events as its 7th element, the mid-run
`write_pulse` passes `events=events`, and the payload writes `"events"` to the
pulse file, capped at the last 8. The entry is stale on that point.

So the remaining work before the orchestrator experiment is the **actuator**
alone.

---

*Written under CDSFL note standard v2.0.*
