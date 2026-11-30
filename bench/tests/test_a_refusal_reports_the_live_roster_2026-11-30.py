"""A panel refusal must report THIS round's roster, not a typed constant.

★ THE DEFECT, 2026-11-30. `_validate_brief_or_refuse` in
`bench/confer_maths_panel_2026-09-05.py` printed the literal string
"3 of the 5 seats are paid" on EVERY brief refusal, whatever roster the round
had resolved. A free 2-seat round, refused for 4 stale figures in its brief, was
told that 3 of its seats were paid. The reader then went looking for a
seat-constraint mechanism that was already working correctly, because
`select_models("")` returns the free seats and `PANEL_ONLY` was unset.

★ WHY IT IS WORTH A GUARD. The cost was paid in attention rather than in money,
which is exactly why nothing would have caught it: no spend happened, no gate
misfired, and the refusal was otherwise correct. A typed number inside a live
message is a stored verdict outvoting a live predicate, and the only thing that
distinguishes it from a real measurement is whether anything reads the state it
claims to describe.

★ WHAT THIS ASSERTS, and the boundary. It exercises the refusal path with a
deliberately unfit brief and checks the emitted message against the roster the
module actually resolved. It does NOT dispatch, does not touch the network, and
does not write to any round directory.
"""
from __future__ import annotations

import importlib.util
import io
import pathlib
import sys
from contextlib import redirect_stderr

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
PANEL = REPO / "bench" / "confer_maths_panel_2026-09-05.py"


@pytest.fixture(scope="module")
def panel():
    assert PANEL.is_file(), f"{PANEL} is cited here and does not exist"
    spec = importlib.util.spec_from_file_location("panel_under_test", PANEL)
    mod = importlib.util.module_from_spec(spec)
    argv = sys.argv
    sys.argv = ["confer_maths_panel"]
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.argv = argv
    return mod


def _refuse_and_capture(panel, monkeypatch, roster) -> str:
    """Drive the refusal with a given roster and return what it printed."""
    monkeypatch.setattr(panel, "MODELS", roster)
    monkeypatch.setattr(panel, "PROMPT", "a brief that meets none of the checks")
    monkeypatch.setattr(panel, "BRIEF", pathlib.Path("/tmp/not_a_real_brief.md"))
    monkeypatch.delenv("PANEL_BRIEF_UNCHECKED", raising=False)
    buf = io.StringIO()
    with redirect_stderr(buf), pytest.raises(SystemExit):
        panel._validate_brief_or_refuse()
    return buf.getvalue()


class TestTheRefusalCountsTheRoundsOwnSeats:
    def test_an_all_free_roster_is_not_called_paid(self, panel, monkeypatch):
        free = [m for m in panel._ALL if m[0] in panel.FREE_SEATS]
        assert free, "the module resolved no free seats, so this asserts nothing"
        out = _refuse_and_capture(panel, monkeypatch, free)
        assert "3 of the 5 seats are paid" not in out, (
            "the refusal printed the old typed constant")
        assert f"0 of this round's {len(free)} seat(s)" in out, (
            f"a {len(free)}-seat free roster was not described as 0 paid.\n{out}")
        assert "nothing is spent on the re-dispatch" in out, (
            "a free round's refusal must say plainly that a retry costs "
            "nothing, since that is the reader's next decision")

    def test_a_paid_roster_is_counted_and_NAMED(self, panel, monkeypatch):
        """The count must come from the roster, so a paid seat must show."""
        paid = [m for m in panel._ALL if m[0] not in panel.FREE_SEATS]
        if not paid:
            pytest.skip("this panel defines no paid seats to count")
        free = [m for m in panel._ALL if m[0] in panel.FREE_SEATS]
        roster = free[:1] + paid[:1]
        out = _refuse_and_capture(panel, monkeypatch, roster)
        assert f"1 of this round's {len(roster)} seat(s) is paid" in out, (
            f"a mixed roster was not counted correctly.\n{out}")
        assert paid[0][0] in out, (
            f"the paid seat {paid[0][0]!r} was counted but not named, so a "
            f"reader cannot tell WHICH seat would cost money.\n{out}")
        assert "nothing is spent" not in out, (
            "a roster carrying a paid seat was described as spending nothing")

    def test_the_count_tracks_the_roster_rather_than_the_panel_size(
            self, panel, monkeypatch):
        """ANTI-VACUITY: 2 different rosters must produce 2 different messages.

        A typed constant passes any single-roster test, which is how the
        original defect survived. The discriminating check is that the output
        CHANGES with the input.
        """
        free = [m for m in panel._ALL if m[0] in panel.FREE_SEATS]
        if len(free) < 2:
            pytest.skip("need 2 free seats to vary the roster size")
        one = _refuse_and_capture(panel, monkeypatch, free[:1])
        two = _refuse_and_capture(panel, monkeypatch, free)
        assert one != two, (
            "the refusal message is identical for a 1-seat and a "
            f"{len(free)}-seat roster, so it is not reading the roster at all")
        assert "1 seat(s)" in one and f"{len(free)} seat(s)" in two


class TestTheTypedConstantIsGoneFromTheSource:
    def test_no_typed_seat_count_remains(self):
        src = PANEL.read_text(encoding="utf-8")
        #: The literal is quoted in THIS file's docstring and in the subject's
        #: explanatory comment, which is why the check targets the f-string
        #: form that would actually print.
        assert 'f"3 of the 5 seats are paid' not in src, (
            "the typed seat count is back in a printed string")
        assert "_paid_here = [n for n, _m, _r in _roster" in src, (
            "the refusal no longer derives its paid list from the roster")
