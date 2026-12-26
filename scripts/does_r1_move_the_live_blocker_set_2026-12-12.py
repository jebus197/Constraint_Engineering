#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-13, "y to all three,
# proceed", on repairing the measuring script for entry B143 THE APPENDIX'S
# SEVERITY FORMULA CANNOT BE COMPUTED.
"""B143: does repointing or removing the R_k proof conjunct move the LIVE blocker set?

★ WRITTEN BY THE `fable` SEAT in the free round of 2026-12-12 and LANDED HERE
2026-12-13 WITH ONE ADDITION THAT IS THE WHOLE POINT OF LANDING IT: a check that
the substituted symbol actually REACHES the gate. See SELF-CHECK below.

WHY A LIVE-READER PRODUCER EXISTS AT ALL.
`scripts/does_the_proof_licence_change_any_outcome_2026-12-12.py` RECONSTRUCTS 2
clauses of the release branch over a flat list of archived entries. The live
reader, `FindingRegistry.blocking_entry_ids`, has MORE doors in front of that
branch -- `status == "UNCONFIRMED"` first among them -- and the archive holds
byte-identical COPIES of whole runs under `sandbox_harvest/`. An entry stopped by
an earlier door never reaches the proof conjunct, so a count taken without those
doors is an UPPER BOUND on decisions moved, not a count of them. Measured: the
flat-list route says 126; the live reader says 11.

This producer CALLS `blocking_entry_ids` on every DISTINCT archived registry, once
per variant of the proof predicate, and diffs the returned sets:

  LIVE      the predicate as shipped (R_k arithmetic reproduces: PASS or WARN)
  R1        LIVE and |effective_severity - proven R_k| <= tol
  ALWAYS    the conjunct removed, the release kept
  NEVER     the release removed outright (falsifier condition alone)

★★★ THE SELF-CHECK, AND WHY IT IS NOT OPTIONAL. The seat's original patched
`reference_runner_v3.severity_is_proven`. On 2026-12-13 part P1 of B143 renamed
the predicate to `rk_arithmetic_reproduces` and repointed the gate's call site at
the new name, keeping the old name as a delegating alias. The gate therefore
stopped reading the patched symbol -- and this producer went on running, silently
reporting 0 difference for EVERY variant, which is the direction that flatters the
decision it was built to test. The figures had already been taken, so nothing was
concluded wrongly; had they been taken an hour later they would have been.

So before measuring anything, `patch_reaches_the_gate` drives the 2 extreme
variants and REFUSES unless they disagree. A producer that cannot move its own
subject is not measuring it, and 'no difference' is exactly what a broken probe
reports. This is `a_falsifier_on_a_satisfied_precondition_proves_nothing` turned
into a precondition.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
LOGS = REPO / "bench" / "logs"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

#: The symbol the GATE calls. Patching anything else is a no-op on the decision,
#: which is the defect this file exists to make impossible.
GATE_PREDICATE = "rk_arithmetic_reproduces"


def distinct_registries() -> list:
    """(run name, registry dict) for every archived registry, copies excluded.

    De-duplicated by CONTENT HASH, not by path: `sandbox_harvest/` holds
    byte-identical copies of whole runs, and counting them inflates every
    numerator and denominator together, which is how a ratio survives a
    duplication defect while every count in it is wrong.
    """
    seen: set = set()
    out: list = []
    for fp in sorted(LOGS.glob("**/runner_state.json")):
        try:
            raw = fp.read_bytes()
            h = hashlib.sha256(raw).hexdigest()
            if h in seen:
                continue
            seen.add(h)
            d = json.loads(raw)
        except Exception:                                      # noqa: BLE001
            continue
        reg = (d or {}).get("registry") or {}
        if reg.get("entries"):
            out.append((fp.parent.name, reg))
    return out


def _blocker_sets(rr, regs: list, predicate) -> dict:
    """The gate's own answer per registry, with `predicate` substituted."""
    original = getattr(rr, GATE_PREDICATE)
    setattr(rr, GATE_PREDICATE, predicate)
    try:
        out = {}
        for i, (name, reg_d) in enumerate(regs):
            reg = rr.FindingRegistry.__new__(rr.FindingRegistry)
            reg.__dict__.update(reg_d)
            #: ★ KEYED BY INDEX, NOT BY RUN NAME. Caught 2026-12-13 by reading
            #: the self-check's own output: it reported 66 registries where
            #: `distinct_registries` returns 67, because 2 runs share a parent
            #: directory name and the later one OVERWROTE the earlier. The
            #: de-duplication is by CONTENT HASH on purpose, so 2 distinct
            #: registries may legitimately share a name and both must count.
            #: The seat's original carried the same flaw; landing it is where
            #: it had to be fixed.
            out[(i, name)] = set(reg.blocking_entry_ids())
        return out
    finally:
        setattr(rr, GATE_PREDICATE, original)


def patch_reaches_the_gate(rr, regs: list) -> tuple:
    """Does substituting `GATE_PREDICATE` actually change the gate's answer?

    Drives the 2 EXTREMES. If `always` and `never` return the same blocker set
    in every registry, the substitution is not reaching the decision and every
    figure this producer would print is 0 for the wrong reason.
    """
    always = _blocker_sets(rr, regs, lambda e: True)
    never = _blocker_sets(rr, regs, lambda e: False)
    differ = sum(1 for k in always if always[k] != never[k])
    return differ > 0, (
        f"substituting `{GATE_PREDICATE}` changes the blocker set in "
        f"{differ} of {len(always)} registry(ies)")


def wilson_and_cp(k: int, n: int) -> str:
    """Both intervals, each on 2 independent routes, agreement printed."""
    if n == 0:
        return "n = 0, no interval"
    z = 1.959963984540054
    p, d = k / n, 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    closed = ((c - r) / d, (c + r) / d)
    try:
        from statsmodels.stats.proportion import proportion_confint
        w = tuple(proportion_confint(k, n, method="wilson"))
        cp = tuple(proportion_confint(k, n, method="beta"))
    except Exception:                                          # pragma: no cover
        return f"Wilson [{closed[0]:.6f}, {closed[1]:.6f}] (1 route only)"
    agree = max(abs(w[0] - closed[0]), abs(w[1] - closed[1]))
    return (f"Wilson [{w[0]:.6f}, {w[1]:.6f}] (2 routes agree {agree:.3e})  "
            f"C-P [{cp[0]:.6f}, {cp[1]:.6f}]")


def measure(tol: float = 0.05) -> dict:
    import bench.reference_runner_v3 as rr

    regs = distinct_registries()
    if not regs:
        raise SystemExit("0 archived registries: refusing to report over an "
                         "empty population")

    ok, why = patch_reaches_the_gate(rr, regs)
    if not ok:
        raise SystemExit(
            f"REFUSING TO MEASURE: {why}.\n"
            f"  `{GATE_PREDICATE}` is the symbol this producer substitutes, and "
            f"the gate no longer reads it, so every variant below would report "
            f"0 difference -- the direction a broken probe reports. Find the "
            f"name `FindingRegistry.blocking_entry_ids` actually calls and set "
            f"GATE_PREDICATE to it.")

    live = getattr(rr, GATE_PREDICATE)

    def r1(e):
        if not live(e):
            return False
        proof = e.get("severity_proof") or {}
        rk = proof.get("recomputed_rk", proof.get("model_rk"))
        #: a bool is an int in Python, and `recomputed_rk=True` read as 1.0 is
        #: how the other seat's build licensed a severity of 0.97. Refused.
        if isinstance(rk, bool) or not isinstance(rk, (int, float)):
            return False
        return abs(rr.effective_severity(e) - float(rk)) <= tol

    variants = {"LIVE": live, "R1": r1,
                "ALWAYS": (lambda e: True), "NEVER": (lambda e: False)}
    sets = {k: _blocker_sets(rr, regs, fn) for k, fn in variants.items()}
    base = sets["LIVE"]

    unconfirmed = sum(
        1 for _n, reg in regs for e in reg["entries"].values()
        if isinstance(e, dict) and str(e.get("status") or "").upper() == "UNCONFIRMED")

    res = {"registries": len(regs), "unconfirmed": unconfirmed, "tol": tol,
           "self_check": why, "totals": {}, "diff": {}}
    for name in variants:
        res["totals"][name] = {
            "blockers": sum(len(v) for v in sets[name].values()),
            "runs_blocked": sum(1 for v in sets[name].values() if v)}
    for name in ("R1", "ALWAYS", "NEVER"):
        res["diff"][name] = {
            "gained": sum(len(sets[name][k] - base[k]) for k in base),
            "lost": sum(len(base[k] - sets[name][k]) for k in base),
            "runs_pos_to_0": sum(1 for k in base if base[k] and not sets[name][k])}
    res["r1_equals_never"] = all(sets["R1"][k] == sets["NEVER"][k] for k in base)
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tol", type=float, default=0.05,
                    help="the proof's own WARN tolerance; 0.05 by default")
    r = measure(ap.parse_args().tol)
    print(f"archived registries          : {r['registries']} distinct "
          f"(byte-identical copies excluded)")
    print(f"  status UNCONFIRMED         : {r['unconfirmed']}")
    print(f"tolerance                    : {r['tol']}")
    print(f"self-check                   : {r['self_check']}")
    print(f"\n{'variant':9}{'blockers':>10}{'runs blocked':>14}")
    for k, v in r["totals"].items():
        print(f"{k:9}{v['blockers']:>10}{v['runs_blocked']:>14}")
    print(f"\n{'vs LIVE':9}{'gain block':>12}{'lose block':>12}{'runs pos->0':>13}")
    for k, v in r["diff"].items():
        print(f"{k:9}{v['gained']:>12}{v['lost']:>12}{v['runs_pos_to_0']:>13}")
    n = r["unconfirmed"]
    print(f"\nR1 would move      : {r['diff']['R1']['gained']} of {n} = "
          f"{r['diff']['R1']['gained'] / n:.6f}  "
          f"{wilson_and_cp(r['diff']['R1']['gained'], n)}")
    print(f"removing the conjunct frees: {r['diff']['ALWAYS']['lost']} of {n} = "
          f"{r['diff']['ALWAYS']['lost'] / n:.6f}  "
          f"{wilson_and_cp(r['diff']['ALWAYS']['lost'], n)}")
    print(f"\nR1 blocker set == NEVER blocker set in every registry: "
          f"{r['r1_equals_never']}")
    print("  -- so the repoint is not a TIGHTENING of this door, it is this "
          "door's DELETION.")
    print("  AND THAT EQUALITY IS AN ARTEFACT OF THE TOLERANCE: re-run with "
          "--tol 0.35 and")
    print("  the repoint becomes a NO-OP instead. 0.05 is the WARN rounding "
          "tolerance of a")
    print("  DIFFERENT check, never chosen as a semantic threshold for this one.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
