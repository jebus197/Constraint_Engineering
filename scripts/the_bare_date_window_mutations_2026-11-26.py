#!/usr/bin/env python3
"""MUTATIONS FOR B273, THE BARE-DATE WINDOW BOUND -- does the guard bite?

Reverts each half of the 2026-11-26 repair and requires
`bench/tests/test_a_bare_date_is_not_a_window_bound_2026-11-26.py` to go RED.

HYPOTHESIS: every reversion turns it red.
FALSIFIED BY: any reversion leaving it green, which names an uncovered branch.
WHY NOT ONE CONTEXT: it is 1 script, not a fan-out. The header is here because
the anchors are DERIVED from the live files and the script states its own claim.

★ IT RESTORES WHAT IT FOUND: each file's bytes are captured before mutation and
written back in a `finally`.
"""
import pathlib, subprocess, sys


def main() -> int:
    """The body, moved here 2026-11-30 so IMPORTING this file does
    nothing. It ran at module level, so an import sweep executed a
    mutation harness -- writing to its own subject and launching pytest.
    """
    REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
    GUARD = "bench/tests/test_a_bare_date_is_not_a_window_bound_2026-11-26.py"
    U = REPO / "scripts/cdsfl_utils.py"

    MUTS = [
     ("a rewired caller goes back to a bare literal",
      REPO / "scripts/is_depth_alone_blinkered_2026-11-04.py",
      '_git_since("2026-11-01")', '"--since=2026-11-01"'),
     ("a rewired caller goes back to a bare f-string -- the branch that was GREEN "
      "on the first run and is now covered",
      REPO / "scripts/how_many_commits_and_how_many_refusals_2026-11-08.py",
      "_git_since(a.since)", 'f"--since={a.since}"'),
     ("the scan stops requiring the helper, so an interpolated bound passes",
      REPO / GUARD, "if not _is_helper_built(a):", "if False:"),
     ("the named hook exemption is widened to every hook",
      REPO / GUARD, 'EXEMPT = {"hooks/compaction_task_boundary.py"}',
      'EXEMPT = {str(q.relative_to(REPO)) for q in (REPO / "hooks").rglob("*.py")}'),
     ("the helper stops normalising a bare date", U,
      'return f"{s} {clock} {off}"', "return s"),
     ("the helper normalises an EXPLICIT time too, destroying a deliberate bound", U,
      "if not s or not GIT_BARE_DATE.match(s):\n        return s",
      "if not s:\n        return s"),
     ("the end-of-day form collapses to midnight", U,
      'clock = "23:59:59" if end_of_day else "00:00:00"', 'clock = "00:00:00"'),
     ("the offset is dropped, so the bound is not reproducible", U,
      'off = datetime.now().astimezone().strftime("%z")', 'off = ""'),
    ]


    def run():
        r = subprocess.run([sys.executable, "-m", "pytest", GUARD, "-q", "--no-header"],
                           cwd=REPO, capture_output=True, text=True, timeout=900)
        tail = (r.stdout + r.stderr).strip().splitlines()
        return r.returncode, (tail[-1] if tail else "")


    rc, line = run()
    print(f"BASELINE: exit {rc}   {line}")
    if rc != 0:
        raise SystemExit("baseline must be GREEN before mutating")
    print()
    red = 0
    for name, path, old, new in MUTS:
        src = path.read_text()
        if src.count(old) != 1:
            print(f"  [ANCHOR MISS {src.count(old)}] {name}")
            continue
        try:
            path.write_text(src.replace(old, new))
            rc, line = run()
        finally:
            path.write_text(src)
        red += rc != 0
        print(f"  [{'RED' if rc else 'STILL GREEN -- NOT COVERED'}] {name}")
        if rc:
            print(f"        {line}")
    print()
    print(f"{red} of {len(MUTS)} mutations turn the guard RED.")
    rc, line = run()
    print(f"RESTORED: exit {rc}   {line}")

    return 0


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, answered before main() runs. The sys.path
    # insert built from __file__ precedes the import in the same try, which is
    # what makes the call reachable under `python3 -m`.
    try:
        import sys as _sys
        import pathlib as _pl
        _here = str(_pl.Path(__file__).resolve().parent)
        if _here not in _sys.path:
            _sys.path.insert(0, _here)
        from _cli_help import answer_help
    except ImportError:
        pass
    else:
        answer_help(__doc__, __file__)
    raise SystemExit(main())
