#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-12 on entry B143 THE
# APPENDIX'S SEVERITY FORMULA CANNOT BE COMPUTED, authorising rg and a free panel
# to settle R1 and to build and implement a fix if one is required.
"""Does the R_k proof licence CHANGE ANY OUTCOME, or is it mostly a no-op?

★ WHY THIS NUMBER AND NOT THE ONE ALREADY MEASURED. Both the 2026-11-14 panel and
`scripts/which_door_does_the_proof_licence_2026-12-12.py` report that repointing
`severity_is_proven` costs 555 of 652 archived PASS/WARN entries their licence.
That figure counts entries whose LICENCE STATUS changes. It does NOT count entries
whose DECISION changes, and those are different populations, because at 2 of the 3
live call sites the licence is conjoined with a further condition that can make it
inert.

★ THE 3 SITES READ 3 DIFFERENT NUMBERS, which is why "repoint the proof at the
number the gate reads" is under-specified until this is measured:

  SITE A  release, `FindingRegistry.unverified_critical_count` (~:4470)
          `effective_severity(e) < CUT and severity_is_proven(e)`  ->  continue
          `effective_severity` is `severity * V` when the section 7.7 spec is ON
          and the asserted float when it is OFF, so the gate's number here is NOT
          `severity` whenever the spec is promoted.
          The licence is a NO-OP for any entry whose falsifier already resolved
          CONFIRMED, because such an entry does not block either way.

  SITE B  reasoned withdrawal (~:9810)
          `float(e["severity"]) >= CUT or not severity_is_proven(e)`  ->  record
          evidence instead of retiring. Reads the RAW asserted float, not
          `effective_severity`. No falsifier conjunct, so for a sub-critical entry
          the licence decides on its own.

  SITE C  calibration demotion (~:11241), behind `_is_demotion_eligible`
          Archived population 0, established by CALLING the predicate. Carries a
          documented HIL escape: `latent_source == "external"` waives the proof
          requirement outright, because HIL outranks every automatic signal.

★ WHAT IS COUNTED HERE. For each site, the entries the licence reaches, and of
those the entries for which flipping the licence flips the SITE'S OWN DECISION.
The second count is the one that bears on the human in the loop, under the
`simplicity-default` sufficiency clause adopted 2026-12-12: a change is sufficient
only if it reaches the consequence the defect actually has for him.

Population and loader are IMPORTED from the door producer rather than rebuilt, per
`do_not_re_derive_a_population_a_helper_defines`.
"""
from __future__ import annotations

import argparse
import importlib.util as _ilu
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))


def _door_producer():
    path = REPO / "scripts" / "which_door_does_the_proof_licence_2026-12-12.py"
    if not path.is_file():
        raise SystemExit(f"the door producer is missing: {path}")
    spec = _ilu.spec_from_file_location("door_prod_2026_12_12", path)
    m = _ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tol", type=float, default=None,
                    help="proof tolerance; defaults to the door producer's TOL")
    args = ap.parse_args()

    dp = _door_producer()
    tol = args.tol if args.tol is not None else dp.TOL

    from bench.reference_runner_v3 import (CRITICAL_SEVERITY_THRESHOLD as CUT,
                                           _FALSIFIER_RESOLVED_VERDICTS,
                                           _is_demotion_eligible,
                                           effective_severity,
                                           severity_is_proven)

    rows = dp.archived_entries()
    n = len(rows)
    print(f"archived PASS/WARN proofs : {n}")
    print(f"cut                       : {CUT}")
    print(f"proof tolerance           : {tol}")
    print(f"resolved verdicts         : {sorted(_FALSIFIER_RESOLVED_VERDICTS)}")
    if not n:
        raise SystemExit("0 archived entries: refusing to report a rate over an "
                         "empty population")

    #: EVERY entry here already satisfies `severity_is_proven`, so the licence is
    #: held by all n. The repoint WITHDRAWS it from those whose proof is not about
    #: the number the site reads.
    def keeps(e: dict, number: float) -> bool:
        return abs(number - e["_rk"]) <= tol

    terminal = {"MERGED", "CLOSED", "DUPLICATE", "REFUTED"}

    # ── SITE A ────────────────────────────────────────────────────────────────
    a_reach, a_consequential, a_loses, a_flips = 0, 0, 0, 0
    for e in rows:
        sev_gate = effective_severity(e)        # spec OFF by default -> asserted
        if not (sev_gate < CUT):
            continue                            # the branch is not taken at all
        a_reach += 1
        fc = (e.get("falsifier_code") or "").strip()
        fv = (e.get("falsifier_verdict") or "").strip().upper()
        would_block_without_licence = (not fc) or fv not in _FALSIFIER_RESOLVED_VERDICTS
        if would_block_without_licence:
            a_consequential += 1
        if not keeps(e, sev_gate):
            a_loses += 1
            if would_block_without_licence:
                a_flips += 1

    # ── SITE B ────────────────────────────────────────────────────────────────
    b_reach, b_loses = 0, 0
    for e in rows:
        if not (e["_sev"] < CUT):
            continue                            # first disjunct already refuses
        b_reach += 1
        if not keeps(e, e["_sev"]):
            b_loses += 1

    # ── SITE C ────────────────────────────────────────────────────────────────
    c_reach = sum(1 for e in rows
                  if e.get("status") not in terminal and _is_demotion_eligible(e))
    c_hil = sum(1 for e in rows
                if str(e.get("latent_source") or "").strip().lower() == "external")

    print("\n── SITE A, release ──────────────────────────────────────────────")
    print(f"  branch reached (gate number < cut)  : {a_reach}")
    print(f"  of those, licence is CONSEQUENTIAL  : {a_consequential}")
    print(f"      {dp.both_routes(a_consequential, a_reach) if a_reach else ''}")
    print(f"  loses the licence under R1          : {a_loses}")
    print(f"  ★ UPPER BOUND on decisions moved    : {a_flips}")
    print("      NOT a decision count -- corrected 2026-12-13 after both free")
    print("      seats refuted this label. This reconstructs 2 clauses of the")
    print("      release branch over a FLAT list; the live reader has more")
    print("      doors in front of it (status == UNCONFIRMED first) and this")
    print("      list counts byte-identical COPIES of whole runs. The live")
    print("      figure is 11, not this number. For decisions, run")
    print("      scripts/does_r1_move_the_live_blocker_set_2026-12-12.py")
    if a_reach:
        print(f"      flips / reached: {a_flips / a_reach:.6f}")
        print(f"      {dp.both_routes(a_flips, a_reach)}")
    if a_loses:
        print(f"      flips / loses  : {a_flips / a_loses:.6f}")
        print(f"      {dp.both_routes(a_flips, a_loses)}")

    print("\n── SITE B, reasoned withdrawal ──────────────────────────────────")
    print(f"  branch reached (asserted < cut)     : {b_reach}")
    print(f"  ★ UPPER BOUND on decisions moved    : {b_loses}")
    if b_reach:
        print(f"      flips / reached: {b_loses / b_reach:.6f}")
        print(f"      {dp.both_routes(b_loses, b_reach)}")
    print("  NOTE: this site fires only when a reasoned withdrawal is ATTEMPTED.")
    print("  The archive records entries, not withdrawal attempts, so this is an")
    print("  UPPER BOUND on the decisions R1 moves here, not a count of them.")

    print("\n── SITE C, calibration demotion ─────────────────────────────────")
    print(f"  demotion-eligible, non-terminal     : {c_reach}")
    print(f"  carrying the HIL waiver (external)  : {c_hil}")
    print("  The proof conjunct cannot flip a decision over an empty population.")

    print("\n── CLOSURE ──────────────────────────────────────────────────────")
    gate_is_asserted = all(effective_severity(e) == e["_sev"] for e in rows)
    print(f"  effective_severity == asserted for all {n}: {gate_is_asserted}")
    print("  (True because the section 7.7 spec defaults OFF. With it ON the gate")
    print("   number at SITE A becomes `severity * V` and the proof is about")
    print("   NEITHER number, so R1 must name WHICH number it compares.)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
