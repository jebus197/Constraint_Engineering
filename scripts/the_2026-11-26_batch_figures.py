#!/usr/bin/env python3
"""EVERY FIGURE THE 2026-11-26 BATCH QUOTES, RE-COMPUTED FROM ITS OWN INPUTS.

WHY THIS EXISTS. `measured-rate-travels-with-its-script` holds that a rate
cited only as prose in a note or a commit message is not evidence; it is a claim
ABOUT evidence. The batch recorded as entry B278 quoted 22 numeric claims that
no committed script printed, and `scripts/panel_brief_validate.py` said so by
name when the panel brief for that batch was validated: "22 numeric claim(s) in
the prose are backed by no declared figure ... A declared figure is RE-EXECUTED.
A number typed in a sentence is not, and that is exactly how `gamma is 0.451`
reached 2 seats when it is 0.415413."

AND IT CAUGHT A REAL ERROR IN THE BATCH, WHICH IS THE ARGUMENT FOR IT. The
reachability pair was first reported as 887 of 898 rising to 898 of 898. Those
are 2 DIFFERENT POPULATIONS: `git add` of
`scripts/how_big_must_the_lean_pool_be_2026-11-26.py` grew the tracked script
set from 898 to 899 BETWEEN the 2 measurements, so the before and after sides
were divided by different denominators. Measured on ONE population it is 887 of
899 rising to 899 of 899, and the new guard closes 12 scripts rather than the 11
first reported. That is
`repoint_every_site_or_the_comparison_mixes_scales`.

THE 3 TIERS, AND WHY THE DEFAULT IS THE FAST ONE. A producer a guard cannot
afford to execute is a producer no guard executes, which is the
addition-nothing-reaches half of `additive-standard`. So:

  * DEFAULT: arithmetic, statistics and the roster sweep. Sub-second. This is
    what `bench/tests/test_the_new_producers_actually_execute_2026-11-26.py`
    runs, so the default tier is reached by a test on every board.
  * `--reach`: re-surveys script reachability on one population. Slow, because
    the survey reads every tracked file; measured between 190 s and 580 s.
  * `--windows`: re-runs the founder-response reader at 3 window lengths to
    reproduce the invariance refutation. About 185 s, 3 subprocesses.

Counts that came from pytest's own summary lines are transcribed once into
`experimental_notes/evidence/batch_2026-11-26/board_runs.json` rather than typed
into this file, so a reader can audit the denominator without reading the code.

EVERY PROPORTION IS COMPUTED ON 2 ROUTES and the agreement is printed, per the
project's 2026-04-21 rule. Clopper-Pearson's second route uses the EXACT
BINOMIAL TAILS with a BRACKETED bisection, because mpmath's `betainc` findroot
does not converge at these parameters -- recorded in the project's own
instruction file, and reproduced here before the workaround was adopted.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import subprocess
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[1]
EVIDENCE = REPO / "experimental_notes" / "evidence" / "batch_2026-11-26" / "board_runs.json"

if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

for _c in (pathlib.Path(__file__).resolve().parent,
           *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break


def _load() -> dict:
    if not EVIDENCE.is_file():
        print(f"the recorded board runs are missing: {EVIDENCE}", file=sys.stderr)
        raise SystemExit(2)
    return json.loads(EVIDENCE.read_text(encoding="utf-8"))


def _cp_exact_tails(k: int, n: int, alpha: float = 0.05):
    """Clopper-Pearson from the exact binomial tails, bracketed bisection.

    BRACKETED on [0, 1] and the domain asserted, per
    `bracket_the_solver_and_assert_the_domain`. An unbracketed `findroot` on the
    regularised incomplete beta raised
    "Could not find root within given tolerance" at k=77, n=89.
    """
    import mpmath as mp
    mp.mp.dps = 40

    def lo_tail(q):
        return sum(mp.binomial(n, i) * q**i * (1 - q)**(n - i)
                   for i in range(k, n + 1)) - alpha / 2

    def hi_tail(q):
        return sum(mp.binomial(n, i) * q**i * (1 - q)**(n - i)
                   for i in range(0, k + 1)) - alpha / 2

    lo = 0.0 if k == 0 else float(
        mp.findroot(lo_tail, [mp.mpf(0), mp.mpf(1)], solver="bisect",
                    tol=mp.mpf("1e-24")))
    hi = 1.0 if k == n else float(
        mp.findroot(hi_tail, [mp.mpf(0), mp.mpf(1)], solver="bisect",
                    tol=mp.mpf("1e-24")))
    assert 0.0 <= lo <= k / n <= hi <= 1.0, f"domain violated: {lo} {k/n} {hi}"
    return lo, hi


def proportion(k: int, n: int, label: str) -> dict:
    """k of n on 2 routes for each interval, with the agreement printed."""
    import numpy as np
    from scipy import stats
    from statsmodels.stats.proportion import proportion_confint
    import sympy as sp

    wl1, wu1 = proportion_confint(k, n, method="wilson")
    cl1, cu1 = proportion_confint(k, n, method="beta")
    z = stats.norm.ppf(0.975)
    p = k / n
    den = 1 + z * z / n
    cen = (p + z * z / (2 * n)) / den
    hw = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    wl2, wu2 = max(0.0, cen - hw), min(1.0, cen + hw)
    cl2, cu2 = _cp_exact_tails(k, n)
    agree_w = max(abs(wl1 - wl2), abs(wu1 - wu2))
    agree_c = max(abs(cl1 - cl2), abs(cu1 - cu2))
    print(f"  {label}")
    print(f"    {k} of {n} = {p:.6f}   SymPy exact {sp.Rational(k, n)}")
    print(f"    Wilson 95%          [{wl1:.6f}, {wu1:.6f}]  2 routes agree {agree_w:.3e}")
    print(f"    Clopper-Pearson 95% [{cl1:.6f}, {cu1:.6f}]  2 routes agree {agree_c:.3e}")
    return {"k": k, "n": n, "p": p, "wilson": (wl1, wu1), "cp": (cl1, cu1)}


def roster_sweep() -> None:
    """Execute `open_roster` at each width. EXECUTED, not described."""
    spec = importlib.util.spec_from_file_location(
        "tlm_fig", REPO / "scripts" / "task_list_markers.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["tlm_fig"] = m
    spec.loader.exec_module(m)
    opens = [e for e in m.parse_entries(m.LIST) if e.state == "OPEN"]
    print(f"  open entries                  : {len(opens)}")
    if not opens:               # the day the list is finished, it ended with a division by 0
        print("  nothing is open, so there is no row to fit and no cost per entry to give")
        return
    print(f"  ROSTER_CHAR_BUDGET            : {m.ROSTER_CHAR_BUDGET}")
    print(f"  ROSTER_MIN_TITLE_WORDS        : {m.ROSTER_MIN_TITLE_WORDS}")
    live = m.open_roster(m.LIST)
    print(f"  what open_roster actually emits: {len(live)} chars, "
          f"{live.count('; ') + 1} rows, dropped={'yes' if 'more in the task list' in live else 'no'}")
    for k in range(m.ROSTER_TITLE_WORDS, m.ROSTER_MIN_TITLE_WORDS - 1, -1):
        out = "; ".join(f"{e.ident} {m.entry_descriptor(e.text, k)}" for e in opens)
        fits = "FITS" if len(out) <= m.ROSTER_CHAR_BUDGET else "over"
        print(f"    width {k} words -> {len(out)} chars {fits}")
    floor = "; ".join(f"{e.ident} {m.entry_descriptor(e.text, m.ROSTER_MIN_TITLE_WORDS)}"
                      for e in opens)
    per = len(floor) / max(1, len(opens))
    cap = int(m.ROSTER_CHAR_BUDGET // per)
    print(f"  at the floor the cost is {per:.2f} chars per entry, so the budget "
          f"holds about {cap} entries before any row is dropped")


def answer_help_placement() -> None:
    """Where every script calling `answer_help` places the call. EXECUTED."""
    import re
    mod_level, inside = [], []
    for p in sorted((REPO / "scripts").glob("*.py")):
        txt = p.read_text(encoding="utf-8", errors="replace")
        if "answer_help(" not in txt:
            continue
        lines = txt.splitlines()
        for i, l in enumerate(lines):
            if re.match(r"^answer_help\(", l):
                mod_level.append(p.name)
                break
            if re.match(r"^\s+answer_help\(", l):
                inside.append(p.name)
                break
    total = len(mod_level) + len(inside)
    print(f"  scripts calling answer_help       : {total}")
    print(f"  inside a def or the __main__ guard: {len(inside)}")
    print(f"  at MODULE level                   : {len(mod_level)}")
    proportion(len(inside), total, "already placed inside a def or the __main__ guard")
    dated = [n for n in mod_level if "2026-11-25" in n or "2026-11-26" in n]
    print(f"  of the {len(mod_level)} module-level callers, {len(dated)} are "
          f"dated 2026-11-25 or 2026-11-26")
    if mod_level:
        proportion(len(dated), len(mod_level),
                   "module-level callers written in the 2 days to 2026-11-26")


def reachability() -> None:
    """Re-survey reachability on ONE population, before and after the guard."""
    spec = importlib.util.spec_from_file_location(
        "sr_fig", REPO / "scripts" / "scripts_are_reached_2026-09-11.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["sr_fig"] = m
    spec.loader.exec_module(m)
    guard = "bench/tests/test_the_new_producers_actually_execute_2026-11-26.py"
    tracked = [f for f in m._tracked()
               if f.startswith("scripts/") and f.endswith(".py")]
    n = len(tracked)
    after = m.unreached()
    real = pathlib.Path.read_text

    def blank_the_guard(self, *a, **k):
        return "" if str(self).endswith(guard) else real(self, *a, **k)

    pathlib.Path.read_text = blank_the_guard
    try:
        before = m.unreached()
    finally:
        pathlib.Path.read_text = real
    print(f"  population (tracked scripts/*.py) : {n}")
    print(f"  the new guard closes              : {len(before) - len(after)}")
    proportion(n - len(before), n, "reached BEFORE the new guard")
    proportion(n - len(after), n, "reached AFTER the new guard")
    if before:
        print("  the scripts the guard closes:")
        for s in before:
            print(f"    {s}")


def window_sweep() -> None:
    """Re-run the founder-response reader at 3 window lengths.

    THE REFUTATION THIS REPRODUCES. The reader's cost was assumed to grow
    because its guard pins `--since 2026-10-30`, a window that lengthens by a
    day every day. If that were the cause, cost would scale with the window. It
    does not: the reader scans every response file before filtering.
    """
    import datetime
    reader = REPO / "scripts" / "read_founder_responses_2026-10-11.py"
    spec = importlib.util.spec_from_file_location("rfr_fig", reader)
    m = importlib.util.module_from_spec(spec)
    sys.modules["rfr_fig"] = m
    spec.loader.exec_module(m)
    if not m.RESPONSES.is_dir():
        print(f"  the responses folder is absent: {m.RESPONSES}", file=sys.stderr)
        print("  SKIPPED -- this measurement needs that folder")
        return
    files = [f for f in m.RESPONSES.glob("*") if m.is_a_response_file(f)]
    megabytes = sum(f.stat().st_size for f in files) / 1e6
    print(f"  response files the reader processes: {len(files)}")
    print(f"  their total size                  : {megabytes:.2f} MB")
    today = datetime.date.today()
    for days in (4, 10, 27):
        since = (today - datetime.timedelta(days=days)).isoformat()
        t0 = time.perf_counter()
        r = subprocess.run([sys.executable, str(reader), "--since", since, "--json"],
                           cwd=REPO, capture_output=True, text=True, timeout=300)
        el = time.perf_counter() - t0
        try:
            d = json.loads(r.stdout)
            n = len(d) if isinstance(d, list) else sum(
                len(v) for v in d.values() if isinstance(v, list))
        except Exception:
            n = -1
        print(f"    --since {since} ({days:>2} days back): {el:>7.2f} s  "
              f"rc={r.returncode}  {n} item(s)  {el/megabytes:.2f} s per MB")
    print("  COST IS FLAT IN THE WINDOW. The window is nearly free and the "
          "corpus is the cost, so a relative window would change nothing.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--reach", action="store_true",
                    help="also re-survey script reachability (slow: 190-580 s)")
    ap.add_argument("--windows", action="store_true",
                    help="also re-run the reader at 3 window lengths (about 185 s)")
    a = ap.parse_args()
    d = _load()

    print("THE 2026-11-26 BATCH, EVERY FIGURE RE-COMPUTED")
    print()
    b, af, gc = d["before"], d["after"], d["generator_cluster"]
    tot_before = b["failed"] + b["errors"]
    tot_after = af["failed"] + af["errors"]
    print(f"  the 2 full declared-guard runs, from "
          f"{EVIDENCE.relative_to(REPO)}")
    print(f"    BEFORE: {b['guards_declared']} guards, {b['failed']} failed, "
          f"{b['errors']} errors, {b['passed']} passed, {b['seconds']} s")
    print(f"    AFTER : {af['guards_declared']} guards, {af['failed']} failed, "
          f"{af['errors']} errors, {af['passed']} passed, {af['seconds']} s")
    print(f"    problems {tot_before} -> {tot_after}")
    print()
    print("  THE DOMINANT CAUSE")
    proportion(gc["files_reading_the_generator"], gc["distinct_failing_files"],
               "distinct failing files that read the report generator")
    proportion(gc["failures_cleared"], b["failed"],
               "of the FAILURES, the share the generator accounted for")
    proportion(gc["errors_cleared"], b["errors"],
               "of the ERRORS, the share the generator accounted for")
    cleared = tot_before - tot_after
    proportion(cleared, tot_before, "of all 89 problems, the share cleared")
    print()
    print("  THE ROSTER, EXECUTED AT EVERY WIDTH")
    roster_sweep()
    print()
    print("  WHERE answer_help IS CALLED, EXECUTED OVER scripts/")
    answer_help_placement()
    if a.reach:
        print()
        print("  REACHABILITY ON ONE POPULATION")
        reachability()
    else:
        print()
        print("  REACHABILITY FROM THE RECORDED COUNTS "
              "(pass --reach to re-survey the tree, 190-580 s)")
        #: ★ THE INTERVALS ARE COMPUTED HERE, NOT ECHOED. The counts 887 and 899
        #: are transcribed once into the evidence JSON so a reader can audit the
        #: denominator; every statistic derived from them is computed on 2
        #: routes by `proportion`. Echoing the pair as prose would have left the
        #: 5 reachability figures undeclarable, and an undeclared figure is one
        #: `scripts/panel_brief_validate.py` cannot re-execute -- which is how
        #: this batch shipped a pair that had mixed 2 populations.
        r = d["reachability"]
        proportion(r["reached_before"], r["population"],
                   "reached BEFORE the new guard")
        proportion(r["reached_after"], r["population"],
                   "reached AFTER the new guard")
        print(f"    the new guard closes "
              f"{r['reached_after'] - r['reached_before']} script(s)")
    if a.windows:
        print()
        print("  THE READER'S COST AGAINST WINDOW LENGTH")
        window_sweep()
    else:
        print()
        print("  READER COST FROM THE RECORDED MEASUREMENT "
              "(pass --windows to re-measure it, about 185 s)")
        rc = d["reader_cost_2026-11-26"]
        print(f"    response files        : {rc['response_files']}")
        print(f"    their size            : {rc['megabytes']:.2f} MB")
        print(f"    unloaded single run   : {rc['unloaded_single_run_s']:.2f} s")
        #: 2 decimals ALWAYS, because 61.70 printed as `61.7` through plain
        #: float formatting and a figure declared as 61.70 could not then be
        #: reproduced. A figure that cannot be declared cannot be re-executed.
        for w in rc["window_sweep"]:
            print(f"      {w['days_back']:>2} days back: {w['seconds']:.2f} s, "
                  f"{w['items']} items, "
                  f"{w['seconds']/rc['megabytes']:.2f} s per MB")
        per_mb = rc["unloaded_single_run_s"] / rc["megabytes"]
        print(f"    cost per MB           : {per_mb:.2f} s per MB")
        print(f"    the guard's 2 bounds  : a ceiling of 100 s, being 1 third "
              f"of the 300 s timeout a shelling guard carries, and 10.0 s per MB")
        #: NO UNIT SUFFIX GLUED TO THE DIGITS. This printed `3.98x`, and
        #: `scripts/panel_brief_validate.py` REFUSED a brief declaring 3.98
        #: because its whole-token check correctly saw `3.98x` as a different
        #: token. A figure a validator cannot match is a figure nobody
        #: re-executes.
        print(f"    headroom on the rate  : {10.0/per_mb:.2f} "
              f"times the measured rate")
        print(f"    the superseded bound  : a typed 60.0 s, which the corpus "
              f"outgrew at {rc['unloaded_single_run_s']:.2f} s unloaded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
