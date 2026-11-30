#!/usr/bin/env python3
"""Does the B281 guard actually bite? Revert each piece of the fix and look.

A fix nobody has tried to break is a hypothesis. This reverses each of the 8
decisions the effect record and its detector are made of, runs the guards, and
reports which went RED. A mutation that stays GREEN names a claim no test
reaches.

IT RESTORES WHAT IT FOUND, not a fresh checkout. `git checkout --` once ate the
subject of an analysis in this project (`a_harness_must_restore_what_it_found`),
so every file's bytes are captured before the first mutation and written back in
a `finally`, including on Ctrl-C.

ANCHORS ARE DERIVED FROM THE SUBJECT, never typed from memory: each mutation
asserts its anchor appears exactly once in the live file and ABORTS the whole
run otherwise, so a silently-missed substitution cannot be reported as a green
mutation (`a_mutation_harness_must_derive_its_anchors` -- 2 of 5 misses there
were the probe, not the subject).
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RUNNER = REPO / "bench" / "reference_runner_v3.py"
DETECT = REPO / "bench" / "runner_mode_detection.py"
CLASSIFIER = REPO / "scripts" / "which_runner_modes_are_declared_2026-10-18.py"

GUARD = "bench/tests/test_the_domain_cut_has_an_effect_record_2026-11-27.py"
RECONCILE = "bench/tests/test_a_declared_mode_is_reconciled_2026-10-18.py"
B279 = "bench/tests/test_the_domain_cut_enforcement_can_be_turned_on_2026-11-26.py"

#: (label, file, old, new, tests to run)
MUTATIONS = [
    ("the detector believes the restated flag", DETECT,
     '    rec = _effects(report).get("domain_cut_enforced")\n'
     '    if not isinstance(rec, dict) or rec.get("error"):\n',
     '    rec = _effects(report).get("domain_cut_enforced")\n'
     '    if report.get("critical_severity_domain_cut_enforced") is not None:\n'
     '        return bool(report["critical_severity_domain_cut_enforced"])\n'
     '    if not isinstance(rec, dict) or rec.get("error"):\n',
     [GUARD]),

    ("coincident cuts answer False instead of UNDECIDABLE", DETECT,
     "    if dom == dflt:\n        return None\n",
     "    if dom == dflt:\n        return live == dom\n",
     [GUARD]),

    ("a recorded error is read as a measurement", DETECT,
     '    if not isinstance(rec, dict) or rec.get("error"):\n',
     '    if not isinstance(rec, dict):\n',
     [GUARD]),

    ("the straddle predicate becomes a single-cut test", RUNNER,
     "        if (sev >= a_cut) != (sev >= b_cut):\n",
     "        if sev >= a_cut:\n",
     [GUARD]),

    # ★ THIS REPLACED A MUTATION THAT STAYED GREEN AND WAS RIGHT TO. The 1st
    # version removed a `sorted()` call that normalised the 2 cuts, and every
    # test passed -- because the straddle predicate is SYMMETRIC in its cuts, so
    # the sort could not change any output. z3 returns UNSAT for an asymmetry
    # counterexample and for a sorted-against-raw counterexample, and 4,913
    # exact-rational triples disagree 0 times. The sort was removed as a proved
    # inert addition rather than guarded. What IS load-bearing at that line is
    # the BOUNDARY: `>=` makes the straddle set the half-open [lo, hi), and `>`
    # would shift it to (lo, hi].
    ("the straddle boundary flips from half-open to half-closed", RUNNER,
     "        if (sev >= a_cut) != (sev >= b_cut):\n",
     "        if (sev > a_cut) != (sev > b_cut):\n",
     [GUARD]),

    ("the effect READS the asserted number instead of calling", RUNNER,
     "            sev = float(effective_severity(e))\n",
     '            sev = float(e.get("severity"))\n',
     [GUARD]),

    ("an unscorable entry counts as a severity of zero", RUNNER,
     "        except Exception:                                          # noqa: BLE001\n"
     "            continue\n"
     "        scored += 1\n",
     "        except Exception:                                          # noqa: BLE001\n"
     "            sev = 0.0\n"
     "        scored += 1\n",
     [GUARD]),

    ("the mode is downgraded to CIRCULAR", DETECT,
     '         "comparison",\n         artefact="mode_effects", soundness=SOUND),\n)\n',
     '         "comparison",\n         artefact="mode_effects", soundness=CIRCULAR),\n)\n',
     [GUARD, RECONCILE]),

    ("the MODE judgement is dropped to CHOICE", CLASSIFIER,
     '    "domain_cut_enforced": (\n        "MODE",',
     '    "domain_cut_enforced": (\n        "CHOICE",',
     [RECONCILE]),
]


def run(tests) -> tuple[bool, str]:
    r = subprocess.run([sys.executable, "-m", "pytest", *tests, "-q",
                        "-p", "no:cacheprovider", "--timeout", "300"],
                       cwd=REPO, capture_output=True, text=True, timeout=1200)
    return r.returncode == 0, (r.stdout or "").strip().splitlines()[-1:] and \
        (r.stdout or "").strip().splitlines()[-1] or "(no output)"


def main() -> int:
    originals = {p: p.read_text() for p in (RUNNER, DETECT, CLASSIFIER)}
    results = []
    try:
        ok, line = run([GUARD, RECONCILE, B279])
        print(f"BASELINE  {'green' if ok else 'RED'}  {line}")
        if not ok:
            print("REFUSED: the baseline is not green, so a red mutation would "
                  "prove nothing (a_falsifier_on_a_satisfied_precondition_"
                  "proves_nothing)")
            return 2

        for label, path, old, new, tests in MUTATIONS:
            src = originals[path]
            n = src.count(old)
            if n != 1:
                print(f"ABORT: anchor for {label!r} matched {n} times in "
                      f"{path.name}, expected 1. The harness is wrong, not the "
                      f"subject -- nothing further is reported.")
                return 3
            path.write_text(src.replace(old, new, 1))
            try:
                ok, line = run(tests)
            finally:
                path.write_text(src)
            results.append((label, ok, line))
            print(f"  {'GREEN -- UNGUARDED' if ok else 'red'}  {label}")
            if ok:
                print(f"      {line}")
    finally:
        for p, text in originals.items():
            p.write_text(text)
        print("\nrestored: " + ", ".join(sorted(p.name for p in originals)))

    red = sum(1 for _, ok, _ in results if not ok)
    print(f"\n{red} of {len(results)} mutations RED")
    unguarded = [lbl for lbl, ok, _ in results if ok]
    if unguarded:
        print("UNGUARDED claims (a test must be added or the claim dropped):")
        for lbl in unguarded:
            print(f"  - {lbl}")
        return 1
    print("every reversal is caught by an executing test")
    return 0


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
    sys.exit(main())
