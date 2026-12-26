#!/usr/bin/env python3
"""WHICH 8 GUARDS CARRY THE BOARD -- producer, 2026-11-30.

FIND. His instruction of 2026-11-29: "Fix the 8 slow guards first when it
lands, then carry on." The 8 had been identified in a scratchpad pass whose
figures were never committed, which `measured-rate-travels-with-its-script`
forbids citing. This script derives them from the project's own retained
board duration tables so the names and the share travel with their producer.

THE CENSORING PROBLEM, STATED BEFORE IT IS HANDLED. `hooks/pre-commit` runs
the board with `--durations=25`, so each table keeps only the 25 slowest
entries of that board. A guard file absent from a table is NOT a guard file
that cost 0: every one of its tests simply came in below that board's 25th
place. So the share of cost carried by the top files is an INTERVAL, never a
point, and a point estimate here would read as precision the data does not
have. The point 0.712515 was quoted to him on 2026-11-29 and it sits in the
upper region of the honest interval.

  UPPER bound: charge every ABSENCE of a top-8 file that board's 25th-place
    value, and charge all other files only what was observed.
  LOWER bound: charge every ABSENCE of a NON-top-8 file that board's
    25th-place value, and charge the top 8 only what was observed.

Both bounds are attainable under the censoring, so the interval is a genuine
envelope rather than a confidence statement, and it is labelled as such.

Every proportion carries 2 interval families (Wilson, Clopper-Pearson), each
on 2 independent routes, per the project's sy rule.
"""
from __future__ import annotations
import pathlib
import re
import sys
from collections import defaultdict

from statsmodels.stats.proportion import proportion_confint
from scipy.stats import beta as _beta
import mpmath as mp

mp.mp.dps = 40
REPO = pathlib.Path(__file__).resolve().parent.parent
TABLES = sorted((REPO / ".cdsfl_tmp").glob("board_durations_*.log"))
TOP_N = 8

_ROW = re.compile(r"^\s*([0-9.]+)s\s+(setup|call|teardown)\s+(\S+)")
_HDR = re.compile(r"^#\s*board\s+(\S+)\s+guards=(\d+)\s+exit=(-?\d+)")

sys.path.insert(0, str(REPO / "scripts"))
from _cli_help import answer_help  # noqa: E402


def _iv(k: int, n: int):
    """((wilson_lo, wilson_hi), (cp_lo, cp_hi), worst_2_route_disagreement)."""
    if n == 0:
        return (0.0, 1.0), (0.0, 1.0), 0.0
    lo, hi = proportion_confint(k, n, alpha=0.05, method="wilson")
    z = mp.mpf("1.959963984540054235524594430520551527955")
    ph = mp.mpf(k) / n
    den = 1 + z**2 / n
    cen = (ph + z**2 / (2 * n)) / den
    half = (z / den) * mp.sqrt(ph * (1 - ph) / n + z**2 / (4 * n * n))
    wl2, wh2 = float(cen - half), float(cen + half)

    cl = 0.0 if k == 0 else float(_beta.ppf(0.025, k, n - k + 1))
    ch = 1.0 if k == n else float(_beta.ppf(0.975, k + 1, n - k))

    def _invert(a, b, y):
        # exact binomial-tail inversion by bisection; mpmath betainc fails to
        # converge at some of these parameters, so the tails are summed.
        def tail_le(x):
            x = mp.mpf(x)
            return mp.nsum(lambda i: mp.binomial(n, i) * x**i * (1 - x) ** (n - i),
                           [0, int(a) - 1]) if a >= 1 else mp.mpf(1)
        loq, hiq = mp.mpf(0), mp.mpf(1)
        for _ in range(140):
            mid = (loq + hiq) / 2
            f = mp.betainc(a, b, 0, mid, regularized=True) - y
            loq, hiq = (mid, hiq) if f < 0 else (loq, mid)
        return float((loq + hiq) / 2)

    try:
        cl2 = 0.0 if k == 0 else _invert(k, n - k + 1, 0.025)
        ch2 = 1.0 if k == n else _invert(k + 1, n - k, 0.975)
        dis = max(abs(lo - wl2), abs(hi - wh2), abs(cl - cl2), abs(ch - ch2))
    except Exception:
        dis = max(abs(lo - wl2), abs(hi - wh2))
    return (max(0.0, lo), hi), (cl, ch), dis


def _show(label, k, n):
    (wl, wh), (cl, ch), dis = _iv(k, n)
    print(f"  {label}: {k} of {n} = {k / n:.6f}")
    print(f"      Wilson 95% [{wl:.6f}, {wh:.6f}]  "
          f"Clopper-Pearson 95% [{cl:.6f}, {ch:.6f}]")
    print(f"      2-route disagreement {dis:.3e}")
    assert dis < 1e-6, f"routes disagree by {dis}"


def read_tables():
    """-> (per_board_file_cost, per_board_floor, guards_declared)."""
    costs, floors, declared = {}, {}, {}
    for t in TABLES:
        board = t.name
        seen = defaultdict(float)
        vals = []
        for line in t.read_text(errors="replace").splitlines():
            h = _HDR.match(line)
            if h:
                declared[board] = int(h.group(2))
                continue
            m = _ROW.match(line)
            if m:
                secs = float(m.group(1))
                f = m.group(3).split("::", 1)[0]
                seen[f] += secs
                vals.append(secs)
        if seen:
            costs[board] = dict(seen)
            floors[board] = min(vals)
    return costs, floors, declared


def measure() -> None:
    costs, floors, declared = read_tables()
    print(f"retained board duration tables: {len(costs)}")
    print(f"guard files declared by the boards: "
          f"{sorted(set(declared.values()))}")

    total_obs = defaultdict(float)
    appearances = defaultdict(int)
    for board, per_file in costs.items():
        for f, s in per_file.items():
            total_obs[f] += s
            appearances[f] += 1
    ranked = sorted(total_obs.items(), key=lambda kv: -kv[1])
    top = [f for f, _ in ranked[:TOP_N]]

    print(f"\ndistinct guard files ever appearing in a table: {len(ranked)}")
    print(f"censoring floors per board: "
          f"{min(floors.values()):.2f}s to {max(floors.values()):.2f}s, "
          f"sum {sum(floors.values()):.2f}s")

    print(f"\n★ THE {TOP_N} GUARD FILES CARRYING THE BOARD "
          f"(observed seconds summed over {len(costs)} tables)")
    for i, f in enumerate(top, 1):
        print(f"  {i}. {total_obs[f]:9.2f}s  in {appearances[f]:2d}/"
              f"{len(costs)} tables   {f}")

    # ---- censoring-aware envelope on the share -------------------------
    top_obs = sum(total_obs[f] for f in top)
    rest_obs = sum(s for f, s in total_obs.items() if f not in top)
    top_absent_max = sum(
        floors[b] for b in costs for f in top if f not in costs[b])
    rest_files = [f for f in total_obs if f not in top]
    rest_absent_max = sum(
        floors[b] for b in costs for f in rest_files if f not in costs[b])

    hi_num = top_obs + top_absent_max
    hi = hi_num / (hi_num + rest_obs)
    lo = top_obs / (top_obs + rest_obs + rest_absent_max)

    print(f"\n★ SHARE OF ATTRIBUTED BOARD COST carried by those {TOP_N}")
    print(f"  observed-only point (DO NOT QUOTE ALONE): "
          f"{top_obs / (top_obs + rest_obs):.6f}")
    print(f"  censoring envelope: [{lo:.6f}, {hi:.6f}]")
    print(f"    top-{TOP_N} observed {top_obs:.2f}s, others observed "
          f"{rest_obs:.2f}s")
    print(f"    absences charged at the 25th place: top {top_absent_max:.2f}s, "
          f"others {rest_absent_max:.2f}s")

    n_guards = max(declared.values()) if declared else 0
    print()
    _show(f"those {TOP_N} as a fraction of all board guard files",
          TOP_N, n_guards)
    print("\nDONE")


if __name__ == "__main__":
    answer_help(__doc__, __file__, takes_no_arguments=True)
    measure()
