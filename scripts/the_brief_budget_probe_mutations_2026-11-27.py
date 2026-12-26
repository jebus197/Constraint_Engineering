#!/usr/bin/env python3
"""Does the re-pointed brief guard bite? Revert each decision in the PRODUCER.

WHY THE PRODUCER AND NOT THE TEST. The defect repaired on 2026-11-27 was a
PINNED probe of 900 in the guard, and the tempting harness mutates that
literal back. That would prove only that the guard notices its own edit. The
question worth asking is whether the guard notices the PRODUCER breaking its
promises -- so every mutation below changes
`scripts/compaction_resume_brief_2026-10-17.py`.

THE 5TH IS THE ONE THAT MATTERS. Before 2026-11-27 the below-floor behaviour
was documented in a comment and asserted by nothing, so a producer that fell
back to the untruncated list -- or quietly dropped identifiers to fit -- was
GREEN. Mutations 1 and 5 are exactly those 2 failures.

RESTORES WHAT IT FOUND: bytes captured before the first mutation and written
back in a `finally`. Never `git checkout --`, which destroyed 7 keys of
uncommitted work in this repository earlier the same night.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
P = REPO / "scripts" / "compaction_resume_brief_2026-10-17.py"
GUARD = "bench/tests/test_the_resume_brief_carries_content_2026-10-17.py"

MUTATIONS = [
    ("the notice truncates the identifier list to 3",
     "{', '.join(e.ident for e in live[n_kept:])}",
     "{', '.join(e.ident for e in live[n_kept:n_kept + 3])}"),

    ("the announcement word OMITTED is renamed",
     "f\"  ... {dropped} further open entries OMITTED to stay inside \"",
     "f\"  ... {dropped} further open entries dropped to stay inside \""),

    ("the fill loop over-fills by 200 characters",
     "            if _size(n) > budget:",
     "            if _size(n) > budget + 200:"),

    ("the notice stops reporting how many were dropped",
     "f\"  ... {dropped} further open entries OMITTED to stay inside \"",
     "f\"  ... some further open entries OMITTED to stay inside \""),

    # The 0-kept form is the only thing standing between a tight budget and a
    # brief that names no open work at all.
    ("below the floor it falls back to the untruncated list",
     '        out = "\\n".join(head + body[:kept_n] + _tail(kept_n))',
     '        out = ("\\n".join(head + body[:kept_n] + _tail(kept_n))\n'
     '               if kept_n else "\\n".join(lines))'),
]


def run() -> tuple[bool, str]:
    r = subprocess.run([sys.executable, "-m", "pytest", GUARD, "-q",
                        "-p", "no:cacheprovider"],
                       cwd=REPO, capture_output=True, text=True, timeout=600)
    last = [l for l in (r.stdout or "").strip().splitlines() if l.strip()]
    return r.returncode == 0, (last[-1] if last else "(no output)")


def main() -> int:
    original = P.read_text()
    results = []
    try:
        ok, line = run()
        print(f"BASELINE  {'green' if ok else 'RED'}  {line}")
        if not ok:
            print("REFUSED: the baseline is not green, so a red mutation "
                  "would prove nothing.")
            return 2

        for label, old, new in MUTATIONS:
            n = original.count(old)
            if n != 1:
                print(f"ABORT: anchor for {label!r} matched {n} times, "
                      f"expected 1. The harness is wrong, not the subject -- "
                      f"nothing further is reported.")
                return 3
            P.write_text(original.replace(old, new, 1))
            try:
                ok, line = run()
            finally:
                P.write_text(original)
            results.append((label, ok, line))
            print(f"  {'GREEN -- UNGUARDED' if ok else 'red'}  {label}")
            if ok:
                print(f"      {line}")
    finally:
        P.write_text(original)
        print(f"\nrestored: {P.name}")

    red = sum(1 for _, ok, _ in results if not ok)
    print(f"\n{red} of {len(results)} mutations RED")
    unguarded = [l for l, ok, _ in results if ok]
    if unguarded:
        print("UNGUARDED (add a test or drop the claim):")
        for l in unguarded:
            print(f"  - {l}")
        return 1
    print("every reversal is caught by an executing test")
    return 0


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
