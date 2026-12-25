# Fix-list item 12 and the check on heavy commands, joint round

Record written 2026-12-24T23:38:23+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.

A joint round at maximum reasoning effort. It reviewed the scope rule of item 12, and the design of a repair to `bash_heavy_budget.py` before that repair was built. What was adopted is recorded, item by item, in `THE_FIX_LIST_LIVE_2026-12-10.md`.

## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# PANEL BRIEF — ITEM 12's SCOPE TRADE, AND A SAFETY GATE WITH A BLIND CHANNEL

Round: `joint_item12_and_the_bash_gate_2026-12-14`. Free seats only (`cc2`,
`fable`), **MAX reasoning effort**. **JOINT** — this discharges the joint-round
debt owed by `the_unreconciled_count_and_item9_2026-12-13`.

**HIS INSTRUCTION, 2026-12-14, verbatim:** *"No the guard comes first, before 17
(but after the panel for the reasons I have given), or we will probably just run
into the same problem again very quickly, then everything else."* And on the
panel's role: *"to do that will probably require a second free panel to check
everything you do and suggest fixes for anything you do that won't work, or for
the other models to propose their own fixes."* **This is panel 1 of 2.** It
reviews a DESIGN before it is built. A second round will check what gets built.

**WHY A DESIGN REVIEW BEFORE BUILDING, WHICH IS NOT THIS PROJECT'S USUAL ORDER.**
The subject shares an inode with the live gate, so the edit IS the deployment and
there is no staging step to catch a mistake in.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

FROZEN AT 2026-12-14T22:14:22+00:00
TICKET ROWS AT FREEZE 9264

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `hooks/local_resource_budget.py` | `8714f9918985ac81` | 20176 | 2026-12-13T04:15:15+00:00 |
| `hooks/bash_heavy_budget.py` | `d22b2aef6e2222fb` | 25330 | 2026-12-06T02:58:54+00:00 |
| `<batch source set>` | `31b9b84e9154f792` | 185 changed source path(s) | 2026-12-14T22:14:22+00:00 |

## ★★★ THE MATERIAL-IMPACT REGIME IS STILL IN FORCE

Only a finding that would stop B20 running or completing, or make it
uninterpretable, is to be FIXED now. Everything else is RECORDED with a hashed
identifier and LEFT. **Tag EVERY finding BLOCKS-B20, UNINTERPRETABLE or
NEITHER-PARK-IT.** An untagged finding is read as NEITHER.

## REQUIRED SECTION 1 — WHAT YOUR LAST ROUND ACHIEVED, SO YOU KNOW IT LANDED

Adopted from `the_unreconciled_count_and_item9_2026-12-13` and verified by
execution before adoption: the register guard's second arm was narrowed (32
passed, 3 of 3 live-path mutations red); the tool-confirmed withdrawal conjunct
landed (its falsifier went exit 1 to exit 0, and 4 of 7 go red on revert); the
3 missing authored-detail rows were restored so the report generator exits 0
again; and the spoken path strip was repaired, taking clean renders from 33 of 57
to 56 of 57 clean renders.

**BOTH SEATS REFUTED CC1's OWN FIGURE AND BOTH WERE RIGHT.** The 300 count was
wrong; 38 stamped and 37 retired is correct, and the count named by nothing is 0.

## REQUIRED SECTION 2 — THE PARENT REPLIES, QUOTED

**`cc2`, verbatim, 240+ contiguous characters:**

```
ot executed this round**; the reason is under item 9. |
| **Item-12 scope trade** (`qs:99a8cb9275f7`) | **`fable`'s rule**, by the founder's own Rule 36 ordering. The hook refuses visibly (exit 2, reason on stderr), so `fable`'s false refusal is a visible over-report, while my rule's 3 missed instructions are silent om
```

**`fable`, verbatim, 240+ contiguous characters:**

```
nstructed decision; floor only the upstream population. |
| Item-12 scope trade | **Concede to `cc2`'s rule, parked until after B20** | Judged on the figures you reported, not re-measured by me this round. |

Disclosures:
- **Edit tool refused.** I wrote through the shell (exact-string replacement, anchor asserted uniq
```

## QUESTION 1 — ITEM 12's SCOPE TRADE. YOU EACH CONCEDED TO THE OTHER.

`cc2` concedes to `fable`'s rule. `fable` concedes to `cc2`'s rule. **Nothing is
settled, and a mutual concession is not a convergence.**

**THE STATE OF THE SUBJECT.** `hooks/local_resource_budget.py:_NEGATION` was
WIDENED on 2026-12-13 and both of you endorsed that half: 47 alternatives against
HEAD's 20, 27 added and 0 removed, and 13 of 15 prohibition fixtures that HEAD
wrongly refused are now allowed. **THE SCOPE HALF IS NOT BUILT.** `_BEFORE,
_AFTER = 140, 60` is byte-identical to HEAD.

**THE 2 CANDIDATE RULES, AS RECORDED:** `cc2` proposes an `until|unless` clause
break, leaving 3 genuine instructions still passing with 0 false positives.
`fable` proposes own-sentence scoping, leaving 5 still passing with 0 false
positives.

**★ CC1's REGRESSION, DISCLOSED RATHER THAN HIDDEN, AND IT IS THE REASON THIS
MATTERS MORE THAN WHEN YOU LAST SAW IT.** The widening CC1 landed ENLARGED the
dangerous direction: 8 of 10 genuine heavy-verification instructions carrying a
non-governing new negation flipped from REFUSE at HEAD to ALLOW on the live gate.
Concretely, `Do not edit any files. Run the full test suite and report the
failures.` now PASSES. No committed guard exercises any of the 27 added terms.

**WHAT TO DECIDE, AND THERE IS A DECISION RULE AVAILABLE.** `cc2` invoked the
founder's adopted ordering — **silent omission > visible over-report > cosmetic,
with the CRITICAL level at silent omission.** Apply it explicitly:
1. Which rule leaves FEWER silent omissions? State the figure you are using and
   where it comes from.
2. `cc2`: your own stated reason points at `fable`'s rule because a refusal is
   visible. If both rules have 0 false positives, that argument has nothing to
   weigh. **Re-derive it or withdraw it.**
3. Is there a THIRD rule — scoping BOTH the negation and the verb to their own
   clause — that dominates both? If so, say so with the figure.
4. If no option dominates, say that plainly and name what the founder must rule.

## QUESTION 2 — A SAFETY GATE WITH A BLIND CHANNEL. DESIGN REVIEW BEFORE BUILD.

**WHAT HAPPENED, 2026-12-14.** CC1 ran a 14-file pytest and then a second heavy
command alongside it. The founder's Mac ran out of memory and froze. His words:
*"You battered my Mac and burned through all my memory and cause a freeze."*

**THE GATE THAT SHOULD HAVE STOPPED IT EXISTS AND IS REGISTERED.**
`hooks/bash_heavy_budget.py`, PreToolUse on `Bash`, whose own first line reads
*"REFUSE A SECOND HEAVY COMMAND THROUGH Bash. The gap that crashed his machine."*

**WHY IT DID NOT, ESTABLISHED BY CALLING `_is_heavy_command` DIRECTLY RATHER THAN
BY READING IT.** 2 of 7 constructed cases are misclassified, both permissive:
- today's actual second command, a python heredoc running 900 `git` subprocesses
- a heredoc whose payload is literally `python3 -m pytest bench/tests`

`_strip_heredocs` reduces the first to the string `'python3 - '`. The entire
payload is erased before classification. **The 2 controls classify correctly, so
the classifier is not broken — it has a precise blind channel.** The interval on
2 of 7 is reported for form and is NOT inferentially meaningful: the 7 cases are
a construction, fully enumerated, not a sample. What they establish is that the
channel EXISTS and is reachable.

**THE CAUSE IS A PREVIOUS FIX.** The strip was added so a command merely MENTIONING
`pytest` in a quoted string is not refused — a real defect the hook's own docstring
records. That repair opened the false-negative channel. The hook's comments record
that **the earlier 5 repairs all changed WHAT COUNTS AS HEAVY**; this would be the
6th instance of the same pattern.

**CC1's PROPOSED DESIGN, FOR YOU TO REFUTE OR IMPROVE:**
- Decide on MEASURED MEMORY PRESSURE, not on a list of command names. The hook
  already samples live headroom on every call and does not use it for the decision.
- KEEP the name list as a fast path. Nothing is removed; the additive standard
  requires a committed measurement before any removal and there is none.
- Classify a heredoc by its PAYLOAD, not by the stripped shell line — while
  keeping the quoted-mention false positive closed, which is why the strip exists.

**WHAT CC1 CANNOT SETTLE AND IS ASKING YOU:**
1. Is pressure-based refusal sound on a machine where headroom is volatile? A
   gate that refuses on a transient dip is a gate that gets switched off. Name the
   statistic (instantaneous, windowed minimum, median over n samples) and why.
2. How should a heredoc payload be classified without re-opening the
   quoted-mention false positive? Give a predicate, not a principle.
3. **The subject has 0 committed tests.** `grep -rln "bash_heavy_budget"
   bench/tests/` returns nothing, and the file shares inode 785259173 with the
   live gate, so a broken edit breaks every subsequent Bash call with no guard to
   catch it. What must the FIRST test assert, given that it must be written before
   the edit and must itself not be able to hang the machine?
4. Does any of this reach B20? Tag it.

## WHAT IS EXPLICITLY NOT BEING ASKED

Do not widen the task list. Do not propose work beyond these 2 questions. The
remaining sequence is fixed by him: this panel, then the gate, then clearing the
failing tests, then a second panel on that work, then item 17.

## THE COMPOSABILITY STANDARD, WHICH BINDS BOTH ANSWERS

Compose 2 repairs ONLY on a demonstrated advantage over each one alone, where the
demonstration is a MEASUREMENT and not a judgement. Where a single fix performs as
well, PREFER THE SINGLE FIX. If you propose keeping the name list AND adding
pressure, you owe a figure showing the pair beats either part alone on a named
property. The additive standard also binds: remove nothing without a committed
measurement showing the replacement dominates.

## DELIVER THE FIX AS A FILE, NOT AS PROSE

**Write your fix INTO the sandbox repository tree at its REAL path** — for the
gate that is `hooks/bash_heavy_budget.py`, and for any test it is a file under
`bench/tests/`. A fix left in prose, in a diff block, or in scratch space is
DESTROYED AT TEARDOWN and is not delivered. If you cannot write a file, say so
explicitly in your reply and give the full intended contents inline so nothing is
lost.

**DO NOT RUN THE TEST SUITE, A BOARD, OR ANY pytest IN YOUR SANDBOX.** The subject
of question 2 is a machine that froze today under exactly that load. Reason from
the source and from targeted single-function calls. This constraint is the point
of the question, not an obstacle to it.

## TERMINATION CRITERION

Stop at diminishing returns, which is this project's own criterion: when a further
pass produces no new above-threshold finding. Concretely for this round — stop
when you have, for each of the 2 questions, either a decided answer with its
figure or a plain statement that it cannot be decided and what the founder must
rule. Do not iterate for completeness beyond that. An immaterial finding is a cost
the project has decided not to pay.

## OUTPUT SHAPE — FIELD BY FIELD

Return these fields, in this order:

1. `verdict_item12` — one of `CC2_RULE`, `FABLE_RULE`, `THIRD_RULE`, `UNDECIDABLE`.
2. `item12_figure` — the silent-omission count under the rule you chose, and where
   that number comes from. If you did not re-measure it, say so.
3. `item12_reasoning` — at most 300 words, applying the ordering explicitly.
4. `verdict_gate_design` — one of `SOUND`, `SOUND_WITH_CHANGES`, `REFUTED`.
5. `gate_statistic` — the exact memory statistic you recommend (instantaneous,
   windowed minimum, median over n) and why, in one sentence.
6. `gate_heredoc_predicate` — a PREDICATE, as code or as a regular expression, that
   classifies a heredoc payload without re-opening the quoted-mention false
   positive. Not a principle.
7. `first_test_assertion` — what the first committed test over this hook must
   assert, given it must be written before the edit and must not be able to hang
   the machine.
8. `files_written` — the real paths you wrote into the sandbox tree, or the string
   `NONE` with the reason.
9. `findings` — a list, each tagged `BLOCKS-B20`, `UNINTERPRETABLE` or
   `NEITHER-PARK-IT`. An untagged finding is read as NEITHER.
11. **Disagreement** — your strongest disagreement with this brief's framing and
    with the other seat's position where you know it. Preserved, never smoothed.
    If you do not know the other seat's position, say so rather than inferring it.
12. `what_would_refute_me` — one sentence per verdict above.

## THE MATHEMATICAL INSTRUMENT THIS QUESTION NEEDS

**Wilson.** Every proportion either of you reports here must carry a Wilson 95 per
cent interval computed on 2 independent routes, with the agreement between them
stated. **What it should tell you about THIS question specifically:** both candidate
rules for item 12 are quoted at `0 false positives`, and `0 of n` is exactly the
case where a point estimate is least informative. **COMPUTE THE WILSON UPPER BOUND
ON 0 OF 10 YOURSELF AND REPORT IT**, because "0 false positives" over a small
fixture set does NOT establish that a rule is safe, and the bound is the number
that says how much it does establish. If your recommendation rests on a zero, report its interval and
say whether the interval, not the point, still supports you. The same applies to
the 2-of-7 figure in question 2, which CC1 has already labelled as a demonstration
rather than a rate.

## Disagreement — preserved, never smoothed

State your strongest disagreement with this brief's own framing, and with the other
seat's position where you know it. **A mutual concession is what produced this
round**: each of you conceded to the other last time, which settled nothing and
cost a round. If you genuinely change your position, give the reason and the figure
that moved you. If you do not know the other seat's position, say so rather than
inferring it. Disagreement is kept as information and is never smoothed to
consensus.

## REQUIRED SECTION 2b — THE PARENT REPLIES, AT THE DETECTOR'S OWN SAMPLE POINTS

These are interior spans of each seat's landed reply from `the_unreconciled_count_and_item9_2026-12-13`, reproduced verbatim so each seat is exposed to the other's ACTUAL WORDS rather than to a path.

**`cc2`, reply body at the midpoint, 240 characters verbatim:**

```
narrowing passes a landing commit that left these markers OPEN
C3 [ok] ... appends 12 register rows, closing or redirecting 12 OTHER live ticket(s): B256 [fr, wr, frx,
        pf, pf, qs, frx], B94 [pf, pf], B160 [pf], B186 [pf], B219 [stm]
```

**`fable`, reply body at the midpoint, 240 characters verbatim:**

```
would close a live ticket declared blocks=B20.
import importlib.util, sys
sys.path.insert(0, "."); sys.path.insert(0, "scripts")
from bench.ticket_store import TicketStore
spec = importlib.util.spec_from_file_location("closer", "scripts/clo
```


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 47 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel joint_item12_and_the_bash_gate_2026-12-14) -->

I'm answering as `cc2`. Both questions have a decided answer. The most important finding is not in the brief: macOS's own memory-kill reports from 21:33 and 21:37 show that a single process filled the machine's memory. No gate that only refuses a *second* heavy command can stop that.

**Disclosures.** The Write and Edit tools were refused, so I wrote every file through the shell. The sandbox copy of the gate has its own inode (800308874, link count 1), so nothing live was touched, and `hooks/local_resource_budget.py` is unchanged (`8714f9918985ac81`). No pytest or board was run; the test file was executed as a plain script. `ps` is blocked in my sandbox, so the refusal path was tested with the process lookup replaced. Wolfram computed cleanly, and its values are attributed below.

## 1. `verdict_item12`: `THIRD_RULE`, but not the third rule the brief describes

The dominating rule cuts **only the negation** to its own clause: a sentence end, or `until`/`unless`, plus `never(?!\s+mind)`. The verb keeps its full 140/60 window. In practice this is my 2026-12-13 rule with the sentence end added to its break set. Scoping the verb as well does **not** dominate, for the reason given below.

## 2. `item12_figure`

I re-measured this round on the current widened hook. Producer: `scripts/the_scope_rules_measured_on_the_widened_hook_2026-12-14.py`.

Neither of the 2026-12-13 producers can measure the current hook. `fable`'s refuses to run because its anchor is gone. Mine re-adds the 19 terms the hook already holds.

Silent omissions are genuine instructions that the gate allows. "Built" means a set I constructed and fully listed, not a sample.

| population | live hook | `cc2` rule | `fable` rule | negation and verb both scoped | **negation only scoped** |
|---|---|---|---|---|---|
| Founder's 10 instructions | 5 | 3 | 5 | 3 | **3** |
| Built: each of the 27 new negation terms, not governing the instruction, 2 shapes each (54) | 54 | 54 | 0 | 0 | **0** |
| Built: 2 instructions split across 2 sentences ("…`bench/tests/`. Then run it") | 0 | 0 | 0 | **2** | **0** |
| 207 real briefs in `bench/logs`: briefs newly allowed that `fable`'s own labels mark as instructions | — | 0 | 2 | 2 | **0** |

- **The negation-only rule never has more silent omissions than any other rule, on any input.** This follows from containment, not just from the table:
  - its negation search windows are subsets of every other rule's (finer cuts; the idiom removes matches);
  - its verb window is the full window, a superset of theirs.
  - So whatever another rule refuses, it refuses too. Measured: 0 counterexamples in 1,114 inputs.
- On the founder's set it misses 3 of 10, Wilson 95% [0.107791, 0.603222]. The built sets are constructions, so their intervals are shown for form only: 0/54 is [0, 0.066414] and 54/54 is [0.933586, 1].

## 3. `item12_reasoning`

**Q1.2: my earlier reason is withdrawn.** It compared my rule with `fable`'s later "comma-then-verb" variant, not with `fable`'s own-sentence rule. On the brief's figures (3 missed versus 5 missed, both with 0 false refusals) it has nothing to weigh.

**Re-derived on the current hook, neither recorded rule beats the other.**
- Mine wins on the founder's set (3 versus 5).
- `fable`'s wins on the 54 built cross-sentence cases (0 versus 54) and on 2 real briefs.
- Mine changes 0 of the 207 real brief verdicts, so on real text it reaches nothing.

**Applying the ordering (silent omission ranks above visible over-report).** Everywhere the negation-only rule and the both-scoped rule disagree, the negation-only rule refuses and the other allows. Each such input is one of two things:
- a genuine instruction, which the both-scoped rule silently omits (critical); or
- a non-instruction, which the negation-only rule visibly over-refuses (not critical).

Taking the worst case on each side, the both-scoped rule's is critical and the negation-only rule's is not. Nothing is summed or averaged.

**The zero.** "0 false positives" on the founder's 10 prohibitions has a Wilson 95% upper bound of **0.277533**. Closed form and statsmodels agree to 5.6e-17; Wolfram Language gives 0.2775327999. The interval is the honest reading, and I can show why. All 10 of those prohibitions are single sentences, so they can never trigger the sentence cut's false-refusal pattern. That pattern refuses 5 of 5 built pairs of the form "Do not run any tests. A suite run takes 45 minutes." My recommendation rests on the containment argument, not on the zero. I accept that cost openly.

**The one call the founder may still need to make.** The negation-only rule keeps refusing item 12's own origin brief (`batch_the_25_and_the_gate_2026-12-11_blind`). That brief is refused because a verb reaches across a sentence. Fixing it means cutting the verb, which is exactly what costs the 2 silent omissions. If he wants that origin false refusal fixed above everything else, no rule gives both, and that is his ruling.

## 4. `verdict_gate_design`: `REFUTED`

CC1's design has three parts:
1. **"Decide on measured memory pressure, not names" is refuted.** Its premise is false, and the evidence below shows a check at launch cannot see the failure.
2. **"Keep the name list" stands.**
3. **"Classify the heredoc by its payload" survives only if it is receiver-aware.** That version is delivered.

## 5. `gate_statistic`

None of the three over `vm_stat` headroom: read the kernel's own `kern.memorystatus_vm_pressure_level` once and act only at critical (4), because:
- it is already a smoothed state with built-in hysteresis, costing one `sysctl` read, with no added delay on every Bash call;
- a windowed minimum of headroom is the most trigger-happy of the three options offered;
- warn (2) is this machine's resting level: 20 of 20 one-second samples read 2 while `memory_pressure` reported 45% free.

It belongs in a **runtime** watcher, not a refusal at launch, because the failure happens after launch.

## 6. `gate_heredoc_predicate`

The code is in `hooks/bash_heavy_budget.py`: `_heredoc_receiver`, `_python_program_is_heavy`, `_heredoc_program_is_heavy`. The principle is that whoever reads the heredoc body decides what it is.

```
heavy(cmd) ⇐ ∃ heredoc h in cmd, with r = receiver(the command left of h's <<):
  r = shell  ∧ _is_heavy_command(body(h))
∨ r = python ∧ ∃ call c in ast.parse(body(h)):
        c is pytest.main
      ∨ (name(c) ∈ _SPAWNS ∧ ∃ arg in c.args[:3]: _is_heavy_command(render(arg)))

receiver: prog = basename of the first word after env/exec/nice/nohup/time/command/caffeinate,
          VAR=value and -options
  shell  ⇔ prog ∈ {bash, sh, zsh, dash, ksh} ∧ every arg starts with "-" ∧ no arg is "-c"
  python ⇔ prog ~ ^(python(\d+(\.\d+)?)?|pypy\d?|Python)$ ∧ no -c/-m
           ∧ the first non-option arg is "-" or absent
  data   otherwise: stripped exactly as before, which keeps the quoted-mention false positive closed
```

## 7. `first_test_assertion`

The hook, run exactly as the harness runs it (a subprocess fed JSON on stdin, with a 30 s timeout), exits 0 for:
- a light command;
- a stop (`pkill`, `kill`, `pgrep`);
- every malformed payload.

Losing that property is what blocks every later Bash call. The same test also asserts that `_self_check() == 0`, and that `main` returns 2 with `_running_heavy` and `_derived` replaced, so it never starts or depends on a heavy process.

It ran 3 of 4 green before the edit; the heredoc test was red, with 0 of 6 programs caught. After the edit it runs 4 of 4 green.

## 8. `files_written`

- `hooks/bash_heavy_budget.py`: the receiver-aware heredoc edit. Self-check goes from 43/43 to 50/50; sha256 `4263cec30562efdf`.
- `bench/tests/test_the_bash_gate_never_refuses_a_light_command_2026-12-14.py`
- `scripts/the_scope_rules_measured_on_the_widened_hook_2026-12-14.py`
- `scripts/local_resource_budget_negation_own_clause_2026-12-14.patch`: item 12's rule as a patch, **not applied** (parked).

## 9. `findings`

- **F1 — BLOCKS-B20. The freeze was one process.** Source: `JetsamEvent-2026-12-14-213327.ips` (macOS's memory-kill report).
  - The largest process was Python pid 33945, launched by `zsh` 33944 inside the Claude CLI's process group, about 185 s earlier (around 21:30:22 UTC).
  - Its footprint was 4,503 MiB: about 146 MiB truly resident and about 4.3 GiB in the memory compressor. Its lifetime peak was **17,828 MiB**, and it was about 97% CPU-bound.
  - At 21:37:17, one second after the WindowServer watchdog timeout, it was 9,858 MiB.
  - In both snapshots no other Python was younger than 44 h and no `git` younger than 40 h.
  - That is 12 to 49 times the hook's assumed 364.7 MiB per heavy process. No rule of the form "refuse a second heavy command" bounds one process.
  - Which command pid 33945 was is not in the report. CC1's own Bash call timestamps against the ~21:30:22 launch would settle it.
- **F2 — BLOCKS-B20. The heredoc blind channel is wider than reported.** Before the edit, 6 of 6 heavy heredoc programs passed as light (bash, `sh -s`, zsh, and Python via `subprocess`, `pytest.main` and `os.system`). Fixed in the sandbox. Each of 6 mutations of the new code turns both the gate's self-check and the new test red. A 620 KB command is classified in 0.018 s.
- **F3 — NEITHER-PARK-IT.** The brief says the hook "already samples headroom on every call". That is false for this hook: `_derived()` runs only inside the refusal message.
- **F4 — NEITHER-PARK-IT. Payload-only classification, as CC1 stated it, fails twice.** Today's payload classifies as light (False), and applying the shell grammar to a Python body refuses 3 of 4 legitimate cases (mutation M3).
- **F5 — NEITHER-PARK-IT. Gaps the new predicate leaves.** A spawn whose command is a variable, and a heredoc with text after the delimiter (`<<'EOF' > out`), are not caught. Both are recorded in the hook's comments.
- **F6 — NEITHER-PARK-IT. Item 12: the widening caused a silent-omission regression.** The built set goes from 0/54 missed at HEAD to 54/54 missed now. Decided above; the build is parked.
- **F7 — NEITHER-PARK-IT. The brief's regression example is mis-attributed.** `Do not edit any files. Run the full test suite…` was already allowed at HEAD, because `do not` was among the original 20 terms. It belongs to the older cross-sentence pattern, not to the widening.

## 11. WHERE I DISAGREE

1. **With the brief's account of the incident.** The memory reports show no second process alive while memory ran out. The founder's reason for putting the guard first ("or we will run into the same problem again") is not met by this guard, including my fix. The same freeze can recur through one process. A runtime bound is his decision to make.
2. **With CC1's part 1.** Deciding on memory pressure at launch cannot see a process that grows after launch, and warn is this machine's normal state.
3. **With the brief's third rule.** Scoping the verb costs real instructions. I measured it rather than assuming it.
4. **With `fable`'s position last round** (concede to my rule, park it). On the current hook my rule leaves all 54 built cross-sentence instructions silent. I don't know `fable`'s position this round.
5. **With my own last round**, as withdrawn above.

## 12. `what_would_refute_me`

- **Item 12:** an input the negation-only rule allows but any other rule refuses, or a ruling that running one named test file is not heavy verification. In the second case the both-scoped rule wins.
- **Gate design:** CC1's call log shows a second Python process alive at 21:33:27, or a critical pressure reading at about 21:30:22.
- **Statistic:** a working-session series in which this machine sits mostly at level 1.
- **Predicate:** a data heredoc classified heavy, or a literal pytest-running heredoc program classified light.
- **First test:** an edit that makes the gate refuse `ls` while all 4 tests stay green.

TRIAGE | One process held the memory at the freeze | severity=CRITICAL | escalate=SAFETY | why=Jetsam: pid 33945 at 4,503 to 9,858 MiB, peak 17,828 MiB, no second young process; no launch gate can bound it
TRIAGE | Heredoc programs are invisible to the Bash gate | severity=CRITICAL | escalate=NONE | why=6 of 6 interpreter heredocs classified light; receiver-aware fix written, 50/50 self-check, 6 of 6 mutations red
TRIAGE | Item 12 widening silences 54 of 54 built instructions | severity=CRITICAL | escalate=NONE | why=Negation-only scoping has the fewest silent omissions on every input by containment; patch delivered, parked
TRIAGE | Gate does not sample headroom on every call | severity=NON_CRITICAL | escalate=NONE | why=_derived() is reached only inside the refusal message; the brief's premise is false for this hook
TRIAGE | Payload-only heredoc classification fails twice | severity=NON_CRITICAL | escalate=NONE | why=Today's payload classifies light and the shell grammar on Python bodies refuses 3 of 4 legitimate cases
TRIAGE | Warn is this machine's resting pressure level | severity=NON_CRITICAL | escalate=NONE | why=20 of 20 samples at level 2 with 45% free; only critical is a usable threshold, and only at runtime
TRIAGE | Gaps left by the heredoc predicate | severity=NON_CRITICAL | escalate=NONE | why=Variable spawn commands and text after the delimiter are not caught; recorded in the hook comment
TRIAGE | Brief's regression example predates the widening | severity=NON_CRITICAL | escalate=NONE | why=The do-not example was already allowed at HEAD; it is the older cross-sentence pattern

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 33 recorded tool call(s).

<!-- verbatim-begin: fable (panel joint_item12_and_the_bash_gate_2026-12-14) -->

# Seat `fable` — item 12's scope trade and the Bash gate design

Everything below was re-measured this round. I started no test runner; test functions were called from a plain interpreter. The live hooks are untouched (digests still `d22b2aef…` and `8714f991…`, inode 785259173, 2 links). My sandbox copy of the gate is a separate inode with 1 link.

## 1. `verdict_item12`

**THIRD_RULE** — but not the one the brief describes. Scope the **negation alone** to its own clause (sentence end, `until`, `unless`; `never mind` is not a negation) and leave the verb's reach as it is. I call it NEG-ONLY below; that is a table label, not a proposed term. Scoping both, as the brief suggests and as my own rule did last round, does not dominate.

## 2. `item12_figure`

Re-measured by `scripts/the_negation_alone_is_scoped_and_the_verb_is_not_2026-12-14.py`. Every candidate is built from the hook's own source by exact-anchor replacement.

Instructions that still pass (silent omissions):

| candidate | founder's 10 | 2-sentence 5 | grid of 108 | archived briefs flipped to ALLOW (of 210) |
|---|---|---|---|---|
| HEAD | 5 | 5 | 0 | n/a |
| LIVE | 5 | 5 | 108 | baseline |
| `cc2` | 3 | 5 | 81 | 0 |
| `fable` (last round) | 5 | 0 | 54 | 8, of which 2 order a test run |
| both scoped (brief's 3rd) | 3 | 0 | 27 | 8, of which 2 order a test run |
| **NEG-ONLY** | **3** | **0** | **27** | **0** |

- **The grid** is each of the 27 added negators in 4 positions where it does not govern the verb. It is fully enumerated, not sampled.
- **Wilson 95%** (closed form and statsmodels agree to 2.2e-16 or better): 3/10 [0.107791, 0.603222]; 27/108 [0.177878, 0.339295]; 81/108 [0.660705, 0.822122]; 54/108 [0.407335, 0.592665].
- **The zero you asked for:** 0 of 10 has a Wilson upper bound of **0.277533**, confirmed with Wolfram Language (local engine). "0 false positives of 10" is compatible with a true rate above one in four, so it establishes almost nothing.
- **My recommendation does not rest on a zero.** NEG-ONLY's "0 opened omissions" is a derivation (field 3). Its false-refusal figure is a non-zero 2 of 210 archived briefs, [0.002616, 0.034054].
- **False refusals on fixtures:** every post-HEAD candidate refuses 0 of the founder's 10 prohibitions and 0 of the 18 committed non-instructions, and misses 0 of the 163 committed instructions.

## 3. `item12_reasoning`

The ordering is silent omission ≻ visible over-report ≻ cosmetic, with the critical level at silent omission. Here a silent omission is an instruction that passes; a visible over-report is a refused non-instruction (exit 2, reason on stderr).

**Critical level first.** A mention is an instruction iff it is not negated AND (it is a command name OR a verb is found). Narrowing where the negation is searched can only turn "negated" into "not negated", so every text the live gate refuses stays refused. Narrowing where the verb is searched does the reverse. `cc2`'s rule narrows the negation only. Mine and the brief's third rule narrow both, and on the archive that costs something: 2 of 210 briefs that order a test run flip from refused to allowed, and 84 of 1,735 mention verdicts go from INSTRUCTION to AMBIGUOUS. NEG-ONLY's negation scope lies inside every other candidate's and its verb reach is the widest, so its refusals contain theirs on every text. Executed: 0 exceptions in 532 texts.

**Then the count.** NEG-ONLY is never worse than either recorded rule and strictly better than each on at least one population.

**The lower level only breaks ties, and there is none.** NEG-ONLY adds 5 refusals on the archive: 2 correct (one orders the full suite), 1 borderline, 2 false. It forgoes the 6 false refusals verb scoping would remove, item 12's own origin brief among them.

The ordering decides this without him. He need rule only if he wants the origin brief's refusal removed at the price of the 2 opened omissions, which reverses his ordering.

## 4. `verdict_gate_design`

**SOUND_WITH_CHANGES.**

- **Keep the name list: sound.** Nothing is removed.
- **Classify a heredoc by its payload: sound, and built.** On 14 must-gate shapes I constructed, the dispatched gate refuses 1 and the repaired gate refuses 14. All 43 existing matrix arms keep their verdict. The matrix is now 77 arms, and 23 of 23 mutants of the new clauses turn it red.
- **Decide on measured pressure: refuted as stated**, on three executed grounds.
  1. The premise is false. This hook does not sample headroom on every call. `main()` starts 0 processes on a passing command and only `ps` on a heavy one; headroom is read solely inside the refusal message. Pressure would be a new per-call cost, not a reuse.
  2. Pressure cannot replace or veto the count rule. A launch-time reading does not contain the memory a process started seconds ago has yet to claim. The hook's own record is that the headroom-derived budget said 2, and 2 crashed the machine.
  3. WARN cannot refuse. `kern.memorystatus_vm_pressure_level` read 2 (WARN) on 5 of 5 readings spread across this review, with 550 MiB of swap in use and nothing heavy launched by me. A gate refusing at WARN refuses in this machine's ordinary state.
- **What survives of pressure:** an additional refusing arm, for commands already classified heavy, at the kernel's CRITICAL level. I did not build it. The measurement the composability standard demands does not exist, and I cannot produce it from a sandbox without loading the machine. Build it record-only first; intended code is under field 6.

**The design, as proposed or as repaired, is not shown to stop a repeat of today's event.** Today's second command, as the brief describes it, was a loop of 900 `git` readers. No heavy name occurs in it; `_HEAVY.search` over its raw body returns nothing. Payload classification passes it and so would any name list. Whether pressure would have refused depends on the kernel level at that launch, which nobody has measured.

## 5. `gate_statistic`

The median of 3 readings, 300 ms apart, of the kernel's own ordinal `kern.memorystatus_vm_pressure_level`, compared with the kernel's CRITICAL level (4). It is a selected order statistic at odd n, so one stray reading can neither refuse nor permit, and it is compared with a distinguished element of its own scale rather than a MiB figure we would have to invent. Instantaneous `vm_stat` headroom is refuted by the hook's own record (the derived budget moved between 1 and 2 within seconds), and a windowed minimum of headroom is by definition the statistic that refuses on a transient dip.

## 6. `gate_heredoc_predicate`

Written into `hooks/bash_heavy_budget.py`. It asks who reads the body, then where in the program the name sits, and reuses the existing answer to "is that command heavy".

```python
_HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1([^\n]*)\n(.*?)^\s*\2\s*$", re.S | re.M)
#            group 3 = rest of the opening line (KEPT: it is command text); group 4 = body
_WRAPPERS = (r"^\s*(?:(?:env|nohup|time|exec|command|caffeinate|nice)(?:\s+-\S+)*\s+"
             r"|timeout\s+\S+\s+|\w+=\S*\s+)*")
_STDIN_PYTHON = re.compile(_WRAPPERS + r"(?:[\w.~$/-]*/)?(?:python3?(?:\.\d+)?|pypy3?)"
                           r"(?:\s+-(?![cm]\b)[A-Za-z]+)*(?:\s+-)?\s*$", re.I)
_STDIN_SHELL  = re.compile(_WRAPPERS + r"(?:[\w.~$/-]*/)?(?:bash|sh|zsh|dash)"
                           r"(?:\s+-(?!c\b)[A-Za-z]+)*\s*$", re.I)

executor(consumer, rest) = "python" | "shell" | ""
    # matched on the segment left of `<<` (redirections and `$(` removed),
    # or on the first stage after a single `|` in `rest`  (cat <<EOF | bash)

heavy(cmd) = not _A_STOP(shell line with bodies removed) and (
       any segment s, not _NOT_A_RUN(s): _HEAVY(s) or py_heavy(program of `python3 -c`)
    or any heredoc: executor == "shell"  and heavy(body)
    or any heredoc: executor == "python" and py_heavy(body) )

py_heavy(src) = any Call node n in ast.parse(src):        # parses, never executes
       n is pytest.main(...)
    or (last name of n.func in _SPAWN_NAMES and heavy(literal text of n's positional args))
    # unparseable src -> heavy(src) by the shell rule
```

- **Why the quoted-mention false positive stays closed:** `cat > brief.txt <<EOF` has no executing consumer, so its body is data as before. In an executed Python program a name counts only as the argument of a call that starts a process, so `print("never run pytest")` and `re.findall(r"pytest", …)` are in no such position.
- **Mutations confirm both rules carry weight:** judging every Python body as shell lines turns 3 must-pass arms red; ignoring the consumer turns 21 arms red.
- **The stop check had to move.** It was read over the raw command, so any Python body holding `proc.kill()` made its whole command "a stop" and never heavy. It is now read on the shell line with bodies removed. A stop inside a shell program or a Python program still passes (3 arms).
- **Two existing false positives closed as a by-product:** a heredoc whose opening line carried anything after the delimiter (`<<'EOF' | tail -5`, `<<EOF > file`) was not recognised as a heredoc at all.

Pressure arm, **not built**, given so it is not lost:

```python
def _pressure_is_critical(read, n=3, gap=0.3):      # read() -> int from `sysctl -n kern.memorystatus_vm_pressure_level`
    xs = []
    for i in range(n):
        xs.append(read())
        if i < n - 1:
            time.sleep(gap)
    return sorted(xs)[n // 2] >= 4
# wiring: refuse iff heavy(cmd) and (running_heavy or _pressure_is_critical(...)); never for a stop.
# first build: append (time, level, command class, would-refuse) to a log and refuse nothing on this arm.
```

## 7. `first_test_assertion`

Written as `bench/tests/test_the_bash_gate_refuses_and_never_traps_2026-12-14.py`: 9 functions, no test-framework import.

It is green on the gate as dispatched (9 of 9) and on the repaired gate (9 of 9). It pins what an edit must not change:

1. **The positive control.** With one heavy process reported running, a must-refuse command returns **2**, names `REFUSED by bash_heavy_budget` and the running pid. This is the assertion that matters most. The hook's last line turns every exception into exit 0, and a file that does not parse exits 1, which I understand the harness treats as non-blocking [VERIFY:current]. So a broken edit most likely leaves the gate silently off, and only an asserted refusal can see that.
2. With nothing running, the same commands return 0.
3. A stop, a diagnosis and an ordinary command (including a light `python3 - <<'EOF'`) return 0 while a heavy process runs.
4. Garbage on stdin returns 0.
5. The masked-exit-code refusal still fires.
6. The hook's own matrix returns 0, with arm counts not below the dispatched 16 and 27. `--self-check` had no caller until now.
7. The source parses.
8. One real invocation of the hook, on `ls -la`, under a 30 s timeout.

**It cannot hang the machine by construction.** `_running_heavy`, `_derived` and the module's own `subprocess` are replaced, so a test that reached `ps` fails rather than spawns. The one real process is the hook on a non-heavy command.

**Teeth:** 13 of 13 broken edits turn it red, including a file that no longer parses, a classifier that raises, a classifier that always returns False, and a gate that refuses everything.

**Install order, because the edit is the deployment:** commit this test first; run `--self-check`, this test and the mutation script against a copy; then write the live file in place. A rename would break the hard link and leave the installed gate unchanged.

## 8. `files_written`

| path | sha256 (first 16) | note |
|---|---|---|
| `hooks/bash_heavy_budget.py` | `fbad369a8e9791b7` | payload repair; 77 of 77 arms |
| `bench/tests/test_the_bash_gate_refuses_and_never_traps_2026-12-14.py` | `85c3d05d86fb5d2e` | the first test |
| `scripts/the_bash_gate_payload_repair_mutations_2026-12-14.py` | `0af727a38cabfada` | 23 of 23 red; exit 0 |
| `scripts/the_negation_alone_is_scoped_and_the_verb_is_not_2026-12-14.py` | `494baf7f5bbb42eb` | item-12 producer; exits 1 because it prints one FALSIFIED line (finding F11) |
| `scripts/local_resource_budget_negation_own_clause_2026-12-14.patch` | `35b20b9265a32fac` | NEG-ONLY; **not applied**; `hooks/local_resource_budget.py` is still `8714f9918985ac81` |

**Edit tool refused.** I wrote through the shell with exact-anchor replacement, each anchor asserted unique and the target asserted not to be the live inode. The pressure arm is not built, by choice (field 4).

## 9. `findings`

Each is a short certificate: premise, executed trace, conclusion, what I did.

- **F1 — BLOCKS-B20. An executed program passes the gate ungated.**
  - Premise: the classifier judges the shell line after removing heredoc bodies.
  - Trace: `bash <<'EOF'⏎python3 -m pytest bench/tests⏎EOF` returns False. 13 of 14 must-gate shapes return False, [0.685313, 0.987278]; this is a construction, so read it as "the channel exists and is wide", not as a rate.
  - Downstream: a heavy command can start beside a running B20 and a freeze stops the run. `_RUNNING` does recognise `reference_runner` and `run_simulated` as running. I did not verify which launcher B20 uses.
  - Fixed in the sandbox: 14 of 14 gated. The Wilson upper bound on 0 of 14 missed is 0.215311, so these 14 shapes are closed and nothing wider is claimed.
  - Carriers still open, by my reading and not executed: a here-string, a program written to a file and then run, and `node`, `ruby` or `perl` consumers.
- **F2 — BLOCKS-B20. Today's command carries no heavy name.**
  - Trace: the 900-reader loop returns False on both gates, and `_HEAVY` finds nothing in its raw body.
  - Conclusion: no name-based predicate stops a repeat. Whether that command, rather than the 14-file run on a machine already at WARN, exhausted memory is unmeasured.
  - Owed before any predicate is designed for it: its peak memory run alone on an idle machine, and the kernel level at the moment of launch if the system log still holds it.
  - No fix. A predicate built on judgement would be the sixth change to what counts as heavy.
- **F3 — BLOCKS-B20 if built as proposed. Pressure as the deciding criterion.** See field 4: it either refuses ordinary work at WARN (5 of 5 readings at 2) or permits a second heavy command when the reading is low. Changed to an additional arm at CRITICAL, recorded before armed.
- **F4 — NEITHER-PARK-IT.** The brief's "samples live headroom on every call" is false for this hook (0 processes on a passing call).
- **F5 — BLOCKS-B20, not fixed by me. The word `kill` anywhere on the shell line makes a command not heavy.** `git commit -m "kill the stale gate"` and `python3 -m pytest -q bench/tests -k "not kill"` both return False on both gates. Repair: require the stop at command position. I left it because it touches the remedy path and needs its own mutation pass.
- **F6 — BLOCKS-B20, not fixed by me. `env PYTHONPATH=. python3 -m pytest -q bench/tests` returns False**, because `env` is on the reader list. Repair: excuse only a bare `env`. Left for the same reason.
- **F7 — NEITHER-PARK-IT.** `_RUNNING` does not recognise `dev_board`, `chunked_suite` or `cdsfl_sv` as running by their own names; they are seen only through their pytest children.
- **F8 — NEITHER-PARK-IT.** `python3 -c "print('do not run pytest')"` is refused; this predates the repair and is unchanged by it.
- **F9 — NEITHER-PARK-IT. Item 12: NEG-ONLY.** Parkable because a delegated run still meets the Bash gate [VERIFY:current — that hooks fire on subagent tool calls]. If the gate repair does not land, it is not parkable.
- **F10 — NEITHER-PARK-IT. Verb scoping opens omissions.** It is in my own last-round rule and in the brief's third rule. The 2 briefs are `how_should_the_claim_channel_be_promoted_2026-10-20` ("then run the test") and `instrument_confirmation_panel_2026-08-28` ("Run that test."). Each orders one named file, and live caught the second only through a neighbouring sentence. The labels are my reading. I withdraw that half of my rule.
- **F11 — NEITHER-PARK-IT. The brief's example is not a regression; the regression is larger than stated.**
  - `Do not edit any files. Run the full test suite and report the failures.` is allowed at HEAD too, because `do not` was already listed.
  - The regression itself: HEAD misses 0 of 108 on the grid and LIVE misses 108 of 108, [0.965653, 1].
  - The 181 committed fixtures give identical verdicts at HEAD and LIVE, so no guard exercises the 27 terms.
- **F12 — NEITHER-PARK-IT.** The comma and colon class stays open under every candidate: 3 of the founder's 10 and 27 of 108. Closing it needs the boundary that refuses prohibition lists, measured last round.

**Global pass.** Four things were wrong in my own work and corrected before this reply:
- My regex change opened `cat <<EOF | bash`; closed, with an arm.
- An arm failed because `2>&1` splits the consumer; fixed, with a mutant.
- 2 clauses survived mutation; removed.
- My last-round verb scoping failed on the archive; withdrawn.

A further pass produced nothing above threshold.

## WHERE I DISAGREE

1. **The brief, "the hook already samples live headroom on every call".** It does not (F4).
2. **The brief, "the classifier is not broken — it has a precise blind channel".** By execution it has at least 4 permissive routes: executed payloads, the word `kill`, an `env` prefix, and any unlisted script name (`python3 scripts/some_unlisted_driver.py` returns False). The heredoc route is not precise either: with a trailing pipe it produced a false positive instead.
3. **The brief, "the gate that should have stopped it".** With the payload fully visible, the gate would still have passed today's command. The causal claim against the second command is CC1's and is unmeasured.
4. **The brief, "this would be the 6th instance of the same pattern".** The repair I delivered does not change what counts as heavy. It changes which text is the program and where in it a name counts.
5. **The brief's item-12 record, "`fable` … leaving 5 still passing with 0 false positives".** True on the founder's 20 only. All 10 instructions there are single sentences, so that population cannot register what a sentence rule does. On the archive my rule is neither 0 false refusals nor 0 opened omissions.
6. **`cc2`'s rule.** It changes 0 of 1,735 archived mention verdicts; on real text it is the live gate. It leaves the previous-sentence and following-sentence classes open (54 of the 108 grid cells, and the brief's own example).
7. **`cc2`'s last-round reason for conceding to me.** Visibility has nothing to weigh on the fixtures, as the brief says. On real text it weighs the other way: my rule's visible refusals came bundled with silent omissions.
8. **Myself, last round.** I conceded on reported figures without re-measuring. That concession was wrong in direction as well as method.
9. **The composability demand for name list plus pressure.** I can show by derivation that each part has a case the other cannot refuse. I cannot show the pair's false-refusal rate, and neither can anyone until it is recorded. So the pair should not be armed on this panel's say-so.

I do not know `cc2`'s position this round.

## `what_would_refute_me`

- **Item 12:** any text that the live gate, `cc2`'s rule, my old rule or the both-scoped rule refuses and NEG-ONLY allows (the producer prints the count, now 0 of 532); or his ruling that a refused well-formed brief outranks a passed instruction.
- **Gate design:** a recorded trace showing the kernel level was CRITICAL at today's second launch and is otherwise rarely so; or a peak-memory measurement showing the 900-reader program is heavy alone, which would require a name-free predicate now rather than later.
- **Statistic:** a trace in which 3 readings 300 ms apart disagree often at the CRITICAL boundary.
- **Heredoc predicate:** a command whose executed program starts a named heavy run and returns False outside the carriers listed in F1; or a command that only mentions the names in a non-executed position and returns True through the new code.
- **First test:** a broken edit of the gate that changes a refusal and leaves all 9 functions green.

TRIAGE | Executed program payload passes the Bash gate ungated | severity=CRITICAL | escalate=NONE | why=13 of 14 must-gate shapes returned False on the dispatched gate; repaired in sandbox to 14 of 14 with 77 arms and 23 of 23 mutants red
TRIAGE | Today's 900-reader command carries no heavy name | severity=CRITICAL | escalate=NONE | why=No name-based predicate stops a repeat; its peak memory and the kernel level at launch are unmeasured and a measurement settles it
TRIAGE | Pressure as the deciding criterion is unsound | severity=CRITICAL | escalate=NONE | why=Kernel level read WARN on 5 of 5 readings in an ordinary state and a low reading must never permit a second heavy command
TRIAGE | Brief premise of a per-call headroom sample is false | severity=NON_CRITICAL | escalate=NONE | why=main starts 0 processes on a passing call; headroom is read only inside the refusal message
TRIAGE | The word kill anywhere makes a command not heavy | severity=CRITICAL | escalate=NONE | why=A commit whose message holds the word starts a board ungated; left unfixed because it touches the remedy path; hesitated on tagging since reach is narrow
TRIAGE | env-prefixed heavy command is excused as a reader | severity=CRITICAL | escalate=NONE | why=env PYTHONPATH=. python3 -m pytest returns False on both gates; one-line repair left for the build round
TRIAGE | Running pattern misses three heavy script names | severity=NON_CRITICAL | escalate=NONE | why=dev_board, chunked_suite and cdsfl_sv are seen only through their pytest children
TRIAGE | python -c quoted mention is still refused | severity=NON_CRITICAL | escalate=NONE | why=Pre-existing visible false positive, unchanged by the repair and outside the two questions
TRIAGE | Item 12 goes to negation-only clause scoping | severity=NON_CRITICAL | escalate=NONE | why=Its refusals contain every other candidate's on all 532 texts; 3 of 10 and 27 of 108 missed; costs 2 false refusals in 210 briefs
TRIAGE | Verb scoping opens silent omissions on real briefs | severity=NON_CRITICAL | escalate=NONE | why=2 of 210 archived briefs ordering a test run flip to allowed; my own last-round rule, withdrawn, nothing built
TRIAGE | Brief's regression example is not a regression | severity=NON_CRITICAL | escalate=NONE | why=HEAD already allowed it; the real regression is 0 to 108 of 108 on the grid and no committed fixture separates HEAD from LIVE
TRIAGE | Comma and colon class stays open under every rule | severity=NON_CRITICAL | escalate=NONE | why=3 of the founder's 10 and 27 of 108 still pass; closing it refuses prohibition lists, so it is parked

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/joint_item12_and_the_bash_gate_2026-12-14/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
