#!/usr/bin/env python3
"""Which board guards read state OUTSIDE the repository, and have those files moved?

DESTINATION `scripts/`. Entry B241, 2026-11-24.

THE DEFECT. `scripts/which_guards_does_this_commit_risk_2026-11-22.py` derives the
pre-board ladder from `git diff --cached`. That is correct for tracked files and
structurally blind to everything else. Measured 2026-11-24 on a batch that edited
the memory index, 2 Desktop mirrors and a spoken file: the gate carries 9
memory-related guards and the 63-guard ladder reached 2 of them, and those 2 only
because a TRACKED file happened to be staged. The board then found 5 failures where
the ladder had found 2.

WHAT THIS ADDS. The out-of-tree surfaces this project writes are enumerated once
here, and for each one the guards that NAME it are reported. The caller unions that
set with the diff-derived ladder. Detect and report; this module runs no test and
writes nothing to the tree.

THE PATHS ARE NOT INVENTED HERE. `scripts/cdsfl_sv.py` already audits the memory
index and compares the Desktop copies, so these are the same surfaces that harness
owns. A second spelling of a path is a second thing to drift, which this project
keeps finding, so the list is small, explicit and commented rather than clever.

A DIGEST SIDECAR MAKES "HAS IT MOVED" ANSWERABLE. Without one, every run reports
every guard and the ladder stops being bounded. With `--record` the current digests
are written; later runs report only the surfaces whose digest has changed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys


def _repo() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start] + list(start.parents):
            if ((c / "bench").is_dir() and (c / "hooks").is_dir()
                    and (c / "scripts").is_dir()):
                return c
    raise SystemExit("ABORT: cannot locate the repository root by marker")


REPO = _repo()
HOME = pathlib.Path.home()

#: Each entry is (label, path, the token a guard would name it by).
#: A DIRECTORY is digested over its own files, sorted, names included, because a
#: guard that reads the folder is affected by a file appearing as well as changing.
SURFACES = [
    ("memory index", HOME / ".claude/projects/-Users-georgejackson-Developer-Projects/memory/MEMORY.md", "MEMORY.md"),
    #: ★ THE TOKEN IS THE PATH PREFIX, NOT THE WORD. `"memory"` matched 34 guard
    #: files, among them immune-memory and memory-baseline guards that never
    #: read this folder; `.claude/projects` matches 9, which is every guard that
    #: must name the path to reach it. Measured 2026-11-24 before narrowing.
    ("memory folder", HOME / ".claude/projects/-Users-georgejackson-Developer-Projects/memory", ".claude/projects"),
    ("spoken folder", HOME / "Desktop/CDSFL_tts", "CDSFL_tts"),
    ("task list mirror", HOME / "Desktop/CDSFL_MASTER_TASK_LIST.md", "CDSFL_MASTER_TASK_LIST.md"),
    ("tracker mirror", HOME / "Desktop/CDSFL_Agent_Operational_Plan.md", "CDSFL_Agent_Operational_Plan.md"),
]

SIDECAR = REPO / ".cdsfl_tmp" / "out_of_tree_digests_2026-11-24.json"
GUARD_DIR = REPO / "bench" / "tests"


def digest(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    if p.is_dir():
        for f in sorted(x for x in p.rglob("*") if x.is_file()):
            h.update(str(f.relative_to(p)).encode())
            h.update(f.read_bytes())
    elif p.is_file():
        h.update(p.read_bytes())
    else:
        return "ABSENT"
    return h.hexdigest()[:16]


def gate_guards() -> "list[str]":
    """The guard list, read from the gate rather than re-spelt."""
    src = (REPO / "hooks" / "pre-commit").read_text(encoding="utf-8").split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith('GUARDS="'))
    end = next(i for i in range(start, len(src)) if src[i].rstrip().endswith('"'))
    block = "\n".join(src[start:end + 1])
    return sorted(set(re.findall(r"bench/tests/test_[A-Za-z0-9_.-]+\.py", block)))


def guards_naming(token: str) -> "list[str]":
    out = []
    for rel in gate_guards():
        p = REPO / rel
        if p.is_file() and token in p.read_text(encoding="utf-8", errors="replace"):
            out.append(rel)
    return out


def survey() -> "tuple[list, set[str]]":
    """[(label, token, now, was, moved, guards)] and the guards the ladder owes.

    ★ FACTORED OUT SO THE LADDER AND THIS REPORT SHARE 1 DEFINITION. A caller
    that re-derives the population a helper defines gets a different answer --
    this project has 3 recorded cases of exactly that -- and the ladder is the
    caller that makes this producer more than a report.

    ★ NO BASELINE COUNTS AS MOVED, AND THAT IS A FAIL-SAFE RATHER THAN A FACT.
    On the first run every surface is unknown, so every guard naming one is
    added; the digests are then recorded and later runs add only what moved.
    The alternative -- recording silently and adding nothing -- would make the
    first run blind to exactly the changes that prompted the baseline.
    """
    old = {}
    if SIDECAR.is_file():
        try:
            old = json.loads(SIDECAR.read_text(encoding="utf-8"))
        except Exception:
            old = {}
    rows, add = [], set()
    for label, path, token in SURFACES:
        now = digest(path)
        was = old.get(label)
        moved = (was is None) or (was != now)
        g = guards_naming(token)
        rows.append((label, token, now, was, moved, g))
        if moved:
            add.update(g)
    return rows, add


def guards_to_add() -> "list[str]":
    """The out-of-tree guards this run owes, sorted. The ladder's 2nd input."""
    return sorted(survey()[1])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true",
                    help="write the current digests so later runs can see movement")
    ap.add_argument("--paths-only", action="store_true")
    a = ap.parse_args()
    rows, add = survey()
    if a.paths_only:
        for g in sorted(add):
            print(g)
        return 0
    print("  GUARDS THAT READ OUTSIDE THE REPOSITORY, and whether their surface moved")
    print(f"  the gate carries {len(gate_guards())} guards\n")
    for label, token, now, was, moved, g in rows:
        state = "NO BASELINE" if was is None else ("MOVED" if moved else "unchanged")
        print(f"    {label:18s} token={token:34s} {state}")
        print(f"      digest {was or '-'} -> {now}; {len(g)} guard(s) name it")
        for x in g[:6]:
            print(f"        {x}")
        if len(g) > 6:
            print(f"        ... and {len(g) - 6} more")
    print(f"\n  guards the ladder should ADD this run: {len(add)}")
    for x in sorted(add):
        print(f"    {x}")
    if a.record:
        SIDECAR.parent.mkdir(parents=True, exist_ok=True)
        SIDECAR.write_text(json.dumps({r[0]: r[2] for r in rows}, indent=1) + "\n",
                           encoding="utf-8")
        print(f"\n  recorded {len(rows)} digest(s) to {SIDECAR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
