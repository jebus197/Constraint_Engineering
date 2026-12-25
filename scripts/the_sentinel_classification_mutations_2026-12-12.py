#!/usr/bin/env python3
"""P-PASS for F10: revert each half of the sentinel repair and watch the guard.

MATERIAL-IMPACT: DIRECTED -- fix list item F10, his instruction 2026-12-12.

A fix that has not been tried against failure is a hypothesis. Each mutation
below reverts ONE property of the repair in a COPY of the tree and runs the
guard; a mutation that leaves the guard green is a hole in the guard, not a
licence for the mutation.

★ THIS HARNESS DOUBLES AS THE COMPOSABILITY MEASUREMENT his standard requires.
Mutation 1 is "half 2 alone" -- `_bases_of` repaired, `classify_path` reverted --
and mutation 3 is "half 1 alone" -- `classify_path` repaired, `_bases_of`
reverted. If BOTH turn the guard red, neither half is sufficient on its own and
the composition dominates each part on a named property: mutation 1 leaves 4 of
the 5 FFAFP steps undemanded, and mutation 3 leaves the re-armed FOLLOW demand
unsatisfiable by any genuine scan, which is the 2026-11-26 loop.

★ THE ANCHORS ARE DERIVED FROM THE LIVE SOURCE, never re-typed: a mutation whose
anchor has drifted raises rather than silently passing. This project has had the
same anchor break 3 times.

Usage:  python3 scripts/the_sentinel_classification_mutations_2026-12-12.py
Exit 0 only when every mutation turns the guard RED.
"""
from __future__ import annotations

import argparse
import os
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]

#: ★ A RECURSION FUSE, AND IT IS NOT HYPOTHETICAL (2026-12-12).
#: This harness runs the guard file, and that guard file now REACHES this
#: harness (F15 requires every new producer to be reached by a test). Before
#: argparse existed, `--help` fell through to `main()`, so pytest ran the
#: harness, which ran pytest, which ran the harness: measured at 5 minutes and
#: 12+ interleaved processes on an 8 GiB machine, and because each instance
#: captures its OWN "original" of the subject, the interleaving LEFT
#: hooks/ffafp_audit.py MUTATED -- `classify_path`'s sentinel branch was still
#: `if False` when the chain was killed. Argparse closes the `--help` route;
#: this fuse closes every other one, including a future test that calls main().
#: It is also a CONCURRENCY guard: 2 instances mutating 1 file in place cannot
#: both restore it.
RECURSION_FUSE = "CDSFL_F10_SENTINEL_MUTATIONS_RUNNING"
HOOK_REL = "hooks/ffafp_audit.py"
GUARD_REL = "bench/tests/test_an_anchor_string_is_not_a_write_target_2026-11-26.py"


def _live(path_rel: str) -> str:
    return (REPO / path_rel).read_text(encoding="utf-8")


def _anchor(src: str, pattern: str, label: str) -> str:
    """The single live line matching `pattern`, or a loud failure."""
    hits = [ln for ln in src.splitlines() if re.search(pattern, ln)]
    if len(hits) != 1:
        raise SystemExit(
            f"ANCHOR {label} matched {len(hits)} lines, expected 1 -- the "
            f"subject has drifted and this harness must be re-derived: {hits[:3]}")
    return hits[0]


def _block(src: str, pattern: str, label: str, lines: int = 2) -> str:
    """The single live `lines`-line block whose FIRST line matches `pattern`.

    A bare line anchor was not enough: `return "code"` occurs twice in
    `classify_path`, and the harness said so rather than mutating the wrong
    one -- which is the derived anchor doing its job.
    """
    ls = src.splitlines()
    idx = [i for i, ln in enumerate(ls) if re.search(pattern, ln)]
    if len(idx) != 1:
        raise SystemExit(
            f"BLOCK {label} matched {len(idx)} starts, expected 1: {idx[:3]}")
    i = idx[0]
    blk = "\n".join(ls[i:i + lines])
    if src.count(blk) != 1:
        raise SystemExit(
            f"BLOCK {label} is not unique in the source ({src.count(blk)} "
            "occurrences) -- widen it")
    return blk


def mutations(src: str) -> list[tuple[str, str, str]]:
    """(label, old, new) triples, every `old` lifted from the live source."""
    a_classify = _block(src, r"^    if is_mutation_sentinel\(p\):$",
                        "classify_path sentinel branch", lines=2)
    a_bases = _anchor(src, r"^        if is_mutation_sentinel\(path\):$", "_bases_of guard")
    a_set = _anchor(src, r"^    MUTATION_SENTINELS = frozenset|^MUTATION_SENTINELS = frozenset",
                    "sentinel set")
    a_pred = _anchor(src, r"^    return \(path or \"\"\)\.strip\(\) in MUTATION_SENTINELS$",
                     "predicate body")
    return [
        # 1. HALF 2 ALONE: _bases_of repaired, classify_path reverted.
        ("half-2-alone: classify_path gives the sentinel the permissive verdict",
         a_classify,
         a_classify.splitlines()[0] + "\n" + '        return "other"'),
        # 2. the branch removed outright.
        ("classify_path's sentinel branch deleted",
         a_classify,
         "    if False:  # mutation\n" + '        return "other"'),
        # 3. HALF 1 ALONE: classify_path repaired, _bases_of reverted to 1 sentinel.
        ("half-1-alone: _bases_of special-cases only <in-place> again",
         a_bases,
         '        if path == "<in-place>":'),
        # 4. _bases_of check removed outright.
        ("_bases_of's sentinel branch deleted",
         a_bases,
         "        if False:  # mutation"),
        # 5. the predicate always says no.
        ("is_mutation_sentinel always False", a_pred, "    return False"),
        # 6. one sentinel dropped from the set.
        ("the sentinel set loses <heredoc-write>",
         a_set, 'MUTATION_SENTINELS = frozenset({SENTINEL_INPLACE})'),
        # 7. the predicate guesses from SHAPE instead of membership.
        ("is_mutation_sentinel guesses from the angle-bracket shape", a_pred,
         '    _q = (path or "").strip()\n'
         '    return _q.startswith("<") and _q.endswith(">")'),
    ]


def run_guard() -> tuple[int, str]:
    env = dict(os.environ)
    env[RECURSION_FUSE] = "1"               # the child cannot re-enter main()
    p = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", GUARD_REL],
        cwd=str(REPO), capture_output=True, text=True, env=env)
    return p.returncode, (p.stdout + p.stderr)[-1500:]


def main(argv=None) -> int:
    """Mutate IN PLACE and restore in a `finally`, asserted byte-for-byte.

    ★ WHY NOT A TREE COPY, which was the first version and was rejected on 2
    measured grounds. (1) `test_the_anchor_file_is_genuinely_untouched` reads a
    file at HEAD, so a copy without `.git` is RED before any mutation -- and a
    mutation result measured against a red baseline means nothing, which the
    baseline check caught. (2) `.git` is 1.2 GB, and a `copytree` of the tree also
    copied a `.env` into the scratchpad, which is a secrets file this harness has
    no business duplicating. In-place mutation is also the house pattern here
    (see scripts/the_board_ceiling_mutations_2026-12-08.py).
    """
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--list", action="store_true",
                    help="print the derived mutations and exit, applying none")
    a = ap.parse_args(argv)
    if os.environ.get(RECURSION_FUSE):
        print(f"REFUSED: {RECURSION_FUSE} is set, so this is a NESTED run. "
              "This harness mutates hooks/ffafp_audit.py in place and runs the "
              "guard that reaches it; 2 instances cannot both restore 1 file. "
              "Nothing was mutated.", file=sys.stderr)
        return 2
    # ★ ARGPARSE EXISTS SO `--help` CANNOT RUN THE HARNESS. Without it `--help`
    # fell through to a full in-place mutation sweep of hooks/ffafp_audit.py --
    # the shape this project recorded as "a script that WRITES on --help", caught
    # here by a test that timed out rather than by reading.
    src = _live(HOOK_REL)
    muts = mutations(src)
    if a.list:
        for i, (label, old, _new) in enumerate(muts, 1):
            print(f"{i}. {label}")
            print(f"     anchor resolves {src.count(old)} time(s)")
        return 0
    subject = REPO / HOOK_REL
    original = subject.read_bytes()
    print(f"subject : {subject}")
    print(f"guard   : {GUARD_REL}")
    print(f"mutations: {len(muts)}")
    print()

    rc0, out0 = run_guard()
    tail0 = out0.strip().splitlines()[-1] if out0.strip() else ""
    print(f"BASELINE: {'GREEN' if rc0 == 0 else 'RED'}  {tail0}")
    if rc0 != 0:
        print("  the guard is not green before any mutation, so no mutation "
              "result would mean anything")
        return 1
    print()

    red = unresolved = 0
    try:
        for i, (label, old, new_text) in enumerate(muts, 1):
            cur = subject.read_text(encoding="utf-8")
            n = cur.count(old)
            if n != 1:
                print(f"  {i}. [UNRESOLVED] {label}")
                print(f"       anchor resolved {n} times, expected 1 -- this "
                      f"mutation tested NOTHING")
                unresolved += 1
                continue
            subject.write_text(cur.replace(old, new_text, 1), encoding="utf-8")
            rc, out = run_guard()
            subject.write_bytes(original)
            tail = out.strip().splitlines()[-1] if out.strip() else ""
            if rc != 0:
                red += 1
                print(f"  {i}. [RED -- caught] {label}")
            else:
                print(f"  {i}. [GREEN -- HOLE] {label}")
            print(f"       {tail}")
    finally:
        subject.write_bytes(original)
        assert subject.read_bytes() == original, f"RESTORE FAILED for {subject}"
        print()
        print("  tree restored; the subject is byte-identical to before")

    final_rc, _ = run_guard()
    print()
    print(f"RESULT: {red} of {len(muts)} mutations caught, "
          f"{len(muts) - red - unresolved} hole(s), {unresolved} unresolved")
    print(f"  guard after restore: {'GREEN' if final_rc == 0 else 'RED'}")
    print()
    print("COMPOSABILITY, from mutations 1 and 3:")
    print("  mutation 1 = half 2 alone (classify_path reverted)")
    print("  mutation 3 = half 1 alone (_bases_of reverted)")
    print("  both RED  => neither half is sufficient alone and the composed")
    print("               repair dominates each part; either GREEN => the")
    print("               single fix would have done and should be preferred.")
    return 0 if (red == len(muts) and final_rc == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
