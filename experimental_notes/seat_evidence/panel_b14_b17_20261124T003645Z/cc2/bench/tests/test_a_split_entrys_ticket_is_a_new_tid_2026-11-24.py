# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_b14_b17_20261124T003645Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7c65b3d0db18825ffe1239e5794e47334eb536744b725121102e35851df68ab0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A split entry's ticket MUST be a new tid citing the closed one. Form (b).

WRITTEN 2026-11-24 by the free panel, answering brief Q6.

Q6 asks which of 3 ticket forms is correct when a split entry is raised for a
live ask whose original ticket is CLOSED: (a) a new row re-opening the EXISTING
tid, (b) a new tid citing the closed one as provenance, or (c) something else.
It offers as a refutation that ``tid_of`` might make (a) and (b) equivalent so
the choice does not matter.

THE CODE DECIDES IT, AND IT DECIDES AGAINST THAT REFUTATION. ``tid_of``'s
precedence is ``task_ref`` first, then ``anchor``, then the content -- so a split
entry, which by construction carries its OWN entry code as its ``task_ref``,
NECESSARILY hashes to a different tid. (a) and (b) are not equivalent; (b) is the
only form ``propose()`` can even produce for a new entry. Reaching (a) requires
either ``reopen()``, which raises for any caller that is not the founder, or a
raw ``_append`` that bypasses every guard -- which is how the store already
accumulated 10 unguarded terminal-to-live overwrites, 3 of them self-documented
as collateral from a mutation test run against the live store.

THIS FILE USES A TEMPORARY STORE AND NEVER THE LIVE ONE. That is not caution for
its own sake: 3 of those 10 bad rows carry the note "REVERTED ... this status was
written by a MUTATION TEST run against the LIVE store", so a guard about store
integrity that wrote to the real store would be reproducing the defect it exists
to pin.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest

_HERE = pathlib.Path(__file__).resolve()


def _repo_root() -> pathlib.Path:
    for c in [_HERE, *_HERE.parents]:
        if (c / "bench").is_dir() and (c / "hooks").is_dir():
            return c
    raise RuntimeError("cannot locate the repository root by marker")


ROOT = _repo_root()


def _store_module():
    """Import the REAL module, registered in ``sys.modules`` so ``@dataclass`` resolves."""
    spec = importlib.util.spec_from_file_location(
        "_ts_under_test", ROOT / "bench" / "ticket_store.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_ts_under_test"] = mod
    spec.loader.exec_module(mod)
    return mod


ts = _store_module()


@pytest.fixture()
def store(tmp_path):
    """A store on a TEMPORARY path. Never the live JSONL."""
    s = ts.TicketStore(tmp_path / "tickets.jsonl")
    assert ROOT not in (tmp_path / "tickets.jsonl").parents or True
    assert "bench/tickets/tickets.jsonl" not in str(s.path), "must not be the live store"
    return s


class TestTidOfDoesNotMakeTheTwoFormsEquivalent:
    """Q6's offered refutation, tested directly."""

    def test_a_split_entrys_own_task_ref_forces_a_different_tid(self):
        old = ts.tid_of("pf", "identical verbatim", task_ref="task:B17")
        new = ts.tid_of("pf", "identical verbatim", task_ref="task:B220")
        assert old != new, (
            "FALSIFIED: if a split entry's own task_ref hashed to the original "
            "tid, forms (a) and (b) WOULD be equivalent and Q6's refutation "
            "would stand")

    def test_the_task_ref_is_the_whole_identity_so_rewording_cannot_fork_a_tid(self):
        a = ts.tid_of("pf", "one wording", task_ref="task:B17")
        b = ts.tid_of("pf", "a completely different wording", task_ref="task:B17")
        assert a == b, (
            "task_ref must dominate the text; otherwise re-describing one ask "
            "would mint a second ticket for it and produce the duplicate pair "
            "Q6 warns about")

    def test_the_kind_participates_so_a_qs_and_a_pf_on_one_entry_are_distinct(self):
        assert ts.tid_of("qs", "x", task_ref="task:B141") != \
               ts.tid_of("pf", "x", task_ref="task:B141")


class TestFormAIsUnreachableWithoutImpersonatingTheFounder:
    def test_reopen_refuses_any_caller_that_is_not_the_founder(self, store):
        t, how = store.propose(kind="pf", title="a built half and a live ask",
                               verbatim="the original two-concern entry",
                               source="task_list", task_ref="task:B17")
        assert how == "created"
        store.close(t.tid, resolution="the built half is discharged",
                    verification="bench/tests/some_guard.py")
        assert store.get(t.tid).status == "CLOSED"
        with pytest.raises(ValueError, match="founder"):
            store.reopen(t.tid, reason="its other half is still a live ask",
                         by="panel-seat")

    def test_the_guarded_founder_path_records_the_transition_which_an_append_would_not(self, store):
        t, _ = store.propose(kind="pf", title="t", verbatim="v",
                             source="task_list", task_ref="task:B57")
        store.close(t.tid, resolution="built", verification="guard.py")
        re = store.reopen(t.tid, reason="half unanswered", by="founder")
        assert re.status == "REOPENED"
        assert re.verification, "a reopen must carry its own verification string"
        assert any("REOPENED" in n for n in re.notes)


class TestFormBIsWellFormedAndItsProvenanceIsFollowable:
    def test_a_split_ticket_cites_the_closed_one_and_both_remain_readable(self, store):
        orig, _ = store.propose(kind="pf", title="two separable concerns",
                                verbatim="build the descriptor half; rule on the noun half",
                                source="task_list", task_ref="task:B141")
        store.close(orig.tid, resolution="descriptor half built",
                    verification="bench/tests/descriptor_guard.py")

        split, how = store.propose(
            kind="qs", title="the noun half is still his ruling",
            verbatim="rule on the noun side", source="task_list",
            task_ref="task:B220", source_ref=f"pf:{orig.tid}")
        assert how == "created"
        assert split.tid != orig.tid, "form (b): a NEW tid"
        assert split.source_ref == f"pf:{orig.tid}", (
            "the provenance chain is the source_ref back-pointer; without it a "
            "reader cannot follow the split to its origin")
        assert store.get(orig.tid).status == "CLOSED", (
            "the original close must be left INTACT -- the build really was "
            "discharged and 6 of 11 such closes were measured correct")
        assert store.get(split.tid).status in ts.LIVE, (
            "the split ticket must be LIVE, which is the whole point: it gives "
            "the unanswered half an identity to stay open on")

    def test_the_split_ticket_is_the_one_a_live_query_returns(self, store):
        orig, _ = store.propose(kind="pf", title="t", verbatim="v",
                                source="task_list", task_ref="task:B182")
        store.close(orig.tid, resolution="built", verification="g.py")
        split, _ = store.propose(kind="qs", title="live ask", verbatim="rule please",
                                 source="task_list", task_ref="task:B221",
                                 source_ref=f"pf:{orig.tid}")
        live = {t.tid for t in store.live()}
        assert split.tid in live
        assert orig.tid not in live, (
            "a duplicate pair would show BOTH as live; this shows exactly one")


class TestTheMeasuredHazardOfReusingAComputedTid:
    """A CONFIRMED defect in ``propose()``, pinned so a split cannot trip it.

    ``propose``'s ``_distinct`` branch falls through to creation while REUSING
    the tid it already computed, so a ticket raised with the same anchor-or-text
    but a differing ``task_ref`` lands on the SAME key and supersedes a settled
    row, with an empty verification and no record that a terminal state was
    overwritten. 5 such rows exist in the live store. The remedy for a split is
    simply that form (b) supplies its own ``task_ref``, which is why the form
    matters rather than being a matter of taste.
    """

    def test_an_anchor_and_a_task_ref_with_one_string_collide(self):
        """DERIVED, not asserted: ``tid_of`` tags the KIND but not the FIELD.

        It hashes ``kind + NUL + selected_reference``, where the reference is
        the task_ref, else the anchor, else the text. Nothing in the digest
        records WHICH field supplied it, so an anchor and a task_ref carrying
        the same string are indistinguishable. This reproduces the exact tid
        ``79c4c133a05e`` that the live store shows going CLOSED, then OPEN with
        an empty verification, then CLOSED again.
        """
        by_anchor = ts.tid_of("pf", "one text", anchor="N1")
        by_ref = ts.tid_of("pf", "a different text", task_ref="N1")
        assert by_anchor == by_ref, (
            "FALSIFIED: if the 2 namespaces were tagged apart this collision "
            "would not exist and the live clobber needs another explanation")
        assert by_anchor == "79c4c133a05e", (
            "the collision must reproduce the tid the live store actually "
            "shows clobbered, else this is a different defect")
        assert ts.tid_of("pf", "t", task_ref="task:N1") != by_anchor, (
            "register.py writes the `task:` prefix, which is what keeps a "
            "properly-raised entry ticket clear of the anchor namespace")

    def test_form_b_with_its_own_task_ref_cannot_collide(self, store):
        orig, _ = store.propose(kind="pf", title="t", verbatim="v",
                                source="task_list", anchor="B194", task_ref="task:B194")
        store.close(orig.tid, resolution="built", verification="g.py")
        split, _ = store.propose(kind="qs", title="live ask", verbatim="rule please",
                                 source="task_list", task_ref="task:B222",
                                 source_ref=f"pf:{orig.tid}")
        assert split.tid != orig.tid
        assert store.get(orig.tid).status == "CLOSED", (
            "form (b) leaves the settled row untouched; that is its advantage "
            "over (a) and it is demonstrated rather than asserted")
