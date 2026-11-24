"""The both-nets census must DECIDE, and decide both ways.

Guard for `scripts/the_decisions_closed_on_both_nets_2026-11-23.py`, the producer
behind entries B220 to B233. Written 2026-11-24; named for the producer's date so
the pair is obvious in a directory listing.

★ IT CALLS `classify()` RATHER THAN READING THE PRODUCER'S SOURCE. A test that
asserts on a module's source text asserts only that the module describes itself
consistently -- it cannot tell a producer and a consumer apart, because each
description is individually correct. The producer separates `classify(E, S, T)`
from `survey()` for exactly this reason, taking its 3 inputs as arguments so a
guard can drive the decision on constructed cases. This project has found 4
defects by executing 2 forms against each other and 0 by reading.

★ EVERY PROPERTY IS DRIVEN IN BOTH DIRECTIONS. A classifier that returned the
empty set would satisfy every "is not included" assertion, and one that returned
everything would satisfy every "is included" assertion. Each case therefore has
a sibling that must come out the other way, and `TestTheCorpusIsNotVacuous`
asserts the constructed corpus actually populates every bucket -- 3 vacuous
tests on 20 lines are already in this project's record.

★ THE REGRESSION THAT MATTERS IS B89's. A hand-built narrowing of this very
measurement under-counted 16 unresolved entries as 11, because its resolution
pattern carried a bare `HIS RULING`, which is a SUBSTRING of `NEEDS HIS RULING`
-- so the ask matched its own resolution and the entries vanished. B89 had
already documented that bug and was itself inside the set the bug hid. The
producer's `RESOLVED` now requires a qualifier after `HIS RULING`, and
`test_a_bare_his_ruling_is_not_a_resolution` pins it.
"""
from __future__ import annotations

import importlib.util
import pathlib

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
PRODUCER = REPO / "scripts" / "the_decisions_closed_on_both_nets_2026-11-23.py"


@pytest.fixture(scope="module")
def mod():
    assert PRODUCER.is_file(), (
        f"the producer is missing: {PRODUCER.relative_to(REPO)}. Entries B220 to "
        f"B233 cite it as their evidence, and a cited path that does not exist is "
        f"a guarded defect in this project.")
    spec = importlib.util.spec_from_file_location("both_nets_census", PRODUCER)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ASK = "**[NEEDS HIS RULING]**"


def corpus() -> tuple[dict, dict, dict]:
    """10 constructed entries, each pairing with a sibling that decides the other way."""
    E = {
        # unresolved, all tickets terminal -> both_nets
        "A1": f"{ASK} on where the cut sits. Nothing follows.",
        # the same ask, then a resolution -> with_ask but NOT unresolved
        "A2": f"{ASK} on where the cut sits. HE RULED on 2026-11-09 and it is built.",
        # OPEN: never reaches `done` at all
        "A3": f"{ASK} on a live question.",
        # DONE with no ask: never reaches `with_ask`
        "A4": "A finding with no ask in it at all. Measured and closed.",
        # a struck-through marker IS a resolution
        "A5": f"**[~~NEEDS HIS RULING~~]**~~ superseded~~ and closed.",
        # unresolved, but a ticket is still OPEN -> NOT both_nets
        "A6": f"{ASK} on the bound. Nothing follows.",
        # unresolved with ZERO tickets -> both_nets AND no_ticket
        "A7": f"{ASK} on the window. Nothing follows.",
        # a BARE `HIS RULING` with no qualifier is NOT a resolution (B89)
        "A8": f"{ASK} on the cut. The matter still sits with HIS RULING pending.",
        # a dated ruling IS a resolution
        "A9": f"{ASK} on the cut. ruled 2026-11-09 and applied.",
        # present in states but absent from entries -> excluded
        "A10": None,
    }
    E = {k: v for k, v in E.items() if v is not None}
    S = {"A1": "DONE", "A2": "DONE", "A3": "OPEN", "A4": "DONE", "A5": "DONE",
         "A6": "DONE", "A7": "DONE", "A8": "DONE", "A9": "DONE", "A10": "DONE"}
    T = {
        "A1": [("pf:aaaa", "2026-11-01", "CLOSED")],
        "A2": [("pf:bbbb", "2026-11-01", "CLOSED")],
        "A6": [("pf:cccc", "2026-11-01", "OPEN")],
        "A8": [("pf:dddd", "2026-11-01", "MERGED")],
        # A7 deliberately absent: the zero-ticket case
    }
    return E, S, T


@pytest.fixture(scope="module")
def got(mod):
    E, S, T = corpus()
    return mod.classify(E, S, T)


class TestTheDetectorCannotMatchItsOwnPattern:
    def test_self_check_passes(self, mod):
        mod.self_check()

    def test_the_resolution_pattern_does_not_match_the_ask(self, mod):
        assert not mod.RESOLVED.search("NEEDS HIS RULING"), (
            "the resolution pattern matches the ask itself, so every asking entry "
            "would read as already resolved and the census would report 0")

    def test_the_ask_pattern_matches_the_real_form(self, mod):
        assert mod.ASK.search(ASK), "the ask pattern missed the form entries use"

    def test_a_bare_his_ruling_is_not_a_resolution(self, mod):
        """B89's bug, pinned: a bare `HIS RULING` must need a qualifier."""
        assert not mod.RESOLVED.search("sits with HIS RULING pending")
        assert mod.RESOLVED.search("HIS RULING OF 2026-11-09")
        assert mod.RESOLVED.search("HIS RULING, verbatim")


class TestClassifyDecidesBothWays:
    def test_an_open_entry_never_reaches_done(self, got):
        assert "A3" not in got["done"]
        assert "A1" in got["done"], "the positive arm is missing: done is empty of A1"

    def test_an_entry_absent_from_the_text_map_is_excluded(self, got):
        assert "A10" not in got["done"], (
            "an entry present in states but absent from entries was classified; "
            "its text was never read, so any verdict on it is invented")

    def test_an_entry_with_no_ask_is_not_counted(self, got):
        assert "A4" not in got["with_ask"]
        assert "A4" in got["done"], "A4 must still be DONE, or the negative is vacuous"

    def test_a_resolution_after_the_ask_clears_it(self, got):
        assert "A2" in got["with_ask"]
        assert "A2" not in got["unresolved"]

    def test_no_resolution_after_the_ask_leaves_it(self, got):
        assert "A1" in got["unresolved"]

    def test_a_struck_through_marker_is_a_resolution(self, got):
        assert "A5" not in got["unresolved"], (
            "a struck-through ask was counted as live; the strikethrough IS the "
            "resolution and a scar must not read as a wound")

    def test_a_dated_ruling_is_a_resolution(self, got):
        assert "A9" not in got["unresolved"]

    def test_a_bare_his_ruling_leaves_the_entry_unresolved(self, got):
        assert "A8" in got["unresolved"], (
            "B89's regression is live again: a bare `HIS RULING` cleared an ask")


class TestTheSecondNet:
    def test_a_non_terminal_ticket_keeps_the_entry_off_both_nets(self, got):
        assert "A6" in got["unresolved"]
        assert "A6" not in got["both_nets"], (
            "an entry whose ticket is still OPEN was reported as closed on both "
            "nets; the ticket queue still holds it")

    def test_all_terminal_tickets_put_it_on_both_nets(self, got):
        assert "A1" in got["both_nets"]

    def test_zero_tickets_is_included_and_flagged(self, got):
        """`all([])` is True, and that is deliberate: nothing holds this entry."""
        assert "A7" in got["both_nets"], (
            "an entry with ZERO tickets was EXCLUDED from both_nets. That is the "
            "first version's defect: `if tix and all(...)` dropped exactly the "
            "entries the ticket store has no row for, which is the worst case")
        assert "A7" in got["no_ticket"]
        assert "A1" not in got["no_ticket"], (
            "an entry WITH a ticket was flagged as having none, so the flag is "
            "not discriminating")


class TestTheCorpusIsNotVacuous:
    """A classifier returning nothing, or everything, must not pass above."""

    def test_every_bucket_is_populated(self, got):
        sizes = {k: len(got[k]) for k in
                 ("done", "with_ask", "unresolved", "both_nets", "no_ticket")}
        assert sizes["done"] >= 8, sizes
        assert sizes["with_ask"] >= 6, sizes
        assert sizes["unresolved"] >= 3, sizes
        assert sizes["both_nets"] >= 2, sizes
        assert sizes["no_ticket"] >= 1, sizes

    def test_the_buckets_nest(self, got):
        assert set(got["with_ask"]) <= set(got["done"])
        assert set(got["unresolved"]) <= set(got["with_ask"])
        assert set(got["both_nets"]) <= set(got["unresolved"])
        assert set(got["no_ticket"]) <= set(got["both_nets"])

    def test_not_everything_is_unresolved(self, got):
        assert len(got["unresolved"]) < len(got["with_ask"]), (
            "every asking entry was called unresolved, so the resolution half of "
            "the decision is doing nothing")


class TestTheIntervalAgreesOnTwoRoutes:
    def test_it_reports_agreement_on_a_known_case(self, mod):
        s = mod.interval(16, 48)
        assert "16 of 48 = 0.333333" in s, s
        assert "numpy agrees=True" in s, (
            f"the hand-derived Wilson bound disagrees with scipy: {s}")
        assert "Clopper-Pearson" in s, s

    def test_it_refuses_an_empty_denominator(self, mod):
        assert "no interval" in mod.interval(0, 0)


class TestItRunsOnTheRealRepository:
    def test_survey_returns_the_documented_shape(self, mod):
        out = mod.survey(mod.repo_root())
        for key in ("done", "with_ask", "unresolved", "both_nets", "no_ticket"):
            assert key in out, f"survey() dropped {key!r}: {sorted(out)}"
        assert len(out["done"]) > 100, (
            f"only {len(out['done'])} DONE entries were found in the real task "
            f"list; the census is reading almost nothing")
        assert set(out["both_nets"]) <= set(out["unresolved"]) <= set(out["with_ask"])
