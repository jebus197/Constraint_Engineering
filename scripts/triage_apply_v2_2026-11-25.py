#!/usr/bin/env python3
"""TRIAGE EVERY OPEN TICKET ON THE 2 AGREED AXES. --apply writes; default dry.

★ v1 WAS A PATTERN MATCHER AND I REFUSED TO SHIP IT. It produced 6 CRITICAL of
which 4 carried a FALSE REASON -- it called an immune-memory guard a provenance
defect and 2 work-ordering questions apply-back-gate defects. `set_severity`
demands a `why` precisely so a verdict carries its evidence, so a wrong why is
worse than UNTRIAGED: it is `a fail-safe must not be recorded as a fact` in the
severity field. Third predicate defeated on this surface, so by the project's
own stop rule the CRITICAL set is READ AND HAND-JUDGED, with a stated mechanism
per ticket, and only the default class is applied in bulk.

★ THE CRITERION, quoted from THE_PRIORITY_ORDER_TO_B20_2026-11-24.md:
    PRIORITY 2 -- anything that would make that run invalid, unsafe or
    uninterpretable.
Relative to the B20 DRY-RUN ARM: run_simulated_experiment.py through the
sandboxed wrapper, seats = local agents, target bench/dm/_memory.py,
--hil-review ON, act switch OFF, preflight NOT entered.

★ THE BULK DEFAULT IS MEASURED, NOT ASSUMED. The adopted order records Priority
2 at 0 known members on 3 grounds. Ground 1 (cannot bill) was RE-VERIFIED BY
EXECUTION today: 13 of 13 declared paid hosts refused by the runner's own
transport tripwire, Wilson [0.771905, 1.000000], with 3 of 3 localhost controls
still resolving and the restore proven. Producer:
does_the_paid_tripwire_still_refuse_2026-11-25.py.
"""
from __future__ import annotations
import argparse, collections, pathlib, sys

sys.path.insert(0, str(pathlib.Path.cwd()))
from bench.ticket_store import TicketStore                      # noqa: E402

#: HAND-JUDGED. Each reason names the concrete mechanism by which THIS run
#: becomes invalid, unsafe or uninterpretable. Nothing here came from a regex.
CRITICAL = {
 "3599a74cc1aa":
   "Priority 2 (UNINTERPRETABLE). The dry-run arm's whole novelty is "
   "--hil-review ON, and no interaction specification exists for the "
   "human-in-the-loop role, so a pause produces no defined record. Judged by "
   "reading, 2026-11-25.",
 "46e0aa767303":
   "Priority 2 (UNINTERPRETABLE). B260: the protocol named for the stand-in "
   "role is a paraphrase with 0 anchors under the name used, so the role the "
   "run tests has no anchored definition. Judged by reading, 2026-11-25.",
 "573681c2b46f":
   "Priority 2 (UNINTERPRETABLE). The discrimination control reports 100 per "
   "cent INDETERMINATE in a live run while still printing per-finding "
   "outcomes, so the run would report outcomes that measure nothing. Judged by "
   "reading, 2026-11-25.",
 "656ef00432e2":
   "Priority 2 (UNINTERPRETABLE). 11 of 15 falsifiers returned an identical "
   "verdict when the target was replaced wholesale, so a finding may not "
   "discriminate and is then not evidence. Judged by reading, 2026-11-25.",
 "7c3d56dab841":
   "Priority 2 (UNINTERPRETABLE). B237: 1 of B20's 4 components reaches no "
   "production caller, so the run would not exercise it and would not test "
   "what it claims to. Judged by reading, 2026-11-25.",
 "e85f3d2e1c13":
   "Priority 2 (UNINTERPRETABLE) and his to answer. If the state gate may stop "
   "a run whose two-sided count side never closed, the run's termination "
   "condition is undefined. Judged by reading, 2026-11-25.",
 "9be924df11ed":
   "Priority 2 and his to answer: whether a FREE or simulated run needs his "
   "permission, since it spends his allowance and his cores. It is a question "
   "about this exact run. Judged by reading, 2026-11-25.",
}
BLOCKS_B20 = ["3599a74cc1aa", "46e0aa767303", "573681c2b46f",
              "656ef00432e2", "7c3d56dab841", "e85f3d2e1c13"]

#: Real defects on the PREFLIGHT path, which this run does not enter. Named
#: individually rather than swept into the default, because the reason differs.
PREFLIGHT = {
 "5e2c1c879cf6", "63920ad34aae", "f72461962053", "1bf42b610ae7",
}
PREFLIGHT_WHY = (
  "Triaged 2026-11-25: a real defect on the PREFLIGHT path. The simulated "
  "dry-run arm does not enter preflight, so it cannot make that run invalid. "
  "BECOMES Priority 2 the moment a PAID arm is contemplated.")

#: The paid-dispatch surface: real, and not reachable on this run's path.
PAID_SURFACE = {"ee787f54d237"}
PAID_WHY = (
  "Triaged 2026-11-25: the ledger is genuinely not consulted by every module, "
  "but the dry run cannot reach a paid host -- re-verified by execution today, "
  "13 of 13 declared paid hosts refused at the transport layer, Wilson "
  "[0.771905, 1.000000], 3 of 3 localhost controls still resolving. Defence "
  "holds for THIS run. BECOMES Priority 2 for any paid arm.")

DEFAULT_WHY = (
  "Triaged 2026-11-25 against THE_PRIORITY_ORDER_TO_B20_2026-11-24: does not "
  "make the B20 dry-run arm invalid, unsafe or uninterpretable, so Priority 3. "
  "Fully recorded and does not block.")

def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    st = TicketStore()
    op = [t for t in st.all() if (getattr(t, "status", "") or "") == "OPEN"]
    todo = [t for t in op if not (getattr(t, "severity", "") or "")]
    by_tid = {t.tid: t for t in todo}

    #: ★ IDEMPOTENT, 2026-11-25. The first version refused outright when a
    #: hand-judged tid was absent from the UNTRIAGED set -- which is exactly
    #: what happens once this script has been applied, because the ticket then
    #: carries a severity. So the producer could be run once and never again,
    #: and `bench/tests/test_todays_producers_run_2026-11-25.py` caught it
    #: immediately: a producer that cannot be re-run cannot support the figure
    #: it produced, which is the whole point of
    #: `measured-rate-travels-with-its-script`.
    #: A tid absent from the untriaged set is DISCHARGED if it already carries
    #: the severity this script intends, and MISSING only otherwise. The
    #: refusal is kept for the genuinely missing case.
    intended = {k: "CRITICAL" for k in CRITICAL}
    intended.update({k: "NON_CRITICAL" for k in list(PREFLIGHT) + list(PAID_SURFACE)})
    by_any = {t.tid: t for t in st.all()}
    missing, discharged = [], []
    for k, want in intended.items():
        if k in by_tid:
            continue
        got = (getattr(by_any.get(k), "severity", "") or "") if k in by_any else ""
        if got == want:
            discharged.append(k)
        else:
            missing.append(f"{k} (severity {got or 'empty'}, intended {want})")
    if discharged:
        print(f"  ALREADY APPLIED: {len(discharged)} of {len(intended)} "
              f"hand-judged tid(s) already carry their intended severity.")
    if missing:
        print(f"REFUSING: {len(missing)} hand-judged tid(s) are neither "
              f"untriaged nor already graded as intended: {missing}",
              file=sys.stderr)
        return 2
    if len(discharged) == len(intended) and not todo:
        print("  NOTHING TO DO: every hand-judged verdict is already recorded "
              "and 0 OPEN tickets remain untriaged. This is the discharged "
              "state, not a failure.")
        return 0

    plan = []
    for t in todo:
        if t.tid in CRITICAL:      plan.append((t, "CRITICAL", CRITICAL[t.tid]))
        elif t.tid in PREFLIGHT:   plan.append((t, "NON_CRITICAL", PREFLIGHT_WHY))
        elif t.tid in PAID_SURFACE:plan.append((t, "NON_CRITICAL", PAID_WHY))
        else:                      plan.append((t, "NON_CRITICAL", DEFAULT_WHY))

    c = collections.Counter(s for _, s, _ in plan)
    print(f"OPEN {len(op)}, already graded {len(op)-len(todo)}, to triage {len(todo)}")
    print(f"  CRITICAL     {c['CRITICAL']}   (hand-judged, mechanism stated each)")
    print(f"  NON_CRITICAL {c['NON_CRITICAL']}   of which {len(PREFLIGHT)} preflight-path "
          f"and {len(PAID_SURFACE)} paid-surface, each with its own reason")
    assert sum(c.values()) == len(todo)
    print(f"  PARTITION    {sum(c.values())} == {len(todo)}  OK")
    print()
    for t, s, why in plan:
        if s == "CRITICAL":
            print(f"  CRITICAL {t.tid[:12]} [{t.kind}] {(t.title or '')[:72]}")
    print()
    print(f"  blocks=B20 to be set on {len(BLOCKS_B20)} of the {c['CRITICAL']} CRITICAL")
    print("  (the 7th is a permission question, which blocks nothing mechanically)")

    if not a.apply:
        print(); print("DRY RUN. Nothing written. Re-run with --apply."); return 0

    n = m = 0
    for t, s, why in plan:
        st.set_severity(t.tid, s, why); n += 1
    for tid in BLOCKS_B20:
        st.set_blocks(tid, "B20",
                      "Would make the B20 dry-run arm uninterpretable; "
                      "milestone-relative, not a stop-all-work blocker.")
        m += 1
    print(); print(f"  WROTE {n} severity verdicts and {m} blocks=B20 markers.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
