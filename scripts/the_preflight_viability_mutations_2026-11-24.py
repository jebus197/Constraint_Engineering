#!/usr/bin/env python3
"""Can each new test in TestThePreflightArithmeticHolds actually go RED?

The class it replaces was green for a week and then refused a commit board 53
minutes in, because what it asserted was a drifting quantity. A replacement that
has only been seen green is in exactly that position, so every assertion is
driven red here. Every subject is restored byte-identically and verified.
"""
import hashlib
import pathlib
import subprocess
import sys

ROOT = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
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

src = PROD.read_text(encoding="utf-8")
before = hashlib.sha256(src.encode()).hexdigest()
red = 0
try:
    for old, new, what, node in MUTATIONS:
        if src.count(old) != 1:
            print(f"SKIP   anchor appears {src.count(old)} time(s): {what}")
            continue
        PROD.write_text(src.replace(old, new, 1), encoding="utf-8")
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header",
                            "-p", "no:cacheprovider", f"{GUARD}::{CLS}::{node}"],
                           cwd=str(ROOT), capture_output=True, text=True, timeout=900)
        ok = r.returncode != 0
        red += ok
        print(f"{'RED' if ok else '★ STILL GREEN':14} {node}")
        print(f"               via: {what}")
        if not ok:
            print("               the mutation did not fail it")
        PROD.write_text(src, encoding="utf-8")
finally:
    PROD.write_text(src, encoding="utf-8")
    after = hashlib.sha256(PROD.read_text(encoding="utf-8").encode()).hexdigest()
    print(f"\nsubject restored byte-identically: {after == before}")
print(f"{red} of {len(MUTATIONS)} mutations turned their test red")
