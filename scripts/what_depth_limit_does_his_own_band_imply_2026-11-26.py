#!/usr/bin/env python3
"""WHAT DEPTH LIMIT DOES HIS OWN STATED BAND IMPLY? Derived, not chosen.

★ HIS RULING, 2026-11-26: *"Build it now. I accept the model's recommedations."*
("recommedations" is "recommendations".) The `cc2` seat's minimal sufficient
repair, from the joint round `termination_and_tests_2026-11-25_joint`: every new
entry records its PARENT, a DEPTH follows, and an on-path finding deeper than a
limit D escalates to him instead of being worked.

★ HE DID NOT GIVE D, AND D IS NOT HIS TO GIVE. Under his standing goal a hard or
contested judgement is explicitly NOT one of his 4 reserved categories. So it is
derived here from a band HE DID state, rather than picked because it looks round.

★ THE ARITHMETIC THE CHOICE RESTS ON. A branching process truncated at depth D
has expected total progeny per founding item `sum_{i=0..D} m**i`, FINITE for every
offspring mean m -- which is the whole point, since the measured m of 1.201201 is
above 1 and the untruncated process has INFINITE expected total. Multiply by the
number of founding items to get expected total work.

★ HIS BAND. He has repeatedly described the work as a list of **12 to 20 items**,
and that phrase is the only numeric target for list SIZE he has ever given. So:
choose the LARGEST D whose expected total on-path work still fits inside it.

HYPOTHESIS: the band selects a single D unambiguously at its strict end.
FALSIFIED BY: the band admitting every D up to 10, which would mean it places no
useful constraint and D must be argued some other way.

★ WHAT IT FINDS IS SAID IN WORDS AND NOT WITH THE EXIT CODE, since 2026-12-24. The
answer moves as entries are raised and closed: with 1 entry on the path instead of 2
it is 5 and not 3, and on a finished list there is nothing to limit. None of that is
a fault in this program, so it ends with 0 and says how today's answer stands to the
limit in use (`DEPTH_LIMIT` in `scripts/task_list_markers.py`).
"""
from __future__ import annotations
import pathlib, subprocess, sys

for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

REPO = pathlib.Path(__file__).resolve().parents[1]
BAND_LO, BAND_HI = 12, 20


def on_path_now() -> int:
    """The live on-path count, from the seat's own falsifier rather than recounted."""
    r = subprocess.run([sys.executable,
                        str(REPO / "scripts/goal_scoped_stop_and_board_tiers_2026-11-25.py")],
                       capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise SystemExit(f"the seat's falsifier exited {r.returncode}")
    for line in r.stdout.splitlines():
        s = line.strip()
        if s.startswith("on the path to B20"):
            return int(s.split(":", 1)[1].strip().split()[0])
    raise SystemExit("could not read the on-path count; refusing to guess")


def markers():
    """The project's own reader of the task list, loaded under a name of its own."""
    import importlib.util
    import sys as _sys
    here = pathlib.Path(__file__).resolve().parent
    sp_ = importlib.util.spec_from_file_location(
        "_tlm_depth", here / "task_list_markers.py")
    tlm = importlib.util.module_from_spec(sp_)
    _sys.modules["_tlm_depth"] = tlm
    sp_.loader.exec_module(tlm)
    return tlm


def live_counts() -> tuple:
    """Entries created and closed, from the list itself.

    `created` is every entry the parser finds and `closed` is every entry in a
    settled state, so the offspring mean is derived from the record on every run
    rather than from 2 literals that must be remembered and were not.
    """
    entries = markers().parse_entries()
    settled = sum(1 for e in entries
                  if (e.state or "") in ("DONE", "WITHDRAWN", "DEPRECATED"))
    if not entries or settled == 0:
        raise SystemExit(
            "REFUSING TO REPORT: the task list parsed to "
            f"{len(entries)} entries and {settled} settled, so the offspring "
            "mean has no denominator and the sweep would be meaningless.")
    return len(entries), settled


def offspring(created: int, closed: int) -> tuple:
    """How many new entries 1 worked entry leads to: (lowest, highest, middle), exact."""
    import sympy as sp
    lo = sp.Rational(created - BAND_HI, closed)
    hi = sp.Rational(created - BAND_LO, closed)
    return lo, hi, (lo + hi) / 2


def depths(m, z0: int) -> tuple:
    """(1 row for each depth limit, the largest one inside 12, the largest inside 20).

    A row is the limit D, the sum of m**i up to it, and the work expected from `z0`
    entries on the path.
    """
    import mpmath as mp
    rows = []
    for D in range(0, 12):
        tot = sum(m ** k for k in range(D + 1))
        #: 2nd route, arbitrary precision, on the SAME quantity
        mp.mp.dps = 25
        tot2 = sum(mp.mpf(float(m)) ** k for k in range(D + 1))
        assert abs(float(tot) - float(tot2)) < 1e-9, (D, float(tot), float(tot2))
        rows.append((D, float(tot), float(tot) * z0))
    return (rows, max((D for D, _t, w in rows if w <= BAND_LO), default=None),
            max((D for D, _t, w in rows if w <= BAND_HI), default=None))


def checked_by_z3(m, z0: int, rows: list, strict) -> bool:
    """Whether z3 finds no larger limit inside the strict end than `strict` (None: no limit
    at all fits). It says what it was asked, and what it found."""
    import z3

    #: z3 ON THE DECISIVE PROPERTY, which is not the arithmetic but the CHOICE:
    #: is the chosen D the unique largest integer satisfying the strict bound?
    D = z3.Int("D")
    s = z3.Solver()
    #: encode sum_{i=0..D} m^i * z0 <= BAND_LO for the integer candidates, by
    #: asserting the explicit totals rather than a symbolic power, because z3's
    #: nonlinear real arithmetic over a rational base is not the right tool and
    #: pretending otherwise would be a verification that passes for the wrong reason.
    #: ★ z3 EVALUATES THE INEQUALITY ITSELF. The first version of this block
    #: asserted `z3.BoolVal(w <= BAND_LO)` -- booleans ALREADY COMPUTED in
    #: Python -- and then asked for a `D` greater than `strict`, where `strict`
    #: is defined as the maximum of exactly those booleans. Unsat was therefore
    #: guaranteed by construction and the step corroborated nothing, which is
    #: `feedback_a_verification_can_pass_for_the_wrong_reason`. Reported by the
    #: free `fable` seat and reproduced before repair. Now the totals are built
    #: as z3 RATIONALS and z3 performs the comparison, so if the Python
    #: arithmetic above were wrong the 2 routes would DISAGREE.
    num, den = m.p, m.q
    zm = z3.Q(num, den)
    z0q = z3.Q(z0, 1)
    band_lo = z3.Q(BAND_LO, 1)
    constraints = []
    for d, _t, _w in rows:
        total = z0q * sum((zm ** k for k in range(d + 1)), z3.Q(0, 1))
        constraints.append(z3.And(D == d, total <= band_lo))
    s.add(z3.Or(*constraints))
    s.add(D > (-1 if strict is None else strict))
    verdict = s.check()
    print("z3, SECOND TOOL ON THE SELECTION ITSELF")
    print(f"  m as a z3 rational: {num}/{den}; z3 computes each total and the "
          f"comparison, so it can contradict the SymPy table above")
    print(f"  asking for a D GREATER than {strict} that still fits the strict band: {verdict}")
    if verdict == z3.unsat:
        print(f"  UNSAT -- {strict} is the LARGEST admissible depth limit at the strict end")
        print("  on z3's OWN arithmetic, independently of the table.")
    else:
        print(f"  SAT -- witness {s.model()}; the 2 routes DISAGREE and the table is suspect")
    print()
    return verdict == z3.unsat


def main() -> int:
    #: ★ READ FROM THE LIST, NOT TYPED. These were `created, closed = 416, 333`
    #: until 2026-11-26, directly beneath a banner saying every input comes
    #: "from the record rather than from memory" -- and 416 had already gone
    #: stale against a live 418. Found by the free `fable` seat. The 2 counts
    #: now come from the parser, so the sweep cannot drift from the list again.
    created, closed = live_counts()
    m_lo, m_hi, m = offspring(created, closed)
    z0 = on_path_now()
    in_use = markers().DEPTH_LIMIT

    print("THE INPUTS, each from the record rather than from memory")
    print(f"  entries created {created}, closed {closed}")
    print(f"  offspring mean m          : {float(m_lo):.6f} to {float(m_hi):.6f}, "
          f"midpoint {float(m):.6f}  (SymPy exact {m})")
    print(f"  his stated band for the list: {BAND_LO} to {BAND_HI} items")
    print(f"  on-path founding items now: {z0}")
    print()

    rows, strict, loose = depths(m, z0)
    agreed = True
    if z0:
        print("EXPECTED TOTAL ON-PATH WORK, by depth limit")
        print(f"{'D':>3} {'sum m^i (SymPy)':>18} {'x on-path':>11} {'inside 12?':>11} "
              f"{'inside 20?':>11}")
        for D, tot, work in rows:
            print(f"{D:>3} {tot:>18.6f} {work:>11.4f} "
                  f"{str(work <= BAND_LO):>11} {str(work <= BAND_HI):>11}")
        print()
        print(f"  LARGEST D inside the band's strict end ({BAND_LO}) : {strict}")
        print(f"  LARGEST D inside the band's loose  end ({BAND_HI}) : {loose}")
        print()
        agreed = checked_by_z3(m, z0, rows, strict)

    #: THE SENSITIVITY, stated because the value is a typed literal elsewhere.
    print(f"SENSITIVITY: THE ANSWER MOVES, SO {in_use} IS NOT A DERIVED CONSTANT")
    print(f"{'founding items':>15} {'largest D inside 12':>21} {'inside 20':>11}")
    for zz in range(1, 6):
        _rows, st, ls = depths(m, zz)
        print(f"{zz:>15} {str(st):>21} {str(ls):>11}")
    print("  The answer moves with the items on the path, and with the band's own low")
    print("  end, so no value of D is right for every day.")
    print()

    print("VERDICT")
    if not z0:
        today = None
        print("  NOTHING IS ON THE PATH TODAY, so there is nothing to limit.")
    elif strict is None:
        today = None
        print("  THE BAND ADMITS NO DEPTH LIMIT AT ALL, so even D=0 overshoots and the")
        print("  on-path set is already larger than his target. D must then be argued")
        print("  from something else.")
    elif loose >= 10:
        today = None
        print("  THE HYPOTHESIS IS REFUTED: the band admits every depth up to 10, so it")
        print("  places no useful constraint and D must be argued some other way.")
    else:
        today = strict
        print(f"  D = {strict}. It is the largest depth limit whose expected total on-path")
        print(f"  work, {rows[strict][2]:.4f} items from {z0} founding items, stays inside the")
        print(f"  STRICT end of the band he has stated for the list, {BAND_LO} items.")
        print(f"  At the loose end, {BAND_HI}, the band would admit D = {loose}; the strict end is")
        print("  taken because overshooting his target is the failure this exists to stop.")
    print()
    if today == in_use:
        print(f"  THE LIMIT IN USE IS {in_use}, and today's list gives the same.")
    else:
        print(f"  THE LIMIT IN USE IS {in_use}, and today's list gives "
              f"{'none' if today is None else today}. The {in_use} was")
        print("  accepted on 2026-11-26, on 416 entries, 333 closed and 2 on the path.")
        print("  Whether to move it is a decision, and nothing in the code is at fault.")
    print()
    print("★ WHAT THIS DOES NOT ESTABLISH, and it is the honest limit of the choice:")
    print("  the on-path founding count is LIVE and will move, so D derived from it is a")
    print("  snapshot, and the producer must be re-run rather than the number quoted. And")
    print("  the band itself is his description of the work, not a measurement of it, so")
    print("  this inherits that status.")
    #: What it finds is in the words above. It fails only when its 2 tools disagree.
    return 0 if agreed else 1


if __name__ == "__main__":
    raise SystemExit(main())
