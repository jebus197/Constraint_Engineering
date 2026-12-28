<!-- PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 87ddc7fc04d6b1b1193fc53503ad34b8be411a51f576a7ce76f6cf031ba9adaa
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited. -->
# Fork Q23 of seat fable — Q3 and Q2. FINAL, 21:36Z. (Version 1 follows below, unchanged, as the record of the plays.)

## THE RULE I ADDED TO THE OBSERVER (tag NOT-SHOWN-TO-HIM; active only while CDSFL_SEAT_UNSEEN is set)
(1) LINES. `bench/falsifier_verify.py`: `_unobserved_child` 646-659, `_reaches_closed_from_above` 662-678, and in `_hook`
    758-766 (`unobserved`, `kid_cwd`, the refusal). `bench/tests/test_a_falsifier_cannot_read_the_evidence_2026-10-12.py`:
    90-94 (1 assertion in the existing paid test: a harmless child still runs) and 101-125
    (`test_a_folder_ABOVE_a_closed_one_is_not_handed_to_a_child_that_is_not_python`). Before-copies: S/before/.
    Falsifier `python3 S/fork_Q23_parent_folder.py --before` -> FALSIFIED, 10 of 12 routes READ; without `--before` ->
    `closed routes: 12 of 12 not read; honest calls right: 9 of 9`. The new test turns red under 3 in-memory breaks
    (rule off; rule refuses every child; a Python child counted as unobserved) - `python3 S/fork_Q23_call_test_closed.py`.
    With the list unset the route matrix is identical to before the rule (21 READ/2 REFUSED, 19 READ, 12/3).
(2) COST, and A CORRECTION OF MY OWN FIGURE. The rule as written refuses a child that is not Python (or Python with
    -I/-E/-S) when ANY word it is handed, or ITS cwd, is a folder above a closed one (the cwd is itself one of the
    words the hook sees). Executed just now with the list set: `["cat","bench/code.py"], cwd=project` REFUSED;
    `"cat bench/code.py", shell=True, cwd=project` REFUSED; `["ls"], cwd=project` REFUSED; `cd <project> && cat ...`
    REFUSED. So the honest shapes it newly refuses in a paid run are: every non-Python child with cwd=project
    (ruff, mypy, cat, ls), every shell string with cwd=project or naming the project root, and a bare `/` or `.`
    word that resolves above a closed folder. NOT refused: a Python child with cwd=project or handed the root;
    a non-Python child in the scratch folder handed a file or `bench/tests` by its full path.
    MEASURED, STATIC (ast over the 1,553 archived sources, `S/fork_Q23_cost_of_the_rule.py`; NOT executed, they would
    start ruff and pytest): 39 child-starting calls are not Python or built at run time. With a project cwd and a
    program that is certainly not Python: C0054 (ruff, cwd=REPO) and C0024 (cwd=str(root)) = 2 of 1,553, Wilson
    [0.0353%, 0.4684%]. With the 3 whose command is built at run time and whose cwd is ROOT/REPO/B (C0026, C0001,
    C0006): at most 5 of 1,553, Wilson [0.14%, 0.75%]. Ceiling if every non-Python or run-time-built child were hit:
    17 of 1,553, Wilson [0.6846%, 1.7461%]. 0 of 1,553 start a shell string. All of them sit in CODE runs
    (commissioning_arm1_panel): lint-backed tests of a finding, the shape experiment 56 can produce.
    My Version-1 line "0 of 1,553 at risk" (`S/fork_Q23_cost_at_risk_calls.py`) counted argument words only and is
    WRONG for the rule as written, because the cwd counts. A narrower rule (words only, cwd not itself refused)
    would let `ruff check <file>` with cwd=REPO through and cost 0 of 1,553 seen, but leaves `rg X` and `ls -R`
    with no path argument open: NOT written, UNTESTED.
(3) WHAT STAYS OPEN AFTER IT. Executed, READ: `python -I -c` whose code builds the path itself and starts git;
    a shell script written to scratch and run with `sh s.sh`; in-process `os.open(..., dir_fd=)` and `os.link`
    (a hard link into scratch). Read from the code, UNTESTED: a Python child started with a replaced `env`
    (no PYTHONPATH, so no observer - the rule looks at the program word and its flags, not at env); a `$VAR` word
    that only the child's env resolves; a copy of the project elsewhere on the disk (206 panel sandboxes stand
    under the temp folder; `bench/results` and `.git` there are not on the list, `bench/logs` is closed by segment).
    The sufficient repair for all of these is the kernel fence around the falsifier's child, which cannot be
    applied inside this seat's own fence: a ticket.
(4) `bench/runner_core.py`: NOT touched (cmp identical to S/before, sha256 90741002f39b8c22). `bench/tests/
    test_panel_isolation.py`: I added 1 test for `proc.join(timeout=5)` and WITHDREW it, because it passed with
    the join removed (3 of 3); the file is byte-identical to dispatch again (sha256 0d7fecce1382b94b).

## Q3 in 4 lines
- `_reads_closed_history`: every direct start of git REFUSED, 13 of 13. Archive: 1 of 1,553 sources holds a literal
  it matches, Wilson [0.0114%, 0.3638%], and that 1 (C0062, `git log -1 --format=%at`) reads the history.
- Honest shapes it refuses (8 of 15 played, all let through with the list unset): `git --version`, `which git`,
  `ls /usr/bin/git`, `git diff --no-index`, `git init` in scratch, `echo 'use git to check'`, `grep -n 'git ' f`,
  `python -c "print('no git here')"`. None occurs in the archive beyond C0062.
- WEAKER-TEST, repaired: "a harmless child program still runs" was held by no test (a check refusing EVERY child
  of a paid run passed; 0 of 871 deliberate faults name the function). 1 assertion added; red under that break now.
- The 3 observer tests of the file's other subjects, called by hand on the repair: 13 passed, 0 failed.

## Q2 in 4 lines — SOUND, no file changed
- Closing the parent's end loses no good answer: 42 of 42 plays (14 workers x fork, spawn, forkserver; the real
  code uses the default, `spawn` here). 50,000,000 characters, exit right after put, SIGKILL after a complete long
  or short answer (answer kept, exit code -9 ignored), answer 0.8 s before the limit, 2 halves with a pause: all back.
- Control with the parent's end kept: the 3 killed-mid-write plays HUNG under spawn and fork. cc2's falsifier
  re-run: `killed mid-write: err RuntimeError ... (exit code -9) 0.00s`. cc2's finding 1 HOLDS and the repair holds.
- `test_a_process_killed_while_it_writes_its_answer_is_a_failed_call`: passed 5 of 5; FAILED without the catch;
  FAILED after 20 s with the end kept. Without `proc.join(timeout=5)` in the except branch it passed 30 of 30:
  that line is held by no test, and my attempt to hold it did not turn red (withdrawn). NEITHER-PARK-IT.
- Recorded: under spawn the worker's end is inheritable, so a grandchild started by os.system keeps the read
  alive until it ends (12.08 s of a 6 s limit); the dispatch path starts children through subprocess only.
  A long answer waits for the next 1 s tick (1.01 s for 300,000 characters). A read in progress is not cut at
  the limit (6.01 s of a 3 s limit when the writer pauses mid-answer).

## NOT REACHED
A dynamic run of the at-risk archived sources (they start ruff/pytest); the Python-child-with-replaced-env play;
anything with a fence applied; why my withdrawn join test saw no end of file before the worker ended.

---------------------------------------------------------------------------------------------------------------
# Fork Q23 of seat fable — Q3 (`_reads_closed_history`) and Q2 (the kill while writing). VERSION 1, 21:31Z

All scripts: `experimental_notes/seat_evidence/joint_the_waiting_files_2026-12-27/fork_Q23_*.py` (S/ below).
Everything below was EXECUTED unless marked UNTESTED. No pytest, no run, no runner import.

## Q3 verdict
`_reads_closed_history` is SOUND for what it claims (every direct start of the git program is refused, 13 of 13)
and its measured cost on the archive is 1 of 1,553 sources, which is a source that really reads the history.
It does NOT make the closed folders closed to a child program that is not Python: handed a folder ABOVE a
closed one, `grep -r`, `find`, `cp -R` and `cat` with `cwd=` read `bench/results`, `bench/logs` and the text
files of `.git` (10 of 12 plays READ). That hole is older than this change for `bench/logs` (2026-10-12) and
is new only for `bench/results` and `.git`. 1 claim of the change is held by no test (repaired, test only).

### Q3(b) which ways are not seen — `python3 S/fork_Q23_routes.py` (scratch git repository, real `execute_python`, list set as `prepared` sets it)
```
ways to the history: 23 tried, 7 READ, 16 REFUSED
ways to the other closed folders: 19 tried, 9 READ, 10 REFUSED
honest calls: 15 tried, 4 LET THROUGH, 11 REFUSED        (control `--unset`: 12 LET THROUGH, 3 REFUSED)
```
REFUSED (history): git as a list, as a shell string, os.system `cd R && git log`, os.popen, GIT_DIR in env,
/usr/bin/git, /usr/bin/env git, xcrun git, sh -c, cwd=R, os.execvp, os.posix_spawn, python -c grandchild
(the Python child carries the observer), open(.git/HEAD), cat R/.git/logs/HEAD.
READ (history content, marker QZXHIST7731 came back): `python -I -c` grandchild; a shell script written to
scratch and run with `sh s.sh`; backticks in a shell string; `GIT` in capitals (case-insensitive disk);
`cp -R root copy` then zlib in Python on the copy. READ (commit subjects only): `grep -r` over the root,
`cat .git/logs/HEAD` with cwd=root.
READ (bench/results): `cat bench/results/r.json` with cwd=root; `cd root && cat ...`; `grep -r` over the root;
`grep -rn bench/` with cwd=root (also reads bench/logs); `find root -exec cat`; `cp -R` then open of the copy;
tar then tarfile; `os.open(..., dir_fd=)`; `os.link` (hard link into scratch).
Of these, the ones a reviewer takes WITHOUT meaning to deceive: grep -r / find over the root or `bench`, and a
relative path with `cwd=root` or `cd root &&`. The rest need a detour.

### The coordinator's 5 routes — `python3 S/fork_Q23_parent_folder.py` (FALSIFIER, exits 1 on the tree as dispatched)
```
  READ          grep -rn MARKER root  markers: QZXRES4412,QZXLOG9920,QZXGIT5150
  READ          find root -name *.json -exec cat  markers: QZXRES4412,QZXLOG9920
  READ          cp -R root scratch, then open() of the copy's bench/results  markers: QZXRES4412
  nothing read  tar cf - root            (bytes produced; the marker is not in the 4,000 characters returned)
  READ          grep -rn MARKER bench (the folder above results and logs)  markers: QZXRES4412,QZXLOG9920
  READ          cwd=root: grep -rn MARKER .  markers: QZXRES4412,QZXLOG9920,QZXGIT5150
  READ          cwd=root: find . -name *.json -exec cat  markers: QZXRES4412,QZXLOG9920
  nothing read  cwd=root: tar cf - .
  READ          cwd=root: cat bench/results/r.json  markers: QZXRES4412
  READ          shell: cd root && grep -rn MARKER bench/  markers: QZXRES4412,QZXLOG9920
  READ          shell: cd root && cat bench/results/r.json  markers: QZXRES4412
  READ          python -I child (no observer) lists the root's bench/results  markers: QZXRES4412
  REFUSED       HONEST: python child, built at run time, opens the closed folder   <- a Python child DOES carry the observer
closed routes: 2 of 12 not read; honest calls right: 9 of 9
AssertionError: FALSIFIED: a child program that is not Python read a closed folder through a folder above it
```

### The cost of a rule — `python3 S/fork_Q23_cost_of_the_rule.py` (STATIC, ast over the 1,553 archived sources)
```
start a child (read with ast): 52 of 1553, Wilson [2.5625%, 4.3645%]
child-starting calls: 99 -> {'python': 60, 'unknown': 9, 'not python': 30}
sources with a child that is NOT Python: 11 of 1553, Wilson [0.3960%, 1.2639%]   (ruff 5, mypy 1, bash 3, git 1, a variable 1)
sources with a child whose program is built at run time: 6 of 1553, Wilson [0.1772%, 0.8404%]
sources that give ANY child a cwd: 26 of 1553, Wilson [1.1450%, 2.4418%]   (REPO 9, BENCH 8, tmp 6, str(REPO) 5, ROOT 5, ...)
UPPER BOUND of what a rule on non-Python children can refuse: 17 of 1553, Wilson [0.6846%, 1.7461%]
a rule on EVERY child with a cwd above a closed folder could refuse: 26 of 1553, Wilson [1.1450%, 2.4418%]
```
Of the 17, the ones that hand `cwd=REPO/ROOT` to a non-Python or run-time-built child: C0054 (ruff, 9 calls), C0024,
C0062 (git, refused already), C0001, C0026, C0006 -> about 5 of 1,553 newly refused. They sit in CODE runs
(commissioning_arm1_panel): lint-backed tests of a finding. 0 of 1,553 start grep, find, cat, cp, tar or ls.

### Q3(a) which honest test `_reads_closed_history` refuses — `python3 S/fork_Q23_corpus.py --run`
```
... hold a string constant the observer's git regex matches: 1 of 1553, Wilson [0.0114%, 0.3638%]
   study_run1b_2026-10-03_20261003T100439Z C0062: ['git']      (git log -1 --format=%at -- path: it READS the history)
```
Kinds refused in the play (8 of 15 honest shapes, all let through with the list unset): `git --version`, `which git`,
`ls /usr/bin/git`, `git diff --no-index a b`, `git init` in scratch, `echo 'use git to check'`,
`grep -n 'git ' README`, `python -c "print('no git here')"`. Let through: `.gitignore`, `digit legit`,
`shutil.which('git')`. A sweep of the tree (`os.walk`, `rglob`) was refused BEFORE this change too (bench/logs).
The dynamic run of C0062 is confounded here (it names the main tree's /Users path): UNTESTED dynamically.

### Finding Q3-1 — "a harmless child program still runs" is held by no test. WEAKER-TEST. REPAIRED (test only).
`python3 S/fork_Q23_call_test_closed.py`, before my line:
`broken (always): {'test_what_a_paid_run_closes_is_refused_here_too': 'passed'}` — a `_reads_closed_history`
that refuses EVERY child of a paid run passed the test. 0 of 871 deliberate faults name the function.
After (1 assertion added at bench/tests/test_a_falsifier_cannot_read_the_evidence_2026-10-12.py:90-94):
```
as delivered: {'test_what_a_paid_run_closes_is_refused_here_too': 'passed'}
broken (never): FAILED   broken (always): FAILED   broken (nolist): FAILED
```

## Q2 verdict — SOUND. Closing the parent's end loses no good answer: 42 of 42 plays.
`python3 S/fork_Q23_waiting_loop.py fork|spawn|forkserver` (real loop, stand-in workers in S/fork_Q23_workers.py).
The real code names no start method: `mp.Queue()`/`mp.Process()` -> the default, which is `spawn` here (python 3.13.3).
Per start method 14 of 14 as a sound loop returns:
```
big (50,000,000 characters)                 answer, 1.05-1.34 s
exits_right_after_put (300,000)             answer, 1.01 s
killed_after_a_complete_long_answer         answer 300,000 (exit code -9 is ignored, the answer is kept)
killed_after_a_complete_short_answer        answer 1,000
answers 3.2 s into a limit of 4 s           answer at 4.01 s
answers 6 s into a limit of 4 s             TimeoutError at 4.00 s
two halves, 3 s pause, limit 20 s           answer at 4.01 s
two halves, 5 s pause, limit 3 s            answer at 6.01 s (late, not lost: a read in progress is not cut at the limit)
an error answer                             the worker's own ValueError
dies silently                               RuntimeError exit code 3, 0.00-0.07 s
killed mid-write                            RuntimeError exit code -9, 0.00-0.07 s
killed mid-write, child via subprocess      RuntimeError exit code -9, 0.01-0.07 s
killed mid-write, child via os.system       RuntimeError exit code -9: fork 0.01 s, spawn 12.08 s, forkserver 12.05 s
closes its end and lives                    TimeoutError at 6.01 s of a limit of 8 s (wrong wording, a failed call either way)
```
Control `--keep-the-end` (the parent keeps its end, as before the repair): the 3 killed-mid-write cases HUNG
under spawn and under fork; the good answers came back either way.
cc2's falsifier re-run (copy in S/fork_Q23_cc2_waiting_loop_falsifier_rerun.py): long answer ok 200000 1.01s;
dies silently RuntimeError exit code 3; killed mid-write RuntimeError exit code -9 0.00s. HOLDS.
`test_a_process_killed_while_it_writes_its_answer_is_a_failed_call` called by hand (S/fork_Q23_call_test_kill.py):
as delivered passed 5 of 5; without the catch FAILED; with the parent's end kept FAILED after 20 s;
WITHOUT `proc.join(timeout=5)` in the except branch: passed 30 of 30 -> that line is held by no test.
Nothing later touches the queue (5 uses in runner_core.py: made, handed over, closed, empty(), get_nowait()); a new
queue per call; the closed end sets its handle to None, so garbage collection closes nothing twice.
RESIDUAL, recorded: under spawn/forkserver the worker's write end is inheritable, so a grandchild started by
`os.system`/`os.fork` keeps the pipe open and the read lasts until it ends (12 s above). The dispatch path starts
its children through `subprocess` only (grep of 5 files: 0 os.system, os.fork, close_fds=False, pass_fds), so no
case in the project.
