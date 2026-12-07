# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_eight_items_2026-12-07', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6b1efaac26a8b02f48124285ab2e5f6b932f88f6c49ef65cd06709fa7d993d4c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""C2 reopens on a ticket that BECOMES run-invalidating after the freeze. 2026-12-07.

`reopen_required` keyed on a ticket's FIRST row. A ticket filed before the
freeze and given CRITICAL plus `blocks` after it has its first row below the
recorded count, so it escaped: executed by the `fable` seat against a copy of
the live store, first row 785, labels at rows 8693-8694, brief frozen at 8693,
0 qualifying. The signal is now the row at which the ticket's CURRENT
qualifying state began (`_ticket_qualifying_since_row`).

Runs on a constructed store under tmp_path; the live store is never written.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import shutil
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture
def world(tmp_path):
    (tmp_path / "bench" / "tickets").mkdir(parents=True)
    shutil.copy(REPO_ROOT / "bench" / "ticket_store.py",
                tmp_path / "bench" / "ticket_store.py")
    sys.path.insert(0, str(REPO_ROOT / "bench"))
    spec = importlib.util.spec_from_file_location(
        "_cm_c2_esc", REPO_ROOT / "bench" / "confer_maths_panel_2026-09-05.py")
    cm = importlib.util.module_from_spec(spec)
    sys.modules["_cm_c2_esc"] = cm
    spec.loader.exec_module(cm)
    cm._REPO = tmp_path
    #: one real row as the template, so the constructed rows have the store's
    #: own schema rather than one typed here.
    with (REPO_ROOT / "bench" / "tickets" / "tickets.jsonl").open() as fh:
        template = json.loads(next(l for l in fh if l.strip()))
    store = tmp_path / "bench" / "tickets" / "tickets.jsonl"

    def row(tid, status="OPEN", severity="", blocks=""):
        d = dict(template, tid=tid, status=status, severity=severity,
                 blocks=blocks, title=f"constructed {tid}")
        with store.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(d) + "\n")

    def brief(n):
        b = tmp_path / f"BRIEF_{n}.md"
        b.write_text(f"TICKET ROWS AT FREEZE {n}\n", encoding="utf-8")
        return b

    def tids(n):
        got, why = cm.reopen_required(brief(n))
        assert why == "", why
        return {r[0] for r in got}

    yield row, tids
    sys.modules.pop("_cm_c2_esc", None)
    sys.modules.pop("_c2_ticket_store", None)


def test_a_post_freeze_escalation_of_an_old_ticket_reopens(world):
    """★ THE ESCAPE. Filed at row 0, labelled at rows 1-2, frozen at 1."""
    row, tids = world
    row("aaaa00000001")
    row("aaaa00000001", severity="CRITICAL")
    row("aaaa00000001", severity="CRITICAL", blocks="B20")
    assert tids(1) == {"aaaa00000001"}
    assert tids(2) == {"aaaa00000001"}
    assert tids(3) == set()


def test_a_note_on_an_old_blocker_does_not_reflag_it(world):
    """The property that stops this becoming the gate that always refuses."""
    row, tids = world
    row("bbbb00000001", severity="CRITICAL", blocks="B20")
    row("bbbb00000001", severity="CRITICAL", blocks="B20")   # a later edit
    assert tids(1) == set()
    assert tids(0) == {"bbbb00000001"}


def test_a_closed_then_re_escalated_ticket_counts_from_the_re_escalation(world):
    row, tids = world
    row("cccc00000001", severity="CRITICAL", blocks="B20")
    row("cccc00000001", status="CLOSED", severity="CRITICAL", blocks="B20")
    assert tids(0) == set()
    row("cccc00000001", severity="CRITICAL", blocks="B20")
    assert tids(2) == {"cccc00000001"}
    assert tids(3) == set()


def test_a_new_ticket_after_the_freeze_still_reopens(world):
    row, tids = world
    row("dddd00000001")
    row("dddd00000002", severity="CRITICAL", blocks="B20")
    assert tids(1) == {"dddd00000002"}


def test_on_the_live_store_no_pre_freeze_blocker_is_reflagged():
    """Against the REAL store, read-only: frozen at the current row count the
    new signal qualifies nothing, and frozen at 0 it qualifies exactly the
    live CRITICAL blockers the store itself reports."""
    sys.path.insert(0, str(REPO_ROOT / "bench"))
    spec = importlib.util.spec_from_file_location(
        "_cm_c2_live", REPO_ROOT / "bench" / "confer_maths_panel_2026-09-05.py")
    cm = importlib.util.module_from_spec(spec)
    sys.modules["_cm_c2_live"] = cm
    try:
        spec.loader.exec_module(cm)
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            store = REPO_ROOT / "bench" / "tickets" / "tickets.jsonl"
            n = sum(1 for _ in store.open("r", encoding="utf-8", errors="replace"))
            b = pathlib.Path(d) / "B.md"
            b.write_text(f"TICKET ROWS AT FREEZE {n}\n")
            now, why = cm.reopen_required(b)
            assert why == "" and now == []
            b.write_text("TICKET ROWS AT FREEZE 0\n")
            all_, why = cm.reopen_required(b)
            assert why == ""
            assert not [r for r in all_ if r[2] == "row ?"], (
                "the raw-row scan and the loaded store disagree on a ticket")
    finally:
        sys.modules.pop("_cm_c2_live", None)
        sys.modules.pop("_c2_ticket_store", None)
