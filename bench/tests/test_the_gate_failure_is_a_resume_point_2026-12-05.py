#!/usr/bin/env python3
"""THE COMMIT GATE'S RECORDED FAILURE POSITION MUST STAY REACHABLE.

Fix 7 of the outstanding-fixes list, built 2026-12-05 on his instruction to take
one fix at a time. The gate has recorded its first failing guard since
2026-11-12 and NOTHING READ IT: 46 of 121 recorded refusals name a guard and 46
of 46 sit inside the board's own derived population, so every one mapped to a
chunk index and not one could be acted upon.

★ THIS FILE EXECUTES. `execute-do-not-grep`: a test asserting on source text
asserts only that a module describes itself consistently. Every predicate here
CALLS the thing it judges. The 1 unavoidable exception is the shell hook, which
is parsed with `sh -n` and whose refusal branch is EXTRACTED VERBATIM and RUN,
so even there the live bytes execute rather than being read.

★ IT DOES NOT RUN A BOARD. The board is 366 guards and this is 1 guard file on
that board; running one inside the other is the shape of
`a preflight must not contain the board`.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
HOOK = ROOT / "hooks" / "pre-commit"
GUARD = "test_help_is_answered_2026-09-11.py"


def _load(rel: str):
    src = ROOT / rel
    assert src.is_file(), f"{rel} is absent, so the resume route has no implementation"
    spec = importlib.util.spec_from_file_location(src.stem.replace("-", "_"), src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def cy():
    return _load("scripts/cy_resume_2026-12-01.py")


@pytest.fixture(scope="module")
def board():
    return _load("scripts/chunked_board_2026-11-30.py")


@pytest.fixture(scope="module")
def population(board):
    files, _absent = board.board_files()
    assert files, "the hook declares 0 test files"
    return files


def _ledger(tmp: pathlib.Path, rows: list) -> pathlib.Path:
    p = tmp / "ledger.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    return p


# -- the stage split is DERIVED from the hook, not typed ----------------------

def test_stage_split_finds_the_board_and_the_pre_board_labels(cy):
    pre, board_label = cy.stage_split()
    assert board_label == "cheap-guards-red", (
        "the board's own refusal label is not where it was derived from; a wrong "
        f"label means every board row is misclassified. got {board_label!r}")
    assert "note-lint-ratchet-worsened" in pre, (
        "the note lint runs BEFORE the board, so its refusals carry no board "
        "verdict and must be skipped rather than superseding a real position")
    assert "concurrent-board" in pre
    assert "cheap-guards-red" not in pre, (
        "the board's own label must never be classified as pre-board")


def test_stage_split_is_derived_not_hardcoded(cy, tmp_path):
    """A synthetic hook with DIFFERENT labels must give a different answer."""
    fake = tmp_path / "pre-commit"
    fake.write_text(
        '#!/bin/sh\n'
        'CDSFL_REFUSAL="invented-early-stage"\n'
        '#   CDSFL_REFUSAL="a-commented-label-is-not-a-label"\n'
        'python3 -u -m pytest -q -p no:cacheprovider $GUARDS\n'
        'CDSFL_REFUSAL="invented-board-label"\n', encoding="utf-8")
    pre, lab = cy.stage_split(hook=fake)
    assert pre == frozenset({"invented-early-stage"}), (
        f"the split is not reading the hook it was given: {sorted(pre)}")
    assert lab == "invented-board-label"
    assert "a-commented-label-is-not-a-label" not in pre


def test_stage_split_cannot_tell_when_the_hook_is_unreadable(cy, tmp_path):
    pre, lab = cy.stage_split(hook=tmp_path / "absent")
    assert pre == frozenset() and lab == "", (
        "an unreadable hook must answer 'cannot tell', never 'no pre-board stages'")


# -- the gate route is STAGE-AWARE, which the first version was not -----------

def test_a_naming_refusal_yields_the_guard(cy, tmp_path):
    g, why = cy.gate_guard(ledger=_ledger(tmp_path, [
        {"exit": 1, "why": f"cheap-guards-red:{GUARD}"}]))
    assert g == GUARD, f"the recorded guard was not read back: {g!r} ({why})"


def test_a_later_passing_board_retires_the_position(cy, tmp_path):
    """The defect this test exists for was live for 1 edit of this fix."""
    g, why = cy.gate_guard(ledger=_ledger(tmp_path, [
        {"exit": 1, "why": f"cheap-guards-red:{GUARD}"},
        {"exit": 0, "why": ""}]))
    assert g is None, (
        "a board that has since PASSED leaves nothing to resume; answering with "
        "the old guard resumes past code nothing re-checked")
    assert "EXITED 0" in why


def test_a_pre_board_refusal_does_not_retire_the_position(cy, tmp_path):
    g, _why = cy.gate_guard(ledger=_ledger(tmp_path, [
        {"exit": 1, "why": f"cheap-guards-red:{GUARD}"},
        {"exit": 1, "why": "note-lint-ratchet-worsened"}]))
    assert g == GUARD, (
        "the note lint refuses BEFORE the board runs, so the board's own last "
        "verdict still stands and the position survives")


def test_a_board_refusal_naming_nothing_records_no_position(cy, tmp_path):
    g, why = cy.gate_guard(ledger=_ledger(tmp_path, [{"exit": 1, "why": "cheap-guards-red"}]))
    assert g is None and "named no guard" in why


def test_a_corrupt_row_does_not_take_the_route_down(cy, tmp_path):
    p = tmp_path / "l.jsonl"
    p.write_text('{"exit": 1, "why": "cheap-guar\n'
                 + json.dumps({"exit": 1, "why": f"cheap-guards-red:{GUARD}"}) + "\n",
                 encoding="utf-8")
    assert cy.gate_guard(ledger=p)[0] == GUARD, (
        "the ledger is appended to by a shell printf, so a half-written row must "
        "be skipped rather than raising")


def test_an_absent_ledger_is_reported_not_raised(cy, tmp_path):
    g, why = cy.gate_guard(ledger=tmp_path / "nope.jsonl")
    assert g is None and "no gate ledger" in why


# -- the guard NAME maps to a chunk INDEX in the caller's own population ------

@pytest.mark.parametrize("chunk", [1, 3, 5, 8, 12, 20, 50])
def test_the_resolved_chunk_contains_the_guard(cy, population, chunk):
    idx = cy.chunk_of(GUARD, population, chunk)
    assert idx is not None, f"{GUARD} is not in the board population"
    part = population[(idx - 1) * chunk: idx * chunk]
    assert any(pathlib.PurePosixPath(p).name == GUARD for p in part), (
        f"chunk {idx} at --chunk {chunk} does not contain {GUARD}; a resume to a "
        f"chunk without the failing guard never re-checks the repair")


def test_a_guard_outside_the_population_has_no_index(cy, population):
    assert cy.chunk_of("test_NOT_ON_THE_BOARD_AT_ALL.py", population, 12) is None


def test_a_chunk_size_below_one_is_refused(cy, population):
    with pytest.raises(ValueError):
        cy.chunk_of(GUARD, population, 0)


def test_a_basename_and_a_path_resolve_alike(cy, population):
    assert cy.chunk_of(GUARD, population, 7) == cy.chunk_of(f"bench/tests/{GUARD}", population, 7)


# -- resume_point: route order, and never a silent fallback -------------------

def test_the_chunked_faillog_wins_over_the_gate(cy, population, tmp_path):
    log = tmp_path / "f.log"
    log.write_text("chunk  9 FAILED bench/tests/test_whatever.py::t\n", encoding="utf-8")
    idx, why = cy.resume_point(
        files=population, chunk=12, faillog=log,
        ledger=_ledger(tmp_path, [{"exit": 1, "why": f"cheap-guards-red:{GUARD}"}]))
    assert idx == 9, f"the runner's own log is more specific and must win: got {idx} ({why})"


def test_the_gate_is_the_fallback_when_no_faillog_exists(cy, population, tmp_path):
    idx, why = cy.resume_point(
        files=population, chunk=12, faillog=tmp_path / "absent.log",
        ledger=_ledger(tmp_path, [{"exit": 1, "why": f"cheap-guards-red:{GUARD}"}]))
    assert idx == cy.chunk_of(GUARD, population, 12) and idx != 1
    assert GUARD in why


def test_no_population_declines_rather_than_indexing_the_wrong_list(cy, tmp_path):
    idx, why = cy.resume_point(
        files=None, chunk=12, faillog=tmp_path / "absent.log",
        ledger=_ledger(tmp_path, [{"exit": 1, "why": f"cheap-guards-red:{GUARD}"}]))
    assert idx == 1, "a chunk index into an unknown population is a guess"
    assert "FULL re-run" in why


@pytest.mark.parametrize("rows,needle", [
    ([], "no gate ledger"),
    ([{"exit": 0, "why": ""}], "EXITED 0"),
    ([{"exit": 1, "why": "cheap-guards-red"}], "named no guard"),
])
def test_every_fallback_to_one_says_it_is_a_full_rerun(cy, population, tmp_path, rows, needle):
    led = _ledger(tmp_path, rows) if rows else (tmp_path / "absent.jsonl")
    idx, why = cy.resume_point(files=population, chunk=12,
                               faillog=tmp_path / "absent.log", ledger=led)
    assert idx == 1
    assert "FULL re-run" in why, (
        "a fallback to chunk 1 that does not announce itself is a full board run "
        f"reported as a resume: {why!r}")
    assert needle in why


# -- the position is REACHABLE from committed entry points --------------------

def test_chunked_board_accepts_auto_and_announces_the_route():
    r = subprocess.run([sys.executable, "scripts/chunked_board_2026-11-30.py",
                        "--resume-from", "auto", "--list"],
                       cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, f"--resume-from auto exited {r.returncode}: {r.stderr[-400:]}"
    assert "--resume-from auto ->" in r.stderr, (
        "the resolved route must be announced on every run; a silent resolution "
        "cannot be distinguished from a full re-run")


@pytest.mark.parametrize("bad", ["banana", "0", "-3", ""])
def test_chunked_board_refuses_a_malformed_resume_point(bad):
    r = subprocess.run([sys.executable, "scripts/chunked_board_2026-11-30.py",
                        "--resume-from", bad, "--list"],
                       cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 2, (
        f"--resume-from {bad!r} should be refused with exit 2, got {r.returncode}")


def test_cy_resume_board_mode_runs():
    r = subprocess.run([sys.executable, "scripts/cy_resume_2026-12-01.py", "--board"],
                       cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, f"cy_resume --board exited {r.returncode}: {r.stderr[-400:]}"


def test_the_producer_runs_and_is_a_ratchet():
    r = subprocess.run([sys.executable,
                        "scripts/the_gate_failure_is_a_resume_point_2026-12-05.py"],
                       cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, (
        f"the producer refuses, so the mechanism has regressed:\n{r.stdout[-900:]}")
    assert "THE COMPOSITION" in r.stdout


# -- the hook: parsed, and its refusal branch EXECUTED verbatim --------------

def test_the_hook_still_parses():
    r = subprocess.run(["sh", "-n", str(HOOK)], capture_output=True, text=True)
    assert r.returncode == 0, f"the live commit hook no longer parses: {r.stderr}"


def _branch() -> str:
    """The live refusal branch, extracted VERBATIM so the real bytes run."""
    lines = HOOK.read_text(encoding="utf-8", errors="replace").splitlines()
    start = next(i for i, ln in enumerate(lines) if "_cdsfl_first_fail=$(" in ln)
    #: ★ ANCHORED ON THE BRANCH'S TERMINAL `exit 1`, NOT ON THE FIRST `    fi`.
    #: Corrected 2026-12-06.
    #:
    #: THE DEFECT. `lines[i] == "    fi"` found the closing `fi` of whatever
    #: nested `if` came first. On 2026-12-05 the resume-advice block added one,
    #: so the window ended 11 lines BEFORE the `CDSFL_REFUSAL=` assignment and
    #: this test read `WHY=` empty -- reporting that the position is no longer
    #: recorded when it is. `a substring is not a line anchor`, on this
    #: project's own list.
    #:
    #: WHY THE EXIT AND NOT THE OUTER `fi`. The extract is SOURCED, so an
    #: `exit 1` inside it would terminate the harness shell before it can echo
    #: what it measured. The branch's terminal statement is therefore the right
    #: boundary: take everything up to it, and stop.
    end = next(i for i in range(start + 1, len(lines))
               if lines[i].strip() == "exit 1")
    return "\n".join(lines[start:end]) + "\n"


def _run_branch(out: str):
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "branch.sh"
        f.write_text(_branch(), encoding="utf-8")
        return subprocess.run(
            ["sh", "-c", f'CDSFL_REFUSAL=""; . "{f}"; echo "WHY=$CDSFL_REFUSAL"'],
            capture_output=True, text=True,
            env={"OUT": out, "PATH": "/usr/bin:/bin"})


def test_the_branch_records_and_advises_when_pytest_names_a_guard():
    r = _run_branch(f"FAILED bench/tests/{GUARD}::test_x - AssertionError\n"
                    "1 failed, 365 passed")
    assert f"WHY=cheap-guards-red:{GUARD}" in r.stdout, (
        f"the position is no longer recorded: {r.stdout!r} {r.stderr[-200:]!r}")
    said = " ".join(r.stderr.replace("pre-commit:", "").split())
    assert f"RESUME RATHER THAN RE-RUN. The first failing guard was {GUARD}" in said
    #: The commit's own way on. The board started by hand has other chunks, so sending
    #: the reader there would pay for every chunk that has passed a 2nd time.
    for step in ("1st command under PAUSED AT CHUNK", "git add the repair",
                 "make the same commit again", "carries on from that chunk"):
        assert step in said, f"the reader is not told: {step}"
    assert "--resume-from" not in said and "cy_resume" not in said, said


def test_the_branch_stays_quiet_when_pytest_names_nothing():
    r = _run_branch("INTERNALERROR> boom\ncollected 0 items")
    assert "WHY=cheap-guards-red" in r.stdout
    assert "RESUME RATHER THAN RE-RUN" not in r.stderr, (
        "advising a resume with no recorded position would send the reader after "
        "a chunk nothing named")


#: ★★★ THE RUN MARKER MUST BE STAMPED AT RUN START, NOT ON THE FIRST FAILURE.
#: Added 2026-12-05 after P-passing the resume work above against itself, and
#: these 6 tests exist because the first falsifier written for this defect
#: tested the READER while the PRODUCER was the deciding layer -- the recorded
#: failure `verify the deciding layer`.
#:
#: THE DEFECT, measured before the repair: `faillog()` opens lazily and writes
#: the marker on first open, and it was called ONLY when a chunk FAILED.
#: Composed with `failures()` scoping to the LAST marker (added the same day to
#: kill the cumulative-log defect), a run that passes cleanly appends NOTHING,
#: so the previously PAUSED run's marker stays last and its failing chunk stays
#: the answer. With a stale marker at chunk 9 and a fresh break at chunk 3,
#: `CDSFL_CHUNK_START=auto` answered 9 and SKIPPED chunks 1 through 8. That
#: UNDER-verifies. Ticket pf:758fcc2d7daf, the chunked run marker stamped on
#: first failure rather than at run start.


@pytest.fixture(scope="module")
def suite():
    return _load("scripts/chunked_suite_2026-11-30.py")


def _point_faillog_at(suite, tmp: pathlib.Path) -> pathlib.Path:
    """Redirect the producer's log into a temp dir and reset its lazy handle."""
    log = tmp / "suite_chunked_failures.log"
    suite.FAILLOG_PATH = log
    suite._FAILLOG = None
    return log


def test_importing_the_producer_writes_no_log(tmp_path, monkeypatch):
    """The stamp must NOT be at import time.

    test_cy_is_mechanical_2026-12-01.py imports this producer for CY_FALSY. An
    import-time stamp would make a guard write to the log it guards, which is
    the recorded failure `a guard can write to the live file it guards`.

    ★ THE FIRST VERSION OF THIS TEST WAS VACUOUS AND A MUTATION PROVED IT.
    It probed `tmp_path / "suite_chunked_failures.log"`, a path the producer
    never writes: FAILLOG_DIR is derived AT IMPORT from CDSFL_CHUNK_LOGDIR or
    tempfile.gettempdir() (producer line 277), so the assertion was true
    whatever the module did. Measured 2026-12-05: adding an import-time
    FAILLOG_PATH.write_text to the producer left this test PASSING, exit 0.
    `the passing input cannot test a defence`. The env var is now set BEFORE
    the import, so the probe path IS the module's own path -- and the same
    mutation then turns this red.
    """
    monkeypatch.setenv("CDSFL_CHUNK_LOGDIR", str(tmp_path))
    probe = tmp_path / "suite_chunked_failures.log"
    assert not probe.exists()
    mod = _load("scripts/chunked_suite_2026-11-30.py")
    assert mod.CY_FALSY, "the module did not import far enough to be meaningful"
    #: the derivation itself is asserted, so a producer that stops honouring the
    #: override cannot make this test vacuous again by silently relocating.
    assert mod.FAILLOG_PATH == probe, (
        f"the producer no longer honours CDSFL_CHUNK_LOGDIR (writes to "
        f"{mod.FAILLOG_PATH}), so this test cannot see what it writes")
    assert not probe.exists(), "importing the producer created a log"


def test_the_marker_is_written_on_first_open_with_no_failures(suite, tmp_path):
    """Opening the log stamps a run marker even though nothing has failed."""
    log = _point_faillog_at(suite, tmp_path)
    suite.faillog()
    text = log.read_text()
    assert text.lstrip().startswith("=== RUN "), f"no run marker: {text!r}"
    assert "FAILED" not in text, "a marker-only open must record no failures"
    assert text.count("=== RUN ") == 1, "one open must stamp exactly one marker"


def test_a_second_open_in_the_same_run_does_not_restamp(suite, tmp_path):
    log = _point_faillog_at(suite, tmp_path)
    suite.faillog()
    suite.faillog()
    suite.faillog()
    assert log.read_text().count("=== RUN ") == 1, "the handle is cached; one marker per run"


def test_a_clean_run_retires_the_previous_runs_position(suite, cy, population, tmp_path):
    """THE DEFECT ITSELF. A clean run must clear a repaired chunk's position.

    Reverting the stamp makes this fail: with no marker appended, failures()
    still reports chunk 9 and the resume position never advances.
    """
    log = _point_faillog_at(suite, tmp_path)
    log.write_text(
        "=== RUN 2026-12-05T15:00:00+0000 chunk=5 start=1 ===\n"
        "chunk   9  FAILED bench/tests/test_probe.py::test_probe\n")

    #: BEFORE the clean run, the position is the paused chunk. This half must
    #: keep working, or the repair has broken resuming altogether.
    assert cy.failures(log) == {9: ["bench/tests/test_probe.py::test_probe"]}

    #: the clean run: it stamps, and records nothing because nothing failed
    suite.faillog()

    assert cy.failures(log) == {}, (
        "a clean run left the previous run's failures in scope; the stamp did not fire")
    idx, why = cy.resume_point(files=population, chunk=5, faillog=log,
                               ledger=tmp_path / "absent.jsonl")
    assert idx == 1, f"a clean run must retire the position, got chunk {idx}"
    #: VERIFIED by execution 2026-12-05: the fallback why-text is "... this is a
    #: FULL re-run, not a resume". "nothing to resume" does NOT appear, so that
    #: disjunct was dropped rather than left as an untested alternative.
    assert "full re-run" in why.lower(), why

    #: and the HISTORY is still there -- the log is never truncated, because
    #: the names it holds were lost once already.
    assert "chunk   9  FAILED" in log.read_text(), "history was destroyed, not scoped"


def test_the_stamp_is_unconditional_and_follows_every_refusal(suite):
    """Placement, asserted on the producer's own syntax tree.

    A stamp inside a conditional would not fire on every run, and a stamp
    BEFORE a refusal would clear a genuine pending position on a run that
    never swept a single chunk. Neither is checkable by calling main(), which
    would run the whole suite, so the structure is asserted instead.
    """
    import ast
    src = pathlib.Path(suite.__file__).read_text()
    tree = ast.parse(src)
    main = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == "main")

    calls, refusals = [], []
    for node in ast.walk(main):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "faillog"):
            calls.append(node)
        if isinstance(node, ast.Return) and ast.unparse(node).strip() == "return 2":
            refusals.append(node)

    assert calls, "main() no longer calls faillog() at all; the stamp is gone"
    assert refusals, "no refusals found in main(); this test has lost its subject"
    last_refusal = max(r.lineno for r in refusals)

    def ancestors(node, target):
        for child in ast.iter_child_nodes(node):
            lo, hi = getattr(child, "lineno", None), getattr(child, "end_lineno", None)
            if lo and hi and lo <= target <= hi:
                return [child] + ancestors(child, target)
        return []

    def gates(node):
        return [type(n).__name__ for n in ancestors(main, node.lineno)
                if isinstance(n, (ast.If, ast.For, ast.While, ast.Try))]

    #: ★ THE PROPERTY IS "AT LEAST 1 UNGATED CALL", NEVER A CALL COUNT, AND THE
    #: FIRST VERSION OF THIS TEST GOT THAT WRONG -- it asserted exactly 1 and
    #: went RED ON CORRECT CODE. main() legitimately holds 2 call sites: the
    #: unconditional stamp, and the per-failure row writer inside the sweep loop
    #: which MUST be gated, because a row is only written when something fails.
    #: A count would also refuse any future legitimate call site. Measured
    #: 2026-12-05 by walking the tree: line 879 ungated, line 818 under For+If.
    #: `derive the anchor, never the expectation`.
    ungated = [c for c in calls if not gates(c)]
    assert ungated, (
        "every faillog() call in main() is gated by "
        f"{sorted({g for c in calls for g in gates(c)})}, so the stamp may not "
        "fire on a run that passes cleanly")

    for stamp in ungated:
        assert stamp.lineno > last_refusal, (
            f"the ungated stamp at line {stamp.lineno} precedes the refusal at "
            f"line {last_refusal}, so a run that never sweeps would clear a "
            "genuine pending resume position")


def test_the_marker_is_on_disk_before_the_handle_is_closed(suite, tmp_path):
    """★ DURABILITY -- found by P-passing this very fix during a live cy run.

    The marker was WRITTEN at sweep start and never FLUSHED, so it sat in the
    8 KiB text buffer. Measured live 2026-12-05: leg 2e resumed at chunk 14 and,
    2 clean chunks in, the on-disk log still carried only the PREVIOUS run's
    marker at start=11 -- so the resume position could not be read while the run
    was in flight, and a run killed before exit lost the stamp entirely.

    THAT MATTERS HERE RATHER THAN IN PRINCIPLE: `cy` pauses and kills runs by
    design, and a lost marker leaves `auto` answering a STALE chunk, which is
    the under-verifying direction this whole mechanism exists to close.

    THE ASYMMETRY IS WHY IT WAS INVISIBLE: failure rows already flush at line
    803, so on any FAILING run the first failure's flush pushed the buffered
    marker out ahead of itself, in the right order. Only a CLEAN run exposed it.
    """
    log = _point_faillog_at(suite, tmp_path)
    fh = suite.faillog()
    try:
        assert log.is_file(), "faillog() did not create the log at all"
        on_disk = log.read_text()
        assert "=== RUN " in on_disk, (
            "the run marker is not on disk while the handle is still open -- it "
            "is sitting in the buffer, so a killed run loses it and a cy monitor "
            "cannot read the resume position mid-flight")
    finally:
        fh.close()
        suite._FAILLOG = None

def _cy():
    """The resume module, loaded by path because scripts/ is not a package."""
    import importlib.util                                # noqa: PLC0415
    import pathlib as _pl                               # noqa: PLC0415
    q = (_pl.Path(__file__).resolve().parent.parent.parent
         / "scripts" / "cy_resume_2026-12-01.py")
    spec = importlib.util.spec_from_file_location("_cyr", q)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestTheFullPrefixStreakIsCounted:
    """★ THE DETECTOR THAT WAS MISSING ON 2026-12-09, added that evening.

    Every piece of ADVICE already existed -- cy_resume prints the 2 commands,
    `hooks/pre-commit:1944` prints "RESUME RATHER THAN RE-RUN", and
    `hooks/chunk_the_board.py` names both flags -- and 9 boards still ran the
    whole prefix because `git commit` was used as the iteration loop. His
    `no-word-numbers` ruling is the lesson: the failure was never the absent
    rule, it was the uninvoked checker. So this counts rather than advises.

    FIXTURES, NOT THE LIVE LOGS. `.cdsfl_tmp/` is unversioned and every board
    appends to it, so a test reading it would be `a guard can write to the live
    file it guards` in reverse -- its verdict would move under it. Synthetic logs
    give a known answer.
    """

    def _log(self, d, name, lows, total=63):
        body = "\n".join(f"chunk {i:3d}/{total}   1.0s  rc=0  1 passed" for i in lows)
        (d / name).write_text(body + "\n", encoding="utf-8")
        return d / name

    def test_a_trailing_run_of_full_prefix_attempts_is_counted(self, tmp_path):
        import time
        for i, lows in enumerate([[5, 6], [1, 2, 3], [1, 2]]):
            f = self._log(tmp_path, f"b{i}.log", lows)
            import os
            os.utime(f, (1000 + i, 1000 + i))      # fix the order
            time.sleep(0)
        streak, seen, which = _cy().full_prefix_streak(tmp_path)
        assert seen == 3, (seen, which)
        assert streak == 2, (streak, which)        # only the TRAILING run counts
        assert [q.endswith(".log") for q in which] == [True, True]

    def test_a_scoped_attempt_breaks_the_streak(self, tmp_path):
        import os
        for i, lows in enumerate([[1, 2], [40, 41]]):
            f = self._log(tmp_path, f"c{i}.log", lows)
            os.utime(f, (2000 + i, 2000 + i))
        streak, seen, _ = _cy().full_prefix_streak(tmp_path)
        assert seen == 2 and streak == 0, (streak, seen)

    def test_a_DIFFERENT_population_is_not_folded_in(self, tmp_path):
        """`two rates may be two populations`: a full SUITE legitimately runs from
        chunk 1 every time, so folding it in would inflate the streak with runs
        that are not misuse. The denominator is the population key."""
        import os
        f = self._log(tmp_path, "suite.log", [1, 2], total=170)
        os.utime(f, (3000, 3000))
        g = self._log(tmp_path, "board.log", [1, 2], total=63)
        os.utime(g, (3001, 3001))
        streak, seen, _ = _cy().full_prefix_streak(tmp_path)
        assert seen == 1 and streak == 1, (streak, seen)

    def test_a_log_with_no_chunks_is_not_an_attempt(self, tmp_path):
        (tmp_path / "empty.log").write_text("pre-commit: REFUSED\n", encoding="utf-8")
        assert _cy().full_prefix_streak(tmp_path) == (0, 0, [])

    def test_a_missing_directory_is_cannot_tell_not_zero_streak(self, tmp_path):
        assert _cy().full_prefix_streak(tmp_path / "nope") == (0, 0, [])

    @pytest.mark.parametrize("streak,said", [(3, True), (1, False)])
    def test_main_REPORTS_the_streak_rather_than_only_defining_it(
            self, monkeypatch, capsys, tmp_path, streak, said):
        """`a guarded mechanism can reach no caller`: the function must be WIRED."""
        cy = _cy()
        monkeypatch.setattr(cy, "full_prefix_streak", lambda: (streak, 4, ["a.log"] * streak))
        none = str(tmp_path / "none")
        assert cy.main(["--faillog", none, "--ledger", none]) == 0
        out = capsys.readouterr().out
        assert (f"{streak} of the last 4 board attempts re-ran the WHOLE" in out) is said, out

