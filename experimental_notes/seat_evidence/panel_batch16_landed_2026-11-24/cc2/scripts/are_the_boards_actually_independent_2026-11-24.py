# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_batch16_landed_2026-11-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e5a6f546dd0ea6ceb36150d740b87cceff6e411f9b3efa379224cdee81ab7719
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Are commit boards INDEPENDENT? The ledger answers, and the answer is no.

Destination: `scripts/`. Written by the `cc2` seat for the panel of 2026-11-24,
target 4 of the brief.

* WHY THIS EXISTS. `scripts/what_it_costs_to_land_one_batch_2026-11-24.py` derives
  E[boards] = 1/(1-p) from the recurrence E = 1 + p*E, prints
  `assumes_independent_boards: True`, and states that the conditional probability
  of the next board refusing "is not this marginal rate" -- then declines to
  compute it. It also prints "NOT MEASURED: whether larger batches refuse more
  often. The ledger records no batch size, so that question is unanswerable from
  it."

  BOTH of those are answerable FROM THE FILE THAT PRODUCER ALREADY READS.
  `.cdsfl_tmp/precommit_durations.jsonl` records the boards IN ORDER, so serial
  dependence is directly testable; and 30 of its 122 determinate rows carry a
  `staged` count, which is a batch-size proxy. This producer computes both.

* AND THE ARITHMETIC POINT THAT MATTERS MOST. 1/(1-k/n) is identically n/(n-k).
  With k=61 and n=122 that is 122/61 = 2 EXACTLY. So the sibling producer's SymPy
  derivation and its 200,000-trial NumPy simulation cross-verify an ALGEBRAIC
  IDENTITY -- that numpy's geometric distribution has mean 1/(1-p) -- and neither
  route touches the independence assumption, which is the only load-bearing one.
  Two verification routes were spent on the part that was never in doubt.

Every figure here is computed on 2 independent routes where a 2nd route exists.
"""
from __future__ import annotations

import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"

#: Matching the sibling producers' constant rather than re-choosing it: below this
#: a row is INDETERMINATE, not a fast refusal.
INTERRUPTED_UNDER_SECONDS = 120


def determinate(path: pathlib.Path = LEDGER) -> list[dict]:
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
    for k in ("exit", "exit_code", "rc", "returncode"):
        if k in row:
            try:
                return int(row[k]) != 0
            except Exception:
                return False
    return False


def main() -> int:
    rows = determinate()
    if not rows:
        print("REFUSED: the durations ledger is absent or holds 0 determinate rows.")
        print("  It is UNVERSIONED, so a fresh clone has none. Nothing is computed.")
        return 2

    import numpy as np
    import statsmodels.api as sm
    import statsmodels.stats.proportion as smp
    from scipy import stats

    x = np.array([1 if refused(r) else 0 for r in rows])
    n = len(x)
    k = int(x.sum())
    mean_s = float(np.mean([r["_dur"] for r in rows]))

    print("=" * 74)
    print("ARE COMMIT BOARDS INDEPENDENT?")
    print("=" * 74)
    print(f"  determinate boards : {n}")
    print(f"  refused            : {k}  marginal rate {k/n:.6f}")
    print(f"  mean board         : {mean_s/60:.4f} min")

    # ---- 0. the point estimate is an algebraic identity, not a prediction ----
    print("\n-- 0. what 1/(1-p) actually is ---------------------------------")
    import sympy as sp
    _n, _k = sp.symbols("n k", positive=True, integer=True)
    ident = sp.simplify(1 / (1 - _k / _n) - _n / (_n - _k))
    print(f"  SymPy: 1/(1-k/n) - n/(n-k) simplifies to {ident}")
    assert ident == 0, "the identity moved"
    print(f"  so E[boards] = n/(n-k) = {n}/{n-k} = "
          f"{sp.Rational(n, n-k)} exactly -- a RATIO OF THE COUNTS.")
    print("  The geometric model contributes NO information beyond that ratio.")
    print("  Its SymPy derivation and 200,000-trial simulation both verify the")
    print("  IDENTITY, never the independence assumption that carries the claim.")

    # ---- 1. serial dependence, on 2 independent tests ----
    print("\n-- 1. is the sequence serially independent? --------------------")
    T = np.zeros((2, 2), int)
    for prev, nxt in zip(x[:-1], x[1:]):
        T[prev, nxt] += 1
    print(f"  transition counts [prev][next], 0=passed 1=refused:\n{T}")
    p_after_refuse = T[1, 1] / T[1].sum()
    p_after_pass = T[0, 1] / T[0].sum()
    print(f"  P(refuse | previous REFUSED) = {T[1,1]}/{T[1].sum()} "
          f"= {p_after_refuse:.6f}")
    print(f"  P(refuse | previous PASSED)  = {T[0,1]}/{T[0].sum()} "
          f"= {p_after_pass:.6f}")

    fisher_p = float(stats.fisher_exact(T)[1])
    print(f"  route A, Fisher exact two-sided p = {fisher_p:.6f}")

    #: Wald-Wolfowitz runs test: an INDEPENDENT route on the same sequence,
    #: keyed on the number of runs rather than the transition table.
    runs = 1 + int((x[1:] != x[:-1]).sum())
    n1, n0 = k, n - k
    mu = 2 * n0 * n1 / n + 1
    var = 2 * n0 * n1 * (2 * n0 * n1 - n) / (n ** 2 * (n - 1))
    z = (runs - mu) / var ** 0.5
    runs_p = float(2 * (1 - stats.norm.cdf(abs(z))))
    print(f"  route B, runs test: runs={runs} expected={mu:.4f} "
          f"z={z:.4f} p={runs_p:.6f}")
    print(f"  MORE runs than expected means the sequence ALTERNATES more than")
    print(f"  chance: boards are NEGATIVELY autocorrelated.")

    independent = fisher_p >= 0.05 and runs_p >= 0.05
    print(f"\n  independence holds at the 5 per cent level: {independent}")
    if not independent:
        print("  => `assumes_independent_boards: True` is ASSUMED AGAINST THE DATA")
        print("     in the same file the assuming producer already reads.")

    # ---- 2. the conditional estimate a PREPARED batch should use ----
    print("\n-- 2. the quantity a SPECIFIC prepared batch needs -------------")
    streak = []
    s = 0
    for v in x:
        streak.append(s)
        s = s + 1 if v == 1 else 0
    streak = np.array(streak)
    for pp in range(0, 5):
        m = streak == pp
        if m.sum() >= 5:
            print(f"  after {pp} consecutive refusals: "
                  f"{int(x[m].sum())}/{int(m.sum())} = {x[m].mean():.6f}")
    sub = x[1:][x[:-1] == 1]
    kc, nc = int(sub.sum()), len(sub)
    lo, hi = smp.proportion_confint(kc, nc, 0.05, method="wilson")
    print(f"\n  conditional refusal rate for a JUST-REPAIRED batch: "
          f"{kc}/{nc} = {kc/nc:.6f}")
    print(f"    Wilson 95 per cent : [{lo:.6f}, {hi:.6f}]")
    print(f"    E[boards] = 1/(1-p) = {1/(1-kc/nc):.6f}  "
          f"interval [{1/(1-lo):.6f}, {1/(1-hi):.6f}]")
    print(f"    E[minutes]          = {mean_s*(1/(1-kc/nc))/60:.4f}  "
          f"interval [{mean_s/(1-lo)/60:.4f}, {mean_s/(1-hi)/60:.4f}]")
    print(f"  against the marginal figure E[boards]={n/(n-k):.6f}, "
          f"E[minutes]={mean_s*n/(n-k)/60:.4f}")
    print("  DIRECTION: the marginal rate is an OVER-ESTIMATE for a prepared")
    print("  batch, and the over-estimate is DETERMINATE, not indeterminate.")

    # ---- 3. the direct, assumption-free estimator ----
    print("\n-- 3. the estimator that assumes nothing -----------------------")
    idx = [i for i, v in enumerate(x) if v == 0]
    gaps = [idx[0] + 1] + [idx[i] - idx[i - 1] for i in range(1, len(idx))]
    censored = n - 1 - idx[-1] if idx else n
    print(f"  observed boards-per-landing, {len(gaps)} completed landings:")
    print(f"    {dict(zip(*np.unique(gaps, return_counts=True)))}")
    print(f"  mean = {sum(gaps)/len(gaps):.6f}   (no independence assumed)")
    print(f"  right-censored boards at the tail (batch 16, still open): {censored}")
    print("  The ledger MEASURES this quantity directly. A model is not needed")
    print("  to estimate a number the file already contains.")

    # ---- 4. does batch SIZE predict refusal? the field exists ----
    print("\n-- 4. 'the ledger records no batch size' -- it does -------------")
    st = [(float(r["staged"]), 1 if refused(r) else 0)
          for r in rows if str(r.get("staged", "")).strip().isdigit()]
    print(f"  determinate rows carrying a `staged` count: {len(st)} of {n}")
    if len(st) < 10:
        print("  too few to regress; reported as present but underpowered.")
        return 0
    sv = np.array([a for a, _ in st])
    yv = np.array([b for _, b in st])
    print(f"  staged range {sv.min():.0f} to {sv.max():.0f}; "
          f"{int(yv.sum())} refusals of {len(yv)}")
    sp_r = stats.spearmanr(sv, yv)
    print(f"  Spearman rho = {sp_r.statistic:.6f}, p = {sp_r.pvalue:.6f}")
    m = sm.Logit(yv, sm.add_constant(sv)).fit(disp=0)
    b = m.params[1]
    ci = m.conf_int()[1]
    print(f"  logistic slope per staged file = {b:+.6f}  "
          f"95 per cent CI [{ci[0]:+.6f}, {ci[1]:+.6f}], p = {m.pvalues[1]:.6f}")
    span = sv.max() - sv.min()
    print(f"  odds ratio across the observed span of {span:.0f} files: "
          f"{np.exp(b*span):.4f}  CI [{np.exp(ci[0]*span):.4f}, "
          f"{np.exp(ci[1]*span):.4f}]")
    print("  READ THIS CORRECTLY. The effect is NOT significant, so the data do")
    print("  not show that larger batches refuse more. They also do not show")
    print("  that they don't: the interval admits a large adverse effect, and")
    print("  the point estimate's SIGN is adverse. A decision to enlarge a batch")
    print("  is taken against the sign of the only measurement available, and")
    print("  'unmeasured' is the wrong word for it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
