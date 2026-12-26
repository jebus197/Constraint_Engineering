"""What it costs to LAND 1 batch, which is not the mean board duration.

Destination: `scripts/`. Lands with the batch of 2026-11-24.

★ WHY THIS EXISTS. `scripts/what_the_commit_gate_actually_costs_over_time_2026-11-08.py`
reports the MEAN board and the REFUSAL RATE as separate figures, and both CLAUDE.md
files pin the mean. Neither carries the quantity a plan actually needs: a board that
REFUSES does not land the batch, so the boards required are geometric in the refusal
rate and the expected cost is the mean divided by the PASS rate. On 2026-11-24 the
mean read 35.63 min while the expected cost of landing 1 batch was 70.67 min -- a
factor of 1.983607 that no pinned figure expressed.

★ AND THE STATED LIMIT, WHICH IS THE PART A READER NEEDS. The geometric model assumes
boards are INDEPENDENT with a CONSTANT refusal probability. They are not: each
refusal is followed by a repair aimed at the named failure, so the conditional
probability of the next board refusing is not the marginal historical rate. The
figure is therefore the right expectation for a RANDOMLY CHOSEN batch and an
over-estimate for a batch whose known failures have just been repaired. It is
reported as such, and `assumes_independent_boards` is printed as True so no caller
can quote the number without the assumption.

Figures are cross-verified on 2 routes throughout: SymPy against a NumPy simulation
for the expectation, and mpmath against the closed form for the arithmetic.
"""
from __future__ import annotations

import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"

#: Below this a row is INDETERMINATE, not a fast refusal: a board killed by hand
#: records a short duration and exit 1, shape-identical to a refusal. Matching the
#: sibling producer's constant rather than re-choosing it.
INTERRUPTED_UNDER_SECONDS = 120


def determinate_rows(path: pathlib.Path = LEDGER) -> list[dict]:
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        dur = d.get("duration_s") or d.get("seconds") or d.get("elapsed_s")
        if dur is None:
            continue
        try:
            dur = float(dur)
        except Exception:
            continue
        if dur < INTERRUPTED_UNDER_SECONDS:
            continue
        d["_dur"] = dur
        out.append(d)
    return out


def refused(row: dict) -> bool:
    """A board REFUSED iff its recorded exit code is non-zero."""
    for k in ("exit", "exit_code", "rc", "returncode"):
        if k in row:
            try:
                return int(row[k]) != 0
            except Exception:
                return False
    return False


def expected_boards(p: float):
    """E[boards to land 1 batch], derived rather than asserted.

    Returns (closed_form_value, sympy_expression, simulated_value).
    """
    import numpy as np
    import sympy as sp

    E, pp = sp.symbols("E p")
    sol = sp.solve(sp.Eq(E, 1 + pp * E), E)
    if len(sol) != 1:
        raise AssertionError(f"the recurrence did not solve uniquely: {sol}")
    closed = sp.simplify(sol[0])
    if sp.simplify(closed - 1 / (1 - pp)) != 0:
        raise AssertionError(f"{closed} is not the reciprocal of the pass rate")
    val = float(closed.subs(pp, sp.Rational(round(p * 10**9), 10**9)))

    rng = np.random.default_rng(20261124)
    sim = float(rng.geometric(1 - p, size=200_000).mean())
    return val, closed, sim


def main(argv: list[str] | None = None) -> int:
    rows = determinate_rows()
    if not rows:
        print("REFUSED: the durations ledger is absent or holds 0 determinate rows.")
        print("  It is UNVERSIONED, so a fresh clone has none. Nothing is computed.")
        return 2

    import mpmath as mp
    import statsmodels.stats.proportion as smp

    n = len(rows)
    durs = [r["_dur"] for r in rows]
    mean = sum(durs) / n
    k = sum(1 for r in rows if refused(r))
    p = k / n

    print("=" * 74)
    print("WHAT IT COSTS TO LAND 1 BATCH")
    print("=" * 74)
    print(f"  determinate boards        : {n}")
    print(f"  mean board                : {mean:.6f} s = {mean/60:.4f} min")
    print(f"  refused                   : {k} of {n} = {p:.6f}")
    lo, hi = smp.proportion_confint(k, n, 0.05, method="wilson")
    print(f"    Wilson 95 per cent      : [{lo:.6f}, {hi:.6f}]")
    print(f"  pass rate                 : {1-p:.6f}")

    val, expr, sim = expected_boards(p)
    print(f"\n  SymPy solves E = 1 + p*E  : E = {expr}")
    print(f"  E[boards to land 1 batch] : {val:.6f}")
    print(f"  NumPy simulation, 200,000 : {sim:.6f}  agree to {abs(sim-val):.6f}")

    cost = val * mean
    mp.mp.dps = 30
    chk = float(mp.mpf(mean) / (1 - mp.mpf(k) / mp.mpf(n)))
    print(f"\n  E[time to land 1 batch]   : {cost:.6f} s")
    print(f"                            = {cost/60:.4f} min = {cost/3600:.4f} h")
    print(f"  mpmath cross-check        : {chk:.6f} s, agree to {abs(chk-cost):.3e}")

    #: ★ PROPAGATE THE INTERVAL, because a planning figure quoted as a point
    #: estimate hides that its own refusal rate is a proportion over 122 boards.
    #: The map p -> 1/(1-p) is strictly increasing on [0, 1), so the interval on
    #: the boards is the image of the interval on p -- no simulation needed, and
    #: that monotonicity is asserted rather than assumed.
    import sympy as _sp
    _p = _sp.Symbol("p", positive=True)
    _d = _sp.diff(1 / (1 - _p), _p)
    assert _sp.simplify(_d - 1 / (1 - _p) ** 2) == 0, "the derivative moved"
    assert _d.subs(_p, _sp.Rational(1, 2)) > 0, "1/(1-p) is not increasing at p=1/2"
    b_lo, b_hi = 1 / (1 - lo), 1 / (1 - hi)
    print("\n  propagating the refusal interval through 1/(1-p), which SymPy")
    print("  confirms is strictly increasing (derivative 1/(1-p)**2 > 0):")
    print(f"    E[boards] runs  {b_lo:.6f} to {b_hi:.6f}")
    print(f"    E[minutes] runs {b_lo*mean/60:.4f} to {b_hi*mean/60:.4f}")
    print(f"    so the point estimate spans a factor of {b_hi/b_lo:.6f}")
    print("  A PLAN MUST USE THE INTERVAL. The point estimate is the midpoint of")
    print("  nothing: it is 1/(1-p) at a single p that is itself an estimate.")

    print("\n  assumes_independent_boards: True")
    print("  THE STATED LIMIT: each refusal is followed by a repair aimed at the")
    print("  named failure, so the conditional probability of the NEXT board")
    print("  refusing is not this marginal rate. This figure is the expectation")
    print("  for a RANDOMLY CHOSEN batch and an OVER-ESTIMATE for one whose known")
    print("  failures have just been repaired. It must not be quoted without it.")
    print("\n  NOT MEASURED: whether larger batches refuse more often. The ledger")
    print("  records no batch size, so that question is unanswerable from it.")
    return 0


if __name__ == "__main__":
    from _cli_help import answer_help   # scripts/ is sys.path[0] when run directly
    answer_help(__doc__, __file__)
    sys.exit(main())
