"""THE CENSUS TIMEOUT MARK MUST BE DERIVED, BECAUSE A PINNED ONE WENT STALE.

WHAT HAPPENED, OBSERVED RATHER THAN PREDICTED. The commit board of
2026-11-27T01:20 aborted inside
`bench/tests/test_the_census_counts_only_his_writing_2026-11-04.py` on a
pytest-timeout kill. A timeout abort takes the whole session down, so no FAILED
summary printed and the refusal named only the traceback.

THE CAUSE WAS A STALE LITERAL, NOT A SLOW TEST. Both census guards pinned
`CENSUS_MARK_SECONDS = 1286`, and their own comments state the intended
relationship as `BOARD_BUDGET_SECONDS + 60`. That literal was correct when the
derived budget stood at 1226. It now stands at 7340 -- a factor of 5.99 -- so
the number had stopped meaning what its comment said it meant. This is the
project's signature shape: a figure typed as a constant at the moment a derived
quantity had one value, left behind as the derived quantity moved.

THE HEADROOM, MEASURED ON AN IDLE MACHINE. Run alone with nothing else running,
`test_the_census_counts_only_his_writing_2026-11-04.py` passes in 980.86 s (16
tests, 16 min 20 s). Against the old 1286 that is 1.3111x headroom, so any board
contention above 1.31x breached it -- which a 363-guard board supplies easily.
Against the derived 7400 it is 7.544x.

AND IT CORRECTS AN ARITHMETIC ERROR OF MINE FROM THE SAME NIGHT, which is why
the solo measurement is pinned here rather than only described. I had read
982.97/306.47 = 3.207394 as a BOARD LOAD FACTOR and concluded from it that "a
normal board cannot breach this mark" -- that the breach needed 4.196x and so
something else must have been on the machine. 980.86/982.97 = 0.997853 refutes
it: 982.97 s was always this test's SOLO cost, so that ratio compares a TEST's
cost with a PRODUCER SCRIPT's cost, 2 different subjects. The breach needed
1.311x, not 4.196x. `a_figure_can_answer_a_different_question`.

WHY A DERIVATION IS SAFE, CHECKED BEFORE IT WAS WRITTEN. A `BinOp` mark was once
invisible to the AST walk in
`test_the_nested_suite_stays_bounded_2026-10-28.py`, which scored 0 and reported
a missing bound that had been present throughout. That was repaired on
2026-11-22 by importing the module and reading `pytestmark`, so the expression
resolves to a NUMBER, and `test_precommit_gate_cost_2026-09-10.py` already
carries a derived mark under that same checker. So nothing forced the literal.

WHAT THIS FILE ADDS THAT NOTHING ELSE HAD. Re-pinning the mark to 1286 would
have been caught by NO existing guard: the nested-suite checker only asks that
an expensive test raise its ceiling ABOVE the suite's global 300, and 1286
satisfies that while being 5.99x too small. So the relationship itself was
unguarded, which is how it drifted. This file executes it.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
GATE_COST = HERE / "test_precommit_gate_cost_2026-09-10.py"
CENSUS_FILES = (
    HERE / "test_the_census_counts_only_his_writing_2026-11-04.py",
    HERE / "test_the_census_producer_actually_runs_2026-11-04.py",
)

#: The stale value this file exists to keep out. Named so a reversion is caught
#: by identity rather than by a range that a different wrong number would pass.
THE_STALE_LITERAL = 1286

#: MEASURED 2026-11-27 on an idle machine: 16 tests, 980.86 s, exit 0. Pinned
#: here because the mark's soundness is a statement ABOUT this cost, and a
#: statement about a number nobody recorded is not checkable.
#: Producer: `python3 -m pytest <the census file> -q` with nothing else running.
MEASURED_SOLO_SECONDS = 980.86

#: The relationship both census guards' comments claim, and now assert.
MARK_OFFSET = 60

#: The minimum contention allowance the mark must provide over the measured solo
#: cost. 2.0 is deliberately modest: the point is not to pick the true board
#: load factor, which is NOT measured, but to refuse a mark that leaves so
#: little room that ordinary contention breaches it -- as 1.3111x did.
MIN_HEADROOM = 2.0


def _load(path: pathlib.Path):
    name = "_derivecheck_" + path.stem
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def budget():
    return int(_load(GATE_COST).BOARD_BUDGET_SECONDS)


# ── Preconditions: refuse to assert vacuously ────────────────────────────────

def test_the_board_budget_is_really_derived_not_sitting_on_its_floor(budget):
    """If the budget were on its floor, every assertion below would still pass
    while testing nothing about the DERIVATION -- only about a constant."""
    gc = _load(GATE_COST)
    floor = int(gc._BUDGET_FLOOR_SECONDS)
    assert budget >= floor, f"budget {budget} is below its own floor {floor}"
    if budget == floor:
        pytest.skip(
            f"the board budget is sitting on its floor ({floor}), so the ledger "
            f"has no qualifying rows and this file cannot distinguish a "
            f"derivation from a constant. Not a pass -- an honest abstention.")


def test_the_stale_literal_really_is_stale(budget):
    """The whole premise. If 1286 happened to equal the derived value again,
    this file would be guarding nothing."""
    assert budget + MARK_OFFSET != THE_STALE_LITERAL, (
        f"the derived mark is now {budget + MARK_OFFSET}, which equals the old "
        f"pinned {THE_STALE_LITERAL}. The drift this file guards has closed, so "
        f"re-measure before trusting any assertion below")


# ── The relationship, EXECUTED in both files ─────────────────────────────────

@pytest.mark.parametrize("path", CENSUS_FILES, ids=lambda p: p.stem)
class TestEachCensusGuardDerivesItsMark:

    def test_the_mark_equals_the_board_budget_plus_the_offset(self, path, budget):
        got = int(_load(path).CENSUS_MARK_SECONDS)
        assert got == budget + MARK_OFFSET, (
            f"{path.name} gives CENSUS_MARK_SECONDS={got}, but the relationship "
            f"its own comment states is BOARD_BUDGET_SECONDS + {MARK_OFFSET} = "
            f"{budget + MARK_OFFSET}. A pinned mark is how this drifted from "
            f"1226 to 7340 without anyone noticing")

    def test_the_mark_is_not_the_stale_literal(self, path):
        got = int(_load(path).CENSUS_MARK_SECONDS)
        assert got != THE_STALE_LITERAL, (
            f"{path.name} is back on the pinned {THE_STALE_LITERAL}, which left "
            f"{THE_STALE_LITERAL / MEASURED_SOLO_SECONDS:.4f}x headroom over a "
            f"measured solo cost of {MEASURED_SOLO_SECONDS} s and aborted the "
            f"board of 2026-11-27")

    def test_the_mark_clears_the_measured_solo_cost_with_room(self, path):
        got = int(_load(path).CENSUS_MARK_SECONDS)
        head = got / MEASURED_SOLO_SECONDS
        assert head >= MIN_HEADROOM, (
            f"{path.name} allows {head:.4f}x over the measured solo cost of "
            f"{MEASURED_SOLO_SECONDS} s, under the {MIN_HEADROOM}x minimum. The "
            f"old pin allowed {THE_STALE_LITERAL / MEASURED_SOLO_SECONDS:.4f}x "
            f"and a board breached it")

    def test_the_mark_is_computed_by_a_call_not_assigned_a_number(self, path):
        """`execute-do-not-grep` in its narrow, honest form.

        The 3 assertions above read the RESOLVED value, which a literal equal to
        today's derived number would also satisfy -- and tomorrow's ledger would
        then silently break it. This one asks whether the value came from a
        CALL. It is a source-text check and is labelled as one, because the
        provenance of an assignment is not observable from its result.
        """
        src = path.read_text()
        assert "CENSUS_MARK_SECONDS = _census_mark_seconds()" in src, (
            f"{path.name} no longer computes its mark through "
            f"`_census_mark_seconds()`. If the helper was renamed, update this "
            f"assertion; if the mark was re-pinned, that is the defect")

    def test_the_fallback_is_not_the_old_literal(self, path):
        """A fallback of 1286 would silently restore the stale number.

        It falls back to the sibling's own declared floor plus the same offset.
        Asserted against the floor READ FROM the sibling, so the two cannot
        drift apart.
        """
        gc = _load(GATE_COST)
        expected = int(gc._BUDGET_FLOOR_SECONDS) + MARK_OFFSET
        src = path.read_text()
        assert f"return {expected}" in src, (
            f"{path.name}'s fallback is not the sibling's declared floor "
            f"({gc._BUDGET_FLOOR_SECONDS}) plus {MARK_OFFSET} = {expected}")
        assert f"return {THE_STALE_LITERAL}" not in src, (
            f"{path.name} falls back to the stale {THE_STALE_LITERAL}, which "
            f"would quietly restore the number the derivation replaced")


# ── The mark must actually reach pytest ──────────────────────────────────────

@pytest.mark.parametrize("path", CENSUS_FILES, ids=lambda p: p.stem)
def test_the_resolved_mark_reaches_pytest_as_a_number(path, budget):
    """The 2026-11-22 lesson, applied to the files that now carry a BinOp-free
    call: a mark is only real if pytest can resolve it. One file carries a
    module-level `pytestmark`, the other a decorator on a method, so both shapes
    are searched and the test says which it found."""
    mod = _load(path)
    want = budget + MARK_OFFSET
    found = []

    pm = getattr(mod, "pytestmark", None)
    for mark in (pm if isinstance(pm, (list, tuple)) else [pm] if pm else []):
        if getattr(mark, "name", "") == "timeout" and mark.args:
            found.append(("module pytestmark", int(mark.args[0])))

    def _walk(obj, depth=0):
        if depth > 2:
            return
        for nm in dir(obj):
            if nm.startswith("__"):
                continue
            try:
                v = getattr(obj, nm)
            except Exception:                                  # noqa: BLE001
                continue
            for mark in getattr(v, "pytestmark", []) or []:
                if getattr(mark, "name", "") == "timeout" and mark.args:
                    found.append((f"{nm}", int(mark.args[0])))
            if isinstance(v, type) and nm.startswith("Test"):
                _walk(v, depth + 1)

    _walk(mod)
    assert found, (
        f"no resolved timeout mark found in {path.name} at module level or on "
        f"any Test class member -- a mark pytest cannot resolve is not a bound")
    assert all(v == want for _, v in found), (
        f"{path.name} resolves timeout mark(s) {found}, expected {want}")
