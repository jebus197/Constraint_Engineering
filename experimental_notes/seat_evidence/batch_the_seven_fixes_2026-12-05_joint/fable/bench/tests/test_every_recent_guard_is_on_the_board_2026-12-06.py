# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_seven_fixes_2026-12-05_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d49de198f56612686142188856b7318548dc6a85d51c06216acfdaf436d88a8c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Every guard file dated 2026-11-30 or later is declared on the commit board.

Ticket wr:3222eed3b858: 7 of 8 guards built in the session of 2026-12-05 were
not declared in hooks/pre-commit, so they gated nothing.

HYPOTHESIS: no bench/tests/test_*_<date>.py with date >= 2026-11-30 is absent
from the hook's GUARDS string, other than those named in NOT_ON_THE_BOARD with
a reason.
FALSIFIED BY: such a file missing from the list `board_files()` derives, or an
exemption naming a file that does not exist or is declared after all.

The population is the directory's and the board's own, never typed here. The
lower bound is the first date at which this was measured, so the rule binds
every guard written from then on without asserting anything about the files
before it, which the hook's own comments scope separately.
"""
import importlib.util
import pathlib
import re

REPO = pathlib.Path(__file__).resolve().parents[2]
SINCE = "2026-11-30"
DATED = re.compile(r"^test_.*_(\d{4}-\d{2}-\d{2})\.py$")
#: file -> why it is deliberately not on the board. Each must exist.
NOT_ON_THE_BOARD = {
    "test_this_batchs_producers_execute_2026-11-30.py":
        "runs a producer that reads a session scratchpad log outside the "
        "repository; red wherever that log is absent (measured 2026-12-06)",
}


def _board():
    spec = importlib.util.spec_from_file_location(
        "_cb_recent", REPO / "scripts" / "chunked_board_2026-11-30.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    exists, _absent = m.board_files()
    return {pathlib.PurePosixPath(f).name for f in exists}


def _guards_string():
    """The double-quoted GUARDS value only, so a name in a comment does not count."""
    src = (REPO / "hooks" / "pre-commit").read_text(encoding="utf-8")
    m = re.search(r'^GUARDS="(.*?)"$', src, re.S | re.M)
    assert m, "hooks/pre-commit carries no GUARDS string"
    return {pathlib.PurePosixPath(x.strip()).name for x in m.group(1).splitlines()
            if x.strip()}


def _recent():
    out = []
    for p in sorted((REPO / "bench" / "tests").glob("test_*.py")):
        m = DATED.match(p.name)
        if m and m.group(1) >= SINCE:
            out.append(p.name)
    return out


def test_every_recent_guard_is_declared():
    recent = _recent()
    assert len(recent) >= 14, recent          # the population is not empty
    declared = _guards_string()
    missing = [f for f in recent if f not in declared and f not in NOT_ON_THE_BOARD]
    assert not missing, (f"{len(missing)} of {len(recent)} guard file(s) dated "
                         f">= {SINCE} gate nothing: {missing}")


def test_the_chunked_board_derives_the_same_answer():
    """2nd route: the module the chunked board itself uses."""
    board = _board()
    missing = [f for f in _recent() if f not in board and f not in NOT_ON_THE_BOARD]
    assert not missing, missing


def test_an_exemption_is_real_and_still_needed():
    declared = _guards_string()
    for f, why in NOT_ON_THE_BOARD.items():
        assert (REPO / "bench" / "tests" / f).is_file(), f
        assert f not in declared, f + " is declared, so its exemption is stale"
        assert len(why) > 20
