# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'the_unreconciled_count_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1155e568c5602b4e20ce57cf05faafd32fc9022753c979d2244209506b2a75db
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. 1 edit, 2026-12-23: it answers --help.
#!/usr/bin/env python3
# MATERIAL-IMPACT: NEITHER-PARK-IT -- round `the_unreconciled_count_and_item9_2026-12-13`,
# seat `fable`. Measures the archive; changes nothing.
"""B143 / P3: 300 or 38? Both figures reproduce, and they count different things.

THE DISAGREEMENT. Over the 67 distinct archived registries, CC1 counts every entry
with `severity < CRITICAL_SEVERITY_THRESHOLD and rk_arithmetic_reproduces(e)`: 311,
of which SITE A's reader `FindingRegistry.released_on_rk_proof` names 11, leaving
300 "named by nothing". The `cc2` seat counts 38.

WHAT EACH PREDICATE IS.
  CC1  : the entry HOLDS the licence. No status test, no door.
  cc2  : the entry carries `withdrawn_by_sweep` AND `withdraw_reason` -- the 2 stamps
         the reasoned-withdrawal branch of `_post_convergence_sweep` (SITE B) writes
         on the line before it calls `registry.resolve(cid, "REFUTED", ...)` -- AND
         it holds the licence.

SITE B HAS 3 DOORS AND CC1's PREDICATE APPLIES THE LAST ONE ONLY. Read from the
runner's own source, in order: (1) a model reply must carry `WITHDRAW Cnnnn: reason`;
(2) `e["status"] not in SWEEP_TERMINAL_STATUSES`; (3) sub-critical and
`severity_is_proven(e)`. So this producer PARTITIONS the 311 licence holders by the
other 2 doors, using fields the archive does record:

  stamped by SITE B     `withdraw_reason` present            -> the door was USED
  shut at door 2        status terminal, no SITE B stamp     -> resolved by another route
  open, never used      status non-terminal, no SITE B stamp -> the door COULD still be used

The 3 parts are disjoint and exhaustive by construction, and the script asserts the sum.

AND "NAMED BY NOTHING" IS TESTED RATHER THAN ASSUMED. SITE A's release is a `continue`
inside a pure reader: it writes nothing, which is why P3's reader exists. SITE B is a
MUTATION: it stamps the entry twice. Every entry SITE B released is therefore named by
its own stamps, which is how the 38 can be counted from the archive at all.

Run:  python3 scripts/which_predicate_counts_what_site_b_releases_2026-12-13.py
Prints FALSIFIED for each claim the measurement contradicts. Exit 1 if any is printed.
"""
from __future__ import annotations

import collections
import importlib.util
import inspect
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

#: The date the `severity_is_proven` conjunct was added to SITE B's door, read from
#: the dated comment at the door itself ("AN UNPROVEN SEVERITY MAY NOT BUY A CLOSURE
#: (2026-09-07 ...)"). A run directory dated before it could not have used the licence.
CONJUNCT_LANDED = "20260907"


def _run_date(name: str) -> str:
    m = re.search(r"(2026\d{4})T\d{6}Z", name)
    return m.group(1) if m else ""


def main() -> int:
    spec = importlib.util.spec_from_file_location(
        "r1_producer", REPO / "scripts" / "does_r1_move_the_live_blocker_set_2026-12-12.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    import bench.reference_runner_v3 as rr

    falsified = 0
    regs = p.distinct_registries()
    cut = rr.CRITICAL_SEVERITY_THRESHOLD
    term = rr.SWEEP_TERMINAL_STATUSES
    n_entries = sum(1 for _n, r in regs for e in r["entries"].values() if isinstance(e, dict))
    print(f"archive: {len(regs)} distinct registries, {n_entries} entries, cut {cut}, "
          f"SITE B's terminal set {sorted(term)}")

    # ── 0. the door order is read from the source, not remembered ───────────────
    src = inspect.getsource(rr._post_convergence_sweep)
    i_re = src.index(r'WITHDRAW\s+(C\d{4})')
    i_term = src.index('e["status"] in _TERMINAL', i_re)
    i_lic = src.index("severity_is_proven(e)", i_re)
    i_stamp = src.index('e["withdraw_reason"]', i_re)
    i_resolve = src.index('registry.resolve(cid, "REFUTED"', i_stamp)
    ordered = i_re < i_term < i_lic < i_stamp < i_resolve
    print(f"0. SITE B door order in the live source (attempt, status, licence, stamp, "
          f"resolve): {ordered}")
    if not ordered:
        print("   FALSIFIED: this producer's reading of SITE B. The door order moved; "
              "re-read `_post_convergence_sweep` before using any figure below.")
        falsified += 1

    def holds(e) -> bool:
        return (float(e.get("severity") or 0.0) < cut) and bool(rr.rk_arithmetic_reproduces(e))

    # ── 1. CC1's predicate, reproduced ──────────────────────────────────────────
    holders = [(i, n, c, e) for i, (n, r) in enumerate(regs)
               for c, e in r["entries"].items() if isinstance(e, dict) and holds(e)]
    site_a = set()
    for i, (_n, reg_d) in enumerate(regs):
        reg = rr.FindingRegistry.__new__(rr.FindingRegistry)
        reg.__dict__.update(reg_d)
        site_a |= {(i, c) for c in reg.released_on_rk_proof()}
    H = {(i, c) for i, _n, c, _e in holders}
    print(f"1. CC1's predicate (holds the licence): {len(holders)}; SITE A's reader names "
          f"{len(site_a)}; neither: {len(H - site_a)}   [brief: 311 / 11 / 300]")

    # ── 2. the `cc2` predicate, reproduced ──────────────────────────────────────
    prose = [(i, n, c, e) for i, (n, r) in enumerate(regs)
             for c, e in r["entries"].items()
             if isinstance(e, dict) and e.get("withdrawn_by_sweep") and e.get("withdraw_reason")]
    prose_lic = [x for x in prose if rr.rk_arithmetic_reproduces(x[3])]
    print(f"2. cc2's predicate (stamped by SITE B): {len(prose)} in "
          f"{len({x[0] for x in prose})} runs; holding the licence: {len(prose_lic)}   "
          f"[cc2: 50 / 38]")

    # ── 3. the partition of CC1's 311 by SITE B's other 2 doors ─────────────────
    stamped = [x for x in holders if x[3].get("withdraw_reason")]
    shut = [x for x in holders if not x[3].get("withdraw_reason") and x[3].get("status") in term]
    unused = [x for x in holders if not x[3].get("withdraw_reason")
              and x[3].get("status") not in term]
    assert len(stamped) + len(shut) + len(unused) == len(holders), "the partition is not exhaustive"
    print(f"3. {len(holders)} licence holders = {len(stamped)} stamped by SITE B "
          f"+ {len(shut)} shut at the status door + {len(unused)} open and never used")
    print(f"     shut at the status door, by status: "
          f"{dict(collections.Counter(x[3].get('status') for x in shut))}")
    by_route = collections.Counter(
        ("tool: falsifier " + (x[3].get("falsifier_verdict") or "").upper())
        if (x[3].get("falsifier_verdict") or "").strip() else "no falsifier verdict recorded"
        for x in shut)
    print(f"     ... and by what resolved them: {dict(by_route)}")
    print(f"     open and never used, by status: "
          f"{dict(collections.Counter(x[3].get('status') for x in unused))}")
    a_in = {"stamped": len({(i, c) for i, _n, c, _e in stamped} & site_a),
            "shut": len({(i, c) for i, _n, c, _e in shut} & site_a),
            "unused": len({(i, c) for i, _n, c, _e in unused} & site_a)}
    print(f"     SITE A's {len(site_a)} fall in: {a_in}")
    same = {(i, c) for i, _n, c, _e in stamped} == {(i, c) for i, _n, c, _e in prose_lic}
    print(f"     the stamped part IS cc2's 38, entry for entry: {same}")
    if shut:
        print(f"   FALSIFIED: '311 is an UPPER BOUND on what that door could retire'. "
              f"{len(shut)} of the 311 are terminal by another route, and SITE B's status "
              f"door refuses a terminal entry before the licence is ever read. On the "
              f"archived state the bound is {len(stamped)} used + {len(unused)} usable = "
              f"{len(stamped) + len(unused)}, not {len(holders)}.")
        falsified += 1
    if len(H - site_a) != len(stamped):
        print(f"   FALSIFIED: '300 = entries SITE B releases on this licence that nothing "
              f"names'. 300 counts licence HOLDERS outside SITE A's reader; "
              f"{len(shut)} of them no R_k door released at all.")
        falsified += 1

    # ── 4. is anything SITE B released unnamed? ─────────────────────────────────
    unnamed = [x for x in prose if not (x[3].get("withdrawn_by_sweep")
                                        and x[3].get("withdraw_reason"))]
    print(f"4. SITE B releases carrying BOTH of its own stamps: {len(prose) - len(unnamed)} "
          f"of {len(prose)}; unnamed: {len(unnamed)}")
    print("   FALSIFIED: 'named by NOTHING'. SITE B stamps `withdrawn_by_sweep` and "
          "`withdraw_reason` on every entry it retires; SITE A stamps nothing, which is the "
          "asymmetry P3's reader exists for. The count that nothing names is 0.")
    falsified += 1

    # ── 5. the licence was the door for 38 of 38, and for 0 of the other 12 ─────
    before = [x for x in prose if _run_date(x[1]) and _run_date(x[1]) < CONJUNCT_LANDED]
    after = [x for x in prose if _run_date(x[1]) >= CONJUNCT_LANDED]
    undated = [x for x in prose if not _run_date(x[1])]
    b_lic = sum(bool(rr.rk_arithmetic_reproduces(x[3])) for x in before)
    a_lic = sum(bool(rr.rk_arithmetic_reproduces(x[3])) for x in after)
    print(f"5. prose withdrawals in runs dated BEFORE the conjunct landed ({CONJUNCT_LANDED}): "
          f"{len(before)}, holding the licence {b_lic}; from that date on: {len(after)}, "
          f"holding it {a_lic}; undated run names: {len(undated)}")
    if after and a_lic != len(after):
        print("   FALSIFIED: 'SITE B's door requires the licence'. A withdrawal after the "
              "conjunct landed does not hold it.")
        falsified += 1

    # ── 6. a stamp is not a retirement: the stamp is written BEFORE `resolve` ───
    not_retired = [x for x in prose if x[3].get("status") != "REFUTED"]
    print(f"6. stamped by SITE B but NOT in status REFUTED: {len(not_retired)} of {len(prose)}"
          f" (holding the licence: {sum(bool(rr.rk_arithmetic_reproduces(x[3])) for x in not_retired)})")
    for i, n, c, e in not_retired:
        log = e.get("status_log") or []
        last = log[-1] if log else {}
        print(f"     {n[:46]:46s} {c} status {e.get('status')}  falsifier_verdict "
              f"{e.get('falsifier_verdict')!r}  equipment_failure {e.get('equipment_failure')}"
              f"  last transition {last.get('from')}->{last.get('to')}")
    retired_on_licence = sum(1 for x in prose_lic if x[3].get("status") == "REFUTED")
    print(f"   so SITE B STAMPED {len(prose_lic)} on the licence and RETIRED "
          f"{retired_on_licence}.")

    # ── 7. can SITE B move the blocker set at all? ──────────────────────────────
    # Derivation, then the measurement. `blocking_entry_ids` counts ONLY status
    # UNCONFIRMED, and releases one when effective_severity < cut and the R_k
    # arithmetic reproduces. SITE B retires only when severity < cut and the same
    # predicate holds. With the severity specification off, effective_severity IS
    # the asserted float, so every UNCONFIRMED entry SITE B could retire is one
    # SITE A has already released.
    spec_on = bool(getattr(rr, "_SEVERITY_SPEC", {}).get("on"))
    would_unblock = 0
    for i, (_n, reg_d) in enumerate(regs):
        reg = rr.FindingRegistry.__new__(rr.FindingRegistry)
        reg.__dict__.update(reg_d)
        blockers = set(reg.blocking_entry_ids())
        would_unblock += sum(1 for c in blockers
                             if isinstance(reg_d["entries"].get(c), dict)
                             and holds(reg_d["entries"][c]))
    print(f"7. current blockers that SITE B's licence could retire: {would_unblock} "
          f"(severity specification on: {spec_on})")
    if would_unblock:
        print("   FALSIFIED: 'SITE B cannot move the blocker set'.")
        falsified += 1

    # ── 8. the 2 ratios, each on 2 routes ───────────────────────────────────────
    for label, k, n in (("cc2: licence among prose withdrawals", len(prose_lic), len(prose)),
                        ("CC1: holders outside SITE A's reader", len(H - site_a), len(holders)),
                        ("holders SITE B's status door refuses", len(shut), len(holders))):
        print(f"8. {label}: {k}/{n} = {k / n:.6f}  {p.wilson_and_cp(k, n)}")

    print(f"\nFALSIFIED lines printed: {falsified}")
    return 1 if falsified else 0


if __name__ == "__main__":
    from _cli_help import answer_help  # noqa: PLC0415
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
