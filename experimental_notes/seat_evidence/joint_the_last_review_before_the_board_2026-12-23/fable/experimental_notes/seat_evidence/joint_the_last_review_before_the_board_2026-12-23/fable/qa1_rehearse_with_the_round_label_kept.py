# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 55d93ca9acbe94b5c4db187c23fe03041690227cc2d7645c2d7951b688211ced
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The author's rehearsal tool, UNCHANGED but for where its own round label starts.

`rehearse_pause.py` keeps the round it believes is being played in `CURRENT["round"]`, starts
it at 0 in every process and moves it only when a round is dispatched. Its canned answers and
the names of the prompts it saves are both derived from that label. A leg that plays NO round
(a run paused or cut at its last round, then carried on) therefore answers the closing stage
as if it were round 0, where the uninterrupted run answered it as round 3: a difference made
by the tool and not by the runner. This wrapper starts the label at REHEARSE_FIRST_ROUND and
changes nothing else, so the 2 runs can be compared on what the RUNNER did.

    REHEARSE_FIRST_ROUND=3 python3 -B qa1_rehearse_with_the_round_label_kept.py FOLDER 4 resume
"""
import os
import pathlib
import sys

TOOL = pathlib.Path(__file__).resolve().parents[4] / (
    "experimental_notes/evidence/rehearsal_2026-12-23/rehearse_pause.py")
src = TOOL.read_text()
OLD = 'CURRENT = {"round": 0}'
assert src.count(OLD) == 1, "the tool no longer has the line this wrapper replaces"
src = src.replace(OLD, 'CURRENT = {"round": %d}' % int(os.environ.get("REHEARSE_FIRST_ROUND", "0")))
exec(compile(src, str(TOOL), "exec"), {"__name__": "__main__", "__file__": str(TOOL)})
