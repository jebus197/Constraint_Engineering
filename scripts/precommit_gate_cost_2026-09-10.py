#!/usr/bin/env python3
"""Task 1.1: what does the pre-commit documentation gate actually cost?

MEASURED, and committed alongside the figure (`measured-rate-travels-with-its-script`).

WHY A SCRIPT AND NOT A SENTENCE. Entry 1.1 quoted "28 tests in 1.26 s", which was
then corrected to "56 tests in 1.88 s", which was then corrected again -- and the
second correction was applied INSIDE the first, so the entry ended up reading
"56 tests in 1.88 s (CORRECTED: '56 tests in 1.88 s (CORRECTED: '28 tests in
1.26 s' never reproduced)' never reproduced)". A sentence that quotes itself as
the thing it is refuting is no longer a claim about anything. Three prose
corrections to one figure, and no instrument at any point.

A TIMING FIGURE IS NOT LIKE A COUNT, and this script treats it differently.
A count either reproduces or it does not. A wall-clock time depends on the
machine, on what else is running, and on filesystem cache state, so a single
number quoted to 2 decimal places implies a precision the measurement does not
have. This runs the gate REPEATEDLY and reports the median with the full range,
and it names the conditions. The test COUNT is exact and is reported as such.

The comparison figure -- the full suite -- is deliberately NOT re-measured here.
It takes over 11 minutes and re-running it on every invocation would make this
script something nobody runs, which is how the 6.2 instrument died.
"""
from __future__ import annotations

import argparse
import re
import pathlib
import platform
import statistics
import subprocess
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[1]
HOOK = REPO / "hooks" / "pre-commit"

#: The 4 files the gate runs. READ FROM THE HOOK, not typed here -- an instrument
#: that hardcodes the list cannot notice the hook's list changing, which is the
#: defect panel round 4 found in the watchdog script.
def gate_files() -> list[str]:
    """Parse the hook's `GUARDS=` assignment.

    NOT A TOKEN SCAN, and the first version was one. It split every line on
    whitespace and stripped quotes, which missed
    `test_documentation_drift_guards_2026-08-25.py` because that file sits on the
    assignment line itself as `GUARDS="bench/tests/...` -- the token carries the
    variable name. It reported 5 files where the hook names 6, and it would have
    produced a cost figure over the wrong set. Caught before the figure was
    believed, which is the only reason to run an instrument against a known case
    first.
    """
    src = HOOK.read_text(encoding="utf-8")
    start = src.index("GUARDS=")
    body = src[start + len("GUARDS="):]
    quote = body[0]
    if quote not in "\"'":
        raise SystemExit("the GUARDS assignment in hooks/pre-commit is not quoted; "
                         "this parser cannot find its end")
    body = body[1:body.index(quote, 1)]
    files = [ln.strip() for ln in body.splitlines() if ln.strip()]
    for f in files:
        if not f.startswith("bench/tests/test_") or not f.endswith(".py"):
            raise SystemExit(f"unexpected entry in the hook's GUARDS list: {f!r}")
    return files


def repository_reach() -> dict:
    """How much of the suite the gate's explicit GUARDS list actually reaches.

    * ADDED 2026-10-30, because this figure had NO PRODUCER and was computed by
    hand 3 times in one night -- and went stale all 3 times, each time because
    a guard was added and the prose about the count could not follow. It was
    written as 71 of 668, then 73 of 723, then 73 of 726, and was 73 of 727
    within the hour. `measured-rate-travels-with-its-script` is the rule it
    was breaking, and this function is the fix: cite the producer, never retype
    the number.

    WHY IT MATTERS RATHER THAN BEING TRIVIA. The gate runs an EXPLICIT list, so
    a guard not on that list is reached only by a full board, which takes about
    99 minutes and cannot gate a commit. Measured on 2026-10-30 that produced 4
    separate instances of something red sitting unseen: 15 of 22 tests in the
    morning-report guard, the gate-cost declaration itself, and B47's authored
    detail twice. The reach figure is the size of that blind spot.
    """
    files = gate_files()
    #: ★ REPO-RELATIVE, AND THE FIRST VERSION WAS NOT. `gate_files()` returns
    #: paths relative to the repository root, so comparing them against absolute
    #: paths made every membership test false and the function reported
    #: "727 of 727 unreached (1.0000 of the suite)" -- plainly wrong, and caught
    #: by reading the output rather than trusting it. A path-form mismatch is the
    #: predicate-error class this project's record names repeatedly.
    all_tests = sorted(
        p.relative_to(REPO).as_posix()
        for p in (REPO / "bench" / "tests").glob("test_*.py"))
    on_list = [f for f in files if f in all_tests]
    unreached = [t for t in all_tests if t not in files]
    return {"gate_files": len(files),
            "gate_files_that_exist": len(on_list),
            "repository_test_files": len(all_tests),
            "unreached": len(unreached),
            "unreached_share": (len(unreached) / len(all_tests)
                                if all_tests else 0.0)}


def collected(files: list[str]) -> int:
    r = subprocess.run([sys.executable, "-m", "pytest", *files, "--co", "-q",
                        "-p", "no:cacheprovider"],
                       cwd=REPO, capture_output=True, text=True, timeout=600)
    for line in reversed(r.stdout.strip().splitlines()):
        if "test" in line and "collected" in line:
            return int(line.split()[0])
        if line.strip().endswith("tests collected") or "/" in line:
            continue
    # `-q --co` ends with "N tests collected in ...s"
    for line in reversed(r.stdout.strip().splitlines()):
        parts = line.split()
        if len(parts) >= 2 and parts[0].isdigit() and parts[1].startswith("test"):
            return int(parts[0])
    raise SystemExit(f"could not read a collection count from pytest:\n{r.stdout[-800:]}")


def time_once(files: list[str]) -> tuple[float, int]:
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, "-m", "pytest", *files, "-q",
                        "-p", "no:cacheprovider", "--netguard-strict"],
                       cwd=REPO, capture_output=True, text=True, timeout=1800)
    return time.perf_counter() - t0, r.returncode


TASK_LIST = REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
MARKER_RE = re.compile(r"(<!-- gate-cost: files=)\d+( collected=)\d+")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--time-sample", type=int, default=0, metavar="N",
                    help="time only the first N gate files instead of the whole "
                         "board. For a GUARD that must exercise the timing path "
                         "without paying for a board. The figure is a SAMPLE and "
                         "may not be recorded, so it is refused with --write.")
    ap.add_argument("--repeats", type=int, default=5,
                    help="how many timed runs (default 5; 1 gives no range; "
                         "0 skips timing, for a count-only refresh)")
    ap.add_argument("--write", action="store_true",
                    help="rewrite entry 1.1's gate-cost marker in the task list "
                         "to the counts measured now")
    a = ap.parse_args()
    #: * NO ALIAS, fix-list item 21 and his `board-is-not-the-suite` ruling. A
    #: sampled timing is a figure about N files, and the marker this script
    #: writes is read as a figure about the BOARD. Letting the 2 share a slot is
    #: exactly the substitution he refused on 2026-12-09.
    if a.time_sample and a.write:
        raise SystemExit("--time-sample measures a SAMPLE, not the board, and "
                         "--write records a board figure. Refusing to record a "
                         "sample as a board measurement.")

    files = gate_files()
    if not files:
        raise SystemExit("no test files found in hooks/pre-commit — the gate's "
                         "file list has moved and this script cannot see it")
    print(f"gate files, read from hooks/pre-commit ({len(files)}):")
    for f in files:
        exists = (REPO / f).is_file()
        print(f"    {f}{'' if exists else '   <-- MISSING'}")
        if not exists:
            raise SystemExit(f"the hook names {f} and it does not exist")

    n = collected(files)
    print(f"\ntests collected: {n}   (exact -- a count, not a timing)")

    r = repository_reach()
    print(f"\nREPOSITORY REACH -- the size of the gate's blind spot:")
    print(f"    the gate's explicit list : {r['gate_files']} file(s)")
    print(f"    test files in the repo   : {r['repository_test_files']}")
    print(f"    NOT reached by the gate  : {r['unreached']}"
          f"  ({r['unreached_share']:.4f} of the suite)")
    print(f"    A guard off that list is reached only by a full board,")
    print(f"    which takes about 99 minutes and cannot gate a commit.")
    print(f"    NO interval is given for that share: it is a CENSUS of every")
    print(f"    test file, not a sample, so there is no sampling uncertainty")
    print(f"    to quantify. Attaching one would be the denominator error")
    print(f"    recorded on 2026-10-30 in a new costume.")

    if a.write:
        # THE DOCUMENTED REFRESH COMMAND DID NOT REFRESH ANYTHING. Until
        # 2026-09-17 the guard's failure message told the reader to run this
        # script to update the declaration, and this script only ever printed.
        # A refresh path that writes nothing is the same defect as a figure
        # nobody is forced to refresh -- which is the defect the marker exists
        # to prevent.
        before = TASK_LIST.read_text(encoding="utf-8")
        after, subs = MARKER_RE.subn(
            lambda m: f"{m.group(1)}{len(files)}{m.group(2)}{n}", before, count=1)
        if not subs:
            raise SystemExit(
                "entry 1.1 carries no `<!-- gate-cost: files=N collected=M -->` "
                "marker, so there is nothing to refresh. Restore the marker.")
        if after == before:
            print("  marker already current; nothing written")
        else:
            TASK_LIST.write_text(after, encoding="utf-8")
            print(f"  marker refreshed -> files={len(files)} collected={n}")

    times, codes = [], []
    timed = files[:a.time_sample] if a.time_sample else files
    if a.time_sample:
        print(f"\n*** SAMPLE TIMING: {len(timed)} of {len(files)} gate file(s). "
              f"The figures below are NOT a board measurement and must never be "
              f"quoted as one. The COUNTS above are whole-board and unaffected.")
    for i in range(max(0, a.repeats)):
        el, rc = time_once(timed)
        times.append(el)
        codes.append(rc)
        print(f"  run {i + 1}: {el:.2f} s   exit {rc}")

    if any(c != 0 for c in codes):
        print(f"\n  *** THE GATE IS RED: exit codes {codes}. The cost figure below "
              f"is the cost of a FAILING gate. ***")

    if not times:
        print("\ntiming skipped (--repeats 0): the count above is exact and "
              "needs no timed run.")
        return 0

    med = statistics.median(times)
    print(f"\nwall clock over {len(times)} run(s), including interpreter start:")
    print(f"    median : {med:.2f} s")
    print(f"    range  : {min(times):.2f} s to {max(times):.2f} s")
    if len(times) > 1:
        print(f"    spread : {max(times) - min(times):.2f} s "
              f"({(max(times) - min(times)) / med:.0%} of the median)")
    print(f"\nconditions: {platform.platform()}, Python "
          f"{sys.version.split()[0]}, cwd {REPO}")
    print("A wall-clock figure is a property of this machine under this load, not "
          "of the gate.\nQuote it with the conditions or not at all.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
