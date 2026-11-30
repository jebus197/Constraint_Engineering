#!/usr/bin/env python3
"""Reversion harness for the 4 defects the free `fable` seat found, 2026-11-26.

A guard not shown RED is a hypothesis about a guard. Each mutation restores the
defect as it stood before the panel round and asserts that
`bench/tests/test_the_fable_seat_findings_bind_2026-11-26.py` goes red.

ANCHORS ARE DERIVED FROM THE SUBJECTS, not retyped. The depth harness lost a
mutation to a stale anchor earlier the same night -- the route correction moved
the text it keyed on -- and reported ANCHOR MISS rather than passing silently,
which is the only reason it was noticed. Here every anchor is located by reading
the live file and asserting it occurs exactly once before anything is written.
"""
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
GUARD = "bench/tests/test_the_fable_seat_findings_bind_2026-11-26.py"

LINT = REPO / "scripts/note_vagueness_lint.py"
GATE = REPO / "bench/ordinal_gate.py"
AUDIT = REPO / "scripts/audit_the_task_list_readers_2026-11-26.py"
TLM = REPO / "scripts/task_list_markers.py"

MUTS = [
    ("D3: re.I returns, so any 'Attribution' line declares -- including the one "
     "Wolfram's licence terms require beside every value it produces",
     LINT,
     r'    r"^(?:\*\s+)?ATTRIBUTION\b.*$", re.M)',
     r'    r"^(?:\*\s+)?ATTRIBUTION\b.*$", re.M | re.I)'),

    ("D3b: the declaration paragraph is accused again, so the rule fires on its "
     "own preamble in the first file ever written under it",
     LINT,
     "        if ATTRIBUTION_DECLARATION.match(s):\n            continue",
     "        if False:\n            continue"),

    ("D6a: is_critical decides on inputs it cannot decide -- nan gives False, "
     "and inf and 2.0 both give True, so a severity above the scale is CRITICAL",
     GATE,
     "    if value != value:                                         # NaN",
     "    if False:                                                  # NaN"),

    ("D6a-range: an out-of-range severity is compared anyway",
     GATE,
     "    if not (0.0 <= value <= 1.0):",
     "    if False:"),

    ("D5: a failed enumeration is reported as an empty population, so the "
     "producer prints '0 of 0 = nan' with a VERDICT and exits 0",
     AUDIT,
     "    if r.returncode != 0 or not r.stdout.strip():",
     "    if False:"),

    ("D5b: a zero denominator is divided into anyway",
     AUDIT,
     "    if n == 0:",
     "    if False:"),

    ("D6c: the misordered marker is diagnosed as an ABSENT marker, sending the "
     "reader after the wrong repair",
     TLM,
     "            _near = _marker_shaped_line_near(path, e.line_no)",
     "            _near = None"),
]


def run():
    r = subprocess.run([sys.executable, "-m", "pytest", GUARD, "-q", "--no-header"],
                       cwd=REPO, capture_output=True, text=True, timeout=900)
    tail = [l for l in (r.stdout + r.stderr).strip().splitlines() if l.strip()]
    return r.returncode, (tail[-1] if tail else "(no output)")


def main() -> int:
    code, line = run()
    if code != 0:
        raise SystemExit(f"baseline must be GREEN before mutating: {line}")
    print(f"BASELINE GREEN: {line}\n")

    red = miss = 0
    for label, path, find, repl in MUTS:
        original = path.read_text()
        n = original.count(find)
        if n != 1:
            print(f"  [ANCHOR MISS {n}] {label}")
            miss += 1
            continue
        try:
            path.write_text(original.replace(find, repl, 1))
            code, line = run()
        finally:
            path.write_text(original)
        if code != 0:
            print(f"  [RED] {label}\n        {line}")
            red += 1
        else:
            print(f"  [GREEN -- THE GUARD DOES NOT BITE] {label}\n        {line}")

    print(f"\n{red} of {len(MUTS)} mutations turn the guard RED"
          f"{f', {miss} ANCHOR MISS' if miss else ''}.")
    code, line = run()
    print(f"RESTORED: exit {code}   {line}")
    return 0 if (red == len(MUTS) and code == 0) else 1


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, first inside `__main__` so the flag is
    # answered before any work. The `sys.path` insert built from `__file__`
    # precedes the import in the same `try`, which is what makes the call
    # reachable under `python3 -m`.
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
    sys.exit(main())
