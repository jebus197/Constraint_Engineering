# The closing board refused the batch, and both causes were created by the batch itself

27 November 2026, Greenwich Mean Time.

## What happened

The closing verification run for the 2026-11-26 batch returned **5 failures against 6070 passes**, in 6906.23 s (1 h 55 min 06 s). Not 1 of those 5 failures pre-dated the batch. Both failure clusters were created by the batch's own repairs, which is precisely what a closing measurement is for.

The run was launched deliberately *after every edit*, including after the batch's own written record. That ordering came from a free model seat in the preceding panel round, whose words were: *"A batch whose closing measurement predates its last edit has no closing measurement."* The previous run had been taken before the final repair landed, and that repair moved line numbers in the one file a set of code citations index, so a declared guard was failing while the record claimed the batch was green.

## Cause 1, accounting for 4 of the 5 failures

Both panel rounds of 2026-11-26 existed only inside `bench/logs/`, which `.gitignore` excludes entirely. They were present on 1 machine and in no commit.

The guard that caught it, `bench/tests/test_panel_records_are_preserved_2026-09-11.py`, was built for exactly that exposure after an earlier round's findings sat in a sandbox for 10 days and reached nothing else. It names its own remedy, and that remedy was **read before it was run** — following a guard's remediation advice has broken a tool in this project before. It proved to be a byte-identical copy verified by SHA-256, so it was run:

| measure | value |
| --- | --- |
| files copied | 18 |
| rounds mirrored | 200 of 200 |
| exit code | 0 |
| preservation rate | 100.0000% |
| Wilson 95% | [98.1155%, 100.0000%] |
| Clopper–Pearson 95% | [98.1725%, 100.0000%] |

A 4th failure survived the copy, because it wanted something different. `bench/tests/test_panel_rounds_have_a_full_record_2026-09-11.py` requires every dispatched round to have a FULL RECORD note naming it — the standing directive on unfiltered external review, mechanised rather than restated. Both rounds owed one. Both were built from the seats' own replies, at 42,969 and 48,960 bytes, with every reply inside a `verbatim-begin`/`verbatim-end` region so the commit-time note checker cannot force an edit to the record. All **19** panel-record tests now pass.

Running the copy and assuming it had fixed all 4 would have left this one hidden. It was found because the guards themselves were re-run rather than reasoned about.

## Cause 2, and the decision inside it

The 5th failure came from a single field added the night before. `RunnerConfig.domain_cut_enforced` was introduced to close a dead switch: an opt-in that could not be opted into, because the dataclass carried no such field across its 101 fields and the launcher carried no flag, so the only thing that had ever set it was a test double.

`bench/tests/test_a_declared_mode_is_reconciled_2026-10-18.py` requires every boolean config field to carry a reasoned `MODE` or `CHOICE` judgement, **and** requires the classifier's MODE set to equal the detector's `MODES` exactly. There are 30 such fields. So adding 1 field broke a guard 3 modules away from it, for the 2nd time in 2 nights.

The 2 labels are not equal in cost:

- **`CHOICE`** — 1 line of prose, nothing else.
- **`MODE`** — forces a `MODES` entry, a soundness annotation checked against the runner's own syntax tree, and, because the unsound set is pinned empty, a real effect record.

**`CHOICE` was refused because it is false.** The classifier defines `CHOICE` as a flag no fact in the run could contradict, and the run records the 3 cuts it resolved, so a live cut equal to the domain cut contradicts a declared `False` outright. Worse, `CHOICE` asserts there is nothing to detect, when the detectable fact is the silent downgrade the field exists to prevent: a chemistry run with enforcement off gates at 0.7 where the domain declares 0.8, calling findings CRITICAL that the domain's own scale does not. Taking the cheaper side would have re-created the dead switch under a label stating that no detector was owed.

## What was built

`_domain_cut_effect` in `bench/reference_runner_v3.py`, **extracted** so a test can call it. The precedent is explicit: the sibling `_severity_spec_effect` was 6 inline lines that had never once computed, because they iterated a dict and received strings, with the exception swallowed into the report where nobody read it.

It records the 3 cuts and, as the substantive half, **how many findings straddle** them — how many have 1 CRITICAL answer under the domain cut and the other under the default. A run whose straddle count is 0 enforced a cut that changed nothing, a materially different claim from a run that moved 40 calls, and neither is visible from the flag. The count is computed by **calling** `effective_severity`, not by reading `entry["severity"]`, because the stored field holds the asserted number and the 2 differ for any refuted finding.

`_domain_cut_operating` in `bench/runner_mode_detection.py` reads the 3 cuts and never the flag. The older report key `critical_severity_domain_cut_enforced` — literally `bool(getattr(cfg, ...))` under a name that reads like a statement about behaviour — is left **unchanged and unread**, because B32 (the effect-record design) keeps the declaration and the observed effect apart and B28 (the reconciliation design) compares them.

## What was proved rather than assumed

`(s >= lo) != (s >= hi)` is equivalent to `lo <= s < hi` for every `lo <= hi`:

- z3 returns **unsat** for a counterexample to the equivalence;
- z3 returns **unsat** for a straddle when `lo == hi`;
- z3 returns **sat** when `lo < hi`, so the predicate is not vacuous;
- an exact-rational sweep over **4,913** triples in SymPy disagrees **0** times.

The `lo == hi` result is load-bearing, not decorative: it is *why* the detector answers `UNDECIDABLE` when the 2 cuts coincide. Nothing could straddle, so no observation could distinguish enforcement from its absence. `software` is the default domain at 0.7, so every software run is that case — the common path, not an edge, and a test exercising only a differing domain would have missed it.

## The falsification pass found 2 defects in the new guard

`scripts/the_domain_cut_effect_mutations_2026-11-27.py` reverses 9 of the decisions the effect record and its detector are made of. On its first run, **7 of 9 were red and 2 stayed green.**

1. **A defence that could never fire.** The detector refuses to read a record flagged with an `error`, but the runner writes that flag onto the cut-less initial slot, so a `KeyError` on `cut_live` already answered `None` and deleting the check changed nothing — `the_passing_input_cannot_test_a_defence`. A case carrying an error *beside* valid cuts now makes it bite.
2. **An inert addition.** A `sorted()` call normalised the 2 cuts, and it provably cannot change any output, because the straddle predicate is **symmetric** in its cuts. z3 returns **unsat** both for an asymmetry counterexample and for a sorted-against-raw counterexample, and 4,913 exact-rational triples disagree 0 times. It was **removed** rather than guarded, satisfying `additive-standard`'s removal clause because the named property — symmetry — is proved rather than judged.

That is the 2nd inert bound a mutation harness has caught in 2 nights, after the per-MB bound z3 refuted in B281's predecessor B280 (the free panel's 7 defects). The replacement mutation flips the straddle boundary from half-open to half-closed, which *is* load-bearing. After both repairs: **9 of 9 red**, every file restored from bytes captured before the first mutation.

The harness also **refused rather than reporting a false green** when a rename left 1 stale anchor: it aborted and named the file and the count, instead of silently missing the substitution.

## A separate defect found by a question, not by a guard

The founder asked which of 2 statements in the same paragraph was true: that his queue stood at 0, or that 1 item was genuinely his. Both had been quoted from different surfaces and neither reconciled.

Measured: the ticket store holds **184 open tickets, and all 184 carry no escalation stamp at all** — the distribution is a single bucket. So `his_queue()` returns 0 for *nothing has been triaged* in exactly the way it would return 0 for *nothing is owed*, and those are different facts. `scripts/task_list_markers.py` gives **26 of 75** open entries awaiting him. **The honest figure is 26, not 0.**

The root cause is that `set_escalation` is called from tests only: 7 call sites, every one inside `bench/tests/test_the_seats_triage_their_own_findings_2026-11-26.py` or its mutation harness, and **0 in product code**. The field, the validation, the test asserting the 2 queues split the open set with no ticket in both and none in neither, and the mutations were all built on 2026-11-26; the route from a panel round's own TRIAGE line to a stamp was not. So the triage axis the founder asked for is a mechanism nothing reaches — the class `additive-standard`'s own measurement counts 11 confirmed defects of.

The 1 genuinely escalated item was stamped by hand, which is `set_escalation`'s first use from outside its own test. `his_queue()` now returns 1 and `my_queue()` 183, and the 2 still partition the 184 exactly. The wiring was **deliberately not built**: the batch's agreed scope was the 5 guards the board refused, and opening a new mechanism inside a closing batch is how the previous 2 nights produced additions nothing reached. It is carried as an open entry, not a deferral.

## An error made and recovered during this work

An accidental reformat of `experimental_notes/data/morning_report_decisions.json` was undone with `git checkout --`. That took the file to HEAD, which held 81 keys, while the working tree had held 88. The checkout destroyed **7 keys** of authored detail written the previous night and never committed: `task:B274` through `task:B280`.

The loss was briefly invisible because the key count after re-adding 2 new entries was 83 — a plausible-looking number that happened to be wrong by exactly the 7 that were gone.

The recovery route worked: `git stash drop` prints the dropped stash's commit hash, that commit survives until gc, and `git show <hash>:<path>` still reads it. All 7 keys were recovered and **verified before writing**: every committed key byte-identical to HEAD, 0 keys removed, and the final key *order* identical to the pre-edit working tree rather than a tidied version of it.

The lesson recorded is that a restore to HEAD is not a restore to the state before an edit, on any file carrying uncommitted work — and that a recovery must be verified against the state that was lost, not the state that was expected. Content equality alone would have passed on the damaged file.

## Current state

- **363** guards declared on the commit gate, with 0 duplicates, 0 non-path entries and 0 missing files — verified by executing the gate's own shell parse, not by reading it.
- **426** entries on the master task list, 0 marker problems.
- The report generator, which exits 3 when a live entry has no authored detail, exits **0**.
- All 5 previously-failing guards pass, with the new guard at 22 tests; the check that every script added in a batch really runs and prints its own headline at 52; the script-reachability check at 38, which refuses a committed script no caller reaches; and the mutation harness's own baseline at 53, the pass it must show before any reversal is applied.

The batch lands as **1 commit**, not 1 per repair: the measured cost of a commit board on this machine is a mean of 1876.86 s (31.28 min) over 92 boards, and 44 of 92 refuse (0.478261, Wilson [0.379121, 0.579143]), so the expected cost of landing 1 batch is near 2 boards rather than 1.

---

Written under CDSFL note standard v2.0 (26 November 2026).
