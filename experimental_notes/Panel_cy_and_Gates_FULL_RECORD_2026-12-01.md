# Panel round `cy_and_gates_2026-12-01` — FULL RECORD

1 December 2026, 08:04 to 08:31 GMT

Free seats only: `cc2` (Claude Opus 4.7) and `fable` (Fable 5.1), both on the
Max subscription. **0 paid seats, 0 spend.** `PANEL_ONLY` unset, which the
dispatcher resolves to the free seats by construction, and
`scripts/suite_record.py:gate`, which refuses a paid dispatch on a red suite
record, itself recorded: *panel (0 of 2 seats paid): ... this round has 0 paid seats,
so there is no spend to protect. Proceeding.*

Brief: `bench/logs/cy_and_gates_2026-12-01/BRIEF.md`, 12,176 characters,
13,485 after the artefact stamp. Validated by `scripts/panel_brief_validate.py`
against all 8 required sections.

**THE 14 LINT FINDINGS IN THIS FILE ARE INSIDE THE SEATS' VERBATIM REPLIES AND
ARE LEFT THERE DELIBERATELY.** A panel transcript may not be edited, and
CLAUDE.md records that the note standard's identifier rule was scoped to exclude
verbatim panel transcripts for exactly this reason. My own prose in this file
carries 0 findings.

## Why this record exists

The founder's standing goal requires every batch to go to a free panel before
it lands, and that what the panel proposes be TESTED before adoption. This
round reviewed 7 claims about the cy pause gate, his machine quota, the suite
spend gate and the board lock. **6 of 7 were refuted.** Every finding below was
independently reproduced in this tree before any of it was adopted.

## Round shape

```
completion barrier: round wall 1624.2s, slowest cc2, total idle 834.8s
                    (0.2570 of available seat-time), saving against serial 0.3214
  fable: start +20.0s, ran  769.3s, then idle 834.8s waiting on the round
  cc2:   start  +0.0s, ran 1624.2s, then idle   0.0s
```

## Seat `fable` — verbatim reply

Route claude_cli, ok=True, 14061 characters, 42 tool calls, 769.3 s.

The reply is reproduced in full and unedited. Under the founder's standing
instruction, external and adversarial findings are presented in full and
unfiltered, never summarised in place of the full output.

---
<!-- verbatim-begin: fable (panel cy_and_gates_2026-12-01) -->
## verdict

| claim | verdict | basis |
|---|---|---|
| 1 — the gate forces the pause | **REFUTED** as built; holds after my fix, but only because the runner now enforces it too | 17 of 30 unpaused launch forms passed the original gate |
| 2 — a mention is not a launch | **REFUTED** | the original refused a commit message and a heredoc that merely name the runner, and missed real launches |
| 3 — a falsy-looking value is falsy | **REFUTED** at the gate, CONFIRMED in the runner | `CDSFL_CHUNK_STOP_ON_FAIL="0"` read as set by the gate; the shell hands the runner `0` |
| 4 — his quota is honoured | **REFUTED** | `founder_quota_ceiling` had no caller; `main()` read `cap = RSS_FRACTION * head` |
| 5 — the composition dominates | **UNPROVEN** | neither half was wired, so nothing was composed and no measurement exists |
| 6 — the spend gate's own rule | **REFUTED** | two routes reach a paid host while the gate believes billing impossible |
| 7 — atomic board lock | **REFUTED** on scope | refuses an unrelated repository; two boards in one repository overlap |

Existing guard: `python3 -m pytest bench/tests/test_cy_is_mechanical_2026-12-01.py -q` gave `2 failed, 51 passed` before my edits. Both failures are sandbox artefacts (the copy is not hard-linked to the live gate and the tree is not a git repository).

## strongest_falsification

The spend gate, because it touches money. Nothing left the machine; the "proxy" is a listener on 127.0.0.1.

```
$ python3 scripts/can_a_tripwired_run_still_bill_2026-12-01.py --suite-record <original>
control: tripwire refuses api.openai.com; gate believes impossible=True
route 1 proxy: listener received 'CONNECT api.openai.com:443 HTTP/1.1'; gate believed impossible=True
route 2 marker-without-behaviour: paid host resolved=True; gate believed impossible=True
route 3 restore-after-preflight: gate believed impossible=True at preflight, False after the restore
FALSIFIED: ... ['proxy', 'marker-without-behaviour']
```

- **Proxy route:** with `HTTPS_PROXY` set, the client resolves the proxy, so the paid host never reaches `getaddrinfo` and the tripwire is never asked.
- **Marker route:** `functools.wraps` copies `__dict__`, so any later wrapper of the resolver carries `_cdsfl_paid_tripwire` whether or not it still refuses.
- **Reach:** no proxy is set on this machine today (`env | grep -i proxy` was empty), so the proxy route is latent here.
- **Not shown:** I did not find a paid seat dispatched as a subprocess in this tree; that route is unverified, not cleared.

After the fix the same script prints `impossible=False` on both routes and exits 0. Route 3 is unchanged: the read is still taken at preflight, not at dispatch, as your docstring already discloses.

## defects

**D1. `hooks/chunk_the_board.py`, `_is_a_launch` / `cy_verdict` — launches missed.**
Every predicate searched the whole command string, so a flag, escape or scope word anywhere counted for the launch. Falsifier: `scripts/cy_gate_launch_forms_2026-12-01.py`.

| configuration | gate misses | sweeps that actually proceed |
|---|---|---|
| original gate, original runner | 17 of 30, Wilson [0.392, 0.726] | 17 of 30 |
| fixed gate, original runner | 3 of 30, Wilson [0.035, 0.256] | 3 of 30 |
| original gate, fixed runner | 17 of 30 | 0 of 30, Wilson [0, 0.114] |
| both fixed | 3 of 30 | 0 of 30 |

- Missed forms included `python3 -X dev <runner>`, `./scripts/<runner>`, `uv run`, `pypy3`, `python3 < <runner>`, `CDSFL_CHUNK_START=1` (the default, scoping nothing), a quoted `"0"`, the flag on a different command, and `--only` in a trailing comment.
- The 3 the fixed gate still misses are `$PY <runner>`, `xargs python3` and `runpy.run_path` in `-c`. No parser of shell text can resolve them.
- The form list is mine and adversarially chosen, so the intervals describe that list, not the rate in ordinary use.

**D2. Same file — legitimate commands refused: 4 of 17, Wilson [0.096, 0.473]; 0 of 17 after, Wilson [0, 0.184].**
- It refused bare `python3 scripts/chunked_board_2026-11-30.py`, which `CY_MESSAGE` recommends and which sets the flag itself at line 144.
- It refused `CDSFL_SWEEP_OK="1"`, a commit message naming the runner, and a heredoc naming it.
- `MESSAGE` recommended bare `python3 scripts/chunked_suite_2026-11-30.py`, which the cy rule refuses. I changed the message to carry the flag.

**D3. `scripts/chunked_suite_2026-11-30.py`, `main()` — the quota and the peak rule had no caller.**
`grep` found `founder_quota_ceiling` and `chunk_size_for_peak` only at their definitions and in the test. Falsifier: `test_the_quota_and_the_peak_rule_have_a_caller` in the new test file.

**D4. `scripts/suite_record.py:paid_dispatch_is_impossible` — as above.**

**D5. `hooks/pre-commit:177` — the lock is keyed on `TMPDIR`, not the repository.**
Falsifier: `scripts/is_the_board_lock_scoped_to_its_repository_2026-12-01.py`.
```
original: A. board live in x; hook in UNRELATED repository y: rc=1 REFUSED concurrent-board
          B. board live in x; 2nd board in x, different TMPDIR: rc=0 GOT_THE_LOCK -- 2 BOARDS OVERLAP
fixed:    A. rc=0 GOT_THE_LOCK    B. rc=1 REFUSED concurrent-board    C. rc=0
```
- A matters because `test_a_refusal_writes_its_cause` runs the real hook in a scratch repository with the inherited `TMPDIR`. Inside a board it now passes by reading `concurrent-board`, not the refusal it was written to observe.
- I found no permanent block. Every wedge I tried is bounded by the freshness window or fails open, including a lock path that is a file and an unremovable directory.
- The longest block is a SIGKILLed holder whose pid is reused: 4 × 6583 s ≈ 7.3 h at the last recorded duration.
- Not fixed: a second board arriving between `mkdir` and the pid write sees an empty holder, removes the lock and takes it. The window is microseconds; I did not reproduce it.

**D6. `bench/tests/test_cy_is_mechanical_2026-12-01.py:64` — the guard pinned a false refusal.**
It asserted `python3 scripts/chunked_board_2026-11-30.py --chunk 8` must be refused. I moved that case to the allowed list with a comment saying so. This is an edit to an existing test's expectation; reject it if you disagree.

## the other questions

**Quota arithmetic (3).** Reserve-as-additional-room does not double count: 174.1 + 256.0 = 430.1 MiB, ceiling 1238.1 at headroom 1668.2.
- Against the existing 0.60 fraction the quota is nearly inert. They cross at headroom = 430.1 / 0.4 = 1075.25 MiB; above that the fraction is tighter.
- Used alone it would raise the cap (1830.9 vs 1356.6 MiB at 2261).
- I report no proportion here, so no Wilson interval applies.

**Adaptive rule (4).** Monotone non-increasing, cannot oscillate (it never grows), and reaches a fixed point in at most n steps.
- Under an affine law peak = a + b·n it under-shrinks: SymPy gives n_rule − n_safe = a(a + bn − cap) / (b(a + bn)), positive whenever the peak exceeds the cap.
- Simulated through (1, 364.7) and (12, 1536.0): one breach before settling at cap 1238.1, two at cap 600, three at cap 300, where it stalls at n = 1.
- So: conservative in direction, not unjustified, but not one-step. Wolfram did not compute (the call hung and was killed), so the identity rests on SymPy alone.

**`answer_help` (5).** Safe. It still runs first under `__main__`; the only thing lost is the argv check at import, which was the defect.

**The growing guard (6).** Your instructed measurement cannot see the load.

`/usr/bin/time -l python3 -m pytest bench/tests/test_tonights_producers_are_reached_2026-11-10.py -q` reported:
- peak memory footprint: 35,947,840 bytes (34.3 MiB)
- maximum resident set size: 182,452,224 bytes (174.0 MiB)
- it hit a pytest Timeout at 330 s and did not complete

That figure covers the pytest parent only; the producers are subprocesses. Running each of the 15 `MUST_RUN` producers present here under `/usr/bin/time -l`:

| producer | peak footprint | max RSS |
|---|---|---|
| `a_derived_owed_line_is_cut_at_an_emphasis` | 488.7 MiB | 754.5 MiB |
| `which_of_his_routing_clauses_are_unbuilt` | 348.4 MiB | 280.2 MiB |
| `a_third_class_row_was_invisible_to_its_own_guard` | 174.0 MiB | 220.2 MiB |
| `the_topics_tools_on_the_projects_own_corpus` | no figure — killed at 75 s | — |
| the other 11 | ≤ 160 MiB | ≤ 181 MiB |

- Machine RAM is 8,589,934,592 bytes (8192 MiB), so the largest measured producer is about 6% of RAM.
- They run one at a time, so the file's peak is roughly the largest single producer, not the sum.
- I cannot rule on `SCAN_BYTE_BUDGET` from this: the one producer that timed out is the likeliest heavy one and has no figure. I wrote no fix.

**Your self-refutation (transcript readers).** Not re-measured; I ran out of budget before reaching it.

**Overlap rate (7).** 7 of 186 adjacent pairs overlap, 0.0376, Wilson [0.0183, 0.0756], over all 187 ledger rows with 10,887 s inside overlaps. The interval excludes 0, so overlaps are real. The hook's refusal text still types "6 of 149".

## fix_paths

- `hooks/chunk_the_board.py` — per-simple-command parse; board exempt; `MESSAGE` corrected
- `scripts/chunked_suite_2026-11-30.py` — `pauses_on_first_failure` as the runner's default; `cap = min(fraction, quota)`; peak rule emits a next-run chunk size
- `scripts/suite_record.py` — probes every paid host, refuses on any proxy, returns False on any doubt
- `hooks/pre-commit` — lock in the git common directory, `TMPDIR` fallback outside a repository
- `bench/tests/test_cy_is_mechanical_2026-12-01.py` — one case moved (D6)
- `bench/tests/test_cy_launch_forms_2026-12-01.py` — new, 9 passed
- `scripts/cy_gate_launch_forms_2026-12-01.py`, `scripts/can_a_tripwired_run_still_bill_2026-12-01.py`, `scripts/is_the_board_lock_scoped_to_its_repository_2026-12-01.py` — the falsifiers

Regression runs:
- `test_the_spend_gate_measures_possibility` — 13 passed.
- `test_the_board_lock_binds` — 10 passed, 1 failed on a missing `.git/hooks`.
- `test_the_board_and_suite_are_chunked` — 27 passed, 1 failed on the hard-link check.
- The cy guard against the sandbox gate — 53 passed, 1 failed on git tracking.

Not run: the runner's `main()` end to end. `REPO` is hard-coded to the real repository, so the `min()` cap and the next-run line are covered only by the AST caller test. The live gate at `~/.claude/hooks/` is untouched.

## WHERE I DISAGREE

1. **With the brief's framing of claim 1.** A gate over shell text cannot make attention non-load-bearing; three forms are opaque to any such parser. The runner's own default does it alone: 0 of 30 sweeps with the original gate left in place. By the founder's composability rule the single fix is preferred. I kept the cy rule in the gate because removal needs a committed measurement, but it is now redundant for the pause and I expect another seat to defend it.
2. **With claim 5's premise.** The peak rule cannot be applied inside a run: chunk indices are the resume key, so resizing mid-run makes `CDSFL_CHUNK_START=23` name different files. I wired it as a between-runs recommendation only.
3. **With "the sampled check missed 3 crossings".** `peak memory footprint` counts compressed memory and summed RSS does not, so 1536.0 against a 1231.1 RSS ceiling may be a metric mismatch, not a sampling miss. The same applies to the z3 UNSAT. I did not measure this; it is an inference from what the two fields count.
4. **With the instructed footprint method**, as above: it reads the parent and misses every producer.

## refutation_condition

- **D1:** a launch form in my list that the original gate refuses when driven, or a form where the fixed runner imports with `_STOP_ON_FAIL` false under no escape.
- **D3:** a call site for either function in the dispatched `main()`.
- **D4:** evidence that every paid seat ignores proxy settings (`trust_env=False` or equivalent) and that nothing wraps the resolver after install.
- **D5:** evidence that every board on this machine shares one `TMPDIR` and that no suite test runs the hook in a scratch repository while a board is live.
- **Disagreement 1:** a launch form that reaches dispatch without executing the runner's module-level code.

TRIAGE | Spend gate believes billing impossible via proxy or copied marker | severity=CRITICAL | escalate=NONE | why=a run that can bill passes a red-suite gate; fixed by probing every paid host and refusing on any proxy, latent on this machine today
TRIAGE | cy gate misses 17 of 30 launch forms | severity=CRITICAL | escalate=NONE | why=an unpaused sweep proceeds, which is the original defect; closed by making the pause the runner's own default
TRIAGE | cy gate refuses its own recommended board command | severity=CRITICAL | escalate=NONE | why=the refusal message names a command the gate refuses, making the gate the obstacle; fixed and guarded by a test
TRIAGE | Quota ceiling and peak rule had no caller | severity=CRITICAL | escalate=NONE | why=claims 4 and 5 described behaviour that main() never executed; now wired, but main() was not run end to end
TRIAGE | Board lock keyed on TMPDIR not repository | severity=CRITICAL | escalate=NONE | why=two boards in one repository overlap across sessions and unrelated repositories are refused; moved to the git common directory
TRIAGE | Existing guard pinned a false refusal | severity=NON_CRITICAL | escalate=NONE | why=I inverted one test expectation and declared it; reviewer should confirm the edit rather than take it on trust
TRIAGE | Peak footprint and sampled RSS are different metrics | severity=NON_CRITICAL | escalate=NONE | why=the missed-crossings and z3 claims may compare unlike quantities; inferred from field definitions, not measured
TRIAGE | Growing guard footprint unmeasurable by instructed method | severity=NON_CRITICAL | escalate=NONE | why=time -l reads only the pytest parent; the one producer that timed out has no figure, so no SCAN_BYTE_BUDGET ruling
TRIAGE | Lock race between mkdir and pid write | severity=NON_CRITICAL | escalate=NONE | why=an empty pid file is treated as stale so a second board can take the lock; microsecond window, not reproduced, not fixed
<!-- verbatim-end -->

---


## Seat `cc2` — verbatim reply

Route claude_cli, ok=True, 12301 characters, 93 tool calls, 1624.2 s.

The reply is reproduced in full and unedited. Under the founder's standing
instruction, external and adversarial findings are presented in full and
unfiltered, never summarised in place of the full output.

---
<!-- verbatim-begin: cc2 (panel cy_and_gates_2026-12-01) -->
## Panel seat verdict: the cy gate, the quota, the spend gate and the board lock

Everything below comes from commands I ran in the sandbox. I found four material defects, wrote a fix for each at its real path, and showed each falsifier failing before the fix and passing after.

### verdict
- **CLAIM 1 (the gate forces the pause): REFUTED as dispatched, fixed.** The runner's own pause message told the reader to resume with a bare `CDSFL_CHUNK_START={i}`. The gate let that through, because it counts `CDSFL_CHUNK_START=` as a scoped run. But that variable runs from chunk START to the last chunk, so a resume never pauses at the next failure. `python3 -X dev …` and `python3 -W ignore …` also got through, because the backward walk stopped on the flag's argument. Separately, the gate refused `python3 scripts/chunked_board_2026-11-30.py`, which is the remedy its own CY_MESSAGE recommends. The board can never sweep unpaused: it sets `env["CDSFL_CHUNK_STOP_ON_FAIL"] = "1"` unconditionally at line 144.
- **CLAIM 2 (a mention is not a launch): CONFIRMED** for the import, `-c`, `bash -lc` and `cd &&` forms.
- **CLAIM 3 (a falsy-looking value is falsy): CONFIRMED.** `CY_FALSY` and `FALSY` are the same tuple, and `=0` and `=off` are refused.
- **CLAIM 4 (his quota is honoured): REFUTED, fixed.** `founder_quota_ceiling` was never called. `main()` still used `cap = RSS_FRACTION * head`, which leaves him only 0.4 × head. That is below his 430.1 MiB reserve whenever head is under 1075.25 MiB (0.4h = 430.1 gives h = 1075.25). The reserve-as-additional-room arithmetic itself is sound and does not double count.
- **CLAIM 5 (the composition dominates either part): UNPROVEN.**
  - `chunk_size_for_peak` has no caller either. Only the test file reaches it, so the "composition" was never executed.
  - The rule itself cannot oscillate. It returns `n` when the peak is within the cap, and `floor(n·cap/peak) < n` otherwise. The sequence is monotone non-increasing and bounded below by 1, so it always converges. Driven runs: an affine peak law went 40 → 39 and stayed; a superlinear one went 40 → 13 and stayed.
  - It can stall at a fixed point that still breaches the cap: once n = 1 it cannot shrink further. And `chunk_size_for_peak(12, 5000, 0.0)` returns 12: at the tightest headroom it does not shrink at all.
  - Its input is also wrong for subprocess-heavy files (see question 6).
  - I did not wire it in. Resizing chunks mid-run changes chunk indices, and the resume index (`CDSFL_CHUNK_START`) depends on them staying fixed. That needs a design decision, not a one-line patch.

### strongest_falsification
The spend gate (CLAIM 6). With a proxy configured, a paid host leaves the process while the tripwire is installed, and the gate decides no spend is possible. The command was `python3 /tmp/seat_fz/falsifier_proxy.py`: it binds a local socket, sets `HTTPS_PROXY`, calls `RSE.install_paid_tripwire()`, then `urllib.request.urlopen("https://api.anthropic.com/")`.
```
gate believes impossible: True | tripwire fired: False | proxy received: CONNECT api.anthropic.com:443 HTTP/1.1
FALSIFIED: paid host egressed via proxy with the tripwire installed and the gate waived
```
The tripwire only patches `getaddrinfo` in this process, which resolves only the proxy's name; the proxy resolves the paid host. After the fix the same script prints `gate believes impossible: False … clean`.

A second route is latent: a subprocess does not inherit the patch. Driven, the child process reported `_cdsfl_paid_tripwire` False while the parent's gate said impossible. I found no paid seat dispatched by subprocess in `reference_runner_v3.py`, so I did not fix that route.

### defects
1. **Resume and flag forms let an unpaused sweep through** (CRITICAL).
   - Where: `hooks/chunk_the_board.py` lines 96–97 (`_SCOPED`) and lines 153–154 (the walk); the bare resume message is at `scripts/chunked_suite_2026-11-30.py:657`.
   - What breaks: `CDSFL_CHUNK_START=23 python3 scripts/chunked_suite_2026-11-30.py` exits 0, as do the `-X dev` and `-W ignore` forms, and each sweeps unpaused.
   - Falsifier: `/tmp/seat_fz/falsifier_gate.py`. Before the fix it printed `FALSIFIED` for these four forms and raised `AssertionError`; after, `clean`.
2. **The gate refused the board launcher it recommends** (CRITICAL, because it is a false refusal of legitimate work).
   - Where: `hooks/chunk_the_board.py:65`.
   - What breaks: `python3 scripts/chunked_board_2026-11-30.py` exits 2.
   - Falsifier: same script.
   - The existing test asserted this refusal (`… chunked_board_2026-11-30.py --chunk 8` in the must-refuse list). I moved that case to the must-allow list because the test was asserting the defect. Reviewers should know a test was rewritten.
3. **His quota was not wired into the run** (CRITICAL).
   - Where: `scripts/chunked_suite_2026-11-30.py`, the first lines of `main()` (`cap = …`).
   - What breaks: at head 900 MiB and `CDSFL_CHUNK=1` the run started and left him 360.0 MiB against a 430.1 MiB reserve.
   - Falsifier: `/tmp/seat_fz/falsifier_quota.py`, which drives `main()` with a stubbed `run_files`. Before the fix it printed `FALSIFIED`; after, `ceiling handed to run_files 469.9 MiB; left for him 430.1 MiB … clean`.
   - The new test class `TestHisQuotaReachesTheLiveCeiling` failed 3 of 4 cases with the fix reverted and passed all 4 with it restored.
4. **The spend gate is waived under a proxy** (CRITICAL; this one is about money).
   - Where: `scripts/suite_record.py:320`.
   - Falsifier: above. A new test was appended to `bench/tests/test_the_spend_gate_measures_possibility_2026-12-01.py`; together with `test_suite_record_2026-09-20.py`, 37 passed.
5. **Two boards still overlap despite the lock** (CRITICAL under B217).
   - Where: `hooks/pre-commit:177`, where the lock lived at `${TMPDIR:-/tmp}/cdsfl_board.lock`.
   - What breaks: a sandboxed shell, a GUI git client and a terminal can each have a different `TMPDIR`, so two boards take two different locks.
   - Falsifier: `bash /tmp/seat_fz/falsifier_lock.sh` printed `second: holds …/B/cdsfl_board.lock (not refused)` then `FALSIFIED`. After the fix the second board prints `REFUSED -- board 13472 is already running` and the script prints `clean`.
   - The lock is now `${CDSFL_BOARD_LOCK_PATH:-/tmp/cdsfl_board.lock}`. The override is used by the existing lock test, which isolated itself through `TMPDIR` and now sets this variable instead. Lock test: 11 passed. The 1 failure is `test_the_hook_git_actually_runs_is_the_one_we_edited`, which needs a `.git` directory the sandbox does not have.
   - I found no permanent wedge. Every non-live state is taken over or fails open. The only extended block needs a recycled pid held by a long-lived process whose command contains `pre-commit`; I reasoned that from the code and did not execute it.
6. **The post-hoc peak does not see subprocess memory** (NON_CRITICAL while `chunk_size_for_peak` has no caller).
   - Where: the `PEAK` regex in `scripts/chunked_suite_2026-11-30.py`.
   - What breaks: on the producers guard, `peak memory footprint` read 43,500,864 B (41.5 MiB) while `maximum resident set size` read 478,035,968 B (455.9 MiB), because the producers run as subprocesses. Not fixed.

The cy test file, with its gate path pointed at the repository copy, gives 60 passed and 1 failed; the failure is the git-tracking check (the sandbox is not a git repository). Unmodified, it drives `~/.claude/hooks/…`, the live hook outside this sandbox, so in the sandbox it does not test the repository file at all. I did not touch the live hook.

### The other questions
- **Overlap rate.** Reading the ledger's `at` as each board's end time: 7 of 186 adjacent pairs overlap, Wilson 95% [0.0183, 0.0756], across 187 rows. That is clearly not zero.
- **Gate coverage.** Of the 11 genuine unflagged launch forms I constructed, the gate missed 8 before the fix (Wilson [0.434, 0.903]) and misses 5 after ([0.213, 0.720]). The forms were chosen adversarially, so these intervals describe my test set, not real traffic. The 5 still missed are a launch through a variable (`S=…; python3 $S`), `uv run`, a stray `--list` or the flag text appearing in another command of the same line, and the flag printed by `echo`. All are deliberate evasions, not habitual forms. The fix for them is shlex parsing per shell command, which is not the simplest sufficient fix, so I left them unfixed.
- **Question 5 (`answer_help` moved into `__main__`): safe.** `python3 scripts/chunked_suite_2026-11-30.py --help` still prints usage and exits 0.
- **Question 6 (the growing guard).** Command: `/usr/bin/time -l python3 -m pytest bench/tests/test_tonights_producers_are_reached_2026-11-10.py -q`. Result: `41 passed in 422.34s`, max RSS 455.9 MiB, peak footprint 41.5 MiB, on a machine with 8,589,934,592 B of RAM. That is 5.6% of RAM at its largest reading. In this sandbox the file is bound by time (7 minutes), not memory. The footprint field the brief prefers is the wrong instrument for it, since it measured only the pytest parent. I cannot rule on whether `SCAN_BYTE_BUDGET` is sufficient without his corpus size; reusing it is the simplest candidate only if the 7 corpus readers are what grows.
- **The transcript-reader refutation:** I did not measure it, so I neither confirm nor dispute it.

### fix_paths
- `hooks/chunk_the_board.py`
- `scripts/chunked_suite_2026-11-30.py`
- `scripts/suite_record.py`
- `hooks/pre-commit`
- `bench/tests/test_cy_is_mechanical_2026-12-01.py`
- `bench/tests/test_the_spend_gate_measures_possibility_2026-12-01.py`
- `bench/tests/test_the_board_lock_binds_2026-12-01.py`

### refutation_condition
- **Defect 1:** a run of `CDSFL_CHUNK_START=k` without the flag that pauses at a later failing chunk.
- **Defect 2:** any code path in `chunked_board_2026-11-30.py` that reaches the suite runner without setting the flag.
- **Defect 3:** a caller of `founder_quota_ceiling` in the dispatched `main()`.
- **Defect 4:** evidence that every paid client in the runner ignores the proxy environment (for example `trust_env=False` everywhere).
- **Defect 5:** evidence that every board is launched under one identical `TMPDIR`.

### WHERE I DISAGREE
- **With the brief on CLAIM 5.** The brief presents a composition that does not exist: neither half of it was wired into the runner, and the stated property (chunks whose post-hoc peak exceeds his reserve) cannot be measured with the field the rule uses. That field reported 41.5 MiB against a 455.9 MiB tree on the producers guard.
- **With the brief's instrument preference.** "Peak memory footprint" exposed churn in a single process; it hides the memory of subprocesses.
- **With the existing test.** It encoded the refusal of the board launcher as correct; I changed that case and expect a seat that defers to the test to disagree.
- **On the proxy fix.** Another seat may call it a narrowing that brings back the dry-run deadlock on machines with a system proxy. I accept that cost: refusing wrongly costs a run, while allowing wrongly costs money.

TRIAGE | CHUNK_START and -X/-W launches bypass the cy pause | severity=CRITICAL | escalate=NONE | why=a resumed or flag-prefixed run sweeps every later chunk unpaused, the exact defect cy exists to stop
TRIAGE | gate refuses chunked_board, its own recommended remedy | severity=CRITICAL | escalate=NONE | why=false refusal of a launcher that hard-sets the pause flag; a gate that blocks its own remedy gets switched off
TRIAGE | founder_quota_ceiling has no caller in main() | severity=CRITICAL | escalate=NONE | why=live ceiling left 360.0 MiB of a 430.1 MiB reserve at head 900; the quota was never enforced
TRIAGE | spend gate waives check when a proxy carries paid traffic | severity=CRITICAL | escalate=SPEC_OR_PERFORMANCE | why=CONNECT api.anthropic.com reached a proxy with tripwire installed while gate declared no spend possible
TRIAGE | board lock path follows TMPDIR so two boards overlap | severity=CRITICAL | escalate=NONE | why=different TMPDIR per shell gives different lock paths; second board ran while first held its lock
TRIAGE | post-hoc peak field misses subprocess memory | severity=NON_CRITICAL | escalate=NONE | why=footprint 41.5 MiB vs max RSS 455.9 MiB on producers guard; chunk_size_for_peak would be fed an undercount
<!-- verbatim-end -->

---


Written under CDSFL note standard v2.0 (26 November 2026).
