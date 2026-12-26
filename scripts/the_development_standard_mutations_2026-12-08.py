#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED
"""P-PASS the development standard: 10 mutations, each of which MUST be caught.

MATERIAL-IMPACT: DIRECTED -- founder instruction of 2026-12-08, verbatim:
*"ensure that you fully mechanise this ... This should be considered (and
constructed as) a hard gate that all future work must go through"*. A gate whose
own contract has never been attacked is a hypothesis, not a gate.

★ WHY MUTATIONS AND NOT MORE CASES. `bench/development_standard.py:check()` can
pass for 2 reasons: because the standard is sound, or because the predicate
decides nothing. Running it on the HEALTHY tree cannot tell those apart -- this
project's recorded lesson `the_passing_input_cannot_test_a_defence`. Each
mutation below breaks exactly 1 clause of the contract and asserts that the
EXPECTED violation text appears, not merely that the count rose: a mutation
caught through the wrong clause is a vacuous pass, which is the hole that cost
3 of 28 on the board-ceiling harness earlier today.

★ THE MUTATIONS ARE APPLIED IN MEMORY, NEVER TO THE FILE. `dataclasses.replace`
on the loaded module. A harness that rewrites the file it tests can leave the
tree dirty if it dies mid-run -- the shape recorded as `a guard can write to the
live file it guards`.

★ SECOND TOOL: z3, on the contract as a logical object rather than on the code.
It asks whether the contract is VACUOUSLY SATISFIABLE -- whether a principle
could pass every clause while enforcing nothing. That is a question about the
rules, which no number of mutations settles.
"""
from __future__ import annotations

import dataclasses
import importlib.util
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent


def load():
    spec = importlib.util.spec_from_file_location(
        "devstd", REPO / "bench" / "development_standard.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["devstd"] = m
    spec.loader.exec_module(m)
    return m


def mutations(ds):
    """(name, what it breaks, mutate(module) -> None, expected substring)."""
    P = ds.PRINCIPLES
    by = {p.pid: i for i, p in enumerate(P)}

    def set_pr(m, pid, **kw):
        i = by[pid]
        lst = list(m.PRINCIPLES)
        lst[i] = dataclasses.replace(lst[i], **kw)
        m.PRINCIPLES = tuple(lst)

    return [
        ("M1 ENFORCED with no enforcement point",
         lambda m: set_pr(m, "P3", status=m.ENFORCED),
         "status ENFORCED with no enforcement point named"),
        ("M2 enforcement symbol does not exist",
         lambda m: set_pr(m, "P1", enforced_at=(
             "bench/board_budget.py::no_such_symbol",)),
         "has no attribute 'no_such_symbol'"),
        ("M3 enforcement file is not tracked",
         lambda m: set_pr(m, "P1", enforced_at=(
             "bench/not_a_real_file_2026-12-08.py::check",)),
         "is not tracked by git"),
        ("M4 shell literal absent from the hook",
         lambda m: set_pr(m, "P1", enforced_at=(
             "hooks/pre-commit::literal:NO_SUCH_ENV_VAR_XYZ",)),
         "does not contain the literal"),
        ("M5 claims an advisory rule that does not exist",
         lambda m: set_pr(m, "P2", rules=("R9",)),
         "claims unknown advisory rule 'R9'"),
        #: ★ RETARGETED 2026-12-09 FROM P4 TO P5 AND P3. P4 was promoted to
        #: ENFORCED that day, and BOTH clauses these 2 exercise fire only for
        #: PARTIAL or UNENFORCED -- so a promotion that looked like progress
        #: silently turned 2 of 12 mutations into HOLES. Found by READING the
        #: harness before trusting the promotion, which is the FOLLOW step.
        #: The victims must be principles that are still UNENFORCED.
        #: ★ RETARGETED AGAIN 2026-12-09, P5 -> P3, FOR THE SECOND TIME IN ONE
        #: DAY AND FOR THE SAME REASON. P5 was promoted to ENFORCED, and the gap
        #: clause fires only for PARTIAL or UNENFORCED, so this mutation would
        #: have become a HOLE. P3 is now the only UNENFORCED principle -- the
        #: founder deferred it on 2026-12-09 -- so a promotion of it would
        #: disarm this again. THE LESSON, written where the next editor will see
        #: it: a mutation whose victim is chosen from the live population dies
        #: when the population improves. Both M6 and M7 now target P3, and each
        #: mutation runs against a fresh module so sharing a victim is safe.
        ("M6 UNENFORCED with no gap reason",
         lambda m: set_pr(m, "P3", gap=""),
         "needs a gap reason of at least 40 characters"),
        ("M7 UNENFORCED yet names an enforcement point",
         lambda m: set_pr(m, "P3", enforced_at=(
             "bench/board_budget.py::check",)),
         "UNENFORCED but names 1 enforcement point"),
        ("M8 external enforcement symbol vanishes",
         lambda m: m.EXTERNAL_ENFORCEMENT.__setitem__(
             "R2", "hooks/material_impact_gate.py::gone_symbol"),
         "external enforcement of R2"),
        ("M9 an advisory rule is claimed by nobody",
         lambda m: [set_pr(m, "P1", rules=("R3",)),
                    set_pr(m, "P3", rules=()),
                    set_pr(m, "P4", rules=("R3",)),
                    set_pr(m, "P5", rules=())],
         "advisory rule R1 is claimed by no principle"),
        ("M10 named function exists but NO caller reaches it",
         lambda m: set_pr(m, "P1", enforced_at=(
             "bench/development_standard.py::_literal_present",)),
         "NO other tracked file calls it"),
        ("M11 entry point declared but its path is invoked by nothing",
         lambda m: set_pr(m, "P1", enforced_at=(
             "bench/development_standard.py::entrypoint",)),
         "NO other tracked file invokes its path"),
        ("M12 a name-only collision must NOT count as reached",
         lambda m: set_pr(m, "P1", enforced_at=(
             "bench/development_standard.py::status_counts",)),
         "NO other tracked file calls it"),
        #: ★ M13 to M16: THE `ENFORCED` CLAIM NEEDS EVIDENCE, 2026-12-09.
        #: Before these clauses existed, setting all 6 principles to ENFORCED
        #: and blanking every gap left `check()` returning 0 findings --
        #: measured by attacking it. The honest PARTIAL labels were the only
        #: thing between the standard and a false claim of full enforcement,
        #: and a label is not a mechanism.
        ("M13 ENFORCED with no verified_by guard at all",
         lambda m: set_pr(m, "P4", verified_by=()),
         "names no verified_by guard"),
        ("M14 ENFORCED verified by a guard that is NOT on the commit board",
         lambda m: set_pr(m, "P4", verified_by=(
             "bench/tests/test_a12_count_phrase_is_not_a_ruling_reference_2026-09-17.py",)),
         "is NOT on the commit board"),
        ("M15 ENFORCED verified by a guard no mutation harness names",
         lambda m: set_pr(m, "P4", verified_by=(
             "bench/tests/test_todays_producers_run_2026-11-21.py",)),
         "named by any committed mutation harness"),
        ("M16 ENFORCED carrying a debt with no producer",
         lambda m: set_pr(m, "P4", debt=(5, "short")),
         "a debt needs a non-negative count and a producer"),
    ]


def main() -> int:
    base = load()
    clean = base.check()
    print(f"BASELINE on the real tree: {len(clean)} violation(s)")
    for c in clean:
        print(f"   {c}")
    if clean:
        print("★ BASELINE IS NOT CLEAN -- every mutation below would 'pass' for "
              "the wrong reason. Refusing to report a catch rate.")
        return 2

    caught, holes = 0, []
    for name, mutate, expect in mutations(base):
        m = load()                      # a fresh module per mutation
        mutate(m)
        found = m.check()
        hit = [f for f in found if expect in f]
        if hit:
            caught += 1
            print(f"  CAUGHT  {name}")
            print(f"            -> {hit[0][:110]}")
        else:
            holes.append((name, expect, found))
            print(f"  HOLE    {name}")
            print(f"            expected a violation containing {expect!r}")
            print(f"            got {len(found)}: "
                  f"{[f[:60] for f in found][:3]}")
    n = len(mutations(base))
    print(f"\n{caught} of {n} mutations caught, {len(holes)} hole(s)")

    # ---- SECOND TOOL: z3 on the contract itself ----
    import z3
    print("\nz3 ON THE CONTRACT (is it vacuously satisfiable?)")
    E, Pa, U = 0, 1, 2
    status = z3.Int("status")
    npts = z3.Int("npoints")
    gap = z3.Int("gaplen")
    reached = z3.Bool("every_point_reached")
    ok = z3.And(
        z3.Or(status == E, status == Pa, status == U),
        npts >= 0, gap >= 0,
        # the clauses check() imposes:
        z3.Implies(z3.Or(status == E, status == Pa), npts >= 1),
        z3.Implies(z3.Or(status == Pa, status == U), gap >= 40),
        z3.Implies(status == U, npts == 0),
        z3.Implies(npts >= 1, reached),
    )
    probes = [
        ("a principle PASSES while enforcing nothing and not marked UNENFORCED",
         z3.And(ok, npts == 0, status != U), z3.unsat),
        ("a principle PASSES as UNENFORCED with no reason given",
         z3.And(ok, status == U, gap < 40), z3.unsat),
        ("a principle PASSES with an enforcement point nothing reaches",
         z3.And(ok, npts >= 1, z3.Not(reached)), z3.unsat),
        ("an HONEST principle can still pass (the contract is not a freeze)",
         z3.And(ok, status == Pa, npts == 1, gap == 120, reached), z3.sat),
    ]
    bad = 0
    for label, f, want in probes:
        s = z3.Solver(); s.add(f); got = s.check()
        mark = "ok " if got == want else "BAD"
        if got != want:
            bad += 1
        print(f"  {mark} {got!s:6s} (want {want!s:6s})  {label}")

    print(f"\nVERDICT: mutations {caught}/{n}, z3 probes "
          f"{len(probes) - bad}/{len(probes)} as expected")
    return 0 if (not holes and not bad) else 1


if __name__ == "__main__":
    raise SystemExit(main())
