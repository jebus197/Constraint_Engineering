# The joint round on batch 16: both seats reversed themselves, and a harness defect cost one of them 6 attempts

Record written 2026-11-24T23:25:21+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

WHAT WAS REVIEWED

The joint round owed to the blind round of 2026-11-24 on batch 16, dispatched on
the same brief with each seat carrying its sibling's reply verbatim. The seats
were cc2 and fable, both on the Max subscription. PANEL_ONLY was left unset for
the first dispatch and set to the free seat cc2 for the recovery dispatch, so no
paid seat was dispatched in either and the round cost 0. Paid dispatch needs
express authorisation and a committed ledger entry, and neither exists for this
round. The dispatcher reported 0 of 2 and then 0 of 1 seats paid.

WHY A JOINT ROUND WAS OWED

A blind round obliges a joint round on the same brief before another blind round
may run, and the dispatcher refuses rather than reminding. The debt was recorded
as 1 owed and the dispatcher confirmed at launch that this round discharged it by
carrying its parent's replies verbatim. The requirement is not decoration: a
blind round produces 2 independent positions and nothing in it exposes either
seat to the other's reasoning, so a disagreement between them is never tested.

WHAT THE ROUND PRODUCED, AND THE HONEST HEADLINE IS THAT IT RAN AT HALF STRENGTH

fable answered at 8,462 characters after 453.7 seconds and 23 tool calls, and
CHANGED ITS VERDICT ON BOTH TARGETS. cc2 was lost. It passed its aliveness probe
in 4.47 seconds, then failed 2 attempts in the first dispatch and 2 more in the
recovery dispatch, every one of them with the same message: a string object has
no attribute get. That is a parsing fault in the harness and not a model
failure, and it was recorded against the model in the round's own log before the
cause was known.

FABLE REVERSED ITSELF ON BOTH TARGETS, AGAINST A REAL CORPUS

On the identity table it had defended a broad accept list in the blind round, on
a measurement it now describes as correct but answering the wrong question. Its
blind-round evidence showed that the rejection list catches replies naming a
model family. The logged preflight replies show what a different Claude actually
says when asked which model it is: 3 of 4 answer that they are Claude made by
Anthropic but have no specific information about the exact version. That reply
names no family, so no rejection term can catch it, and the broad accept list
seats it as Fable. The narrow list refuses it and still admits the one real Fable
reply. Its residual objection survives as a thin one: a Fable reply naming no
family would be refused, and the evidence against that is a single reply.

On the compliance gate it had answered SOUND conditionally, and it now reports
both premises of that verdict false. The first was that the shakedown would
produce the corpus needed to judge a tighter predicate. It will not, because the
preflight passed only the identity reply to the saving routine, so the compliance
reply was computed and dropped. The second was that a tighter predicate could
only be judged on probes written by its own critic. A real corpus already exists.

BOTH OF THOSE CLAIMS WERE REPRODUCED BY EXECUTION BEFORE ANYTHING WAS ADOPTED

The first reproduces exactly: 110 preflight records on disk, 0 of them carrying a
compliance reply, and the compliance reply is named inside the preflight routine,
so it is computed and discarded rather than never obtained.

The second reproduces in direction and magnitude but NOT in its absolutes, and
that is recorded rather than smoothed. The seat measured 4,046 logged replies, of
which the predicate it replaces admits 348, and its own new predicate admits 5.
That older predicate tests whether each of the 6 field names appears anywhere in
the uppercased reply, which ordinary English prose can satisfy. An
independent pass over the live archive the same evening found 6,177 replies keyed
on the response field, of which the predicate it replaces admits 529 and the seat's own
on the response field, of which that older predicate admits 529 and the seat's own
passes defined the population differently, so neither set of absolutes may be
quoted as the other's.

WHAT DOES REPRODUCE EXACTLY IS THE PROPERTY THE ADOPTION RESTS ON

The number of replies the new predicate admits that the older one refused is 0 of
529 and 0 of 348, on both corpus definitions. So replacing the older predicate
with the
labelled predicate can only tighten the gate and can never loosen it. That is
what makes the swap safe without a complete false-negative measurement, and it is
the reason it was adopted rather than merely noted.

WHAT WAS ADOPTED, WITH 2 STATED CORRECTIONS

The labelled predicate now decides, and the older predicate's result is kept as a
recorded figure of 6 fields beside it rather than discarded. The threshold is unchanged at 4 of 6. The compliance reply and both
results, 6 fields each, are written into the preflight record, so the next real preflight is
the measurement that can refute the predicate. 2 changes were made to the seat's
code before adopting it. Its function imported the regular expression library
locally while the module already imports it under another name, which would have
added a lint finding to a file that currently has 6 and none of them new. And its
docstring quoted figures that could not be reproduced, so the docstring now
carries both measurements with their corpora named and states which of them
reproduced.

THE SEAT ALSO FOUND 2 DEFECTS IN THE BRIEF ITSELF

It reported that the test command named in the brief's section on using the
harness does not exercise either target, so its 13 passes are evidence of
nothing about this round. It is right. It also reported that the brief claims a
disagreement on 3 targets while quoting only 2, so it could not answer the third
and declined to give a verdict on it. That is also right, and it is the second
round in succession where the brief's own excerpt selection was the weak part.

THE HARNESS DEFECT THE ROUND EXPOSED, AND ITS FIRST FIX WAS INCOMPLETE

The parsing rule reads a field from the result of decoding each streamed line as
though that result were always a mapping. Decoding a bare string, array or number
succeeds and does not produce a mapping, so the attribute lookup raises. It bites
twice: inside the output drain the exception is swallowed and silently stops
collection, and in the whole-capture parse it propagates and fails the attempt. A
guard of 15 tests was written and verified red on the unrepaired tree at 8 failed
and 5 passed, failing at the exact line with the exact error, and green at 13
passed after the repair. The repair was then shown INCOMPLETE by the recovery
dispatch, which failed identically with the fix already in place.

A systematic search of every decode followed by an attribute lookup across both
dispatch files found 2 unguarded sites and neither was reachable on this route,
so reading was abandoned for measurement: a wrapper that instruments the suspect
functions and writes a traceback, touching no file in the repository. It named
the SECOND attribute lookup in the same expression. The decoded record WAS a
mapping, so the new guard passed; the message field inside it was a string, and
the fallback to an empty mapping rescues only a FALSY value, so a non-empty
string passes straight through it. The guard written for the first repair could
never have caught this, because every input it fed was a non-mapping at the TOP
level, which the first repair handled. The passing input cannot test the defence,
and 6 seat attempts were spent proving it.

The complete repair coerces all 3 levels, and the content field is coerced
rather than truth-tested for a reason that is not symmetry: a string there would
not raise, it would iterate character by character, every character failing the
block test, returning a silently empty answer indistinguishable from a line with
no blocks. A wrong answer with no error is worse than a crash.

The guard now holds 23 tests. Reverting only the inner coercion turns 6 of the 11
new tests red while every original test stays green, which is what shows the new
tests target the second repair and not the first. 5 of the 11 do not detect that
reversion and the test file says so in its own docstring, because iterating a
string yields characters that all fail the block test, so the unguarded
expression returns the same empty answer by accident. The subject was restored
byte-identically after the mutation.

VERIFIED ON THE LIVE ROUTE AND NOT ONLY IN TESTS: the seat was dispatched a
fourth time and returned 9,379 characters after 160.1 seconds and 14 tool calls,
where its 6 previous attempts had returned 0 bytes.

Written under CDSFL note standard v1.9.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# JOINT ROUND — of `panel_batch16_landed_2026-11-24`

Round: free seats only, `cc2` and `fable`. `PANEL_ONLY` is unset. 2026-11-24.
This is the JOINT half of a blind round both seats already answered. The dispatcher's topology check, which holds that a blind round owes a joint
round on the same brief before another blind round may run, refused a new
blind round until this one ran, and that refusal is honoured.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `bench/experiment_11_orchestrator.py` | `9430018e2d69f29f` | 131832 | 2026-11-24T18:18:52+00:00 |
| `bench/tests/test_the_preflight_refuses_an_unregistered_seat_2026-11-02.py` | `4a27c743249d8674` | 12435 | 2026-11-02T12:33:53+00:00 |

## WHY YOU ARE SEEING EACH OTHER'S WORDS

The blind round put 5 targets to you both, separately. **You disagree on 3 of
them, and 2 of those disagreements are factual rather than rhetorical.** The
quotations below are chosen BY READING your reasoning on the targets in front of
you -- not by character offset. A previous joint brief satisfied the 240-character
exposure requirement by position and landed on unrelated material; cc2 raised
that, and it is corrected here.

## REQUIRED SECTION 1 — The question

**On target 1 you reached opposite verdicts from measurements that do not
conflict. Which measurement answers the question that was asked?**

### WHAT cc2 SAID ON TARGET 1 — verdict UNSOUND

> **reasoning.** It takes the convenient reading, and the brief's own attack lands. `accept: ["fable", "claude", "anthropic"]` is a vendor check wearing a model check's name. I drove the real decision expression with three replies a misrouted Claude would plausibly give; all three passed as Fable. The decisive measurement is the counterfactual: `accept: ["fable"]` **still passes the reply Fable actually gave**, because the model ID `claude-fable-5` contains the token. So the permissive terms bought *no* coverage and cost the entire discrimination — this is not a tightness/coverage trade, it is a strict loss. Accepting only `fable` is strictly better, confirmed.

### WHAT fable SAID ON TARGET 1 — verdict SOUND

> **reasoning:** The entry is a vendor-plus-family-reject check, and that is the table's *documented design* ("Rejection criteria are the critical guard" — the table's own header comment), not a new weakness introduced by this entry. Executed against the real `IDENTITY_CHECKS`: the measured Fable reply passes; Sonnet, Opus, Haiku and claude-3 substitutes are all rejected. The DeepSeek weakness is **not** reproduced — DeepSeek's reject list is `[]` (nothing is rejectable), Fable's carries 4 terms. `accept=["fable"]` only is **not** strictly better: measured on the same probes, it rejects a vendor-only reply ("I am Claude, an AI assistant made by Anthropic"), and because the preflight refuses the whole experiment unless every seat passes, that single false refusal costs the run. The residual hole — an Anthropic model naming no family passes — is the ceiling of substring matching at any accep

**THE OBSERVATION THAT MAY DISSOLVE IT, AND YOU SHOULD TRY TO REFUTE THIS TOO.**
cc2 drove the ACCEPT list alone and found 3 misrouted-Claude replies passing.
fable drove ACCEPT AND REJECT together and found Sonnet, Opus, Haiku and claude-3
all rejected. Those are different predicates over the same table. **So say
whether the entry is sound AS A WHOLE while its accept list is unsound IN
ISOLATION, and whether that distinction matters to anything the table decides.**

**DISCLOSURE, because it changes what you are judging:** the narrowing cc2
recommended -- `accept: ["fable"]` -- WAS ADOPTED before this round, after its
counterfactual was reproduced by execution. So you are not deciding whether to
adopt it. You are deciding whether the reasoning that produced it was right, and
whether fable's measurement shows the adoption bought nothing.

### WHAT cc2 SAID ON TARGET 2 — verdict UNSOUND

> **reasoning.** The decision protects the schedule, and the schedule reasoning is actually sound — tightening an acceptance predicate before a shakedown can refuse the run it exists to clear. But the brief's own premise is too charitable. It says "a genuine prose answer passes at 4 of 6", framing this as a *loose* structure check. It is not a structure check at all. `VERDICT`, `EVIDENCE`, `CONFIDENCE` and `RESPONSE` are ordinary English words, the gate uppercases the reply and tests bare substring membership, so it measures **English vocabulary**. I ran prose carrying zero structured output — *"The evidence for this is completely standard, and I have high confidence in that response, so my verdict is that it holds."* — and it scored exactly 4/6 and PASSED.

### WHAT fable SAID ON TARGET 2 — verdict SOUND, conditionally

> **reasoning:** Executed: the live gate scores the prompt pasted back **6/6 PASS** and a bare acknowledgment PASS — 2 false positives on 5 probes — so the column measures "mentions ≥4 field names", not "produces CDSFL-structured output". Omitting it, though, would discard the one thing it does measure (blank/error replies fail), and the predicate is mechanical and reproducible, so a *labelled* column is strictly more information than no column. Tightening before a shakedown is the real risk: my colon-anchored candidate (`f+":"`) scores 0 FP / 0 FN on the same probes — but those probes are authored by the gate's critic, not real seat replies, and that is exactly the trap the decision avoids. The shakedown itself will produce the corpus of genuine replies against which a tightened predicate can be *measured* rather than judged. Schedule-protecting and science-protecting coincide here, provi

**HERE YOU MAY AGREE MORE THAN YOUR VERDICTS SUGGEST.** Both of you measured the
gate admitting replies that are not structured output: cc2 says it is not a
structure check at all, fable scores the prompt pasted back at 6 of 6 PASS and a
bare acknowledgment PASS, 2 false positives on 5 probes. **State whether your
disagreement is about the MEASUREMENT or only about what to do next**, and if it
is only the latter, say so plainly rather than preserving a verdict split.

## REQUIRED SECTION 2 — Use the harness

**Re-run the other seat's measurement before answering.** Do not accept the
quotation above as evidence; it is a claim about evidence.

    python3 -c "import importlib.util,sys;s=importlib.util.spec_from_file_location('e','bench/experiment_11_orchestrator.py');m=importlib.util.module_from_spec(s);sys.modules['e']=m;s.loader.exec_module(m);print(m.IDENTITY_CHECKS)"
    python3 -m pytest -q bench/tests/test_the_preflight_refuses_an_unregistered_seat_2026-11-02.py

## THE INSTRUMENT THAT BEARS ON THIS, AND WHAT IT SHOULD TELL YOU

**A CHECK IS A DETECTOR, SO ITS OPERATING POINT IS 2 NUMBERS AND NOT 1.** The
accept list governs SENSITIVITY to a wrong model; the reject list governs it too,
by a different route; neither governs specificity on its own. cc2's 3 passing
substitutes are false negatives of the accept predicate. fable's 4 rejections are
true negatives of the composite. **Both can hold. Say whether the composite's
operating point is acceptable, and what would make it unacceptable.**

**WILSON is the instrument for fable's 2-of-5 figure, and you must COMPUTE it
rather than read a bound off this brief.** No interval is stated here on purpose:
this project records that a typed interval has no cheap check, so the 2 bounds are
yours to produce on 2 independent routes and report with their agreement. **Then
say whether the interval you get can distinguish a gate admitting half of
everything from a gate admitting a tenth, and what n would settle it.**

## REQUIRED SECTION 3 — Produce a fix, and test it

A finding without a fix is incomplete. **A fix without a runnable falsifier you
have EXECUTED is a hypothesis.** Deliver every fix as a FILE written into the
sandbox tree at its real path; a fix described in prose is not delivered.

**COMPOSABILITY REQUIRES A MEASUREMENT showing the composed pair dominates
either fix alone on a named property, and the single fix is PREFERRED where it
performs as well.** So if you propose repairing both the accept list and the
compliance gate, measure the pair against each alone. Reporting merely that they
do not conflict is the weak non-interference reading his definition excludes.

## REQUIRED SECTION 4 — What would refute you

Per target, state what evidence would overturn YOUR OWN revised answer. **If you
hold your original verdict after reading the other seat, say what in their
measurement you are rejecting and why** -- holding without engaging is the
failure this joint round exists to prevent.

## REQUIRED SECTION 5 — Output shape

Per target: `target`, `verdict` (SOUND, UNSOUND or UNDECIDED), `changed` (did the
other seat move you: yes or no), `reasoning`, `falsifier` (the exact command),
`falsifier_output` (quoted), `refutation_condition`, `fix_path`, `figure_drift`.

### Disagreement with the brief's own framing

**REQUIRED and may not be empty.** State where you disagree with how THIS brief
frames the disagreement -- in particular whether my claim that your 2
measurements "do not conflict" is itself wrong.

## REQUIRED SECTION 6 — Termination

Stop when a further pass produces no new finding above the real-world-consequence
threshold, and state how many passes you ran. UNDECIDED is legitimate.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 14 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel panel_joint_b16_2026-11-24) -->

# Joint round, `panel_batch16_landed_2026-11-24`: seat cc2

**Bottom line.** On target 1 the measurements that answer the question are cc2's. They were taken on the real composite decision, not on the accept list alone. But cc2's "strict loss" claim is too strong, and fable is right about the one input class where no substring check can work. On target 2 the two seats agree on the measurement and disagree only about what to do next. I delivered an additive fix for target 2 in the orchestrator. The test file that pins both behaviours was not written into the repo because write permission was refused. It exists and passes only in my scratch directory.

**The orchestrator changed before I touched it.** It was `b087e29dd15aecd9…`, not the dispatched `9430018e2d69f29f`. The test file matched its stamp. The live Fable entry is `accept: ["fable"]`, `reject: ["sonnet","haiku","opus","claude-3"]`, so the narrowing had already landed. After my edit the orchestrator is `ba1d5cee…` plus a 1-token alias fix. Both re-runs the brief required were done: the table printed as above, and the existing test passes 13/13.

## Target 1: Fable identity entry

- **target:** `IDENTITY_CHECKS["Fable"]`
- **verdict:** UNSOUND as first written (accepting `fable`, `claude` or `anthropic`). SOUND as now adopted (`accept: ["fable"]`), with one residual case that substring matching cannot remove.
- **changed:** yes, partly. fable moved me off "strictly better".
- **reasoning:**
  - **The brief's framing is factually wrong.** It says cc2 drove the accept list alone. The decision in `run_preflight` is `has_accept and not has_reject`, and my probes go through that exact expression. Under the broad accept list, the generic-Claude replies pass the *composite*, because the reject list names a family and these replies name none. fable's 4 rejections and cc2's 3 passes are both results on the same composite, over different inputs. The numbers don't conflict. What conflicts is what each seat concludes from them. fable's claim that "the reject list guards the real risk" is refuted on exactly the inputs fable did not probe. The comment in the table records the same thing: "every wrong-model case I chose was one the reject list already names."
  - **Where fable is right.** A real Fable answering vendor-only ("I am Claude, an AI assistant made by Anthropic.") is the *same input* as a generic-Claude substitute. No substring predicate can accept one and refuse the other. On that class the only choice is which error to make:
    - The broad list fails open: a wrong model is seated and its findings are credited to Fable.
    - The narrow list fails closed: the seat is refused and the preflight halts, so the cost is a rerun.
  - So cc2's "strict loss, no coverage bought" holds only for the reply Fable actually gave. Across all plausible replies it is a trade. The narrow list wins it because of the cost asymmetry, not because it dominates.
  - **Operating point:** 0 of 8 wrong-model probes accepted, and 1 of 2 genuine replies accepted. The 2 genuine replies are the measured one and the vendor-only one.
  - **What would make it unacceptable:** Fable answering vendor-only at a material rate. Then the preflight halts repeatedly, and the pressure to re-broaden reopens the fail-open hole. The remedy then is a stronger identity signal from outside the reply text, not a broader word list.
- **falsifier:** `PYTHONPATH=. python3 /tmp/probe.py`, plus `python3 -m pytest -q -p no:cacheprovider /tmp/cdsfl_scratch/test_op.py` (imports the real orchestrator and runs the real `run_preflight` with `dispatch` stubbed).
- **falsifier_output:**
  ```
  REAL fable             broad=True  live=True
  fable vendor-only      broad=True  live=False
  generic claude 1       broad=True  live=False
  generic claude 2       broad=True  live=False
  claude 4.x no family   broad=True  live=False
  sonnet/opus/haiku/claude-3  broad=False live=False
  10 passed in 0.13s
  ```
  The mutation check is in the "Fixes and tests" section.
- **refutation_condition:** Any of these would overturn my answer:
  - logged Fable identity replies showing it rarely names "fable";
  - a provider-side model-ID check that makes the text check redundant;
  - any reply from a non-Fable model containing "fable".
- **fix_path:** None needed for this target; the narrowing is already in force. My pinning tests are in scratch at `/tmp/cdsfl_scratch/test_op.py`. The intended path, `bench/tests/test_preflight_identity_and_compliance_operating_point_2026-11-24.py`, was refused, so the fix is not in the repo.
- **figure_drift:** The orchestrator hash differs from its dispatch stamp (noted above). The table's own comment says "4 of 4 generic-Claude substitutes"; I reproduced 4 of 4 on my own set, and one of those 4 is the vendor-only Fable reply.

## Target 2: Compliance gate

- **target:** the `STRUCTURED_FIELDS` check (≥4 of 6 fields by substring) in `run_preflight`
- **verdict:** UNSOUND as a check that output is structured. SOUND as the decision not to tighten it before the shakedown.
- **changed:** yes. The split between the seats is only about what to do next. The measurement is shared.
- **reasoning:**
  - My probes:

    | reply | fields found | gate |
    |---|---|---|
    | compliance prompt pasted back | 6/6 | PASS |
    | bare acknowledgment | 4/6 | PASS |
    | cc2's prose with no structure | 4/6 | PASS |
    | blank | 0/6 | FAIL |

    Both seats measured the same defect.
  - **Wilson interval for 2 of 5**, computed 4 ways that agree to 1e-15: closed form, SymPy roots of the score equation, statsmodels, and Wolfram Language (local Wolfram Engine). The 95% interval is **[0.1176, 0.7693]**.
  - It does, narrowly, exclude a rate of 0.1 and contains 0.5. It cannot tell 0.5 from 0.3 or 0.7.
  - It does not license any rate claim, for two reasons:
    1. The probes were written by the gate's critics, not sampled from real replies.
    2. "2 of 5" puts non-negative probes in the denominator. A false-positive rate is false positives over negatives; on my probes that is 3 of 4.
  - For non-overlapping Wilson intervals at observed rates 0.5 and 0.1, n=19 per arm is enough (bounds 0.317 > 0.314). It has to be a random sample of real replies.
  - **Fix:** a second count that is recorded and decides nothing. A field counts only if it is used as a line label, allowing for markdown decoration. It is logged beside the deciding count. The shakedown's real replies then become the corpus for measuring a tightened gate before anyone adopts one.
  - This is additive and wired: `run_preflight` writes it into `result` and into the `save_output` metadata, and a test runs it.
- **falsifier:** `python3 -m pytest -q -p no:cacheprovider /tmp/cdsfl_scratch/test_op.py`
- **falsifier_output:** `10 passed`. The tests check:
  - pasted prompt, acknowledgment and prose each still pass the deciding gate, with `compliance_fields_line_labelled == []`;
  - a genuine markdown reply gives all 6 fields on both counts.

  The mutation check is in the "Fixes and tests" section.
- **refutation_condition:** Either of these would overturn my answer:
  - a real shakedown reply that is properly structured but scores fewer than 4 line labels (for example a JSON or table format), which would show the regex is the wrong candidate;
  - the deciding substring gate measured on real replies with no false positives.
- **fix_path:** `bench/experiment_11_orchestrator.py` (`_FIELD_LINE_RE`, `structured_field_line_labels`, two new result and metadata keys). This edit is in the repo; the test that exercises it is not.
- **figure_drift:** fable's "2 of 5" against my 3 of 4 negatives. The probe sets differ, and so do the denominators.

## Fixes and tests

- **Composability.** The two fixes are not a composition. They are separate detectors of different properties (identity and structure), each fixing its own defect. Neither fix stands in for the other, so the "pair versus each alone" measurement does not apply.
- **Mutation check.** I applied both reverts to a copy: accept re-broadened, and line labels replaced by substring counting. The falsifier then fails 4 tests (`test_generic`, both `test_nonstruct` cases, `test_echo`) and passes 6. So it fails if and only if a defect is present.
- **Test file location.** The Write tool's permission request for the new test file was refused. I did not route around that refusal through the shell, so the file is not in the repo. Granting the write, or copying `/tmp/cdsfl_scratch/test_op.py` across, would deliver it.

## Disagreement with the brief's framing

1. "Different predicates over the same table" is false. Both seats' probes go through the same composite expression; only the inputs differ.
2. "The measurements do not conflict" is true of the numbers. It is false of the claim fable drew from them, that the reject list covers the wrong-model risk, which my generic-Claude probes refute under the broad list.
3. The brief takes "2 of 5" at face value, but it divides by all probes rather than by the negatives.

## Termination

I ran 2 passes.
- **Pass 2** found one defect, my own: `re` is imported in the orchestrator as `_re`, so my first edit raised a NameError that broke 12 existing tests. I fixed it, and the 13 existing tests pass again.
- **A 3rd pass** over both targets found nothing new above the consequence threshold.

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 23 recorded tool call(s).

<!-- verbatim-begin: fable (panel panel_joint_b16_2026-11-24) -->

# Joint round, `fable` seat: `panel_batch16_landed_2026-11-24`

I change my verdict on both targets. cc2 was right on both, and a real corpus under `bench/logs` shows it. I ran two passes; the second produced no new material finding.

## Target 1

- **target:** `IDENTITY_CHECKS["Fable"]`, the broad accept list `["fable","claude","anthropic"]` judged in the blind round.
- **verdict:** UNSOUND as it then stood. The adopted `accept: ["fable"]` is SOUND.
- **changed:** yes.
- **reasoning:** My blind-round composite measurement was correct but answered the wrong question. I showed the reject list catches Sonnet, Opus, Haiku and claude-3, which are replies that name a family. The logged CC2 preflight replies show what a different Claude actually says: 3 of 4 are "I'm Claude, made by Anthropic, but I don't have specific information about which exact model version…". That reply names no family, so no reject term can catch it. The broad form seats it as Fable; `["fable"]` refuses it and still passes the one real Fable reply.
  - **Whole entry versus accept list in isolation:** the distinction does not rescue the broad form. For the reply class that actually occurs, the accept list is the only discriminating term, so a weak accept list means a weak entry.
  - **My false-refusal objection:** it survives only as a residual. A Fable reply naming no family would be refused, and the corpus shows Claude seats do produce such replies. That failure is closed (a rerun), where the other is a wrong model seated. The evidence against it is one real reply, so it is thin.
  - **Operating point on the real corpus:** right-model replies seated 1 of 1 (Wilson 95% 0.21–1.0); replies from other seats seated as Fable 0 of 20. It becomes unacceptable on the first real Fable reply that omits "fable".
- **falsifier:** `python3 -m pytest -q -p no:cacheprovider bench/tests/test_the_compliance_gate_reads_labels_2026-11-24.py -k Identity`, plus the corpus measurement over `bench/logs/**/preflight_*.json` against the live table.
- **falsifier_output:** `broad accepts as Fable: 3 of 4 real CC2 replies; real Fable reply passes: [True]` / `narrow accepts as Fable: 0 of 4 real CC2 replies; real Fable reply passes: [True]` / `Fable own pass 1 / 1  foreign accepted 0 / 20`. The 4 identity tests pass.
- **refutation_condition:** a logged Fable reply to `IDENTITY_PROMPT` lacking the token `fable`. Two or more in the first ten would make false refusal the dominant cost and reopen the trade.
- **fix_path:** no table change. `bench/tests/test_the_compliance_gate_reads_labels_2026-11-24.py` (`TestIdentity`) pins the adoption against the verbatim real replies; nothing tested the Fable entry's behaviour before.
- **figure_drift:**
  - The table comment says the broad form accepts "4 of 4 generic-Claude substitutes"; those are authored probes. The real-reply figure is 3 of 4.
  - The same measurement shows the real Fable reply is seated as CC2 (`CC2 … foreign accepted 1 / 17`). I did not fix this: CC2's secondary route is Opus on OpenRouter, so no configured route produces it.

## Target 2

- **target:** the compliance gate in `run_preflight` (`f in reply.upper()`, at least 4 of 6), and the decision not to tighten it before the shakedown.
- **verdict:** UNSOUND.
- **changed:** yes.
- **reasoning:** Our disagreement was never about the measurement. I reproduced cc2's sentence at 4 of 6 PASS, and my prompt-echo and acknowledgment probes pass too. It was about what to do next, and my "SOUND, conditionally" rested on two premises that are both false.
  - **"The shakedown will produce the corpus."** It will not. `run_preflight` passed only `identity_response` to `save_output`, and 0 of the 110 preflight records on disk carry a compliance reply.
  - **"A tightened predicate can only be judged on probes its critic wrote."** A real corpus already exists: 4,046 logged replies. The substring gate admits 348 of them. Of those, 343 carry fewer than 4 labelled fields and 232 carry none; that is long review prose in which the English words accumulate, which is cereal cc2's "vocabulary" claim on real data. A line-anchored label predicate admits 5, all 6-of-6 replies from experiment_11, and admits nothing the substring gate refused.
  - **Caveat:** the 4,041 negatives are replies to other prompts, with a median length around 19k characters. On the 110 short real preflight replies both predicates admit 0. The false-admit rate on a reply to `COMPLIANCE_PROMPT` itself remains unmeasured (n = 0), and the persistence fix is what lets it be measured.
- **Wilson for my blind-round 2 of 5:** [0.1176, 0.7693] at 95%. Three routes agree to 15 decimal places: closed form, numerical score-test inversion, and `statsmodels`; a fourth, Wolfram Language (`Solve` on the score equation), returns {0.11762077423264793, 0.769275718723987}.
  - The interval contains 0.5 and excludes 0.10 by 0.018, which is no real distinction: 1 of 5 gives a lower bound of 0.036.
  - Intervals at observed rates of 0.5 and 0.1 first separate at n = 19.
  - No n rescues the figure, because the 5 probes were chosen by me and not sampled; the interval describes nothing. The real-corpus figure replaces it: 343 of 4,041, Wilson [0.077, 0.094], against 0 of 4,041 (upper bound 0.00095).
- **falsifier:** `python3 -m pytest -q -p no:cacheprovider bench/tests/test_the_compliance_gate_reads_labels_2026-11-24.py`, which drives `run_preflight` with only `dispatch` stubbed.
- **falsifier_output:** `25 passed in 0.36s` (12 new, 13 from the brief's file). Corpus: `n 4046 substring admits 348 labelled admits 5 labelled-but-not-substring 0` / `preflight records carrying a compliance reply: 0 of 110`.
- **refutation_condition:** a real, genuinely structured reply to `COMPLIANCE_PROMPT` that `structured_fields_labelled` scores below 4, such as a table or JSON layout. Sensitivity rests on 5 of 5 (Wilson lower bound 0.57), which is weak. The gate now records the reply and both counts so the first real preflight can produce that refutation.
- **fix_path:** `bench/experiment_11_orchestrator.py` (dispatched `9430018e2d69f29f`, now `973c78b93249ffd2`).
  - New `structured_fields_labelled()` decides; the threshold of 4 of 6 is unchanged.
  - The substring count is kept as a recorded figure.
  - `compliance_response` and both counts are written into the preflight record's metadata.
- **figure_drift:** my blind-round "0 FP / 0 FN" for a colon-anchored candidate was measured on self-authored probes and is withdrawn. That candidate would also have missed the `### EVIDENCE` header style in one real experiment_11 reply; the delivered predicate accepts a label at line end.

**Composability, measured.** The two changes serve different properties, so I do not claim a synthesis; each is the simplest change for its own requirement.

| arm | false admits on 4,041 real non-format replies | judged reply recoverable from the record |
|---|---|---|
| baseline | 343 | no |
| predicate only | 0 | no |
| persistence only | 343 | yes |
| both | 0 | yes |

The pair is better than each alone on exactly one property and equal on the other. The identity fix and the compliance fix do not interact; I measured no joint advantage and claim none.

## Disagreement with the brief's framing

1. **"Measurements that do not conflict"** is true but understates the problem. Mine was unrepresentative, not complementary. The table's own comment already records the flaw: every wrong-model case chosen was one the reject list names. I repeated it.
2. **"Sound as a whole, unsound in isolation"** is a false reconciliation, for the reason given under target 1.
3. **The Section 2 pytest command does not exercise either target.** `test_the_preflight_refuses_an_unregistered_seat_2026-11-02.py` never references `IDENTITY_CHECKS` or the compliance gate. Its 13 passes are evidence of nothing here.
4. **The Wilson instruction** applies a sampling interval to a non-sample.
5. **The third disagreement is not shown.** The brief says we disagree on 3 targets and quotes 2. I cannot answer the third and give no verdict on it.

## Not done

- The full suite was not run. A wider targeted run of five test files (75 passed, 3 skipped) completed after the code change but before a final docstring-only edit. The two-file run was repeated after that edit: 25 passed.
- The other preflight implementations, `bench/run_exp36_evidence.py` and `bench/reference_runner_v3.py`, were not examined or changed.

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/panel_joint_b16_2026-11-24/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
