#!/usr/bin/env python3
"""Do the 3 guards written on 2026-11-24 actually bite? Revert each defect and see.

DESTINATION `scripts/`. A guard that passes without the defect present proves
nothing, which this project records as a guard needing a live defect to be
meaningful -- and separately as a mutation harness whose anchors it derives rather
than spells. So each mutation below is located by a SUBSTRING of the subject that
is asserted unique before anything is written, and the subject is restored and
checked byte-identical afterwards.

THE 3 SUBJECTS AND THEIR GUARDS:
  scripts/amend_the_split_originals_2026-11-24.py
    <- bench/tests/test_the_split_originals_amendment_binds_2026-11-24.py
  scripts/split_the_index_heading_2026-11-24.py
    <- bench/tests/test_the_index_heading_split_binds_2026-11-24.py
  scripts/which_guards_read_outside_the_repo_2026-11-24.py
    <- bench/tests/test_the_out_of_tree_ladder_binds_2026-11-24.py

IT RESTORES WHAT IT FOUND, not what it assumes. The original bytes are held and
written back in a `finally`, and the sha256 is compared -- the restore-ate-the-
subject failure this project already paid for once.

A MUTATION THAT MATCHES 0 SITES IS A NO-OP REPORTED AS A PASS, so every anchor is
required to occur exactly once and the run ABORTS otherwise rather than reporting
a green it did not earn.
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import subprocess
import sys


def _repo() -> pathlib.Path:
    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):
        for c in [start] + list(start.parents):
            if ((c / "bench").is_dir() and (c / "hooks").is_dir()
                    and (c / "scripts").is_dir()):
                return c
    raise SystemExit("ABORT: cannot locate the repository root by marker")


REPO = _repo()

#: (key, subject, guard, anchor, replacement, why)
MUTATIONS = [
    ("amend-adds-a-line",
     "scripts/amend_the_split_originals_2026-11-24.py",
     "bench/tests/test_the_split_originals_amendment_binds_2026-11-24.py",
     #: RE-ANCHORED 2026-11-24: the append site became 3 lines when the
     #: producer switched to `keepends=True` and had to preserve the line
     #: terminator. The harness ABORTED rather than skipping, which is why the
     #: anchor is derived from the subject and checked for uniqueness.
     "        lines[i] = body + amend + term",
     "        lines.insert(i + 1, amend.strip())",
     "the first draft's defect: an amendment on its own LINE puts the marker "
     "outside the 3-line window and strips 13 entries' state"),

    ("amend-skips-the-marker-check",
     "scripts/amend_the_split_originals_2026-11-24.py",
     "bench/tests/test_the_split_originals_amendment_binds_2026-11-24.py",
     'if i + 1 >= len(lines) or not lines[i + 1].startswith("<!-- task: " + orig):',
     "if False:",
     "without the marker-adjacency refusal it writes into a block it has not "
     "verified, which is how a wrong write reaches the task list"),

    ("amend-loses-idempotence",
     "scripts/amend_the_split_originals_2026-11-24.py",
     "bench/tests/test_the_split_originals_amendment_binds_2026-11-24.py",
     "if marker in lines[i]:",
     "if False:",
     "a second run then doubles every amendment"),

    ("split-drops-a-pointer",
     "scripts/split_the_index_heading_2026-11-24.py",
     "bench/tests/test_the_index_heading_split_binds_2026-11-24.py",
     'return i, HEADING, "- " + rest',
     'return i, HEADING, "- " + rest.split(" · ", 1)[-1]',
     "losing a pointer is worse than orphaning it, because an orphan is still in "
     "the file and a dropped one is gone"),

    ("amend-resolves-from-its-own-location",
     "scripts/amend_the_split_originals_2026-11-24.py",
     "bench/tests/test_the_split_originals_amendment_binds_2026-11-24.py",
     "    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):",
     "    for start in (pathlib.Path(__file__).resolve(),):",
     "THE INCIDENT OF 2026-11-24: resolving the TARGET from __file__ makes the "
     "producer untestable, so its own guard -- which chdir's into a temporary "
     "tree -- edited the live master task list on every run. 286 copies across "
     "13 entries, 22 apiece, where 13 belong"),

    ("collapse-resolves-from-its-own-location",
     "scripts/collapse_the_duplicated_amendments_2026-11-24.py",
     "bench/tests/test_the_split_originals_amendment_binds_2026-11-24.py",
     "    for start in (pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve()):",
     "    for start in (pathlib.Path(__file__).resolve(),):",
     "the repair script repeating the defect it repairs: it would collapse the "
     "live file while its guard believed it was acting on a temporary tree"),

    ("collapse-writes-on-a-dry-run",
     "scripts/collapse_the_duplicated_amendments_2026-11-24.py",
     "bench/tests/test_the_split_originals_amendment_binds_2026-11-24.py",
     '    if not apply:',
     '    if False:',
     "a dry run that writes is not a dry run, and this script's whole purpose "
     "is to edit a 2.3 MB file 13 times in place"),

    ("split-ignores-the-length-rule",
     "scripts/split_the_index_heading_2026-11-24.py",
     "bench/tests/test_the_index_heading_split_binds_2026-11-24.py",
     "    if over:",
     "    if False:",
     "an over-long entry then lands and the memory-index length check refuses the next board"),

    ("split-writes-on-a-dry-run",
     "scripts/split_the_index_heading_2026-11-24.py",
     "bench/tests/test_the_index_heading_split_binds_2026-11-24.py",
     "    if not a.apply:",
     "    if False:",
     "a dry run that writes is not a dry run"),

    ("ladder-digest-ignores-file-names",
     "scripts/which_guards_read_outside_the_repo_2026-11-24.py",
     "bench/tests/test_the_out_of_tree_ladder_binds_2026-11-24.py",
     "            h.update(str(f.relative_to(p)).encode())",
     "            pass",
     "a rename with identical bytes then leaves the digest unmoved, so a folder "
     "whose contents were reorganised reads as unchanged"),

    ("ladder-absent-path-hashes-as-empty",
     "scripts/which_guards_read_outside_the_repo_2026-11-24.py",
     "bench/tests/test_the_out_of_tree_ladder_binds_2026-11-24.py",
     '        return "ABSENT"',
     '        return h.hexdigest()[:16]',
     "an absent surface then gets a real-looking digest and its disappearance is "
     "silent"),

    ("ladder-token-matches-anything",
     "scripts/which_guards_read_outside_the_repo_2026-11-24.py",
     "bench/tests/test_the_out_of_tree_ladder_binds_2026-11-24.py",
     "        if p.is_file() and token in p.read_text(encoding=\"utf-8\", errors=\"replace\"):",
     "        if p.is_file():",
     "every guard then matches every token and the ladder becomes the whole gate"),
]


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def run_guard(guard: str) -> "tuple[bool, str]":
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x",
                        "-p", "no:cacheprovider", guard],
                       cwd=REPO, capture_output=True, text=True, timeout=900)
    return r.returncode == 0, (r.stdout + r.stderr).strip().split("\n")[-1][:110]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--list", action="store_true", help="name the mutations and exit")
    ap.add_argument("--only", default=None, help="run 1 mutation by key")
    a = ap.parse_args()

    if a.list:
        for key, subj, guard, anchor, _rep, why in MUTATIONS:
            print(f"  {key}")
            print(f"    subject {subj}")
            print(f"    guard   {guard}")
            print(f"    why     {why}")
        print(f"\n  {len(MUTATIONS)} mutation(s). Nothing was written.")
        return 0

    # Anchors are checked for uniqueness BEFORE anything is written.
    bad = []
    for key, subj, _g, anchor, _rep, _w in MUTATIONS:
        p = REPO / subj
        if not p.is_file():
            bad.append(f"{key}: subject missing {subj}")
            continue
        n = p.read_text(encoding="utf-8").count(anchor)
        if n != 1:
            bad.append(f"{key}: anchor occurs {n} time(s), expected 1")
    if bad:
        print("  ABORT: anchors do not locate exactly 1 site each:")
        for b in bad:
            print(f"    {b}")
        return 2

    rows = MUTATIONS if a.only is None else [m for m in MUTATIONS if m[0] == a.only]
    if not rows:
        raise SystemExit(f"ABORT: no mutation named {a.only!r}")

    print("  BASELINE: each guard must be GREEN before its defect is reverted\n")
    baselines = {}
    for guard in sorted({m[2] for m in rows}):
        ok, tail = run_guard(guard)
        baselines[guard] = ok
        print(f"    {'GREEN' if ok else 'RED  '}  {guard}")
        print(f"           {tail}")
        if not ok:
            print("    ABORT: a red baseline makes every mutation meaningless")
            return 2

    print("\n  MUTATIONS: each must turn its guard RED\n")
    red = 0
    for key, subj, guard, anchor, rep, why in rows:
        p = REPO / subj
        original = p.read_bytes()
        before = sha(p)
        try:
            p.write_text(p.read_text(encoding="utf-8").replace(anchor, rep, 1),
                         encoding="utf-8")
            ok, tail = run_guard(guard)
        finally:
            p.write_bytes(original)
            assert sha(p) == before, f"{key}: the subject was not restored byte-identically"
        red += 0 if ok else 1
        print(f"    {'RED  ' if not ok else 'GREEN'}  {key}")
        print(f"           {why}")
        print(f"           {tail}")
        if ok:
            print("           ★ THE GUARD DID NOT NOTICE; it does not test this property")

    print(f"\n  {red} of {len(rows)} mutation(s) turned their guard RED")
    print(f"  every subject restored byte-identically: True")
    return 0 if red == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
