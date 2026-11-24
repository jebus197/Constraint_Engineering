#!/usr/bin/env python3
"""Does the both-nets census guard BITE? 6 mutations, each reverted in turn.

A guard that has never been seen to fail is a hypothesis. This reverts each half
of `scripts/the_decisions_closed_on_both_nets_2026-11-23.py` in turn and requires
`bench/tests/test_the_both_nets_census_decides_2026-11-23.py` to go RED for each.
A mutation the guard survives is named, because it marks a property the guard
claims to hold and does not test.

★ IT DRIVES pytest, SO IT MUST NEVER BE REGISTERED IN THE PRODUCERS RATCHET.
`bench/tests/test_todays_producers_run_2026-11-22.py` says so in its own words
about 2 sibling scripts: a producer that drives pytest must not be nested inside
the board. It is run on demand and smoke-tested with `--help`.

★ IT RESTORES THE EXACT BYTES IT FOUND, never `git checkout --`. This project
has recorded a harness that used git to restore and ate an uncommitted subject.
The original bytes are held in memory, written back in a `finally`, and the
sha256 is compared afterwards -- a restore is itself a mutation and must be
verified like one.

★ EVERY ANCHOR IS COUNTED BEFORE IT IS EDITED. An anchor matching twice mutates
the wrong site silently; one matching zero times is a no-op reported as a pass.
Both have happened here, and a substring count is not a line anchor.
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
SUBJECT = REPO / "scripts" / "the_decisions_closed_on_both_nets_2026-11-23.py"
GUARD = REPO / "bench" / "tests" / "test_the_both_nets_census_decides_2026-11-23.py"

#: (label, anchor, replacement, the property it reverts)
MUTATIONS: list[tuple[str, str, str, str]] = [
    ("b89-bare-his-ruling",
     r'r"ruled \d{4}-\d{2}-\d{2}|HIS RULING(?: OF|,| 20)|"',
     r'r"ruled \d{4}-\d{2}-\d{2}|HIS RULING|"',
     "B89's bug: a bare `HIS RULING` is a substring of `NEEDS HIS RULING`, so "
     "the ask matches its own resolution and every asking entry reads as closed"),

    ("zero-tickets-excluded",
     "        if all(s in TERMINAL for _k, _d, s in tix):",
     "        if tix and all(s in TERMINAL for _k, _d, s in tix):",
     "the first version's defect: an entry with ZERO tickets is dropped from "
     "both_nets, which excludes exactly the entries the ticket store never held"),

    ("strikethrough-ignored",
     '        if "~~" in t[max(ends):max(ends) + 8]:',
     '        if "ZZ-NEVER-ZZ" in t[max(ends):max(ends) + 8]:',
     "a struck-through ask is a resolution; ignoring it reports settled entries "
     "as live, which is a scar read as a wound"),

    ("resolution-never-checked",
     "        if RESOLVED.search(t[max(ends):]):",
     "        if RESOLVED.search(\"ZZ-NEVER-ZZ\"):",
     "with no resolution check every asking entry is unresolved, so the census "
     "reports its own upper bound as its answer"),

    ("unfiltered-done",
     '    done = [i for i, s in S.items() if s == "DONE" and i in E]',
     '    done = [i for i, s in S.items() if s == "DONE"]',
     "an entry present in states but absent from entries is classified although "
     "its text was never read, so the verdict on it is invented"),

    ("ask-never-matches",
     'ASK = re.compile(r"NEEDS (?:HIS|YOUR) RULING", re.I)',
     'ASK = re.compile(r"NEEDS (?:HIS|YOUR) RULING ZZZ", re.I)',
     "an ask pattern that matches nothing empties every bucket, which the "
     "non-vacuity tests exist to refuse"),
]


def run_guard() -> tuple[int, str]:
    cp = subprocess.run(
        [sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider",
         str(GUARD)],
        cwd=str(REPO), capture_output=True, text=True, timeout=600)
    return cp.returncode, (cp.stdout + cp.stderr)[-1200:]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--list", action="store_true", help="name the mutations and exit")
    a = ap.parse_args(argv)

    if not SUBJECT.is_file():
        print(f"ABORT: subject missing: {SUBJECT}")
        return 2
    if not GUARD.is_file():
        print(f"ABORT: guard missing: {GUARD}")
        return 2

    if a.list:
        for i, (label, _anc, _rep, why) in enumerate(MUTATIONS, 1):
            print(f"  {i}. {label}: {why}")
        return 0

    original = SUBJECT.read_bytes()
    sha = hashlib.sha256(original).hexdigest()
    print(f"subject: {SUBJECT.relative_to(REPO)}  {len(original)} bytes  "
          f"sha256 {sha[:16]}")

    # the baseline must be GREEN, or a red mutation proves nothing
    code, tail = run_guard()
    print(f"\nBASELINE: exit={code} ({'GREEN' if code == 0 else 'RED'})")
    if code != 0:
        print(tail)
        print("ABORT: the guard is already red, so no mutation can be attributed.")
        return 1

    results: list[tuple[str, bool]] = []
    try:
        for label, anchor, repl, why in MUTATIONS:
            text = SUBJECT.read_text(encoding="utf-8")
            n = text.count(anchor)
            if n != 1:
                print(f"\n[{label}] HARNESS FAILURE: anchor occurs {n} times, "
                      f"expected 1 -- not mutated")
                print(f"  anchor: {anchor[:90]!r}")
                results.append((label, False))
                continue
            SUBJECT.write_text(text.replace(anchor, repl, 1), encoding="utf-8")
            code, tail = run_guard()
            red = code != 0
            results.append((label, red))
            print(f"\n[{label}] exit={code} -> {'RED (good)' if red else 'GREEN (BAD)'}")
            print(f"  reverts: {why}")
            if not red:
                print("  ★ THE GUARD SURVIVED THIS MUTATION. It claims a property "
                      "it does not test.")
            SUBJECT.write_bytes(original)
    finally:
        SUBJECT.write_bytes(original)
        back = hashlib.sha256(SUBJECT.read_bytes()).hexdigest()
        print(f"\nrestored: sha256 {back[:16]}  "
              f"{'IDENTICAL' if back == sha else '*** DIFFERS ***'}")
        if back != sha:
            print("*** THE SUBJECT WAS NOT RESTORED. Fix it before committing. ***")
            return 2

    red = sum(1 for _l, r in results if r)
    print(f"\n{red} of {len(results)} mutations RED")
    for label, r in results:
        print(f"  {'RED  ' if r else 'GREEN'} {label}")
    return 0 if red == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
