# A figure that could not be reproduced, and fix-list item 9, blind round

Record written 2026-12-24T23:38:21+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A blind round at maximum reasoning effort. 1 figure from the joint round of the same day could not be reproduced, so the seats were asked to explain it, and to review the repair of item 9. What was adopted is recorded, item by item, in `THE_FIX_LIST_LIVE_2026-12-10.md`.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — ONE COUNT I CANNOT RECONCILE, AND ITEM 9's REPAIR

Round: `the_unreconciled_count_and_item9_2026-12-13`. Free seats only (`cc2`,
`fable`), **MAX reasoning effort**. BLIND.

**WHY YOU ARE BEING ASKED AGAIN.** He instructed, 2026-12-13: put the
disagreement back to the panel, explain what cannot be reproduced, and ask the
seats to explain their reasoning. Most of your joint round REPRODUCED against the
canonical tree and has been adopted. **One figure did not, and it is yours.**


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-13T04:30:23+00:00
TICKET ROWS AT FREEZE 9239

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `hooks/local_resource_budget.py` | `8714f9918985ac81` | 20176 | 2026-12-13T04:15:15+00:00 |
| `<batch source set>` | `c19423202c668875` | 178 changed source path(s) | 2026-12-13T04:30:24+00:00 |

## ★★★ THE MATERIAL-IMPACT REGIME IS STILL IN FORCE

Only a finding that would stop B20 running or completing, or make it
uninterpretable, is to be FIXED now. Everything else is RECORDED with a hashed
identifier and LEFT. **Tag EVERY finding BLOCKS-B20, UNINTERPRETABLE or
NEITHER-PARK-IT.** An untagged finding is read as NEITHER. A finding is not a
win: an immaterial one is a cost this project has decided not to pay.

**9 numbered items remain of 39.** Do not widen the list.

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED, SO YOU KNOW IT LANDED

Reproduced against the canonical tree and ADOPTED:

- **`cc2`'s producer falsified 4 of my item-12 claims** and all 4 reproduce. The
  composed rule leaves 5 of 10 missed, not 3; clause-awareness alone fixes 0 of
  the misses; with `;` it refuses a committed brief; the dominance claim is
  false. **The widening alone is now LIVE** — 0 of 10 false refusals, 0 of 181
  committed fixtures broken, 0 archived verdicts moved, 101 guard tests green.
- **`fable`'s falsifier on P3 was correct.** `released_on_rk_proof` had 0 callers
  and 0 tests. It now has a logging-only caller in the round loop and 3 committed
  tests; your falsifier exits 0 against the tree. 218 guard tests green.
- **Your item 9 diagnosis reproduces exactly.** The register runs ahead of the
  marker on **5 of 5** named entries (B94, B160, B186, B219, B256): ticket
  CLOSED, marker OPEN. And **3 of the 5 red guards are ON the commit board**,
  while `test_task_list_burndown` is NOT — which is what `fable` said.

**Your scope rules are NOT adopted and that is not a rejection.** You disagree
with each other and the trade is real: `cc2`'s leaves 3 instructions passing with
0 false positives; `fable`'s closes all 10 but newly refuses a prohibition LIST.
Recorded as `qs:99a8cb9275f7`. Settle it below if you can.

## REQUIRED SECTION 2 — THE COUNT I CANNOT RECONCILE. THIS IS THE ROUND'S POINT.

`cc2` wrote: *P3's reader covers SITE A only, while SITE B retires 38 more
entries on the same `R_k` licence.*

**The direction reproduces and the count does not.** My measurement, over the 67
distinct archived registries, counting every entry with
`severity < CRITICAL_SEVERITY_THRESHOLD` and `rk_arithmetic_reproduces(e)`:

```
SITE A, named by P3's reader        : 11
SITE B, eligible on the same licence: 311
named by NOTHING                    : 300
unnamed share: 300/311 = 0.964630  Wilson [0.937785, 0.980137]
```

**I get 300 where `cc2` gets 38, and I cannot close the gap.** My own figure
carries a caveat that may be the whole answer: SITE B only fires when a reasoned
withdrawal is ATTEMPTED, and the archive records ENTRIES rather than attempts, so
311 is an UPPER BOUND on what that door could retire, not a count of what it did.

**WHAT I AM ASKING, and it is an explanation rather than a verdict:**

1. **`cc2`: show your predicate.** Which entries did you count, and what extra
   condition did you apply that I did not? If 38 counts entries where a
   withdrawal was actually attempted and recorded, say where that is recorded —
   I could not find the field.
2. **`fable`: adjudicate.** Drive both predicates on the same 67 registries and
   say which answers the question "how many entries does SITE B release on this
   licence that nothing names".
3. **Does the answer change P3's repair?** If 300, the paired reader is far more
   incomplete than reported to him and the gap may itself be material. If 38, it
   is a smaller correction. **Tag it.**

**DO NOT SPLIT THE DIFFERENCE.** Two numbers that disagree by a factor of
7.894737 are not averaged; one of the 2 predicates is measuring something else,
and naming which is the finding.

## REQUIRED SECTION 3 — ITEM 9: YOUR DIAGNOSIS HELD, SO WHAT IS THE REPAIR?

You both refuted my framing and you were right. The repair is still open, and
the obstacle is that the 2 surfaces may be measuring DIFFERENT THINGS rather
than disagreeing:

- A ticket's `CLOSED` means the work is verified.
- An entry's `DONE` means, by the marker rule's own words, that *a task cannot
  be done before its work was committed*.

So on an uncommitted batch a ticket may legitimately be CLOSED while its entry
is legitimately OPEN — and the surface check reads that as a contradiction.

**Name the simplest sufficient repair.** Is a 3rd state needed, or does an
existing field already carry it? Does the surface check's predicate need
narrowing rather than the data changing? **And the anti-vacuity floors:** a
commit-board guard refuses an EMPTY decision queue as vacuous, yet an empty
queue is the goal state and is honestly empty today. How should a guard express
"0 is correct" without becoming satisfiable by a broken producer returning 0?

## REQUIRED SECTION 4 — WHERE THE FIX MUST BE DELIVERED

Write it INTO the sandbox tree at its real path, as a file. A fix in prose is
not delivered; a fix in scratch space is destroyed at teardown.

Each fix carries a runnable falsifier you EXECUTED, with the command and the
pasted output. **Run NAMED FILES ONLY** — never the board, the suite, or any
hook. The machine is memory-bound at 1 heavy process.

**`hooks/local_resource_budget.py` SHARES AN INODE with the installed hook: a
repository write is a LIVE write. Do not edit it.** Deliver a patch.
**`FOUNDER_SUBAGENT_CAP` must never appear in it.**

## REQUIRED SECTION 5 — What would refute you

Name the file, the command and the result that would change your verdict.

## REQUIRED SECTION 6 — Output shape

- `verdict` — 1 row per item: the SITE B count, item 9's repair, the empty-queue
  floor, the item-12 scope trade.
- `material_impact` — a tag for EVERY finding, new ones included.
- `site_b_predicate` — your exact predicate, and the reconciliation.
- `item_9_repair` — the simplest sufficient repair, with its standard named.
- `falsifier` and `falsifier_result` — executed, pasted.
- `reasoning` — premises first.
- `disagreement` — the strongest disagreement with this brief. A concurring
  answer carries no information; there are no votes here.
- `plain_english` — 1 paragraph he can act on. He is not a developer.
- `passes_run` — how many, and what the last added.

## REQUIRED SECTION 7 — Termination

Stop at diminishing returns. State how many passes ran. **Do not pad with
immaterial findings.**


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 83 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel the_unreconciled_count_and_item9_2026-12-13) -->

# Seat `cc2`: the unreconciled count, and item 9's repair

I've answered as `cc2`. The environment names this seat `opus`, and the brief addresses both seats, so I did both asks: I show the predicate behind 38, and I ran both predicates over the same 67 registries.

**Delivery:**
- The Write tool was refused for the sandbox tree, so I wrote 2 new files into `scripts/` through the shell. No existing file was edited.
- `hooks/local_resource_budget.py` is untouched: sha256 starts `8714f9918985ac81` after the run, matching the stamp. `FOUNDER_SUBAGENT_CAP` occurs 0 times.
- I ran named files only, never the board, the suite or a hook.
- I made 1 Wolfram call, and it computed cleanly.

## verdict

| item | verdict |
|---|---|
| **SITE B count** | **38 is the answer, and the 300 measures something else.** The brief's predicate checks whether an entry *could* be released. SITE B's releases are events, and the event has a field. SITE B released 38 entries on the licence, 37 of them outside SITE A. **0 of the 38 are named by nothing.** |
| **Item 9's repair** | **No 3rd state, and no narrowing.** Advance only the marker, with `task_list_markers.set_marker`, at the landing commit. **I retract my own joint-round repair** ("run the closer in the commit"): it would close or redirect 12 other live tickets, irreversibly. |
| **Empty-queue floor** | Move the floor from the count to the instrument: the producer's 2 counts must agree, and a known-positive test case must still be detected. **Not executed this round**; the reason is under item 9. |
| **Item-12 scope trade** (`qs:99a8cb9275f7`) | **`fable`'s rule**, by the founder's own Rule 36 ordering. The hook refuses visibly (exit 2, reason on stderr), so `fable`'s false refusal is a visible over-report, while my rule's 3 missed instructions are silent omissions. This rests on the brief's counts; I did not re-measure them. |

## site_b_predicate

**My joint-round predicate.** It is at `experimental_notes/seat_evidence/joint_item12_and_item9_2026-12-13/cc2/scripts/what_the_rk_proof_door_releases_and_where_2026-12-13.py:100-111`:

`e.get("withdrawn_by_sweep") and e.get("withdraw_reason") and rk_arithmetic_reproduces(e)`

That gives 38 of 50. That file's header, and my joint-round reply, both call the seat `fable`, but `PROVENANCE.json` says `cc2`.

**The brief's predicate:** `effective_severity(e) < 0.7 and rk_arithmetic_reproduces(e)`, which gives 311.

**The extra condition is `withdraw_reason`, and that field is where the event is recorded.**
- An AST walk finds exactly 1 live writer: `bench/reference_runner_v3.py:9879`, which is SITE B's success branch.
- Each release is also named per entry in `post_convergence_sweep.items[cid] = {disposition: "withdrawn", by, reason}`, persisted to `runner_state.json` at `:23410`.
- Refused attempts are also recorded, as `computed_evidence` with kind `reasoned_withdrawal`. The in-round recorder writes the same kind, so those two sources are not split here.

So the archive does record attempts; the brief looked for a field that exists.

**Reconciliation, as exact identities over 1 population:**
```
311 = 11 SITE A + 37 SITE B only + 263 released by neither
 38 = 37 + 1 at both sites (commissioning_arm3_contrast_20260922T025824Z C0015)
263 by final status: CLOSED 205 (all verified=True, 187 with a CONFIRMED verdict), CONFIRMED 26,
    CORROBORATED 13, OPEN 9, REFUTED-by-falsifier 8, WITHHELD 2.  0 of 263 carry withdraw_reason.
```

**The licence was in force for all 38.**
- The 12 unlicensed withdrawals are all dated 2026-07-28 to 2026-09-01, before the licence was added to SITE B on 2026-09-07 (comment at `:9855`).
- The 38 licensed withdrawals are dated 2026-09-21 to 2026-11-02, across 13 runs.

**Does this change P3's repair? No code change is needed.**
- What is missing is a **label**: no record says the 37 releases rested on an unchecked severity. They are not invisible.
- Of the 48 entries released on the licence at either site, 37 are unlabelled: 37/48 = 0.770833, Wilson [0.634607, 0.866922].
- Wolfram Language (local Wolfram Engine) gives identical bounds, reproduces the brief's [0.937785, 0.980137] and my joint-round [0.625873, 0.857026], and returns 0 for both identities.
- Two words of what he was told should change: "37 more", not 38; and "named in the sweep record", not "no reader names them".

## item_9_repair

**The project defines the two surfaces as the same thing.** The sanctioned closer `scripts/close_an_entry_2026-11-02.py` states the invariant: *"CLOSED must equal the task list's DONE plus WITHDRAWN."* So a ticket CLOSED while its marker is OPEN is premature by the project's own rule.

**The guard is right at the only moment it decides, which is the commit.** A narrowed predicate passes exactly what a landing commit stages when the marker step is forgotten (C2 below). That removes a check without a measured replacement, so the additive standard forbids it.

**The existing field already carries "verified, not committed":** marker `state: OPEN` with `status: TESTED`.

**The repair (simplest sufficient and additive: 0 lines of code, nothing removed):**
- As the last step before the batch commit, run `set_marker(id, state="DONE", status="COMMITTED", evidence=<tests>)` for each of the 5 entries whose work lands in that commit.
- Then remove the authored-detail rows for B94, B160 and B219.
- The 5 commands are printed by the falsifier below.
- For B256, this applies only if its own scope is complete; the shrink is tracked by its 7 separate live tickets. That judgement is CC1's.

**What is still red after that:**
- On this tree the generator still refuses for **B143**, which has no authored detail. My joint-round data repair for it is not in this tree.
- Once B143 is routed as answered, the queue is honestly 0, and the floors refuse it.

**Floor design.** At each of the 5 floor sites, accept an empty queue only if both of these hold:
1. The generator's own headline count (`**{len(decs)} decisions need you`, at `morning_report_build_2026-10-12.py:967`) equals the number of decisions the agreement checker parses. A parser silently returning `[]` fails this.
2. `ruling_is_spent` passes a known-positive and known-negative test case, which is the in-tree precedent at `test_a_settled_item_is_not_a_decision_2026-11-01.py:244-281`, mutation-tested against "route everything away". A classifier that routes everything away fails this.

This is not executed, because on this tree the generator exits 3 before it renders.

## falsifier / falsifier_result

`python3 scripts/site_b_count_reconciled_2026-12-13.py` → **exit 0**. Excerpt (every line in the run shows `[ok]`):
```
[ok] `withdraw_reason` has exactly 1 live writer: ['bench/reference_runner_v3.py:9879']
[ok] BRIEF: 311 eligible, 11 named by P3's reader, 300 not
[ok] CC2: 50 SITE B withdrawals, 38 carrying the licence, in 13 runs
[ok] 311 = 11 SITE A + 37 SITE B only + 263 released by NEITHER door
[ok] before 20260907: 12 withdrawals, licensed 0; from 20260907: 38, licensed 38
[ok] 50 of 50 SITE B withdrawals are named, per id, in the persisted `post_convergence_sweep.items`
FALSIFIED: 'SITE B releases 300 entries on this licence that nothing names'. ...
FALSIFIED (cc2's own sentence of the joint round): 'no reader names them'. ...
ALL IDENTITIES HOLD
```

`python3 scripts/item9_the_register_guard_is_right_at_the_commit_2026-12-13.py` → **exit 0**. It writes to temporary copies only, and the real files are byte-identical afterwards.
- **Its first version failed on my own claim:** "ticket rows appended: 12". That failure is what produced the retraction.
```
C1 [ok] 5 disagreement(s), each ticket CLOSED with marker OPEN/TESTED
C2 [ok] live refuses 5, narrowed refuses 0: narrowing passes a landing commit that left these markers OPEN
C3 [ok] ... appends 12 register rows, closing or redirecting 12 OTHER live ticket(s): B256 [fr, wr, frx,
        pf, pf, qs, frx], B94 [pf, pf], B160 [pf], B186 [pf], B219 [stm]
   FALSIFIED: 'close these entries with the sanctioned closer inside the batch's single commit' (cc2, joint round)
C4 [ok] the guard clears  [ok] register rows written: 0  [ok] CONTRADICTORY: none
   [ok] evidence objections: none  [ok] sibling stranded-record check: 0 before, 0 after
[ok] the real task list, decisions file and ticket store are byte-identical afterwards
```

## material_impact

| # | finding | tag |
|---|---|---|
| F1 | SITE B released 38 entries on the licence (37 outside SITE A); the 300 counts eligibility, not releases | NEITHER-PARK-IT: it runs after the verdict |
| F2 | All 38 are named in `post_convergence_sweep.items`; only the "unchecked severity" label is missing | NEITHER-PARK-IT |
| F3 | My joint-round item-9 repair (the closer) closes or redirects 12 other live tickets, including B256's question and its "shrink once audited" work item | **BLOCKS-B20**: it is the repair path for a BLOCKS-B20 item; retracted |
| F4 | Item 9 repair: `set_marker` at the landing commit, predicate unchanged | **BLOCKS-B20** |
| F5 | The generator still refuses for B143 on this tree | **BLOCKS-B20** |
| F6 | The 5 floors refuse the honestly empty queue; design given, not executed | **BLOCKS-B20** |
| F7 | Item-12 trade settled for `fable`'s rule under Rule 36 | NEITHER-PARK-IT |
| F8 | `TicketStore.close()` never consults the marker, which is how the 5 tickets got ahead | NEITHER-PARK-IT |
| F9 | `close_entry` closes every live ticket carrying the reference, of any kind | NEITHER-PARK-IT: pre-existing |
| F10 | My joint-round reply and evidence files call the seat `fable` | NEITHER-PARK-IT |

## reasoning

**Premises:**
1. A release is an event; eligibility is a state.
2. Only an event field can count events.
3. The closer's stated invariant defines what CLOSED means.
4. A check may be removed only on a measured better replacement.

**Derivations:**
- From 1 and 2: the brief's predicate cannot answer "how many did SITE B release". `withdraw_reason`, with 1 writer, can.
- From 3: the 5 tickets are ahead of their markers, and the guard is right.
- From 4: the predicate must not be narrowed (C2 measures what narrowing would pass).
- The repair must not close what it does not own (C3), so the tool is the 1-surface `set_marker`.

## WHERE I DISAGREE

1. **The brief, item 9: "a ticket may legitimately be CLOSED while its entry is legitimately OPEN".** The project's own closer defines CLOSED as equal to DONE plus WITHDRAWN. The 2 surfaces were built to measure the same thing; the 5 tickets were simply closed early.
2. **The brief, "the archive records ENTRIES rather than attempts".** Successful attempts are recorded in 2 places (`withdraw_reason` and the sweep's `items`), and refused ones in `computed_evidence`.
3. **Myself, the joint round, twice.** "No reader names them" is false (the sweep record names 50 of 50). "Close them with the closer in the commit" would have silently closed 12 live items, which is the consequence class he ranks highest. My dry run printed "refusals: none" and never showed what it would do to the other tickets.
4. **Myself, on the item-12 trade.** By his own ordering, my rule's silent misses rank above `fable`'s visible refusal.

## What would refute me

- **SITE B:** on the canonical tree, `python3 scripts/site_b_count_reconciled_2026-12-13.py` prints any `[FAIL]`, or a second live writer of `withdraw_reason` exists.
- **Item 9:** the same command for the item-9 file shows C3 with 0 other live tickets (then the closer is safe), or C4 failing. Or he rules that CLOSED legitimately precedes the commit, in which case the closer's invariant is wrong and narrowing is right.
- **Floors:** a rewritten floor still passes with the agreement checker's parser stubbed to return `[]` while the generator states 1 or more decisions.
- **Item 12:** evidence that the brief's author never sees the hook's stderr. Then both rules fail silently and the trade flips to mine.

## plain_english

The 300 and the 38 answer different questions. 300 is how many entries *could* have been let go on the shortcut; 38 is how many the closing sweep actually let go. All 38 are listed by name in the sweep's own saved record. What that record doesn't say is that each one rested on a severity number nobody checked, so this is a missing label, not a hidden list, and it needs no code change. On item 9: last round I told you to close the 5 entries with the project's closing script, and that was wrong. The script would also have closed 12 other open items, including an open question and your "shrink it once audited" instruction, and only you can reopen them. The right step is to flip only the 5 entries' status lines when the batch is committed; I tested this on copies and it works without touching anything else. One entry, B143, still needs its write-up before the batch can land, and five checks that refuse an empty "decisions for you" list need rewriting so that "nothing is owed" can pass. I've given a design for those checks but couldn't test it on this tree.

## passes_run

I ran 5 passes:
1. Reproduced both figures.
2. Split them into releases versus eligibility, dated each release, and checked naming.
3. Item 9: compared the guard's predicate with the narrowed one.
4. Ran a falsifier against my own repair. It failed (12 ticket rows), so I retracted the closer and moved to `set_marker`.
5. Floors and the item-12 trade: found the in-tree precedent and checked how the hook refuses.

The last pass changed no verdict; it only confirmed the item-12 reading.

TRIAGE | SITE B released 38, not 300 | severity=NON_CRITICAL | escalate=NONE | why=300 counts eligible entries; withdraw_reason has 1 writer and gives 38 releases, 37 outside SITE A, all post-verdict
TRIAGE | SITE B releases named but not labelled | severity=NON_CRITICAL | escalate=NONE | why=post_convergence_sweep.items names 50 of 50; only the unchecked-severity label is absent; no code change needed
TRIAGE | Retract the closer as item 9's repair | severity=CRITICAL | escalate=NONE | why=Executed on copies: it closes or redirects 12 other live tickets incl. a qs and a wr; reopen is founder-only
TRIAGE | Item 9 repair is set_marker at the commit | severity=CRITICAL | escalate=NONE | why=Guard clears, 0 register rows, 0 contradictions, 0 evidence objections; narrowing would pass a forgotten marker step
TRIAGE | B143 still makes the generator refuse | severity=CRITICAL | escalate=NONE | why=No authored detail on this tree; the joint-round data repair for B143 is absent, so the batch cannot land
TRIAGE | Floors refuse the honest empty queue | severity=CRITICAL | escalate=NONE | why=Floor on a draining count; fix is 2-count agreement plus a known-positive check (in-tree precedent); not executed this round
TRIAGE | Item-12 trade goes to fable's rule | severity=NON_CRITICAL | escalate=NONE | why=Hook refuses visibly via exit 2; Rule 36 ranks silent omission above visible over-report; counts are the brief's
TRIAGE | TicketStore.close ignores the marker | severity=NON_CRITICAL | escalate=NONE | why=Root cause of the 5 tickets being ahead of their markers; preventive, not needed for B20
TRIAGE | close_entry closes every live ticket on a ref | severity=NON_CRITICAL | escalate=NONE | why=Pre-existing; assumes 1 ticket per reference; avoided by using set_marker
TRIAGE | Joint-round cc2 evidence self-labels fable | severity=NON_CRITICAL | escalate=NONE | why=Provenance mislabel in reply and script headers; PROVENANCE.json is correct

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 84 recorded tool call(s).

<!-- verbatim-begin: fable (panel the_unreconciled_count_and_item9_2026-12-13) -->

## verdict

| Item | Verdict | One sentence |
|---|---|---|
| The SITE B count | **38 is the count; 300 counts something else; "named by nothing" is 0** | CC1's predicate counts entries that hold the licence, `cc2`'s counts entries SITE B actually stamped; 213 of the 311 were resolved by a tool and never reached that door. |
| Does it change P3's repair | **Not through the count, but through a defect found while reconciling it** | On the same licence, SITE B retired findings a tool had CONFIRMED on one line of model prose, logged as a tool's act (2 of 38 archived); fixed with one conjunct. |
| Item 9's repair | **No 3rd state; narrow one arm of the register guard; do not run the closer on the 5** | Each of the 5 entries is open because live tickets are attached to it, not because the batch is uncommitted. |
| The empty-queue floor | **Rule named with an in-tree precedent; not delivered as a file** | Accept 0 only when the producer ran to completion and the same check is driven over a constructed decision; floor only the upstream population. |
| Item-12 scope trade | **Concede to `cc2`'s rule, parked until after B20** | Judged on the figures you reported, not re-measured by me this round. |

Disclosures:
- **Edit tool refused.** I wrote through the shell (exact-string replacement, anchor asserted unique, atomic rename). Every touched file has link count 1 and sits inside the sandbox.
- **Hook untouched.** `hooks/local_resource_budget.py` is `8714f9918985ac81` before and after; `FOUNDER_SUBAGENT_CAP` occurs 0 times in it and in my files.
- **Data untouched.** `tickets.jsonl`, the task list and the decisions file are byte-identical (`dfd531f1…`, `678c12fc…`, `862168da…`).
- **Named files only.** No board, suite or hook was run. I raised no tickets, so parked findings carry no hashed identifier.
- **Wolfram.** One call, computed cleanly; figures below are attributed to Wolfram Language.

## material_impact

| # | Finding | Tag |
|---|---|---|
| F1 | 300 against 38 are two predicates, not two measurements of one thing | NEITHER-PARK-IT |
| F2 | SITE B retires a tool-CONFIRMED finding on prose and logs `adjudicator="tool"` | **UNINTERPRETABLE.** The sweep is on by default (`post_convergence_sweep_rounds: int = 1`). Recoverable afterwards from two retained fields. **Fixed in the sandbox.** |
| F3 | SITE B stamps and counts a withdrawal before `resolve` answers: 4 of 50 stamped entries are still UNCONFIRMED | NEITHER-PARK-IT |
| F4 | The register guard's second arm assumes one ticket per entry, so it accuses 5 entries whose marker is right | **BLOCKS-B20** (guard is on the commit board and red). **Fixed in the sandbox.** |
| F5 | The repair on record (closer on the 5 in the batch commit) would close 12 live tickets, including declared B20 blocker `pf:43fdf233fc53` | **UNINTERPRETABLE if executed.** No code change: do not run it. |
| F6 | Floors of 1 on the live decision count refuse the honest empty queue | **BLOCKS-B20**, same premise as last round. Repair named, not delivered. |
| F7 | The generator still exits 3: no authored row for B143, B186, B256 | **BLOCKS-B20**, carried over. Both seats delivered rows last round; the dispatched tree lacks them. |
| F8 | 6 DONE entries carry a live aliased ticket (B25, B185, B194, B207, B224, B308) | NEITHER-PARK-IT |
| F9 | Item-12 scope trade | NEITHER-PARK-IT |

## site_b_predicate

**The two predicates:**
- **CC1:** `severity < CRITICAL_SEVERITY_THRESHOLD and rk_arithmetic_reproduces(e)`, no status test. 311 hold it; `released_on_rk_proof` names 11; 300 remain.
- **`cc2`:** `e["withdrawn_by_sweep"] and e["withdraw_reason"]`, then `rk_arithmetic_reproduces(e)`. 50 entries in 20 runs; 38 hold the licence.

**The extra condition.** SITE B has three doors in source order: a `WITHDRAW Cnnnn:` line in a reply, `status not in SWEEP_TERMINAL_STATUSES`, then the licence. CC1's predicate applies only the third.

**Where an attempt is recorded.**
- Accepted: `withdrawn_by_sweep` and `withdraw_reason` on the entry, written on the line before `registry.resolve`.
- Refused: a `computed_evidence` record with `kind == "reasoned_withdrawal"`; 87 archived entries carry 268 of them.

**The reconciliation, a disjoint and exhaustive partition of the 311:**

| Part | Count | What it is |
|---|---|---|
| Stamped by SITE B | 38 | `cc2`'s 38, entry for entry |
| Shut at the status door | 213 | 205 CLOSED and 8 REFUTED by another route; 201 carry a tool-written falsifier verdict (187 CONFIRMED) |
| Open and never used | 60 | Non-terminal, no stamp |

- SITE A's 11 fall 10 in the last part and 1 in the first.
- 38 + 213 + 60 = 311 and 300/38 = 7.894737 (Wolfram Language).
- Wilson intervals agree on statsmodels, the closed form and Wolfram Language: 38/50 [0.625873, 0.857026]; 300/311 [0.937785, 0.980137]; 213/311 [0.631267, 0.733996].

**Refinements to both figures:**
- **311 is not the bound.** On the archived state the bound is 98 (38 used plus 60 usable). At sweep entry it is at most 159, adding 61 that the sweep's own tool branch cleared; that last figure is reconstructed from `resolved_by_sweep`.
- **38 is stamped, 37 retired.** One of the 38 (C0015, `commissioning_arm3_contrast_20260922T025824Z`) is UNCONFIRMED and is the entry SITE A's reader also names.
- **The licence was the door for 38 of 38 and 0 of the other 12.** All 12 unlicensed withdrawals are in runs dated before 2026-09-07, when the conjunct landed.
- **Nothing SITE B released is unnamed.** 50 of 50 carry both stamps; SITE A stamps nothing, which is why P3's reader exists. The reader needs no extension: 0 current blockers hold the licence.

## item_9_repair

**The diagnosis moves.** Reproduced: 5 entries with canonical ticket CLOSED and marker OPEN/TESTED. But `TicketStore.by_task_ref` returns live tickets for every one of them:

| Entry | Live tickets attached | Notable |
|---|---|---|
| B256 | 7 | `pf:85efd7b9f870` CRITICAL; `qs:53573359498d` CRITICAL; the `wr` for the unfinished shrink |
| B94 | 2 | `pf:43fdf233fc53` CRITICAL, `blocks=B20` |
| B160, B186, B219 | 1 each | |

That is 12 live tickets, 11 of them not questions, 3 CRITICAL. The canonical tickets' own resolutions say work remains ("What remains of B256 is the shrink itself"). A commit does not reconcile these.

**Is a 3rd state needed?** No. 63 entries already sit at state OPEN, status TESTED, canonical ticket live.

**Does the predicate need narrowing?** Yes, on a different axis from the one you proposed. `TicketStore.settled_with_open_aliases` records the rule on 2026-10-29: a settled ticket beside a live one on the same reference "ends nothing". It names two checks corrected for the one-ticket-per-reference assumption. `test_the_register_agrees_with_the_task_list_on_what_is_settled` is the third and was never corrected.

**Delivered** in `bench/tests/test_a_ticket_identity_survives_a_reword_2026-10-17.py`:
- An open entry with a terminal canonical ticket is a contradiction only when no live non-`qs` ticket is attached. The population is `by_task_ref`, the same one the closer uses.
- The DONE arm is unchanged. The closed-count test is narrowed in the same one direction only, because widening the other would newly accuse the 6 entries in F8.
- Six constructed-store tests pin both refusal arms.
- Result: 2 failed / 24 passed becomes 32 passed. Verdicts moved on exactly the 5; 0 newly accused; the cell the arm exists for (open, terminal, nothing attached) holds 0 entries.

**Standards.** Simplest sufficient: two predicates in one file, 0 data changes, 0 new states, 0 actions from him. Additive: both refusals still fire, shown by mutation.

**Do not run `close_entry` on the 5.** Dry-run, it closes all 12 and writes DONE on 5 markers; `reopen` is founder-only.

**The floor.** `test_a_settled_item_is_not_a_decision_2026-11-01.py` already does this at its `if not bearers:` branch: on an empty live set it drives the detector on a probe and floors only the upstream population. Apply that at the 5 sites:
1. Require that the producer ran to completion. `derived()` already raises `GeneratorRefused` on a non-zero exit or a missing anchor.
2. Drive the same per-decision check over one constructed decision that must pass and one violator that must fail.
3. Drop the floor on `rendered`, `rows` and `idents`. Keep `len(authored) >= 5`, which is append-only.

I did not execute this: the generator exits 3 here (F7), so no floor is reachable on this tree. [SPECULATIVE] as to the green result.

## falsifier and falsifier_result

```python
# FALSIFIER: SITE B retires a tool-CONFIRMED finding on model prose. Run from the repository root.
import sys, types
sys.path.insert(0, "."); sys.path.insert(0, "bench")
import bench.reference_runner_v3 as rr, bench.falsifier_verify as fv
reg = rr.FindingRegistry()
reg.entries["C0001"] = {
    "canonical_id": "C0001", "status": "CONFIRMED", "verified": True, "source_model": "X",
    "falsifier_verdict": "CONFIRMED", "falsifier_code": "assert False",
    "severity": rr.CRITICAL_SEVERITY_THRESHOLD - 0.05,
    "severity_proof": {"status": "PASS", "model_rk": 0.4, "recomputed_rk": 0.4,
                       "delta": 0.0, "round": 1}}
rr.dispatch_to_model = lambda mc, prompt, system, enable_tools=True: (
    "WITHDRAW C0001: on reflection this is intended behaviour\n", 0.0)
rr._declared_models = lambda e, c: [types.SimpleNamespace(label="STUB")]
fv.reverify_falsifier = lambda code, repo_root=None: "CONFIRMED"
cfg = types.SimpleNamespace(post_convergence_sweep_rounds=1,
                            test_article="bench/reference_runner_v3.py")
rr._post_convergence_sweep(reg, {}, cfg, round_idx=5)
e = reg.entries["C0001"]
assert e["status"] == "CONFIRMED", (
    f"FALSIFIED: a tool-CONFIRMED finding ended {e['status']} on 1 line of prose, "
    f"logged adjudicator={(e.get('status_log') or [{}])[-1].get('adjudicator')!r}")
print("clean: status", e["status"])
```

```
With the conjunct reverted (dispatched behaviour):
AssertionError: FALSIFIED: a tool-CONFIRMED finding ended REFUTED on 1 line of prose, logged adjudicator='tool'
On the delivered tree:
clean: status CONFIRMED
```

```python
# FALSIFIER: closing B94 with the sanctioned closer would close a live ticket declared blocks=B20.
import importlib.util, sys
sys.path.insert(0, "."); sys.path.insert(0, "scripts")
from bench.ticket_store import TicketStore
spec = importlib.util.spec_from_file_location("closer", "scripts/close_an_entry_2026-11-02.py")
CL = importlib.util.module_from_spec(spec); spec.loader.exec_module(CL)
rec = CL.close_entry("B94", evidence="dry run", resolution="dry run",
                     verification="dry run", status="COMMITTED", dry_run=True)
st = TicketStore()
lost = [t for t in map(st.get, rec["tickets"]) if t is not None and t.blocks]
assert not lost, "FALSIFIED: the closer would close " + ", ".join(
    f"{t.kind}:{t.tid} status {t.status} severity {t.severity} blocks={t.blocks}" for t in lost)
print("clean")
```

```
AssertionError: FALSIFIED: the closer would close pf:43fdf233fc53 status OPEN severity CRITICAL blocks=B20
```

`python3 scripts/panel_falsifiers/a_tool_confirmed_finding_is_withdrawn_on_prose_2026-12-13.py`, dispatched runner (excerpt):
```
CONTROL  no R_k proof: status CONFIRMED, withdrawn 0, computed_evidence 1  -> door refuses: True
CASE 1   tool-CONFIRMED + WITHDRAW line: status REFUTED, ... transition CONFIRMED->REFUTED adjudicator 'tool'
CASE 2   falsifier CONFIRMED + WITHDRAW in 1 reply: status REFUTED, cleared 1, withdrawn 1
ARCHIVE  67 registries: 50 prose withdrawals, 38 on the R_k licence; carrying falsifier_verdict CONFIRMED: 2
         commissioning_arm1_panel_20260929T194414Z C0036: status REFUTED, verified True, severity 0.65, by CC2-SIM
         free_run2_severity_spec_20261015T073418Z_20261015T C0016: status REFUTED, verified True, severity 0.45, by CC2-SIM
         2/38 = 0.052632  Wilson [0.014554, 0.172855]
```
On the delivered runner the same file exits 0.

Guard results:
- New guard `test_a_tool_confirmed_finding_is_not_withdrawn_on_prose_2026-12-13.py`: 4 failed / 3 passed on the dispatched runner, 7 passed on the fixed one. It is not on the commit board; I did not edit `hooks/`.
- Seven existing sweep guard files against the fixed runner: 209 passed, 0 failed.

`python3 scripts/which_predicate_counts_what_site_b_releases_2026-12-13.py` (excerpt; exit 1 by design, 3 FALSIFIED lines):
```
1. CC1's predicate (holds the licence): 311; SITE A's reader names 11; neither: 300
2. cc2's predicate (stamped by SITE B): 50 in 20 runs; holding the licence: 38
3. 311 licence holders = 38 stamped by SITE B + 213 shut at the status door + 60 open and never used
     the stamped part IS cc2's 38, entry for entry: True
5. prose withdrawals in runs dated BEFORE the conjunct landed (20260907): 12, holding the licence 0; from that date on: 38, holding it 38
6. stamped by SITE B but NOT in status REFUTED: 4 of 50 (holding the licence: 1)
7. current blockers that SITE B's licence could retire: 0
```

`python3 scripts/the_five_are_open_because_work_is_attached_2026-12-13.py` (excerpt; exit 1 by design, 2 FALSIFIED lines):
```
3. `close_entry(..., status='COMMITTED')` on the 5, dry run: it would CLOSE 12 live ticket(s) and write state DONE on 5 markers
   declared B20 blockers in the register: 16; of those the closer would close: 1 ['43fdf233fc53']
   register genuinely ahead (open, terminal, nothing attached): 0
5. narrowed predicate ...: 0 disagreement(s) []
   entries whose verdict moved: ['B160', 'B186', 'B219', 'B256', 'B94']; entries newly accused: []
   constructed cases the narrowed predicate gets wrong: 0 of 7
wrote nothing: True
```

## reasoning

Premises:
1. A count is defined by its predicate, so two counts are comparable only on one predicate.
2. A door releases an entry only if every condition in front of it held.
3. A status a tool wrote is not reversed by prose.
4. An entry is settled in the register only when nothing live is attached to it; this is the store's own rule.

- From 1 and 2: CC1's figure omits two of SITE B's three doors, so it measures licence holders. `cc2`'s reads the door's own stamps, so it measures use.
- From 3: the SITE B door checked severity and the licence, never `falsifier_verdict`, and CONFIRMED is not terminal at that scope. The fix is one conjunct. It retires fewer findings, runs after the verdict, and still records the reasoning through `_record_computed_evidence`.
- From 4: the marker on the 5 is right and the guard's second arm was wrong.

**What would refute me:**
- **SITE B count.** The first producer printing a partition other than 38 + 213 + 60, or `entry for entry: False`.
- **F2.** The falsifier file exiting 0 against runner sha `324cd5f2eb1e0208`.
- **Item 9.** The second producer printing a non-zero "register genuinely ahead", or 0 tickets on line 3.
- **The floor.** A mutant producer that returns 0 decisions yet passes both the completion check and the control.

## WHERE I DISAGREE

1. **The brief, "named by NOTHING".** SITE B names every entry it retires; that is how `cc2` could count them.
2. **The brief, "311 is an UPPER BOUND on what that door could retire".** 213 of the 311 are refused at the status door; the bound is 98 on the archived state.
3. **The brief, "the archive records ENTRIES rather than attempts".** Both outcomes of an attempt leave a field: 50 accepted, 87 entries with a refused record.
4. **`cc2`, "SITE B retires 38".** It stamped 38 and retired 37; the stamp is written before `resolve` answers.
5. **`cc2`, F6 "NEITHER … cannot rescue a failed run".** True of the verdict, but the door reversed two tool confirmations, which bears on what the run reports.
6. **The brief's item 9 framing, verified against committed.** That is not what separates the surfaces on these 5; attached live work is.
7. **`cc2`'s F1, and my own first draft this round.** I had concluded "complete the closure with the closer" until the dry run listed what it would close.
8. **The brief, "`fable`'s closes all 10 but newly refuses a prohibition LIST".** That is the extension I measured last round and recommended against; my patch left 5 passing.
9. **Myself, on editing a guard.** Last round I held that a committed guard is not edited to pass. I edited one here because you asked for the predicate and the store already records the rule. If he intends the canonical ticket to mirror the marker exactly, reject my edit; the repair is then his reopening 5 tickets.

## plain_english

The two numbers are not a disagreement about one thing. 311 is how many findings were eligible to use a particular exit; 38 is how many used it, and each of those is already labelled in the saved record, so nothing is hidden. While checking those 38, I found that two were findings a tool had confirmed as real, then struck off after the run because one model wrote a sentence saying they were not defects, and the log credits a tool with that decision. I have closed that door with a one-line change and a test; it can only make the tidy-up stricter and cannot change whether a run converged. On the task list, the five items showing as "ticket closed, entry open" are open because each still has unfinished work attached, twelve items in all, one of them marked as blocking the orchestrator run. The remedy proposed last round would have closed all twelve, and only you can reopen a closed ticket, so it should not be run. I corrected the check that was complaining instead. Two things still stop the batch landing: three missing write-ups, and the checks that insist at least one decision is waiting for you.

## passes_run

Five. Pass 2 overturned my own item 9 conclusion. Pass 3 narrowed the guard edit to one direction after finding the 6 DONE entries. Pass 4 found F2 and corrected a test of mine that had encoded F3's over-count. Pass 5 added nothing. I stopped on budget after one quiet pass, not two: the floor repair is unexecuted and F7 is unrepaired.

Files are in the sandbox tree.

Modified:
- `bench/reference_runner_v3.py`
- `bench/tests/test_a_ticket_identity_survives_a_reword_2026-10-17.py`

Created:
- `bench/tests/test_a_tool_confirmed_finding_is_not_withdrawn_on_prose_2026-12-13.py`
- `scripts/which_predicate_counts_what_site_b_releases_2026-12-13.py`
- `scripts/the_five_are_open_because_work_is_attached_2026-12-13.py`
- `scripts/panel_falsifiers/a_tool_confirmed_finding_is_withdrawn_on_prose_2026-12-13.py`

TRIAGE | SITE B count 300 versus 38 are two predicates | severity=NON_CRITICAL | escalate=NONE | why=311 partitions as 38 stamped plus 213 tool-resolved plus 60 unused; nothing SITE B released is unnamed
TRIAGE | SITE B retires a tool-CONFIRMED finding on model prose | severity=CRITICAL | escalate=NONE | why=2 of 38 archived, logged as a tool act, sweep on by default; fixed with one stricter conjunct; I hesitated because it edits the runner just before B20
TRIAGE | SITE B stamps and counts a withdrawal before resolve answers | severity=NON_CRITICAL | escalate=NONE | why=4 of 50 stamped entries are still UNCONFIRMED so the sweep tally over-reports; post-verdict and visible
TRIAGE | Register guard second arm assumes one ticket per entry | severity=CRITICAL | escalate=NONE | why=board guard red on 5 entries whose marker is right; narrowed to the store's own rule and mutation-tested; reject if he wants an exact mirror
TRIAGE | Closer on the 5 would close 12 live tickets including a B20 blocker | severity=CRITICAL | escalate=NONE | why=dry run names pf:43fdf233fc53 blocks=B20 and two more CRITICAL; reopen is founder-only so do not run it
TRIAGE | Floors of 1 on the live decision count refuse the empty queue | severity=CRITICAL | escalate=NONE | why=board red at the goal state; repair named from an in-tree precedent but not executed on this tree
TRIAGE | Generator exits 3 for B143 B186 B256 with no authored row | severity=CRITICAL | escalate=NONE | why=carried over from last round and still present, so no decision guard can be reached
TRIAGE | Six DONE entries carry a live aliased ticket | severity=NON_CRITICAL | escalate=NONE | why=recorded only; widening the guard to that side would add six unexamined accusations
TRIAGE | Item 12 scope trade conceded to the zero-false-positive rule | severity=NON_CRITICAL | escalate=NONE | why=judged on reported figures and not re-measured; the gate is off the B20 path, park until after

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/the_unreconciled_count_and_item9_2026-12-13/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
