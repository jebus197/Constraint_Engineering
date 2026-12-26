# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5f20464e8252a34ca7d40aed50bad5f13d1269052b7ba7712eee00749b6461c1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION D, pick 4. Seat `fable`, 2026-12-24. Starts no pytest.

bench/tests/test_the_depth_limit_terminates_the_work_2026-11-26.py
    ::test_the_typed_depth_limit_matches_what_the_producer_derives
OLD: ran scripts/what_depth_limit_does_his_own_band_imply_2026-11-26.py on the LIVE list, read
     its line "LARGEST D inside the band's strict end" and asserted it equals
     `task_list_markers.DEPTH_LIMIT`. Its message ended "Do not silence this by editing the test."
NEW: the same sum on the fixed counts of 2026-11-26 (416, 333, 2). The 2 functions that run
     `main()` replace `live_counts` and `on_path_now` first.

2 states:  the producer as it is, on today's list;  and the producer with `on_path_now` BROKEN
so that it reads 0 whatever the path holds. Every new function that takes the producer is CALLED.
`on_path_now` starts scripts/goal_scoped_stop_and_board_tiers_2026-11-25.py, which reads files
and starts nothing.
"""
from __future__ import annotations

import contextlib
import io
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qd_harness as H                                                    # noqa: E402

PRODUCER = H.REPO / "scripts" / "what_depth_limit_does_his_own_band_imply_2026-11-26.py"
BREAK = lambda s: s.replace('            return int(s.split(":", 1)[1].strip().split()[0])\n',
                            "            return 0\n")
CASES = [(416, 333, 2, "today's list gives the same"), (452, 366, 1, "today's list gives 5"),
         (452, 366, 0, "NOTHING IS ON THE PATH TODAY"),
         (452, 366, 13, "THE BAND ADMITS NO DEPTH LIMIT AT ALL"),
         (452, 446, 1, "THE HYPOTHESIS IS REFUTED")]                     # the test's own 5


class Capsys:
    """What `capsys` gives a test: everything printed since the last time it was read."""

    def __init__(self):
        self._buf = io.StringIO()
        self._ctx = contextlib.redirect_stdout(self._buf)
        self._ctx.__enter__()

    def readouterr(self):
        self._ctx.__exit__(None, None, None)
        return type("Out", (), {"out": self._buf.getvalue(), "err": ""})()


def call(fn, *args) -> str:
    try:
        fn(*args)
    except AssertionError as e:
        return "FAILS (" + " ".join(str(e).split())[:80] + ")"
    except pytest.skip.Exception as e:
        return f"SKIPPED ({e})"
    return "PASSES"


def main() -> int:
    test = H.test_module("test_the_depth_limit_terminates_the_work_2026-11-26.py")
    tlm = test.tlm._get_wrapped_function()()
    missed = 0
    for label, edit in (("THE PRODUCER AS IT IS", None), ("`on_path_now` BROKEN: it reads 0", BREAK)):
        saved, sys.argv = sys.argv, [str(PRODUCER)]
        try:
            prod = H.load(PRODUCER, "qd_depth", edit)
        finally:
            sys.argv = saved
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = prod.main()
        said = out.getvalue()
        line = [l for l in said.splitlines() if "LARGEST D inside the band's strict end" in l]
        derived = line[0].rsplit(":", 1)[1].strip() if line else None
        old = ("FAILS (the producer no longer reports the strict-end depth)" if not line else
               "PASSES" if derived == str(tlm.DEPTH_LIMIT) else
               f"FAILS (DEPTH_LIMIT is typed as {tlm.DEPTH_LIMIT} and the producer derives {derived})")
        results = [call(test.test_the_typed_depth_limit_matches_what_the_producer_derives, tlm, prod)]
        for case in CASES:
            mp = pytest.MonkeyPatch()
            results.append(call(test.test_it_answers_on_any_day_and_names_the_limit_in_use,
                                *case, prod, mp, Capsys()))
            mp.undo()
        mp = pytest.MonkeyPatch()
        results.append(call(test.test_it_fails_when_its_2_tools_disagree, prod, mp))
        mp.undo()
        results.append(call(test.test_the_derivation_reads_its_counts_rather_than_typing_them, tlm, prod))
        print(f"\n{label}: exit {rc}; counts {prod.live_counts()}; "
              f"on the path {[l.split(':', 1)[1].strip() for l in said.splitlines() if l.strip().startswith('on-path founding')]}")
        print("  its last line     : " + " ".join(said.strip().splitlines()[-2:]).strip()[:150])
        print(f"  OLD assertion     : {old}")
        print(f"  the 8 NEW calls   : {results.count('PASSES')} PASS, "
              f"{[r for r in results if r != 'PASSES']}")
        if old.startswith("FAILS") and results.count("PASSES") == len(results):
            missed += 1
            print("  FALSIFIED: the old test went red here and no new function does")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
