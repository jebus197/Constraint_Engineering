#!/usr/bin/env python3
"""Does the derivation guard bite? Revert each decision and look.

The defect it guards went unnoticed because NO existing test asserted the
relationship: the nested-suite checker only asks that an expensive test raise
its ceiling above the suite's global 300, and the stale 1286 satisfied that
while being 5.99x too small. So the first question for a new guard of that
relationship is whether IT can be defeated the same way.

6 reversals, including the subtle one: a literal equal to TODAY's derived value
passes every assertion that reads the resolved number, and only the
provenance check can see it. If that mutation stays green, the guard would pass
today and break silently the next time the ledger moves.

RESTORES WHAT IT FOUND -- bytes captured before the first mutation and written
back in a `finally`, never `git checkout --`, which earlier tonight destroyed 7
keys of uncommitted work in this same repository.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
T = REPO / "bench" / "tests"
F1 = T / "test_the_census_counts_only_his_writing_2026-11-04.py"
F2 = T / "test_the_census_producer_actually_runs_2026-11-04.py"
GUARD = "bench/tests/test_the_census_mark_is_derived_not_pinned_2026-11-27.py"

MUTATIONS = [
    ("the main census guard is re-pinned to the stale 1286", F1,
     "CENSUS_MARK_SECONDS = _census_mark_seconds()",
     "CENSUS_MARK_SECONDS = 1286"),

    ("the sibling census guard is re-pinned to the stale 1286", F2,
     "CENSUS_MARK_SECONDS = _census_mark_seconds()",
     "CENSUS_MARK_SECONDS = 1286"),

    # ★ THE SUBTLE ONE. A literal equal to today's derived value satisfies every
    # assertion that reads the RESOLVED number. Only the provenance check sees
    # it -- and it is exactly how the original 1286 was born: correct on the day
    # it was typed.
    ("the mark is pinned to TODAY's correct derived value", F1,
     "CENSUS_MARK_SECONDS = _census_mark_seconds()",
     "CENSUS_MARK_SECONDS = 7400"),

    ("the offset is dropped, so the mark equals the budget exactly", F1,
     "        return int(_m.BOARD_BUDGET_SECONDS) + 60",
     "        return int(_m.BOARD_BUDGET_SECONDS)"),

    ("the fallback silently restores the stale literal", F1,
     "        return 1860",
     "        return 1286"),

    ("the resolved mark is removed from pytest's reach", F1,
     "@pytest.mark.timeout(CENSUS_MARK_SECONDS)",
     "# mark removed by the mutation harness"),
]


def run() -> tuple[bool, str]:
    r = subprocess.run([sys.executable, "-m", "pytest", GUARD, "-q",
                        "-p", "no:cacheprovider"],
                       cwd=REPO, capture_output=True, text=True, timeout=600)
    last = [l for l in (r.stdout or "").strip().splitlines() if l.strip()]
    return r.returncode == 0, (last[-1] if last else "(no output)")


def main() -> int:
    originals = {p: p.read_text() for p in (F1, F2)}
    results = []
    try:
        ok, line = run()
        print(f"BASELINE  {'green' if ok else 'RED'}  {line}")
        if not ok:
            print("REFUSED: the baseline is not green, so a red mutation would "
                  "prove nothing.")
            return 2

        for label, path, old, new in MUTATIONS:
            src = originals[path]
            n = src.count(old)
            if n != 1:
                print(f"ABORT: anchor for {label!r} matched {n} times in "
                      f"{path.name}, expected 1. The harness is wrong, not the "
                      f"subject -- nothing further is reported.")
                return 3
            path.write_text(src.replace(old, new, 1))
            try:
                ok, line = run()
            finally:
                path.write_text(src)
            results.append((label, ok, line))
            print(f"  {'GREEN -- UNGUARDED' if ok else 'red'}  {label}")
            if ok:
                print(f"      {line}")
    finally:
        for p, text in originals.items():
            p.write_text(text)
        print("\nrestored: " + ", ".join(sorted(p.name for p in originals)))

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
