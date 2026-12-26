# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_the_on_path_partition_2026-11-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e356fcb48f95cd3165c162e3f47fa39bcde0a8e5d7f44c0be4a07ae6b2705dcb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""IS `m * share < 1` EVIDENCE THAT THE SCOPED LOOP TERMINATES? (seat `fable`)

HYPOTHESIS UNDER TEST (bench/on_path.py, and its guard
`test_the_scoped_mean_is_below_one_so_the_loop_terminates`): the scoped
offspring mean is m * share = 1.201201 * 10/81 = 0.148296 < 1.

FALSIFIED BY any of 3 measurements made here from the working tree:
  A. m is not stationary: over the days the loop actually ran, created/closed
     is far above the lifetime 1.201201, and the SAME formula gives >= 1.
  B. the only direct observation of the on-path offspring rate (2 on-path
     children from 4 on-path parents) has an exact Poisson upper bound >= 1.
  C. the per-day new-entry counts show no decay.
Prints FALSIFIED and exits 1 if the base-rate route fails; exits 0 otherwise.
The creation date is the first date in an entry's text, which is a PROXY: the
record stores no creation date, and that is stated rather than hidden.
"""
from __future__ import annotations
import collections, datetime as dt, pathlib, re, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "scripts"))


def main() -> int:
    import numpy as np
    from scipy import stats
    import mpmath as mp
    import task_list_markers as tlm
    from bench.on_path import survey
    s = survey()
    ents = [e for e in tlm.parse_entries() if re.fullmatch(r"B\d+", e.ident)]
    rows = [(re.search(r"20\d\d-\d\d-\d\d", e.text).group(0), e.state, e.ident)
            for e in ents]
    win = [r for r in rows if "2026-11-24" <= r[0] <= "2026-11-27"]
    created = len(win)
    closed = sum(1 for r in win if r[1] in ("DONE", "WITHDRAWN"))
    m_win = created / closed if closed else float("inf")
    print("A. THE WINDOW IN WHICH THE LOOP RAN, 2026-11-24 to 2026-11-27")
    print(f"  entries created {created}, of those settled {closed}")
    print(f"  created per settled, m_window        : {m_win:.6f}  (lifetime 1.201201)")
    print(f"  on-path share                        : {s.share:.6f}")
    print(f"  THE SAME FORMULA, m_window * share   : {m_win * s.share:.6f}")
    a_fails = m_win * s.share >= 1
    on = set(s.entries)
    on_new = sum(1 for r in rows if r[0] >= "2026-11-24" and r[2] in on)
    print(f"  on-path entries raised since 11-24   : {on_new} of {len(on)}; "
          f"of those settled: {sum(1 for r in rows if r[0] >= '2026-11-24' and r[2] in on and r[1] != 'OPEN')}")

    print("\nB. THE ONE DIRECT OBSERVATION: 2 on-path children from 4 on-path parents")
    k, n = 2, 4
    up_sp = stats.chi2.ppf(0.975, 2 * (k + 1)) / 2 / n
    up_mp = float(mp.findroot(lambda lam: mp.gammainc(k + 1, lam * n, mp.inf, regularized=True) - 0.025, 1.5))
    print(f"  point estimate                       : {k / n:.6f}")
    print(f"  exact Poisson 97.5% upper bound      : {up_sp:.6f} scipy, {up_mp:.6f} mpmath")
    print(f"  the bound excludes 1                 : {up_sp < 1}")
    b_fails = up_sp >= 1

    print("\nC. GAMMA OVER PER-DAY NEW ENTRIES, November 2026")
    c = collections.Counter(r[0] for r in rows if r[0] >= "2026-11-01")
    days = [(dt.date(2026, 11, 1) + dt.timedelta(i)).isoformat() for i in range(29)]
    y = np.array([c.get(d, 0) for d in days]); x = np.arange(len(y))
    fit = stats.linregress(x, np.log(y + 1)); kt = stats.kendalltau(x, y)
    print(f"  counts                               : {y.tolist()}")
    print(f"  fitted day-on-day ratio              : {np.exp(fit.slope):.6f} (p = {fit.pvalue:.3f})")
    print(f"  Kendall tau                          : {kt.statistic:.4f} (p = {kt.pvalue:.3f})")
    c_fails = not (fit.slope < 0 and fit.pvalue < 0.05)
    print(f"  a decay is detected at 0.05          : {not c_fails}")

    print("\nVERDICT")
    if a_fails or b_fails:
        print("  FALSIFIED: m * share < 1 at the lifetime m does not establish that")
        print("  the scoped loop terminates. " + ", ".join(
            x for x, f in (("A: the window's own m gives >= 1", a_fails),
                           ("B: the direct rate cannot exclude 1", b_fails),
                           ("C: no decay", c_fails)) if f))
        return 1
    print("  the base-rate route survives A and B.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
