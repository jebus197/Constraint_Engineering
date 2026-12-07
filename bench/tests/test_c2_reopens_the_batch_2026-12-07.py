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
where C1 may not. Labelling a defect run-invalidating can only ever WIDEN the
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

    def test_the_dispatcher_calls_reopen_required(self, cm):
        """A mechanism nothing reaches is not additive. Asserted on the parse
        tree of the module, so a mention in a comment cannot satisfy it."""
        import ast
        src = (REPO_ROOT / "bench"
               / "confer_maths_panel_2026-09-05.py").read_text(
                   encoding="utf-8", errors="replace")
        tree = ast.parse(src)
        called = {
            (getattr(n.func, "id", None) or getattr(n.func, "attr", None))
            for n in ast.walk(tree) if isinstance(n, ast.Call)
        }
        assert "reopen_required" in called
        assert "panel_reopen_ok" in called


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
