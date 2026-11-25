"""The 2 triage axes are SEPARATE, RECORDED, and cannot be set by guesswork.

DRAFTED 2026-11-24; destination `bench/tests/`. Guards his instruction of the
same day to mark tickets critical, blocking, non-blocking and non-critical.

★ WHY 2 FIELDS AND NOT 1. The 4 words name 2 orthogonal questions -- how much it
matters, and what it stops -- and this project has already paid for folding 2
questions into 1 field: `scripts/blocker_triage.py` records that its first
version used 4 category rules of which 3 said nothing about progress, and called
editing a desktop configuration a BLOCK when it blocked nothing. An item can be
CRITICAL AND NON-BLOCKING, and a single scale cannot say so.

★★★ AND THE EXISTING `blocker` FIELD IS NOT REUSED, which is the property most
worth guarding. `declare_blocker` encodes HIS STRICTER definition -- an item that
stops ALL other work -- and refuses while any other ticket is workable. Measured
2026-11-24: 0 of 7927 rows carry a non-empty `blocker`, Wilson
[0.000000, 0.000484], because by that definition a blocker is almost
unattainable. His NEW sense is milestone-relative. If a later change were to
collapse the 2, every ticket would become unmarkable; these tests go red first.

MEASURED WHEN WRITTEN: 3677 distinct tickets from 7927 append-only rows, 151
open, and `triage()` partitioned all 151 as UNTRIAGED before any severity was
recorded -- so no pre-existing row was silently relabelled.
"""
from __future__ import annotations

import dataclasses
import importlib.util
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
STORE_PY = ROOT / "bench" / "ticket_store.py"


@pytest.fixture(scope="module")
def ts():
    if not STORE_PY.is_file():
        pytest.fail(f"the store is missing: {STORE_PY}")
    spec = importlib.util.spec_from_file_location("ticket_store_axes_guard", STORE_PY)
    m = importlib.util.module_from_spec(spec)
    sys.modules["ticket_store_axes_guard"] = m
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def store(ts, tmp_path):
    """A store in a temporary file, so no test can write the live register."""
    return ts.TicketStore(path=tmp_path / "tickets.jsonl")


def _mk(store, kind="pf", ref="T1"):
    """Create a ticket and ASSERT it was created.

    `propose` returns `(ticket, outcome)` where the outcome may be `exists`,
    `settled-already`, `reworded-match` or `subject-settled`. A helper that
    ignored it would hand a test somebody else's ticket whenever the identity
    deduplicated, and every assertion after that would be about the wrong row.
    """
    t, outcome = store.propose(
        kind, f"a title for {ref}",
        f"verbatim text for {ref} that is long enough to carry",
        source="guard", source_ref="test", ruled="",
        created="2026-11-24T00:00:00+00:00", task_ref=ref,
        subjects=(), status="OPEN", anchor="")
    assert outcome == "created", (
        f"propose returned {outcome!r} rather than 'created' for {ref}, so this "
        f"test would run against a pre-existing ticket")
    return t


class TestTheAxesAreSeparateFields:
    def test_both_fields_exist_and_the_strict_one_survives(self, ts):
        names = {f.name for f in dataclasses.fields(ts.Ticket)}
        assert "severity" in names, "the severity axis is absent"
        assert "blocks" in names, "the milestone-blocking axis is absent"
        assert "blocker" in names, (
            "the STRICT blocker field is gone. It carries his 2026 definition -- "
            "an item that stops ALL other work -- and `declare_blocker` refuses "
            "while anything else is workable. The new axis must not replace it.")

    def test_the_severity_vocabulary_has_exactly_2_values(self, ts):
        assert ts.SEVERITIES == ("CRITICAL", "NON_CRITICAL"), (
            f"the vocabulary moved to {ts.SEVERITIES}. A 3rd value competes with "
            f"the ABSENCE of a severity, which already means not yet judged.")

    def test_an_untriaged_ticket_is_not_called_non_critical(self, ts, store):
        """THE DISTINCTION THAT MATTERS MOST. 133 of 151 open tickets were
        untriaged the day this was built; recording them as non-critical would
        be a verdict nobody reached."""
        _mk(store, ref="U1")
        t = store.triage()
        assert len(t["untriaged"]) == 1, t
        assert not t["non_critical_non_blocking"], (
            "an untriaged ticket was bucketed as non-critical, which asserts a "
            "judgement that was never made")


class TestSeverityIsRecordedNotGuessed:
    def test_it_refuses_a_value_outside_the_vocabulary(self, ts, store):
        tk = _mk(store, ref="S1")
        with pytest.raises(ValueError):
            store.set_severity(tk.tid, "URGENT", "a reason long enough to pass")

    def test_it_refuses_a_severity_with_no_stated_reason(self, ts, store):
        tk = _mk(store, ref="S2")
        with pytest.raises(ValueError):
            store.set_severity(tk.tid, "CRITICAL", "short")

    def test_a_recorded_severity_is_readable_and_reaches_the_buckets(self, ts, store):
        tk = _mk(store, ref="S3")
        store.set_severity(tk.tid, "CRITICAL", "it makes a guard report green falsely")
        fresh = ts.TicketStore(path=store.path)
        got = [x for x in fresh.open_tickets() if x.task_ref == "S3"]
        assert got and got[0].severity == "CRITICAL", got
        assert len(fresh.triage()["critical_non_blocking"]) == 1, fresh.triage()

    def test_the_reason_is_kept_and_not_merely_validated(self, ts, store):
        """ANTI-VACUITY on the reason. A setter that checked the length and threw
        the text away would pass every test above."""
        tk = _mk(store, ref="S4")
        store.set_severity(tk.tid, "NON_CRITICAL", "it costs legibility not correctness")
        fresh = ts.TicketStore(path=store.path)
        got = [x for x in fresh.open_tickets() if x.task_ref == "S4"][0]
        joined = " ".join(got.notes or ())
        assert "legibility" in joined, (
            f"the stated reason was not kept; notes = {got.notes!r}")


class TestBlockingIsMilestoneRelativeAndNotTheStrictField:
    def test_naming_a_milestone_does_not_touch_the_strict_blocker(self, ts, store):
        tk = _mk(store, ref="M1")
        store.set_blocks(tk.tid, "B20", "it stops the dry run from being interpretable")
        fresh = ts.TicketStore(path=store.path)
        got = [x for x in fresh.open_tickets() if x.task_ref == "M1"][0]
        assert got.blocks == "B20"
        assert got.blocker == "", (
            "setting a milestone also set the STRICT blocker. Those are different "
            "predicates: the strict one means nothing else can be worked at all.")
        assert fresh.blockers() == [], (
            "a milestone-blocking ticket appeared in blockers(), which is the "
            "stops-all-work set and must stay his strict sense")

    def test_the_milestone_query_finds_it_case_insensitively(self, ts, store):
        tk = _mk(store, ref="M2")
        store.set_blocks(tk.tid, "B20", "it would make the run uninterpretable")
        fresh = ts.TicketStore(path=store.path)
        assert len(fresh.blocking_milestone("b20")) == 1
        assert len(fresh.blocking_milestone("B21")) == 0

    def test_a_named_milestone_requires_a_reason(self, ts, store):
        tk = _mk(store, ref="M3")
        with pytest.raises(ValueError):
            store.set_blocks(tk.tid, "B20", "why")

    def test_clearing_needs_no_reason_so_a_wrong_mark_can_be_undone(self, ts, store):
        tk = _mk(store, ref="M4")
        store.set_blocks(tk.tid, "B20", "it stops the run being interpretable")
        store.set_blocks(tk.tid, "", "")
        fresh = ts.TicketStore(path=store.path)
        got = [x for x in fresh.open_tickets() if x.task_ref == "M4"][0]
        assert got.blocks == "", "a wrongly marked blocker could not be cleared"


class TestTheBucketsAreDerivedAndClose:
    def test_all_4_corners_are_reachable(self, ts, store):
        """A bucketing that cannot produce all 4 combinations is not 2 axes."""
        want = {
            "C1": ("CRITICAL", "B20"), "C2": ("CRITICAL", ""),
            "N1": ("NON_CRITICAL", "B20"), "N2": ("NON_CRITICAL", ""),
        }
        for ref, (sev, blk) in want.items():
            tk = _mk(store, ref=ref)
            store.set_severity(tk.tid, sev, "a stated reason of sufficient length")
            if blk:
                store.set_blocks(tk.tid, blk, "a stated reason of sufficient length")
        t = ts.TicketStore(path=store.path).triage()
        for bucket in ("critical_blocking", "critical_non_blocking",
                       "non_critical_blocking", "non_critical_non_blocking"):
            assert len(t[bucket]) == 1, f"{bucket} holds {len(t[bucket])}, want 1"

    def test_the_partition_closes_against_the_open_set(self, ts, store):
        for i in range(5):
            _mk(store, ref=f"P{i}")
        fresh = ts.TicketStore(path=store.path)
        t = fresh.triage()
        assert sum(len(v) for v in t.values()) == len(fresh.open_tickets()), (
            "the buckets do not sum to the open set, so a ticket is lost or "
            "double-counted")

    def test_identity_is_untouched_by_a_severity(self, ts, store):
        """THE HAZARD RULED OUT BEFORE THE FIELDS WERE ADDED. `tid_of` digests
        kind, text, task reference and anchor. If a severity ever entered it,
        triaging a ticket would mint a new identity and orphan every citation."""
        tk = _mk(store, ref="I1")
        before = tk.tid
        after = store.set_severity(before, "CRITICAL", "a stated reason long enough")
        assert after.tid == before, (
            f"the identity moved from {before} to {after.tid} when a severity was "
            f"recorded; re-kinding may move it, re-triaging must not")
