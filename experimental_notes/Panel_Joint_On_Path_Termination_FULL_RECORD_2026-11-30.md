# Panel joint round, the on-path termination stop: FULL RECORD

30 November 2026, 02:37 to 02:55 GMT

Round directory `bench/logs/joint_the_on_path_partition_2026-11-30`, which is
covered by `.gitignore` at `bench/logs/**`. This file exists because of that: a
seat's finding that lives only in an ignored directory is unreachable from a
clone, and the project has lost a finding that way before.

Seats: `cc2` (Claude Opus 4.7, command-line piped mode) and `fable` (Fable 5.1,
command-line piped mode). Both run free on the Max subscription. 0 paid seats.
The round was a JOINT round, dispatched to discharge the joint-round debt owed by
the blind round of 29 November 2026; the dispatcher refused a new blind round
until that debt cleared, and the refusal was honoured rather than overridden.

The 2 replies below are VERBATIM and are not edited, summarised or reordered.
Disagreement between the seats is preserved as information rather than
reconciled. Both seats went past the brief's own framing, and both corrected it.

What was confirmed by execution in the canonical tree, and what was applied, is
recorded as entry B295 in the master task list, which also records what was
deliberately NOT adopted and why.


## Seat `cc2` — verbatim reply
Model `cc2`, route `claude_cli`, 7488 characters, 11 tool calls, 254.0 seconds, ok=True.

<!-- verbatim-begin: cc2 -->

I reproduced both figures. `q` cannot be estimated from the record, but the quantity that actually decides termination can be bounded from above. The refutation did not fully land: the stopping rule's own docstring still states the refuted proof. I wrote a fix, but the sandbox refused both writes, so that fix is unapplied and unexecuted.

**What I ran** (artefact stamps match the brief: `84a7e759…`, `9bf5001b…`, `09ef541a…`, `789f18c6…`)
- `python3 scripts/the_2026-11-29_batch_figures.py`: the unscoped mean is 1.201201. Section 7 reads `q measured from the parent field: UNMEASURED` and `0 / 0` worked parents/children. Section 3 confirms 0 of 437 entries carry a parent.
- `python3 -m pytest bench/tests/test_the_on_path_partition_binds_2026-11-29.py -q`: `28 passed in 81.49s`.
- `python3 -m bench.on_path`: the ticket flow reads 25 raised / 10 settled / 15 open, of which 11 are founder statements. Scoped mean minus founder statements is 1.400000, and `draining=False`.

**The refutation did not fully land.** `bench/on_path.py:231`, inside `OnPath.terminated()`, still reads *"It is finite because the share scales the offspring mean below 1"*. That is the refuted claim, at the one place a caller reads it through `help()`. I ran this falsifier against the live module:

```
python3 -c "import inspect,re; from bench import on_path; doc=inspect.getdoc(on_path.OnPath.terminated); \
  print('FALSIFIED: ...') if re.search(r'finite\s+because\s+the\s+share',doc,re.I) else None"
→ FALSIFIED: terminated() docstring still asserts the refuted proof
```

The batch's stock-share figure 0.148296 also still appears in `bench/tickets/tickets.jsonl`, in `bench/on_path.py` (where it is cited as refuted) and in the round logs. Only the producer is clean of it. The producer does still print a `m*share` product of 0.125707, along with a z3 `unsat` check on it. It is labelled "NOT a proof", but it is the same refuted quantity with a number and a solver result attached.

**The fix I wrote (not applied).** The fix rewrites the docstring of `terminated()`:
- It states that the predicate is a safety check: it returns True only when no on-path work is live.
- It states that whether it ever returns True is a liveness question, decided by `observed_on_path_offspring` and bounded from above by `scoped_flow`.

It comes with a new guard, `bench/tests/test_the_refuted_termination_claim_is_gone_2026-11-30.py`. That test fails if the refuted sentence reappears in the module, and checks that the docstring names both measurements. Neither has run, so treat it as a hypothesis. The falsifier output above is the only executed evidence.

## 1. `Q_ESTIMABLE` — NO for `q`, YES for an upper bound on the scoped mean
- **`q` itself: NO.** `q` needs parent→child edges, and there are 0. `Ticket` in `bench/ticket_store.py` has no parent field at all. `task_list_markers` parses `parent:` and `set_marker(parent=...)` can write it, but nothing writes it when an entry is created. What must start being recorded: every entry created while working another entry gets `parent:<ident>` at creation, and every ticket raised from a batch gets its parent in `task_ref` or a new field.
- **But `q` is not the deciding quantity.** What decides termination is the scoped mean `m_on` (on-path children per on-path parent), and `m*q` is only one way to factor it. `scoped_flow` already estimates `m_on` as non-founder arrivals divided by settlements: 14/10 = 1.4. Its exact Poisson 95% interval is [0.765393, 2.348962] (scipy).
- **Its bias runs upward, which is the safe direction.** It counts every non-founder arrival as offspring of on-path work, including arrivals from off-path work and from before scoping began. It also charges children of still-open parents against settled parents only. So a reading below 1 is evidence of termination, and a reading of 1 or more says nothing either way. This is the opposite bias to the refuted stock share, which leaned toward "terminates".
- **A second, coarser estimator exists.** Batch-level `source_ref` values (e.g. `cc1-batch-2026-11-29`, which produced B287 and B288 from 4 worked items) give 2/4 = 0.5, interval [0.060552, 1.806172]. That is one point, and its interval contains 1.

## 2. `SHIP_OR_HOLD` — SHIP the predicate; hold the claim
This rests on the additive standard. `terminated()` is reached by a caller (the producer, line 143) and executed by 3 tests. It makes no termination claim; only its docstring did. Its failure mode under unknown `q` is liveness: it may never fire, and the loop keeps going, which is the status quo. Its safety is intact: it cannot fire while on-path work is live. Removing it needs a measured replacement that does better, and none exists. The "addition nothing reaches" pattern applies to the proof, not to the predicate.

**What would refute this:** `terminated()` returning True while a ticket blocking B20 or an on-path entry is live, which is a safety failure. Alternatively, a measurement showing the scope freeze (`scoped_flow.draining` held over several batches) stops the loop better without it.

## 3. `WHERE_THE_OTHER_SEAT_IS_WRONG`
Only the 3 spans are embedded, not either full reply, so this is limited. Neither excerpt notices that `terminated()`'s docstring kept the refuted proof. The `cc2` excerpt treats the parent field as the one thing both mechanisms hinge on. That is too strong: `scoped_flow`, which came from `fable`, already bounds `m_on` from above without any parent. That half of the claim fails. The other half survives, because the depth limit really does need the parent field.

## 4. Disagreement
- The brief calls `q` "unprovable as the data stands". That overstates it. The module's own `ScopedFlow` docstring says *"THIS IS THE MEASUREMENT I SAID COULD NOT BE TAKEN"*. The record can bound `m_on` from above, so a future reading below 1 would count as evidence of termination. It cannot certify termination today, because the current reading is 1.4.
- The brief asks for "the refuted figure printed 0 times". The producer still prints 0.125707 with a z3 `unsat`, which is the refuted construction. A literal grep for 0.148296 also finds it in `tickets.jsonl`.
- `report()` labels `s.share` (0.104651) as "stock-share estimate". That number is the share itself, not `m*share`, so the label is wrong.

**What would refute me on each:**
- **Q_ESTIMABLE:** an existing record that links child to parent at entry level (I found none). Or a showing that `scoped_flow` is biased downward, e.g. settled tickets counted twice.
- **Docstring finding:** `bench/on_path.py:231` no longer containing the sentence.

TRIAGE | terminated() docstring still asserts the refuted termination proof | severity=NON_CRITICAL | escalate=NONE | why=wording in the docstring of a live predicate misstates its guarantee; the logic is correct; executed falsifier printed FALSIFIED
TRIAGE | q unmeasurable: the parent field is never written at creation | severity=NON_CRITICAL | escalate=NONE | why=without parent edges neither q nor the depth limit can decide anything; scoped_flow gives an upper bound meanwhile
TRIAGE | Producer still prints m*share 0.125707 with a z3 unsat check | severity=NON_CRITICAL | escalate=NONE | why=a refuted quantity with a solver result next to it can be re-quoted as evidence despite its label
TRIAGE | report() labels the bare share as stock-share estimate | severity=NON_CRITICAL | escalate=NONE | why=prints 0.104651, the share, under a label naming the m*share product

<!-- verbatim-end -->

## Seat `fable` — verbatim reply
Model `fable`, route `claude_cli`, 9997 characters, 18 tool calls, 979.0 seconds, ok=True.

<!-- verbatim-begin: fable -->

## Verdict

`q` cannot be estimated from the existing record, and the estimator that was meant to measure it once parents are recorded was itself broken. I fixed that estimator in `bench/on_path.py` and tested it. The stop predicate should stay, but it is not "live" in any sense that matters: nothing acts on it.

## What I ran

- **Producer:** `python3 scripts/the_2026-11-29_batch_figures.py` reproduces both declared figures: unscoped mean `1.201201`, and `q measured from the parent field: UNMEASURED` (0 / 0).
- **Named test:** `bench/tests/test_the_on_path_partition_binds_2026-11-29.py` gives `28 passed` before my edit.
- **Digests:** all four artefacts matched the dispatch stamps before I touched anything. `bench/on_path.py` is now `46ed0bf3bd9313b2`.
- **Not run:** the full suite, the 23-mutation harness beyond its anchor check (23/23 resolve), and the other `on_path` test file (`test_the_scoped_flow_is_counted_not_modelled_2026-11-29.py`).

## 1. `Q_ESTIMABLE` — NO

0 of 437 entries carry a parent. What the record does hold bounds the scoped offspring mean only to an interval that contains 1:

- **Ticket flow:** 25 tickets ever blocked B20, 10 settled, 11 are founder kinds. The scoped mean is 1.4 if the founder statements are immigration and 2.5 if none are; the lower bound is 0, because any non-founder arrival may also be immigration.
- **Text citations:** only 2 of the 9 live on-path entries cite another on-path entry (B244 cites B237; B288 cites B237 and B244). Citation is not parentage, and its bias has no fixed sign.
- **Ticket provenance:** 12 of the 25 tickets have no `task_ref`, and only 3 have a `created` time.

**What must start being recorded:**
- A `parent:` on every new entry.
- A marker value meaning "this entry has no parent". The grammar has none, and `set_marker` refuses an unknown parent, so a founding entry cannot be told from an unrecorded one.

**What the estimator does in the meantime, after my fix:**
- It returns UNMEASURED while no entry carries a parent.
- Once any does, it works inside the recording window (file order from the first parented entry onward) and counts every unparented on-path entry in that window as a child.

**Its bias:**
- **Upward (toward not terminating):** founding entries and founder statements inside the window are counted as children.
- **Downward (toward terminating), not bounded:**
  - DONE parents may still acquire children later.
  - On-path membership of settled entries is judged against today's goal text and today's unbuilt components.
  - 12 of 25 historical blockers name no entry.
  - File order stands in for creation order (10 adjacent inversions among 293 `B` entries).

## 2. `SHIP_OR_HOLD` — SHIP the predicate, HOLD the claim

- **The predicate does not rest on `q`.** `terminated()` returns `not self.entries and not self.tickets`. It cannot fire while on-path work is open, whatever `q` is. `q` bears only on whether the stop is ever reached.
- **Holding it would be a removal with no replacement.** That fails the additive standard.
- **It gates nothing.** A grep for `terminated()` outside tests finds two print sites: `report()` in `on_path.py:623` and the producer at line 143. No loop, hook or gate branches on it.
- **The second side of the stop is also unwired.** `ScopedFlow.draining` is `False` on the live record, and its docstring says the loop then halts and scope goes to the founder. Nothing reads `draining` except a test that pins it `False`.

So the "addition nothing reaches" is the missing caller for both sides of the stop, not the unmeasured premise. I did not wire one: which loop it should halt is not determinable from the artefacts named.

## 3. `WHERE_THE_OTHER_SEAT_IS_WRONG`

`cc2`'s `observed_on_path_offspring` had three defects; the first is the strongest.

**SUBCRITICAL was unreachable.** Exposure was drawn from `survey().entries`, which holds LIVE entries only. A parent worked to DONE left the set, so the only parents counted were those with a child, and the bound could never fall below 1. Populating the parent field would never have produced a termination verdict. Falsifier against the dispatched file (six on-path entries worked to DONE, zero children):

```
Offspring(parents=0, children=0, rate=0.0, upper95=inf, scoped_upper95=inf, verdict='UNMEASURED')
AssertionError: FALSIFIED: 6 worked on-path parents with 0 children give UNMEASURED with parents=0
```

That fixture carried no parent markers, so UNMEASURED is also what the repaired function returns for it. The tests that discriminate are mutation A and `test_settled_childless_parents_are_exposure`.

**The rate was multiplied by `m` twice.** On-path children per worked on-path parent is already `m·q`. The code reported a bound on `m²·q` and contradicted its own docstring: 0 events in 4 exposures gives 0.922220 (SciPy), but ×1.201201 gives 1.107772. Wolfram Language (local engine) returns `{0.92221986, 0.61481324, 1.80617192, 1.10777142}` for the four bounds I rely on.

**A missing parent was read as no parent.** That leans toward "terminates", the same direction as the refuted figure.

No test had ever run the function with parent data; only the UNMEASURED branch had executed.

On my own parent reply: the flow figure I contributed mixes units (tickets, not entries) and its exposure is censored. It is a bound, not an estimate of `q`.

## 4. The fix, and its falsifier output

Changes in `bench/on_path.py`:
- Exposure is drawn from every entry that is or was on the path: the canonical text predicate over all states, plus the `task_ref` of every ticket that ever blocked the milestone.
- The second `m` factor is removed; the `m_unscoped` argument is kept so no caller changes.
- Unparented entries inside the recording window count as children in the bound; a new `unattributed` field reports how many.
- The `terminated()` and `share` docstrings no longer assert the refuted claim.

New test file: `bench/tests/test_the_offspring_estimator_counts_settled_parents_2026-11-30.py` (10 tests).

Mutation run. A, B, C and E are from the first run; D survived that run because my own fixture was vacuous (idents `OLD0…` did not parse), so I repaired the test and re-ran D alone:

```
KILLED   A. exposure is drawn from LIVE entries again -> 6 failed, 2 passed, 2 deselected
KILLED   B. the rate is multiplied by m a second time -> 3 failed, 5 passed, 2 deselected
KILLED   C. a missing parent is read as no parent -> 1 failed, 7 passed, 2 deselected
KILLED   E. the ticket arm of the union is dropped -> 1 failed, 7 passed, 2 deselected
KILLED   D. the recording window is dropped (legacy entries become exposure) -> 1 failed, 9 deselected
```

After the fix, both test files together: `38 passed in 145.50s`. The producer still ends `THE HYPOTHESIS HOLDS`, with `q` UNMEASURED and 0 / 0.

## 5. What would refute me

- **`Q_ESTIMABLE` = NO:** a field in the list or the store that names, for most of the 25 blocking tickets, the entry whose working produced them.
- **SHIP:** a caller that branches on `terminated()` and can stop work while `survey().entries` is non-empty.
- **Unreachable SUBCRITICAL:** any input to the dispatched function (`09ef541a…`) returning SUBCRITICAL.
- **Double `m`:** a derivation in which on-path children per worked on-path parent is `q` and not `m·q`.
- **Worst-case counting too conservative:** a list where founding entries dominate the window so SUBCRITICAL is never reached despite genuine drain. That is the cost of having no root marker.

## Disagreement

- **"The refuted figure no longer exists in the producer" is false in substance.** The old literal `0.148296` appears 0 times only because the share moved. Section 2 is still titled "THE TERMINATION ARITHMETIC" and prints `SCOPED offspring mean m_on = m*share : 0.125707`, a z3 `unsat` and a Wilson check on the same product. I left the producer alone because it is a stamped artefact with pinned figures.
- **The refuted sentence was still in the live predicate.** `terminated()`'s docstring read "It is finite because the share scales the offspring mean below 1". Corrected.
- **"`OnPath.terminated()` is live" overstates it.** It is printed, not obeyed.
- **Measuring `q` is not what decides termination.** The module itself records that with founder immigration, extinction does not follow from a mean below 1. A subcritical `q` would not prove the loop ends; an enforced freeze with a caller would.
- **The brief points to `bench/ticket_store.py` for the parent field.** It has none; the field lives in `scripts/task_list_markers.py`.

TRIAGE | observed_on_path_offspring could never return SUBCRITICAL | severity=CRITICAL | escalate=NONE | why=settled parents left the LIVE set so childless exposure was never counted; fixed and five mutations killed
TRIAGE | Offspring rate multiplied by m a second time | severity=NON_CRITICAL | escalate=NONE | why=bound was on m squared times q, erring toward not terminating and contradicting its docstring; fixed
TRIAGE | Missing parent read as no parent | severity=NON_CRITICAL | escalate=NONE | why=leans toward terminates once recording starts; unparented entries in the window now count as children
TRIAGE | No root marker for a founding entry | severity=NON_CRITICAL | escalate=NONE | why=without it a founding entry is indistinguishable from an unrecorded one, leaving a stated upward bias
TRIAGE | terminated() and ScopedFlow.draining have no acting caller | severity=CRITICAL | escalate=NONE | why=both sides of the stop are printed and never obeyed, so the loop has no stopping mechanism; not wired here
TRIAGE | Refuted claim survived in terminated() docstring and producer section 2 | severity=NON_CRITICAL | escalate=NONE | why=docstring corrected; producer still prints the m*share product under a termination heading
TRIAGE | q is not identifiable from the existing record | severity=NON_CRITICAL | escalate=NONE | why=identified interval for the scoped mean contains 1, so no estimator on current data can decide it

<!-- verbatim-end -->


Written under CDSFL note standard v2.0 (26 November 2026).
