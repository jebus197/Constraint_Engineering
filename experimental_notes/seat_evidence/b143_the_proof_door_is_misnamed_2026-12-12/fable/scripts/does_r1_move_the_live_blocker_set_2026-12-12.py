# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'b143_the_proof_door_is_misnamed_2026-12-12', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c29c6c4491e871980e58ed1bd5d792b02348cce3fe38980bab1cbd14615ad6dc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- founder instruction of 2026-12-12 on entry B143,
# authorising a free panel to settle R1. Written by the `fable` seat.
"""B143: does repointing or removing the R_k proof conjunct move the LIVE blocker set?

`scripts/does_the_proof_licence_change_any_outcome_2026-12-12.py` RECONSTRUCTS the
SITE A branch (2 of its clauses) over a flat list of archived entries. The live
reader, `FindingRegistry.blocking_entry_ids`, has MORE doors in front of that
branch: `status == "UNCONFIRMED"`, `_integrity_violation_excluded`, the
irreducible-escalation hand-off and the `exhausted` marking. An entry stopped by
any of those never reaches the proof conjunct, so a count taken without them is an
UPPER BOUND on decisions moved, not a count.

This producer CALLS `blocking_entry_ids` on every archived registry, once per
variant of the module-level `severity_is_proven`, and diffs the returned sets:

  LIVE      the predicate as shipped (R_k reproduces: PASS or WARN)
  R1        LIVE and |effective_severity - proven R_k| <= tol
  ALWAYS    the conjunct removed, the release kept (raw-float release)
  NEVER     the release removed outright (falsifier condition alone)

It reports, per variant, entries whose blocking status changes and RUNS whose
blocker count crosses 0, which is the quantity convergence reads.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
LOGS = REPO / "bench" / "logs"
sys.path.insert(0, str(REPO))


def measure(tol: float = 0.05) -> dict:
    import bench.reference_runner_v3 as rr

    live = rr.severity_is_proven

    def r1(e):
        if not live(e):
            return False
        proof = e.get("severity_proof") or {}
        rk = proof.get("recomputed_rk", proof.get("model_rk"))
        if not isinstance(rk, (int, float)):
            return False
        return abs(rr.effective_severity(e) - float(rk)) <= tol

    variants = {"LIVE": live, "R1": r1,
                "ALWAYS": lambda e: True, "NEVER": lambda e: False}
    out = {k: {"blockers": 0, "runs_blocked": 0} for k in variants}
    diff = {k: {"gained": 0, "lost": 0, "runs_0_to_pos": 0, "runs_pos_to_0": 0}
            for k in variants if k != "LIVE"}
    runs = entries = unconfirmed = proven_total = skipped = 0
    seen: set = set()
    r1_equals_never = True
    try:
        for fp in sorted(LOGS.glob("**/runner_state.json")):
            try:
                d = json.loads(fp.read_text(encoding="utf-8", errors="ignore"))
                reg = rr.FindingRegistry.from_dict((d or {}).get("registry") or {})
            except Exception:                                  # noqa: BLE001
                continue
            if not reg.entries:
                continue
            # Content-hash deduplication, per the 2026-11-04 correction: panel
            # runs copy registries under `sandbox_harvest/`, and counting a copy
            # counts its findings again.
            h = hashlib.sha256(json.dumps(reg.entries, sort_keys=True,
                                          default=str).encode()).hexdigest()
            if h in seen:
                skipped += 1
                continue
            seen.add(h)
            runs += 1
            entries += len(reg.entries)
            unconfirmed += sum(1 for e in reg.entries.values()
                               if e.get("status") == "UNCONFIRMED")
            proven_total += sum(1 for e in reg.entries.values() if live(e))
            sets = {}
            for name, fn in variants.items():
                rr.severity_is_proven = fn
                sets[name] = set(reg.blocking_entry_ids())
                out[name]["blockers"] += len(sets[name])
                out[name]["runs_blocked"] += bool(sets[name])
            r1_equals_never &= (sets["R1"] == sets["NEVER"])
            for name in diff:
                diff[name]["gained"] += len(sets[name] - sets["LIVE"])
                diff[name]["lost"] += len(sets["LIVE"] - sets[name])
                diff[name]["runs_0_to_pos"] += (not sets["LIVE"]) and bool(sets[name])
                diff[name]["runs_pos_to_0"] += bool(sets["LIVE"]) and (not sets[name])
    finally:
        rr.severity_is_proven = live
    return {"runs": runs, "entries": entries, "unconfirmed": unconfirmed,
            "proven": proven_total, "tol": tol, "skipped": skipped,
            "r1_equals_never": r1_equals_never, "totals": out, "diff": diff}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tol", type=float, default=0.05)
    r = measure(ap.parse_args().tol)
    if not r["runs"]:
        raise SystemExit("0 archived registries: refusing to report over an empty "
                         "population")
    print(f"archived registries          : {r['runs']} distinct "
          f"({r['skipped']} byte-identical copies skipped)")
    print(f"entries                      : {r['entries']}")
    print(f"  status UNCONFIRMED         : {r['unconfirmed']}")
    print(f"  severity_is_proven (LIVE)  : {r['proven']}")
    print(f"tolerance                    : {r['tol']}")
    print(f"\n{'variant':<8} {'blockers':>9} {'runs blocked':>13}")
    for k, v in r["totals"].items():
        print(f"{k:<8} {v['blockers']:>9} {v['runs_blocked']:>13}")
    print(f"\n{'vs LIVE':<8} {'gain block':>10} {'lose block':>10} "
          f"{'runs 0->pos':>12} {'runs pos->0':>12}")
    for k, v in r["diff"].items():
        print(f"{k:<8} {v['gained']:>10} {v['lost']:>10} "
              f"{v['runs_0_to_pos']:>12} {v['runs_pos_to_0']:>12}")
    print(f"\nR1 blocker set == NEVER blocker set in every registry: "
          f"{r['r1_equals_never']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
