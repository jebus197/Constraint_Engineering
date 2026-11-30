# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_on_path_partition_2026-11-30', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4b77a63c1d3e8dd0c11fd5d5686fc31e677fcfd5d7dfaf23faa80954675ff6f1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""`observed_on_path_offspring` WITH DATA IN IT, which no test had ever given it.

Until 2026-11-30 every test of the estimator ran it on the live tree, where 0
entries carry a parent, so only the UNMEASURED branch had ever executed. The
SUBCRITICAL and NOT_SHOWN_SUBCRITICAL branches were additions nothing reached,
and SUBCRITICAL could not be reached at all: a parent worked to DONE left the
LIVE on-path set the exposure was drawn from.

Each test below is a known answer on an injected list and an injected store.
"""
from __future__ import annotations

import pathlib

import pytest

from bench import on_path
from bench.ticket_store import TicketStore

EV = "bench/tests/test_the_on_path_partition_binds_2026-11-29.py"
GOAL = ("# scratch\n\n**B20** The orchestrator run.\n"
        "<!-- task: B20 | state: OPEN | status: PROPOSED -->\n")


def entry(ident: str, state: str = "DONE", parent: str | None = None,
          on: bool = True) -> str:
    text = ("Release the --act ENABLEMENT switch." if on
            else "Tidy an unrelated docstring.")
    mark = f"<!-- task: {ident} | state: {state} | status: COMMITTED | evidence: {EV}"
    if parent:
        mark += f" | parent: {parent}"
    return f"\n**{ident}** {text}\n{mark} -->\n"


def measure(tmp_path, body: str, store: TicketStore | None = None):
    p = tmp_path / "L.md"
    p.write_text(GOAL + body, encoding="utf-8")
    st = store if store is not None else TicketStore(tmp_path / "t.jsonl")
    return on_path.observed_on_path_offspring(store=st, task_list=p)


def test_the_fixture_marks_the_entries_it_means_to(tmp_path):
    """ANTI-VACUITY ON EVERY TEST BELOW: the text predicate must see `on`
    entries of ANY state and must not see the `off` ones."""
    tlm = on_path._task_list_markers()
    p = tmp_path / "L.md"
    p.write_text(GOAL + entry("W1") + entry("W2", on=False), encoding="utf-8")
    ents = tlm.parse_entries(p)
    assert on_path._task_list_on_path(ents, "B20", states=None) == {"W1"}
    assert on_path._task_list_on_path(ents, "B20") == set(), (
        "the default must stay LIVE-only, or survey() changes")


def test_no_parent_anywhere_is_unmeasured_not_zero_children(tmp_path):
    """6 settled on-path entries and 0 parent fields: nothing was recorded, so
    'childless' cannot be told from 'unrecorded'."""
    o = measure(tmp_path, "".join(entry(f"W{i}") for i in range(6)))
    assert (o.verdict, o.parents) == ("UNMEASURED", 0), o


def test_settled_childless_parents_are_exposure(tmp_path):
    """★ THE DEFECT. 6 on-path entries worked to DONE, each attributed to an
    off-path parent, 0 on-path children. Before the repair: UNMEASURED with 0
    parents, because DONE entries are not in `survey().entries`."""
    o = measure(tmp_path, "".join(entry(f"W{i}", parent="B20") for i in range(6)))
    assert (o.parents, o.children, o.unattributed) == (6, 0, 0), o
    assert o.verdict == "SUBCRITICAL", o
    assert o.scoped_upper95 == pytest.approx(0.614813, abs=1e-6)


def test_four_childless_parents_suffice_and_three_do_not(tmp_path):
    """The docstring's own known answer: 0 events in 4 exposures bounds at
    0.922220. With the rate multiplied by m = 1.201201 a second time it read
    1.107772 and 4 did NOT suffice, contradicting the docstring."""
    four = measure(tmp_path, "".join(entry(f"W{i}", parent="B20") for i in range(4)))
    assert four.verdict == "SUBCRITICAL", four
    assert four.scoped_upper95 == pytest.approx(0.922220, abs=1e-6)
    three = measure(tmp_path, "".join(entry(f"W{i}", parent="B20") for i in range(3)))
    assert three.verdict == "NOT_SHOWN_SUBCRITICAL", three


def test_a_missing_parent_inside_the_window_counts_as_a_child(tmp_path):
    """Once recording has begun, an unparented on-path entry is UNKNOWN. Read
    as a founding entry it would give 0 children from 6 parents: SUBCRITICAL."""
    body = entry("W0", parent="B20") + "".join(entry(f"W{i}") for i in range(1, 6))
    o = measure(tmp_path, body)
    assert (o.parents, o.children, o.unattributed) == (6, 0, 5), o
    assert o.upper95 < 1.0 <= o.scoped_upper95, o
    assert o.verdict == "NOT_SHOWN_SUBCRITICAL", o


def test_entries_before_the_window_are_neither_exposure_nor_children(tmp_path):
    """Left truncation: an entry listed before the first recorded parent had
    its children, if any, before anything was recorded."""
    body = ("".join(entry(f"V{i}") for i in range(1, 10))
            + "".join(entry(f"W{i}", parent="B20") for i in range(4)))
    o = measure(tmp_path, body)
    #: ANTI-VACUITY: the 9 earlier entries must actually PARSE and be on the
    #: path, or their absence from the count shows nothing. The first version
    #: of this test named them OLD0..OLD8, which the parser does not read as
    #: entries, and the mutation dropping the window survived it.
    tlm = on_path._task_list_markers()
    seen = on_path._task_list_on_path(tlm.parse_entries(tmp_path / "L.md"),
                                      "B20", states=None)
    assert {f"V{i}" for i in range(1, 10)} <= seen, seen
    assert (o.parents, o.unattributed) == (4, 0), o


def test_recorded_children_are_counted_and_an_off_path_child_is_not(tmp_path):
    body = (entry("W0", parent="B20") + entry("W1", parent="B20")
            + entry("W2", parent="B20") + entry("W3", parent="B20")
            + entry("K1", state="OPEN", parent="W0")
            + entry("K2", state="OPEN", parent="W0")
            + entry("K3", state="OPEN", parent="W1", on=False))
    o = measure(tmp_path, body)
    assert (o.parents, o.children) == (4, 2), o
    assert o.rate == pytest.approx(0.5)
    assert o.upper95 == pytest.approx(1.806172, abs=1e-5)
    assert o.verdict == "NOT_SHOWN_SUBCRITICAL", o


def test_a_settled_parent_named_only_by_a_ticket_is_exposure(tmp_path):
    """The ticket arm of the union. The entry's text says nothing about the
    run; a ticket that declared it blocks the milestone names it."""
    st = TicketStore(tmp_path / "t.jsonl")
    body = ("".join(entry(f"W{i}", parent="B20") for i in range(3))
            + entry("T1", parent="B20", on=False))
    assert measure(tmp_path, body, st).parents == 3
    t, _note = st.propose("pf", "a blocking thing",
                          "a blocking thing that stops the run", "test",
                          task_ref="T1")
    st.set_blocks(t.tid, "B20", "it stops the run outright")
    o = measure(tmp_path, body, st)
    assert o.parents == 4 and o.verdict == "SUBCRITICAL", o


def test_the_live_tree_is_still_unmeasured():
    o = on_path.observed_on_path_offspring()
    assert (o.verdict, o.parents, o.children, o.unattributed) == (
        "UNMEASURED", 0, 0, 0), o


def test_the_stop_predicate_is_labelled_a_condition_and_not_a_proof():
    doc = on_path.OnPath.terminated.__doc__ or ""
    assert "NOT A PROOF" in doc.upper(), (
        "the stopping rule's docstring no longer says it is not a proof that "
        "the stop is reached")
