#!/usr/bin/env python3
"""The census PRODUCER must run and agree with itself, not merely exist.

★ SPECIFIED BY A FREE PANEL SEAT, 2026-11-04, AND NEVER LANDED. The blind round
asked both seats what was wrong with the period's work. One found that
`scripts/the_census_counts_what_the_reader_excludes_2026-11-04.py` -- entry
B108's own named producer, whose entry claims "exit 0" -- EXITED 1 on the
committed tree, because the B108 fix inverted the producer's oracle while its
`step_2` still asserted the pre-fix identity. The other seat specified this file
as the repair's guard. Neither landed: the regression was fixed in commit
e6857344, and 5 of the round's 10 named deliverables never reached the tree, of
which this was one.

WHY THE EXISTING GUARD COULD NOT SEE IT. The committed guard tests the census
FUNCTION. The producer is a separate program that reads the function's output and
prints a verdict, and nothing executed it. A producer and a consumer that
disagree, each individually correct, is the shape `execute-do-not-grep` names --
and the project's own record says 4 defects have been found by executing two
forms against each other and none by reading.

SO THIS FILE EXECUTES IT. Exit code, verdict integrity, and an independently
re-derived identity, with a visible skip when the founder's Responses folder is
absent rather than a silent pass.
"""
from __future__ import annotations
import os
import re
import subprocess
import sys
import pathlib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
if not (REPO / "bench").is_dir():
    REPO = Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
#: THE TARGET IS OVERRIDABLE so a mutation harness can point this guard at a
#: MUTANT COPY and prove the guard discriminates, without editing the tree. The
#: default is the committed producer, so the override is a testability
#: affordance and not a way to weaken the guard in normal use.
PRODUCER = Path(os.environ.get("CENSUS_PRODUCER") or
                (REPO / "scripts" / "the_census_counts_what_the_reader_excludes_2026-11-04.py"))
RESPONSES = Path(os.path.expanduser("~/Developer_Projects/Responses"))


#: ★ THE PER-TEST TIMEOUT MARK, AND IT IS THE LAYER THAT ACTUALLY GOVERNS.
#: Added 2026-11-26 after 3 commit boards refused here and 2 "fixes" of mine
#: changed nothing, because neither touched the limit that was firing.
#:
#: `pytest.ini` sets a GLOBAL `timeout = 300` with `timeout_method = thread`.
#: The census producer costs 306.47 s standalone -- 6.47 s OVER that limit --
#: so pytest-timeout killed the test at 300 s every single time and the
#: `subprocess.run(timeout=...)` value was never the operative bound. Raising
#: that subprocess budget from 300 to 600, and then deriving it to 1226, were
#: both repairs to a limit that never fired.
#:
#: THE A/B WAS ALREADY IN THE EVIDENCE AND I DID NOT READ IT. A manual run of
#: these 2 files with `--timeout=900` passed in 982.97 s; the board, using the
#: ini's 300, aborted. The same files, the same code, 2 different limits.
#:
#: 1286 = the fixture's derived subprocess floor of 1226 plus 60, which is the
#: relationship `test_precommit_gate_cost_2026-09-10.py` already uses
#: (`BOARD_BUDGET_SECONDS + 60`) and which
#: `test_desktop_mirrors_stay_current_2026-09-10.py` states the reason for: the
#: MARK must exceed the test's OWN subprocess budget, so a genuine hang
#: surfaces as that call's clean TimeoutExpired rather than as a suite-wide
#: kill that takes the summary down with it. That suite-wide kill is exactly
#: what hid 4 other failures on 2 earlier boards tonight.
#:
#: THIS WIDENS A TIMEOUT AND WEAKENS NO ASSERTION. 24 of 990 guards already
#: carry their own mark for the same reason.
def _census_mark_seconds() -> int:
    """The timeout mark, DERIVED from the board budget rather than pinned.

    ★ THIS REPLACED A STALE LITERAL, 2026-11-27. It read
    `CENSUS_MARK_SECONDS = 1286`, computed when `BOARD_BUDGET_SECONDS` stood at
    1226. That derived value is now 7340 -- a factor of 5.99 -- so the pinned
    number had stopped expressing the relationship the comment above claims for
    it, and the commit board of 2026-11-27T01:20 aborted here on a
    pytest-timeout kill, which takes the whole session down so no FAILED summary
    prints.

    MEASURED, not inferred: this file passes ALONE on an idle machine in
    980.86 s, so 1286 left 1.3111x headroom and any board contention above 1.31x
    breached it. The 3.207394 figure I had been treating as a board load factor
    is 982.97/306.47, which compares this TEST's cost with the PRODUCER SCRIPT's
    cost -- 2 different subjects. 980.86/982.97 = 0.997853 is what settles that.

    The sibling path comes from `__file__` and NOT from `REPO`, because the 2
    census guards disagree about what `REPO` means -- `parents[2]` in one and
    `parents[1]`, which is `bench/`, in the other.

    The fallback is the sibling's own declared floor plus the same 60, never the
    old literal: falling back to 1286 would quietly restore the very number this
    derivation exists to replace.
    """
    import importlib.util
    import sys as _sys
    try:
        _p = pathlib.Path(__file__).resolve().parent / "test_precommit_gate_cost_2026-09-10.py"
        _spec = importlib.util.spec_from_file_location("_gate_cost_for_census_mark", _p)
        _m = importlib.util.module_from_spec(_spec)
        _sys.modules["_gate_cost_for_census_mark"] = _m
        _spec.loader.exec_module(_m)
        return int(_m.BOARD_BUDGET_SECONDS) + 60
    except Exception:                                          # noqa: BLE001
        return 1860


CENSUS_MARK_SECONDS = _census_mark_seconds()
#: Every test in this file consumes the producer, so the mark is module-wide.
pytestmark = pytest.mark.timeout(CENSUS_MARK_SECONDS)


#: ★ THIS FIXTURE NOW DELEGATES. Added 2026-11-26. It used to run the census
#: producer itself, at module scope, while its sibling
#: bench/tests/test_the_census_counts_only_his_writing_2026-11-04.py ran the
#: BYTE-IDENTICAL invocation inline -- so a commit board executed the same
#: roughly 313.2 s producer TWICE and the 2nd execution bought nothing. Both
#: now consume the session-scoped `census_producer_run` fixture in
#: bench/tests/conftest.py, so a board pays once.
#:
#: THE SIGNATURE AND RETURN TYPE ARE UNCHANGED on purpose: every test in this
#: file asks for `run` and reads `run.returncode` and `run.stdout`, and this
#: repair must not touch a single assertion. The delegation is the whole change.
@pytest.fixture(scope="session")
def run(census_producer_run):
    return census_producer_run


class TestTheProducerExecutes:
    def test_it_exits_zero(self, run):
        assert run.returncode == 0, (
            "the producer named as B108's evidence exits non-zero. Its entry "
            f"claims exit 0.\nstdout tail:\n{run.stdout[-1500:]}\n"
            f"stderr tail:\n{run.stderr[-800:]}")

    def test_it_prints_a_verdict(self, run):
        assert "VERDICT:" in run.stdout, "no verdict line was printed at all"

    def test_the_verdict_is_asserted_XOR_withheld(self, run):
        """A verdict and a failed check must never be printed together.

        The defect this replaces was exactly that shape: the producer printed
        "All structural checks held: False" beside a verdict sentence, so a
        reader quoting the verdict carried a false claim.
        """
        held = re.search(r"ALL HELD:\s*(True|False)", run.stdout)
        assert held, "the structural-check summary line is missing"
        asserted = "the census is CORRECT" in run.stdout
        assert (held.group(1) == "True") == asserted, (
            "a verdict was asserted while a structural check failed, or "
            f"withheld while all held. ALL HELD={held.group(1)}, "
            f"verdict asserted={asserted}")

    def test_every_structural_check_is_named_and_true(self, run):
        line = next((l for l in run.stdout.splitlines()
                     if "structural checks:" in l), None)
        assert line, "the producer no longer names its structural checks"
        flags = re.findall(r"(\w+)\s+(True|False)", line)
        assert flags, f"no named checks parsed from: {line!r}"
        bad = [n for n, v in flags if v != "True"]
        assert not bad, f"structural checks failed: {bad}"


class TestTheIdentityHoldsByAnIndependentRoute:
    """Re-derive the corpus identity rather than trusting the printed line.

    The producer's own claim is that the census reports only HIS annotations and
    names the excluded markers separately. That is an arithmetic identity:
    his + excluded == the readability-wide total. It is recomputed here from the
    producer's own printed figures, by a route the producer does not use, so a
    drift in either side shows up as a mismatch.
    """

    def test_his_plus_excluded_reconstructs_the_broad_total(self, run):
        his = re.search(r"(\d[\d,]*)\s+annotations", run.stdout)
        broad = re.search(r"would report\s+(\d[\d,]*)", run.stdout)
        excl = re.search(r"names\s+(\d[\d,]*)\s+excluded", run.stdout)
        assert his and broad and excl, (
            "the 3 figures the identity needs are no longer all printed; "
            "the producer's output shape changed")
        h = int(his.group(1).replace(",", ""))
        b = int(broad.group(1).replace(",", ""))
        e = int(excl.group(1).replace(",", ""))
        assert h + e == b, (
            f"the identity fails: his {h} + excluded {e} = {h + e}, "
            f"but the broad count is {b}")

    def test_the_ratio_is_stated_and_consistent(self, run):
        m = re.search(r"factor of ([\d.]+) too high", run.stdout)
        his = re.search(r"(\d[\d,]*)\s+annotations", run.stdout)
        broad = re.search(r"would report\s+(\d[\d,]*)", run.stdout)
        if not m:
            pytest.skip("the producer no longer states the ratio")
        h = int(his.group(1).replace(",", ""))
        b = int(broad.group(1).replace(",", ""))
        assert abs(float(m.group(1)) - b / h) < 5e-4, (
            f"the stated factor {m.group(1)} does not match {b}/{h} = {b / h:.4f}")
