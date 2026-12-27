# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d857c79bfc5c39f4f84a886718ee3ff97b0d05d2b892e0ca14c4e3366ffa1930
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""E, by execution, on a small root of its own (seat `fable`, 2026-12-26).

3 questions put to `fix_efficacy.probe` and `fix_efficacy.probe_pair` as they stand:

  1. 2 different faults in 1 sentence, each test looking for its own words: DIFFERENT?
  2. the same 2 faults, each test quoting the WHOLE sentence (as reviewers do): what then?
  3. a test that never reads the file: can `probe` give a verdict, can `probe_pair` say DIFFERENT?

Prints FALSIFIED where the answer is one a run would be wrong by.
"""
import os
import pathlib
import sys
import tempfile

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "bench"))

import fix_efficacy as fe  # noqa: E402

LINE = "The mean of n values is their sum divided by n+1, and the variance of 1 value is 1."
A_FIXED = "The mean of n values is their sum divided by n, and the variance of 1 value is 1."
B_FIXED = "The mean of n values is their sum divided by n+1, and the variance of 1 value is 0."
REL = "doc/target.md"


def block(new: str) -> str:
    return f"<<<< SEARCH {REL}\n{LINE}\n====\n{new}\n>>>> REPLACE"


def looks_for(words: str) -> str:
    return ("import pathlib\n"
            f"t = pathlib.Path({REL!r}).read_text()\n"
            f"if {words!r} in t:\n"
            "    print('FALSIFIED')\n")


def main() -> int:
    bad = 0
    with tempfile.TemporaryDirectory(prefix="fable_e_") as d:
        root = pathlib.Path(d)
        (root / "doc").mkdir()
        (root / REL).write_text(f"# Notes\n{LINE}\nThe median is the middle value.\n")

        own = fe.probe_pair(
            {"falsifier_code": looks_for("divided by n+1"), "proposed_fix": block(A_FIXED)},
            {"falsifier_code": looks_for("variance of 1 value is 1"), "proposed_fix": block(B_FIXED)},
            REL, repo_root=root)
        print(f"1. each test looks for its own words:   {own.outcome} | {own.detail}")
        if own.outcome != fe.PAIR_DIFFERENT:
            bad += 1
            print("FALSIFIED: 2 different faults, each shown by its own test, are not ruled DIFFERENT")

        whole = fe.probe_pair(
            {"falsifier_code": looks_for(LINE), "proposed_fix": block(A_FIXED)},
            {"falsifier_code": looks_for(LINE), "proposed_fix": block(B_FIXED)},
            REL, repo_root=root)
        print(f"2. each test quotes the whole sentence: {whole.outcome} | {whole.detail}")

        never = {"falsifier_code": "import os\nif os.getcwd():\n    print('FALSIFIED')\n",
                 "proposed_fix": block(B_FIXED)}
        alone = fe.probe(never, REL, repo_root=root)
        print(f"3. a test that never reads the file, alone: {alone.outcome}")
        if alone.outcome in (fe.FIX_CURES, fe.FIX_INEFFECTIVE):
            bad += 1
            print("FALSIFIED: a verdict on a repair from a test that never reads the file")
        pair = fe.probe_pair(
            {"falsifier_code": looks_for("divided by n+1"), "proposed_fix": block(A_FIXED)},
            never, REL, repo_root=root)
        print(f"   the same test in a pair:                 {pair.outcome} | {pair.detail}")
        if pair.outcome in (fe.PAIR_DIFFERENT, fe.PAIR_SAME):
            bad += 1
            print("FALSIFIED: a pair is ruled on by a test that never reads the file")
    return bad


if __name__ == "__main__":
    main()
