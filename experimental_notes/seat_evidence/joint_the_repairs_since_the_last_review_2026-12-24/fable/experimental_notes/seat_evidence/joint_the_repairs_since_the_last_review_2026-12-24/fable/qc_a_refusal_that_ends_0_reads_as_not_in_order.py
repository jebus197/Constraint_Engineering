# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 96db6d8aad9fb457fdbc0d9ed86cc170de3b22ffd3132af85438e3e8a765c1be
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION C(a): nothing is wrong, and the step before a run says NOT READY.

3 of the programs that `ready_for_a_run` runs decline to write a Desktop copy
when the checkout is not the one that Desktop belongs to (a copy under a scratch
folder, a 2nd checkout, a user the passwd database cannot name). Each prints a
line that starts with REFUSED and ENDS WITH 0, on purpose:
`scripts/sync_desktop_mirrors.py` says "LOUD, AND EXIT 0 ... Failing the commit
would turn a correct refusal into a broken clone". `rebuild()` reads any line
that starts with REFUSED as "not in order", so in such a checkout the full suite
and a board started by hand can never start.

This runs the REAL `rebuild()` on the REAL programs, in a copy of the project
that has a git history of its own (CLONE, outside the project). HOME is pointed
at a folder that does not exist and is not under a scratch root, so nothing of
his Desktop is read and nothing is written to one.

    python3 -B qc_a_refusal_that_ends_0_reads_as_not_in_order.py CLONE [row ...]

FALSIFIED is printed when the defect is there; nothing of the kind when it is not.
"""
import importlib.util
import os
import pathlib
import sys

CLONE = pathlib.Path(sys.argv[1]).resolve()
want = sys.argv[2:] or ["the copies on his Desktop"]
os.environ["HOME"] = "/Users/Shared/cdsfl_qc_no_such_home"       # not there, not scratch
os.environ.pop("PYTEST_CURRENT_TEST", None)
assert not pathlib.Path(os.environ["HOME"]).exists()

spec = importlib.util.spec_from_file_location(
    "ready", CLONE / "scripts" / "ready_for_a_run_2026-12-23.py")
ready = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ready)
assert ready.REPO == CLONE, ready.REPO

rows = tuple(r for r in ready.REBUILDS if r[0] in want)
assert rows, f"no such row: {want}"
wrong = ready.rebuild(rows)
print()
print("what rebuild() returned:", wrong)
if any(w.endswith(" refused") for w in wrong):
    print("FALSIFIED: a program that declined, ending with 0 as it is written to, "
          "is counted as NOT IN ORDER, so this checkout can never be READY")
