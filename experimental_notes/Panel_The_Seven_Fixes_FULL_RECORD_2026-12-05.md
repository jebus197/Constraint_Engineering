# The 7 fixes, the C1 and C2 bound, and the triage ask that was wrong

Record written 2026-12-06T01:24:29+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.



## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# FREE PANEL ROUND: THE 7 FIXES, EVERYTHING FOUND SINCE, AND THE BOUND THAT WAS BUILT TO STOP THIS HAPPENING AGAIN

## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These are the
sha256 digests of every artefact this brief names, AS FROZEN. Recompute with
`sha256sum <path>`.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `hooks/pre-commit` | `89866507f8a7d5db` | 99171 | 2026-12-05T16:02:35+00:00 |
| `hooks/chunk_the_board.py` | `f7090d0beb3a5ba1` | 18391 | 2026-12-01T20:38:28+00:00 |
| `hooks/material_impact_gate.py` | `a3af4374fb402f75` | 44406 | 2026-12-04T23:42:05+00:00 |
| `hooks/ffafp_audit.py` | `41be74b5f8a0b28b` | 83202 | 2026-11-26T08:55:23+00:00 |
| `bench/confer_maths_panel_2026-09-05.py` | `70a6163635cf0fc9` | 131591 | 2026-12-05T20:19:20+00:00 |
| `bench/star_topology_2026-10-06.py` | `a3a1ee013c80dd23` | 14691 | 2026-10-28T22:13:46+00:00 |
| `bench/on_path.py` | `2ea11e5740af2acb` | 37619 | 2026-11-30T02:59:03+00:00 |
| `scripts/chunked_suite_2026-11-30.py` | `dd290399fb64a14c` | 58422 | 2026-12-05T16:02:35+00:00 |
| `scripts/chunked_board_2026-11-30.py` | `99ae863cdd768555` | 11750 | 2026-12-05T16:02:35+00:00 |
| `scripts/cy_resume_2026-12-01.py` | `232ec1e9941d503d` | 15549 | 2026-12-05T16:02:35+00:00 |
| `scripts/suite_record.py` | `fac925a8cb076ec4` | 23307 | 2026-12-01T08:22:52+00:00 |
| `scripts/note_vagueness_lint.py` | `f957736fe1ddabe0` | 107774 | 2026-11-30T00:55:20+00:00 |
| `scripts/was_this_batch_reviewed_2026-11-22.py` | `82d12af5b65bfd59` | 6690 | 2026-11-22T01:29:39+00:00 |
| `bench/tests/test_the_gate_failure_is_a_resume_point_2026-12-05.py` | `2446d7dd4771a56b` | 22854 | 2026-12-05T16:01:01+00:00 |
| `bench/tests/test_the_spend_gate_measures_possibility_2026-12-01.py` | `06084f056753551a` | 7583 | 2026-12-01T07:59:00+00:00 |
| `bench/tests/test_the_board_lock_binds_2026-12-01.py` | `aadcb88464575cfc` | 7816 | 2026-12-01T07:58:06+00:00 |
| `bench/tests/test_cy_is_mechanical_2026-12-01.py` | `4169f9aae157f456` | 22591 | 2026-12-01T10:52:34+00:00 |
| `docs/GLOSSARY.md` | `396629d581977877` | 75607 | 2026-12-05T20:19:41+00:00 |
| `experimental_notes/THE_STANDING_GOAL.md` | `6980adfb2753574d` | 5681 | 2026-12-05T20:14:39+00:00 |
| `.claude/CLAUDE.md` | `3413109b24b0ba09` | 168645 | 2026-12-05T20:34:39+00:00 |
| `<batch source set>` | `c5cdd1f8fbf82d51` | 49 | derived from git status at build time |

**THE LAST ROW IS NOT A FILE AND IT IS THE IMPORTANT ONE.** `<batch source set>` is a
digest over all 49 changed SOURCE paths of this batch, derived from
`git status --porcelain` with generated paths excluded by name. If ANY of them
changes between this brief being frozen and the round dispatching, the dispatcher
REFUSES. **This brief is therefore its own test of the mechanism it asks you to
attack**, and if you are reading it, the mechanism allowed the dispatch.

## THE REVISION BOUNDARY

HEAD is `31490832 Clear 26 suite failures, and record the joint round that refuted my own claim`; the working tree carries 58 modified or untracked paths.
Everything here is WORKING-TREE state, so a figure true of the tree is in most
cases NOT true of HEAD. **5 guard files in this batch are UNTRACKED**, so no commit
can be said to have been verified by them.

## WHY THIS ROUND EXISTS, AND WHY IT IS A RE-FREEZE

The founder caught a sequencing failure. His words, 2026-12-05: *"And I'm sure we
have discussed that a panel should run after every agreed batch of work (in this
case the 7 fixes), and not in the middle of or before it, as this is clearly just
common sense"*. He was right, and it was on record: *"after every meaningful batch
of work, you should always run your fixes by a free panel to check them"*,
2026-11-21.

**MEASURED.** The first version of this brief was frozen at 18:44:17 and the
batch's last finding landed at 19:02:11 -- 1074 s of FIND work after the freeze, which is about 18 minutes, with 5 of 9 findings absent from it. The canonical tree was also edited
at about 69 and about 78 per cent of the way through a previous round, which that round's
own harness detected and only printed.

His instruction: *"we don't just keep the rounds findings, we feed everything that
we have found into this new panel round and see if anything changes, given this
framing."* That is what this is.

## THE FRAMING HE SET, AND IT IS NOT A FREEZE ON FINDING

His words: *"a 'freeze' could imply that we overlook essential fixes that are likely
to impact on the interpretability and ability for b20 and our subsequent runway
items to run and complete cleanly. What a 'freeze' therefore implies is clearly
anything that falls outside of those bounds. In that case these other issues are
simply recorded and given their own ticket in the ticket store."*

So: **detection never stops; only the WORK QUEUE is bounded.** FIND and RECORD
always, WORK only in turn.

## ★ CLAIM 0 -- THE BOUND ITSELF. ATTACK THIS FIRST; HE ASKED FOR IT EXPLICITLY

- **C1, the churn bound.** A finding joins the current batch only if discovered
  BEFORE that batch's brief was frozen. Later findings are recorded, ticketed, and
  are candidates for the NEXT batch. Mechanised at
  `bench/confer_maths_panel_2026-09-05.py:stale_stamps` and `batch_source_digest`.
  Escape: `PANEL_STALE_OK=1`.
- **C2, the rigour guard.** A finding that would make the run or a runway item
  invalid, unsafe or uninterpretable REOPENS the batch: re-freeze, re-run.

**WHY A DIGEST AND NOT A SEVERITY.** Every term of the previously written bound is
one I judge myself -- whether a defect makes the run invalid, whether severity is
CRITICAL, whether it blocks the run. A bound whose every input the bounded party
controls is not a bound. A digest is a fact about the filesystem.

**WHAT I ALREADY KNOW IS WEAK, so do not spend a pass rediscovering it.**
1. z3 returns `sat` for a suppressed essential fix under C1 alone and `unsat` under
   C1 and C2 together. **That result is near-tautological**: the bad state says
   every batch froze before the discovery and C2 says one froze after, a direct
   contradiction. The real question is whether C2 is REACHABLE in practice, and no
   solver closes it.
2. C1's first version covered only artefacts a brief HAPPENS to name -- 16 of 48
   changed source paths, and the 32 it missed included the 2 files whose edits
   caused the error it was built for. The batch row closes that; **tell me if it
   does not.**
3. Its P-PASS found a false negative in the PERMISSIVE direction: a brief with the
   stamp heading and no parsable row read as CLEAN. Closed. Every synthetic case had
   passed, because the fixtures used the format the regex expects.

**FALSIFY BY:** a route that defeats C1 without `PANEL_STALE_OK`; a case where C1
refuses legitimate work (a false refusal makes it the first thing a future session
switches off); or a demonstration that C2 cannot be reached when it should be.

## THE 7 FIXES

Each is stated with its claim and its falsifier in
`experimental_notes/Fixes_Outstanding_2026-12-01.md`, which is in the sandbox. Read
it there. In brief: 1 an entry raised during a freeze; 2 a gate refusing for a
reason no longer true; 3 19 advisory sections with no verdict; 4 28 entries awaiting
a ruling not owed; 5 half a live gate's refusals wrong; 6 a 37619-byte scope
predicate nothing called; 7 the commit board unable to resume from a failure.

**FIX 7 IS NO LONGER FULLY CERTIFIED AND THAT IS THE MOST IMPORTANT LINE IN THIS
SECTION.** Both seats of the previous round found that a resume by chunk INDEX
skips unverified files when the chunk size changed between pause and resume. I
verified it independently before accepting it: z3 `unsat` for the size-translated
index and `sat` for index reuse; enumeration 0 against 104430 over 1..60 cubed;
**and Wolfram Language as the second falsifier, 0 against 12615 over 1..30 cubed,
agreeing exactly with a Python enumeration over the same range** (Wolfram-derived
values computed with Wolfram Language, Wolfram Research). Live: paused at chunk 9
of size 6 and resumed at the default 12 starts at file 96 when 48 was the first
unverified -- 48 files skipped. The runner's own low-headroom advice TELLS the
operator to lower the chunk size, so this is reachable by following the tool.

## EVERYTHING ELSE FOUND, WITH ITS TICKET

**From the joint round, all filed `frx` because they are fixes to MY fixes:**

- `frx:844f741ac86e` the spend tripwire's REFUSAL routes a paid call onto an
  unprotected subprocess -- CRITICAL, blocks the run. The tripwire raises, the
  runner's `except Exception` falls back to `codex exec`, a separate process the
  in-process tripwire cannot see. **The safety device causes the bypass.**
- `frx:7eeae8effc55` the spend gate reads 6 proxy variable names; the client reads
  `getproxies()`, which lower-cases any `*_proxy` name and on macOS reads the system
  configuration -- CRITICAL. Found independently by BOTH seats.
- `frx:5869d6f5e92e` a resume by chunk index skips files when the size changed --
  CRITICAL, blocks the run.
- `frx:9bd1603ededd` `CDSFL_SWEEP_OK` read as `bool(strip())`, so `=0` and `=no`
  authorise an unpaused sweep -- CRITICAL. Found by neither seat in the BLIND round
  and by both in the JOINT one, which is the argument for joint rounds.
- `frx:da37f3a04420` the board lock keys on `--git-dir`, which is per-worktree.

**Found during this batch and omitted from the first brief:**

- **Rule 30 gates though excluded.** The note-lint ratchet counts findings the
  linter itself declares non-enforced: the gate counted 4 on one note where
  `blocking()` returns 0. 4 notes would have refused the pre-run board. Fixed by
  defining 3 terms in `docs/GLOSSARY.md` -- the route the linter's own comment
  names -- and rewording 2 phrases that are ordinary English rather than
  mechanisms. Mutation-verified: reverting the glossary turns 4 notes red,
  reverting the rewords turns 1 red, reverting both turns 4 red, and the fixed tree
  is 0. **My predicted counts were wrong on one of the three and the harness said
  so.**
- `pf:43f38e65784b` the FFAFP gate demanded FOLLOW and P-PASS for a file another
  gate had REFUSED, which therefore never existed. A refused command can owe
  neither.
- `qs:80f9e2005c55` what a chunked resume saves is measured in FILES, never in
  minutes; chunks are equal in file count and not in runtime.
- `wr:3222eed3b858` 7 of 8 guard files built this session are not declared on the
  commit board, so a green pre-run board would execute none of this batch's
  repairs -- CRITICAL, blocks the run.
- **The suite record is 12 days stale**, from a commit of 2026-11-23, and the panel
  dispatcher reasons from it. It is harmless while 0 seats are paid and it means the
  suite's current state is UNKNOWN rather than known-bad.
- **Fix 5's class is still live.** The best-practice gate refused a command whose
  only offence was PROSE about the run, in a heredoc writing a task-list amendment.
  That is the same class fix 5 claimed to address, so fix 5 is at best partial. The
  predicate was NOT weakened; the work was routed through a file and the refusal
  recorded.
- **A figure in the project instruction file is stale.** It states that 7 of 10
  commits landed with no useful panel round. Re-running its own producer today gives
  **0 of 10**, and I am not typing its interval -- run the producer named in the table
above. My argument for escalating the
  commit-time panel check to a refusal rested on the stale figure and is withdrawn.
- **The source advisory mis-models the cycle it bounds**, writing FFAFP as
  *"Find -> Fix -> Analyse -> P-Pass -> Fix"* -- wrong order, and FOLLOW omitted
  entirely. Its bounds still hold. Checked against the source at
  `/Users/georgejackson/Developer_Projects/Responses/`, OUTSIDE the repository,
  which is why earlier passes assessed only their own summaries.
- **An attribution in the task list was false and he caught it.** Entry B291 claimed
  a ruling of his on a drafted module. He endorsed the POLICY -- *"This seems like a
  sensible policy"* -- and never ruled on the MECHANISM; the decision to withhold it
  was mine, recorded as his. Amended inline. This is the recorded class `a question
  is not a ruling`, measured 2026-11-08 at 9 of 30, repeated.

## ★ THE TRIAGE ASK, WHICH IS WHAT "A CONCLUSIVE END" ACTUALLY REQUIRES

**19 tickets are OPEN and declare they block the run.** His own standard for which
of them matter, filed as `stm:238986130875` and in his words: *"does this negatively
impact this goal, does it prevent the project from completing experiments
successfully and are the results generated by any given experiment likely to remain
reliable, meaningful and useful? If an issue prevents any of this, then yes it
should be fixed, if not"* -- and he is explicit that this *"does not require
'perfection', or the closing of every minor, low severity item."*

**TRIAGE THOSE 19 AGAINST HIS PREDICATE.** List them with `python3
scripts/register.py`. For each, say BLOCKS or DOES NOT BLOCK with the reason, and
where it does not, say so plainly -- a ticket that declares it blocks and does not
is the thing standing between this project and its own experiment.

**2 OF THE 19 MAY ALREADY BE ANSWERED BY THE BOUND ABOVE**, and I am not closing
them myself because a proposal is a hypothesis until tested: `stm:238986130875`
asks for attention focused on blocking and high-severity items, which is C2's
predicate; `frx:6db8a4ca674c` asks for *"a 'termination condition', once again given
industry best practice"*, which is what C1's batch boundary is. **Tell me whether
that is true or whether I am flattering my own work.**

## WHAT I MOST WANT BROKEN, in order

1. **The spend routes.** A 3rd route to a paid host, or either known route surviving.
   The only item here with an irreversible consequence.
2. **C1 and C2.** A defeat without the escape, or a false refusal.
3. **The resume position.** Any input where the resolver returns an index that skips
   a chunk that never ran.
4. **The triage of the 19.** Anything I have mis-classified in the direction that
   lets the run proceed when it should not.
5. **Any count here.** Every one is reproducible from a named producer.

## THE MATHEMATICAL INSTRUMENT YOU MUST USE

Every quantitative claim needs a tool invocation, cross-verified on 2 INDEPENDENT
routes -- different independence classes, not one function called twice. SymPy or z3
for symbolic and constraint claims, SciPy with statsmodels or NumPy with mpmath for
statistical ones. **Wolfram only ever as the SECOND falsifier** against open-source
output, never primary, and a Wolfram call that returns its input unevaluated has
verified NOTHING -- that happened here today and the retry is what produced a
result. Any proportion carries an interval, computed and never typed. **A proportion
over a CENSUS carries no interval**, because a census has no sampling frame.

## RUN THINGS. DO NOT DESCRIBE THEM.

A test asserting on the SOURCE TEXT of a module asserts only that the module
describes itself consistently. Where both forms exist as live code, CALL them and
compare outputs. **Today's own evidence:** a guard comparing 2 tuples for equality
passed while the gate and the shell read the same value differently, and 3 of my own
predictions were wrong while every instrument was right.

## REQUIRED: A FIX, TESTED, AND DELIVERED AS A FILE

- Write the **fix** into the sandbox tree at its **real path**; prose and scratch
  space are destroyed at teardown.
- Write a runnable **falsifier**, EXECUTE it, quote its output, and show it RED
  before and GREEN after.
- Say what would **refute** your own answer.
- **Do not invoke the test runner across the suite or the board directory.** Name
  specific files. His machine has 8 logical cores and 8 GiB, the measured heavy-work
  budget is 1 concurrent process, and a monolithic run is refused by a wired gate.
- **Distinguish a sandbox artefact from a real failure.** The sandbox has no `.git`
  and its hook copies are not hard-linked to the live ones; the previous round's
  seats correctly identified several failures as artefacts.

## COMPOSABILITY, IN THE FOUNDER'S DEMONSTRATED SENSE

His definition, 2026-10-02: composing 2 solutions is justified only where the pair
demonstrably provides a better, more robust or more efficient solution than either
alone, and where a single fix outperforms a composed one the single fix is
preferred. **C1 and C2 are offered AS a composition and the measurement for it is
the safety property only** -- C1 alone admits suppression, the pair does not. I have
NO measurement of their cost and make no claim about it. If you propose composing
your fix with mine, measure that the pair dominates either alone on a named
property.

## TERMINATION CRITERION

Stop when 2 consecutive passes produce no new above-threshold finding, or at 5
passes, whichever comes first. A finding is above threshold if missing it could let
a paid host be billed while a gate believes spend impossible, let a resume skip a
chunk that never ran, let a green board certify work it never executed, let the
bounded run launch unintentionally, or take a decision that belongs to the founder.
Do not nitpick style. **Diminishing returns is this project's own criterion and the
bound above is the point of this round: terminate rather than generate findings for
their own sake.**

## OUTPUT CONTRACT

1. **A VERDICT ON CLAIM 0**, the bound, as CONFIRMED, REFUTED or UNDECIDED. This is
   the one he asked for by name.
2. **A VERDICT per fix**, 1 through 7, with the evidence that decided it.
3. **A TRIAGE of the 19 blocking tickets** against his predicate, each BLOCKS or
   DOES NOT BLOCK with a reason.
4. **YOUR STRONGEST FALSIFICATION**, reproduced by execution, with command and
   output.
5. **DISAGREEMENT IS PRESERVED, NOT SMOOTHED.** No compelled convergence. Where you
   disagree with the other seat or with me, say so and say on what evidence.
6. **TRIAGE EVERY FINDING YOU RAISE** using the literal marker named in your system
   prompt.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 24 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_the_seven_fixes_2026-12-05) -->

# Seat verdict: the 7 fixes, the C1/C2 bound, and the 19 blocking tickets

I covered the bound (C1), fix 7, part of the spend and sweep routes, and the ticket triage. I did not examine fixes 1–6 and give no verdict on them. I made no z3 or Wolfram calls: every claim below was settled by running the real code, and no maths result depends on it.

## 1. Claim 0, the bound: REFUTED as built. A fix is in the tree.

C1 is defeated in four ways, none of which need `PANEL_STALE_OK`. I ran the real `bench/confer_maths_panel_2026-09-05.py` against a throwaway git repo.

- **A. No code writes the batch row.** `grep -rl "batch source set"` across the sandbox finds only the module that *reads* the row, this brief and one other brief. `stamp_brief_at_dispatch` → `insert_stamp` → `stamp_block` writes named artefacts only. The refusal's own fix-it advice ("delete the table and re-run; the stamper rebuilds it") therefore rebuilds the table *without* the batch row. C1 goes back to the old version that covered 16 of 48 paths, and nothing says so.
- **B. New untracked directories hide their contents.** `git status --porcelain` with the default untracked mode reports a new directory as a single `dir/` entry, which is not a file and is hashed as a constant `ABSENT`. Editing a file inside it does not move the digest.
- **C. Renames hide edits.** `line[3:]` reads a rename as the literal text `old -> new`, which is also hashed as `ABSENT`. Editing the renamed file does not move the digest.
- **D. An unstamped brief is never checked, and this is the main defect.** `main()` stamps at dispatch and calls `stale_stamps` on the next line, so it compares the tree with itself. Any brief not stamped by hand beforehand always passes. That is exactly the recorded failure: brief text frozen at 18:44:17, work continuing until 19:02:11, dispatch later.

**Before the fix** (`python3 /tmp/p6/f1.py $PWD`, original module):
```
A: production stamp carries batch row: False
B: untracked-dir edit  before ('85f178bc92529223', 1) after ('85f178bc92529223', 1)
C: renamed-file edit  before ('ba91ed8e42b7eb3c', 2) after ('ba91ed8e42b7eb3c', 2)
FALSIFIED 3
```

**After the fix**, the same script:
```
B: ... before ('4176df050bcd9283', 1) after ('6a14bee963afa600', 1)
C: ... before ('43e56e58aea99144', 3) after ('6a72dae055900245', 3)
FALSIFIED 1
```
The remaining failure (A) is a sandbox artefact: there is no `.git`, so the batch row cannot be derived. In a real git repo A passes: `bench/tests/test_c1_sees_the_whole_batch_2026-12-05.py` gives **5 passed**, and `test_exp43_fixes.py -k stale` gives 3 passed.

**The fix**, in `bench/confer_maths_panel_2026-09-05.py`:
- **`_batch_source_paths()`** runs `git status --porcelain=v1 -z --untracked-files=all`, and a rename contributes both its new and its old path. This closes B and C.
- **`with_batch_row()`** is wired into `stamp_brief_at_dispatch`, so the production stamp now writes the row. This closes A.
- **`unstamped_brief_outrun()`** is called in `main()` before stamping. It refuses with exit code 8 when any batch source file is newer than an unstamped brief. This closes D.
  - Cost: a no-op `touch` can cause a false *refusal*, never a false pass, and re-saving the brief clears it.
  - A brief written after the work passes, which the 5th test checks.
- **`PANEL_STALE_OK` now has to equal exactly `"1"`.** It used to be read as `bool(strip())`, so `=0` bypassed the refusal. That is the same defect class as `frx:9bd1603ededd`.

**Known cost of the fix:** a brief stamped under the old digest while it had untracked directories will be refused once and must be re-frozen.

**C2 cannot be reached by any code I found.** Nothing in the dispatcher reopens a batch. C2 is a written rule that depends entirely on the orchestrator's own judgement. The z3 `unsat` result shows the rule cannot suppress a finding *given a correct label*, but nothing produces the label. "The judgement half can only widen scope" holds only if that judgement is ever applied, and nothing makes it happen.

**What would refute my verdict:** a caller outside the sandbox that pre-stamps every brief with the batch row at the moment it is frozen. I found none.

## 2. Fix verdicts

- **Fix 7: still REFUTED on the failure-log route.** `resume_point` returns `min(failures(faillog))`, a chunk *index* recorded at the old chunk size, and `chunked_suite` applies it at the current `CHUNK`. The gate-ledger route is correct, because a guard *name* is mapped with `chunk_of` at the current size. `frx:5869d6f5e92e` is still open in the code. **The remedy:** record the first failing file (or the size it ran at) in the failure log and translate it to an index at resume time. Not written this round.
- **`frx:9bd1603ededd`: still live.** `scripts/chunked_suite_2026-11-30.py:675` still reads `bool(os.environ.get("CDSFL_SWEEP_OK","").strip())`, so `=0` still counts as a deliberate sweep.
- **Fixes 1–6: UNDECIDED.** I did not examine them.

## 3. Triage of the blocking tickets

**I could not reproduce "19".** Taking the latest record per ticket id, 27 OPEN tickets carry a "blocks B20/the run" note (24 with the prefix "blocks B20"). Three tickets the brief calls CRITICAL carry no such note: `7eeae8effc55`, `9bd1603ededd` and `da37f3a04420`. So the ticket store's "blocks the run" field misses at least one ticket that does block (`7eeae8effc55`). I judged by title and verbatim text against his predicate.

**BLOCKS:**
- `844f741ac86e`: the spend refusal falls back to `codex exec`, so a paid host could be billed. The consequence is irreversible.
- `7eeae8effc55`: the proxy-name mismatch is the same consequence, and the ticket is missing its blocks note.
- `573681c2b46f` and `656ef00432e2`: the discrimination control and the falsifiers do not discriminate, so the run's verdicts would be neither reliable nor meaningful.
- `443708a9e91e`: seat deaths caused by a parse fault are recorded against the model, which corrupts per-model results.
- `5869d6f5e92e` and `3222eed3b858`: a green board would certify files or repairs it never ran. This blocks only to the extent that the board certifies the code B20 runs.

**DOES NOT BLOCK:**
- **Questions and policy, not defects:** `e85f3d2e1c13`, `238986130875`, `88539fee8736`, `b2478645c104`, `2a38e95cdf02`, `69a28f8cfe12`, `351e9634a847`, `6db8a4ca674c`.
- **Board cost or process, not run results:** `ac66be677e0e`, `aabaa8de397f`, `2f265b37f9e9`, `da37f3a04420`, `9bd1603ededd` (fix it anyway; it is one line).
- **Documentation and records:** `46e0aa767303`, `db5522fadeee`, `0eccb75a45d9`, `ad3613c48504`, `c9248d25a526`, `7bdeb95313ab`.
- **Says so in its own title:** `1e07987d7a21` ("a working route was reported as a blocker").
- **Stale:** `9be82a378981` (expired OAuth). The seats in this round are alive.
- **Not on the B20 path, as far as I can tell:** `3599a74cc1aa` (human-in-the-loop interaction spec, unless B20 is the orchestrator experiment) and `7c3d56dab841`. I am least sure of these two.

**Are the 2 tickets answered by the bound?** No for `6db8a4ca674c`. C1 bounds the scope of one panel round; it does not terminate the backlog, and B290 measures arrivals not slowing down. `238986130875` is answered only as far as C2 is, and C2 is his predicate restated in words, not built.

## 4. Strongest falsification

C1's check (route D above): the stamp is written at dispatch and compared on the next line, so a brief the tree has outrun passes whenever it was not stamped by hand. Together with routes A–C, this is the falsifier and the before/after output in section 1.

## WHERE I DISAGREE

- **With the brief's claim that the batch row "closes" the 32 missed paths.** No producer writes the row (A), and the row is blind to untracked directories and renames (B, C).
- **With the claim that C1 is "a fact about the filesystem the bounded party cannot inflate".** It binds only if the bounded party chooses to stamp at the moment of freezing (D). After my fix, the brief's own mtime serves as that freeze time.
- **With "C1 + C2 does not suppress".** That is true of the rule and says nothing about the system, because nothing ever executes C2.
- **With the ticket store's count of 19 blocking tickets.** I measured 27 tagged, and an untagged ticket that does block.

TRIAGE | C1 vacuous for unstamped briefs (stamp-then-compare) | severity=CRITICAL | escalate=NONE | why=stale_stamps compares the tree with itself on any brief not pre-stamped; fixed via unstamped_brief_outrun
TRIAGE | No producer writes the batch source row | severity=CRITICAL | escalate=NONE | why=insert_stamp omits it, so re-freeze reverts C1 to named artefacts; fixed via with_batch_row
TRIAGE | batch digest blind to untracked dirs and renames | severity=CRITICAL | escalate=NONE | why=porcelain line[3:] hashes dir/ and 'a -> b' as constant ABSENT; fixed with -z -uall
TRIAGE | PANEL_STALE_OK=0 bypasses C1 | severity=NON_CRITICAL | escalate=NONE | why=same falsy-value class as SWEEP_OK; now requires exactly "1"
TRIAGE | C2 has no executing mechanism | severity=NON_CRITICAL | escalate=NONE | why=no code reopens a batch, so the z3 safety result does not transfer to the system
TRIAGE | Fix 7 faillog route still resumes by stale chunk index | severity=CRITICAL | escalate=NONE | why=resume_point returns min recorded index applied at the current CHUNK, so frx:5869 is still live
TRIAGE | CDSFL_SWEEP_OK still bool(strip()) | severity=NON_CRITICAL | escalate=NONE | why=line 675 unchanged; =0 authorises an unpaused sweep; board process, not run results
TRIAGE | Blocking-ticket set mis-tagged (27 tagged, proxy ticket untagged) | severity=CRITICAL | escalate=NONE | why=frx:7eeae8effc55 lacks a blocks-B20 note, so a spend defect can drop out of the blocking set

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 22 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_the_seven_fixes_2026-12-05) -->

# Seat reply: the bound, the 7 fixes, the 19 tickets

## 1. Verdict on Claim 0 (the bound): REFUTED as mechanised; repaired in the sandbox

The rule (C1 plus C2) is sound. The mechanism was not: three routes passed C1 without `PANEL_STALE_OK`, each reproduced by calling the live functions against a real git repository.

- **The batch row had a reader and no writer.** `stale_stamps` compares `<batch source set>`, but nothing in the tree produces it; `scripts/stamp_the_brief_artefacts_2026-11-06.py` never mentions it. The refusal's own advice ("delete the table and re-run; the stamper rebuilds it") therefore yields a table with no batch row. C1 then covers named artefacts only, which is the 16-of-48 state the row was added to close. This answers your "tell me if it does not": it does not.
- **A table with no batch row read as CLEAN** on a dirty tree. It is the same permissive false negative as your weak point 3, one level up.
- **Edits inside an untracked directory, or to a staged rename, were invisible.** `git status --porcelain` prints `?? newdir/` and `R  old -> new`; neither is a file, so both were hashed as `ABSENT` and the digest did not move when the contents changed.
- **No test called `stale_stamps` or `batch_source_digest`.** The only hit in `bench/tests` is an unrelated method name in `test_exp43_fixes.py`.

**Fix, at the real path** `bench/confer_maths_panel_2026-09-05.py` (now `2094459ae50513e4`):
- `batch_source_digest` runs `git status --porcelain -z --untracked-files=all --no-renames`.
- New `add_batch_row` and `freeze_batch_row`, called in `main()` straight after `stamp_brief_at_dispatch`, write the row; a brief naming no artefact gets a one-row table.
- `stale_stamps` reports a missing batch row as stale whenever the tree is dirty.

**Falsifier:** `bench/tests/test_the_churn_bound_covers_the_batch_2026-12-05.py`. I restored the original bytes (sha confirmed `70a6163635cf0fc9`) for the BEFORE run:

```
== BEFORE ==  5 failed, 1 passed
FAILED ...::test_a_file_inside_an_untracked_directory_moves_the_digest
FAILED ...::test_a_renamed_file_moves_the_digest_when_edited
FAILED ...::test_the_refreeze_the_refusal_advises_keeps_the_batch_row
FAILED ...::test_a_brief_naming_no_artefact_is_still_frozen
FAILED ...::test_a_table_with_no_batch_row_is_not_clean_on_a_dirty_tree
== AFTER ==   6 passed
```

The sixth test guards against a false refusal on a clean tree. `test_both_brief_builders_stamp_2026-11-08.py` and `test_confer_verification.py` still pass (21 passed).

**Consequences you should know before applying it:**
- The new flags change the path set, so this brief's own row (`c5cdd1f8fbf82d51`, 49) will probably no longer match and the next dispatch will need a re-freeze.
- A brief frozen on a dirty tree and dispatched after the batch is committed is refused as `COULD NOT BE DERIVED`; a clean tree and a git failure are conflated. I left this alone: it fails closed, but it is a false-refusal candidate.
- If the stamper raises on a dirty tree, dispatch is now refused, where the earlier decision was "dispatch anyway".

**C2 is UNDECIDED.** I found no code path that implements it; its only trigger is the bounded party's own judgement. Nothing mechanical reopens a batch.

**What would refute me:** a producer of the batch row outside the `*.py` files I grepped (for example, an ad hoc script not in the sandbox), or a git version where these flags behave differently (tested on 2.50.1).

## 2. Verdict per fix

Only fix 7 was executed. I did not test fixes 1–6 or the spend routes, so I certify none of them.

| Fix | Verdict | Evidence |
|---|---|---|
| 1 entry raised during a freeze | UNDECIDED | not examined |
| 2 gate refusing for a stale reason | UNDECIDED | not examined |
| 3 19 advisory sections without verdict | UNDECIDED | not examined |
| 4 28 entries awaiting a ruling not owed | UNDECIDED | not examined |
| 5 half a live gate's refusals wrong | PARTIAL, on your evidence only | your own report of the heredoc prose refusal; I did not reproduce it |
| 6 scope predicate nothing called | UNDECIDED | not examined |
| 7 commit board resume | REFUTED as shipped; failure-log route repaired | below |

**Fix 7.** I reproduced your figure by calling `resume_point`:

```
resume at --chunk 6:  chunk 9 -> first file index 48; skipped = 0
resume at --chunk 12: chunk 9 -> first file index 96; skipped = 48
```

The writer already stamps `chunk=<size>` into each run marker and nothing read it. The fix in `scripts/cy_resume_2026-12-01.py` (now `cccacd68e79a44a2`) adds `last_run_chunk_size` and `translate_chunk`, and `resume_point` uses them.

Derivation: chunk `idx` at size `was` starts at file `f = (idx-1)*was`. The chunk at size `now` containing `f` is `f // now + 1`, which starts at `(f // now)*now ≤ f`, so nothing at or after `f` is skipped, and the overlap is under one chunk.

- z3: translated index skips or overlaps by a chunk or more, `unsat`; index reuse skips, `sat`.
- Python enumeration over 1..30 cubed: reuse skips 12615, translated skips 0.
- Wolfram Language (local engine, second falsifier): `{12615, 0}`, agreeing exactly.

Falsifier `bench/tests/test_a_resume_index_survives_a_chunk_size_change_2026-12-05.py`: BEFORE 3 failed, 1 passed; AFTER 4 passed.

Two failures in `test_cy_is_mechanical_2026-12-01.py` (`test_it_is_ONE_FILE_with_the_repository`, `test_the_repository_copy_IS_TRACKED_BY_GIT`) occur identically on the original bytes. They are sandbox artefacts (no `.git`, no hard link).

Residuals, not fixed:
- A failure log with no marker has no recorded size; the index is reused and the reason string now says so.
- A changed file population between pause and resume is not handled.
- The gate-ledger route translates by guard name and was already size-independent.

## 3. Triage of the blocking tickets

The store holds 20 live tickets with `blocks` set: 19 naming B20 and 1 naming BR2. These verdicts come from each ticket's title and its recorded blocking reason; I did not open the underlying code for any of them except the last two.

| Ticket | Verdict | Reason |
|---|---|---|
| `fr:3599a74cc1aa` human-in-the-loop interaction spec | DOES NOT BLOCK | Its own note says "milestone-relative"; a missing spec does not make results unreliable unless the dry-run arm exercises a human step. |
| `pf:573681c2b46f` discrimination control 100% INDETERMINATE | BLOCKS | A control that measures nothing makes per-finding outcomes uninterpretable. |
| `pf:656ef00432e2` 11 of 15 falsifiers identical when target replaced | BLOCKS | Same predicate: verdicts that do not depend on the target are not reliable results. |
| `qs:e85f3d2e1c13` may the state gate stop a run | BLOCKS | It decides whether the run terminates cleanly. Worded as a question; it is the assistant's to settle unless it changes how CDSFL works. |
| `pf:7c3d56dab841` 1 of 4 built items reaches no caller | BLOCKS if that item is on the run's path | I did not check which item; verify before launch. |
| `pf:46e0aa767303` protocol name is a paraphrase | DOES NOT BLOCK | Naming and anchoring; no effect on execution or results. |
| `pf:1e07987d7a21` 900 s operation bounded at 100 | BLOCKS until the timeout is confirmed fixed | An unanswered CLI seat makes that arm uninterpretable. |
| `stm:238986130875` focus on blocking items only | DOES NOT BLOCK | It is a standing policy, not a defect. See section 5 on whether C2 answers it. |
| `frx:6db8a4ca674c` termination condition | DOES NOT BLOCK the run itself | C1 partly answers it; see section 5. |
| `pf:88539fee8736` `workable()` counts questions as work | BLOCKS | A work count that never reaches zero prevents termination. |
| `pf:b2478645c104` on-path sets differ, 2 against 15 | BLOCKS | Two surfaces disagreeing on what is on the path is how a needed item is lost. |
| `fr:a3882e39c6b1` Stage 0 severity protocols (blocks BR2) | DOES NOT BLOCK B20 | It names a different milestone. |
| `pf:0eccb75a45d9` 4 advisories assessed | DOES NOT BLOCK | Self-rated NON_CRITICAL; its undeclared-guards half duplicates `wr:3222eed3b858`. |
| `pf:aabaa8de397f` 2 guards ran the same 306 s producer | BLOCKS only if the board still refuses on it | Run the board to decide; I did not. |
| `pf:69a28f8cfe12` second termination mechanism has decided nothing | DOES NOT BLOCK | An inert mechanism costs nothing during the run; it is an additive-standard defect to ticket. |
| `pf:2a38e95cdf02` 8 of 15 blockers carry no task reference | DOES NOT BLOCK | Bookkeeping reachability; this triage is itself the reach. |
| `stm:c9248d25a526` guard corpus rotated | DOES NOT BLOCK unless it still hard-fails the board | Self-rated NON_CRITICAL. |
| `wr:3222eed3b858` 7 of 8 guards not on the board | BLOCKS | A green board would certify work it never executed. My two new guard files are also undeclared and add to this count. |
| `frx:844f741ac86e` tripwire refusal routes to `codex exec` | BLOCKS | Paid spend while a gate believes it impossible; irreversible. I did not re-execute it. |
| `frx:5869d6f5e92e` resume by index skips files | BLOCKS until the fix above is applied in the live tree | Reproduced and repaired here for the failure-log route. |

**Mis-classified in the permissive direction:** `frx:7eeae8effc55` (proxy variable names) and `frx:9bd1603ededd` (`CDSFL_SWEEP_OK=0` authorises a sweep) are OPEN, CRITICAL, and have an empty `blocks` field. On your own description both meet the predicate: the first is a paid-spend route, the second lets the bounded run launch unintentionally. They should carry `blocks=B20`. Nine BLOCKS verdicts plus these two gives 11 genuinely blocking, not 19.

## 4. Strongest falsification

The batch row has no producer, so following C1's printed re-freeze instruction silently narrows C1 to named artefacts. Command:

```
python3 -m pytest bench/tests/test_the_churn_bound_covers_the_batch_2026-12-05.py -q -p no:cacheprovider
```

Output on the original bytes: `5 failed, 1 passed`; on the fixed file: `6 passed`.

## WHERE I DISAGREE

- **With "if you are reading it, the mechanism allowed the dispatch".** That shows only that a hand-inserted row matched. The mechanism could not have produced that row itself, and it would have dropped it on the first re-freeze.
- **With "a digest is a fact about the filesystem" as the whole argument.** The digest proves the tree has not moved since stamping. It does not prove the brief's prose describes the tree; deleting the table re-stamps stale prose with no escape variable. That is a deliberate act equivalent to `PANEL_STALE_OK`, and it is unlogged.
- **With C1 as the answer to `frx:6db8a4ca674c`.** C1 bounds when a panel may run. It does not terminate the find-fix cycle, and C2, the half that would, has no mechanism. Closing that ticket on C1 would be flattering the work. `stm:238986130875` is likewise not answered by C2 while C2 is prose.
- **With the count of 19.** The store shows 20 live tickets with `blocks` set, and two critical ones that should be in the set are not.
- **With my own scope.** I did not attack the spend routes, which you ranked first. That is a shortfall of this seat, and the two spend tickets remain unverified by me.

TRIAGE | Batch row has no producer; re-freeze drops it | severity=CRITICAL | escalate=NONE | why=C1 silently narrows to named artefacts when the tool's own re-freeze advice is followed; fixed and tested in sandbox
TRIAGE | Table without batch row read as clean | severity=CRITICAL | escalate=NONE | why=permissive false negative on a dirty tree lets post-freeze work pass the bound; fixed and tested
TRIAGE | Untracked directories and renames invisible to batch digest | severity=CRITICAL | escalate=NONE | why=edits to files in a new directory or a renamed file do not move the digest; fixed with three git flags and tested
TRIAGE | No test executed stale_stamps or batch_source_digest | severity=NON_CRITICAL | escalate=NONE | why=an untested gate is how the three defects above shipped; new guard file now calls both
TRIAGE | Resume index reused across chunk sizes (frx:5869d6f5e92e) | severity=CRITICAL | escalate=NONE | why=48 files skipped in the measured case; translation fix derived, z3 and Wolfram checked, tested red then green
TRIAGE | Failure log without marker still reuses the index | severity=NON_CRITICAL | escalate=NONE | why=legacy logs carry no size so translation is impossible; reason string now warns, behaviour unchanged
TRIAGE | C2 has no mechanism | severity=NON_CRITICAL | escalate=NONE | why=reopening a batch rests wholly on the bounded party's judgement; hesitated over CRITICAL but a missed reopen costs a round, not a fix
TRIAGE | Two critical frx tickets lack blocks=B20 | severity=CRITICAL | escalate=NONE | why=proxy-name spend route and CDSFL_SWEEP_OK=0 both meet the founder's predicate yet are outside the blocking set
TRIAGE | Clean tree and git failure conflated in batch digest | severity=NON_CRITICAL | escalate=NONE | why=a brief frozen dirty then committed is refused as underivable; fails closed but is a false-refusal candidate
TRIAGE | Two new guard files not declared on the commit board | severity=NON_CRITICAL | escalate=NONE | why=adds to wr:3222eed3b858; they must be declared or a green board will not execute them
TRIAGE | Spend routes not examined by this seat | severity=NON_CRITICAL | escalate=NONE | why=the first-ranked ask was not attacked here, so frx:844f741ac86e and frx:7eeae8effc55 stay unverified by me

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_the_seven_fixes_2026-12-05/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
