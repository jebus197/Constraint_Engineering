#!/usr/bin/env python3
"""What do the guards that cannot finish inside a cap cost the full suite?

HIS QUESTION, 2026-12-14, on where to draw the line: *"surely there must come a
point when sanity should prevail? So in formal standard/conventional software
engineering terms, how in cases like this is 'sane' defined?"*

WHAT THIS MEASURES. 3 guard files each exceeded a 400 s cap on 2026-12-14 and
were killed by process group. Against the suite's declared per-file mean they
are enormously over-represented in cost while being a negligible share of the
population. That ratio is the quantity a sizing decision needs.

★ EVERY FIGURE HERE IS A FLOOR, NOT AN ESTIMATE, AND THE DISTINCTION IS THE
POINT. All 3 runs were KILLED at the cap, so their true durations are unknown
and unbounded above. A floor has no upper confidence bound at all, and reporting
one as though it were a measurement is the error this project records as
`a cost model can rest on a single observation`. No interval is quoted on the
cost share for exactly that reason; the POPULATION share is a census of 2 fully
enumerated counts and carries no interval either.
"""
from __future__ import annotations
import argparse
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]

#: The declared per-file mean the project injects on every turn.
SUITE_MEAN_S = 16.884
#: Each of these was killed at this cap on 2026-12-14. A FLOOR on each.
CAP_S = 400.0
UNJUDGEABLE = ("test_precommit_gate_cost_2026-09-10.py",
               "test_scripts_are_reached_2026-09-11.py",
               "test_operational_scripts.py")


def guard_files() -> list:
    """Every test_*.py under bench/tests -- the suite's own population."""
    d = REPO / "bench" / "tests"
    return sorted(p.name for p in d.glob("test_*.py"))


def board_members() -> set:
    """The commit gate's GUARDS list, PARSED -- never a substring of the hook.

    ★ THIS WAS A SUBSTRING TEST UNTIL 2026-12-15 AND BOTH FREE SEATS REFUTED IT
    INDEPENDENTLY. `name in hook.read_text()` reported
    `test_precommit_gate_cost_2026-09-10.py` as ON the board on the strength of
    ONE occurrence at `hooks/pre-commit:487` -- inside a COMMENT. The parsed list
    holds 370 entries and contains none of the 3 slow guards, so the true figure
    is 0 of 3 and the figure quoted to him was 1 of 3.

    A MENTION IS NOT MEMBERSHIP, which is this project's own recorded lesson and
    which the commentary around this very producer quoted hours before the
    producer committed it. That is the whole argument for parsing.
    """
    import re
    hook = REPO / "hooks" / "pre-commit"
    if not hook.is_file():
        return set()
    text = hook.read_text(encoding="utf-8")
    m = re.search(r'GUARDS="([^"]*)"', text, re.S) or re.search(r"GUARDS='([^']*)'", text, re.S)
    if not m:
        return set()
    return {x.strip().rsplit("/", 1)[-1] for x in m.group(1).split()
            if x.strip().endswith(".py")}


def on_commit_board(name: str) -> bool:
    """Is this file a MEMBER of the parsed GUARDS list?"""
    return name in board_members()


def figures() -> dict:
    import mpmath as mp
    mp.mp.dps = 30
    n = len(guard_files())
    mean = mp.mpf(repr(SUITE_MEAN_S))
    cap = mp.mpf(repr(CAP_S))
    total = mp.mpf(n) * mean
    floor_cost = mp.mpf(len(UNJUDGEABLE)) * cap
    return {
        "guard_files": n,
        "suite_mean_s": float(mean),
        "suite_total_h": float(total / 3600),
        "unjudgeable": len(UNJUDGEABLE),
        "cap_s": float(cap),
        "times_the_mean_floor": float(cap / mean),
        "cost_floor_s": float(floor_cost),
        "cost_share_floor": float(floor_cost / total),
        "population_share": float(mp.mpf(len(UNJUDGEABLE)) / n),
        "over_representation_floor": float((floor_cost / total) /
                                           (mp.mpf(len(UNJUDGEABLE)) / n)),
        "on_commit_board": [f for f in UNJUDGEABLE if on_commit_board(f)],
    }


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv[1:])
    import sympy as sp
    f = figures()
    if args.json:
        import json
        print(json.dumps(f, indent=2)); return 0
    print("=" * 74)
    print("WHAT THE UNJUDGEABLE GUARDS COST -- every cost figure is a FLOOR")
    print("=" * 74)
    print(f"\n  guard files in the suite      : {f['guard_files']}")
    print(f"  declared per-file mean        : {f['suite_mean_s']:.3f} s")
    print(f"  full suite at that mean       : {f['suite_total_h']:.3f} h")
    print(f"\n  files killed at the {f['cap_s']:.0f} s cap  : {f['unjudgeable']}")
    for u in UNJUDGEABLE:
        print(f"      {'ON BOARD ' if on_commit_board(u) else 'suite only'}  {u}")
    print(f"\n  each is AT LEAST              : {f['times_the_mean_floor']:.1f}x the mean")
    print(f"  their cost floor              : {f['cost_floor_s']:.0f} s = "
          f"{f['cost_floor_s']/60:.1f} min of EVERY full suite")
    print(f"  cost share FLOOR              : {f['cost_share_floor']:.6f}")
    print(f"  population share (census)     : {f['population_share']:.6f}")
    print(f"  over-representation FLOOR     : {f['over_representation_floor']:.1f}x")
    # 2nd route on the headline ratio, per the 2-tool rule
    sym = sp.Float(f['cost_floor_s']) / (sp.Integer(f['guard_files']) * sp.Float(SUITE_MEAN_S))
    print(f"\n  cost share, SymPy             : {float(sym):.6f}")
    print(f"  agreement with mpmath         : {abs(float(sym) - f['cost_share_floor']):.2e}")
    print("\n  NO INTERVAL IS QUOTED, deliberately. The cost figures are floors from")
    print("  runs killed at a cap, so they have no upper bound; the population share")
    print("  is a census of 2 enumerated counts, so it has no sampling error. An")
    print("  interval on either would be decoration rather than evidence.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
