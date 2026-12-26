# Fixes that unblock B20: the joint round where every deliverable was code

Record written 2026-12-06T01:24:29+00:00.

**This is the seats' own output, reproduced in full.** The Personalisation directive requires external review output preserved *"in full and in unfiltered format"* and says *"Never summarise in place of the full output"*. Any summary elsewhere is downstream of this file, not a substitute for it.



## Seats and cost

2 seat(s): `cc2`, `fable`. **0 paid dispatches**, enforced by `PANEL_ONLY=cc2,fable`.

## The brief, as dispatched

<!-- verbatim-begin: the brief as dispatched -->

# JOINT ROUND: FIXES THAT UNBLOCK B20. EVERY DELIVERABLE IS CODE.


## ARTEFACT STAMPS AT DISPATCH

Each seat's copy is a photograph taken when its sandbox was staged. These
are the sha256 digests and modification times of every artefact this brief
names, AS DISPATCHED. If an artefact has changed since, a seat's reading of
it was correct against the state below and must not be read as an error
against a later state. Recompute with `sha256sum <path>` to compare.

| artefact | sha256 (first 16) | bytes | modified (UTC) |
|---|---|---|---|
| `scripts/chunked_suite_2026-11-30.py` | `dd290399fb64a14c` | 58422 | 2026-12-05T16:02:35+00:00 |
| `scripts/cy_resume_2026-12-01.py` | `232ec1e9941d503d` | 15549 | 2026-12-05T16:02:35+00:00 |
| `scripts/suite_record.py` | `fac925a8cb076ec4` | 23307 | 2026-12-01T08:22:52+00:00 |
| `bench/decomposed_dispatch.py` | `46c847f1f9ead5be` | 61217 | 2026-09-17T21:31:29+00:00 |
| `bench/tests/test_the_gate_failure_is_a_resume_point_2026-12-05.py` | `2446d7dd4771a56b` | 22854 | 2026-12-05T16:01:01+00:00 |
| `scripts/chunked_board_2026-11-30.py` | `99ae863cdd768555` | 11750 | 2026-12-05T16:02:35+00:00 |
| `bench/ticket_store.py` | `789f18c6a35caa80` | 120792 | 2026-12-01T09:16:34+00:00 |
| `scripts/task_list_markers.py` | `6748a1a21ae09cc2` | 64978 | 2026-11-30T01:47:04+00:00 |
| `hooks/local_resource_budget.py` | `e6a0391fa7aec454` | 18556 | 2026-12-05T23:50:41+00:00 |
| `bench/confer_maths_panel_2026-09-05.py` | `70a6163635cf0fc9` | 131591 | 2026-12-05T20:19:20+00:00 |

## WHY THIS ROUND EXISTS, AND WHAT THE LAST ONE GOT WRONG

The blind half of this round, `batch_the_seven_fixes_2026-12-05`, asked you for a TRIAGE. Its lines 191
and 201 and its output-contract item 3 demanded "BLOCKS or DOES NOT BLOCK with a
reason", and the word "fix" never appeared in connection with those tickets. Both
seats returned verdicts and 0 fixes. **That was correct behaviour against a brief
that was wrong**, and the founder has said so: *"The purpose of the panel was to
provide fixes to unblock the path to b20 as I said. You clearly set the brief up
incorrectly!"*

So: **this brief requires EXECUTABLE FIXES.** A verdict with no code is not an
answer here. If you judge a ticket does not block, say so in 1 line and spend
your effort on one that does -- but the default deliverable is a fix.

## THE BLOCKING SET WAS DERIVED, NOT INHERITED

3 parties measured it differently: the ticket store's own `blocks` field (25 live),
cc2 (7 judged BLOCKS), fable (7 unconditional + 4 conditional + 2 it says are
mis-tagged = 11). **Only 5 of 28 are unanimous.** McNemar exact p = 0.070312
(scipy binomtest identical): the 2 seats are not demonstrably different raters,
so neither count is a safe substitute. The set used here is the UNION of every
route, 28 tickets, because a ticket wrongly fixed costs work while a ticket
wrongly dropped costs the run.

**`frx:9bd1603ededd` (CDSFL_SWEEP_OK=0 authorises an unpaused sweep) is in the set
ONLY because fable named it** -- no other route carries it. That is the permissive
failure made concrete, and it is why the union governs.

Coverage of the derived set, with intervals on 2 routes:
- store `blocks=B20`: 25/28 = 0.892857, Wilson [0.728041, 0.962882]
- cc2's 7: 7/28 = 0.250000, Wilson [0.126765, 0.433557]
- fable unconditional: 7/28 = 0.250000, Wilson [0.126765, 0.433557]
- fable + conditional + mis-tagged: 13/28 = 0.464286, Wilson [0.295316, 0.641873]

20 of the 28 need a fix WRITTEN: 0.714286, Wilson [0.529407, 0.847460],
Clopper-Pearson [0.513332, 0.867763].

## ★ TIER 1 -- FIX THESE FIRST. A DEFECT HERE MAKES THE RUN INVALID, UNSAFE OR UNINTERPRETABLE

### frx:844f741ac86e -- The spend tripwire REFUSING is what moves a paid call onto an unprotected subprocess
Found by the cc2 seat in the joint round cy_and_gates_2026-12-01_joint, and NOT found by fable, so it is a single-seat finding. ChatGPT and Codex resolve openrouter first and codex_exec as fallback. When the in-process tripwire raises RuntimeError on the first route, the runner except Exception catches it and falls back to codex exec, a SEPARATE PROCESS the in-process tripwire cannot see. THE TRIPWIRE OWN REFUSAL IS WHAT MOVES THE CALL ONTO THE UNPROTECTED ROUTE, so the safety device causes the bypass. Seat evidence: a falsifier loading the real suite_record, install_paid_tripwire and experiment_11_orchestrator.dispatch returned gate rc 0 on a RED suite record with a codex_exec subprocess launched outside the tripwire; after the seat fix, rc 2 and 0 routes surviving. CONSEQUENCE FOR B20, in the seat own words: that arm is again refused on a red suite record, which reverses the reason the

Subjects: `hooks/pre-commit`, `scripts/chunked_suite_2026-11-30.py`, `scripts/cy_resume_2026-12-01.py`, `scripts/suite_record.py`

### frx:7eeae8effc55 -- The spend gate reads 6 proxy variable names; the HTTP client reads getproxies()
Converged by cc2 AND fable independently. urllib.request.getproxies(), which httpx and requests use, matches ANY variable whose lower-cased name ends _proxy, and on macOS with none set it reads the system proxy configuration. The gate checked 6 exact names, so Https_Proxy in mixed case defeated it. bench/decomposed_dispatch.py builds httpx.Client with default settings, so the real client honours both. Seat falsifiers reported gate believed impossible True while a 127.0.0.1 listener received CONNECT api.openai.com:443. Nothing left the machine. REACH ON THIS MACHINE TODAY: scutil --proxy shows none and getproxies() returns empty, so both routes are LATENT here, which is why this is severity CRITICAL but not marked blocking. A second half: the probe tested only api.openai.com, so a resolver refusing that 1 host while resolving the other 12 still read as impossible.

Subjects: `hooks/pre-commit`, `scripts/chunked_suite_2026-11-30.py`, `scripts/cy_resume_2026-12-01.py`, `scripts/suite_record.py`

### frx:9bd1603ededd -- CDSFL_SWEEP_OK read as bool(strip()), so =0 and =no authorise an unpaused sweep
Converged by BOTH seats and found by NEITHER in the blind round, which is the argument for the joint round. The runner read _deliberate_sweep = bool(os.environ.get("CDSFL_SWEEP_OK","").strip()), so =0, =false and =no each count as a DELIBERATE SWEEP and skip the pause check. Combined with the gate quote-capture defect, CDSFL_CHUNK_STOP_ON_FAIL="0" CDSFL_SWEEP_OK=false python3 <runner> passed the gate AND reached dispatch unpaused. This is the identical falsy-value class the batch had already fixed once in CDSFL_CHUNK_STOP_ON_FAIL, present in the sibling variable, and the earlier fix compared the 2 tuples for equality rather than driving the values.

Subjects: `hooks/pre-commit`, `scripts/chunked_suite_2026-11-30.py`, `scripts/cy_resume_2026-12-01.py`, `scripts/suite_record.py`

### pf:573681c2b46f -- The discrimination control is 100% INDETERMINATE in the live run, so it is measuring nothing while reporting per-finding outcomes.
OBSERVED live in severity_bounds_validation_20261102T004713Z, 2026-11-02. Of 9 discrimination-control outcomes, 9 are INDETERMINATE: 2 INDETERMINATE_BASELINE and 7 INDETERMINATE_NOT_INTERCEPTED. ZERO are determinate. Each one reports 'CONFIRMED stands, flagged for a human', so the finding is not lost and the apparatus names its own limit rather than passing silently -- which is the design working. BUT A CONTROL THAT IS INDETERMINATE ON EVERY FINDING PROVIDES NO DISCRIMINATION EVIDENCE AT ALL, and a reader meeting 9 per-finding control lines could reasonably read them as 9 controls having run. The 2 shapes differ: INDETERMINATE_BASELINE means the falsifier does not reproduce its own CONFIRMED verdict against an UNCHANGED copy under the control's apparatus (it returned ERROR), so the apparatus is not faithful for that falsifier. INDETERMINATE_NOT_INTERCEPTED means the falsifier did not beh

Subjects: `discrimination`, `discrimination_indeterminate`

### pf:656ef00432e2 -- 11 of 15 falsifiers returned an IDENTICAL verdict when the target was replaced wholesale, and the discrimination control declines to say whether that means the
OBSERVED live in severity_bounds_validation_20261102T004713Z, 2026-11-02, and it is NOT what that run was for. Of 15 discrimination-control outcomes, 0 are determinate. THE 11 SAY, in the control's own words: 'this falsifier behaves identically when the target file is replaced wholesale, so the control cannot reach the target it reads and cannot test whether it discriminates. Nothing is concluded.' 11 of 15 = 0.733333, Wilson 95% [0.481006, 0.891113], Clopper-Pearson [0.449296, 0.922129], 1-sided binomial against half p = 5.923462e-02. TWO READINGS AND THE CONTROL REFUSES TO CHOOSE, correctly. Either (a) the falsifier's verdict is INDEPENDENT of the file it claims to verify, which would be the most consequential defect class this project could have, or (b) the control cannot instrument the read, which is an apparatus limitation and says nothing about the falsifier. The observation -- ide

Subjects: `discrimination`, `discrimination_indeterminate`, `reverify_falsifier`

### pf:443708a9e91e -- B272. A PARSE FAULT KILLED A PANEL SEAT 6 TIMES ACROSS 3 ROUNDS AND WAS RECORDED AGAINST THE MODEL, AND MY FIRST REPAIR OF IT WENT GREEN WHILE THE DEFECT STAYED
A PARSE FAULT KILLED A PANEL SEAT 6 TIMES ACROSS 3 ROUNDS AND WAS RECORDED AGAINST THE MODEL, AND MY FIRST REPAIR OF IT WENT GREEN WHILE THE DEFECT STAYED LIVE

Subjects: `_parse_stream_json`, `_stream_json_line`, `call_claude_cli`, `claude_cli`, `json.loads`

### wr:3222eed3b858 -- 7 of 8 guards built this session are not declared on the commit board
7 of the 8 guard files touched in the 7-fix session of 2026-12-05 are NOT declared in hooks/pre-commit, so they are not on the 366-file commit board and gate nothing. Measured on 2 independent routes agreeing 8 of 8: chunked_board_2026-11-30.board_files(), which regex-scans the hook, and a direct substring search of the same file. core.hooksPath resolves to the repository's own hooks/ directory, so hooks/pre-commit IS the hook that runs and there is no installed-copy split to explain it. The 5 guard files this session CREATED all gate nothing: test_the_gate_failure_is_a_resume_point_2026-12-05.py (fix 7, the resume point), test_the_material_impact_gate_binds_2026-12-01.py, test_the_board_lock_binds_2026-12-01.py, test_the_spend_gate_measures_possibility_2026-12-01.py and test_cy_is_mechanical_2026-12-01.py; 2 modified files are also absent, test_this_batchs_producers_execute_2026-11-30.p

Subjects: `bench/tests/test_the_gate_failure_is_a_resume_point_2026-12-05.py`, `hooks/pre-commit`, `scripts/chunked_board_2026-11-30.py`

### frx:809e22a76aca -- The resume fix repairs resume_point but the module's own CLI bypasses it and prints the untranslated index
Found by call-site reading and CONFIRMED BY EXECUTION this session. main() recomputes first = chunks[0] and prints it as the operator-facing command, so `python3 scripts/cy_resume_2026-12-01.py` still advises the skipping index. Measured: with chunk 9 recorded at size 6 and resumed at size 12, the CLI printed 9 (starting at file 96) where 48 was the first unverified file. The two auto-resume callers DO reach the fix. P-pass result: 3 of 4 routes closed, R3 open.

Subjects: `scripts/cy_resume_2026-12-01.py`

### pf:88539fee8736 -- The workable() count treats questions, statements and discussions as work
The function deciding what work remains counts every open non-deferred ticket whatever its kind, so 36 of 167 workable tickets are qs, stm or disc -- 0.215569, Wilson [0.159971, 0.283958] -- being 26 questions, 9 statements and 1 discussion. The Stop gate has therefore been prodding the session to work items that cannot be worked. Found by the fable seat in the joint round termination_and_tests_2026-11-25_joint and reproduced here.

Subjects: `ticket_store.py`

### pf:b2478645c104 -- The task list and the ticket store name different on-path sets, 2 against 15
The scoped stop condition both free seats propose is meaningless until 1 predicate feeds both surfaces: the master task list names 2 entries on the path to the orchestrator run while the ticket store names 15 open tickets declaring blocks=B20. Measured 2026-11-26: 2 against 15, exactly as the fable seat stated. Found in the joint round termination_and_tests_2026-11-25_joint.

Subjects: `task_list_markers.py`, `ticket_store.py`

## TIER 2 -- FIX THESE IF TIER 1 IS DONE WITH FULL EVIDENCE
- `pf:0eccb75a45d9` B276. THE 4 ADVISORIES ASSESSED AGAINST THE LIVE TREE: 3 OF 4 RECOMMENDATIONS WERE ALREADY CLOSED OR ANSWERED,
- `pf:1e07987d7a21` B270. A WORKING ROUTE WAS REPORTED AS A BLOCKER BECAUSE I BOUNDED A 900-SECOND OPERATION AT 100, AND 2 WRONG C
- `pf:2a38e95cdf02` B288. 8 OF THE 15 TICKETS THAT DECLARE THEY BLOCK B20, THE BOUNDED RUN, CARRY NO TASK REFERENCE, SO NO TASK-LI
- `pf:46e0aa767303` B260. THE PROTOCOL HE NAMED FOR THE STAND-IN ROLE IS HIS OWN PARAPHRASE OF CDSFL LAYER 1, WITH 0 ANCHORS UNDER
- `pf:69a28f8cfe12` B287. THE PROJECT'S 2ND TERMINATION MECHANISM IS WIRED INTO EVERY BOARD AND EVERY TURN AND HAS DECIDED NOTHING
- `frx:6db8a4ca674c` Define and implement a termination condition from industry practice
- `pf:7c3d56dab841` B237. THE GOAL'S FINAL ITEM MEASURES AS 4 OF 4 BUILT, AND 1 OF THE 4 REACHES NO PRODUCTION CALLER AT ALL, SO B
- `pf:aabaa8de397f` B277. THE BOARD REFUSED ON A GUARD I HAD "FIXED" HOURS EARLIER BY RAISING ITS TIMEOUT, AND THE REAL DEFECT WAS
- `pf:be4d32b9a19b` The count of 19 B20-blocking tickets is wrong in BOTH directions, and two CRITICAL spend-class tickets fall ou
- `frx:d9409333bee4` C2, the rigour guard that reopens a batch, has no executing mechanism at all

## 4 TICKETS ALREADY CARRY A CANDIDATE FIX FROM YOUR OWN BLIND HALF

These are NOT adopted. Confirm, improve or refute each, and say which single fix
you would take. Under the founder's composability standard a composed fix is
justified ONLY with a measurement showing the pair dominates either part alone on
a named property; where a single fix performs as well, the single fix is PREFERRED.

- `frx:d200780ef4f3` batch row has a reader and no writer -- cc2 `with_batch_row`
  wired into `stamp_brief_at_dispatch`; fable `add_batch_row` + `freeze_batch_row`
  called in `main()`.
- `frx:9ac9d3f95fa4` digest blind to untracked dirs and renames -- cc2 `-z
  --untracked-files=all` recording BOTH sides of a rename; fable the same flags
  plus `--no-renames`.
- `frx:e75bb7aab0e6` C1 compares the tree with itself -- cc2 `unstamped_brief_outrun`,
  refusing with exit 8 when a batch source file is newer than an unstamped brief.
- `frx:5869d6f5e92e` resume by index skips files -- fable `last_run_chunk_size` +
  `translate_chunk`. cc2 made NO change to that file (byte-identical, sha256
  232ec1e9941d...), so there is 1 candidate and no composition question.

**MY OWN MEASUREMENT OF THESE, so you can attack it.** On the C1 batch digest I
tested all 3 candidates against the 4 routes you found: mine closed 0 of 4, cc2
4 of 4, fable 3 of 4 -- so a single fix suffices and I ruled composition
unjustified. On the resume fix, 4 attack routes on your own bytes: canonical 0 of
4, fable 3 of 4. The defect is worse than the single reported case: **726 of 1728
size pairs skip work, worst case 121 files**, verified on 3 routes (z3 unsat,
NumPy enumeration, SymPy identity) reproducing fable's figures exactly.

**AND THE OPEN ROUTE, `frx:809e22a76aca`, WHICH IS IN TIER 1.** fable's fix repairs
`resume_point`, and the 2 auto-resume callers reach it -- but `main()` recomputes
`first = chunks[0]` itself and prints the UNTRANSLATED index as the
operator-facing command. Measured: chunk 9 recorded at size 6, resumed at size
12, the CLI printed 9 (starting at file 96) where 48 was the first unverified
file. Fix that.

## 4 TICKETS DO NOT RESOLVE BY CODE -- DO NOT PATCH THEM AS DEFECTS
- `stm:238986130875` Focus on blocking and high-severity items only; industry best practice, not perfection -- resolves by an ACTION, recorded
- `fr:3599a74cc1aa` Draw up an interaction specification for the human in the loop, and use it in the orchestrator e -- a feature request -- build unless he rejects it
- `stm:c9248d25a526` A BEFORE/AFTER GUARD'S CORPUS HAS ROTATED PAST ITS BOUNDARY, SO ITS MEASUREMENT IS NO LONGER REP -- resolves by an ACTION, recorded
- `qs:e85f3d2e1c13` May the state gate stop a run when the two-sided gate's count side never closed? -- resolves by an ANSWER

Say whether you agree with that routing. Treating a question or a standing policy
as a defect to patch is the churn the founder's FFAFP bound exists to stop.

## EVERYTHING ELSE FOUND SINCE THE BLIND HALF

- `frx:9c6575cb000e` `PANEL_STALE_OK` was read as `bool(strip())`, so `=0`
  bypassed the C1 refusal. Same falsy class as `frx:9bd1603ededd`.
- `pf:e5b0321b5abe` no test executed `stale_stamps` or `batch_source_digest` --
  which is how 3 C1 defects shipped.
- `frx:d9409333bee4` **C2 has no executing mechanism at all.** You both found this
  independently. Nothing reopens a batch; C2 is prose. So the z3 `unsat` result I
  reported for C1+C2 does not transfer to the system. This is the
  additive-standard symmetric failure: an addition nothing reaches. **Is C2
  buildable at all, or is it irreducibly a judgement?** If buildable, build it.
- `pf:b098e8de60f3` the 6-subagent permission reached NO live surface while a
  retired figure argued against fan-out on every call. Measured: 0 of 6
  UserPromptSubmit hooks, 0 of 7 Stop hooks, 0 of 6 injected sections mentioned
  it, while `local_resource_budget.py` printed "Prefer DEPTH ... over BREADTH
  (more agents): of 12 errors measured on 2026-10-11, 10 were catchable..." --
  the figure the founder RETIRED on 2026-11-09. FIXED this session on 4 surfaces
  and verified by execution. Attack the fix.
- `pf:f85326096b2a` a verdict-label register error: "defeated" has 298 prose
  occurrences and its own memory anchor, but 0 string literals as a LABEL against
  CONFIRMED 6602, REFUTED 4021, CLOSED 2889, FALSIFIED 344. Rule 30 cannot catch
  it (matches only `the <word> <noun>`, and is reported-only). Unmechanised.

## THE BLIND HALF, QUOTED. THIS IS WHAT MAKES THIS A JOINT ROUND

### cc2 said, verbatim (3 spans of 240 characters)
`````
 derived. In a real git repo A passes: `bench/tests/test_c1_sees_the_whole_batch_2026-12-05.py` gives **5 passed**, and `test_exp43_fixes.py -k stale` gives 3 passed.

**The fix**, in `bench/confer_maths_panel_2026-09-05.py`:
- **`_batch_so
`````
`````
`=0` still counts as a deliberate sweep.
- **Fixes 1–6: UNDECIDED.** I did not examine them.

## 3. Triage of the blocking tickets

**I could not reproduce "19".** Taking the latest record per ticket id, 27 OPEN tickets carry a "blocks B20/
`````
`````
cation

C1's check (route D above): the stamp is written at dispatch and compared on the next line, so a brief the tree has outrun passes whenever it was not stamped by hand. Together with routes A–C, this is the falsifier and the before/af
`````

### fable said, verbatim (3 spans of 240 characters)
`````
 in the sandbox), or a git version where these flags behave differently (tested on 2.50.1).

## 2. Verdict per fix

Only fix 7 was executed. I did not test fixes 1–6 or the spend routes, so I certify none of them.

| Fix | Verdict | Evidenc
`````
`````
inates cleanly. Worded as a question; it is the assistant's to settle unless it changes how CDSFL works. |
| `pf:7c3d56dab841` 1 of 4 built items reaches no caller | BLOCKS if that item is on the run's path | I did not check which item; ver
`````
`````
t shows only that a hand-inserted row matched. The mechanism could not have produced that row itself, and it would have dropped it on the first re-freeze.
- **With "a digest is a fact about the filesystem" as the whole argument.** The diges
`````

## REQUIRED: A FIX, TESTED, AND DELIVERED AS A FILE

- Write the **fix** into the sandbox tree at its **real path**. Prose and scratch
  space are destroyed at teardown; a fix that exists only in your reply is lost.
- Write a runnable **falsifier**, EXECUTE it, quote its output, show it RED before
  and GREEN after. Restore the original bytes for the BEFORE run and say so.
- Say what would **refute** your own fix.
- **Do not invoke the test runner across the suite or the board directory.** Name
  specific files. This machine has 8 logical cores and 8 GiB; the measured
  heavy-work budget is 1 concurrent process and a monolithic run is refused by a
  wired gate.
- **Distinguish a sandbox artefact from a real failure.** The sandbox has no
  `.git` and its hook copies are not hard-linked to the live ones. Both seats got
  this right last round; keep doing it.
- **Quantity with evidence beats coverage without it.** 4 fixes each shown RED
  then GREEN is worth more than 20 described. Say plainly which tickets you did
  not touch.

## OUTPUT CONTRACT

1. **PER TICKET YOU FIXED**: the ticket id, the real path(s) you wrote, the
   falsifier path, and its RED-then-GREEN output.
2. **PER TIER 1 TICKET YOU DID NOT FIX**: 1 line saying why not.
3. **YOUR SINGLE CHOICE** on each of the 4 tickets that already carry a candidate,
   with the measurement that justifies composing or not composing.
4. **YOUR STRONGEST FALSIFICATION** of anything in this brief, reproduced by
   execution, with the command and its output.
5. **WHERE YOU DISAGREE** with me or with the other seat, preserved as
   disagreement -- do not converge for its own sake.
6. **TRIAGE EVERY FINDING YOU RAISE** using the literal marker named in your
   system prompt.


<!-- verbatim-end -->

## Seat: cc2

Route `claude_cli`, 21 recorded tool call(s).

<!-- verbatim-begin: cc2 (panel batch_the_seven_fixes_2026-12-05_joint) -->

I wrote fixes for 4 tickets in the real tree. Three of them (5 test cases) were RED on the original bytes and GREEN after; the fourth fix is untested. I did not put the new test file on the commit board, so as things stand it gates nothing.

## 1. Tickets fixed

The falsifier for all of them is `bench/tests/test_b20_unblock_fixes_2026-12-06.py` (sha256 first 16 `ba2634450bc33b9e`). Each test loads or runs the real module.

For the BEFORE run I copied the original bytes back (checked: `232ec1e9941d503d`, `dd290399fb64a14c`, `fac925a8cb076ec4`, which match the brief's table). Result:
```
E   AssertionError: 726 of 1728 skip files; worst -121
E   assert 'CDSFL_CHUNK_START=5 ' in '... CDSFL_CHUNK_START=9 ...'
E   AssertionError: ('0', 1, "... PermissionError: [Errno 1] Operation not permitted: 'ps'")
E   AssertionError: the paid-dispatch tripwire is installed AND was probed ... / assert True is False
4 failed, 1 passed
```
AFTER, with my bytes (`e14c92f45ce7b584`, `04a791f8b4a5e482`, `bb051a9baf8fdb8e`): **5 passed in 0.53s**.

| ticket | real path | what changed |
|---|---|---|
| `frx:5869d6f5e92e` resume by index skips files | `scripts/cy_resume_2026-12-01.py` | New `last_run_chunk_size()` reads `chunk=N` from the writer's existing `=== RUN` marker. New `translate_chunk(idx, rec, new) = (idx-1)*rec // new + 1` rounds down, so a resume can only re-run files, never skip them. `resume_point` now uses it. Across 1728 size combinations the RED run found 726 that skip files, worst case 121 files — your numbers exactly. After the fix: 0. A log with no size recorded resolves as before (the 1 test that passed on the original). |
| `frx:809e22a76aca` the CLI bypasses the fix | same file, `main()` | `first` is now translated too, and `--only` lists every new-size chunk that overlaps a failing recorded chunk. Your case (recorded at size 6, chunk 9, resumed at 12) now prints `CDSFL_CHUNK_ONLY=5` and `CDSFL_CHUNK_START=5`. |
| `frx:9bd1603ededd` `CDSFL_SWEEP_OK=0` authorises a sweep | `scripts/chunked_suite_2026-11-30.py:675` | Now uses the file's existing `CY_FALSY` set, so there is no second list to drift. RED: with `=0` the runner got past the refusal and into dispatch (rc 1; it then crashed because the sandbox blocks `ps`). GREEN: `0`, `false` and `no` each get the "this would sweep every chunk" refusal with rc 2. |
| `frx:7eeae8effc55` proxy names | `scripts/suite_record.py` `paid_dispatch_is_impossible` | Treats a proxy as live if any of these finds one: the 6 exact names, any variable ending `_proxy` (case-insensitive, `no_proxy` excluded), or `urllib.request.getproxies()` (which on macOS includes the system proxy settings). RED: `Https_Proxy` set, `getproxies()` returned the proxy, and the gate still said impossible = True. GREEN: False. |
| `frx:9c6575cb000e` `PANEL_STALE_OK=0` | `bench/confer_maths_panel_2026-09-05.py:2043` | Same falsy set. **Untested** — I wrote no falsifier for it. |

**Sandbox artefacts, kept apart from real failures:**
- `chunked_suite_2026-11-30.py:69` hardcodes `REPO` to the live repository path. My test therefore points its file list at a file that exists there, and sets `-k` so that if the refusal is ever bypassed the run only collects tests.
- `test_cy_is_mechanical_2026-12-01.py` has 2 failures (`ONE_FILE`, `TRACKED_BY_GIT`). They fail identically on the original bytes, so they come from the missing `.git`, not from my change. The other 119 neighbouring tests pass.

**What would refute these fixes:**
- **Resume:** a runner that changes chunk size mid-run (`chunk_size_for_peak` splitting a chunk) while still writing outer indices. The marker then holds only the starting size. I did not check what index the split path writes.
- **Proxy:** a proxy set inside the HTTP client itself (`httpx.Client(proxy=...)`, or `trust_env` with a `.netrc`). My check cannot see that.
- **The second half of `frx:7eeae8effc55`** (the probe tests only api.openai.com) is not fixed. Closing it means probing all 13 paid hosts.

## 2. Tier 1 tickets I did not fix
- `frx:844f741ac86e` tripwire refusal falls back to codex_exec: not reached in the time I had. It is the most serious open item: the fix is to re-raise the tripwire's `RuntimeError` in the runner's `except` rather than fall back.
- `pf:573681c2b46f` and `pf:656ef00432e2`: these are reports about the discrimination control, not a single code defect. They need someone to instrument the falsifiers' file reads, which is more than a patch.
- `pf:443708a9e91e` (B272): not examined.
- `wr:3222eed3b858` board declaration: not fixed. My own new test file joins the files that gate nothing, because none of the 3 sibling guards appears by name in `hooks/pre-commit` and I could not find how the hook declares them.
- `pf:88539fee8736`, `pf:b2478645c104` (ticket store and task list): not examined.

## 3. The 4 tickets that already carry a candidate fix
- `frx:5869d6f5e92e`: **fable's approach** (`last_run_chunk_size` + `translate_chunk`). fable's version was not in my sandbox (grep found no `translate_chunk`), so I wrote it again from the ticket's description. It is the only candidate, so the composition question does not arise. Mine also closes `frx:809e22a76aca`, the case where fable's left 1 of 4 attack routes open.
- `frx:9ac9d3f95fa4`, `frx:e75bb7aab0e6`, `frx:d200780ef4f3`: I took no measurement. I accept your measurement on the C1 digest ticket (cc2 4/4, fable 3/4) and take **cc2's single fix**, uncomposed. For the other two I am undecided.

## 4. Strongest falsification of the brief
The brief says `frx:9bd1603ededd` needs the "gate quote-capture defect" to be combined with it before it causes harm. It does not. The runner check alone lets the sweep through, as reproduced above: `CDSFL_CHUNK_STOP_ON_FAIL=0 CDSFL_SWEEP_OK=0` gave rc 1 from inside dispatch, not the rc 2 refusal, with no shell gate involved. Fixing the gate alone leaves every direct caller exposed, and the docstring at lines 163–167 lists 5 of them.

## 5. WHERE I DISAGREE
- **With the brief's composition test for `frx:5869d6f5e92e`.** "fable 3 of 4" is scored against fable's bytes, but the open route was in a different function (`main`). Fixing `resume_point` alone was never sufficient. The ticket should have been scoped to every caller that prints an index; that would have made it 1 ticket, not 2.
- **With routing `frx:7eeae8effc55` as "CRITICAL but not blocking".** Whether a proxy is live is a property of the dispatch environment, not of this machine today. The B20 arm runs wherever it is launched, so treating "latent here" as "not blocking" assumes the run never moves machines.
- **On the 4 tickets routed as not resolvable by code:** I agree.

TRIAGE | Resume by index skips files (fixed) | severity=CRITICAL | escalate=NONE | why=726 of 1728 size pairs skipped up to 121 unverified files; fixed RED->GREEN
TRIAGE | cy_resume CLI printed untranslated index (fixed) | severity=CRITICAL | escalate=NONE | why=operator command resumed at chunk 9 not 5; fixed RED->GREEN
TRIAGE | CDSFL_SWEEP_OK falsy authorises sweep (fixed) | severity=CRITICAL | escalate=NONE | why=runner reached dispatch unpaused with =0; fixed RED->GREEN via CY_FALSY
TRIAGE | Spend gate missed mixed-case and system proxies (fixed) | severity=CRITICAL | escalate=NONE | why=gate said billing impossible while getproxies returned a proxy; fixed RED->GREEN
TRIAGE | PANEL_STALE_OK falsy bypass (fixed, untested) | severity=NON_CRITICAL | escalate=NONE | why=same falsy class; patched but no falsifier executed
TRIAGE | Tripwire refusal falls back to codex_exec (not fixed) | severity=CRITICAL | escalate=NONE | why=safety device moves paid call to unprotected route; still open
TRIAGE | chunked_suite hardcodes REPO to the live path | severity=NON_CRITICAL | escalate=NONE | why=runner cannot be exercised in any copy of the tree; found by execution
TRIAGE | New guard file not on commit board | severity=NON_CRITICAL | escalate=NONE | why=test_b20_unblock_fixes is not in hooks/pre-commit so it gates nothing yet

<!-- verbatim-end -->

## Seat: fable

Route `claude_cli`, 39 recorded tool call(s).

<!-- verbatim-begin: fable (panel batch_the_seven_fixes_2026-12-05_joint) -->

# Fable seat: 5 Tier-1 tickets fixed in code, plus 2 same-class defects

Every fix is written at its real path in the sandbox tree. BEFORE runs used the original bytes restored from a copy; AFTER runs used the fixed bytes.

## 1. Per ticket fixed

### `frx:809e22a76aca` and `frx:5869d6f5e92e` — resume index not translated
- **Path:** `scripts/cy_resume_2026-12-01.py`
- **Falsifier:** `bench/tests/test_the_resume_index_is_translated_2026-12-06.py`
- **Change:** added `last_run_chunk_size`, `translate_chunk` and `translate_span`. `resume_point` and `main()` both use them, and the printed commands now carry the chunk size (`CDSFL_CHUNK=` / `--chunk`).
- **Formula:** recorded chunk i at size s goes to chunk ⌊(i−1)·s / c⌋ + 1 at size c.
- **Note:** my sandbox copy was the canonical file (`232ec1e9…`). Fable's blind-half candidate was not in it, so I wrote the fix under the names the brief gives.

```
BEFORE  4 failed, 1 passed
AFTER   47 passed   (with test_the_gate_failure_is_a_resume_point_2026-12-05.py)
BEFORE  triples that skip files: 726 of 1728; size pairs that skip: 66 of 144; worst case 121 files
AFTER   triples that skip files: 0 of 1728;  size pairs that skip: 0 of 144;  worst case 0 files
z3, translated chunk fails to contain the first failing file, all positive integers: unsat
```

**Refuted by:** a failure log whose RUN marker carries no `chunk=`. The index is then used untranslated, and both routes say so in their output. Also refuted if the resuming run chunks a different file list from the recording run; the marker does not record which list.

### `frx:9bd1603ededd` and `frx:9c6575cb000e` — falsy override values
- **Paths:** `scripts/chunked_suite_2026-11-30.py` (`deliberate_sweep()`, over `CY_FALSY`), `bench/confer_maths_panel_2026-09-05.py` (`panel_stale_ok()`)
- **Falsifier:** `bench/tests/test_a_falsy_override_is_falsy_2026-12-06.py`. It launches the real runner as a process for each value.

```
BEFORE  CDSFL_SWEEP_OK='0','00','false','False','no','off','none',' 0 ' -> NOT refused (rc=1, launched)
        10 failed, 2 passed
AFTER   12 passed
```

The memory-ceiling refusal sits above the sweep check, and it answered first on my first attempt. The test now uses `CDSFL_CHUNK=1` and skips, with the reason, if the ceiling still answers first.

**Refuted by:** a truthy spelling people actually use that is in `CY_FALSY`, or another reader of either variable (I searched `hooks/` and `scripts/` only).

### `frx:7eeae8effc55` and `frx:844f741ac86e` — spend gate
- **Paths:** `scripts/suite_record.py`, `bench/experiment_11_orchestrator.py`, `bench/reference_runner_v3.py`
- **Falsifier:** `bench/tests/test_the_spend_gate_sees_every_route_2026-12-06.py`
- **Proxy:** `live_proxies()` matches any `*_proxy` variable case-insensitively and also asks `urllib.request.getproxies()`.
- **Probe:** now covers all 13 entries of `PAID_HOSTS`, not `api.openai.com` alone.
- **Routes:** `gate()` and `paid_dispatch_is_impossible()` take `paid_apis`. Unnamed routes, or any route outside `{openrouter, deepseek, google}`, mean "not impossible".
- **Callers:** both runner call sites pass `_paid_route_apis(cfg, exp_config)`, which includes secondary routes.
- **Dispatch:** `dispatch()` raises on the `codex_exec` route while the tripwire is installed, so the fallback cannot launch the subprocess.
- **Extra defect found:** `os.environ.get(override_env)` was truthy for `"0"`, so `RUNNER_SUITE_UNCHECKED=0` authorised a paid dispatch on a red record. Fixed.

Discriminating run, same script against original then fixed bytes:

```
== BEFORE
RED record, RUNNER_SUITE_UNCHECKED=0      -> gate rc 0
RED record, tripwire, Https_Proxy set     -> gate rc 0
RED record, resolver refuses 1 host of 13 -> gate rc 0
== AFTER
... rc 2, rc 2, rc 2
pytest: BEFORE 19 failed, 1 passed; AFTER 20 passed
```

- **The 19 red overstates it.** Several of those fail only because the original `gate()` rejects the `paid_apis` keyword. The three-line run above and the `codex_exec` dispatch test are the real evidence.
- **I edited an existing guard.** `test_the_spend_gate_measures_possibility_2026-12-01.py` now names `paid_apis=("openrouter",)` in two places, because the no-argument contract is now fail-closed. Its 13 tests pass.
- **Consequence for B20.** ChatGPT and Codex carry a `codex_exec` secondary, so the dry-run arm is refused on a red suite record again. I left `codex_exec` out of the covered set on purpose: the gate does not probe the new dispatch refusal.

**Refuted by:** a caller reaching `call_codex` other than through `dispatch()`, or a proxy configured somewhere `getproxies()` does not read.

### `wr:3222eed3b858` — guards not on the commit board
- **Path:** `hooks/pre-commit` (14 files appended to `GUARDS`; board population 366 → 380; `bash -n` passes)
- **Falsifier:** `bench/tests/test_every_recent_guard_is_on_the_board_2026-12-06.py`. It derives the set from the directory and the hook on two routes.

```
BEFORE  14 of 15 guard file(s) dated >= 2026-11-30 gate nothing   (2 failed, 1 passed)
AFTER   12 passed (with test_what_the_commit_gate_runs_2026-11-01.py)
```

- **Left off the board:** `test_this_batchs_producers_execute_2026-11-30.py`. One producer it runs reads a session scratchpad log outside the repository and exits 2 here. I could not tell whether that is a sandbox artefact, so it is exempted by name with the reason.
- **Red in the sandbox, now declared:** four of the added guards fail here because there is no `.git` or the hook copies are not hard-linked, and one because `ps` is not permitted. I read each failure; all are sandbox artefacts. They must be confirmed green on the live tree before the first commit.
- **Not checked:** whether any test or hook comment pins the figure 366.

## 2. Tier-1 tickets not fixed
- `pf:573681c2b46f`, `pf:656ef00432e2` (discrimination control): not examined; needs the live run artefacts.
- `pf:443708a9e91e` (stream-json parse fault): not examined.
- `pf:88539fee8736` (`workable()`): read, not changed. Excluding questions and statements also removes them from the Stop gate's view unless another surface lists them, and I had no measurement of that.
- `pf:b2478645c104` (2 against 15): not examined.

## 3. Single choice on the four candidate tickets
- **`frx:5869d6f5e92e`:** take the translation fix above. It is one mechanism for all routes; 0 of 1728 skip.
- **`frx:d200780ef4f3`, `frx:9ac9d3f95fa4`, `frx:e75bb7aab0e6`:** undecided. I executed none of these candidates this round, so I have no measurement to offer for or against yours.

## 4. Strongest falsification of the brief
The brief says "726 of 1728 size pairs skip work". The run above shows 726 is a count of (recorded size, resume size, index) triples over 1..12. The size pairs that skip are 66 of 144, exactly those with resume size greater than recorded size. Worst case 121 is confirmed.

Command: `python3 /tmp/fable_orig/skip.py <path to cy_resume>` (output quoted in section 1; the script is scratch and will not survive teardown).

## WHERE I DISAGREE
- **With the brief on `frx:7eeae8effc55` being "not marked blocking" because it is latent.** The same function had a non-latent hole: `RUNNER_SUITE_UNCHECKED=0` returned rc 0 on a red record on this machine with no proxy involved.
- **With treating `frx:844f741ac86e` as a gate fix alone (cc2's earlier shape).** The gate change stops the false "impossible" claim. It does nothing on a green record or under an override, where a simulated run would still launch `codex exec`. The dispatch refusal closes that. The two parts sit in different files and each has its own test; I did not run each part in isolation, so the composition is argued from construction, not measured.
- **With the routing of the four non-code tickets:** I agree with it. I would add `pf:88539fee8736` to the same caution, since its "fix" is a policy about what the Stop gate shows.
- **With my own evidence:** Wolfram was not run; the only second route is z3.

TRIAGE | Resume index untranslated on CLI and auto routes (frx:809e22a76aca, frx:5869d6f5e92e) | severity=CRITICAL | escalate=NONE | why=726 of 1728 triples skipped up to 121 unverified files; fixed, 0 of 1728 after
TRIAGE | CDSFL_SWEEP_OK and PANEL_STALE_OK falsy values authorise (frx:9bd1603ededd, frx:9c6575cb000e) | severity=CRITICAL | escalate=NONE | why=8 falsy spellings launched an unpaused sweep in the real runner; fixed and driven by process
TRIAGE | RUNNER_SUITE_UNCHECKED=0 authorises paid dispatch on a red record | severity=CRITICAL | escalate=NONE | why=new finding, gate rc 0 before and rc 2 after, same falsy class in the spend gate override
TRIAGE | Spend gate proxy names and single-host probe (frx:7eeae8effc55) | severity=CRITICAL | escalate=NONE | why=Https_Proxy and a 1-of-13 resolver both read as billing impossible; fixed, rc 2 after
TRIAGE | Tripwire refusal escalates to codex_exec subprocess (frx:844f741ac86e) | severity=CRITICAL | escalate=NONE | why=dispatch now refuses codex_exec under the tripwire and the gate counts secondary routes
TRIAGE | B20 dry-run arm refused on a red suite record after the route fix | severity=CRITICAL | escalate=NONE | why=consequence of fail-closed paid_apis; needs a green record or a probed codex_exec refusal, assistant can settle
TRIAGE | 14 guards dated 2026-11-30 onward not on the commit board (wr:3222eed3b858) | severity=CRITICAL | escalate=NONE | why=declared 14 in hooks/pre-commit with a derived guard; 5 need a live-tree green check first
TRIAGE | test_this_batchs_producers_execute reads a session scratchpad log | severity=NON_CRITICAL | escalate=NONE | why=exits 2 where the log is absent, so left off the board and exempted by name with reason
TRIAGE | Existing guard edited for the paid_apis contract | severity=NON_CRITICAL | escalate=NONE | why=two call sites in test_the_spend_gate_measures_possibility now name routes; disclosed, 13 pass
TRIAGE | Brief states 726 of 1728 size pairs; they are triples | severity=NON_CRITICAL | escalate=NONE | why=66 of 144 size pairs skip; the 726 counts size-size-index triples, worst case 121 holds

<!-- verbatim-end -->

## Where the raw record lives

`bench/logs/batch_the_seven_fixes_2026-12-05_joint/` holds the brief, every seat reply, the tool logs and `seat_proposals.diff`. That directory is excluded by `.gitignore:41`, so a byte-identical copy is committed under `experimental_notes/evidence/`, verified by sha256 and checked on every suite run by `bench/tests/test_panel_records_are_preserved_2026-09-11.py`.


Written under CDSFL note standard v1.7 (26 August 2026).
