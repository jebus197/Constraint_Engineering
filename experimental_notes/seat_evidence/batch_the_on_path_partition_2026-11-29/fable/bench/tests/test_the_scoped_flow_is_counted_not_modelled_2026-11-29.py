# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_on_path_partition_2026-11-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 39dd657d88bc6ebe66bc4cb1bb7750f1aa50d530973c26a6006f06c43116c877
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""THE SCOPED POPULATION'S FLOW IS COUNTED FROM THE STORE, NOT MODELLED.

Guards `bench.on_path.scoped_flow`, added by panel seat `fable` in the round of
2026-11-29. `offspring_mean_scoped` multiplies the unscoped mean by the on-path
SHARE OF THE BACKLOG, which is not the offspring mean of the scoped process.
The ticket store records every ticket that ever blocked the milestone and
whether it settled, so the flow can be counted.

Every test here executes the module; none reads its source.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

import pytest

from bench import on_path
from bench.ticket_store import TicketStore

REPO = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture()
def store(tmp_path) -> TicketStore:
    return TicketStore(tmp_path / "tickets.jsonl")


_TITLES = ("the renderer writes its output twice",
           "the ledger loses a row on restart",
           "the estimator clamps negative values to zero",
           "an unrelated cosmetic observation about spacing")


def _raise(store, kind, n, blocks="B20"):
    #: DISTINCT titles: the store merges near-identical proposals, and 3
    #: titles differing by 1 digit were recorded as 1 ticket.
    title = _TITLES[n % len(_TITLES)]
    t, _ = store.propose(kind, title, title + " and that stops the run", "test")
    if blocks:
        store.set_blocks(t.tid, blocks, "it stops the run outright")
    return t


def test_an_empty_store_has_no_flow_and_no_division_error(store):
    f = on_path.scoped_flow(store=store)
    assert (f.raised, f.settled, f.open) == (0, 0, 0)
    assert f.offspring_mean() == 0.0


def test_births_and_deaths_are_counted_including_settled_tickets(store):
    """ANTI-VACUITY: `blocking_milestone` sees OPEN tickets only, so a flow
    built on it would report settled == 0 for ever."""
    ts = [_raise(store, "pf", i) for i in range(3)]
    _raise(store, "pf", 3, blocks="")          # not on the path: not counted
    store.close(ts[0].tid, "fixed", "bench/tests/test_two_sided_gate.py passed")
    f = on_path.scoped_flow(store=store)
    assert (f.raised, f.settled, f.open) == (3, 1, 2), f
    assert f.offspring_mean() == pytest.approx(3.0)
    assert f.cohort_needed == 2
    assert f.shown_to_drain is False


def test_nothing_settled_is_infinite_not_zero(store):
    _raise(store, "pf", 1)
    assert on_path.scoped_flow(store=store).offspring_mean() == float("inf")


def test_founder_statements_are_counted_as_exogenous(store):
    _raise(store, "frx", 1)
    _raise(store, "pf", 2)
    assert on_path.scoped_flow(store=store).exogenous == 1


def test_the_report_carries_the_measured_flow():
    """WIRED: `report()` is what `main()` prints."""
    assert any("MEASURED FLOW" in ln for ln in on_path.report())


def test_the_module_runs_as_a_script():
    """`python3 bench/on_path.py` raised ModuleNotFoundError before the fix."""
    r = subprocess.run([sys.executable, str(REPO / "bench" / "on_path.py")],
                       cwd="/", capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-400:]
    assert "MEASURED FLOW" in r.stdout
