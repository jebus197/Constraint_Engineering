#!/usr/bin/env python3
"""MUTATIONS FOR THE DEPTH LIMIT -- does its guard actually bite?

Reverts each part of the 2026-11-26 build of his ruling and requires
`bench/tests/test_the_depth_limit_terminates_the_work_2026-11-26.py` to go RED.

HYPOTHESIS: every reversion turns it red.
FALSIFIED BY: any reversion leaving it green, which names an uncovered branch.
WHY NOT ONE CONTEXT: it is 1 script, not a fan-out; the header is here because
the anchors are DERIVED from the live file and the script states its own claim.

★ IT RESTORES WHAT IT FOUND: the subject's bytes are captured before mutation
and written back in a `finally`.
"""
import pathlib, subprocess, sys


def main() -> int:
    """The body, moved here 2026-11-30 so IMPORTING this file does
    nothing. It ran at module level, so an import sweep executed a
    mutation harness -- writing to its own subject and launching pytest.
    """
    REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
    GUARD = "bench/tests/test_the_depth_limit_terminates_the_work_2026-11-26.py"
    T = REPO / "scripts/task_list_markers.py"

    MUTS = [
     ("the limit is raised so a depth-4 chain no longer escalates",
      T, "DEPTH_LIMIT = 3", "DEPTH_LIMIT = 9"),
     ("the limit is lowered so depth 3 escalates too (off by one)",
      T, "return depth(ident, path, _entries) > (DEPTH_LIMIT if limit is None else limit)",
         "return depth(ident, path, _entries) >= (DEPTH_LIMIT if limit is None else limit)"),
     ("the escalation is no longer reported by check(), so nothing calls it",
      T, "    for _ident, _d, _par in depth_escalations(path=path):",
         "    for _ident, _d, _par in []:"),
     ("the cycle guard is removed, so a cyclic chain hangs or lies",
      T, "        if cur in seen:", "        if False:"),
     ("a self-parent is accepted",
      T, "        if new_parent == ident:", "        if False:"),
     ("a dangling parent is accepted",
      T, "        if new_parent not in known:", "        if False:"),
     ("the parser stops reading the parent group",
      T, '                parent = (m.group(7) or "").strip() or None',
         "                parent = None"),
     ("the writer stops emitting the parent field",
      T, '        parts.append(f"parent: {new_parent}")',
         '        pass'),
     ("the escalation message stops saying the entry ESCALATES -- the FIRST version "
      "of this mutation removed the message TAIL while the asserted word sits "
      "earlier, so it stayed green and the harness was testing nothing here",
      T, 'f"it is not closed and nothing is lost by it."',
         'f"it is not closed and nothing is lost by it.".replace("ESCALATES", "goes")'),
     ("escalations are no longer ordered deepest first",
      T, "    return sorted(out, key=lambda r: -r[1])", "    return out"),

     # ---- added 2026-11-26 after the free `cc2` seat measured that nothing could
     # ---- WRITE a parent, so the limit could never fire on real input.
     ("the --set-parent flag is deleted, so parent: is writable by nothing again. "
      "THE FIRST VERSION OF THE REFUSAL GUARD STAYED GREEN HERE, because argparse "
      "exits 2 for an unknown flag and the guard asserted only the exit code; it "
      "now asserts the refusal REASON",
      T, '    ap.add_argument("--set-parent", metavar="CHILD=PARENT", action="append",',
         '    ap.add_argument("--set-parent-DELETED", metavar="CHILD=PARENT", action="append",'),
     ("a successful parent write falls through to --check again, so it exits 1 on "
      "any unrelated incoherence and a caller cannot tell a refused write from a "
      "coherent-but-unrelated complaint",
      T, "        return rc\n    if a.derive_deferrals:",
         "        if rc:\n            return rc\n    if a.derive_deferrals:"),
     ("the escalation message names scripts/blocker_triage.py again -- a route that "
      "contains 0 occurrences of depth and whose 8 `parent` hits are OS process "
      "parents from `ps -o ppid=`",
      T, 'f"founder through THIS report, which the pre-commit board and "',
         'f"founder through scripts/blocker_triage.py rather than being "'),
     ("limit goes back to being the 2nd positional, so beyond_depth_limit(id, path) "
      "binds a Path to limit and compares int > PosixPath",
      T, "def beyond_depth_limit(ident: str, path: Path = LIST, *,\n                       limit: int | None = None, _entries=None) -> bool:",
         "def beyond_depth_limit(ident: str, limit: int | None = None,\n                       path: Path = LIST, _entries=None) -> bool:"),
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
