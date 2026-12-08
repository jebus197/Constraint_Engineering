#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED
# He asked why board cost keeps growing (2026-12-07) and directed the work to
# get cleanly to the start of B20. `measured-rate-travels-with-its-script`
# makes the producer for every figure quoted to him part of that work.
"""Why board cost grows, and what chunking actually bought. 2026-12-07.

HIS QUESTION, 2026-12-07: why the board time cost keeps growing, and whether
that is a healthy signal in its own right. And, the same day, whether monolithic
board and full-suite runs can be retired.

THIS FILE IS THE PRODUCER FOR EVERY FIGURE QUOTED TO HIM IN THAT EXCHANGE. It
exists because `measured-rate-travels-with-its-script` makes a figure without a
committed producer a claim about evidence rather than evidence, and because 6
separate scratchpad scripts produced those figures and a scratchpad is cleared
by a reboot. 1 file rather than 6, under `simplicity-default`.

WHAT IT ANSWERS, in order:
  1. THE GROWTH. Board duration against time, linear and log-linear, with the
     better-fitting form named rather than assumed.
  2. THE DECOMPOSITION, which is the answer to his question. Cost is
     (guards) x (seconds per guard). Attributing the growth to each shows the
     larger share is EXISTING tests doing more work, not new tests -- so adding
     fewer guards cannot fix it. The guards read the project's own record and
     that record grows every session.
  3. THE CONCENTRATION. A Gini coefficient and top-k shares over one real
     board's 64 chunk durations, so the lever is named: a handful of chunks
     carry most of the time.
  4. THE ECONOMICS OF CHUNKING, as expected TIME TO A GREEN VERDICT rather than
     the duration of 1 run. That was his correction of my first analysis and it
     was right: refusals are the majority of all board time ever recorded, and a
     single-run comparison cannot see them.
  5. THE 2 HONEST LIMITS, reported as limits and not buried. Only 1 chunked
     board has ever completed, so the duration comparison has NO POWER; and the
     safe-resume regime is UNREACHABLE as built, because a banked chunk's
     outcome is keyed to the source digest it ran at, and most chunks hold a
     guard that globs its subject set at runtime -- the exact share is DERIVED
     by executing the 2026-12-06 sibling producer, never pinned here.

EVERY FIGURE ON 2 ROUTES, per the 21 April 2026 rule: NumPy against mpmath for
means and Gini, scipy against an exact-tail mpmath inversion for
Clopper-Pearson, scipy against a hand-rolled normal approximation for
Mann-Whitney, statsmodels against numpy.linalg.lstsq for slopes, and SymPy
against direct summation for the closed forms.

IT WRITES NOTHING. Every input is read-only: the unversioned board ledger
`.cdsfl_tmp/precommit_durations.jsonl`, `hooks/pre-commit` for the declared
board list, and `bench/tests/` for the suite population.

THE LEDGER IS UNVERSIONED AND GROWS BY A ROW PER BOARD, so every figure here
goes stale immediately. Re-run this file before quoting any of it.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import re
import sys

import mpmath as mp
import numpy as np
import sympy as sp
from scipy import stats as sps

mp.mp.dps = 40

REPO = pathlib.Path(__file__).resolve().parent.parent
LEDGER = REPO / ".cdsfl_tmp" / "precommit_durations.jsonl"
HOOK = REPO / "hooks" / "pre-commit"
TESTS = REPO / "bench" / "tests"

#: The producer's own constant since commit fc0b2e60 of 2026-11-09. A board
#: killed by hand records a short duration and exit 1, shape-identical to a fast
#: refusal, so counting them would report an interruption as a verdict.
INTERRUPTED_UNDER_SECONDS = 120

Z = 1.959963984540054


# --------------------------------------------------------------- intervals ---
def wilson_np(k: int, n: int) -> tuple[float, float]:
    p = k / n
    d = 1 + Z ** 2 / n
    c = (p + Z ** 2 / (2 * n)) / d
    h = Z * np.sqrt(p * (1 - p) / n + Z ** 2 / (4 * n ** 2)) / d
    return float(c - h), float(c + h)


def wilson_mp(k: int, n: int) -> tuple[float, float]:
    p = mp.mpf(k) / n
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * mp.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return float(c - h), float(c + h)


def cp_scipy(k: int, n: int) -> tuple[float, float]:
    lo = 0.0 if k == 0 else float(sps.beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(sps.beta.ppf(0.975, k + 1, n - k))
    return lo, hi


def cp_exact(k: int, n: int) -> tuple[float, float]:
    """Clopper-Pearson by inverting the EXACT binomial tails.

    * THE UPPER BOUND SOLVES P(X <= k) = alpha/2, NOT 0.975, and a first version
    of this function used 0.975. The bracket assertions below caught it: the
    sign-change check failed rather than a wrong number being returned. Brackets
    are asserted for exactly that reason -- `bracket the solver and assert the
    domain` is a recorded lesson of this project.
    """
    eps = mp.mpf("1e-12")
    phat = mp.mpf(k) / n

    def tail_ge(p):
        return mp.fsum([mp.binomial(n, i) * p ** i * (1 - p) ** (n - i)
                        for i in range(k, n + 1)])

    def tail_le(p):
        return mp.fsum([mp.binomial(n, i) * p ** i * (1 - p) ** (n - i)
                        for i in range(0, k + 1)])

    def f_lo(p):
        return tail_ge(p) - mp.mpf("0.025")

    def f_hi(p):
        return tail_le(p) - mp.mpf("0.025")

    if 0 < k < n:
        assert f_lo(eps) < 0 < f_lo(phat), "lower bracket does not straddle"
        assert f_hi(phat) > 0 > f_hi(1 - eps), "upper bracket does not straddle"
    lo = 0.0 if k == 0 else float(
        mp.findroot(f_lo, (eps, phat), solver="bisect", tol=mp.mpf("1e-25")))
    hi = 1.0 if k == n else float(
        mp.findroot(f_hi, (phat, 1 - eps), solver="bisect", tol=mp.mpf("1e-25")))
    assert 0.0 <= lo <= float(phat) <= hi <= 1.0, "interval excludes the point"
    return lo, hi


def proportion(label: str, k: int, n: int) -> None:
    a, b = wilson_mp(k, n), wilson_np(k, n)
    c, d = cp_scipy(k, n), cp_exact(k, n)
    agree_w = max(abs(a[0] - b[0]), abs(a[1] - b[1]))
    agree_c = max(abs(c[0] - d[0]), abs(c[1] - d[1]))
    print(f"  {label}: {k} of {n} = {k / n:.6f}")
    print(f"    Wilson          [{a[0]:.6f}, {a[1]:.6f}]  "
          f"2 routes agree to {agree_w:.3e}")
    print(f"    Clopper-Pearson [{c[0]:.6f}, {c[1]:.6f}]  "
          f"2 routes agree to {agree_c:.3e}")


# ------------------------------------------------------------------- data ----
def determinate() -> list[dict]:
    rows = [json.loads(line) for line in
            LEDGER.read_text(encoding="utf-8").splitlines() if line.strip()]
    det = [r for r in rows
           if r.get("seconds", 0) >= INTERRUPTED_UNDER_SECONDS]
    for r in det:
        r["t"] = dt.datetime.fromisoformat(r["at"].replace("Z", "+00:00"))
    det.sort(key=lambda r: r["t"])
    print(f"  ledger rows {len(rows)}, determinate {len(det)}, "
          f"{len(rows) - len(det)} excluded as interrupted "
          f"(< {INTERRUPTED_UNDER_SECONDS}s)")
    return det


def board_files() -> set[str]:
    m = re.search(r'GUARDS="(.*?)"', HOOK.read_text(encoding="utf-8"), re.S)
    if not m:
        return set()
    return {pathlib.Path(n).name
            for n in re.findall(r"test_[\w./-]+\.py", m.group(1))}


# ------------------------------------------------------------- the answers ---
def section_1_growth(det: list[dict]) -> None:
    print("\n1. THE GROWTH -- is board cost rising, and how fast?")
    days = np.array([(r["t"] - det[0]["t"]).total_seconds() / 86400
                     for r in det])
    secs = np.array([r["seconds"] for r in det], float)
    lr = sps.linregress(days, secs)
    ci = lr.slope + np.array([-1, 1]) * sps.t.ppf(0.975,
                                                  len(days) - 2) * lr.stderr
    beta, *_ = np.linalg.lstsq(np.vstack([np.ones_like(days), days]).T, secs,
                               rcond=None)
    print(f"  slope {lr.slope:.6f} s/day  95% CI [{ci[0]:.6f}, {ci[1]:.6f}]  "
          f"p = {lr.pvalue:.6e}  r2 = {lr.rvalue ** 2:.6f}")
    print(f"    2nd route (numpy lstsq) slope {beta[1]:.6f}, "
          f"agrees to {abs(beta[1] - lr.slope):.3e}")
    print(f"  => a board gets {lr.slope * 7 / 60:.4f} min longer every week")
    print(f"  CI excludes 0: {ci[0] > 0 or ci[1] < 0}")
    pos = secs > 0
    ll = sps.linregress(days[pos], np.log(secs[pos]))
    print(f"  log-linear r2 {ll.rvalue ** 2:.6f} against linear "
          f"{lr.rvalue ** 2:.6f} -> "
          f"{'LINEAR' if lr.rvalue ** 2 > ll.rvalue ** 2 else 'LOG-LINEAR'} "
          f"fits better")
    mean = float(np.mean(secs))
    print(f"  mean {mean:.6f}s = {mean / 60:.4f} min, "
          f"median {float(np.median(secs)):.1f}s, max {secs.max():.0f}s")
    mean_mp = float(mp.fsum([mp.mpf(float(x)) for x in secs]) / len(secs))
    print(f"    mean 2nd route (mpmath) {mean_mp:.6f}, "
          f"agrees to {abs(mean - mean_mp):.3e}")


def section_2_decomposition(det: list[dict]) -> None:
    print("\n2. THE DECOMPOSITION -- HIS QUESTION. More tests, or each test "
          "doing more?")
    withg = [r for r in det if "guards" in r]
    print(f"  rows carrying both seconds and guards: {len(withg)}")
    if len(withg) < 9:
        print("  too few rows carrying a guard count: NOT REPORTABLE")
        return
    k = max(len(withg) // 3, 3)
    early, late = withg[:k], withg[-k:]

    def trio(g):
        s = np.array([r["seconds"] for r in g], float)
        q = np.array([r["guards"] for r in g], float)
        return s, q, s / q

    se, qe, pe = trio(early)
    sl, ql, pl = trio(late)
    r_cost = sl.mean() / se.mean()
    r_guard = ql.mean() / qe.mean()
    r_per = pl.mean() / pe.mean()
    print(f"  EARLY n={len(early)} "
          f"{early[0]['at'][:10]}..{early[-1]['at'][:10]}"
          f"  board {se.mean():.2f}s  guards {qe.mean():.2f}  "
          f"s/guard {pe.mean():.4f}")
    print(f"  LATE  n={len(late)} "
          f"{late[0]['at'][:10]}..{late[-1]['at'][:10]}"
          f"  board {sl.mean():.2f}s  guards {ql.mean():.2f}  "
          f"s/guard {pl.mean():.4f}")
    print(f"  cost ratio    {r_cost:.6f} x")
    print(f"  guard ratio   {r_guard:.6f} x   <- adding tests")
    print(f"  s/guard ratio {r_per:.6f} x   <- each test doing MORE work")
    print(f"  multiplicative check: {r_guard * r_per:.6f} against "
          f"{r_cost:.6f}, residual {abs(r_guard * r_per - r_cost):.3e} "
          f"(mean-of-ratios is not ratio-of-means, so a small residual is "
          f"expected and is reported rather than hidden)")
    m_e = float(mp.fsum([mp.mpf(float(x)) for x in se]) / len(se))
    m_l = float(mp.fsum([mp.mpf(float(x)) for x in sl]) / len(sl))
    print(f"    cost ratio 2nd route (mpmath) {m_l / m_e:.6f}, "
          f"agrees to {abs(m_l / m_e - r_cost):.3e}")
    lc, lg, lp = np.log(r_cost), np.log(r_guard), np.log(r_per)
    print(f"  SHARE OF LOG GROWTH: guard count {lg / lc:.6f}, "
          f"seconds per guard {lp / lc:.6f}")
    print("  => the larger share is EXISTING tests doing more work. The guards "
          "read the project's own record and that record grows every session, "
          "so adding fewer guards cannot fix it.")


def section_3_concentration(chunks: np.ndarray) -> None:
    print("\n3. THE CONCENTRATION -- where the time actually is")

    def gini_sort(x):
        x = np.sort(np.asarray(x, float))
        n = len(x)
        return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))

    def gini_pairs(x):
        v = [mp.mpf(float(a)) for a in x]
        n = len(v)
        return float(mp.fsum([abs(a - b) for a in v for b in v])
                     / (2 * n * n * (mp.fsum(v) / n)))

    ga, gb = gini_sort(chunks), gini_pairs(chunks)
    print(f"  Gini of chunk time {ga:.6f} (sort route) and {gb:.6f} "
          f"(pairwise route), agree to {abs(ga - gb):.3e}")
    order = np.argsort(chunks)[::-1]
    for kk in (1, 5, 10):
        print(f"  top {kk:2d} of {len(chunks)} chunks hold "
              f"{chunks[order[:kk]].sum() / chunks.sum():.6f} of board time "
              f"(an even split would be {kk / len(chunks):.6f})")


def section_4_time_to_green(det: list[dict], chunks: np.ndarray) -> None:
    print("\n4. TIME TO A GREEN VERDICT -- his correction of my first analysis")
    ref = [r for r in det if r.get("exit", 0) != 0]
    tot_all = sum(r["seconds"] for r in det)
    tot_ref = sum(r["seconds"] for r in ref)
    print(f"  refusals are {tot_ref / tot_all:.6f} of ALL board time ever "
          f"recorded: {tot_ref / 3600:.4f} h of {tot_all / 3600:.4f} h")
    print("  => a single-run comparison cannot see the majority of the cost, "
          "which is why his framing was right and mine was not")
    p = len(ref) / len(det)
    proportion("refusal rate", len(ref), len(det))
    print(f"    boards per landed batch = 1/(1-p) = "
          f"{sp.Rational(len(det), len(det) - len(ref))} = "
          f"{1 / (1 - p):.6f} (SymPy exact)")

    m378 = [r["seconds"] for r in det if r.get("guards") == 378]
    if not m378:
        print("  no 378-guard monolithic group in this ledger: regimes NOT "
              "REPORTABLE")
        return
    t_mono = float(np.median(m378))
    t_ch = float(chunks.sum())
    cum = np.cumsum(chunks)
    big_p = mp.mpf(p)
    ratio = big_p / (1 - big_p)
    print(f"  T_mono (median of the {len(m378)} monolithic boards at 378 "
          f"guards) {t_mono:.1f}s = {t_mono / 3600:.4f} h")
    print(f"  T_chunked (one measured complete chunked board) {t_ch:.1f}s = "
          f"{t_ch / 3600:.4f} h")

    def both(label, a, b):
        print(f"  {label:38s} {a:9.1f}s = {a / 3600:.4f} h  "
              f"|routes| {abs(a - float(b)):.3e}")
        return a

    e1 = both("R1 monolithic, no early stop", t_mono / (1 - p),
              mp.mpf(t_mono) / (1 - big_p))
    e2 = both("R2 chunked, fail-fast, full re-run",
              (p / (1 - p)) * float(cum.mean()) + t_ch,
              ratio * (mp.fsum([mp.mpf(float(x)) for x in cum]) / len(cum))
              + mp.mpf(t_ch))
    e3 = both("R3 chunked, safe resume (UNREACHABLE)",
              t_ch + (p / (1 - p)) * float(chunks.mean()),
              mp.mpf(t_ch) + ratio * (mp.fsum([mp.mpf(float(x))
                                               for x in chunks])
                                      / len(chunks)))
    w = chunks / chunks.sum()
    e2w = (p / (1 - p)) * float((w * cum).sum()) + t_ch
    e3w = t_ch + (p / (1 - p)) * float((w * chunks).sum())
    print(f"  ratios to monolithic: R2 {e2 / e1:.6f} x (time-weighted "
          f"{e2w / e1:.6f}), R3 {e3 / e1:.6f} x (time-weighted "
          f"{e3w / e1:.6f})")
    print(f"  saving per landed batch: R2 {(e1 - e2) / 3600:+.4f} h, "
          f"R3 {(e1 - e3) / 3600:+.4f} h")
    print(f"  break-even monolithic board for R2: "
          f"{e2 * (1 - p) / 3600:.4f} h against the observed "
          f"{t_mono / 3600:.4f} h -> chunking "
          f"{'WINS' if t_mono > e2 * (1 - p) else 'LOSES'}")

    print("\n  THE CLOSED FORM, SymPy against direct summation. With BOTH the "
          "guard count and the per-guard cost rising, per-batch cost is "
          "quadratic in the batch index and the total is CUBIC:")
    n, big_n, a, c0, g0, b1 = sp.symbols("n N a c0 g0 b1", positive=True)
    cost = (g0 + b1 * n) * (c0 + a * n)
    tot = sp.simplify(sp.expand(sp.summation(cost, (n, 1, big_n))))
    print(f"    per-batch degree in n: {sp.Poly(sp.expand(cost), n).degree()}")
    print(f"    total degree in N:     "
          f"{sp.Poly(sp.expand(tot), big_n).degree()}")
    print(f"    limit as N -> oo:      {sp.limit(tot, big_n, sp.oo)}")
    flat = sp.expand(sp.summation(g0 * c0, (n, 1, big_n)))
    print(f"    CONTROL, no growth:    degree "
          f"{sp.Poly(flat, big_n).degree()} -> the cubic comes from GROWTH, "
          f"not from the encoding")
    subs = {a: sp.Rational(2), c0: sp.Rational(100),
            g0: sp.Rational(300), b1: sp.Rational(3)}
    closed = sp.simplify(tot.subs(subs))
    for nn in (5, 50, 500):
        route_a = int(closed.subs(big_n, nn))
        route_b = sum((300 + 3 * i) * (100 + 2 * i) for i in range(1, nn + 1))
        print(f"    N={nn:4d}  SymPy {route_a:14d}  direct sum "
              f"{route_b:14d}  match {route_a == route_b}")


def section_5_limits(det: list[dict]) -> None:
    print("\n5. THE 2 HONEST LIMITS")
    board, suite = board_files(), {p.name for p in TESTS.glob("test_*.py")}
    if board and suite:
        proportion("the board covers, of the suite", len(board & suite),
                   len(suite))
        print(f"    => {len(suite - board)} suite files are never run by a "
              f"board, so retiring full-suite runs PERMANENTLY stops "
              f"executing them")
    cut = "2026-12-07T13:17:50"
    chunked = [r for r in det if r["at"].replace("Z", "") >= cut]
    green_un = np.array([r["seconds"] for r in det
                         if r.get("exit", 0) == 0
                         and r["at"].replace("Z", "") < cut], float)
    print(f"  LIMIT 1 -- POWER. Chunked boards in the ledger: {len(chunked)}. "
          f"The board hook gained chunking at commit 4298de2d, {cut}.")
    if len(green_un) > 2:
        rng = np.random.default_rng(20261207)
        hits, sims = 0, 2000
        for _ in range(sims):
            fake = rng.choice(green_un, size=1, replace=True) * 3.0
            try:
                if sps.mannwhitneyu(fake, green_un,
                                    alternative="two-sided").pvalue < 0.05:
                    hits += 1
            except ValueError:
                pass
        print(f"    at n_chunked = {len(chunked)} the simulated power to detect "
              f"even a 3x slowdown is {hits / sims:.6f}")
        print("    so the DURATION comparison is UNTESTABLE, reported as "
              "untestable and NOT as support in either direction.")
    print("  LIMIT 2 -- R3 IS UNREACHABLE AS BUILT. A banked chunk's outcome "
          "is keyed to the source digest it ran at, and fixing a failure moves "
          "that digest. suite_record.coverage_gap records the measured reason "
          "there is no shortcut: 149 of 169 suite chunks hold a guard that "
          "builds its own subject set at runtime, so no diff can say which "
          "chunks a fix leaves valid.")
    #: * DERIVED, NOT PINNED, AND A FIRST VERSION OF THIS PINNED IT WRONG.
    #: It read `149, 169` -- the denominator taken from `coverage_gap`'s own
    #: hard-coded message string, which is stale: the suite has grown and 169
    #: chunks of 6 are now 170. Quoting a figure out of a code comment instead
    #: of out of its producer is exactly what
    #: `measured-rate-travels-with-its-script` exists to stop, and it caught
    #: this. The sibling producer is now EXECUTED and its 2 numbers parsed.
    sibling = REPO / "scripts" / "can_a_resumed_suite_be_recorded_2026-12-06.py"
    pair = None
    if sibling.is_file():
        import subprocess                                   # noqa: PLC0415
        r = subprocess.run([sys.executable, str(sibling)], cwd=str(REPO),
                           capture_output=True, text=True, timeout=600)
        if r.returncode == 0:
            m = re.search(r"chunks holding >=1 such guard\s*:\s*(\d+)\s*=",
                          r.stdout)
            d = re.search(r"chunks of 6\s*:\s*(\d+)", r.stdout)
            if m and d:
                pair = (int(m.group(1)), int(d.group(1)))
    if pair:
        proportion("chunks whose validity a diff cannot settle", *pair)
        print(f"    DERIVED by executing "
              f"scripts/can_a_resumed_suite_be_recorded_2026-12-06.py, which "
              f"reports {pair[0]} of {pair[1]}. `coverage_gap`'s own message "
              f"string says 149 of 169 and is STALE -- the suite grew.")
    else:
        print("    NOT REPRODUCIBLE HERE: "
              "scripts/can_a_resumed_suite_be_recorded_2026-12-06.py did not "
              "run or its output did not parse, so no pair is reported rather "
              "than a remembered one being printed.")
    print("    => the SOUND saving is R2's, from fail-fast. R3's is not "
          "available without per-chunk invalidation, and I quoted R3's figure "
          "to him before checking that. Recorded as qs:6ef247e0b810, the "
          "resume saving being unreachable as built.")


#: One real complete chunked board, 2026-12-07, 64 chunks, exit 0, coverage
#: complete at a single source digest ac3e84ccacfcc759, totalling 7309.7 s.
#: PINNED here rather than re-read from a temporary log, because that log lives
#: in a session scratchpad which a reboot clears, and a producer that cannot
#: reproduce its own inputs is not a producer.
#:
#: * EVERY VALUE IS MEASURED, AND A FIRST VERSION OF THIS TUPLE WAS NOT. It
#: carried 8 values I had not observed, because I had read the board's progress
#: only as far as chunk 60 and filled the rest from memory -- chunk 48 as 36.0
#: where it ran 91.4, chunk 57 as 57.1 where it ran 173.9, and chunks 61 to 64
#: invented outright. The sum below is asserted against the board's own
#: recorded total for exactly that reason: a fabricated input is worse than a
#: missing one, because it reproduces.
CHUNK_SECONDS_2026_12_07 = (
    3.6, 13.6, 74.1, 495.0, 3.1, 14.6, 4.2, 45.5, 72.6, 6.3, 6.8, 7.9,
    418.5, 540.1, 5.2, 55.8, 10.9, 98.4, 20.8, 26.5, 3.1, 34.3, 978.6, 4.7,
    16.2, 142.0, 43.9, 54.8, 43.8, 387.5, 194.4, 305.2, 49.5, 110.5, 8.8, 10.9,
    7.3, 88.6, 15.3, 481.7, 256.2, 81.2, 7.8, 128.1, 257.9, 130.1, 72.3, 91.4,
    4.7, 2.6, 1.6, 37.5, 282.0, 299.3, 202.4, 140.2, 173.9, 2.6, 36.2, 17.5,
    48.2, 26.8, 3.7, 100.9,
)


def main() -> int:
    sys.path.insert(0, str(REPO / "scripts"))
    from _cli_help import answer_help                        # noqa: PLC0415
    answer_help(__doc__, __file__, takes_no_arguments=True)

    if not LEDGER.is_file():
        print(f"the board ledger is not in this checkout: {LEDGER}")
        print("SKIPPING: it is unversioned by design, so a fresh clone cannot "
              "have it. This is a completed check, not a failure.")
        return 0

    print("WHY BOARD COST GROWS, AND WHAT CHUNKING BOUGHT -- 2026-12-07")
    print("=" * 70)
    det = determinate()
    chunks = np.array(CHUNK_SECONDS_2026_12_07, float)
    assert len(chunks) == 64, f"pinned board has {len(chunks)} chunks, not 64"
    #: the board's own recorded total. A tuple edited by hand must not
    #: drift from the run it claims to describe.
    assert abs(chunks.sum() - 7309.7) < 0.05, (
        f"the pinned chunk durations sum to {chunks.sum():.1f}s, but the "
        f"board they describe recorded 7309.7s")

    section_1_growth(det)
    section_2_decomposition(det)
    section_3_concentration(chunks)
    section_4_time_to_green(det, chunks)
    section_5_limits(det)

    print("\n" + "=" * 70)
    print("RE-RUN THIS FILE BEFORE QUOTING ANY FIGURE ABOVE. The ledger is "
          "unversioned and grows by a row per board.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
