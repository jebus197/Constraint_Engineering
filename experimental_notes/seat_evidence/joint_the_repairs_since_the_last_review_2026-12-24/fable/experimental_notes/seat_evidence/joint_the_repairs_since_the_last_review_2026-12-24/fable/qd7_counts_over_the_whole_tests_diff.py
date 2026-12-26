# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3598b73800b91bef8608d01883017c05bcc3e65d73b0a71ee88e9a0e9601f3cf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION D, the counts. Seat `fable`, 2026-12-24. Reads 1 file and starts nothing.

Over experimental_notes/evidence/tests_changed_since_the_joint_round_2026-12-24.diff, all of it:
skip sites added and removed; `assert` lines removed and added; and the test functions whose
NAME is on a removed line and on no added line of the same file, which is what "removed
outright" can mean without reading each one. A full count, so it carries no interval.
"""
from __future__ import annotations

import collections
import pathlib
import re

DIFF = (pathlib.Path(__file__).resolve().parents[4]
        / "experimental_notes/evidence/tests_changed_since_the_joint_round_2026-12-24.diff")
SKIP = re.compile(r"pytest\.skip\(|pytest\.mark\.skip|skipif|importorskip|xfail|unittest\.skip")
ASSERT = re.compile(r"^\s*assert\b")
TEST = re.compile(r"^\s*def (test_\w+)\(")


def main() -> int:
    per = collections.defaultdict(lambda: collections.Counter())
    names = collections.defaultdict(lambda: {"-": set(), "+": set()})
    file = None
    for line in DIFF.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("+++ "):
            file = line[4:].split("\t")[0].removeprefix("b/")
            continue
        if line.startswith("--- ") or file is None or line[:1] not in "+-":
            continue
        sign, body = line[0], line[1:]
        if SKIP.search(body):
            per[file]["skip" + sign] += 1
        if ASSERT.match(body):
            per[file]["assert" + sign] += 1
        m = TEST.match(body)
        if m:
            names[file][sign].add(m.group(1))
    tot = collections.Counter()
    for c in per.values():
        tot.update(c)
    gone = {f: sorted(n["-"] - n["+"]) for f, n in names.items() if n["-"] - n["+"]}
    new = sum(len(n["+"] - n["-"]) for n in names.values())
    fewer = {f: (c["assert-"], c["assert+"]) for f, c in per.items() if c["assert-"] > c["assert+"]}
    print(f"files in the diff: {len(set(per) | set(names))} with a counted line")
    print(f"skip sites  added {tot['skip+']}  removed {tot['skip-']}")
    print(f"assert lines  removed {tot['assert-']}  added {tot['assert+']}")
    print(f"test functions whose name is gone from its file: {sum(map(len, gone.values()))} in "
          f"{len(gone)} files; names that are new: {new}")
    for f, ns in sorted(gone.items()):
        print(f"  {f.split('/')[-1][:70]:70} {len(ns)}: {', '.join(n[:48] for n in ns[:4])}{' ...' if len(ns) > 4 else ''}")
    print(f"files that now hold FEWER assert lines than they lost: {len(fewer)}")
    for f, (a, b) in sorted(fewer.items()):
        print(f"  {f.split('/')[-1][:78]:78} -{a} +{b}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
