#!/usr/bin/env python3
"""MUTATIONS FOR THE DOMAIN-DERIVED CRITICAL CUT -- does its guard bite?

Reverts each part of the 2026-11-26 replacement of the frozen 0.7 cut and
requires `bench/tests/test_the_cut_is_the_domains_not_a_constant_2026-11-26.py`
to go RED.

HYPOTHESIS: every reversion turns it red.
FALSIFIED BY: any reversion leaving it green, which names an uncovered branch.
WHY NOT ONE CONTEXT: 1 script, not a fan-out. The header is here because the
anchors are DERIVED from the live files and the script states its own claim.

★ IT RESTORES WHAT IT FOUND, in a `finally`.

★ THE SHARPEST MUTATION IS THE 3rd. Making `is_critical` return False instead of
None for a domain with no scale is the VACUOUS CONVERGENCE this project has
already measured -- a run that counts 0 criticals and reports success having
decided nothing. If that one does not turn the guard red, the guard is worthless.
"""
import pathlib, subprocess, sys


def main() -> int:
    """The body, moved here 2026-11-30 so IMPORTING this file does
    nothing. It ran at module level, so an import sweep executed a
    mutation harness -- writing to its own subject and launching pytest.
    """
    REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
    GUARD = "bench/tests/test_the_cut_is_the_domains_not_a_constant_2026-11-26.py"
    OG = REPO / "bench/ordinal_gate.py"
    RUN = REPO / "bench/reference_runner_v3.py"
    EV = REPO / "bench/evidence.py"

    MUTS = [
     ("the runner goes back to a frozen literal", RUN,
      "CRITICAL_SEVERITY_THRESHOLD = _derive_critical_cut()",
      "CRITICAL_SEVERITY_THRESHOLD = 0.7"),
     ("the evidence ledger goes back to a frozen literal", EV,
      "LEDGER_CRITICAL_SEVERITY = _derived_critical_cut()",
      "LEDGER_CRITICAL_SEVERITY = 0.7"),
     ("★ a no-scale domain reports NOT CRITICAL instead of UNDECIDED -- the "
      "vacuous-convergence failure", OG,
      "    if cut is None:\n        return None, prov",
      "    if cut is None:\n        return False, prov"),
     ("an inverted scale is read as higher-is-worse", OG,
      "    cut = (idx + 1) / len(levels)",
      "    cut = (len(levels) - idx) / len(levels)"),
     ("the numeric-bound route is dropped, so CVSS falls back to a band position", OG,
      "    if bounds[idx] is not None and any(b is not None for b in bounds):",
      "    if False:"),
     ("the ordinal route is dropped, so a scale with no numeric bands gets no cut", OG,
      "    cut = (idx + 1) / len(levels)\n    return cut, (f\"{domain}: {scale}, critical level {named!r} is position \"",
      "    return None, (f\"{domain}: {scale}, critical level {named!r} is position \""),
     ("the level matcher accepts any label, so the cut lands on the wrong band", OG,
      "    idx = next((i for i, lab in enumerate(levels) if _matches(lab, named)), None)",
      "    idx = next((i for i, lab in enumerate(levels)), None)"),
     ("a missing severity is treated as 0 rather than undecidable", OG,
      "    if severity is None:\n        return None, (f\"{prov} BUT the finding carries no severity at all, so \"",
      "    if False:\n        return None, (f\"{prov} BUT the finding carries no severity at all, so \""),
     ("the provenance is dropped, so the number is indistinguishable from a constant", RUN,
      "CRITICAL_SEVERITY_PROVENANCE = _derive_critical_provenance()",
      'CRITICAL_SEVERITY_PROVENANCE = ""'),
    ]


    def run():
        r = subprocess.run([sys.executable, "-m", "pytest", GUARD, "-q", "--no-header"],
                           cwd=REPO, capture_output=True, text=True, timeout=900)
        tail = (r.stdout + r.stderr).strip().splitlines()
        return r.returncode, (tail[-1] if tail else "")


    rc, line = run()
    print(f"BASELINE: exit {rc}   {line}")
    if rc != 0:
        raise SystemExit("baseline must be GREEN before mutating")
    print()
    red = 0
    for name, path, old, new in MUTS:
        src = path.read_text()
        if src.count(old) != 1:
            print(f"  [ANCHOR MISS {src.count(old)}] {name}")
            continue
        try:
            path.write_text(src.replace(old, new))
            rc, line = run()
        finally:
            path.write_text(src)
        red += rc != 0
        print(f"  [{'RED' if rc else 'STILL GREEN -- NOT COVERED'}] {name}")
        if rc:
            print(f"        {line}")
    print()
    print(f"{red} of {len(MUTS)} mutations turn the guard RED.")
    rc, line = run()
    print(f"RESTORED: exit {rc}   {line}")

    return 0


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, answered before main() runs. The sys.path
    # insert built from __file__ precedes the import in the same try, which is
    # what makes the call reachable under `python3 -m`.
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
