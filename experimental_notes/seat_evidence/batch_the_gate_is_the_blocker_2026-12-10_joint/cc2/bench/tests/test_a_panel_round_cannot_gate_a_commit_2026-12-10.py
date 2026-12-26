# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_the_gate_is_the_blocker_2026-12-10_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9a93ec829aad00d68c9b53afbf2882808e8977bd45b2b116f3ff21be03309157
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A panel round must have NO impact on a commit. His ruling, 2026-12-10,
verbatim: "The panel should have no impact on a commit. It is purely advisory!
You need to fix this!"

THE MECHANISM. `test_panel_rounds_have_a_full_record_2026-09-11.py` and
`test_panel_records_are_preserved_2026-09-11.py` walk `bench/logs/`, which
.gitignore excludes. Dispatching a round writes a new directory there, so the 2
guards went red with NO change to the committed tree: their verdict was a
function of git-ignored state. Measured before the fix: 20 of 50 gate failure
lines, 7 of 27 refused passes.

THE FIX IS SCOPE, NOT FREQUENCY. Both files moved from `GUARDS` to
`bench/board_budget.py:QUARANTINE`. A file the commit gate does not run cannot
be reddened by a round, however the round is timed. Nothing is deleted: the full
collection is a glob over bench/tests, so both still run there, which
`test_the_guard_still_observes_a_planted_unmirrored_round` executes.

WHAT THIS DOES NOT COVER, stated rather than implied: other board files mention
`bench/logs` (54 of 373 by a lexical scan, 2026-12-10). Whether any of them
reads LIVE round directories is not established here.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from bench import board_budget as bb  # noqa: E402

PANEL_GUARDS = (
    "bench/tests/test_panel_records_are_preserved_2026-09-11.py",
    "bench/tests/test_panel_rounds_have_a_full_record_2026-09-11.py",
)


def test_no_panel_record_guard_is_on_the_commit_board():
    board = set(bb.board_files())
    assert len(board) > 100, f"board parsed as {len(board)} files: vacuous"
    on = [g for g in PANEL_GUARDS if g in board]
    assert not on, f"FALSIFIED: a panel round can still gate a commit via {on}"


def test_both_are_quarantined_not_deleted():
    for g in PANEL_GUARDS:
        assert g in bb.QUARANTINE, f"{g} left the board without the lane"
        assert (REPO / g).is_file(), f"{g} is GONE: that is deletion"
    ok, msg = bb.lane_check()
    assert ok, msg


def test_the_smoke_tier_does_not_name_them():
    smoke = set(bb.smoke_files())
    assert smoke, "smoke tier parsed empty: vacuous"
    assert not smoke & set(PANEL_GUARDS)


def test_the_guard_still_observes_a_planted_unmirrored_round(tmp_path):
    """CONSTRUCTED GROUND TRUTH: the observer survives the move. A dispatched,
    unmirrored, post-ruling round planted in a scratch archive must still be
    reported missing by the guard's own population function."""
    path = REPO / "bench/tests/test_panel_rounds_have_a_full_record_2026-09-11.py"
    spec = importlib.util.spec_from_file_location("_prr", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    logs = tmp_path / "logs"
    rnd = logs / "planted_round_2099-01-01"
    rnd.mkdir(parents=True)
    (rnd / "BRIEF.md").write_text("brief\n")
    (rnd / "cc2.json").write_text('{"reply": "x"}\n')
    m.LOGS = logs
    rounds = m._post_ruling_rounds()
    assert rounds == ["planted_round_2099-01-01"], (
        f"the guard no longer sees a planted round: {rounds}")
    assert "planted_round_2099-01-01" not in m._all_record_text()
