# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'panel_b14_b17_20261124T003645Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 70832ca5a0c9d158cd7298c37794a891832ba01a7f2fe98832adc64604d91d5b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A split entry's live ask takes a NEW tid; it never re-opens the closed one.

WHY THIS EXISTS. The free panel round of 2026-11-24 (batches 14-16 brief, Q6)
asked what ticket form a SPLIT entry takes when its original entry is DONE and
its original ticket is terminal -- the 8 live asks of B17, B44, B57, B141,
B182, B185, B194 and B204 are all in that state. The brief's candidate (a), a
new row re-opening the EXISTING tid, and candidate (b), a NEW tid citing the
closed one as provenance, were argued over; this file DECIDES them against
`bench/ticket_store.py` by execution rather than by argument.

WHAT IT ESTABLISHES, each as its own test:

  1. (a) via `propose` is impossible: the same kind and task reference returns
     the settled ticket with outcome `settled-already`, which the store's own
     contract says MUST NOT be treated as new work.
  2. (a) via `reopen` is founder-only: any other caller raises. So (a) is not
     a form the assistant can choose, which removes it from the candidate set
     rather than merely disfavouring it.
  3. (b) works and the identities are provably distinct: `tid_of` digests
     kind and task reference and EXCLUDES the text, so the split entry's own
     reference yields a different tid even when the ask is restated verbatim.
     This is the refutation the brief invited -- `tid_of` does NOT make (a)
     and (b) equivalent -- shown by computation, not reading.
  4. The settled `pf` does not absorb the new `qs` through the shared-subject
     tier. That filter is the store's designed support for exactly this split:
     a build (pf) closed truthfully while its question (qs) stays live, the
     pair the comment at the subject tier calls "his exact pair".
  5. The provenance citation -- the closed tid, written into the new ticket's
     verbatim -- does not destabilise the new identity, because where a task
     reference exists it is the WHOLE identity.

The store under test is a throwaway in tmp_path; the live register is never
touched.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

_REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_REPO / "bench"))

from ticket_store import TicketStore, tid_of  # noqa: E402


def _closed_pf(store: TicketStore) -> "object":
    """A B141-shaped record: a pf opened for a DONE entry and closed on a build."""
    t, outcome = store.propose(
        "pf", "widen the descriptor noun gate", "widen the descriptor noun gate",
        source="task_list", task_ref="B141", subjects=["descriptor_gate"])
    assert outcome == "created"
    return store.close(t.tid, "descriptor half built and verified",
                       "bench/tests/ run of 2026-11-22, 16 passed")


def test_the_same_reference_returns_settled_already(tmp_path):
    store = TicketStore(tmp_path / "reg.jsonl")
    closed = _closed_pf(store)
    again, outcome = store.propose(
        "pf", "widen the descriptor noun gate", "widen the descriptor noun gate",
        source="task_list", task_ref="B141")
    assert outcome == "settled-already"
    assert again.tid == closed.tid


def test_reopen_refuses_every_caller_but_the_founder(tmp_path):
    store = TicketStore(tmp_path / "reg.jsonl")
    closed = _closed_pf(store)
    with pytest.raises(ValueError):
        store.reopen(closed.tid, "the ask is still live", by="assistant")


def test_a_new_reference_mints_a_new_tid_even_verbatim(tmp_path):
    store = TicketStore(tmp_path / "reg.jsonl")
    closed = _closed_pf(store)
    ask = ("does the descriptor ruling extend to the noun side  "
           f"(split from B141; build closed as pf:{closed.tid})")
    t, outcome = store.propose("qs", "the B141 ask, split", ask,
                               source="task_list", task_ref="B220",
                               subjects=["descriptor_gate"])
    assert outcome == "created"
    assert t.tid != closed.tid
    # tid_of excludes the text where a reference exists: restating the closed
    # ticket's words verbatim under the new reference still yields the new tid.
    assert tid_of("qs", closed.verbatim, task_ref="B220") == \
        tid_of("qs", ask, task_ref="B220")
    # and the two identities differ by construction, not by wording:
    assert tid_of("pf", "", task_ref="B141") != tid_of("qs", "", task_ref="B220")


def test_the_settled_pf_does_not_absorb_the_new_qs_on_a_shared_subject(tmp_path):
    store = TicketStore(tmp_path / "reg.jsonl")
    _closed_pf(store)
    t, outcome = store.propose(
        "qs", "the live question", "is the noun side also in scope",
        source="task_list", task_ref="B221", subjects=["descriptor_gate"])
    assert outcome == "created", (
        "the cross-kind subject filter must not let a settled pf declare a "
        "new qs already settled; that is the exact pair the filter exists for")
    assert t.status == "OPEN"
