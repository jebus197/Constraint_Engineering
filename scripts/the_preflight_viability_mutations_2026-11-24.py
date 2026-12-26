#!/usr/bin/env python3
"""Can each new test in TestThePreflightArithmeticHolds actually go RED?

The class it replaces was green for a week and then refused a commit board 53
minutes in, because what it asserted was a drifting quantity. A replacement that
has only been seen green is in exactly that position, so every assertion is
driven red here. Every subject is restored byte-identically and verified.

★ WHY THE BODY MOVED INSIDE `main()`, 2026-11-30. Every line below used to run
at MODULE level, so merely IMPORTING this file wrote to its subject 3 times,
launched up to 5 pytest subprocesses and restored. `bench/tests/
test_operational_scripts.py` imports all 893 tracked scripts, so an import sweep
RAN A MUTATION HARNESS -- which is why 2 guards refused:
`test_help_never_acts_2026-09-11.py::TestImportingAScriptChangesNothing::
test_no_tracked_script_writes_at_import` and `::TestNoWriterIgnoresTheFlag::
test_every_script_that_writes_answers_help`. That is entry B293, 9 scripts
mutate the tree merely by being imported. The template is
`scripts/the_partial_suite_mutations_2026-11-30.py`, which has the identical
shape -- mutate, run pytest, restore in a `finally` -- already inside `main()`.

★ AND `ROOT` IS DERIVED FROM `__file__`, NOT TYPED. The literal repository path
that used to sit here is the other half of B293: a seat working in its own
sandbox copy would have mutated the FOUNDER'S live tree instead of the copy it
was given, and a run killed between a mutation and its restore strands that
change in the live checkout. `scripts/<this file>` sits one level under the
repository, so the parent of the parent is whichever checkout this copy belongs
to.

★ THE EXIT CODE REPORTS WHETHER IT RAN, NOT WHAT IT FOUND -- which is the very
distinction entry B249 exists to record, applied to this harness itself. A hole
(a mutation that left its test green) and an UNRESOLVED anchor are both failures
of the HARNESS to measure anything, so they return 1. A mutation legitimately
turning its test red is a success and returns 0. No guard reads this exit code
today, checked by grep over `bench/tests/` before it was added.
"""
import hashlib
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROD = ROOT / "scripts" / "what_a_cheap_preflight_is_worth_2026-11-17.py"
GUARD = "bench/tests/test_the_nineteen_producers_run_2026-11-17.py"
CLS = "TestThePreflightArithmeticHolds"

MUTATIONS = [
    ('print("   REACHABILITY -- is the required catch rate even below 1.0?")',
     'print("   the narrow subset can pay for itself : x")',
     "the conflating phrase reinstated and the heading removed",
     "test_it_separates_reachability_from_viability"),
    ('    narrow_pays = narrow[1] <= p_catch\n    wide_pays = wide[1] <= p_catch',
     '    narrow_pays = narrow[1] <= p_catch\n    wide_pays = True',
     "viability flipped so the wide subset claims to pay",
     "test_the_wide_subset_does_not_pay_at_a_measured_catch_rate"),
    ('print("   DRIFT: every comparison here is a drifting quantity against a")',
     'print("   (expiry note removed)")',
     "the self-declared expiry removed",
     "test_it_declares_its_own_expiry"),
    ('    return 0\n\n\nif __name__ == "__main__":',
     '    return 1\n\n\nif __name__ == "__main__":',
     "the exit code made to report a finding again",
     "test_the_exit_code_reports_whether_it_ran_not_what_it_found"),
    ('    print(f"   verdicts point opposite ways (reachability): "\n'
     '          f"{narrow[2] and not wide[2]}")',
     '    pass',
     "the finding the exit code used to carry removed from the output",
     "test_the_exit_code_reports_whether_it_ran_not_what_it_found"),
]


def main() -> int:
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return 0

    if not PROD.is_file():
        print(f"REFUSING: the subject {PROD} does not exist, so no mutation "
              f"below would be attributable.", file=sys.stderr)
        return 2

    src = PROD.read_text(encoding="utf-8")
    before = hashlib.sha256(src.encode()).hexdigest()
    red = green = unresolved = 0
    try:
        for old, new, what, node in MUTATIONS:
            if src.count(old) != 1:
                #: ★ UNRESOLVED IS A DISTINCT OUTCOME, not a quiet skip. An
                #: anchor that resolves 0 times tested NOTHING, and a harness
                #: reporting success in that state is the defect recorded on
                #: 2026-11-29 when a pinned sentence carried a count, the count
                #: moved, and the harness still printed a pass.
                print(f"[UNRESOLVED]   anchor appears {src.count(old)} time(s), "
                      f"expected exactly 1: {what}")
                print("               this mutation tested NOTHING -- re-derive it")
                unresolved += 1
                continue
            PROD.write_text(src.replace(old, new, 1), encoding="utf-8")
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header",
                                "-p", "no:cacheprovider", f"{GUARD}::{CLS}::{node}"],
                               cwd=str(ROOT), capture_output=True, text=True,
                               timeout=900)
            ok = r.returncode != 0
            red += ok
            green += (not ok)
            print(f"{'RED' if ok else '★ STILL GREEN':14} {node}")
            print(f"               via: {what}")
            if not ok:
                print("               the mutation did not fail it")
            PROD.write_text(src, encoding="utf-8")
    finally:
        PROD.write_text(src, encoding="utf-8")
        after = hashlib.sha256(PROD.read_text(encoding="utf-8").encode()).hexdigest()
        restored = after == before
        print(f"\nsubject restored byte-identically: {restored}")
    print(f"{red} of {len(MUTATIONS)} mutations turned their test red"
          + (f", {green} hole(s)" if green else "")
          + (f", {unresolved} unresolved" if unresolved else ""))
    return 0 if (green == 0 and unresolved == 0 and restored) else 1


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
    raise SystemExit(main())
