"""Task B17: the post-compaction notice delivers the work, not a reading list.

HIS QUESTION, 2026-10-16: *"If you can detect compaction mechanically, why
can't you also make rs run mechanically too after compaction?"*

TWO THIRDS WERE ALREADY MECHANICAL. The compaction hook already RUNS
`cdsfl_recover.py --record-restore`, and the task-boundary hook already returns
2 to refuse the stop so the recovery lands. The third that was not: a hook can
run a script, inject text and refuse to end a turn, but it CANNOT make the
assistant open the documents a notice names. On the compaction of 2026-10-16
the notice supplied 10 paths, the restore ran, and the session still spent
hours recovering -- a notice delivers information only if something reads it.

SO THE OPEN WORK IS INJECTED INLINE. The size was measured before the shape was
chosen: the full list is 654,237 characters, the open entries capped at 90 cost
2,009, capped at 120 cost 2,639, with their `ruled` state capped at 110 cost
2,828, and the identifiers alone cost 97. The 2,828 shape is used because the
`ruled` field is the one that separates work he has already decided from work
he has not -- the distinction whose absence left the zero-plant control
appearing as an open decision for 70 days.

THE LOGIC IS IN THE REPOSITORY and the hook is a shim, because a hook under
`~/.claude/` is unversioned and exists on one machine. A fix that lives only in
an unversioned file is one disk failure from never having existed.

THE 97 ABOVE IS A 2026-10-17 MEASUREMENT AND IS NOW 453 -- named rather
than overwritten, because a reader who remembers it needs to see that it
moved. The identifier list carries 1 entry per OPEN item, so it grows
with the backlog without bound: 76 live entries on 2026-11-27 put the
0-kept floor at 906 characters, a drift of 4.670103x on the identifiers
alone. Every probe in this file is therefore DERIVED from the live set.
Producer: `_smallest_feasible_budget` below.
"""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys

import pytest

import _planted_decisions as planted

either_list = planted.either_list      # a fixture: the real task list, then a made-up one

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "compaction_resume_brief_2026-10-17.py"
HOOK = pathlib.Path.home() / ".claude" / "hooks" / "compaction_watch.py"


def _mod():
    spec = importlib.util.spec_from_file_location("_brief", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = _mod()


def test_the_script_exists_in_the_repository_not_only_in_the_hook():
    assert SCRIPT.is_file(), (
        "the brief lives only in an unversioned hook, which is one disk "
        "failure from never having existed")


def test_the_brief_names_every_open_entry(open_work):
    """THE POINT OF THE WHOLE ENTRY. A brief that omits an open item silently
    is worse than a path list, because it reads as complete."""
    text = M.brief()
    missing = [e.ident for e in _live_entries() if e.ident not in text]
    assert not missing, (
        f"{len(missing)} open entries are absent from the brief: {missing}")


def test_it_distinguishes_ruled_from_unruled(open_work):
    """`ruled` is the field whose absence left a decision he had already taken
    appearing in his queue for 70 days.

    ★ EACH ENTRY'S OWN LINE SINCE 2026-12-24. It wanted 1 of the 2 words anywhere in the
    text, so a brief that called every entry unruled passed.
    """
    lines = M.brief(budget=10 ** 9).splitlines()
    for e in _live_entries():
        line = next(l for l in lines if l.split()[:1] == [e.ident])
        assert (f"ruled {e.ruled}" if e.ruled else "NOT RULED") in line, line


@pytest.fixture
def open_work(either_list):
    """Either list, as long as it holds open work: a finished one has nothing to carry."""
    either_list.must_show(_live_entries(), "open entry")


def test_it_carries_a_resume_pointer_when_the_tracker_has_one():
    if not M.TRACKER.is_file():
        pytest.skip("the operational tracker is not in this checkout")
    assert M.resume_pointer(), (
        "the tracker is present but no resume pointer was found in it; the "
        "brief then names no starting point")
    assert "RESUME POINTER" in M.brief()


def test_it_stays_inside_its_budget():
    text = M.brief(budget=4000)
    assert len(text) <= 4000, f"the brief is {len(text)} characters"


def _live_entries():
    """The live set, read through the same producer the brief itself reads."""
    sys.path.insert(0, str(REPO / "scripts"))
    import task_list_markers as markers
    return [e for e in markers.parse_entries() if e.state in M.LIVE_STATES]


def _identifier_floor() -> int:
    """The smallest output `brief` will EVER emit: the head plus the 0-kept
    tail, which names every open identifier and keeps none of their detail.

    DERIVED by asking the producer for a budget it cannot possibly satisfy, so
    the figure comes from the subject rather than from a literal here.
    """
    return len(M.brief(budget=1))


def _smallest_feasible_budget() -> int:
    """The smallest budget `brief` can honour, SEARCHED rather than computed.

    WHY NOT `floor + 1`. The omission notice embeds the budget VALUE in its own
    text -- "to stay inside the 900-character budget" -- so the floor is mildly
    self-referential in the budget's own digits. Measured 2026-11-27, the
    0-kept form is 904 characters at `budget=1` and 906 at `budget=900`, the
    difference being exactly `len("900") - len("1")`. A search over a short
    window is immune to that; arithmetic on the floor is not.
    """
    floor = _identifier_floor()
    for b in range(floor, floor + 64):
        if len(M.brief(budget=b)) <= b:
            return b
    raise AssertionError(
        f"no budget within 64 of the floor {floor} can be honoured, so the "
        f"notice's length may have stopped being monotone in the budget")


def test_overflow_is_announced_and_the_identifiers_always_survive(open_work):
    """RE-POINTED 2026-11-27. THIS GUARD WAS OUTGROWN, NOT BROKEN -- the same
    diagnosis, and the same month, as its sibling
    `test_a_tighter_cap_shortens_rather_than_dropping_entries` below.

    It probed at a PINNED `budget=900` while also requiring that every open
    identifier survive. Those 2 requirements hold together only while the
    identifier list fits in 900 characters, and it no longer does: the list
    carries 1 identifier per OPEN entry, so it GROWS WITH THE BACKLOG IT
    DESCRIBES. Measured 2026-11-27 at 76 live entries, the identifiers alone
    cost 453 characters against the 97 this file's docstring records, a drift
    of 4.670103x, and the 0-kept floor stands at 906 -- 6 over the pinned
    probe, which is why the board of 2026-11-27T03:21 refused.

    THE PRODUCER IS RIGHT AND WAS NEVER WRONG, which is the part worth reading
    twice. Its closing comment states the decision explicitly: if even the
    0-kept form overflows, emitting it anyway is correct, because a brief that
    cannot name an open item is worse than one that is long. No production
    caller is affected -- the hook passes no budget at all and so runs at
    DEFAULT_BUDGET, 4000, which clears the floor 4.415x.
    """
    probe = _smallest_feasible_budget() + 100
    full = len(M.brief(budget=10 ** 9))
    #: PRECONDITION. A probe at or above the untruncated length drops nothing
    #: and would satisfy every assertion below without ever exercising the
    #: fallback -- `the_passing_input_cannot_test_a_defence`.
    assert probe < full, (
        f"the probe {probe} is not below the untruncated length {full}, so no "
        f"truncation occurs and this test would prove nothing")

    text = M.brief(budget=probe)
    assert len(text) <= probe, f"the budget was exceeded: {len(text)}"
    assert "OMITTED" in text, (
        "the brief was truncated without saying so, which makes a partial "
        "list read as a complete one")
    live = _live_entries()
    named = [e.ident for e in live if e.ident in text]
    assert len(named) == len(live), (
        f"only {len(named)} of {len(live)} open identifiers survived "
        f"truncation; an omitted item must still be nameable")


def test_below_the_floor_it_overflows_rather_than_losing_an_identifier(open_work):
    """NEW 2026-11-27, defending a regime nothing reached before.

    Below the identifier floor the producer cannot satisfy both its budget and
    its promise that every open item stays nameable, and it chooses the
    promise. That choice lived in a comment and was asserted by NOTHING, so a
    future repair that silenced the overflow by dropping identifiers would have
    been green -- and would have made open work invisible, which is the one
    outcome the whole brief exists to prevent. This makes the choice
    executable.
    """
    text = M.brief(budget=1)
    live = _live_entries()
    assert len(text) > 1, (
        "the brief reports honouring a 1-character budget, which it cannot do "
        "while naming any entry at all")
    full = len(M.brief(budget=10 ** 9))
    assert len(text) < full, (
        "below the floor the brief must degrade to the MINIMUM form, not fall "
        f"back to the untruncated list: got {len(text)} against {full}")
    #: The count is read from the notice, not compared against another call of
    #: the same producer, so this cannot pass by agreeing with itself.
    assert f"{len(live)} further open entries OMITTED" in text, (
        f"the 0-kept form must drop every entry's detail and say how many; the "
        f"notice does not report the full live count of {len(live)}")
    missing = [e.ident for e in live if e.ident not in text]
    assert not missing, (
        f"{len(missing)} of {len(live)} open identifiers were dropped to fit a "
        f"budget the producer had already decided to exceed: {missing[:8]}")


def test_a_tighter_cap_shortens_rather_than_dropping_entries(open_work):
    """★ RE-POINTED 2026-11-13. THIS GUARD WAS OUTGROWN, NOT BROKEN.

    It asserted `len(tight) < len(loose)` -- that a tighter PER-ENTRY cap
    yields a shorter TOTAL. That held while the live set was small enough that
    neither render reached the budget. It is false now and the producer is
    right: `brief` fills a FIXED total budget of DEFAULT_BUDGET characters, so
    a tighter per-entry cap makes each line shorter and lets MORE entries fit.
    Measured 2026-11-13 over 47 live entries -- cap 40 gives 3989 characters
    with 3 entries omitted inline; cap 160 gives 3906 with 29 omitted. The
    tighter cap is strictly BETTER for the reader and marginally longer.

    SO THE LENGTH COMPARISON MEASURED THE WRONG THING. What the test is named
    for -- that a tighter cap shortens rather than DROPPING entries -- is kept
    and strengthened: no identifier may vanish at any cap, the tighter cap must
    omit FEWER entries inline, and both renders must stay inside the budget.
    """
    sys.path.insert(0, str(REPO / "scripts"))
    import re as _re
    import task_list_markers as markers
    live = [e for e in markers.parse_entries() if e.state in M.LIVE_STATES]
    tight, loose = M.brief(cap=40), M.brief(cap=160)

    # 1. NOTHING DISAPPEARS. An entry pushed out of the inline listing must
    #    still be named in the overflow line, at either cap.
    for e in live:
        assert e.ident in tight, f"{e.ident} vanished entirely at the tight cap"
        assert e.ident in loose, f"{e.ident} vanished entirely at the loose cap"

    # 2. THE TIGHTER CAP SERVES HIM BETTER, which is the property the name
    #    actually promises: fewer entries pushed into the overflow line.
    def _omitted(text: str) -> int:
        m = _re.search(r"identifiers are: ([^\n]+)", text)
        return len(m.group(1).split(",")) if m else 0

    assert _omitted(tight) <= _omitted(loose), (
        f"the tighter cap pushed MORE entries into the overflow line "
        f"({_omitted(tight)}) than the looser one ({_omitted(loose)}), so "
        f"shortening each line is costing him entries rather than saving them")

    # 3. AND NEITHER MAY BREACH THE BUDGET, which is what the length
    #    comparison was reaching for and failed to express.
    for name, text in (("tight", tight), ("loose", loose)):
        assert len(text) <= M.DEFAULT_BUDGET, (
            f"the {name} render is {len(text)} characters against a "
            f"{M.DEFAULT_BUDGET} budget")


def test_the_script_runs_clean_and_refuses_an_unknown_flag():
    ok = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True,
                        text=True, cwd=str(REPO))
    assert ok.returncode == 0, ok.stderr
    assert ok.stdout.strip()
    bad = subprocess.run([sys.executable, str(SCRIPT), "--bogus"],
                         capture_output=True, text=True, cwd=str(REPO))
    assert bad.returncode != 0


@pytest.mark.skipif(not HOOK.is_file(), reason="the hook is not on this machine")
def test_the_hook_calls_the_repository_script():
    """AN ADDITION NOTHING CALLS IS NOT ADDITIVE. The hook is the only caller
    on the path that matters, so its reference is the wiring."""
    src = HOOK.read_text(encoding="utf-8", errors="replace")
    assert SCRIPT.name in src, (
        "the compaction hook does not call the brief, so the brief never "
        "reaches a post-compaction turn and the entry is unfixed")


@pytest.mark.skipif(not HOOK.is_file(), reason="the hook is not on this machine")
def test_the_hook_still_parses_and_degrades_rather_than_failing():
    """A hook that raises is far worse than a missed notice: it can block every
    prompt. The brief is therefore wrapped and falls back to the path list."""
    import ast
    src = HOOK.read_text(encoding="utf-8", errors="replace")
    ast.parse(src)
    i = src.index(SCRIPT.name)
    window = src[max(0, i - 1400):i + 1400]
    assert "except Exception" in window, (
        "the call to the brief is not guarded, so a failure there could fell "
        "the hook that carries the notice")
