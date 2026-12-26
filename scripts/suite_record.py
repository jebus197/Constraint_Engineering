#!/usr/bin/env python3
"""The last full-suite measurement, recorded so `sv` can CITE it instead of re-running.

FOUNDER, 2026-09-20: *"sv normally takes minutes? Hopefully we aren't looking at
hours?"* It was looking at 23 minutes, because the SESSION STATE block quotes a
suite figure and I re-ran the whole suite to make that figure fresh. Nothing
required that. The A23 guard requires a suite figure to NAME A PRODUCER a reader
can re-run; it does not require the run to have happened during this `sv`.

So the full run writes a record here, and `sv` cites it: commit, date, counts,
exit code, wall clock, whether the tree was clean, and the exact command. The
figure then travels with its producer by construction rather than by my
remembering to paste one, which is `measured-rate-travels-with-its-script`
applied to the 1 number a post-compaction reader trusts most.

  record   -- parse a finished pytest log and write the record
  cite     -- print the sentence `sv` puts in the state block
  check    -- exit 3 if the record is older than HEAD (for launchers)

Writes only `resources/suite_record.json`, and only under `record`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
RECORD = REPO / "resources" / "suite_record.json"
COMMAND = "python3 -m pytest bench/tests/ -q --netguard-strict"

#: ★ WHAT A RECORD COVERED, 2026-12-09, AND WHY IT HAD TO BE NAMED.
#: This file is called `suite_record` and `validity_refusal` called its subject
#: "the full-suite record", while `record()` happily stores a log from ANY
#: pytest run -- including a CHUNKED BOARD sweep, whose own declared command
#: ends "(N chunk(s), NOT the full suite)". Nothing distinguished the 2, and on
#: 2026-12-09 the orchestrator read the suite wording, silently REWROTE an
#: agreed plan item from "the full board" to "the full SUITE", and would have
#: spent 4.77 h of the founder's machine per attempt on a run nobody asked for.
#: He caught it. The repair is that a record STATES ITS SCOPE and the gate
#: STATES WHAT IT REQUIRES, so the 2 can never again be read as one thing.
#:
#: DERIVED FROM `command`, WHICH EVERY RECORD ALREADY CARRIES -- old records
#: included -- so this is not a schema migration and no stored record becomes
#: unreadable.
BOARD_POPULATION = "board"
SUITE_POPULATION = "suite"
#: ★ NO `REQUIRED_POPULATION` CONSTANT, AND ITS ABSENCE IS DELIBERATE --
#: REMOVED 2026-12-09 ON HIS CORRECTION, HOURS AFTER I ADDED IT. I set it to
#: "board" on his ruling and gave this module a `covers_requirement` that let a
#: BOARD result satisfy a gate reading `resources/suite_record.json`. His words:
#: "The board and the suite are clearly 2 different things! You even recently
#: explained this to me!" He is right. 373 of 1016 files is a CENSUS ratio of
#: 0.632874 off the board, and putting both answers in one artefact with a
#: label on them is still one artefact. 2 different things want 2 records, and
#: choosing that structure is HIS decision, not a constant I introduce while
#: he is reading a plan.
#: WHAT THIS MODULE DOES NOW: it SAYS what a record covered. It does not decide
#: what an experiment requires. That decision is open -- ticket raised.


def population_of(command: str) -> str:
    """Which file population did the run that produced `command` cover?

    ★ THE ORDER OF THESE 2 TESTS IS THE WHOLE FUNCTION. The chunked runner
    writes "(N chunk(s), NOT the full suite)" for a scoped sweep, and
    "# full suite in N chunk(s)" for the real thing. "NOT the full suite"
    CONTAINS "full suite", so a naive classifier that asks about "full suite"
    first calls a BOARD sweep a SUITE sweep -- the exact shape this project
    already paid for when a verdict reader matched `NOT FALSIFIED` as
    `FALSIFIED`. Measured before this function was written: the naive order
    gets 2 of 3 real command strings wrong; this order gets 3 of 3 right.

    Returns "board", "suite", or "unknown". UNKNOWN IS NOT REFUSED here --
    every pre-2026-12-09 record classifies from its `command`, and 2 committed
    guards assert that a minimal green fixture carrying no command at all still
    reads GREEN. Refusing it would break them to close a hole no record is in.
    """
    c = (command or "").strip()
    if "NOT the full suite" in c or "CDSFL_CHUNK_FILES=" in c:
        return BOARD_POPULATION
    if "full suite" in c or c == COMMAND:
        return SUITE_POPULATION
    return "unknown"
#: A pytest tail is a list of `<count> <outcome>` tokens and a duration. It is
#: READ AS TOKENS rather than matched as a fixed sequence, and that is the
#: repair of 2026-09-20 rather than a style choice.
#:
#: THE DEFECT, found by an adversarial audit of the night's own commits and
#: reproduced before it was touched. The previous pattern hard-coded the order
#: `failed, passed, skipped, xfailed` and had NO GROUP FOR `error`. pytest
#: reports a fixture or teardown failure as a separate ERROR category printed
#: AFTER the passes, so `3 passed, 1 error in 0.17s` parsed as failed=0. record()
#: then derives `1 if failed else 0`, so a run pytest exited 1 on was recorded
#: GREEN -- and `gate()` would have released 4 paid seats against it. The same
#: rigidity read `8126 passed, 12 failed` as 0 failed, because the failed group
#: only matched BEFORE the passes.
#:
#: SO THE RULE IS NOW: read every token, and REFUSE on a token not in the table
#: below rather than silently scoring it 0. A count the parser cannot name is
#: exactly how this went wrong, and the next unmodelled outcome must be loud.
TOKEN = re.compile(r"(\d[\d,]*)\s+(failed|passed|skipped|xfailed|xpassed|"
                   r"errors?|deselected|warnings?|rerun|reruns)\b")
DURATION = re.compile(r"\bin ([\d.]+)s")
COUNT_WORD = re.compile(r"(\d[\d,]*)\s+([A-Za-z]+)")

#: An outcome that makes the run RED. `error` is here because its absence is
#: what defeated the spend gate.
RED_OUTCOMES = ("failed", "error", "errors")

#: Counted, reported, and not red.
GREEN_OUTCOMES = ("passed", "skipped", "xfailed", "xpassed", "deselected",
                  "warnings", "warning", "rerun", "reruns")

#: ★ THE SENTINEL A PARTIAL RUN WRITES, AND THE ONE DEFINITION OF IT.
#: `scripts/chunked_suite_2026-11-30.py` IMPORTS this name rather than spelling
#: its own copy, so the producer and this recorder cannot drift apart.
#:
#: THE DEFECT IT CLOSES, confirmed by execution on 2026-11-30 before this was
#: written. The chunked runner splits the suite into 83 pytest processes and
#: ends with a summed, pytest-shaped `CHUNKED AGGREGATE` tail. `parse()` takes
#: the LAST duration-and-token line, so that aggregate records correctly for a
#: COMPLETE run -- and equally correctly for a PARTIAL one. A run of chunks 80
#: to 83 under `CDSFL_CHUNK_ONLY` emits `48 passed in 45.00s`, which parsed as
#: failed=0 and derived exit code 0: 48 tests of about 18,400, recorded as a
#: GREEN FULL SUITE. The runner already printed `★ PARTIAL RUN ... must never be
#: recorded as one` and this recorder could not see it, so the warning was prose
#: addressed to a human while the machine recorded the opposite.
#:
#: WHY THAT MATTERS MORE THAN ITS SIZE. `bench/reference_runner_v3.py`'s
#: preflight REFUSES an experiment whose last full-suite record is not green, and
#: the only override is `RUNNER_SUITE_UNCHECKED=1`, which is forbidden here. So
#: this record is the single gate between a partially-verified harness and a run
#: whose result would have to be discarded. Re-running only the failing chunks is
#: the whole point of chunking, which puts this route on the ordinary path rather
#: than on an exotic one.
#:
#: REFUSING IS THE SAFE DIRECTION: this check only ever refuses MORE, never less,
#: and a refusal costs a re-run while a false green costs a discarded experiment.
PARTIAL_SENTINEL = "CDSFL_PARTIAL_RUN=1"
#: What a COMPLETE run writes, so the absence of the partial sentinel is a
#: positive statement rather than merely a missing string.
COMPLETE_SENTINEL = "CDSFL_PARTIAL_RUN=0"


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True,
                          text=True).stdout.strip()


def parse(log_text: str) -> dict:
    """Counts from a pytest tail. Returns {} when the log has no summary line.

    Raises SystemExit on a summary carrying an outcome word this parser does not
    model, because scoring an unknown token as 0 is precisely how a red suite
    was recorded green.
    """
    summary = None
    for line in log_text.splitlines():
        if DURATION.search(line) and TOKEN.search(line):
            summary = line              # the LAST such line is pytest's tail
    if summary is None:
        return {}

    # ★ ANNOTATED EXPLICITLY, 2026-11-02, and the 2 wider values are widened
    # DELIBERATELY below rather than by accident. The type checker reported 2
    # findings here -- a float and a list[str] assigned into a mapping it had
    # inferred as dict[str, int] -- and both were real: this record genuinely
    # holds 3 kinds of value. The counters stay int so `+=` below is checked
    # arithmetic rather than silenced, and the widening happens at 1 visible
    # point. `Any` was NOT used: it would make the checker pass by refusing to
    # look, which is the exact fault
    # bench/tests/test_a_clean_mypy_is_not_an_unchecked_one_2026-11-02.py exists
    # to catch. No behaviour changes: the returned mapping carries the same keys
    # and the same values as before.
    counts: dict[str, int] = {"passed": 0, "failed": 0, "skipped": 0,
                              "xfailed": 0, "xpassed": 0, "errors": 0,
                              "deselected": 0}
    for n, word in TOKEN.findall(summary):
        key = "errors" if word.startswith("error") else word
        if key in counts:
            counts[key] += int(n.replace(",", ""))

    # ANYTHING THE TABLE DOES NOT NAME IS LOUD, NOT SILENT.
    modelled = set(RED_OUTCOMES) | set(GREEN_OUTCOMES)
    unknown = sorted({w for _, w in COUNT_WORD.findall(summary)
                      if w.lower() not in modelled and w.lower() != "s"})
    if unknown:
        raise SystemExit(
            f"pytest summary carries outcome word(s) this parser does not "
            f"model: {unknown}. Refusing to record rather than scoring them 0 "
            f"-- an unmodelled count is how a red suite was recorded GREEN on "
            f"2026-09-19. Summary line: {summary.strip()!r}")

    # The record widens HERE, once, and says so.
    out: dict[str, object] = dict(counts)
    d = DURATION.search(summary)
    out["seconds"] = float(d.group(1)) if d else 0.0

    # ★ THE IDENTITIES, NOT JUST THE COUNT (2026-11-01). This record stored
    # `failed: 22` and nothing else, so a reader meeting `failed: 9` the next
    # night could not tell whether the 9 were a subset of the 22, 9 new ones, or
    # a swap -- and answering it took reading a prose report. That is the
    # "pin a set, not a count" defect, met for the 3rd time in one evening and
    # the 2nd time inside an instrument whose job is to report suite health.
    # pytest's own `short test summary info` block names every one of them.
    out["failed_tests"] = sorted({
        line.split(None, 1)[1].strip()
        for line in log_text.splitlines()
        if line.startswith(("FAILED ", "ERROR ")) and len(line.split(None, 1)) > 1})
    return out


def declares_itself_partial(log_text: str) -> bool:
    """Does this log state, in machine-readable form, that it is a partial run?

    Separated from `record` so a guard can EXECUTE the predicate against both
    the sentinel and a real log without writing a record -- `execute-do-not-grep`
    applied to the check whose failure mode is a false green.
    """
    return PARTIAL_SENTINEL in log_text


def record(log: pathlib.Path, exit_code: int | None, clean: bool | None) -> dict:
    log_text = log.read_text(encoding="utf-8", errors="replace")
    if declares_itself_partial(log_text):
        raise SystemExit(
            f"REFUSING to record {log}: it carries {PARTIAL_SENTINEL}, so the "
            f"run covered only part of the suite. Its summed tail is "
            f"pytest-shaped and would otherwise be recorded as a full-suite "
            f"result -- measured 2026-11-30, 4 of 83 chunks recorded as GREEN. "
            f"Run every chunk, or record nothing: the preflight that reads this "
            f"record is the gate between a partly-verified harness and a run "
            f"whose result must be discarded.")
    counts = parse(log_text)
    if not counts:
        raise SystemExit(f"no pytest summary line in {log}: nothing to record")
    if exit_code is None:
        m = re.search(r"PYTEST_EXIT=(\d+)", log_text)
        exit_code = int(m.group(1)) if m else (
            1 if (counts["failed"] or counts.get("errors")) else 0)
    if clean is None:
        clean = not _git("status", "--short")
    #: ★ THE COMMAND RECORDED IS THE ONE THAT RAN, 2026-11-30. This read
    #: `"command": COMMAND` unconditionally, so EVERY record claimed to come
    #: from the monolithic invocation whatever produced the log. That is the
    #: sole reason a chunked full-suite run could not be recorded: not that the
    #: run was unsound, but that the artefact would have misdescribed its own
    #: provenance. A log may now DECLARE its command and it is carried through;
    #: a log that declares none still records the constant, so every log in the
    #: archive records exactly as it did before.
    _declared = re.search(r"^CDSFL_RUN_COMMAND:[ \t]*(.+)$", log_text, re.M)
    _cmd = _declared.group(1).strip() if _declared else COMMAND
    out = {"command": _cmd,
           #: ★ STORED AS WELL AS DERIVABLE. `population_of` can always
           #: recompute it from `command`, so this field is a convenience
           #: for a human reading the JSON -- which is precisely the
           #: reader who mistook a board result for a suite result.
           "population": population_of(_cmd),
           "commit": _git("rev-parse", "--short", "HEAD"),
           "when": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "exit_code": exit_code, "tree_clean_at_record_time": clean,
           #: WHAT was tested, as the board's and the lane's records say it, 2026-12-23.
           #: The commit cannot: a repair made during the run is saved after it.
           "harness": _board_budget().harness_digest(), **counts}
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


def cite() -> str:
    """The sentence `sv` writes. It NAMES THE COMMAND, which is what the guard wants."""
    if not RECORD.is_file():
        return ("No full-suite record exists yet. Run "
                f"`{COMMAND}` and record it with "
                "`python3 scripts/suite_record.py record --log <file>`.")
    r = json.loads(RECORD.read_text(encoding="utf-8"))
    state = "GREEN" if r["exit_code"] == 0 else f"{r['failed']} FAILED"
    tree = "" if r.get("tree_clean_at_record_time", True) else \
        " The tree was NOT clean when this was measured, so the figure belongs to the run and not cleanly to the commit."
    return (f"**The last full-suite measurement, {state}, at `{r['commit']}` on "
            f"{r['when'][:10]}: {r['passed']:,} passed, {r['failed']} failed, "
            f"{r['skipped']} skipped, {r['xfailed']} xfailed, {r['seconds']:.2f} s, "
            f"pytest exit code {r['exit_code']}**, from `{r['command']}`. Cited, not "
            f"re-run: `sv` does not re-measure an unchanged tree.{tree}")


def stale() -> tuple:
    """(is_stale, why). A record older than HEAD describes a tree that has moved."""
    if not RECORD.is_file():
        return True, "no full-suite record exists"
    r = json.loads(RECORD.read_text(encoding="utf-8"))
    head = _git("rev-parse", "--short", "HEAD")
    if r["commit"] == head:
        return False, f"recorded at HEAD ({head})"
    behind = _git("rev-list", "--count", f"{r['commit']}..HEAD")
    return True, (f"recorded at {r['commit']}, HEAD is {head}"
                  + (f", {behind} commit(s) later" if behind else ""))


#: ─── THE COVERAGE LEDGER ─────────────────────────────────────────────────
#: ★ HIS ORDER, 2026-12-06, verbatim: "No we don't resume from chunk 1. That is
#: clearly nonsensical! It defeats the purpose of chunking to begin with, which
#: is that we shouldn't have to keep resuming the full board, or the suite from
#: the start after every failed chunk."
#:
#: HE IS RIGHT, AND THE DEFECT WAS A SYNTACTIC PREDICATE.
#: `scripts/chunked_suite_2026-11-30.py` decided partiality with
#: `partial=bool(_ONLY) or START > 1`, which asks WAS THE INVOCATION NARROWED
#: rather than WAS COVERAGE INCOMPLETE. A resume from chunk 21 was stamped
#: partial even when chunks 1 to 20 had just run green. And nothing could have
#: answered the right question, because the only state persisted across legs was
#: the FAILURE log: a chunk that PASSED left no trace, so there was no coverage
#: to stitch. This is the missing half.
#:
#: WHAT MAKES A STITCHED RUN SOUND: every chunk ran against the SAME SOURCE
#: STATE. The stitched result is then exactly what one monolithic run would have
#: produced, and no judgement enters. A DIGEST AND NOT AN MTIME, because a touch
#: that changes nothing moves mtime -- the same reason
#: `test_the_spoken_copy_is_not_older_than_its_record_2026-11-13.py` uses a
#: CONTENT time.
#:
#: ★ AND WHY THERE IS NO PER-CHUNK STALENESS RULE -- MEASURED BEFORE IT WAS NOT
#: BUILT. Producer: `scripts/can_a_resumed_suite_be_recorded_2026-12-06.py`.
#: 312 of 1011 test files CALL glob, rglob, iterdir, walk, scandir or listdir,
#: so they build their own subject set at RUNTIME and hold no literal path any
#: diff could match. Chunked at 6, **149 of 169 chunks = 0.881657** hold at
#: least 1, Wilson [0.824278, 0.922071] on 2 routes agreeing to 0.000e+00. So
#: after a source change a diff-derived staleness rule could clear only 20 of
#: 169 chunks = 0.118343. It buys almost nothing and would add a judgement
#: surface the bounded party controls, which `additive-standard` refuses and
#: which the board policy already forbids being called a board substitute.
#:
#: SO THE RULE IS: SAME SOURCE STATE, STITCH FREELY. DIFFERENT SOURCE STATE,
#: RE-RUN -- and the gap message SAYS SO with that measurement, instead of
#: refusing for a reason that was never the real one.

#: Generated paths a run writes itself. Digesting them would move the digest on
#: every chunk and refuse every stitch -- the shape recorded as `a guard can
#: write to the live file it guards`. Kept byte-identical to
#: `bench/confer_maths_panel_2026-09-05.py:_BATCH_EXCLUDE`, and a guard asserts
#: the 2 tuples are EQUAL by importing both rather than by reading either.
#: ★ `bench/logs/` IS DELIBERATELY ABSENT, AND THAT IS THE DIFFERENCE FROM THE
#: PANEL'S LIST. Found by the free panel, seat `cc2`, 2026-12-06, with an
#: executed falsifier, and reproduced here before adoption.
#:
#: `.gitignore:48` ignores `bench/logs/**`, but lines 50, 51, 58 and 59 NEGATE
#: that for `*report*.json`, `runner_state.json` and `*.PROVENANCE.jsonl` -- so
#: git SEES those, and live guards walk exactly them:
#: `bench/tests/test_a_declared_mode_is_reconciled_2026-10-18.py:399` rglobs
#: `*_report.json` over `bench/logs` and asserts on every report it finds.
#: Excluding the whole prefix made the digest blind to them, so a panel round
#: writing a report between 2 legs left the stitch completable while that
#: guard's population had changed. Reproduced: `git status` reported
#: `?? bench/logs/.../probe_report.json`, and the digest moved on neither its
#: creation nor an edit to it.
#:
#: ITS COST IS LOW AND THE FIGURE IS WEAKER THAN I FIRST WROTE IT. git reports
#: **0** dirty paths under `bench/logs` right now, against 6536 tracked files
#: there of which 79 match the guard's pattern, because the bulk is already
#: hidden by `.gitignore`.
#:
#: ★ I DESCRIBED THAT AS "COSTS NOTHING MEASURABLE" AND SEAT `fable` CORRECTED
#: IT IN THE JOINT ROUND OF 2026-12-06. It is a snapshot of an IDLE TREE, not a
#: measurement across a sweep. If any test leaves a git-visible `*report*.json`
#: or `runner_state.json` here DURING a sweep, every multi-leg stitch refuses.
#: That is fail-CLOSED and so not a false green, and it is UNMEASURED. What
#: would settle it: diff the git-visible paths under `bench/logs` across the
#: chunks of 1 real sweep. Ticket pf:141016b9d94c, the bench/logs zero-cost
#: claim was measured on an idle tree.
#:
#: ★ SO THE 2 LISTS ARE NOT THE SAME LIST AND MUST NOT BE ASSERTED EQUAL. The
#: panel's `_BATCH_EXCLUDE` exists to stop a BRIEF being refused by its own
#: logging; this one exists to stop a STITCH being refused by a run's own
#: output. Different purposes, so a parity test was the wrong invariant -- and
#: it was the guard that stopped `cc2` delivering the fix itself.
#: ★ `experimental_notes/seat_evidence/` IS ALSO ABSENT, FOUND BY SEAT `cc2` IN
#: THE JOINT ROUND OF 2026-12-06 AND REPRODUCED IN ISOLATION BEFORE ADOPTION.
#: It is NOT gitignored, it holds 489 `.py` files, and
#: `bench/tests/test_a_foldback_credits_the_origin_not_the_copy_2026-11-02.py`
#: rglobs `*.py` over it and asserts on their CONTENTS. A panel round HARVESTS
#: seat-written files into it, so a round run between 2 legs of a sweep changed
#: that guard's subject set while the stitch still accepted the earlier chunks
#: as green. Measured on a controlled probe: git reported
#: `?? experimental_notes/seat_evidence/zz_digest_probe/zz_probe_mod.py`, the
#: guard's population went 489 -> 490, and the digest moved on NEITHER its
#: creation NOR an edit to its contents.
#:
#: ★ AND cc2 HAD ARGUED FOR ALL 3 PREFIXES TOGETHER WHILE I ADOPTED ONLY 1.
#: Its blind reply named `bench/logs/`, `bench/tickets/` and
#: `experimental_notes/seat_evidence/` from consistency; I took `bench/logs/`
#: because it carried a falsifier and left the others as a ticket. The one cc2
#: could then test turned out to have the identical hole. Adopting part of an
#: argument from consistency is not adopting it.
#:
#: `bench/tickets/` STAYS, and the reason is named rather than assumed: a RUN
#: writes to the live ticket store, so digesting it would move the digest on
#: this runner's own bookkeeping. cc2 marked that ground SPECULATIVE and it is
#: carried as its own ticket rather than settled here.
SOURCE_EXCLUDE = (".cdsfl_tmp/", "bench/tickets/", ".pytest_cache/")

LEDGER_NAME = "suite_chunked_coverage.jsonl"

#: ★ INPUTS A GUARD READS THAT LIVE OUTSIDE THE REPOSITORY, so the digest can
#: see them. This is the project's OWN stated requirement, from the board policy
#: of 2026-11-23: the condition must digest the populations the guards
#: themselves walk, AT LEAST 1 OF WHICH IS OUTSIDE THE REPOSITORY. It went in
#: only after an isolated adversarial pass CONFIRMED the hole on 2026-12-06:
#: `bench/tests/test_recovery_memory_doc_repairs.py` decides by counting 410
#: files in the persistent-memory folder against a total stated in
#: `resources/MEMORY_EXCLUSIONS.md`, and a digest over tracked paths could not
#: see a single one of them. That is the 2026-11-23 board failure verbatim -- a
#: memory file written at 21:59 while a board ran from 21:12 -- now reachable
#: through a stitch instead of through 1 board.
#:
#: THE CONSEQUENCE IS DELIBERATE AND IS THE SAFE DIRECTION: writing a memory
#: file during a sweep now moves the digest and REFUSES the stitch. That is the
#: same discipline as `never edit the tree while a board runs`, extended to the
#: inputs that are not in the tree.
OUT_OF_TREE_INPUTS = (
    pathlib.Path.home() / ".claude" / "projects"
    / "-Users-georgejackson-Developer-Projects" / "memory",
)


def progress_dir() -> pathlib.Path:
    """Where a chunked run keeps what it needs to carry on after a stop.

    `.cdsfl_tmp` SINCE 2026-12-23, NOT THE SYSTEM TEMPORARY FOLDER: a restart empties
    that one, so a power cut in a run of hours lost its place. Writing here cannot
    disturb the run that writes: git ignores the folder and `SOURCE_EXCLUDE` keeps it
    out of the digest. `CDSFL_CHUNK_LOGDIR` moves all of it.
    """
    return pathlib.Path(os.environ.get("CDSFL_CHUNK_LOGDIR") or REPO / ".cdsfl_tmp")


def ledger_path() -> pathlib.Path:
    """Beside the failure log, in `progress_dir()`."""
    return progress_dir() / LEDGER_NAME


class GitUnavailable(RuntimeError):
    """git could not answer, so the source state is UNKNOWN.

    ★ RAISED RATHER THAN SWALLOWED, and the first version of this module
    swallowed it. `_git` discards git's exit code and returns whatever is on
    stdout, so a failed call returned "" and `source_digest()` happily hashed
    the EMPTY STATE -- collapsing to the fixed constant for sha256(b"\n"),
    identical on every machine and every tree. That is fail-OPEN: a run on an
    unknown tree would stitch into a run on a known one. An unknown source state
    must refuse, never agree.
    """


def _porcelain_records(repo=None) -> list:
    """Every path git reports as changed, parsed from NUL-separated porcelain.

    ★ `repo` IS OPTIONAL AND DEFAULTS TO `None`, NOT TO `REPO`, added 2026-12-08
    so the panel dispatcher's `batch_source_digest` can share this parser
    instead of keeping a second, blinder copy of it. `repo=REPO` in the
    signature would bind the module global AT DEFINITION TIME, which is the
    failure this project already recorded as `a default argument is bound at
    definition`: the 4 existing bare callers monkeypatch `sr.REPO`, and a
    definition-time default would silently ignore every one of them. Resolved
    at CALL time below.

    ★ THIS REPLACES `line[3:]` OVER `_git("status", "--porcelain")`, WHICH WAS
    WRONG IN 5 WAYS AT ONCE. All 5 were found by an isolated adversarial pass on
    2026-12-06 and every one is CONFIRMED by execution:

    1. `_git` returns `.stdout.strip()`. Porcelain's status field is 2
       characters and X is a SPACE for an unstaged-only change, so the FIRST
       line of ' M path' lost its leading space and `line[3:]` chopped 1
       character too many: rel became 'ench/tests/...'. That path does not
       exist, so it hashed as ABSENT and the file's CONTENT WAS NEVER READ --
       arbitrary edits to it did not move the digest. Measured on the live tree:
       1 of 9 paths mis-derived, and it was the 48-test guard file for this very
       mechanism. 7 of 9 rows carried a leading space, 0.777778, Wilson
       [0.452589, 0.936775] on 2 agreeing routes, so the blind first row is the
       COMMON case rather than a corner.
    2. The same strip defeated SOURCE_EXCLUDE for that first path: driving the
       stripping reader against ' M <prefix>...' admitted 5 of 5 excluded
       prefixes.
    3. A staged RENAME reports 'R  new -> old', so rel became 'new -> old',
       resolved to nothing and hashed ABSENT. Both paths are now hashed.
    4. An untracked DIRECTORY collapses to a single '?? dir/' row, so any number
       of files inside it were invisible. `-uall` expands them.
    5. A path with a space or a non-ASCII byte is QUOTED by git in the
       line-oriented format. `-z` emits raw bytes with no quoting at all.

    ★ WHAT I FIRST WROTE HERE WAS WRONG, AND THE FREE PANEL REFUTED IT. This
    read "WHY THE PANEL'S SIBLING WAS CORRECT AND THIS WAS NOT", on the grounds
    that `bench/confer_maths_panel_2026-09-05.py:batch_source_digest` reads
    `r.stdout.splitlines()` with NO strip and so never had defect 1. The first
    half is true. The conclusion is not.

    Seat `fable` drove BOTH functions over 1 scratch repository and found the
    panel's digest blind where this one now sees. Re-measured here before the
    correction was written, on SECOND changes to each subject -- a path hashed
    ABSENT yields a content-independent row, so its FIRST change moves the
    digest and only its second exposes the blindness -- the panel is blind on
    **4 of 5** cases: a path containing a space, the CONTENT of a file inside an
    untracked directory, a further file added to that directory, and the CONTENT
    of a staged-renamed file. Only the plain tracked path is visible to it.

    SO THE SIBLING WAS RIGHT ABOUT THE STRIP AND WRONG ABOUT THE REST, and the
    FFAFP work-queue bound C1 inherits that blindness. Raised as its own ticket
    rather than repaired here: its consumers are not traced, and widening a
    digest that gates every panel dispatch is not this batch's subject.
    `fable` reported 4 of 4 on its own case list; the exact count depends on
    which cases are tested, so the DIRECTION is the finding and no single ratio
    should be quoted as the figure.

    WHAT THE GUARD SHOULD HAVE ASKED: it compared the 2 exclusion TUPLES and
    found them equal, never comparing the 2 DERIVED DECISIONS.
    """
    repo = REPO if repo is None else repo
    r = subprocess.run(["git", "status", "--porcelain=v1", "-z", "-uall"],
                       cwd=repo, capture_output=True, text=True)
    if r.returncode != 0:
        raise GitUnavailable(
            f"git status exited {r.returncode}: {r.stderr.strip()[:200]}")
    #: `-z` terminates each record with NUL and performs NO quoting. A rename or
    #: copy record is followed by a SECOND NUL-separated field holding the
    #: original path, so the reader must consume it rather than read it as the
    #: next status record.
    fields = r.stdout.split("\0")
    out, i = [], 0
    while i < len(fields):
        rec = fields[i]
        i += 1
        if len(rec) < 4:
            continue                      # "" terminator, or a truncated row
        status, rel = rec[:2], rec[3:]
        if rel:
            out.append(rel)
        if status[0] in "RC" or status[1] in "RC":
            if i < len(fields) and fields[i]:
                out.append(fields[i])     # the ORIGINAL path of the rename
            i += 1
    return out


def source_digest() -> str:
    """16 hex chars naming the SOURCE STATE a chunk ran against.

    HEAD plus the CONTENT of every changed path, generated paths excluded. HEAD
    alone is insufficient (an uncommitted fix moves nothing); the working set
    alone is insufficient (a `git checkout` between chunks changes everything
    and reports a clean tree). Both, so neither route is blind.

    RAISES `GitUnavailable` when git cannot answer. The caller must then declare
    the sweep PARTIAL: an unknown source state may not agree with a known one.
    """
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                          capture_output=True, text=True)
    if head.returncode != 0:
        raise GitUnavailable(
            f"git rev-parse HEAD exited {head.returncode}: "
            f"{head.stderr.strip()[:200]}")
    acc = hashlib.sha256()
    acc.update(head.stdout.strip().encode() + b"\n")
    #: The out-of-tree inputs first, so their absence is distinguishable from
    #: their emptiness: a missing directory contributes a NAMED marker rather
    #: than nothing at all.
    for d in OUT_OF_TREE_INPUTS:
        if not d.is_dir():
            acc.update(str(d).encode() + b":NO-SUCH-DIR\n")
            continue
        for f in sorted(p for p in d.rglob("*") if p.is_file()):
            try:
                h = hashlib.sha256(f.read_bytes()).hexdigest()
            except OSError:
                h = "UNREADABLE"
            acc.update(str(f.relative_to(d)).encode() + b":"
                       + h.encode() + b"\n")
    for rel in sorted(set(_porcelain_records())):
        if not rel or rel.startswith(SOURCE_EXCLUDE):
            continue
        f = REPO / rel
        acc.update(rel.encode() + b":" + (
            hashlib.sha256(f.read_bytes()).hexdigest().encode()
            if f.is_file() else b"ABSENT") + b"\n")
    return acc.hexdigest()[:16]


def population_digest(rel_paths) -> str:
    """12 hex chars naming WHICH FILES, IN WHICH ORDER, a run speaks for.

    Coverage of chunk 7 of a 169-chunk suite says nothing about chunk 7 of a
    48-chunk board. Without this the 2 populations would stitch into each other.

    ★ ORDER-SENSITIVE, AND THE FIRST VERSION SORTED -- a CONFIRMED defect found
    by an isolated adversarial pass on 2026-12-06. The chunker slices
    `files[i:i+CHUNK]` in the order it was GIVEN, and `CDSFL_CHUNK_FILES` names
    a hand-written list that need not be sorted. So 2 different orderings of the
    same file set produced the SAME digest while chunk 7 meant different files,
    and their rows stitched into each other. Sorting here made the key
    permutation-invariant while the thing it keys was not.

    ★ NUL AS THE DELIMITER, not a newline. A POSIX path may contain a newline
    but never a NUL, so joining on "\n" let 2 genuinely different populations
    collide. The count is mixed in as well, so a prefix can never alias a whole.
    """
    #: ★ NO LENGTH PREFIX, AND IT WAS REMOVED RATHER THAN LEFT, 2026-12-06.
    #: A first version mixed `len(paths)` in "so a prefix can never alias a
    #: whole". Measured over 155 lists of LEGAL paths -- a POSIX path may hold
    #: any byte but NUL and '/' -- NUL-joining gives **0 collisions WITH and
    #: WITHOUT** the prefix, so no legal input can distinguish it: it is an
    #: addition nothing reaches, which `additive-standard` refuses in its
    #: symmetric form, and the mutation harness reported it as a permanent hole
    #: for exactly that reason. The same corpus collides on **24** pairs under a
    #: newline delimiter even WITH the prefix, so the prefix was not defence
    #: either. Producer:
    #: `scripts/is_the_population_length_prefix_reachable_2026-12-06.py`.
    paths = [str(r) for r in rel_paths]
    acc = hashlib.sha256()
    for r in paths:
        acc.update(r.encode() + b"\0")
    return acc.hexdigest()[:12]


def append_coverage(*, index: int, n_chunks: int, chunk_size: int,
                    population: str, digest: str, unknown: bool,
                    files: list, counts: dict | None = None,
                    elapsed: float = 0.0,
                    path: pathlib.Path | None = None) -> None:
    """One row per chunk that FINISHED, append-only.

    APPEND-ONLY for the reason the failure log is: the names it holds were lost
    once already and recovering them cost 11 chunks of re-running. A row is
    never rewritten, so a later leg cannot erase an earlier leg's evidence.
    """
    row = {"index": int(index), "n_chunks": int(n_chunks),
           "chunk_size": int(chunk_size), "population": population,
           "digest": digest, "unknown": bool(unknown),
           "files": [str(f) for f in files],
           "counts": dict(counts or {}),
           "elapsed": float(elapsed),
           "when": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
    lp = path or ledger_path()
    lp.parent.mkdir(parents=True, exist_ok=True)
    with lp.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")
        #: Flushed and closed per row. MEASURED 2026-12-05 on the failure log:
        #: with the handle held open the file read 0 bytes mid-run, so a run
        #: killed by `cy` lost its stamp entirely -- and `cy` kills runs by
        #: design. A ledger unreadable while a sweep is in flight cannot answer
        #: what to resume.
        fh.flush()


def read_coverage(path: pathlib.Path | None = None) -> list:
    """Every parsable row. FAILS CLOSED: an unreadable ledger yields none.

    A corrupt or absent ledger must mean NO COVERAGE, never assumed coverage,
    because the only error this mechanism may not make is declaring a partly
    verified harness green.
    """
    lp = path or ledger_path()
    rows = []
    try:
        text = lp.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return rows
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and isinstance(row.get("index"), int):
            rows.append(row)
    return rows


def stitched_counts(*, n_chunks: int, chunk_size: int, population: str,
                    digest: str, path: pathlib.Path | None = None) -> tuple:
    """(totals, chunks_covered, elapsed_sum) over the rows at this source state.

    ★ WHY THE TAIL MUST CARRY THESE AND NOT THE FINAL LEG'S OWN. A stitched
    complete run's last leg may have run 2 chunks. Emitting that leg's counts in
    a pytest-shaped tail would record about 200 tests as a green full suite --
    the SAME false green the partial sentinel was built to stop, arriving by the
    very route that makes stitching possible. Measured 2026-11-30 in its first
    form: 48 passed of about 18,400 recorded as a GREEN FULL SUITE. So a
    stitched run declares the SUMMED counts and the SUMMED duration, or it
    declares nothing.
    """
    #: ★ THE LAST ROW PER INDEX WINS, AND THE FIRST VERSION OF THIS FUNCTION
    #: TOOK THE FIRST -- A REAL DEFECT, FOUND BY READING THIS FIX RATHER THAN BY
    #: A FAILING TEST, AND CONFIRMED ON 2 TOOLS. The ledger is APPEND-ONLY, so
    #: one chunk may hold several rows at one source digest: a chunk that
    #: aborted and was then re-run clean is the ordinary case, and it is exactly
    #: the case his order of 2026-12-06 exists to serve.
    #:
    #: `coverage_gap` selects with `{r["index"]: r for r in mine ...}`, a dict
    #: comprehension, so the LAST row wins there. This function skipped
    #: `if idx in seen`, so the FIRST row won here. 2 selectors over the same
    #: rows, disagreeing.
    #:
    #: MEASURED, producer `scripts/the_two_row_selectors_disagree_2026-12-06.py`:
    #: z3 returns **sat** for a run the gap calls COMPLETE whose 2 selectors
    #: give different totals, with a witness at gap_total 3 against
    #: stitch_total 5; an exhaustive enumeration over the identical bounded
    #: domain finds **815 of 1296 gap-empty states = 0.628858** disagreeing, and
    #: the 2 routes agree on the verdict. So the record would have been declared
    #: COMPLETE while its counts came from SUPERSEDED rows -- not a false green,
    #: because it undercounts rather than over-claims, but a false RECORD, and
    #: `resources/suite_record.json` is read downstream as the suite's size.
    #:
    #: LAST IS THE CORRECT RULE, not merely the matching one: a later row at the
    #: same source state is a RE-RUN of that chunk and supersedes what it
    #: replaces. Selecting first would pin the aborted attempt for ever.
    #: Counts and elapsed are taken from the SAME selected row, so the recorded
    #: duration cannot describe different runs from the recorded counts.
    sel: dict = {}
    for r in read_coverage(path):
        if (r.get("population") != population
                or r.get("chunk_size") != chunk_size
                or r.get("n_chunks") != n_chunks
                or r.get("digest") != digest):
            continue
        #: ★ THE INDEX RANGE IS GUARDED HERE TOO. `coverage_gap` intersects
        #: against range(1, n_chunks+1), so an out-of-range row is invisible to
        #: it -- but this function summed every row it matched, so a row at
        #: index 0 or above n_chunks would INFLATE the recorded counts while the
        #: gap still reported COMPLETE. 2 functions over 1 ledger must agree on
        #: which rows exist, not only on which row wins. Found by an isolated
        #: adversarial pass, 2026-12-06.
        if not 1 <= r["index"] <= n_chunks:
            continue
        sel[r["index"]] = r
    totals: dict = {}
    el = 0.0
    for r in sel.values():
        for k, v in (r.get("counts") or {}).items():
            totals[k] = totals.get(k, 0) + int(v)
        el += float(r.get("elapsed") or 0.0)
    return totals, len(sel), el


def coverage_missing(*, n_chunks: int, chunk_size: int, population: str,
                     digest: str, path: pathlib.Path | None = None) -> tuple:
    """(missing, unknown, elsewhere): the chunk indices NOT covered here.

    EXTRACTED FROM `coverage_gap` ON 2026-12-08 SO THE RESUME AND THE RECORD
    ASK ONE QUESTION OF ONE READER. `coverage_gap` answers in PROSE, which a
    second caller can consume only by parsing its sentence or by rebuilding the
    filter -- and rebuilding a population a helper already defines is this
    project's recorded `do not re-derive a population a helper defines`
    failure, which produced 3 counts from 3 instruments. `CDSFL_CHUNK_START=auto`
    needs the SET rather than the sentence, so the set is computed once here and
    both callers read it.

    `elsewhere` is the subset of `missing` that DID run, at some other digest.
    It is what separates "never run" from "run against a tree that no longer
    exists"; both are uncovered, and only the wording differs.
    """
    if n_chunks <= 0:
        return [], [], []
    mine = [r for r in read_coverage(path)
            if r.get("population") == population
            and r.get("chunk_size") == chunk_size
            and r.get("n_chunks") == n_chunks]
    here = {r["index"]: r for r in mine if r.get("digest") == digest}
    wanted = set(range(1, n_chunks + 1))
    unknown = sorted(i for i, r in here.items() if r.get("unknown"))
    missing = sorted(wanted - set(here))
    #: ★ `elsewhere` IS DERIVED FROM THE SHAPE, NOT FROM `mine` -- item 17.
    #: `mine` is ALREADY filtered by population, so when the board's MEMBERSHIP
    #: changes (a guard added or removed) `mine` is empty, `elsewhere` is empty,
    #: and `coverage_gap` reports "no outcome at source digest D" when the real
    #: cause is that the population moved. Right refusal, wrong reason -- the
    #: shape this project records as `a fail-safe must not be recorded as a
    #: fact`. A chunk that ran under a different POPULATION did run, at a
    #: different source state, which is exactly what `elsewhere` means.
    _shape = [r for r in read_coverage(path)
              if r.get("chunk_size") == chunk_size
              and r.get("n_chunks") == n_chunks]
    elsewhere = sorted({i for i in missing
                        for r in _shape if r["index"] == i})
    return missing, unknown, elsewhere


def chunks_to_run(*, start: int, n_chunks: int, chunk_size: int,
                  population: str, digest: str | None,
                  path: pathlib.Path | None = None) -> list:
    """What an automatic resume runs, in order: on from where the last leg
    stopped to the end, then round to the earlier chunks.

    ★ NEVER BACK TO CHUNK 1. His words, 2026-12-06: "No we don't resume from
    chunk 1. That is clearly nonsensical!" Until 2026-12-23 a resume did exactly
    that after every repair, because a repair changes the files and an earlier
    chunk's pass describes the files as they were. That half is sound and is
    kept: every such chunk is still run again. It now runs LAST, once, after the
    chunks nobody has seen yet, so 1 repair is not paid for before the next
    fault is found.

    A chunk that PASSED on these exact files is left out. One that failed there
    is not: `coverage_missing` counts a failure as a known outcome, which is
    right for a record and would make a resume step over a red chunk.

    `start` is used only when no leg of this shape has run. After one has, the
    position is the chunk it stopped at, or the next one if that chunk passed,
    which is where a fix that has been re-checked alone leaves off.
    """
    def passed(r):
        c = r.get("counts") or {}
        return (bool(c) and not r.get("unknown")
                and not any(c.get(k) for k in ("failed", "error", "errors")))

    mine = [r for r in read_coverage(path)
            if r.get("population") == population
            and r.get("chunk_size") == chunk_size
            and r.get("n_chunks") == n_chunks
            and 1 <= r["index"] <= n_chunks]
    if mine:
        last = mine[-1]
        start = last["index"] % n_chunks + 1 if passed(last) else last["index"]
    if not 1 <= start <= n_chunks:
        start = 1
    here = {r["index"]: passed(r) for r in mine
            if digest is not None and r.get("digest") == digest}
    return [i for i in (*range(start, n_chunks + 1), *range(1, start))
            if not here.get(i)]


def coverage_cause(*, n_chunks: int, chunk_size: int, population: str,
                   digest: str, path=None) -> str:
    """WHICH source state moved: the membership, the digest, both, or neither.

    ADDITIVE AND SEPARATE, so `coverage_missing` keeps its 3-tuple contract and
    its 3 callers are untouched. The REFUSAL is unchanged in every case; only
    the REASON it gives becomes true.
    """
    rows = [r for r in read_coverage(path)
            if r.get("chunk_size") == chunk_size
            and r.get("n_chunks") == n_chunks]
    if not rows:
        return "no banked outcome of this shape at all"
    pops = {r.get("population") for r in rows}
    moved_pop = bool(pops - {population})
    moved_dig = any(r.get("population") == population
                    and r.get("digest") != digest for r in rows)
    if moved_pop and moved_dig:
        return ("BOTH the board's MEMBERSHIP and the source digest changed "
                "since those chunks ran")
    if moved_pop:
        return ("the board's MEMBERSHIP changed (a guard was added or removed), "
                "so the banked chunks describe a different population")
    if moved_dig:
        return "the source digest moved, so the banked chunks describe an older tree"
    return "the banked outcomes match this source state"


def coverage_gap(*, n_chunks: int, chunk_size: int, population: str,
                 digest: str, path: pathlib.Path | None = None) -> str:
    """'' when coverage is COMPLETE at this source state; else WHY, and WHAT to
    re-run.

    THE PREDICATE IS COVERAGE, NOT INVOCATION SHAPE. It does not know or care
    whether this leg was a resume, a selection or a first run -- only whether
    every chunk of this population has a known outcome at this source state.

    THE SET COMES FROM `coverage_missing`, NEVER FROM A SECOND DERIVATION, so a
    resume that consults the set and a record that prints the sentence cannot
    disagree about which chunks are covered.
    """
    if n_chunks <= 0:
        return "no chunks: nothing to be complete about"
    missing, unknown, elsewhere = coverage_missing(
        n_chunks=n_chunks, chunk_size=chunk_size, population=population,
        digest=digest, path=path)
    if not missing and not unknown:
        return ""
    bits = []
    if unknown:
        bits.append(
            f"{len(unknown)} chunk(s) have UNKNOWN outcomes (aborted, hung or "
            f"memory-bound): {_span(unknown)}")
    if missing:
        #: THE CAUSE IS NAMED, NOT ASSUMED -- item 17. Until 2026-12-15 this
        #: sentence said "no outcome at source digest D" whatever had actually
        #: moved, including when the board's MEMBERSHIP changed and the digest
        #: had not.
        _cause = coverage_cause(n_chunks=n_chunks, chunk_size=chunk_size,
                                population=population, digest=digest, path=path)
        bits.append(f"{len(missing)} of {n_chunks} chunk(s) have no outcome at "
                    f"this source state ({_cause}): {_span(missing)}")
        if elsewhere:
            #: ★ THE FIGURE IS RE-DERIVED, NOT REMEMBERED. It read
            #: `149 of 169 = 0.881657` until 2026-12-08, lifted from a code
            #: comment rather than from the producer, which answers
            #: `149 of 170 = 0.876471`, Wilson [0.818536, 0.917767]. A refusal
            #: message is read by the founder, so a stale rate in it is a
            #: `measured-rate-travels-with-its-script` breach on the surface
            #: that matters most (`pf:58605064e8e3`, the stale runtime-subject
            #: chunk rate in the coverage refusal).
            bits.append(
                f"{len(elsewhere)} of those DID run, at a DIFFERENT source "
                f"state. The source changed between legs, so their results "
                f"describe a tree that no longer exists and they must be "
                f"re-run. There is no shortcut: {_runtime_subject_rate()}")
    return "; ".join(bits)


def _runtime_subject_rate() -> str:
    """The runtime-subject chunk share, RE-DERIVED FROM ITS PRODUCER each call.

    ★ THE COMMENT ABOVE THIS FIGURE CLAIMED A PROVENANCE THE CODE DID NOT HAVE.
    It read "THE FIGURE IS RE-DERIVED, NOT REMEMBERED" and the figure beneath it
    was the frozen literal `149 of 170 = 0.876471`. Measured 2026-12-09: the
    producer answers `150 of 170 = 0.882353`, so the NUMERATOR and the RATE were
    both stale while the denominator had been updated -- the exact shape this
    repository already recorded as a frozen constant handed back through a name
    that asserts a derivation (`_derived_critical_cut` returning 7.0/10.0).

    ★ AND UPDATING THE LITERAL IS THE TREADMILL, WHICH IS WHY IT IS DERIVED
    INSTEAD. The figure is a function of the SUITE SIZE: it has already drifted
    on 2 of 2 observed suite-size changes (169 -> 170 chunks, 149 -> 150 held),
    so a literal is false again at the next guard added. `additive-standard`
    permits the removal because the replacement dominates on a NAMED property --
    truth after a suite-size change -- and the figure it replaces was observed
    false on every such change so far.

    THE PRODUCER IS READ-ONLY (checked: 0 write_text, open-for-write, mkdir,
    subprocess or unlink calls), so calling it from here has no side effect, and
    it costs 2.481 s measured -- paid only on a coverage REFUSAL, which is rare.

    WHEN IT CANNOT BE DERIVED, NO FIGURE IS GIVEN. A fallback that quoted the
    old number would reinstate exactly the defect, and the fallback text
    deliberately contains no `N of M suite chunks` phrase so a failed
    derivation can never satisfy the guard that checks this.
    """
    producer = "scripts/can_a_resumed_suite_be_recorded_2026-12-06.py"
    try:
        import contextlib
        import importlib.util
        import io
        path = pathlib.Path(__file__).resolve().parents[1] / producer
        spec = importlib.util.spec_from_file_location("_rsp_rate", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.main()
        text = buf.getvalue()
        n = re.search(r"chunks of \d+\s*:\s*(\d+)", text)
        k = re.search(r"chunks holding >=1 such guard\s*:\s*(\d+)\s*=\s*"
                      r"([0-9.]+)", text)
        if not (n and k):
            raise ValueError("the producer's figures could not be parsed")
        return (f"{k.group(1)} of {n.group(1)} suite chunks = {k.group(2)} hold "
                f"a guard that builds its own subject set at runtime (producer "
                f"{producer}), so no diff can say which are unaffected.")
    except Exception as exc:                                       # noqa: BLE001
        return (f"the share holding a guard that builds its own subject set at "
                f"runtime is NOT QUOTED, because it could not be re-derived "
                f"here ({type(exc).__name__}); run {producer} for it. No diff "
                f"can say which chunks are unaffected.")


def _span(nums: list) -> str:
    """`1-20, 47, 90-92` -- a reader needs to retype these."""
    if not nums:
        return "none"
    out, start, prev = [], nums[0], nums[0]
    for n in nums[1:] + [None]:
        if n == prev + 1:
            prev = n
            continue
        out.append(str(start) if start == prev else f"{start}-{prev}")
        start = prev = n
    return ", ".join(out)


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    # `nargs="?"` IS DELIBERATE, and it is the same repair panel_brief_validate.py
    # already carries. With a REQUIRED positional, argparse reports "the following
    # arguments are required: action" BEFORE it reaches an unrecognised flag, so
    # `--fix-timestamps` -- a flag this script does not have -- came back as a
    # missing-argument error rather than "unrecognized arguments". A script that
    # silently accepts a retired flag and does nothing with it is the defect the
    # repository guard exists to catch, so the positional is made optional and the
    # absence is reported here instead of by argparse.
    ap.add_argument("action", nargs="?",
                    choices=("record", "cite", "check", "may-start"))
    ap.add_argument("--log", type=pathlib.Path, help="a finished pytest output file")
    ap.add_argument("--exit-code", type=int)
    ap.add_argument("--clean", action="store_true", help="assert the tree was clean")
    a = ap.parse_args(argv)
    if a.action is None:
        ap.print_usage(sys.stderr)
        print("suite_record.py: error: an action is required "
              "(record, cite, check or may-start)", file=sys.stderr)
        return 2
    if a.action == "may-start":
        refusal = validity_refusal()
        if refusal:
            print(refusal, file=sys.stderr)
            return 1
        print(f"an experiment may start on the files at {_git('rev-parse', 'HEAD')}")
        return 0
    if a.action == "record":
        if not a.log:
            raise SystemExit("record needs --log <pytest output file>")
        out = record(a.log, a.exit_code, True if a.clean else None)
        print(json.dumps(out, indent=2))
        return 0
    if a.action == "cite":
        print(cite())
        return 0
    is_stale, why = stale()
    print(("STALE: " if is_stale else "CURRENT: ") + why)
    return 3 if is_stale else 0


#: A hostname that CANNOT EXIST but still matches the tripwire's suffix rule
#: (`h == d or h.endswith("." + d)`), so probing costs no real lookup of a real
#: service. In the normal case the tripwire raises before any DNS is attempted.
_TRIPWIRE_PROBE_HOST = "cdsfl-tripwire-probe.api.openai.com"
#: A proxy intercepts the connection, so the CLIENT resolves the PROXY and the
#: paid host never reaches `getaddrinfo` at all -- the tripwire is never asked.
_PROXY_VARS = ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy",
               "ALL_PROXY", "all_proxy")


#: The dispatch routes that pass through THIS PROCESS's `socket.getaddrinfo`,
#: read from `bench/experiment_11_orchestrator.py:dispatch`. `codex_exec` runs
#: `codex exec` as a SUBPROCESS, which no in-process patch can see. Any api not
#: named here is treated as outside the tripwire, the direction that does not
#: spend. `claude_cli` is not a paid route and callers do not pass it.
_TRIPWIRE_COVERED_APIS = frozenset({"openrouter", "deepseek", "google"})


def codex_exec_coverage_enabled(environ=None) -> bool:
    """Is the `codex_exec` coverage switch ON? It is OFF unless set.

    Same falsy vocabulary as `panel_stale_ok` and `panel_reopen_ok`, and for the
    same recorded reason: read as `bool(strip())`, `PANEL_STALE_OK=0` OVERRODE
    the C1 refusal until 2026-12-06 (`frx:9c6575cb000e`). A switch that admits
    a loosening must not be flipped on by the string "0".
    """
    import os as _os3
    env = _os3.environ if environ is None else environ
    return (env.get("CDSFL_CODEX_EXEC_COVERED", "").strip().lower()
            not in _FALSY)


def codex_exec_refusal_is_live() -> tuple[bool, str]:
    """Does the orchestrator ACTUALLY refuse a `codex_exec` dispatch while the
    paid tripwire marker is set? PROBED by calling it, never assumed.

    ★ WHY THIS EXISTS -- `qs:366f5e4d1804`, raised by the `fable` seat as a
    direct consequence of its own fix, in its words: "ChatGPT and Codex carry a
    codex_exec secondary, so the dry-run arm is refused on a red suite record
    again. I left codex_exec out of the covered set on purpose: the gate does
    not probe the new dispatch refusal."

    `_TRIPWIRE_COVERED_APIS` excludes `codex_exec` because `codex exec` is a
    SUBPROCESS: the in-process `getaddrinfo` patch cannot see it, and it is the
    SECONDARY route of ChatGPT and Codex, so the tripwire's own refusal of the
    openrouter primary used to be caught by the runner and escalated onto the
    unprotected route (`frx:844f741ac86e`). **That escalation was closed on
    2026-12-06**: `bench/experiment_11_orchestrator.dispatch` now raises on the
    `codex_exec` branch whenever the marker is set. The REASON for the exclusion
    stopped being true; the exclusion did not. This probe is what tells the two
    apart.

    ★ IT PROBES RATHER THAN ADDING A NAME TO A LIST, for the reason this
    module's own `paid_dispatch_is_impossible` already records: a marker can be
    COPIED -- `functools.wraps` propagates `__dict__`, so any later wrapper
    inherits the tripwire marker while refusing nothing -- and that was a live
    billing hole found by a free seat. `execute-do-not-grep` applied to the
    gate: trusting a frozenset here would be trusting a second copy of a fact
    that lives in the orchestrator.

    ★ THE PROBE CANNOT ITSELF DISPATCH, which is the whole safety argument.
    If the refusal has been removed, `dispatch` would fall through to
    `call_codex` and reach a real vendor through a subprocess -- a probe that
    bills is worse than no probe. So `call_codex` is replaced by a sentinel for
    the probe's duration and restored in a `finally`. The 2 outcomes are then
    disjoint and neither reaches a vendor: the orchestrator's own RuntimeError
    means COVERED, and the sentinel firing means NOT COVERED.

    ★ IT FAILS CLOSED. It never imports the orchestrator: it probes only a
    module already present in `sys.modules`, because the launchers that call
    the gate have imported it already. Absent, unprobeable or unexpected means
    NOT covered, which is the direction that does not spend.
    """
    import sys as _sys
    import types as _types

    mod = (_sys.modules.get("experiment_11_orchestrator")
           or _sys.modules.get("bench.experiment_11_orchestrator"))
    if mod is None:
        return False, ("the orchestrator module is not loaded in this process, "
                       "so its codex_exec refusal cannot be probed")
    dispatch = getattr(mod, "dispatch", None)
    if not callable(dispatch):
        return False, ("the orchestrator exposes no callable `dispatch`, so its "
                       "codex_exec refusal cannot be probed")
    if not hasattr(mod, "call_codex"):
        return False, ("the orchestrator exposes no `call_codex` to neutralise, "
                       "so the probe could reach a vendor and is refused")

    class _ProbeReachedTheVendor(Exception):
        pass

    def _sentinel(*_a, **_k):
        raise _ProbeReachedTheVendor(
            "dispatch fell through to call_codex: the codex_exec branch did "
            "not refuse")

    cfg = _types.SimpleNamespace(
        api="codex_exec", label="__suite_record_probe__", model_id=None,
        timeout=1, max_retries=0, extra_body=None, secondary_api=None,
    )
    original = mod.call_codex
    try:
        mod.call_codex = _sentinel
        dispatch(cfg, "probe", "", False, False, False)
    except RuntimeError as exc:
        #: ★ BOTH TOKENS, since 2026-12-07 (fable seat). The tripwire's OWN
        #: resolver refusal also says "PAID DISPATCH", so a `dispatch` that
        #: touches a paid host BEFORE reaching its codex_exec branch read as a
        #: working branch refusal. Only the branch's own message names
        #: `codex_exec`. Reproduced by the seat before the repair was written.
        if "PAID DISPATCH" in str(exc) and "codex_exec" in str(exc):
            return True, ("the orchestrator's codex_exec branch was PROBED and "
                          "refuses while the tripwire marker is set, so the "
                          "subprocess route cannot reach a vendor")
        return False, (f"the codex_exec branch raised {type(exc).__name__} "
                       f"rather than the tripwire's own refusal, so it is not "
                       f"evidence of a working refusal")
    except _ProbeReachedTheVendor as exc:
        return False, str(exc)
    except Exception as exc:                                       # noqa: BLE001
        return False, (f"the codex_exec probe raised {type(exc).__name__}, so "
                       f"the refusal is not demonstrated")
    else:
        return False, ("the codex_exec branch returned without refusing, so the "
                       "subprocess route is not covered")
    finally:
        mod.call_codex = original
#: The values that mean "off" for an override variable. `os.environ.get(name)`
#: is truthy for "0", so `RUNNER_SUITE_UNCHECKED=0` AUTHORISED a paid dispatch
#: on a red record until 2026-12-06.
_FALSY = ("", "0", "00", "false", "no", "off", "none")


def live_proxies() -> list[str]:
    """Every proxy the HTTP client would honour, by the client's OWN rule.

    httpx and requests call `urllib.request.getproxies()`, which matches ANY
    environment variable whose lower-cased name ends `_proxy` and, on macOS and
    Windows with none set, reads the SYSTEM proxy configuration. The 6 exact
    names this module used to check missed `Https_Proxy`. Ticket
    frx:7eeae8effc55. `no_proxy` is an exclusion list, not a proxy.
    """
    import os
    import urllib.request
    found = [k for k, v in os.environ.items()
             if v and k.lower().endswith("_proxy") and k.lower() != "no_proxy"]
    found += [k + " (getproxies)" for k, v in urllib.request.getproxies().items()
              if v and k != "no"]
    return sorted(set(found))


def _paid_probe_hosts() -> list[str]:
    """One name that cannot exist under EVERY paid host the tripwire lists.

    The probe used to test `api.openai.com` alone, so a resolver refusing that
    1 host and resolving the other 12 read as "impossible". Raises on a failed
    import, and the caller fails closed.
    """
    import pathlib
    bench = str(pathlib.Path(__file__).resolve().parent.parent / "bench")
    if bench not in sys.path:
        sys.path.insert(0, bench)
    from live_dispatch_policy import PAID_HOSTS
    return ["cdsfl-tripwire-probe." + h for h in sorted(PAID_HOSTS)]


def paid_dispatch_is_impossible(paid_apis=None) -> tuple[bool, str]:
    """Is a paid dispatch physically UNREACHABLE in this process? PROBED, not trusted.

    ★ WHY THIS EXISTS. `gate()`'s docstring states its whole justification: "A
    ROUND WITH 0 PAID SEATS IS NOT GATED ... where nothing is spent there is
    nothing to protect." The runner's call site at
    `bench/reference_runner_v3.py:18827` counts `paid_seats` from the CONFIG'S
    MODEL LABELS, so B20's dry-run arm reports 4 paid seats while its wrapper
    installs the transport-layer tripwire before the runner runs, in the same
    process, so nothing can bill. That count is of INTENT, not of POSSIBILITY.

    ★ THE FIRST VERSION TRUSTED A MARKER AND A FREE PANEL BROKE IT THE SAME DAY.
    It returned True whenever `socket.getaddrinfo` carried
    `_cdsfl_paid_tripwire`. `functools.wraps` COPIES `__dict__`, so ANY later
    wrapper of the resolver -- a retry shim, a tracer, a vendored client's own
    patch -- inherits that marker while refusing nothing. Reproduced here
    directly: with such a wrapper installed the gate believed billing impossible
    while `api.openai.com` RESOLVED. **That was a billing hole, and it was mine.**
    Found by the `fable` seat in round `cy_and_gates_2026-12-01` and confirmed by
    an independent falsifier before this repair was written.

    SO THE MARKER IS NOW ONLY A FAST PATH, AND THE REFUSAL IS PROBED. A marker
    can be copied; a refusal cannot be faked. That is `execute-do-not-grep`
    applied to the gate itself.

    ★ IT COSTS NO NETWORK IN THE NORMAL CASE. The probe runs only when the
    marker claims a tripwire, and a working tripwire raises on the hostname
    before attempting any lookup. Where the marker is absent the function
    returns immediately. Where the marker is present and the behaviour is
    permissive -- the hole -- the call falls through to a lookup of a name that
    cannot exist, so no real service is contacted even then.

    ★ AND A PROXY DEFEATS THE TRIPWIRE ENTIRELY, which the same seat found. With
    `HTTPS_PROXY` set the client resolves the PROXY, so a paid host never
    reaches `getaddrinfo` and the tripwire is never asked. No proxy is set on
    this machine today, so the route is LATENT here -- but latent is not absent,
    and billing may not be called impossible while a proxy is configured.

    ★ THE CALL ITSELF IS MADE IN A CHILD PROCESS, WHICH INHERITS NO PATCH. Until
    2026-12-23 this answer was therefore true of the parent and false of the process
    that bills. `bench/runner_core.py:dispatch_to_model` now hands the block on.
    """
    import os
    try:
        import socket
        gai = socket.getaddrinfo
        if not getattr(gai, "_cdsfl_paid_tripwire", False):
            return False, ""
        #: ★ THE ROUTES MUST BE KNOWN AND ALL IN-PROCESS. ChatGPT and Codex
        #: carry `codex_exec` as their secondary route; the tripwire's own
        #: RuntimeError on the openrouter primary is caught by the runner, which
        #: then escalates to `codex exec`, outside the patch. `None` means the
        #: caller did not say, and unknown is not a licence to spend. Ticket
        #: frx:844f741ac86e.
        if paid_apis is None:
            return False, ("the tripwire marker is set, but the caller named no "
                           "dispatch routes, so a subprocess route cannot be "
                           "ruled out")
        _covered = set(_TRIPWIRE_COVERED_APIS)
        #: ★ `codex_exec` joins the covered set ONLY on a demonstrated refusal,
        #: never on a name in a list -- AND ONLY WHEN THE SWITCH IS ON, which it
        #: is NOT by default. qs:366f5e4d1804, and the switch is the honest form
        #: of that still-open question.
        #:
        #: WHY IT IS OFF. Admitting `codex_exec` is a LOOSENING: it lets a round
        #: naming 4 paid seats proceed on a RED suite record. Executed
        #: 2026-12-07, it makes `test_the_spend_gate_sees_every_route_2026-12-06
        #: ::test_a_codex_exec_secondary_route_is_refused` FAIL -- a COMMITTED
        #: guard, on the 378-file commit board, asserting the opposite. Landing
        #: the loosening would have recorded the board RED for a reason no entry
        #: named, and weakening that guard to match is what the integrity rules
        #: forbid. The `cc2` seat found the contradiction and refused to touch
        #: the test; it was reproduced here before this switch was written.
        #:
        #: WHY THE PROBE IS KEPT RATHER THAN REVERTED. It is BUILT, TESTED and
        #: exercised by 13 cases plus 5 red mutations, and the question it
        #: answers is his. Deleting it would throw away the measurement that
        #: makes his ruling an informed one; defaulting it off costs nothing and
        #: changes no gate. This is the pattern the 2026-11-26 domain-cut batch
        #: settled on: RESOLVE unconditionally, ACT opt-in, and record the
        #: divergence so the gap is visible rather than latent.
        #:
        #: AND A SECOND SPAWN SITE IS STILL UNPROBED, which is its own reason to
        #: wait: `cc2` traced `bench/decomposed_dispatch._decomposed_codex`
        #: spawning `codex exec` with no tripwire check, reachable from
        #: `reference_runner_v3`'s `_multiturn_fallback` when a seat carries
        #: `codex_exec` as its PRIMARY. No shipped config does today, so it is
        #: latent -- but this probe certifies a ROUTE having tested 1 SITE, and
        #: that is the "second copy of a fact" shape its own docstring warns of.
        _codex_ok, _codex_why = codex_exec_refusal_is_live()
        if _codex_ok and codex_exec_coverage_enabled():
            _covered.add("codex_exec")
        elif _codex_ok:
            _codex_why = ("the codex_exec refusal was PROBED and is live, but "
                          "coverage is OFF by default pending his ruling on "
                          "qs:366f5e4d1804; set CDSFL_CODEX_EXEC_COVERED=1 to "
                          "admit it")
        _outside = sorted({str(a) for a in paid_apis if a} - _covered)
        #: ★ NOT `and not _codex_ok`, corrected 2026-12-07 by this change's own
        #: new test. With the probe LIVE and the switch OFF, `_codex_ok` is
        #: True, so that guard skipped the specific reason and the caller was
        #: told the generic "runs outside this process" -- a CORRECT refusal
        #: reported for a FALSE cause, which is `a fail-safe must not be
        #: recorded as a fact`. `_codex_why` now carries the right sentence in
        #: both states, so the condition does not need to know which.
        if _outside == ["codex_exec"]:
            return False, (f"the tripwire marker is set, but the codex_exec "
                           f"subprocess route is not covered: {_codex_why}")
        if _outside:
            return False, (f"the tripwire marker is set, but route(s) {_outside} "
                           f"run outside this process, where the in-process "
                           f"tripwire cannot refuse them")
        live_proxy = live_proxies()
        if live_proxy:
            return False, (f"the tripwire marker is set, but {live_proxy[0]} is "
                           f"configured, so a paid host is resolved by the proxy "
                           f"and never reaches the tripwire")
        try:
            _hosts = _paid_probe_hosts()
            for _i, _h in enumerate(_hosts):
                try:
                    gai(_h, 443)
                except RuntimeError as exc:
                    if "PAID DISPATCH" in str(exc):
                        if _i == len(_hosts) - 1:
                            raise
                        continue            # refused: probe the next host
                    raise
                return False, (f"the marker is set but {_h} was NOT refused, so "
                               f"the tripwire does not cover every paid host")
        except RuntimeError as exc:
            if "PAID DISPATCH" in str(exc):
                return True, (f"the paid-dispatch tripwire is installed AND was "
                              f"probed on all {len(_hosts)} paid hosts: it refuses "
                              f"each at the transport layer, every named route is "
                              f"in-process and no proxy is configured, so no seat "
                              f"can bill")
            return False, (f"the resolver raised {type(exc).__name__} rather than "
                           f"the tripwire's own refusal, so the marker is not "
                           f"evidence of a working tripwire")
        except Exception as exc:                                   # noqa: BLE001
            return False, (f"the marker is set but the call fell through to a "
                           f"real lookup ({type(exc).__name__}), so the tripwire "
                           f"is not refusing")
        return False, ("the marker is set but a paid host RESOLVED, so the "
                       "tripwire is not refusing -- the marker was copied")
    except Exception:                                              # noqa: BLE001
        #: FAIL CLOSED HERE, unlike the gate's other paths: an error in this
        #: probe must not be read as "billing is impossible", because that is
        #: the direction that spends money.
        return False, ""


def validity_state() -> tuple:
    """(state, why) where state is GREEN, RED, MISSING or UNREADABLE. NO refusal.

    ★ WHY THIS EXISTS BESIDE `gate()` RATHER THAN INSIDE IT, and the distinction
    is the whole finding. `gate()` protects MONEY: it refuses a PAID dispatch on
    a record that is not green, and it EXEMPTS a round with 0 paid seats for a
    documented and measured reason -- otherwise a red suite could block the free
    review that closes the entry that turns the suite green, a deadlock found on
    the gate's first day, 2026-09-20.

    THAT EXEMPTION IS CORRECT FOR SPEND AND WRONG AS A PROXY FOR VALIDITY. A
    free-seat experiment on a broken harness produces a result that must be
    discarded whether or not it cost anything, so the paid-seat count cannot
    decide it. `cc2`, free panel round of 2026-12-08, rated CRITICAL: "no full
    board is required before a 0-paid-seat experiment", because
    `reference_runner_v3.run_preflight` counts non-`claude_cli` models and a dry
    run of CLI seats passes 0 -- after which `gate()` returns without refusing
    even on a RED or MISSING record. Ticket pf:ece1a1e95b37.

    ★ AND THE DEADLOCK ARGUMENT DOES NOT TRANSFER, which is what makes the
    separate condition safe rather than a reversal of the 2026-09-20 ruling. The
    deadlock is about REVIEWS: a free panel round reaches `gate()` through
    `bench/confer_maths_panel_2026-09-05.py` and must not be blocked by the very
    redness it exists to clear. An EXPERIMENT is a different caller with a
    different purpose, and refusing one does not block the review that fixes it.
    So the exemption stays where it belongs and validity gets its own answer.

    ONE READER, NOT 2. `gate()` calls this rather than repeating the parse,
    because 2 derivations of 1 state is the shape this repository has already
    paid for -- `scripts/chunked_board_2026-11-30.py` answers 375 where
    `bench/board_budget.py` answers 373 for the same board.
    """
    try:
        is_stale, why = stale()
        state = (json.loads(RECORD.read_text(encoding="utf-8"))
                 if RECORD.is_file() else None)
    except Exception as exc:                                       # noqa: BLE001
        return "UNREADABLE", (f"the record could not be read "
                              f"({type(exc).__name__}: {exc}); that is a failed "
                              f"lookup, not a green suite")
    if state is None:
        return "MISSING", ("no full-suite record exists, and unknown is not a "
                           "licence to run an experiment whose result would have "
                           "to be discarded")
    if state.get("exit_code") == 0:
        #: ★ THE SCOPE IS IN THE SENTENCE, 2026-12-09. Without it a board
        #: result and a suite result read identically, which is how an
        #: agreed plan item got rewritten from board to suite.
        _pop = state.get("population") or population_of(state.get("command", ""))
        _scope = _pop if _pop != "unknown" else "scope NOT STATED"
        return "GREEN", (f"GREEN at {state.get('commit', '?')} "
                         f"(covered: {_scope}) -- "
                         f"{state.get('passed', '?')} passed, "
                         f"{state.get('failed', '?')} failed"
                         + (f"  [{why}]" if is_stale else ""))
    return "RED", (f"exit code {state.get('exit_code')}, "
                   f"{state.get('failed', '?')} failed at "
                   f"{state.get('commit', '?')}")


#: ★ Declared, not computed inline, so 1 edit moves it.
_PATH_FOR_LANE = pathlib.Path(__file__).resolve().parents[1] / "bench" / "board_budget.py"


def _board_budget():
    """`bench/board_budget.py`, loaded by path. A function so a test can replace it."""
    import importlib.util as _ilu
    _sp = _ilu.spec_from_file_location("_bb_for_validity", _PATH_FOR_LANE)
    _m = _ilu.module_from_spec(_sp)
    _sp.loader.exec_module(_m)
    return _m


#: Written into a sandbox copy by the script that makes it, holding the answer the
#: real repository gave. A copy has no history, so it can match no record to its files.
START_RELEASE = REPO / ".cdsfl_tmp" / "start_release.txt"


def in_severed_copy() -> bool:
    """Is this folder a sandbox copy? Both halves are needed: the variable alone is only
    a claim, and a live repository has a `.git`. The simulated launcher asks the same."""
    import os
    root = os.environ.get("CDSFL_SANDBOX_ROOT", "")
    return (bool(root) and pathlib.Path(root).resolve() == REPO.resolve()
            and not (REPO / ".git").exists())


def tested_files_changed_since_the_suite(exclude: tuple) -> bool:
    """Has any file an experiment runs on changed since the full suite was recorded?

    NOT `stale()`, which every commit satisfies: a commit that only wrote the chosen
    target would have cleared a failed suite. Matched on content when the record says
    what it tested; an older record is matched through git, and raises if git cannot say.
    """
    state = json.loads(RECORD.read_text(encoding="utf-8"))
    if state.get("harness"):
        return state["harness"] != _board_budget().harness_digest()
    commit = state["commit"]
    names: set = set()
    for args in (("diff", "--name-only", "-z", commit, "--"),
                 ("ls-files", "-z", "-o", "--exclude-standard")):
        names |= set(subprocess.run(["git", *args], cwd=REPO, capture_output=True,
                                    text=True, check=True).stdout.split("\0"))
    return any(n and not n.startswith(exclude) for n in names)


def validity_refusal() -> "str | None":
    """None when an experiment may start on this harness, else the refusal's text.

    ★ ONE PREDICATE FOR EVERY EXPERIMENT ENTRY, 2026-12-09, seat `fable`, joint
    round `batch_board_ceiling_tier_gate_b215_2026-12-08`. NO OVERRIDE and NO paid-seat
    argument, for the reasons given at the `run_preflight` site. Until 2026-12-23
    `run_preflight` itself asked the weaker `validity_state`, so the ordinary fresh
    start was the 1 entry that never asked about the quarantine lane.

    ★ 2 ROUTES, NAMED APART, NEITHER STANDING IN FOR THE OTHER:
      ROUTE 1, THE FULL SUITE. Its record is GREEN, nothing it tested has changed
        since, and `board_budget.launch_precondition` holds. An aged record says nothing
        about the files here now, green or red. Until 2026-12-23 only a red one was
        asked: an old green record and a passing lane released a start over a red board
        (seat `cc2`, 5 of 432 driven states).
      ROUTE 2, THE BOARD AND THE QUARANTINE LANE, approved by the founder on
        2026-12-23 in place of a full suite. `board_budget.board_and_lane_state` reads
        the board's own record and the lane's own record, both matched on the CONTENT
        of the files here now.

    A FULL SUITE THAT FAILED ON THESE VERY FILES REFUSES ON BOTH, however many commits
    ago it ran. It holds the board and the lane and about 630 files more, so its failure
    is evidence neither smaller record can answer. An unreadable suite record refuses
    too, because it could be that.

    IN A SANDBOX COPY the question was put to the repository it was made from, before
    the copy existed, and the copy carries the answer in `START_RELEASE`.
    """
    if in_severed_copy():
        try:
            released = START_RELEASE.read_text(encoding="utf-8").strip()
        except OSError:
            released = ""
        return None if released else (
            "REFUSED on VALIDITY: this is a sandbox copy with no history, so it can "
            "check no record itself, and it carries no release from the repository it "
            "was made from.")
    state, why = validity_state()
    try:
        bb = _board_budget()
        if state == "GREEN" and tested_files_changed_since_the_suite(bb.HARNESS_EXCLUDE):
            suite_why = "its record is green, but a file it tested has changed since"
        elif state == "GREEN":
            ok, lane_why = bb.launch_precondition(state_reader=lambda: (state, why))
            if ok:
                return None
            suite_why = f"its record is green, but the QUARANTINE LANE is not covered -- {lane_why}"
        else:
            suite_why = f"resources/suite_record.json is {state} -- {why}"
        pair_ok, pair_why = bb.board_and_lane_state()
        answered = pair_ok and (state in ("GREEN", "MISSING") or (
            state == "RED" and tested_files_changed_since_the_suite(bb.HARNESS_EXCLUDE)))
    except Exception as exc:                                       # noqa: BLE001
        #: FAIL CLOSED. An unevaluable control is not a satisfied one.
        return (f"REFUSED on VALIDITY: whether this harness was tested could not be "
                f"evaluated ({type(exc).__name__}: {exc}).")
    if answered:
        return None
    if pair_ok:
        return (f"REFUSED on VALIDITY, not spend: {suite_why}. The board and the "
                f"QUARANTINE LANE passed here, but the full suite holds both and more, "
                f"so its result on these files has to be answered first.")
    return (f"REFUSED on VALIDITY, not spend: an experiment on an untested harness "
            f"produces a result that must be discarded, and neither route is complete.\n"
            f"  ROUTE 1, the full suite: {suite_why}.\n"
            f"  ROUTE 2, the board and the QUARANTINE LANE: {pair_why}.\n"
            f"  CHEAPEST FIX, route 2, on the files as they will be when it starts:\n"
            f"    python3 scripts/chunked_board_2026-11-30.py\n"
            f"    python3 bench/board_budget.py --record-lane")


def gate(*, spend: str, override_env: str, paid_seats: int = 1,
         out=None, err=None, paid_apis=None) -> None:
    """Refuse a PAID dispatch when the last full-suite record is not green.

    FOUNDER, 2026-09-20, as item 2 of 3: the launchers should consult the suite
    record before dispatching. Written once and called from both spending
    launchers -- `bench/confer_maths_panel_2026-09-05.py` and
    `reference_runner_v3.run_preflight` -- because 2 copies of a rule drift, and
    a drifted gate is worse than no gate: it reads as protection that is not
    there.

    THE ASYMMETRY IS THE DESIGN. STALE is normal -- every commit ages the record,
    so refusing on age would refuse nearly every dispatch and the gate would be
    switched off inside a week. RED is a positive statement that something is
    broken. MISSING is neither, and unknown is not a licence to spend.

    A ROUND WITH 0 PAID SEATS IS NOT GATED, and that is the rule working rather
    than bending. This gate's whole justification is that unknown is not a
    licence to SPEND; where nothing is spent there is nothing to protect, and a
    free cc2-and-fable round is exactly how the project's own Section P
    condition is discharged. Refusing it would mean a red suite could block the
    review that closes the entry that turns the suite green -- which is not a
    guard, it is a deadlock. Found 2026-09-20 on the gate's first day, when
    `test_closure_outpaced_discovery_on_the_latest_full_day` was red precisely
    because task A8 was waiting on a free Section P review.

    Raises SystemExit(2) on red, missing or unreadable, unless `override_env` is
    set in the environment or `paid_seats` is 0, in which case it says so and
    returns.
    """
    import os
    out = out or sys.stdout
    err = err or sys.stderr
    #: ONE READER. `validity_state()` performs the parse; this function decides
    #: what to do about SPEND. Added 2026-12-08 so the experiment path and the
    #: spend path cannot drift in how they read the same record.
    _vstate, _vwhy = validity_state()
    if _vstate == "UNREADABLE":
        print(f"{spend}: suite record unreadable -- {_vwhy}", file=err)
    try:
        is_stale, why = stale()
        state = json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.is_file() else None
    except Exception as exc:                                       # noqa: BLE001
        state, is_stale, why = None, True, "the record could not be read"

    if state is not None and state.get("exit_code") == 0:
        print(f"    suite: GREEN at {state['commit']} — {state['passed']:,} passed, "
              f"{state['failed']} failed" + (f"  [{why}]" if is_stale else ""), file=out)
        return

    _no_spend_possible, _why_no_spend = paid_dispatch_is_impossible(paid_apis)
    if paid_seats == 0 or _no_spend_possible:
        told = (f"exit code {state['exit_code']}, {state.get('failed', '?')} failed"
                if state else "no record exists")
        reason = ("has 0 paid seats" if paid_seats == 0 else
                  f"names {paid_seats} paid seat(s) but {_why_no_spend}")
        print(f"{spend}: the suite record is NOT green ({told}), but this round "
              f"{reason}, so there is no spend to protect. Proceeding.",
              file=err)
        return

    if os.environ.get(override_env, "").strip().lower() not in _FALSY:
        told = (f"exit code {state['exit_code']}, {state.get('failed', '?')} failed"
                if state else "no record exists")
        print(f"{spend}: the suite record is NOT green ({told}); dispatching anyway "
              f"because {override_env} is set", file=err)
        return

    print(f"{spend}: REFUSED — the last full-suite record is not green.", file=err)
    if state is None:
        print(f"  no full-suite record exists at {RECORD}", file=err)
    else:
        print(f"  recorded at {state['commit']} on {state['when'][:10]}: "
              f"{state.get('failed', '?')} failed, {state.get('passed', 0):,} passed, "
              f"pytest exit code {state['exit_code']}", file=err)
    print(f"  currency: {why}", file=err)
    print(f"  fix the suite, then: {COMMAND} | tee /tmp/suite.log ; "
          f"python3 scripts/suite_record.py record --log /tmp/suite.log", file=err)
    print(f"  to dispatch anyway, deliberately: {override_env}=1", file=err)
    raise SystemExit(2)


if __name__ == "__main__":
    sys.exit(main())
