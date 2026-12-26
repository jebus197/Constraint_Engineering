#!/usr/bin/env python3
"""Put a section heading on its own line so the pointers behind it register.

DESTINATION `scripts/`. Entry B240, 2026-11-24.

THE DEFECT. The memory index scanner registers a pointer only when its LINE
begins with `- `. 1 line in `MEMORY.md` begins with the section heading
`**MY INSTRUMENTS ARE THE WEAK POINT.**` and carries 54 pointers behind it after
`·` separators, so none of the 54 registers: 54 of 159 pointers orphaned,
0.339623, Wilson [0.270570, 0.416242]. They name 54 distinct memory files, every
one unrecallable through the index.

THE FILE ALREADY CARRIES THE CORRECT SHAPE TWICE, which is why this is a defect
and not a style question: `**HIS RESOURCES ARE FIXED.**` and
`**WRITING FOR HIM AND FOR A THIRD PARTY.**` each sit on their own line with a
`- `-prefixed pointer line beneath. This script makes the third match them.

VERIFIED BEFORE WRITING, both conditions that could make the repair worse than
the defect: 0 of the 54 pointers name a file absent from disk, and 0 of the 54
exceed the 150-character one-line rule once they sit on an entry line.

IT REFUSES rather than guessing: the heading must be found exactly once, at the
start of a line that is not already an entry line, and the rewrite must preserve
every pointer. Nothing is written without --apply.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

HEADING = "**MY INSTRUMENTS ARE THE WEAK POINT.**"
LINK = re.compile(r"\[[^\]]+\]\([^)]+\.md\)")
ONE_LINE = 150


def index_path() -> pathlib.Path:
    return (pathlib.Path.home() / ".claude" / "projects"
            / "-Users-georgejackson-Developer-Projects" / "memory" / "MEMORY.md")


def plan(lines: "list[str]") -> "tuple[int, str, str]":
    hits = [i for i, l in enumerate(lines) if l.startswith(HEADING)]
    if len(hits) != 1:
        raise SystemExit(f"ABORT: the heading starts {len(hits)} line(s), expected 1")
    i = hits[0]
    if lines[i].startswith("- "):
        raise SystemExit("ABORT: that line already registers; nothing to do")
    rest = lines[i][len(HEADING):].lstrip()
    rest = re.sub(r"^·\s*", "", rest).strip()
    if not rest:
        raise SystemExit("ABORT: the heading carries no pointers; nothing to split")
    return i, HEADING, "- " + rest


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--path", default=None, help="operate on a COPY instead")
    a = ap.parse_args()
    p = pathlib.Path(a.path) if a.path else index_path()
    lines = p.read_text(encoding="utf-8").split("\n")

    before_total = sum(len(LINK.findall(l)) for l in lines)
    before_reg = sum(len(LINK.findall(l)) for l in lines if l.startswith("- "))
    i, head, entry = plan(lines)
    moved = len(LINK.findall(entry))

    after = lines[:i] + [head, entry] + lines[i + 1:]
    after_total = sum(len(LINK.findall(l)) for l in after)
    after_reg = sum(len(LINK.findall(l)) for l in after if l.startswith("- "))
    parts = [x.strip() for x in re.split(r"\s+·\s+", entry[2:]) if x.strip()]
    over = [len(x) for x in parts if len(x) > ONE_LINE]

    print(f"  line {i+1}: heading + {moved} pointer(s) -> 2 lines")
    print(f"  pointers total  : {before_total} -> {after_total} "
          f"({'PRESERVED' if before_total == after_total else 'LOST SOME'})")
    print(f"  pointers registered: {before_reg} -> {after_reg} (+{after_reg - before_reg})")
    print(f"  entries over the {ONE_LINE}-character rule after the split: {len(over)}")
    if before_total != after_total:
        raise SystemExit("ABORT: the rewrite changed the pointer count")
    if over:
        raise SystemExit(f"ABORT: {len(over)} entry/entries would breach the one-line rule")
    if not a.apply:
        print("  DRY RUN: nothing written. Re-run with --apply.")
        return 0
    p.write_text("\n".join(after), encoding="utf-8")
    print(f"  wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
