#!/usr/bin/env python3
"""DOES THE PANEL'S GOAL-SCOPED STOP CONDITION ACTUALLY TERMINATE?

★ WHAT THE 2 FREE SEATS PROPOSED, independently and convergently, in round
`termination_and_tests_2026-11-25`. `cc2`: scope the stop condition to the goal.
`fable`: *"The session's stop condition should be 'no entry on the path to the
orchestrator run is movable by this session', reached through states the gates
already honour. No hook needs a code change."*

★ WHAT NEITHER SEAT DID. Neither proved it TERMINATES. Both argued it from the
hooks' behaviour, which shows the gates would allow a stop TODAY; that is not the
same claim as the work being finite. The founder's question of 2026-11-25 is the
stronger one: *"we need to know what a 'termination condition' ... should be?"*
and *"is a measured severity score enough to prevent this, or do we need
something else also?"*

★ THE FRAME IS ALREADY ESTABLISHED AND IT IS A BRANCHING PROCESS. The master task
list is a findings log AND a work queue (entry B255 THE MASTER TASK LIST IS A
FINDINGS LOG). Working an entry runs the 5-step cycle, whose FIND step produces
findings, and those findings become new entries in the SAME list the stop
condition reads. A Galton-Watson process with offspring mean m terminates with
probability 1 if and only if m <= 1, and the probability it never empties is
1 - q where q is the smallest root of q = exp(m(q-1)) for a Poisson offspring law.
Measured for the CURRENT condition: m = 1.201201 and q = 0.684838, so the work
never empties with probability 0.315162 and the expected total descendants of 1
entry is INFINITE.

HYPOTHESIS: scoping the stop to the on-path entries drops the offspring mean
BELOW 1, so the scoped process terminates with probability 1.

FALSIFIED BY: an on-path offspring mean at or above 1, which would mean working
an on-path entry produces at least 1 further ON-PATH entry on average and the
scoped condition inherits the same non-termination.

★ THE DECISIVE SUBTLETY, STATED BEFORE THE RESULT. The scoped mean is NOT the
unscoped mean times the on-path SHARE OF THE BACKLOG. That would assume a finding
produced by working an on-path entry is on-path with the backlog's base rate. The
honest bound needs the probability that a finding FROM AN ON-PATH ENTRY is itself
on-path, and the record does not label findings by their parent. So 2 bounds are
computed: a BASE-RATE estimate, and a WORST CASE in which every finding from an
on-path entry is also on-path. The worst case is the one that decides it.
"""
from __future__ import annotations
import pathlib, subprocess, sys

for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

REPO = pathlib.Path(__file__).resolve().parents[1]


def on_path_counts() -> tuple[int, int, list[str]]:
    """OPEN entries, and how many are on the path to the orchestrator run.

    DERIVED BY RUNNING THE SEAT'S OWN FALSIFIER rather than re-counting, so the
    2 producers cannot disagree. `do_not_re_derive_a_population_a_helper_defines`.
    """
    r = subprocess.run([sys.executable,
                        str(REPO / "scripts/goal_scoped_stop_and_board_tiers_2026-11-25.py")],
                       capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise SystemExit(f"the seat's falsifier exited {r.returncode}; cannot proceed")
    open_n = on_path = None
    names: list[str] = []
    for line in r.stdout.splitlines():
        s = line.strip()
        if s.startswith("open entries"):
            open_n = int(s.split(":")[1].strip())
        if s.startswith("on the path to B20"):
            rhs = s.split(":", 1)[1].strip()
            on_path = int(rhs.split()[0])
            if "[" in rhs:
                names = [x.strip(" '\"") for x in rhs[rhs.index("[") + 1:rhs.rindex("]")].split(",")]
    if open_n is None or on_path is None:
        raise SystemExit("could not read the falsifier's own figures; refusing to guess")
    return open_n, on_path, names


def main() -> int:
    import numpy as np
    from scipy.optimize import brentq
    from scipy.special import lambertw
    from statsmodels.stats.proportion import proportion_confint
    from scipy.stats import beta as sbeta
    import sympy as sp
    import mpmath as mp

    open_n, on_path, names = on_path_counts()
    print("THE POPULATION, read from the seat's own falsifier rather than recounted")
    print(f"  OPEN entries                : {open_n}")
    print(f"  on the path to B20          : {on_path}  {names}")
    if not open_n:
        print("  ON-PATH SHARE               : none, nothing is open, so nothing is left to end")
        return 0
    k, n = on_path, open_n
    lw, hw = proportion_confint(k, n, 0.05, "wilson")
    lc, hc = proportion_confint(k, n, 0.05, "beta")
    ls = 0.0 if k == 0 else float(sbeta.ppf(0.025, k, n - k + 1))
    hs = 1.0 if k == n else float(sbeta.ppf(0.975, k + 1, n - k))
    share = sp.Rational(k, n)
    print(f"  ON-PATH SHARE               : {k} of {n} = {float(share):.6f} "
          f"(SymPy exact {share})")
    print(f"      Wilson 95%              [{lw:.6f}, {hw:.6f}]")
    print(f"      Clopper-Pearson 95%     [{lc:.6f}, {hc:.6f}]  "
          f"2 routes agree {max(abs(lc-ls), abs(hc-hs)):.2e}")
    print()

    #: THE UNSCOPED OFFSPRING MEAN, from the record. 416 entries created, 333
    #: closed, against his stated initial cohort of 12 to 20 items.
    created, closed = 416, 333
    lo_cohort, hi_cohort = 12, 20
    m_lo = sp.Rational(created - hi_cohort, closed)
    m_hi = sp.Rational(created - lo_cohort, closed)
    m_mid = (m_lo + m_hi) / 2
    print("THE UNSCOPED PROCESS, which is the one running today")
    print(f"  entries created {created}, closed {closed}, initial cohort "
          f"{lo_cohort} to {hi_cohort}")
    print(f"  offspring mean m            : {float(m_lo):.6f} to {float(m_hi):.6f}, "
          f"midpoint {float(m_mid):.6f}")

    def extinction(m: float) -> tuple[float, float]:
        """q, by closed form through Lambert W AND by numerical root-finding."""
        if m <= 1:
            return 1.0, 1.0
        closed_form = float(-np.real(lambertw(-m * np.exp(-m))) / m)
        numeric = brentq(lambda q: np.exp(m * (q - 1)) - q, 1e-15, 1 - 1e-12)
        return closed_form, numeric

    cf, nm = extinction(float(m_mid))
    print(f"  P(the list ever empties)    : {cf:.6f} closed form, {nm:.6f} numeric, "
          f"agreeing to {abs(cf-nm):.2e}")
    print(f"  P(it NEVER empties)         : {1-cf:.6f}")
    #: a 3rd route on the same quantity, in arbitrary precision
    mp.mp.dps = 30
    mq = mp.findroot(lambda q: mp.e ** (mp.mpf(float(m_mid)) * (q - 1)) - q, mp.mpf("0.6"))
    print(f"  mpmath 3rd route at 30 dps  : {float(mq):.6f}  "
          f"(|diff| {abs(float(mq)-cf):.2e})")
    print(f"  expected total descendants  : INFINITE, because m > 1")
    print()

    print("THE SCOPED PROCESS, which is what the 2 seats propose")
    print("  Under the proposal a finding OFF the path is DEFERRED with a written")
    print("  reason rather than entering the stop condition's population, so only")
    print("  an ON-PATH child counts as offspring of an on-path parent.")
    print()
    base = float(m_mid) * float(share)
    print(f"  (a) BASE-RATE estimate      : m_on = m * on-path share = "
          f"{float(m_mid):.6f} * {float(share):.6f} = {base:.6f}")
    print(f"      terminates with probability 1: {base <= 1}")
    print(f"  (b) WORST CASE              : every finding from an on-path entry is")
    print(f"      itself on-path, so m_on = m = {float(m_mid):.6f}")
    print(f"      terminates with probability 1: {float(m_mid) <= 1}")
    print()
    #: z3 on the decisive inequality, as a second tool on the SAME claim
    import z3
    m_v, s_v = z3.Reals("m share")
    solver = z3.Solver()
    solver.add(m_v >= float(m_lo), m_v <= float(m_hi))
    solver.add(s_v >= float(lw), s_v <= float(hw))
    solver.add(m_v * s_v >= 1)
    verdict = solver.check()
    print("z3, SECOND TOOL ON THE BASE-RATE CLAIM")
    print(f"  asking for m in [{float(m_lo):.6f}, {float(m_hi):.6f}] and share in the")
    print(f"  Wilson interval [{lw:.6f}, {hw:.6f}] with m * share >= 1: {verdict}")
    if verdict == z3.unsat:
        print("  UNSAT -- no admissible pair reaches 1, so the base-rate route")
        print("  terminates with probability 1 across the whole measured range.")
    else:
        print(f"  SAT -- witness {solver.model()}; the base-rate route is NOT safe")
    #: and the SymPy route on the same inequality, in exact rationals
    worst = sp.nsimplify(sp.Rational(1, 1) / m_hi)
    print(f"  SymPy: the on-path share would have to exceed 1/m_max = {worst} = "
          f"{float(worst):.6f} for the base-rate route to fail")
    print()

    print("VERDICT")
    if base <= 1 and float(m_mid) > 1:
        print("  THE HYPOTHESIS HOLDS ON THE BASE-RATE ROUTE AND FAILS ON THE WORST")
        print("  CASE, and that split is the answer rather than a hedge.")
        print(f"  * Base rate: m_on = {base:.6f}, far below 1, so the scoped process")
        print("    terminates with probability 1 and with an enormous margin.")
        print(f"  * Worst case: m_on = {float(m_mid):.6f} > 1, so IF every finding")
        print("    from an on-path entry were itself on-path, the scoped condition")
        print("    would inherit the same non-termination.")
        print()
        print("  SO SCOPING ALONE IS NOT SUFFICIENT, AND THAT IS THE THING NEITHER")
        print("  SEAT SAID. It is sufficient only together with a rule that a finding")
        print("  is ON-PATH only if it would make the run INVALID, UNSAFE or")
        print("  UNINTERPRETABLE -- which is the founder's own Priority 2 class and")
        print("  his own words of 2026-11-25: does the issue prevent the project")
        print("  completing experiments successfully, and are the results likely to")
        print("  remain reliable, meaningful and useful.")
        print()
        print("  ★ AND THAT IS WHERE SEVERITY ENTERS, which answers his other")
        print("  question directly. A severity score is NOT itself a termination")
        print("  condition: it is the PREDICATE that decides whether a finding is")
        print("  on-path. Scoping supplies the termination; severity supplies the")
        print("  scope. Neither alone is enough, and that is a composed answer with")
        print("  a measurement behind it rather than 2 fixes placed side by side.")
    else:
        print(f"  base-rate m_on = {base:.6f}, worst case {float(m_mid):.6f}; "
              "re-read the verdict logic against these.")
    print()
    print("★ WHAT THIS DOES NOT ESTABLISH")
    print("  The record does not label a finding by the entry that produced it, so")
    print("  the probability that an ON-PATH entry yields an ON-PATH child is not")
    print("  measured anywhere. Both bounds above are therefore bounds and not the")
    print("  quantity itself. Labelling parentage on new findings would measure it,")
    print("  and that is 1 field on an entry rather than a mechanism.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
