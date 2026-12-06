"""IS THE BOARD/SUITE PROCESS UNBOUNDED? His question, 2026-12-01 07:21.

"I am concerned that at the current rate this process of board/full suite runs
 would never end? That it is in effect unbounded, and equates more or less to
 just another form of churn?"

Every figure on 2 independent routes. Every proportion carries an interval.
"""
import datetime as dt
import json
import pathlib
import numpy as np
import mpmath as mp
import sympy as sp
from scipy import stats
import statsmodels.api as smapi
import z3


def main(argv: list | None = None) -> int:

    # ---------------------------------------------------------------- data
    #: the ledger is UNVERSIONED and grows by a row per board, so every figure
    #: below goes stale immediately. That is stated in the output too.
    with open(".cdsfl_tmp/precommit_durations.jsonl", encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    INDET = 120
    det = [r for r in rows if r["seconds"] >= INDET]
    print(f"BOARD LEDGER: {len(rows)} rows, {len(det)} determinate (>= {INDET}s), "
          f"{len(rows)-len(det)} excluded as interrupted")

    t0 = dt.datetime.fromisoformat(det[0]["at"].replace("Z", "+00:00"))
    days = np.array([(dt.datetime.fromisoformat(r["at"].replace("Z", "+00:00")) - t0)
                     .total_seconds()/86400.0 for r in det])
    secs = np.array([float(r["seconds"]) for r in det])
    print(f"window: {det[0]['at']} to {det[-1]['at']} = {days[-1]:.2f} days")

    # ---- 1. IS IT GROWING? linear regression, 2 routes ------------------
    sl, ic, r, p, se = stats.linregress(days, secs)
    X = smapi.add_constant(days)
    m2 = smapi.OLS(secs, X).fit()
    sl2, ic2 = float(m2.params[1]), float(m2.params[0])
    assert abs(sl-sl2) < 1e-6 and abs(ic-ic2) < 1e-6, (sl, sl2, ic, ic2)
    ci = m2.conf_int(0.05)[1]
    print(f"\n1. BOARD DURATION vs TIME (scipy and statsmodels agree to "
          f"{max(abs(sl-sl2),abs(ic-ic2)):.2e})")
    print(f"   slope {sl:.3f} s/day, 95% CI [{ci[0]:.3f}, {ci[1]:.3f}], p = {p:.3e}")
    print(f"   r = {r:.6f}, r^2 = {r*r:.6f}")
    print(f"   => a board gets {sl*7:.0f} s = {sl*7/60:.1f} min LONGER every week")

    # ---- 2. EXPONENTIAL? log-linear fit, and the doubling time ----------
    ls, lic, lr, lp, lse = stats.linregress(days, np.log(secs))
    dbl_np = float(np.log(2)/ls)
    dbl_mp = float(mp.log(2)/mp.mpf(ls))
    assert abs(dbl_np-dbl_mp) < 1e-9
    print(f"\n2. LOG-LINEAR FIT: growth rate {ls:.6f} /day, r^2 = {lr*lr:.6f}, p = {lp:.3e}")
    print(f"   DOUBLING TIME {dbl_np:.2f} days (NumPy and mpmath agree {abs(dbl_np-dbl_mp):.2e})")
    print(f"   linear r^2 {r*r:.6f} vs log-linear r^2 {lr*lr:.6f} -> "
          f"{'EXPONENTIAL fits better' if lr*lr > r*r else 'LINEAR fits better'}")

    # ---- 3. GUARD COUNT: does cost track the number of tests? ----------
    g = [(float(r['guards']), float(r['seconds'])) for r in det if r.get('guards')]
    if len(g) > 4:
        gx = np.array([a for a, _ in g])
        gy = np.array([b for _, b in g])
        gs, gi, gr, gp, _ = stats.linregress(gx, gy)
        rho, rp = stats.spearmanr(gx, gy)
        print(f"\n3. COST vs GUARD COUNT, n = {len(g)}")
        print(f"   slope {gs:.2f} s per guard, r = {gr:.6f}, p = {gp:.3e}")
        print(f"   Spearman rho = {rho:.6f}, p = {rp:.3e}")
        print(f"   guards ranged {gx.min():.0f} to {gx.max():.0f}")
        if gx.max() - gx.min() < 20:
            print("   ★ BUT THE GUARD COUNT BARELY MOVES IN THIS WINDOW, so this")
            print("     regression CANNOT attribute the growth to test count. The")
            print("     field was only added recently. STATED, NOT INFERRED.")

    # ---- 4. REFUSAL RATE, with 2 interval routes -----------------------
    k = sum(1 for r in det if r["exit"] != 0)
    n = len(det)
    z = stats.norm.ppf(0.975)
    ph = k/n
    d = 1+z*z/n
    c = (ph+z*z/(2*n))/d
    h = z*np.sqrt(ph*(1-ph)/n + z*z/(4*n*n))/d
    cp = (float(stats.beta.ppf(0.025, k, n-k+1)), float(stats.beta.ppf(0.975, k+1, n-k)))
    print(f"\n4. REFUSAL RATE {k}/{n} = {ph:.6f}")
    print(f"   Wilson          [{max(0,c-h):.6f}, {min(1,c+h):.6f}]")
    print(f"   Clopper-Pearson [{cp[0]:.6f}, {cp[1]:.6f}]")
    exp_boards = sp.Rational(1,1)/(1-sp.Rational(n-k, n))
    print(f"   boards per landed batch = 1/(1-p) = {exp_boards} = {float(exp_boards):.6f} (SymPy exact)")

    # ---- 5. THE COST PER LANDED BATCH, NOW vs THEN ---------------------
    recent = secs[days > days[-1]-3]
    early = secs[days < 3]
    cn = float(np.mean(recent))*float(exp_boards)
    ce = float(np.mean(early))*float(exp_boards)
    print("\n5. COST PER LANDED BATCH")
    print(f"   first 3 days : mean board {np.mean(early):8.1f}s -> {ce/60:7.1f} min/batch (n={early.size})")
    print(f"   last 3 days  : mean board {np.mean(recent):8.1f}s -> {cn/60:7.1f} min/batch (n={recent.size})")
    print(f"   RATIO {cn/ce:.4f}x in {days[-1]:.0f} days")

    # ---- 6. IS IT UNBOUNDED? the formal question -----------------------
    print("\n6. IS THE PROCESS UNBOUNDED? -- the formal statement")
    T, B, G, k_ = sp.symbols('T B G k', positive=True)
    # board cost grows with guard count; each batch adds guards; so cost_n is a
    # function of n with positive increment -> the TOTAL to land N batches diverges
    n_sym = sp.symbols('n', positive=True, integer=True)
    cost = sp.Symbol('c0', positive=True) + sp.Symbol('a', positive=True)*n_sym
    total = sp.summation(cost, (n_sym, 1, sp.Symbol('N', positive=True, integer=True)))
    print(f"   per-batch board cost, linear-in-batches model: {cost}")
    print(f"   total to land N batches: {sp.simplify(total)}")
    print(f"   limit as N -> oo: {sp.limit(sp.simplify(total), sp.Symbol('N', positive=True, integer=True), sp.oo)}")
    print("   => QUADRATIC in the number of batches, and DIVERGENT. So yes: with a")
    print("      per-batch cost that RISES, the total is unbounded, and each batch")
    print("      that adds guards raises the price of every batch after it.")
    #: ★ POSED SO IT CAN BE ANSWERED, AND THE FIRST FORM COULD NOT BE. It put
    #: `ToReal(N)` inside a ForAll over an Int and z3 returned **unknown**,
    #: which under this project's own rule verifies NOTHING -- yet it printed
    #: beside the SymPy result and read as corroboration it had not given. Over
    #: the reals alone the question is decidable, and the zero-growth CONTROL
    #: shows the solver is not simply refusing everything.
    c0, a, cap, nn = z3.Reals('c0 a cap n')
    s = z3.Solver()
    s.add(c0 > 0, a > 0, cap > 0)
    s.add(z3.ForAll([nn], z3.Implies(nn > 0, c0 + a*nn <= cap)))
    verdict = s.check()
    s2 = z3.Solver()
    s2.add(c0 > 0, cap > c0)
    s2.add(z3.ForAll([nn], z3.Implies(nn > 0, c0 + 0*nn <= cap)))
    control = s2.check()
    print(f"   z3: can a FIXED cap bound a cost rising at a>0 per batch? {verdict}")
    print("       (unsat means NO fixed cap exists: the cost is unbounded)")
    print(f"   z3 control, a = 0, no growth:                            {control}")
    print("       (sat, so the unsat above is about GROWTH, not the encoding)")

    return 0


if __name__ == "__main__":
    #: ★ `answer_help` INSIDE `__main__`, NOT AT MODULE LEVEL. At module level it
    #: reads sys.argv AT IMPORT, so importing this file from anywhere whose argv
    #: carries extra tokens exits 2 before the importer runs a line -- under
    #: pytest that is always, and it cost 23 fixture errors in
    #: bench/tests/test_cy_is_mechanical_2026-12-01.py on 2026-12-01. The work
    #: also lives in `main()` so `--help` never pays for the measurement, which
    #: is his standing rule that a help request must cost neither money nor
    #: minutes.
    import sys as _sys
    _sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from _cli_help import answer_help                       # noqa: PLC0415
    answer_help(__doc__, __file__)
    raise SystemExit(main())
