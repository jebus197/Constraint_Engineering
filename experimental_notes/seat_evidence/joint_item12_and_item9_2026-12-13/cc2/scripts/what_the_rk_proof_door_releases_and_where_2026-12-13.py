# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_item12_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 44612785a1c81303777450536914ddb1a4470ddc1c930a69cea7cf7fd441eea2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: NEITHER-PARK-IT -- B143 reconciliation, joint round
# `joint_item12_and_item9_2026-12-13`, seat `fable`. Measures; changes nothing.
"""B143: what the `R_k`-proof door releases, what P5 would block, and where else the licence is used.

3 claims from the brief are tested here through the committed producer
`does_r1_move_the_live_blocker_set_2026-12-12.py`. It does not re-derive the gate.

  1. "`R1 == NEVER` holds only at tolerance 0.05; at 0.10 it moves 7, at 0.20 it
     moves 5, at 0.35 it is a NO-OP." The door population is the set of entries the LIVE
     predicate releases and NEVER blocks. R1 releases an entry only when |severity - R_k|
     is within the tolerance, so R1 is a step function of the tolerance. Its steps are
     the sorted gaps printed below.
  2. "P5 would block all 105." P5 releases only when a proof about the CONSEQUENCE
     exists. Every proof-bearing key in the archive is enumerated below. If none of
     them is a consequence proof, P5 releases nothing, so at SITE A it is
     extensionally NEVER and blocks exactly the door population.
  3. P3's paired reader `FindingRegistry.released_on_rk_proof` reads SITE A, which is
     `blocking_entry_ids`. The same licence, `rk_arithmetic_reproduces`, also gates
     the prose-withdrawal door in `_post_convergence_sweep`. That is SITE B, the
     `withdraw_reason` branch. It runs after the verdict, so it cannot rescue a
     failed run; it does retire entries.

Run:  python3 scripts/what_the_rk_proof_door_releases_and_where_2026-12-13.py
FALSIFIED / REFINED lines are printed for the claims the measurement contradicts or narrows.
"""
from __future__ import annotations

import collections
import importlib.util
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))


def main() -> int:
    spec = importlib.util.spec_from_file_location(
        "r1_producer", REPO / "scripts" / "does_r1_move_the_live_blocker_set_2026-12-12.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    import bench.reference_runner_v3 as rr

    regs = p.distinct_registries()
    L = p._blocker_sets(rr, regs, getattr(rr, p.GATE_PREDICATE))
    N = p._blocker_sets(rr, regs, lambda e: False)
    door = []
    for k in L:
        for eid in sorted(N[k] - L[k]):
            e = regs[k[0]][1]["entries"][eid]
            proof = e.get("severity_proof") or {}
            rk = proof.get("recomputed_rk", proof.get("model_rk"))
            sev = rr.effective_severity(e)
            gap = (round(abs(sev - float(rk)), 6)
                   if isinstance(rk, (int, float)) and not isinstance(rk, bool) else None)
            door.append((k[1], eid, round(sev, 6), gap, proof.get("status")))
    runs = {d[0] for d in door}
    print(f"1. door population (LIVE releases, NEVER blocks): {len(door)} entries in {len(runs)} runs")
    for d in sorted(door, key=lambda x: (x[3] is None, x[3])):
        print(f"     {d[0][:44]:44s} {d[1]}  severity {d[2]:.2f}  |severity - R_k| {d[3]}  {d[4]}")
    gaps = sorted(d[3] for d in door if d[3] is not None)
    for tol in (0.0, 0.05, 0.10, 0.20, 0.35):
        r = p.measure(tol) if tol else None
        moved = sum(1 for d in door if d[3] is None or d[3] > tol)
        extra = (f"  producer: gained={r['diff']['R1']['gained']} "
                 f"r1_equals_never={r['r1_equals_never']} totals={r['totals']['R1']}") if r else ""
        print(f"   tolerance {tol:.2f}: R1 blocks {moved} of the {len(door)}{extra}")
    if gaps and gaps[0] > 0.05:
        print(f"   REFINED: R1 == NEVER at EVERY tolerance below {gaps[0]} (0.00 included), not only at "
              f"0.05; it is a no-op at every tolerance >= {gaps[-1]}. Between, it has "
              f"{len(set(gaps)) - 1} intermediate steps.")

    keys = collections.Counter()
    sp_keys = collections.Counter()
    total = 0
    for _name, reg in regs:
        for e in reg["entries"].values():
            if not isinstance(e, dict):
                continue
            total += 1
            for k in e:
                if "proof" in k.lower() or "consequence" in k.lower():
                    keys[k] += 1
            if isinstance(e.get("severity_proof"), dict):
                sp_keys.update(e["severity_proof"].keys())
    print(f"2. entry keys naming a proof or a consequence, over {total} archived entries: {dict(keys)}")
    print(f"   keys inside `severity_proof`: {sorted(sp_keys)}")
    consequence = {k: v for k, v in keys.items() if "consequence" in k.lower()}
    if not consequence:
        print(f"   FALSIFIED: 'P5 would block all 105'. No archived entry carries a consequence "
              f"proof, so P5 releases 0 and equals NEVER at SITE A: it blocks the {len(door)} "
              f"above, in {len(runs)} runs, and nothing else. The 105 are what ALWAYS frees; "
              f"LIVE already blocks them.")

    prose, tool = [], []
    for name, reg in regs:
        for cid, e in reg["entries"].items():
            if isinstance(e, dict) and e.get("withdrawn_by_sweep"):
                (prose if e.get("withdraw_reason") else tool).append(
                    (name, e.get("status"), float(e.get("severity") or 0),
                     bool(rr.rk_arithmetic_reproduces(e))))
    for label, rows in (("SITE B, prose withdrawal", prose), ("tool refutation", tool)):
        print(f"3. {label}: {len(rows)} entries in {len({r[0] for r in rows})} runs; "
              f"status {dict(collections.Counter(r[1] for r in rows))}; "
              f"carrying the R_k licence {sum(r[3] for r in rows)}; "
              f"sub-critical {sum(r[2] < rr.CRITICAL_SEVERITY_THRESHOLD for r in rows)}")
    k, n = sum(r[3] for r in prose), len(prose)
    if n:
        from statsmodels.stats.proportion import proportion_confint
        lo, hi = proportion_confint(k, n, alpha=0.05, method="wilson")
        print(f"   prose retirements carrying the R_k licence: {k}/{n} = {k / n:.6f}, "
              f"Wilson [{lo:.6f}, {hi:.6f}]")
        if k:
            print("   FALSIFIED: 'P3 names the entries released by this door'. "
                  "`released_on_rk_proof` reads SITE A only; SITE B retires the entries above "
                  "on the same licence and no reader names them.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
