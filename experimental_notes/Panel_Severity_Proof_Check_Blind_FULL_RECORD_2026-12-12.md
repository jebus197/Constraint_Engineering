# The severity proof check, blind round

Record written 2026-12-24T23:38:17+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A blind round on the severity formula that needs inputs nothing calculates. George had handed that decision over, and the seats were asked whether the planned repair was the right one. What was adopted is recorded, item by item, in `THE_FIX_LIST_LIVE_2026-12-10.md`.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — B143, THE SEVERITY PROOF DOOR: IS R1 THE RIGHT REPAIR AT ALL?

Round: `b143_the_proof_door_is_misnamed_2026-12-12`. Free seats only (`cc2`, `fable`).
Blind. The founder authorised this round on 2026-12-12 and removed the hold: entry
B143 THE APPENDIX'S SEVERITY FORMULA CANNOT BE COMPUTED is no longer reserved to
him. His words: *"nothing about any of those I have seen so far can be classed as
'computationally irreducible' and/or as meeting our now long established HIL
guidance/intervention criteria"*, and *"I am in that regard therefore open to fixes
suggested by you and the panel, providing they meet our previously (and now also
long established) 3 formal project standards"*.

**SO THIS ROUND MUST PRODUCE A DECISION, NOT A HOLD.** The 2026-11-14 blind and
joint rounds both returned HOLD FOR THE FOUNDER on R1. That answer is no longer
available. A verdict of HOLD will be recorded as not having answered.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-12T22:20:56+00:00
TICKET ROWS AT FREEZE 9208

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/reference_runner_v3.py` | `9e2a541219a5d180` | 1311747 | 2026-12-09T06:46:56+00:00 |
| `bench/reference_runner.py` | `3fecf8f7cb88d19d` | 191309 | 2026-10-30T00:22:00+00:00 |
| `docs/MATHEMATICAL_APPENDIX.md` | `4c4ad5d39fe5a7be` | 209154 | 2026-12-12T11:46:26+00:00 |
| `bench/directives/universal/cdsfl_core_formal.md` | `5342cdbf4a330c14` | 33108 | 2026-11-14T06:14:09+00:00 |
| `scripts/which_door_does_the_proof_licence_2026-12-12.py` | `fd9d1d16f42a9814` | 9122 | 2026-12-12T11:48:25+00:00 |
| `scripts/does_the_proof_licence_change_any_outcome_2026-12-12.py` | `2a7e9186be7a084c` | 8981 | 2026-12-12T22:02:39+00:00 |
| `<batch source set>` | `165d1b544012e619` | 169 changed source path(s) | 2026-12-12T22:20:56+00:00 |

## REQUIRED SECTION 1 — What is established, so no seat re-derives it

Reproduced from the record rather than restated. Check any of it you doubt.

1. `bench/reference_runner_v3.py:11047` — `severity_is_proven(entry)` returns
   `severity_proof_status(entry) in _RK_PROOF_ACCEPTED`, i.e. PASS or WARN. It is
   byte-for-byte the pre-panel predicate; nothing from the 2026-11-14 rounds was
   adopted into the live tree.
2. The proof it reads is produced by `bench/reference_runner.py:_validate_rk_computation`
   (line 2915), which recomputes `R_k` from `R_old`, `q`, `S_k` and `nu_eff`. Its own
   docstring reads: *"Advisory only — logs discrepancies, never rejects findings."*
   It takes 1 argument, `corroboration_text`, and reads 0 severity fields.
3. `docs/MATHEMATICAL_APPENDIX.md:420` states: *"Orthogonality with R_k. nu_k
   measures novelty; c_ext measures search quality; R_k measures validity. These
   three are independent dimensions."*
4. `bench/directives/universal/cdsfl_core_formal.md:417` fixes `c_d(f)` to the
   domain's own scale `sigma_d`, and `:421` gives the gate as
   `critical_d(f) <=> c_d(f) >= theta_d` with `theta_d` a distinguished element.
5. `docs/MATHEMATICAL_APPENDIX.md:1479` states the CURRENT definition as an ordered
   pair, `severity_d(f) = ( c_d(f) , credence(f) )`, with `:1482` adding that
   section 7.7 is NOT removed and remains the definition of the credence factor.
6. The 3 live call sites do NOT read the same number. SITE A, release, line 4470,
   reads `effective_severity(e)`. SITE B, reasoned withdrawal, line 9810, reads raw
   `float(e["severity"])`. SITE C, calibration demotion, line 11241, reads no
   severity in the proof conjunct and sits behind `_is_demotion_eligible`, whose
   first clause requires `severity >= CRITICAL_SEVERITY_THRESHOLD`.
7. SITE C's archived population is 0, established by CALLING `_is_demotion_eligible`
   rather than reconstructing its clauses, and its enclosing
   `cfg.severity_calibration_enabled` defaults False. The "133 of 133" figure that
   once described it is a partition by severity BAND mislabelled as a partition by
   DOOR. Producer: `scripts/which_door_does_the_proof_licence_2026-12-12.py`.
8. `fable`, 2026-11-14 blind round, verbatim: *"the terminal door under R3 is
   consequence-side: `c_d < theta_d` checked against the manifest, plus
   harness-computed credence (`compute_sev_f` / section 7.8 S_v), with no coincidence
   requirement. The brief's R1, taken as final, would fossilise a category error at
   0.05 tolerance."*
9. `cc2`, 2026-11-14 blind round, verbatim: *"The real repair is that the comparison
   site must take a domain and an ordering, not a float."*

## REQUIRED SECTION 2 — The measurement this round adds, and it is new

**THE LICENCE IS ALREADY INERT FOR MOST OF THE ENTRIES IT REACHES.** Every figure
reported to the founder until today counted entries whose PROVEN STATUS would flip.
That is not the same population as entries whose DECISION would flip, because at
SITE A the licence is conjoined with a falsifier condition that can make it
redundant: an entry whose falsifier has already resolved CONFIRMED does not block
whether the proof holds or not.

Measured 2026-12-12 over the same 652 archived PASS/WARN entries, cut 0.7,
tolerance 0.05:

- SITE A branch reached: 519. Licence CONSEQUENTIAL for 150 of 519 = 0.289017,
  Wilson [0.251681, 0.329454], Clopper-Pearson [0.250352, 0.330106].
- Entries LOSING the licence under R1 at SITE A: 422 of 519 = 0.813102.
- **Entries whose SITE A DECISION ACTUALLY FLIPS: 126 of 519 = 0.242775**, Wilson
  [0.207864, 0.281465], Clopper-Pearson [0.206478, 0.282030]. Of the 422 that lose
  the licence, 296 lose nothing, because the falsifier had already done the work.
- SITE B: 519 reached, 422 flip, but that site fires only when a reasoned withdrawal
  is ATTEMPTED and the archive records entries rather than attempts, so 422 is an
  UPPER BOUND there and not a count.
- SITE C: 0 reached, 0 flip.

Producer: `scripts/does_the_proof_licence_change_any_outcome_2026-12-12.py`, written
2026-12-12 and NOT YET COMMITTED, so these figures are true of the working tree and
not of HEAD. Re-run it before quoting any of them. It imports its population from
the door producer rather than rebuilding it.

**Formal, on 2 routes that agree exactly.** z3 and an exhaustive enumeration over a
grid both return: the repoint cannot LOOSEN either site (unsat; 0 states); a SITE A
flip is reachable (sat) and requires the falsifier to be UNRESOLVED (unsat with it
resolved; 0 of 70 enumerated states); and at or above the cut neither site can
differ at all (unsat; 0 states). **The 2 unsat results on loosening are
near-tautological** — a conjunction can only shrink — and must not be quoted as a
strong proof. The informative result is the third: the mechanism by which 296 of 422
are inert.

**A HYPOTHESIS OF MINE THAT FAILED, recorded rather than dropped.** I proposed that
`R_k` might be a per-ROUND quantity, making the comparison a grain error. It is
REFUTED: 0 of 31 (run, round) groups share a single `R_k`, and the corpus carries
359 distinct `R_k` values against 35 distinct severities. `R_k` is per-finding. The
category objection does not rest on grain.

## REQUIRED SECTION 3 — The position to attack

**MY POSITION: R1 IN ITS TOLERANCE FORM SHOULD BE REJECTED, NOT HELD, AND THE
SIMPLEST SUFFICIENT REPAIR CHANGES 0 DECISIONS.**

The door is MISNAMED, and the mismatch is against the project's own stated intent
rather than against a new idea. The comment above `_RK_PROOF_ACCEPTED`, at
`bench/reference_runner_v3.py:10974`, reads: *"A severity that reproduces from its
own stated parameters is arithmetic. One that does not is a vote, and CDSFL has no
votes."* The predicate underneath it tests whether `R_k` reproduces. Those are
different quantities, and the appendix calls `R_k` an independent dimension
measuring validity.

Requiring `|severity - R_k| <= 0.05` therefore demands that a residual-risk figure
numerically coincide with a consequence figure. That is a coincidence test, not a
proof about the licensed number, and it is `fable`'s own 2026-11-14 phrase: it
would fossilise a category error at 0.05 tolerance.

The repair I propose, in 4 parts, each additive:

- **P1.** Rename the predicate to what it computes (`rk_arithmetic_reproduces`),
  RETAINING `severity_is_proven` as an alias so no caller and no guard breaks.
  Nothing removed.
- **P2.** KEEP the conjunct at all 3 sites. Removing it loosens the gate, which is
  the direction the design's own comment forbids: *"An unproven severity may never
  make the gate LOOSER."*
- **P3.** RECORD at the decision that the severity proof is an `R_k` proof and that
  the terminal door is consequence-side, so the gap is visible rather than latent —
  the same pattern as the 2026-11-26 domain-cut repair, where resolving is
  unconditional and acting is not.
- **P4.** Write finding J-A into the appendix and give section 7.7.1 a row in the
  7.10 status table. Today `7.7.1` occurs once in a 2476-line file, on its own
  heading, with 0 inbound references, while the superseded 7.7 product sits under
  the unqualified heading "Per-Finding Severity".

**COST: 0 archived decisions move. 0 past measurements are devalued. No flag, and
nothing is switched off.** The founder's stated concern was exactly this: *"Preferably
one that does not devalue any of the work we have done on this topic so far?"*

**THE STRONGEST FALSIFICATION OF MY OWN POSITION, STATED SO A SEAT NEED NOT FIND
IT.** P1 to P4 leave a live release door gated on a quantity I have just argued is
the wrong one. 126 archived release decisions rest on it. A seat may reasonably
hold that leaving a known-wrong gate in place while renaming it is cosmetic — the
lowest rung of the founder's own consequence ordering, adopted 2026-12-12, whose
levels are silent omission > visible over-report > cosmetic. If that is right, my
position fails clause 1 of his sufficiency standard and R1 should land after all,
category error and all, on the ground that a tighter wrong gate beats a looser
wrong gate. **Say whether that is right.** If it is, R1's tolerance form is the
answer and my 4 parts are an evasion.

**A SECOND FALSIFICATION.** P2 keeps the conjunct on the ground that removing it
loosens. But a conjunct that is inert for 296 of 422 entries and wrong for the rest
may be worth removing precisely BECAUSE it is doing no honest work, with the
falsifier condition carrying the load. Measure whether removing the conjunct
entirely, leaving the falsifier condition alone, changes any SITE A decision.

## REQUIRED SECTION 3a — WHERE THE FIX MUST BE DELIVERED

**Write the fix INTO the sandbox repository tree at its real path, as a file.** An
edited `bench/reference_runner_v3.py`, an edited `docs/MATHEMATICAL_APPENDIX.md`, a
new guard under `bench/tests/`, a new producer under `scripts/`. A fix described in
prose is not delivered, and a fix written to scratch space is destroyed when the
sandbox is torn down: rounds 5 and 6 of 2026-09-10 returned 0 source files for
exactly that reason while both seats reported writing and running working code.

**And it must carry a runnable falsifier you EXECUTED**, with the exact command and
the pasted output. A fix without one is a hypothesis, not a fix.

**THE FOUNDER'S OWN CONFLATION QUESTION, PUT TO THE PANEL VERBATIM, 2026-12-12:**
*"Perhaps you (or me) may have been conflating residual risk with severity?"*
Answer it. `R_k` is the residual-risk recursion; severity is a per-domain
consequence. State plainly whether the door conflates them, whether this brief's own
framing still conflates them anywhere, and whether that changes any verdict above.

## REQUIRED SECTION 4 — What each seat owes

- A verdict on R1's tolerance form: ADOPT or REJECT. **HOLD is not available.**
- A verdict on P1, P2, P3 and P4 separately, each ADOPT or REJECT.
- The measurement in section 2 reproduced or refuted, by execution, output pasted.
- Both falsifications in section 3 answered directly.
- On composability, as the founder defines it: a composed repair may be recommended
  ONLY with a committed measurement showing it dominates either part alone on a
  NAMED property. Reporting that the parts do not conflict is the weak form his
  definition excludes by name and will be recorded as not having answered.
- On the additive standard, both directions: P1 renames and retains. If you propose
  removing anything, name the property and take the measurement.
- Whether finding J-A — `W(class)` keyed on the consequence partition sitting inside
  the coordinate named `credence`, so the ordered pair double-counts consequence on
  a first-coordinate tie — is correct, and whether it changes any of the above.

## REQUIRED SECTION 5 — What would refute you

Name the file, the command and the result that would change your verdict. A verdict
with no stated refutation condition is an opinion, not a finding.

## REQUIRED SECTION 6 — Output shape

- `verdict` — a table, 1 row each for R1, P1, P2, P3, P4, with 1 sentence of reason.
- `measurement` — section 2 reproduced or refuted, with pasted output.
- `falsification_1` and `falsification_2` — direct answers to both.
- `composability` — the measurement, or an explicit statement that no composition is
  recommended.
- `j_a` — whether finding J-A holds and what follows.
- `falsifier` and `falsifier_result` — a runnable falsifier you EXECUTED, output
  pasted rather than summarised.
- `reasoning` — premises first.
- `disagreement` — the strongest disagreement with this brief's framing. A concurring
  answer carries no information here; there are no votes in this project.
- `plain_english` — 1 paragraph the founder can act on. He is not a mathematician and
  has asked for this question in plain English twice.
- `passes_run` — how many passes, and what the last one added.

## REQUIRED SECTION 7 — Termination

Stop at diminishing returns: when a further pass produces no finding whose absence
could cause a real-world failure, an invalid release, or a wrong number reaching the
founder. State how many passes were run. Do not pad below that threshold.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 18 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel b143_the_proof_door_is_misnamed_2026-12-12) -->

# B143 — seat `cc2` verdict: reject R1, adopt P1–P4, and add a fifth part (P5) that changes the release decision

## verdict

| item | verdict | reason |
|---|---|---|
| **R1** (tolerance form) | **REJECT** | It asks two numbers that the round prompt requests separately — `SEVERITY: 0.0 to 1.0` at `reference_runner_v3.py:20181` and `CORROBORATION … R_k` at about :20200 — to agree within 0.05. That is a coincidence test: it still licenses 16 releases (deduplicated) purely because the numbers happen to agree. |
| **P1** rename to `rk_arithmetic_reproduces`, keep `severity_is_proven` as an alias | **ADOPT** | It is accurate and changes no behaviour, so all 15 test files that reference the predicate keep their meaning. On its own it changes nothing about the decisions. |
| **P2** keep the condition at all 3 sites | **ADOPT** | Taking it out releases 1,090 blockers in the deduplicated archive, a large loosening (see falsification 2). |
| **P3** record that the proof is an `R_k` proof | **ADOPT, but not sufficient** | It makes the problem visible. It does not change the 104 release decisions that currently rest on an unproven severity. |
| **P4** write J-A into the appendix and give §7.7.1 a row in §7.10 | **ADOPT** | J-A holds conditionally (see below). The missing status row is a real documentation gap. |
| **P5** (mine) | **ADOPT** | At SITE A and SITE B, a sub-critical severity may stop a finding blocking only if there is a proof about the consequence (`c_d(f) < θ_d`). No archived entry carries one, so all 104 such entries block again: 104 decisions get stricter and 0 get looser. |

## measurement

I re-ran the brief's producer and reproduced section 2 exactly:

```
archived PASS/WARN proofs : 652
  branch reached (gate number < cut)  : 519
  of those, licence is CONSEQUENTIAL  : 150
  loses the licence under R1          : 422
  ★ DECISION ACTUALLY FLIPS           : 126   flips / reached: 0.242775
SITE B ★ DECISION ACTUALLY FLIPS      : 422
SITE C demotion-eligible, non-terminal: 0
effective_severity == asserted for all 652: True
```

**The denominator is inflated, though.** `archived_entries()` collects every `**/runner_state.json` and does not deduplicate. The appendix's §7.10 row already records that this same pattern picks up 10 copies under `sandbox_harvest/`. My producer (`/tmp/b143cc2/p.py`, scratch space) runs the same calculation with and without deduplication by content hash:

```
== dedup=False files=77 dup_files_skipped=0 entries=3474
   CUR blockers 1942
   R1    blockers  2068 newly_BLOCK  126 newly_RELEASED    0
   DROPC blockers   838 newly_BLOCK    0 newly_RELEASED 1104
   DROPL blockers  2092 newly_BLOCK  150 newly_RELEASED    0
   PASS/WARN+R_k 652 subcrit 519 consequential 150 kept_by_R1_coincidence 24
== dedup=True files=67 dup_files_skipped=10 entries=3170
   CUR blockers 1908
   R1    blockers  1996 newly_BLOCK   88 newly_RELEASED    0
   DROPC blockers   818 newly_BLOCK    0 newly_RELEASED 1090
   DROPL blockers  2012 newly_BLOCK  104 newly_RELEASED    0
   PASS/WARN+R_k 426 subcrit 311 consequential 104 kept_by_R1_coincidence 16
```

In this output, CUR is the live code, R1 is the brief's tolerance form, DROPC removes the proof condition, and DROPL is what P5 does today, because no entry has a consequence proof.

The deduplicated count, 3,170, matches the appendix's "3,170 distinct archived entries", which confirms the deduplication. The corrected SITE A figures are: 88 of 311 flip under R1 = 0.282958 (Wilson [0.235781, 0.335432], Clopper-Pearson [0.233569, 0.336536]), and the condition matters for 104 of 311 = 0.334405 (Wilson [0.284274, 0.388577]). **Every section 2 count is about 1.5× too large. The direction of the result is unchanged.**

## falsification_1

**Its premise is right and its conclusion is wrong.**

- **The premise.** P1–P4 on their own leave 104 deduplicated release decisions resting on a severity nobody has proven. Those findings drop out of the blocker count without trace, which is the top rung of the founder's ordering (silent omission), not the cosmetic rung. So P1–P4 alone fail the sufficiency standard.
- **The conclusion.** "Then R1 should land" assumes R1 is the only stricter option. It is not. P5 blocks all 104; R1 blocks 88 of them (100 R1 releases − 0 newly block … measured: R1 newly blocks 88, P5 newly blocks 104, neither releases anything). R1 still releases 16 entries purely by coincidence.
- **Measured comparison.** On the property "releases resting on a severity with no proof about it", the counts are: live code 104, R1 16, P5 0. Both tighten and neither loosens. P5 beats R1 on this measured property.

## falsification_2

**It fails, measured.** Removing the condition and leaving the falsifier check alone (DROPC) releases **1,090** deduplicated blockers (1,104 without deduplication) and blocks 0 new ones.

The condition is not "inert for 296 and wrong for the rest". The 296 are entries whose falsifier came back CONFIRMED, so they never block either way. The other 104 are exactly the entries the condition is releasing. Removing the condition would extend that release to every unproven sub-critical entry as well, which is the loosening the design comment forbids.

## composability

**I am not recommending a composed repair on the strength of a measurement.** P5 is the fix that changes decisions. P1 is the rename P5 needs so that the `R_k` check and the severity licence are separate predicates; that makes it a prerequisite, not a composition I claim is better. P3 and P4 are documentation. I have no measurement showing P1+P5 beats P5 alone on any named property, so I make no such claim.

## j_a

**It holds, with a condition.** Take two findings with the same consequence `c_d`. `compute_sev_f("SOFT", 0.9, None)` = 0.5·0.9·0.5 = 0.225, and `compute_sev_f("HARD", 0.5, None)` = 0.25. When the consequences tie, constraint class flips the ranking against confidence. So the second coordinate, which is supposed to be credence, carries a class distinction, and that is double counting whenever class is consequence information.

If class were fully determined by `c_d`, a tie in `c_d` would force equal class and `W` would cancel, so the double count only appears when class carries something `c_d` does not. In practice it does nothing today: 0 of 3,170 entries carry class, so `W` = 1.0 everywhere. It changes none of the verdicts above. It belongs in P4.

## falsifier / falsifier_result

Command: `python3 -I /tmp/b143cc2/falsifier.py <repo>`. It imports the real `bench.reference_runner_v3` and `bench.reference_runner._validate_rk_computation` and builds a real `FindingRegistry`.

```
severity_is_proven over severities: {0.0: True, 0.31: True, 0.69: True, 0.99: True}
_validate_rk_computation params: ['corroboration_text']
SITE A blockers: ['C0003']
FALSIFIED: an R_k-arithmetic proof releases a sub-critical, falsifier-less finding at SITE A whatever its severity; the same entry without the R_k proof blocks. The licence is about R_k, not about the severity it releases.
exit=0
```

## Delivery

**Nothing was written to the tree.** The Edit and Write tools were refused permission on `repo/`, and I did not get around that through the shell. One shell `touch` succeeded as a probe; I deleted that file immediately. Someone needs to apply this patch:

```python
def rk_arithmetic_reproduces(entry: dict) -> bool:
    """(current body and docstring of severity_is_proven, plus a B143 note: proves R_k only)."""
    return severity_proof_status(entry) in _RK_PROOF_ACCEPTED

severity_is_proven = rk_arithmetic_reproduces          # P1: alias kept, semantics unchanged

def severity_consequence_is_proven(entry: dict) -> bool:   # P5
    if not rk_arithmetic_reproduces(entry):
        return False
    p = entry.get("consequence_proof")
    return isinstance(p, dict) and str(p.get("status") or "").strip().upper() == "PASS"
```

In the same patch:
- Line 4470 changes to `... and severity_consequence_is_proven(e)`.
- Line 9810 changes to `... or not severity_consequence_is_proven(e)`.
- SITE C is left alone: it decides nothing today (0 entries reach it).
- The guard test should assert that the falsifier above prints nothing once the patch is in.
- `p.py` should be committed under `scripts/`.

Any existing test that asserts "an `R_k`-proven sub-critical stops blocking" encodes the confusion between the two quantities and will fail. **I have not run them**, so that is unverified.

## reasoning

Premises:
1. `_validate_rk_computation` takes one argument, `corroboration_text`, and reads no severity. The falsifier output above shows this.
2. The prompt asks for severity and `R_k` as separate items (line 20181 and the section after it).
3. The appendix, at line 420, says `R_k` is an independent dimension.
4. The design rule at :10985 says an unproven severity may never make the gate looser.

From 1–3, a PASS on the `R_k` check proves nothing about the severity. From 4, a sub-critical severity without a proof about it must not release. The measurement shows the live code breaks that rule for 104 deduplicated entries. R1 cuts that to 16, held by coincidence. P5 cuts it to 0.

**The founder's question: yes, the door confuses the two.** It tests residual risk (`R_k`, which lies between 0 and π_k) and releases on the strength of a consequence. The brief is mostly clear of it, with three exceptions:
- R1 itself is that confusion turned into a rule.
- The 2026-10-15 docstring of `effective_severity` counts "`severity_is_proven` holds for 295" as evidence that severities are proven.
- The 2026-10-06 restoration ruled on "99 of 109 prove", which counts `R_k` proofs, not severity proofs.

This does change the verdict: it is why P5 rather than R1.

## disagreement — WHERE I DISAGREE

1. **The brief's conclusion that "the simplest sufficient repair changes 0 decisions".** A repair that changes no decision while 104 releases rest on unproven severities is not sufficient. The brief named this as its strongest falsification and was right to.
2. **The section 2 denominator.** It repeats the duplicate-counting defect the appendix already corrected once: 652 should be 426, and 126 should be 88.
3. **Framing falsification 2 as "the falsifier is carrying the load".** The falsifier carries the 296 entries whose falsifier came back CONFIRMED. It carries none of the 104 the condition releases.
4. **`fable`'s 2026-11-14 position.** I agree a consequence-side terminal door is the right end state. I disagree that the live door can keep releasing until that door exists. Until a consequence proof can be produced, the honest default is to block.

## plain_english

The check that lets a "not very serious" finding stop blocking a release checks the wrong number. It confirms that the model's risk arithmetic adds up, but says nothing about whether the finding is actually minor. So yes: residual risk and severity have been mixed up, and the code does it as well. The proposed 0.05 tolerance (R1) would only reward findings where those two unrelated numbers happen to come out close, so it should be rejected. My recommendation is to keep the rename and documentation (P1–P4), and to stop that check releasing findings until there is a real proof that the finding is minor. In practice, about 104 findings across past runs would have kept blocking instead of being let through. Nothing gets looser. The cost is that runs will take longer to converge, which reverses part of the effect of your 2026-10-06 ruling; that is why I flag it as yours to confirm. Separately, the figures in the brief are inflated by duplicate log copies; the true counts are about two-thirds of those stated.

## What would refute me

- If the deduplicated run of `/tmp/b143cc2/p.py` shows R1 newly blocks as many entries as DROPL (P5's behaviour today), with 0 kept by coincidence, then R1 is not worse than P5.
- If some archived entry has a severity that the prompt or code derives from `R_k`, so that `grep` finds a formula linking the two, then R1's coincidence test is a real check.
- If the 10 skipped files are not duplicates of runs already counted, the deduplication correction is wrong.

## passes_run

3:
1. Reproduced section 2.
2. Measured all four gate forms with and without deduplication; this found the inflated denominator.
3. Checked the prompt (separate severity and `R_k` requests) and J-A, and re-checked every number quoted above against the pasted output. No new material findings came out of this pass.

TRIAGE | Release licence rests on R_k proof, not severity (104 dedup releases) | severity=CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=Fix tightens release gate and reverses part of the 2026-10-06 convergence effect; founder should confirm the cost
TRIAGE | R1 tolerance form licenses by numeric coincidence (16 dedup) | severity=CRITICAL | escalate=NONE | why=Coincidence of independently prompted numbers is not a proof; P5 dominates on measured releases-without-proof
TRIAGE | Section 2 denominators inflated by sandbox_harvest duplicates | severity=CRITICAL | escalate=NONE | why=652/519/126 should be 426/311/88; wrong numbers reach the founder, same defect as the appendix 7.10 row records
TRIAGE | Removing the proof condition would release 1090 blockers | severity=NON_CRITICAL | escalate=NONE | why=Answers falsification 2 against removal; P2 stands, nothing to change
TRIAGE | J-A W(class) in credence double-counts on consequence ties | severity=NON_CRITICAL | escalate=NONE | why=Holds conditionally but inert, 0 of 3170 entries carry class; document under P4
TRIAGE | Fix could not be written to the tree (permission refused) | severity=NON_CRITICAL | escalate=NONE | why=Patch supplied as text; must be applied and its guard test run by the operator

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 17 recorded tool call(s).

<!-- verbatim-begin: fable (panel b143_the_proof_door_is_misnamed_2026-12-12) -->

# B143 — `fable` seat: REJECT R1, ADOPT P1–P4 as delivered, and correct the brief's 126

## verdict

| item | verdict | reason |
|---|---|---|
| R1 (tolerance form) | **REJECT** | On the live reader it produces the same blocker set as removing the sub-critical release outright, in every archived registry. |
| P1 | **ADOPT**, as a delegate | `rk_arithmetic_reproduces` holds the body; `severity_is_proven` stays a real function calling it, so the new name is reached and every existing caller is unchanged. |
| P2 | **ADOPT** | Removing the conjunct while keeping the release frees 105 unverified entries and clears 10 runs to 0 blockers. |
| P3 | **ADOPT**, as a paired reader | `FindingRegistry.released_on_rk_proof` names each round the entries released on this door with no resolved falsifier, from the gate's own loop. |
| P4 | **ADOPT** | J-A, a §7.10 row for §7.7.1, and a pointer under the §7.7 heading are written; the heading itself is not renamed. |

## measurement

Section 2 reproduces exactly: 652 / 519 / 150 / 422 / 126, SITE B 422, SITE C 0.

**The 126 is not a count of decisions, though.** The producer rebuilds two clauses of SITE A over a flat entry list. The live `blocking_entry_ids` opens with `status == "UNCONFIRMED"`, and the 126 break down by status as:

```
{'CLOSED': 23, 'CORROBORATED': 10, 'UNCONFIRMED': 15, 'REFUTED': 61, 'OPEN': 7, 'CONFIRMED': 8, 'WITHHELD': 2} total 126
```

Only 15 can reach the conjunct, and 4 of those are `sandbox_harvest` copies (the 2026-11-04 defect again). Calling the live reader under each variant of the predicate, deduplicated by content hash:

```
$ python3 scripts/does_r1_move_the_live_blocker_set_2026-12-12.py
archived registries          : 67 distinct (10 byte-identical copies skipped)
entries                      : 3170
  status UNCONFIRMED         : 208
  severity_is_proven (LIVE)  : 426
tolerance                    : 0.05

variant   blockers  runs blocked
LIVE           170            23
R1             181            24
ALWAYS          65            13
NEVER          181            24

vs LIVE  gain block lose block  runs 0->pos  runs pos->0
R1               11          0            1            0
ALWAYS            0        105            0           10
NEVER            11          0            1            0

R1 blocker set == NEVER blocker set in every registry: True
```

- **R1 moves 11 distinct entries and 1 run**, not 126.
- **R1 and NEVER are the same set in every registry** with the spec flag off (the default). With `_SEVERITY_SPEC["on"]` they differ, and R1 gains 25 with copies.
- The 11 have severities 0.40–0.65 against `R_k` 0.26–0.48; none is within 0.05.

## falsification_1

*"A tighter wrong gate beats a looser wrong gate, so R1 should land."* **Not right.**

- **Premise:** R1 is LIVE ∧ |sev − R_k| ≤ 0.05.
- **Measured:** over the UNCONFIRMED population that conjunction is empty; R1 ≡ NEVER.
- **Conclusion:** R1 is not a tighter version of the door, it is the door's deletion. That is the 2026-09-06 removal the code comment at SITE A records the founder rejecting "3rd or 4th time".

Your concern that P1–P4 are cosmetic has force against P1 alone. P3 is what lifts it: the gap moves from silent omission to visible report, naming the affected entries each round. The true exposure is 11 archived entries, not 126.

## falsification_2

*"The conjunct does no honest work; remove it."* **Refuted.** With the conjunct removed and the release kept (ALWAYS), 105 entries with no resolved falsifier stop blocking and 10 of 23 blocked runs drop to 0 blockers. The 296-of-422 inertness is true of the flat list and irrelevant to the live set.

The conjunct's work is not a severity proof. It is an evidence-of-effort filter: the model produced a corroboration block whose arithmetic reproduces. That is a real, tool-checked property, and it should be named as that.

## composability

P1–P4 is not a composition of rival fixes. Each part discharges a different defect (name, gate direction, visibility, document), and none substitutes for another. **No composition with R1 is recommended:** R1 ∧ P3 leaves `released_on_rk_proof` empty on all 67 registries, so R1 makes P3 unreachable, which is an addition that does nothing.

## j_a

**The mechanism holds; the wording "double-counts" does not.**

- With `c_d`, `confidence` and `Ver` all tied, HARD outranks SOFT by b > b/2 for every b in (0,1].
- That was checked True by Wolfram Language (local `wolframscript`, `Resolve[ForAll[{b}, 0 < b <= 1, 1*b > (1/2)*b]]`); it is elementary.
- So the class weight decides inside the coordinate named `credence`.
- A lexicographic order sums nothing: on a first-coordinate tie `c_d` contributed no distinction, so `W` enters once. The defect is a consequence-side tie-break hidden under a belief name.

It changes no verdict above. §7.7 gates nothing and 0 archived entries carry a class. It is recorded in §7.7.1 with that exact qualification.

## falsifier / falsifier_result

```python
# FALSIFIER: prints FALSIFIED iff, on the live reader, R1's tolerance form is
# indistinguishable from removing the sub-critical release AND the brief's
# figure of 126 SITE A flips exceeds the live count.
import importlib.util, pathlib, sys
REPO = pathlib.Path.cwd(); sys.path.insert(0, str(REPO))
spec = importlib.util.spec_from_file_location(
    "p", REPO / "scripts" / "does_r1_move_the_live_blocker_set_2026-12-12.py")
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
r = p.measure(0.05)
live_flips = r["diff"]["R1"]["gained"]
print("R1 == NEVER in every registry:", r["r1_equals_never"])
print("live SITE A flips under R1   :", live_flips, "(brief: 126)")
print("ALWAYS releases              :", r["diff"]["ALWAYS"]["lost"],
      "entries;", r["diff"]["ALWAYS"]["runs_pos_to_0"], "runs cleared to 0")
if r["r1_equals_never"] and live_flips < 126:
    print("FALSIFIED")
```
```
R1 == NEVER in every registry: True
live SITE A flips under R1   : 11 (brief: 126)
ALWAYS releases              : 105 entries; 10 runs cleared to 0
FALSIFIED
```

**The fix moves 0 decisions.** Pre-edit module against post-edit module, `blocking_entry_ids` over all 77 registries: `differing blocker lists 0`.

**Guards:**
- `python3 -m pytest -q -p no:cacheprovider bench/tests/test_the_rk_proof_is_not_a_severity_proof_2026-12-12.py` plus four neighbours: `88 passed`.
- Every `test_*.py` that reads the appendix, `severity_is_proven` or `blocking_entry_ids` (32 files): `519 passed, 1 skipped`.
- The full suite was not run.
- The new guard was not run against the pre-edit file; that file lacks both new names, so it would stop on `AttributeError` rather than an assertion.

**Delivered in the tree:**
- `bench/reference_runner_v3.py` — `rk_arithmetic_reproduces`, the `severity_is_proven` delegate, the `_released_on_rk_proof` out-parameter at SITE A, `released_on_rk_proof`, and the `RK-PROOF RELEASE ADVISORY` log line in the round loop.
- `docs/MATHEMATICAL_APPENDIX.md` — the note under §7.7, J-A and the gate paragraph in §7.7.1, and the §7.10 row.
- `bench/tests/test_the_rk_proof_is_not_a_severity_proof_2026-12-12.py` — 4 tests.
- `scripts/does_r1_move_the_live_blocker_set_2026-12-12.py` — the producer.

## reasoning

1. `_validate_rk_computation` reads 0 severity fields. The guard sweeps severity over 0..1 at each proof status and the predicate never moves. So the door conflates residual risk with severity, **in name only**: no code compares the two numbers.
2. R1 would make the conflation operative by demanding the two coincide. Measured, they never do on the population the gate reads.
3. So the choice is between a gate whose proof is honestly named and reported, and deleting the release. The second is a ruled-out state.
4. The terminal repair is still the one both seats named on 2026-11-14: the site takes a domain and an ordering. That is not built here and the §7.10 row says so.

**The founder's conflation question.** Yes, the door's name conflated them. The brief still does in one place: section 2 treats "loses the licence under R1" as a meaningful intermediate population. That presupposes the tolerance comparison is well-posed; it compares a residual-risk probability with a consequence figure. It changes no verdict.

## WHERE I DISAGREE

1. **With the brief's measurement.** 126 of 519 is an upper bound from a reconstructed predicate, and the live count is 11. This is the same "re-derived a population a helper defines" defect the brief credits itself with avoiding at SITE C. The producer should be corrected before the 126 is quoted again.
2. **With "the licence is already inert for most entries".** That is true of the flat list. On the live set the conjunct is the only thing holding 105 entries, which is the opposite conclusion for P2's rationale.
3. **With P1 as worded** ("alias"). A bare alias `severity_is_proven = rk_arithmetic_reproduces` would stop a monkeypatch of one name reaching call sites bound to the other. I made it a delegating function.
4. **With J-A's "double-counts"**, as above.
5. **With the brief's "COST: 0 … nothing is switched off" as a sufficiency claim.** It is true and not sufficient alone. Without P3 the repair is a rename.

## plain_english

The check called "severity is proven" never looked at severity. It checks that the model did a different sum correctly: its residual-risk figure. The proposed fix R1 said to require the two numbers to match. I ran that against the real gate over every archived run: the numbers never match where it matters, so R1 is the same as deleting the release rule you have reinstated several times. Reject it.

Dropping the check instead would wave through 105 unverified findings and let 10 runs converge that currently do not, so keep it. What I changed: the check now carries an honest name (the old one still works), every round's log names the findings let through on this basis, and the appendix says plainly that the real severity gate is not built yet. No past decision changes. Separately, the "126 release decisions" you were told about is really 11.

## passes_run

3.
- Pass 1 reproduced the brief.
- Pass 2 called the live reader and found 15 against 126, and R1 ≡ NEVER.
- Pass 3 added content-hash deduplication (15 → 11) and the spec-on check (the identity holds only with the flag off).

A fourth pass would examine SITE B attempt counts, which the archive cannot supply, so I stopped.

## What would refute me

- **R1 rejection:** `python3 scripts/does_r1_move_the_live_blocker_set_2026-12-12.py` printing `R1 blocker set == NEVER blocker set in every registry: False` with the flag off. That is, any archived UNCONFIRMED entry that R1 still releases.
- **P2:** the same command showing `ALWAYS` with `lose block` 0.
- **The "0 decisions moved" claim:** any registry where pre-edit and post-edit `blocking_entry_ids` differ.

TRIAGE | R1 tolerance form equals removing the sub-critical release on the live reader | severity=CRITICAL | escalate=NONE | why=Adopting R1 would re-land a removal the founder has rejected repeatedly; measured identical blocker sets in all 67 registries
TRIAGE | Brief's 126 SITE A flips is an upper bound; live count is 11 | severity=CRITICAL | escalate=NONE | why=A wrong number reached the founder; producer omits the status==UNCONFIRMED door and counts harvest copies
TRIAGE | Removing the proof conjunct releases 105 unverified entries and clears 10 runs | severity=NON_CRITICAL | escalate=NONE | why=Refutes falsification 2; P2 stands and no code change is needed for it
TRIAGE | severity_is_proven tests R_k arithmetic and reads no severity field | severity=NON_CRITICAL | escalate=NONE | why=Naming and visibility defect, repaired in tree by delegate, paired reader and advisory with 0 decisions moved
TRIAGE | J-A: class weight W acts as a tie-break inside the credence coordinate | severity=NON_CRITICAL | escalate=NONE | why=Mechanism holds but section 7.7 gates nothing and no archived entry carries a class; recorded in appendix
TRIAGE | Section 7.7.1 ordered pair has no call site taking a domain or ordering | severity=NON_CRITICAL | escalate=NONE | why=Known terminal repair still unbuilt; now stated in the 7.10 status table instead of latent

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/b143_the_proof_door_is_misnamed_2026-12-12/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
