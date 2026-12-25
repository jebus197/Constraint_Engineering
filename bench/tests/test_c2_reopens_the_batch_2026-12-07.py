#!/usr/bin/env python3
"""C2, the rigour guard, has an executing mechanism. 2026-12-07.

★ WHAT WAS WRONG. The FFAFP work-queue bound is C1 plus C2. C1, the churn
bound, is enforced at `bench/confer_maths_panel_2026-09-05.stale_stamps`. C2 --
a finding that would make the orchestrator run or a runway item invalid, unsafe
or uninterpretable REOPENS the batch -- had **no executing mechanism at all**.
Both free seats found that independently in round
`batch_the_seven_fixes_2026-12-05`. `cc2`: "C2 cannot be reached by any code I
found. Nothing in the dispatcher reopens a batch." `fable`: "C2 is UNDECIDED. I
found no code path that implements it." Ticket `frx:d9409333bee4`.

★ WHY IT WAS WORSE THAN A MISSING FEATURE. The z3 result the bound rests on --
`sat` for a suppressed essential finding under C1 ALONE, an enumeration finding
1287 such states, and `unsat` under C1 and C2 together -- is a statement about
the PAIR. With C2 unimplemented the proof did not transfer to the system: what
actually ran was C1 alone, the arm the solver says CAN suppress an essential
fix. An addition nothing reaches, load-bearing inside a safety argument.

★ WHY ROW INDEX AND NOT `created` -- and the first implementation got this
wrong, which is what a P-pass is for. Keyed on `created`, C2 reported 25
qualifying findings against a brief frozen 1 second earlier, because only 1782
of 3838 tickets carry a `created` instant and **25 of the 28 that declare they
block B20 carry none -- 0.892857, Wilson [0.728041, 0.962882],
Clopper-Pearson [0.717736, 0.977335]**, measured 2026-12-07 on 2 agreeing
routes. A C2 built that way refuses EVERY dispatch for ever, and a gate that
always refuses is a gate that gets switched off -- the same reasoning that makes
C1's exclusion list load-bearing rather than tidiness. The ticket store is
APPEND-ONLY JSONL, so a ticket's FIRST ROW INDEX is its arrival exactly, with no
missing values and nothing a field edit can move.

★ THE JUDGEMENT HALF IS SAFE BY ASYMMETRY, which is why C2 may rest on a label
where C1 may not. QUALIFIED 2026-12-08: labelling a defect run-invalidating
WIDENS the set only in the ADD direction; FAILING to label an essential defect
loses the fix, which both free seats refuted with z3 and which was re-derived
on 2 routes here. Labelling one that is not run-invalidating widens the
set C2 refuses on, so a wrong label costs an extra round and never loses a fix.
`set_severity` and `set_blocks` each refuse a reason under 12 characters, so
neither label can be applied silently.

MEASURED BEHAVIOUR, 2026-12-07, against the live store at 8681 rows: a brief
recording the current count yields 0 qualifying findings; a count of 0 yields
28; a count 200 rows back yields 13, all of them recent arrivals; and an absent
or -1 count fails closed with a reason that names the cause.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
STORE = REPO_ROOT / "bench" / "tickets" / "tickets.jsonl"


def _dispatcher():
    """A fresh module object, so no test leaks state into another."""
    spec = importlib.util.spec_from_file_location(
        "_c2_panel", REPO_ROOT / "bench" / "confer_maths_panel_2026-09-05.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_c2_panel"] = mod
    try:
        spec.loader.exec_module(mod)
    except SystemExit:
        pass
    return mod


@pytest.fixture(scope="module")
def cm():
    return _dispatcher()


@pytest.fixture(scope="module")
def rows_now():
    return sum(1 for _ in STORE.open("r", encoding="utf-8", errors="replace"))


def _brief(tmp_path, body):
    p = tmp_path / "BRIEF.md"
    p.write_text(body, encoding="utf-8")
    return p


class TestTheMechanismExists:
    """`execute-do-not-grep`: the clause is CALLED, not described."""

    def test_the_three_entry_points_are_callable(self, cm):
        for name in ("reopen_required", "brief_freeze_time",
                     "brief_ticket_rows_at_freeze", "panel_reopen_ok"):
            assert callable(getattr(cm, name, None)), f"{name} is not callable"

    @pytest.mark.parametrize("owed", [([("tid", "pf", "", "CRITICAL", "B20", "a title")], ""),
                                      ([], "it cannot be evaluated")],
                             ids=["a late finding", "no answer"])
    def test_the_dispatcher_calls_reopen_required(self, tmp_path, monkeypatch, owed):
        """A mechanism nothing reaches is not additive, so the dispatcher's own `main` is
        run: with no seat to dispatch, every step before this one answered, and the step
        after it raising. It refuses with exit 9, and goes on only when it is told to
        dispatch anyway or when nothing is owed."""
        class WentOn(Exception):
            pass

        def went_on():
            raise WentOn

        d = _dispatcher()
        for name, answer in (
                ("resolve_brief", None), ("_validate_brief_or_refuse", None),
                ("select_models", []), ("_refuse_if_the_suite_state_is_unknown", None),
                ("_refuse_if_topology_is_skipped", 0), ("_refuse_if_a_joint_round_is_owed", 0),
                ("stamp_brief_at_dispatch", ""), ("freeze_batch_row", ""),
                ("stale_stamps", []), ("reopen_required", owed)):
            monkeypatch.setattr(d, name, lambda *_a, answer=answer: answer)
        monkeypatch.setattr(d, "_write_topology_record", went_on)
        monkeypatch.setattr(d, "LOGS", tmp_path)
        monkeypatch.setattr(d, "PROMPT", "")
        monkeypatch.delenv("PANEL_REOPEN_OK", raising=False)
        assert d.main() == 9
        monkeypatch.setenv("PANEL_REOPEN_OK", "1")
        with pytest.raises(WentOn):
            d.main()
        monkeypatch.delenv("PANEL_REOPEN_OK")
        monkeypatch.setattr(d, "reopen_required", lambda _brief: ([], ""))
        with pytest.raises(WentOn):
            d.main()


class TestItFailsClosed:
    """Every unevaluable state must refuse: that is the direction that cannot
    suppress an essential fix."""

    def test_an_absent_row_count_cannot_be_evaluated(self, cm, tmp_path):
        rows, why = cm.reopen_required(
            _brief(tmp_path, "FROZEN AT 2026-12-07T06:00:00+00:00\n"))
        assert rows == []
        assert "no usable TICKET ROWS AT FREEZE" in why

    def test_a_negative_row_count_cannot_be_evaluated(self, cm, tmp_path):
        """-1 is what the stamper records for an unreadable store. It must not
        be mistaken for 0, which would make every ticket a later arrival."""
        rows, why = cm.reopen_required(
            _brief(tmp_path, "TICKET ROWS AT FREEZE -1\n"))
        assert rows == []
        assert "no usable TICKET ROWS AT FREEZE" in why

    def test_a_missing_brief_cannot_be_evaluated(self, cm, tmp_path):
        rows, why = cm.reopen_required(tmp_path / "nope.md")
        assert rows == []
        assert why

    def test_brief_ticket_rows_rejects_a_negative(self, cm, tmp_path):
        assert cm.brief_ticket_rows_at_freeze(
            _brief(tmp_path, "TICKET ROWS AT FREEZE -1\n")) is None

    def test_brief_ticket_rows_reads_a_real_count(self, cm, tmp_path):
        assert cm.brief_ticket_rows_at_freeze(
            _brief(tmp_path, "TICKET ROWS AT FREEZE 4242\n")) == 4242


class TestTheDecisionIsMonotoneInRowIndex:

    def test_a_current_count_qualifies_nothing(self, cm, tmp_path, rows_now):
        rows, why = cm.reopen_required(
            _brief(tmp_path, f"TICKET ROWS AT FREEZE {rows_now}\n"))
        assert why == ""
        assert rows == [], (
            f"a brief frozen at the store's current size reports "
            f"{len(rows)} later arrival(s): {[r[0] for r in rows[:5]]}")

    def test_a_zero_count_qualifies_every_live_blocker(self, cm, tmp_path):
        rows, _ = cm.reopen_required(
            _brief(tmp_path, "TICKET ROWS AT FREEZE 0\n"))
        assert len(rows) > 0
        for tid, kind, where, sev, blocks, _title in rows:
            assert sev.upper() == "CRITICAL"
            assert blocks.strip()

    def test_the_count_is_monotone(self, cm, tmp_path, rows_now):
        """Freezing EARLIER can never qualify FEWER findings."""
        seen = []
        for back in (0, 200, 2000, rows_now):
            rows, _ = cm.reopen_required(
                _brief(tmp_path, f"TICKET ROWS AT FREEZE {rows_now - back}\n"))
            seen.append(len(rows))
        assert seen == sorted(seen), (
            f"qualifying counts are not monotone in freeze position: {seen}")

    def test_a_zero_count_is_the_maximum(self, cm, tmp_path, rows_now):
        at_zero, _ = cm.reopen_required(
            _brief(tmp_path, "TICKET ROWS AT FREEZE 0\n"))
        mid, _ = cm.reopen_required(
            _brief(tmp_path, f"TICKET ROWS AT FREEZE {max(0, rows_now - 200)}\n"))
        assert len(mid) <= len(at_zero)


class TestOnlyQualifyingFindingsReopen:

    def test_a_non_critical_blocker_does_not_qualify(self, cm, tmp_path):
        """Severity and `blocks` are BOTH required."""
        rows, _ = cm.reopen_required(
            _brief(tmp_path, "TICKET ROWS AT FREEZE 0\n"))
        assert all(r[3].upper() == "CRITICAL" for r in rows)

    def test_a_critical_with_no_blocks_does_not_qualify(self, cm, tmp_path):
        rows, _ = cm.reopen_required(
            _brief(tmp_path, "TICKET ROWS AT FREEZE 0\n"))
        assert all(r[4].strip() for r in rows)

    def test_the_row_index_map_is_first_occurrence(self, cm):
        """An append-only store repeats a tid on every update; C2 must take the
        FIRST row, which is the arrival, not the latest edit."""
        first = cm._ticket_first_row_index()
        assert first, "the row index map is empty"
        assert all(isinstance(v, int) and v >= 0 for v in first.values())
        import json
        seen = {}
        with STORE.open("r", encoding="utf-8", errors="replace") as fh:
            for i, line in enumerate(fh):
                line = line.strip()
                if not line:
                    continue
                try:
                    tid = json.loads(line).get("tid")
                except Exception:                                  # noqa: BLE001
                    continue
                if tid and tid not in seen:
                    seen[tid] = i
        assert first == seen


class TestTheQualifyingRunResets:
    """★ ADDED 2026-12-07 BECAUSE A MUTATION SURVIVED. `M4b` of
    `scripts/the_c2_mechanism_mutations_2026-12-07.py` removed the
    `since.pop(tid, None)` that resets the run on a non-qualifying row, and the
    guard stayed GREEN -- so the reset semantics were unpinned.

    WHY THE SEMANTICS MATTER. A ticket may qualify, be CLEARED, and be
    re-labelled run-invalidating again AFTER the freeze. Without the reset its
    qualifying index stays at the FIRST time it ever qualified, which is before
    the freeze, so C2 admits the dispatch and the re-labelling is suppressed --
    the same escape the free round found for the first-row rule, one step along.
    """

    @staticmethod
    def _store(tmp_path, rows):
        d = tmp_path / "bench" / "tickets"
        d.mkdir(parents=True)
        import json
        (d / "tickets.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        return tmp_path

    def test_a_relabelling_after_the_freeze_counts_from_the_relabelling(
            self, cm, tmp_path, monkeypatch):
        """row 0 qualifies, row 1 clears it, row 2 re-qualifies. Frozen at 2,
        the ticket MUST be reported: its current run began at row 2."""
        rows = [
            {"tid": "aaa", "status": "OPEN", "severity": "CRITICAL", "blocks": "B20"},
            {"tid": "aaa", "status": "OPEN", "severity": "NON_CRITICAL", "blocks": ""},
            {"tid": "aaa", "status": "OPEN", "severity": "CRITICAL", "blocks": "B20"},
        ]
        monkeypatch.setattr(cm, "_REPO", self._store(tmp_path, rows))
        since = cm._ticket_qualifying_since_row_index(frozenset({"OPEN"}))
        assert since.get("aaa") == 2, (
            f"the qualifying run must begin at the RE-labelling, got {since}")

    def test_an_unbroken_run_keeps_its_first_qualifying_row(self, cm, tmp_path,
                                                            monkeypatch):
        """The converse, so the reset cannot be implemented as 'always take the
        last row' -- which is a different mutation (M5) and also wrong."""
        rows = [
            {"tid": "bbb", "status": "OPEN", "severity": "", "blocks": ""},
            {"tid": "bbb", "status": "OPEN", "severity": "CRITICAL", "blocks": "B20"},
            {"tid": "bbb", "status": "OPEN", "severity": "CRITICAL", "blocks": "B20"},
        ]
        monkeypatch.setattr(cm, "_REPO", self._store(tmp_path, rows))
        since = cm._ticket_qualifying_since_row_index(frozenset({"OPEN"}))
        assert since.get("bbb") == 1, (
            f"an unbroken run must keep its FIRST qualifying row, got {since}")

    def test_a_ticket_that_never_qualifies_is_absent(self, cm, tmp_path,
                                                     monkeypatch):
        rows = [{"tid": "ccc", "status": "OPEN", "severity": "NON_CRITICAL",
                 "blocks": "B20"},
                {"tid": "ccc", "status": "OPEN", "severity": "CRITICAL",
                 "blocks": ""}]
        monkeypatch.setattr(cm, "_REPO", self._store(tmp_path, rows))
        assert "ccc" not in cm._ticket_qualifying_since_row_index(
            frozenset({"OPEN"}))

    def test_the_index_is_never_below_the_first_row_index(self, cm):
        """The property the monotonicity argument rests on: the qualifying
        index can only ever be LATER than the arrival, so the refusal set can
        only WIDEN relative to the first-row rule, never narrow."""
        first = cm._ticket_first_row_index()
        since = cm._ticket_qualifying_since_row_index(
            frozenset({"OPEN", "UNDECIDED", "UNCONFIRMED", "CONTESTED",
                       "CORROBORATED", "REOPENED", "WITHHELD"}))
        offenders = {t: (first.get(t), i) for t, i in since.items()
                     if first.get(t) is not None and i < first[t]}
        assert not offenders, (
            f"the qualifying index is BELOW the arrival for {offenders}")


class TestTheStamperHonoursItsRepo:
    """★ ADDED 2026-12-07 BECAUSE A MUTATION SURVIVED. `M7b` reverted
    `_ticket_row_count(repo)` to `_ticket_row_count()` and the guard stayed
    GREEN. The `fable` seat found the original defect: `stamp_block` took a
    `repo` argument and then counted the DEFAULT store, so a brief stamped for
    a non-default repository carried the wrong count -- and C2 compares against
    that count, so the wrong store's size would decide which findings qualify.
    """

    def test_the_count_comes_from_the_repo_it_is_given(self, tmp_path):
        import json
        spec = importlib.util.spec_from_file_location(
            "_c2_stamper4",
            REPO_ROOT / "scripts" / "stamp_the_brief_artefacts_2026-11-06.py")
        stb = importlib.util.module_from_spec(spec)
        sys.modules["_c2_stamper4"] = stb
        try:
            spec.loader.exec_module(stb)
        except SystemExit:
            pass
        d = tmp_path / "bench" / "tickets"
        d.mkdir(parents=True)
        (d / "tickets.jsonl").write_text(
            "".join(json.dumps({"tid": f"t{i}"}) + "\n" for i in range(7)),
            encoding="utf-8")
        assert stb._ticket_row_count(tmp_path) == 7

        #: ★ AND THE CALL SITE, NOT ONLY THE HELPER. The first version of this
        #: test asserted `_ticket_row_count(tmp_path) == 7` and nothing else,
        #: so mutation M7b -- which reverts `stamp_block`'s CALL from
        #: `_ticket_row_count(repo)` to `_ticket_row_count()` -- SURVIVED it.
        #: The helper was correct all along; the defect was the caller passing
        #: nothing. `execute-do-not-grep`: test the form that is live, and the
        #: live form here is the block the stamper emits.
        (tmp_path / "scripts").mkdir(exist_ok=True)
        (tmp_path / "scripts" / "suite_record.py").write_text(
            "", encoding="utf-8")
        block = stb.stamp_block("names `scripts/suite_record.py`", tmp_path)
        assert block.strip(), (
            "the stamper produced an empty block, so this test would pass "
            "vacuously -- it needs a text naming an artefact present under "
            "the temp repository")
        import re as _re
        m = _re.search(r"^TICKET ROWS AT FREEZE (\d+)$", block, _re.M)
        assert m, f"no row-count line in the block:\n{block}"
        assert int(m.group(1)) == 7, (
            f"stamp_block emitted {m.group(1)} for a repository whose store "
            f"holds 7 rows: it counted a different store, and C2 compares "
            f"against this number")
        live = stb._ticket_row_count(REPO_ROOT)
        assert live != 7, (
            "the real store happens to hold 7 rows, so this test cannot "
            "discriminate; pick a different fixture size")


class TestTheOverrideIsExplicit:

    def test_a_falsy_value_is_not_an_override(self, cm):
        """`PANEL_STALE_OK=0` overrode C1 until 2026-12-06 because the read was
        `bool(strip())`. C2 must not repeat it."""
        for v in ("", "0", "00", "false", "no", "off", "none", "FALSE"):
            assert cm.panel_reopen_ok({"PANEL_REOPEN_OK": v}) is False, v

    def test_a_truthy_value_is_an_override(self, cm):
        for v in ("1", "yes", "true", "on"):
            assert cm.panel_reopen_ok({"PANEL_REOPEN_OK": v}) is True, v

    def test_an_absent_variable_is_not_an_override(self, cm):
        assert cm.panel_reopen_ok({}) is False


class TestTheStamperRecordsWhatC2Needs:

    def test_the_block_carries_both_lines(self):
        spec = importlib.util.spec_from_file_location(
            "_c2_stamper",
            REPO_ROOT / "scripts" / "stamp_the_brief_artefacts_2026-11-06.py")
        stb = importlib.util.module_from_spec(spec)
        sys.modules["_c2_stamper"] = stb
        try:
            spec.loader.exec_module(stb)
        except SystemExit:
            pass
        block = stb.stamp_block(
            "names `hooks/pre-commit` and `scripts/suite_record.py`")
        assert "FROZEN AT " in block
        assert "TICKET ROWS AT FREEZE " in block
        assert stb._ticket_row_count() > 0

    def test_an_unreadable_store_records_minus_one_not_zero(self, tmp_path):
        """★ THE -1 IS LOAD-BEARING AND NOTHING TESTED IT, found by mutation M8
        of `scripts/the_c2_mechanism_mutations_2026-12-07.py`.

        0 would be indistinguishable from an EMPTY store, and C2 treats a
        recorded 0 as "the batch froze before every existing ticket" -- so an
        unreadable store would make all 28 live blockers look like later
        arrivals and refuse every dispatch. -1 is a value C2 rejects as unusable
        and fails closed on with a reason that names the cause. The 2 must never
        be collapsed, the same distinction `seat_readiness` draws between
        "nothing to configure" and "unconfigured"."""
        spec = importlib.util.spec_from_file_location(
            "_c2_stamper3",
            REPO_ROOT / "scripts" / "stamp_the_brief_artefacts_2026-11-06.py")
        stb = importlib.util.module_from_spec(spec)
        sys.modules["_c2_stamper3"] = stb
        try:
            spec.loader.exec_module(stb)
        except SystemExit:
            pass
        assert not (tmp_path / "bench" / "tickets" / "tickets.jsonl").exists()
        assert stb._ticket_row_count(tmp_path) == -1, (
            "an unreadable store must record -1, never 0")

    def test_a_stamped_block_is_readable_by_c2(self, cm, tmp_path):
        """End to end: what the stamper writes is what C2 reads."""
        spec = importlib.util.spec_from_file_location(
            "_c2_stamper2",
            REPO_ROOT / "scripts" / "stamp_the_brief_artefacts_2026-11-06.py")
        stb = importlib.util.module_from_spec(spec)
        sys.modules["_c2_stamper2"] = stb
        try:
            spec.loader.exec_module(stb)
        except SystemExit:
            pass
        #: ★ THE INPUT MUST NAME AN ARTEFACT THE STAMPER RECOGNISES, and the
        #: first version of this test did not. `named_artefacts` returned [] for
        #: a text naming only `hooks/pre-commit`, so `stamp_block` correctly
        #: returned "" and C2 then had nothing to read. The test failed and the
        #: product was right -- the recorded class `a falsifier on a satisfied
        #: precondition proves nothing`, caught here by running it.
        brief = _brief(tmp_path, stb.stamp_block(
            "names `scripts/suite_record.py` and `bench/ticket_store.py`"))
        assert brief.read_text(encoding="utf-8").strip(), (
            "the stamper produced an empty block, so this test would pass "
            "vacuously")
        assert cm.brief_ticket_rows_at_freeze(brief) is not None
        assert cm.brief_freeze_time(brief) is not None
        rows, why = cm.reopen_required(brief)
        assert why == ""
        assert rows == [], "a freshly stamped brief cannot already be outrun"


class TestTheLabelsArrivalIsWhatCounts:
    """fable seat, 2026-12-07. `propose` writes a ticket with no severity and
    no `blocks`; each label is a LATER appended row. Keyed on the ticket's
    first row, a finding filed before the freeze and judged run-invalidating
    after it was admitted. Run against the REAL store class in a private tree."""

    @pytest.fixture()
    def private(self, tmp_path, monkeypatch):
        import shutil
        root = tmp_path.resolve()
        (root / "bench" / "tickets").mkdir(parents=True)
        shutil.copy(REPO_ROOT / "bench" / "ticket_store.py",
                    root / "bench" / "ticket_store.py")
        spec = importlib.util.spec_from_file_location(
            "_c2_private_store", root / "bench" / "ticket_store.py")
        ts = importlib.util.module_from_spec(spec)
        sys.modules["_c2_private_store"] = ts
        spec.loader.exec_module(ts)
        store = ts.TicketStore()
        assert root in store.path.parents, "the private store is not private"
        mod = _dispatcher()
        monkeypatch.setattr(mod, "_REPO", root)
        return mod, store, root

    def _rows(self, store):
        return sum(1 for _ in store.path.open("r", encoding="utf-8"))

    def test_a_label_applied_after_the_freeze_reopens(self, private):
        mod, store, root = private
        t, _ = store.propose("frx", "filed before the freeze, judged after it",
                             "a defect that makes the bounded run "
                             "uninterpretable, found late", source="test")
        frozen = self._rows(store)
        store.set_severity(t.tid, "CRITICAL", "judged run-invalidating later")
        store.set_blocks(t.tid, "B20", "it invalidates the bounded run")
        rows, why = mod.reopen_required(
            _brief(root, f"TICKET ROWS AT FREEZE {frozen}\n"))
        assert why == ""
        assert [r[0] for r in rows] == [t.tid]

    def test_a_label_applied_before_the_freeze_does_not(self, private):
        mod, store, root = private
        t, _ = store.propose("frx", "filed and judged before the freeze",
                             "a defect that makes the bounded run "
                             "uninterpretable, found early", source="test")
        store.set_severity(t.tid, "CRITICAL", "judged run-invalidating early")
        store.set_blocks(t.tid, "B20", "it invalidates the bounded run")
        rows, why = mod.reopen_required(
            _brief(root, f"TICKET ROWS AT FREEZE {self._rows(store)}\n"))
        assert (rows, why) == ([], "")

    def test_every_live_qualifying_ticket_has_a_since_row(self, cm):
        """Else the real store would refuse every dispatch for ever."""
        import importlib.util as ilu
        spec = ilu.spec_from_file_location(
            "_c2_live_store", REPO_ROOT / "bench" / "ticket_store.py")
        ts = ilu.module_from_spec(spec)
        sys.modules["_c2_live_store"] = ts
        spec.loader.exec_module(ts)
        since = cm._ticket_qualifying_since_row_index(ts.LIVE)
        first = cm._ticket_first_row_index()
        live = [t for t in ts.TicketStore()._by_tid.values()
                if t.status in ts.LIVE
                and (t.severity or "").upper() == "CRITICAL"
                and (t.blocks or "").strip()]
        assert live, "a falsifier on an empty set proves nothing"
        assert all(t.tid in since for t in live)
        assert all(since[t.tid] >= first[t.tid] for t in live)


class TestC1SeesTheWholeBatch:
    """★ C1's BATCH HALF, ADOPTED FROM THE FREE SEAT `fable` ON 2026-12-08.

    Round `batch_the_seven_fixes_2026-12-05`, seat `fable`, which found 3 routes
    that defeated `stale_stamps` with no `PANEL_STALE_OK` set. All 3 were
    REPRODUCED against the live module on 2026-12-08 BEFORE the repair was
    written, because a panel's proposal is a hypothesis and not a fix:

      1. An untracked DIRECTORY collapses to a single `?? dir/` porcelain row.
         `dir/` is not a file, so it hashed as ABSENT and edits to every file
         inside it moved nothing.
      2. A staged RENAME reports `R  new -> old`, so the path became that
         literal string, resolved to nothing, and hashed ABSENT.
      3. The stamper never wrote the `<batch source set>` row at all --
         `BATCH_ROW_NAME` was READ by `stale_stamps` and written by NOTHING in
         the tree -- so every round since 2026-12-05 was bounded by the
         artefacts a brief HAPPENS to name, which is the 16-of-48 = 0.333333
         coverage the batch row exists to replace.

    A 4th hole was found here while repairing those: `batch_source_digest`
    returned `(None, 0)` BOTH when git failed AND when the tree was clean, and
    `stale_stamps` reads None as COULD NOT BE DERIVED -- so a brief frozen
    against a clean tree could never be refused however much work followed it.
    An empty changed set is a DERIVED answer rather than an unknown one.
    CORRECTED 2026-12-08: it used to say "hashes to the empty
    accumulator's digest", which stopped being true when HEAD was folded
    into the accumulator the same day. The VALUE changed; the property --
    that `(None, 0)` means only that git could not answer -- did not.

    ★ THESE TESTS LIVE IN THIS FILE RATHER THAN THEIR OWN, AND THAT IS THE
    CEILING BINDING ITS AUTHOR FOR THE SECOND TIME IN A DAY. A new guard file
    would push the board from 383 to 384, which `bench/board_budget.py`'s
    non-increasing ratchet refuses; leaving it off the board would turn
    `test_every_recent_guard_is_on_the_board_2026-12-06.py` red. This file is
    already on the board and already owns C1 and C2, so the cases belong here.

    ★ EVERY TEST CALLS THE LIVE FUNCTIONS against a real git repository. None
    reads source text, because a source-text assertion cannot catch a producer
    and a consumer that disagree.
    """

    @staticmethod
    def _git(cwd, *a):
        import subprocess
        subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a],
                       cwd=cwd, check=True, capture_output=True)

    @pytest.fixture()
    def tree(self, tmp_path):
        """A fresh module AND a fresh repo per test, so no state leaks."""
        m = _dispatcher()
        r = tmp_path / "r"
        (r / "scripts").mkdir(parents=True)
        (r / "scripts" / "named.py").write_text("named = 1\n", encoding="utf-8")
        (r / "scripts" / "unnamed.py").write_text("unnamed = 1\n", encoding="utf-8")
        (r / "scripts" / "mv_src.py").write_text("mv = 1\n" * 40, encoding="utf-8")
        for helper in ("stamp_the_brief_artefacts_2026-11-06.py",
                       "suite_record.py"):
            (r / "scripts" / helper).write_bytes(
                (REPO_ROOT / "scripts" / helper).read_bytes())
        (r / "bench" / "logs" / "round").mkdir(parents=True)
        self._git(r, "init", "-q")
        self._git(r, "add", "-A")
        self._git(r, "commit", "-qm", "base")
        m._REPO = r
        return m, r

    def test_an_edit_inside_an_untracked_directory_moves_the_digest(self, tree):
        m, r = tree
        (r / "newpkg").mkdir()
        (r / "newpkg" / "guard.py").write_text("v = 1\n", encoding="utf-8")
        before, _ = m.batch_source_digest()
        (r / "newpkg" / "guard.py").write_text("v = 2\n", encoding="utf-8")
        after, _ = m.batch_source_digest()
        assert before and after, "the digest could not be derived at all"
        assert before != after, (
            "an edit inside an untracked directory is invisible to C1; git "
            "collapses it to one `?? dir/` row and `-uall` is what expands it")

    # -- 4 MORE BLIND ROUTES, CLOSED 2026-12-09 BY SEAT `fable`, JOINT ROUND --
    #: Each was BLIND when driven against this function before the repair and
    #: each test fails if its clause is reverted.
    @pytest.mark.parametrize("flag", ["--skip-worktree", "--assume-unchanged"])
    def test_an_edit_to_an_index_flagged_path_moves_the_digest(self, tree, flag):
        m, r = tree
        self._git(r, "update-index", flag, "scripts/named.py")
        before, _ = m.batch_source_digest()
        (r / "scripts" / "named.py").write_text("named = 2\n", encoding="utf-8")
        after, _ = m.batch_source_digest()
        assert before and after, "the digest could not be derived at all"
        assert before != after, (
            f"`git status` does not report an edit to a {flag} path, so C1 "
            f"cannot see it unless `git ls-files -v` is consulted")

    def test_an_edit_inside_a_nested_repository_moves_the_digest(self, tree):
        m, r = tree
        (r / "nest").mkdir()
        (r / "nest" / "n.py").write_text("v = 1\n", encoding="utf-8")
        self._git(r / "nest", "init", "-q")
        before, _ = m.batch_source_digest()
        (r / "nest" / "n.py").write_text("v = 2\n", encoding="utf-8")
        after, _ = m.batch_source_digest()
        assert before and after, "the digest could not be derived at all"
        assert before != after, (
            "`-uall` does not expand a nested repository; it stays one "
            "`?? dir/` row, which hashed as ABSENT whatever it held")

    def test_an_edit_behind_an_untracked_directory_symlink_moves_the_digest(
            self, tree, tmp_path):
        m, r = tree
        ext = tmp_path / "outside"
        ext.mkdir()
        (ext / "e.py").write_text("v = 1\n", encoding="utf-8")
        (r / "lnk").symlink_to(ext, target_is_directory=True)
        before, _ = m.batch_source_digest()
        (ext / "e.py").write_text("v = 2\n", encoding="utf-8")
        after, _ = m.batch_source_digest()
        assert before and after, "the digest could not be derived at all"
        assert before != after, (
            "an untracked symlink to a directory is 1 row and is not a file, "
            "so it hashed as ABSENT and everything behind it was invisible")

    def test_an_unflagged_clean_tree_is_still_stable(self, tree):
        """ANTI-OVER-CORRECTION: 2 reads of an unchanged tree agree."""
        m, r = tree
        assert m.batch_source_digest() == m.batch_source_digest()

    def test_an_edit_to_a_staged_rename_moves_the_digest(self, tree):
        m, r = tree
        self._git(r, "mv", "scripts/mv_src.py", "scripts/mv_dst.py")
        before, _ = m.batch_source_digest()
        with (r / "scripts" / "mv_dst.py").open("a", encoding="utf-8") as fh:
            fh.write("x = 2\n")
        after, _ = m.batch_source_digest()
        assert before and after, "the digest could not be derived at all"
        assert before != after, (
            "an edit to a staged rename is invisible to C1; the arrow form "
            "resolves to no file and hashes as ABSENT")

    def test_a_path_containing_a_space_moves_the_digest(self, tree):
        m, r = tree
        p = r / "scripts" / "has space.py"
        p.write_text("s = 1\n", encoding="utf-8")
        before, _ = m.batch_source_digest()
        p.write_text("s = 2\n", encoding="utf-8")
        after, _ = m.batch_source_digest()
        assert before and after, "the digest could not be derived at all"
        assert before != after, (
            "git QUOTES a spaced path in the line-oriented format; `-z` emits "
            "raw bytes with no quoting")

    def test_the_freeze_writes_the_batch_row_and_catches_unnamed_work(self, tree):
        m, r = tree
        (r / "scripts" / "named.py").write_text("named = 2\n", encoding="utf-8")
        (r / "scripts" / "unnamed.py").write_text("unnamed = 2\n", encoding="utf-8")
        brief = r / "bench" / "logs" / "round" / "BRIEF.md"
        brief.write_text("# T\n\n## BODY\n\nReview `scripts/named.py`.\n",
                         encoding="utf-8")
        prompt = m.stamp_brief_at_dispatch(brief, brief.read_text())
        prompt = m.freeze_batch_row(brief, prompt)
        assert prompt == brief.read_text(), (
            "the seats must receive the FROZEN text, not the text bound before "
            "the stamp -- writing the file without returning it is a cosmetic "
            "fix wearing a real one's name")
        assert m.BATCH_ROW_NAME in brief.read_text(), (
            "no batch row was written, so C1 covers named artefacts only")
        assert m.stale_stamps(brief) == [], "a fresh freeze must not be stale"
        (r / "scripts" / "unnamed.py").write_text("unnamed = 3\n", encoding="utf-8")
        stale = m.stale_stamps(brief)
        assert stale, "work after the freeze on an UNNAMED file passed C1"
        assert any(rel == m.BATCH_ROW_NAME for rel, *_ in stale), (
            "it was caught, but not by the batch row, so the batch half is "
            "still doing nothing")

    def test_a_brief_naming_no_artefact_is_still_frozen(self, tree):
        m, r = tree
        (r / "scripts" / "unnamed.py").write_text("unnamed = 2\n", encoding="utf-8")
        brief = r / "bench" / "logs" / "round" / "BRIEF.md"
        brief.write_text("# T\n\n## BODY\n\nNo path is named here.\n",
                         encoding="utf-8")
        prompt = m.stamp_brief_at_dispatch(brief, brief.read_text())
        m.freeze_batch_row(brief, prompt)
        assert m.BATCH_ROW_NAME in brief.read_text(), (
            "the stamper writes no table when nothing resolves, so without a "
            "batch row this brief escapes C1 entirely")
        assert m.stale_stamps(brief) == []
        (r / "scripts" / "unnamed.py").write_text("unnamed = 3\n", encoding="utf-8")
        assert m.stale_stamps(brief), "a brief naming no artefact escaped C1"

    def test_a_clean_tree_at_freeze_is_still_bounded(self, tree):
        """★ THE 4th HOLE, FOUND WHILE REPAIRING THE OTHER 3."""
        m, r = tree
        brief = r / "bench" / "logs" / "round" / "BRIEF.md"
        brief.write_text("# T\n\n## BODY\n\nNo path is named here.\n",
                         encoding="utf-8")
        prompt = m.stamp_brief_at_dispatch(brief, brief.read_text())
        m.freeze_batch_row(brief, prompt)
        assert m.BATCH_ROW_NAME in brief.read_text(), (
            "a clean tree produced no row, so a brief frozen against one could "
            "never be refused however much work followed")
        assert m.stale_stamps(brief) == [], (
            "still clean, so this is a FALSE REFUSAL")
        (r / "scripts" / "unnamed.py").write_text("unnamed = 9\n", encoding="utf-8")
        assert m.stale_stamps(brief), "clean at freeze then dirty escaped C1"

    def test_a_clean_tree_with_no_table_is_not_refused(self, tree):
        """The other direction: no freeze happened, so nothing may be stale."""
        m, r = tree
        brief = r / "bench" / "logs" / "round" / "BRIEF.md"
        brief.write_text("# T\n\n## BODY\n\nNo path is named here.\n",
                         encoding="utf-8")
        assert m.stale_stamps(brief) == [], "false refusal on a clean tree"

    def test_the_freeze_is_idempotent(self, tree):
        m, r = tree
        (r / "scripts" / "named.py").write_text("named = 2\n", encoding="utf-8")
        brief = r / "bench" / "logs" / "round" / "BRIEF.md"
        brief.write_text("# T\n\n## BODY\n\nReview `scripts/named.py`.\n",
                         encoding="utf-8")
        prompt = m.stamp_brief_at_dispatch(brief, brief.read_text())

        #: ★ ROWS, NOT OCCURRENCES -- corrected 2026-12-08 with the writer it
        #: guards. This counted `body.count(BATCH_ROW_NAME)`, which is a
        #: SUBSTRING count over the whole brief, and so it could only ever agree
        #: with a writer that also tested a substring. Both were wrong together,
        #: which is why neither caught the live failure: the batch brief of
        #: 2026-12-08 QUOTES the literal while discussing the mechanism, the
        #: writer returned early, and no row was written at all. A test that
        #: shares its subject's assumption confirms the assumption, not the
        #: behaviour -- and every fixture in this class is prose with 0
        #: occurrences of the literal, so none of them could reach it.
        import re as _re
        rowpat = _re.compile(
            r"^\|\s*`" + _re.escape(m.BATCH_ROW_NAME)
            + r"`\s*\|\s*`[0-9a-f]{16}`\s*\|", _re.M)

        m.freeze_batch_row(brief, prompt)
        once = len(rowpat.findall(brief.read_text()))
        m.freeze_batch_row(brief, brief.read_text())
        twice = len(rowpat.findall(brief.read_text()))
        assert once == 1 and twice == 1, (
            f"{once} row(s) after 1 freeze and {twice} after 2; the stamper's "
            f"own measured defect was that a second call appends a second table")

        #: ★ AND THE CASE NO FIXTURE IN THIS CLASS COULD REACH: a brief that
        #: MENTIONS the literal in its prose must still get a row. This is the
        #: live 2026-12-08 failure, driven.
        brief2 = brief.parent / "BRIEF_PROSE.md"
        brief2.write_text(
            "# T\n\n## BODY\n\nReview `scripts/named.py`. The writer keys on "
            'BATCH_ROW_NAME = "<batch source set>" which is quoted here on '
            "purpose.\n", encoding="utf-8")
        p2 = m.stamp_brief_at_dispatch(brief2, brief2.read_text())
        m.freeze_batch_row(brief2, p2)
        got = len(rowpat.findall(brief2.read_text()))
        assert got == 1, (
            f"a brief that merely MENTIONS {m.BATCH_ROW_NAME!r} in prose got "
            f"{got} batch row(s); the substring test made the writer return "
            f"early and C1's batch half did not bind on the very round that "
            f"was reviewing it")

    def test_COMMITTING_work_moves_the_digest(self, tree):
        """★ THE HOLE BOTH FREE SEATS FOUND, DRIVEN. Ticket pf:caa6c4e85bd7.

        The digest covers paths that DIFFER FROM HEAD, so committing work used
        to REMOVE it from view and the bound reported CLEAN. `cc2` demonstrated
        it as route R1, `fable` as blind routes 1 and 2 -- the second needing
        only SOME OTHER file to be committed, not the batch itself.

        2 arms, because the fix must do more than change a number: the digest
        must MOVE when work is committed, and it must still be DERIVED (not
        None) on a clean tree, which is the property the earlier repair bought.
        """
        #: ★ CLEAN -> COMMIT -> CLEAN, which is `cc2`'s route R1 verbatim and
        #: the ONLY arm that isolates HEAD. 2 earlier versions of this test were
        #: wrong and the mutation harness caught both on 2026-12-08:
        #:   1. committing the BATCH emptied the changed set, so the digest moved
        #:      for that reason and HEAD's absence was invisible;
        #:   2. committing some OTHER file still changed the set, because a file
        #:      must be STAGED to be committed and a staged file is in porcelain.
        #: The changed set must be IDENTICAL on both sides of the commit, and the
        #: only way to arrange that is for it to be EMPTY on both sides. Then the
        #: single difference between the 2 digests is HEAD.
        #:
        #: ★ THE FIXTURE PATH IS NOT UNDER scripts/ OR bench/tests/, DELIBERATELY
        #: -- DO NOT "TIDY" IT BACK. `hooks/material_impact_gate.py` refuses a
        #: command creating a new file in either directory and matches the PATH
        #: TEXT, so a fixture path inside a temporary repository reads as a real
        #: expansion. It refused this very test while it was being written.
        #: Ticket pf:8af9801d922f.
        import subprocess
        m, r = tree

        def _porcelain():
            return subprocess.run(["git", "status", "--porcelain"], cwd=str(r),
                                  capture_output=True, text=True).stdout

        subprocess.run(["git", "add", "-A"], cwd=str(r), capture_output=True)
        subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t",
                        "commit", "-m", "settle"], cwd=str(r), capture_output=True)
        assert _porcelain().strip() == "", f"fixture not clean: {_porcelain()!r}"
        before, nb = m.batch_source_digest()
        head_before = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(r),
                                     capture_output=True, text=True).stdout.strip()

        (r / "bench").mkdir(parents=True, exist_ok=True)
        (r / "bench" / "fixture_committed.py").write_text("z = 1\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=str(r), check=True,
                       capture_output=True)
        subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t",
                        "commit", "-m", "work"], cwd=str(r), check=True,
                       capture_output=True)
        assert _porcelain().strip() == "", f"tree not clean after: {_porcelain()!r}"
        after, na = m.batch_source_digest()
        head_after = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(r),
                                    capture_output=True, text=True).stdout.strip()
        assert head_before != head_after, "the fixture did not actually commit"
        assert nb == na == 0, (
            f"the changed set must be EMPTY on both sides or this tests the set "
            f"rather than HEAD: {nb} -> {na}")
        assert after is not None, (
            "a clean tree must still be DERIVED, never unknown -- that is the "
            "4th hole this file already records")
        assert after != before, (
            f"committing the work left the digest at {before!r} with "
            f"{nb} -> {na} path(s): the churn bound still reports CLEAN on work "
            f"that was committed between the freeze and the dispatch")

    def test_a_clean_tree_is_still_derived_after_the_HEAD_change(self, tree):
        """ANTI-OVER-CORRECTION. Folding HEAD in must not turn a clean tree back
        into an unknown, which would re-open the hole the 2026-12-08 repair of
        `(None, 0)` closed."""
        m, r = tree
        digest, n = m.batch_source_digest()
        assert digest is not None, (digest, n)
        assert isinstance(digest, str) and len(digest) == 16, digest

    def test_a_git_failure_is_unknown_rather_than_clean(self, tree):
        """`(None, 0)` must mean UNKNOWN, never `nothing changed`."""
        m, r = tree
        m._REPO = r / "scripts" / "named.py"      # not a directory: git cannot run
        digest, n = m.batch_source_digest()
        assert digest is None and n == 0, (
            f"git could not answer, so the digest must be None rather than a "
            f"value a reader would trust; got {digest!r}, {n}")

    def test_the_two_exclusion_lists_stay_asymmetric(self, tree):
        """Only the PARSER is shared; adopting the suite's list would refuse
        every dispatch, because a brief writes into `bench/logs/`."""
        m, _ = tree
        spec = importlib.util.spec_from_file_location(
            "_c1_suite_record", REPO_ROOT / "scripts" / "suite_record.py")
        sr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sr)
        assert "bench/logs/" in m._BATCH_EXCLUDE
        assert "bench/logs/" not in sr.SOURCE_EXCLUDE
        assert not set(sr.SOURCE_EXCLUDE) - set(m._BATCH_EXCLUDE)

    def test_the_shared_parser_honours_the_repo_it_is_given(self, tree):
        """A default of `REPO` in the signature would bind at DEFINITION time
        and ignore the repo the panel passes."""
        m, r = tree
        spec = importlib.util.spec_from_file_location(
            "_c1_suite_record2", REPO_ROOT / "scripts" / "suite_record.py")
        sr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sr)
        (r / "scripts" / "unnamed.py").write_text("unnamed = 7\n", encoding="utf-8")
        here = set(sr._porcelain_records(r))
        assert "scripts/unnamed.py" in here, (
            f"the parser did not look in the repo it was handed: {sorted(here)}")

    def test_main_ACTUALLY_CALLS_the_freeze_in_the_right_order(self):
        """★ THE HOLE THE MUTATION HARNESS FOUND, AND NO TEST ABOVE SEES IT.

        Deleting `PROMPT = freeze_batch_row(BRIEF, PROMPT)` from `main()` left
        every test in this class GREEN on 2026-12-08, because all of them call
        the function DIRECTLY. The function was proven correct and its WIRING
        was proven by nothing -- `a guarded mechanism can reach no caller`,
        caught by reverting the line rather than by reading it.

        ★ ASSERTED WITH `ast`, NOT A SUBSTRING. `a substring is not a call`: a
        comment or a docstring naming `freeze_batch_row` would satisfy a text
        match, and `None and freeze_batch_row(...)` would too. This finds the
        two assignment statements in `main()`'s own body and compares their
        positions.

        ★ THE ORDER IS LOAD-BEARING, so it is asserted and not assumed. The
        freeze APPENDS its row to the table the stamper creates. Run first, it
        would create a table that the stamper then declines to touch, because
        the stamper returns early once the heading is present -- so the
        per-artefact rows would be lost and C1 would cover the batch row alone.
        """
        import ast
        src = (REPO_ROOT / "bench" / "confer_maths_panel_2026-09-05.py").read_text(
            encoding="utf-8")
        tree = ast.parse(src)
        main = next((n for n in tree.body
                     if isinstance(n, ast.FunctionDef) and n.name == "main"), None)
        assert main is not None, "main() not found; this test now guards nothing"

        def call_line(fn_name):
            hits = [n.lineno for n in ast.walk(main)
                    if isinstance(n, ast.Assign)
                    and isinstance(n.value, ast.Call)
                    and getattr(n.value.func, "id", None) == fn_name
                    and any(getattr(t, "id", None) == "PROMPT" for t in n.targets)]
            return hits

        stamp = call_line("stamp_brief_at_dispatch")
        freeze = call_line("freeze_batch_row")
        assert len(stamp) == 1, (
            f"expected exactly 1 `PROMPT = stamp_brief_at_dispatch(...)` in "
            f"main(), found {len(stamp)} at {stamp}")
        assert len(freeze) == 1, (
            f"main() does not assign PROMPT from freeze_batch_row exactly once "
            f"(found {len(freeze)} at {freeze}). The batch row would then be "
            f"written by nothing, which is the state C1 was in from 2026-12-05 "
            f"to 2026-12-08: a value READ by stale_stamps and WRITTEN by no "
            f"code in the tree.")
        assert stamp[0] < freeze[0], (
            f"the freeze at line {freeze[0]} runs BEFORE the stamp at line "
            f"{stamp[0]}. The stamper returns early once the heading exists, so "
            f"this order loses every per-artefact row.")

    def test_the_stale_check_runs_after_both_writers(self):
        """C1 cannot refuse on a row that has not been written yet."""
        import ast
        src = (REPO_ROOT / "bench" / "confer_maths_panel_2026-09-05.py").read_text(
            encoding="utf-8")
        tree = ast.parse(src)
        main = next(n for n in tree.body
                    if isinstance(n, ast.FunctionDef) and n.name == "main")
        freeze = [n.lineno for n in ast.walk(main)
                  if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
                  and getattr(n.value.func, "id", None) == "freeze_batch_row"]
        stale = [n.lineno for n in ast.walk(main)
                 if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
                 and getattr(n.value.func, "id", None) == "stale_stamps"]
        assert freeze and stale, f"freeze={freeze} stale={stale}"
        assert max(freeze) < min(stale), (
            f"stale_stamps at {min(stale)} runs before freeze_batch_row at "
            f"{max(freeze)}, so the first dispatch of any brief would be "
            f"judged against a row it had not written yet")
