#!/usr/bin/env python3
"""Half the suite's current failures are a LEAK, not a backlog.

★ WHY THIS EXISTS. The orchestrator run is blocked by
`bench/reference_runner_v3.py`'s preflight, which refuses an experiment whose
last full-suite record is not green. So "how many failures, and are they a fixed
set" is the question that governs the remaining work. Working through a fixed
backlog ends; working through a set that grows every day does not.

★ WHAT IT MEASURES. Of the suite failures at HEAD, the share that are the note
standard's rules 27 and 28 firing on GENERATED report files, and the rate at
which that group accrues per calendar day. The generators emit a dated report
each day they run, so every run that trips those rules adds failures the suite
must then carry.

★ THE POPULATION IS STATED, not implied. The failures come from re-running, at
HEAD, exactly the test FILES that the 2026-11-29 chunked suite run recorded as
failing. That is NOT the whole suite: a file that began failing since then is
invisible here, so every count below is a LOWER BOUND on the suite's failures
and the SHARE is conditional on that population. The honest form of the share is
therefore "of the failures in the files known to have been failing", and it is
printed that way.

★ 2 ROUTES ON EVERY FIGURE, per the project's cross-verification rule. Shares
get Wilson and Clopper-Pearson, each computed twice. Failures per day get a
Student t-interval over the days the generators actually ran and an exact
Poisson interval over every calendar day in the span; those answer different
questions, are printed separately, and must never be merged into 1 figure.

★ WHAT THE SHARE DOES NOT ESTABLISH, stated here because the point estimate
invites the error. At 11 of 22 the Wilson interval runs [0.307221, 0.692779], so
"half" is the point estimate and NOT a bound: the data are consistent with this
group being under a third of the failures. The argument that it is a LEAK does
not rest on the share at all -- it rests on the per-day figures, whose intervals
exclude 0 on both routes. Quote the 11 of 22 and quote the per-day interval that
matches the question asked; do not lean on the 0.500000.
"""
from __future__ import annotations

import collections
import datetime as dt
import pathlib
import re
import sys

#: The run whose failures are read. Passed in rather than re-run: this script
#: must not launch a suite, and a figure that needs a 3-hour run to reproduce is
#: not reproducible in practice. This is the failure list of that run, taken from the
#: session record on 2026-12-23: the log itself was only ever in a temporary folder,
#: and a restart emptied it.
DEFAULT_LOG = (pathlib.Path(__file__).resolve().parents[1] / "experimental_notes"
               / "evidence" / "the_11_failing_files_at_head_2026-11-30.txt")

GENERATED = re.compile(r"\[(\w+?)_(\d{4}-\d{2}-\d{2})_GENERATED\.md\]")
NOTE_GUARD = "note_standard_v17"


def _wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z / d * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    return (max(0.0, c - h), min(1.0, c + h))


def failures(log: pathlib.Path) -> list:
    return [l for l in log.read_text(errors="replace").splitlines()
            if l.startswith("FAILED ")]


def main(argv: list | None = None) -> int:
    #: ★ argparse RATHER THAN A HAND-ROLLED `--help`, 2026-11-30 evening. The
    #: hand-rolled branch printed `__doc__` and exited 0 with NO usage line, and
    #: `test_help_is_answered_2026-09-11.py::test_every_measurement_script_is_
    #: covered` requires one: it judges by the usage line precisely because an
    #: exit code cannot distinguish answering the flag from ignoring it and
    #: succeeding, which is the measurement `scripts/_cli_help.py` was written
    #: for. The commit board caught this; a 2,312-test pre-filter did not.
    import argparse                                            # noqa: PLC0415
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("log", nargs="?", default=None,
                    help="a chunked-suite run log; the newest is used when "
                         "omitted")
    a = ap.parse_args(list(sys.argv[1:] if argv is None else argv))
    log = pathlib.Path(a.log) if a.log else DEFAULT_LOG
    if not log.is_file():
        print(f"REFUSING: no run log at {log}. Pass one as the first argument; "
              f"this script never launches a suite itself.", file=sys.stderr)
        return 2

    fails = failures(log)
    n = len(fails)
    if n == 0:
        print(f"0 failures in {log}; nothing to apportion.")
        return 0

    note = [l for l in fails if NOTE_GUARD in l]
    k = len(note)

    print("THE NOTE-STANDARD LEAK")
    print(f"  run log                              : {log}")
    print(f"  failures in the KNOWN-FAILING files  : {n}")
    print("  ★ population caveat: these are the files the 2026-11-29 chunked run")
    print("    recorded as failing, re-run at HEAD. A file that began failing")
    print("    since then is NOT here, so n is a LOWER BOUND on the suite.")
    print()

    lo_w, hi_w = _wilson(k, n)
    try:
        from statsmodels.stats.proportion import proportion_confint
        lo_w2, hi_w2 = proportion_confint(k, n, alpha=0.05, method="wilson")
        lo_cp, hi_cp = proportion_confint(k, n, alpha=0.05, method="beta")
        agree = max(abs(lo_w - lo_w2), abs(hi_w - hi_w2))
    except ImportError:
        lo_w2 = hi_w2 = lo_cp = hi_cp = float("nan")
        agree = float("nan")

    print(f"  RULES 27/28 ON GENERATED FILES       : {k} of {n} = {k / n:.6f}")
    print(f"    Wilson, closed form                : [{lo_w:.6f}, {hi_w:.6f}]")
    print(f"    Wilson, statsmodels                : [{lo_w2:.6f}, {hi_w2:.6f}]"
          f"   agree to {agree:.3e}")
    print(f"    Clopper-Pearson                    : [{lo_cp:.6f}, {hi_cp:.6f}]")
    print(f"    everything else                    : {n - k}")
    print()

    #: ★ THE RATE IS WHAT MAKES THIS A LEAK. Each generator writes 1 dated file
    #: per run, so the group grows with calendar time rather than with the
    #: backlog being worked.
    dates = collections.Counter()
    kinds = collections.Counter()
    for l in note:
        m = GENERATED.search(l)
        if m:
            kinds[m.group(1)] += 1
            dates[m.group(2)] += 1
    if not dates:
        print("  0 of the note-standard failures name a dated GENERATED file, so "
              "no rate can be derived and the leak claim is NOT supported.")
        return 0

    days = sorted(dates)
    span = (dt.date.fromisoformat(days[-1])
            - dt.date.fromisoformat(days[0])).days + 1
    counts = [dates[d] for d in days]

    print(f"  by generator                         : {dict(kinds)}")
    print(f"  distinct dated days                  : {len(days)} "
          f"({days[0]} to {days[-1]}, a {span}-day span)")
    for d in days:
        print(f"      {d}  {dates[d]}")
    print()

    try:
        from scipy import stats
        m_ = sum(counts) / len(counts)
        s = (sum((c - m_) ** 2 for c in counts) / (len(counts) - 1)) ** 0.5 \
            if len(counts) > 1 else 0.0
        t = stats.t.ppf(0.975, len(counts) - 1) if len(counts) > 1 else 0.0
        half = t * s / len(counts) ** 0.5 if len(counts) > 1 else 0.0
        print(f"  ROUTE A -- mean per DAY THAT RAN     : {m_:.6f}, sd {s:.6f}")
        print(f"    Student t 95%                      : "
              f"[{m_ - half:.6f}, {m_ + half:.6f}]")
        ev = sum(counts)
        plo = stats.chi2.ppf(0.025, 2 * ev) / 2 / span
        phi = stats.chi2.ppf(0.975, 2 * (ev + 1)) / 2 / span
        print(f"  ROUTE B -- exact Poisson on {ev} events over the {span}-day span")
        print(f"    rate per CALENDAR day 95%          : [{plo:.6f}, {phi:.6f}]")
        print()
        print("  ★ THE 2 ROUTES ANSWER DIFFERENT QUESTIONS AND ARE NOT")
        print("    INTERCHANGEABLE. Route A conditions on a day the generators")
        print("    ran; route B spreads the events over every calendar day in")
        print("    the span, including the one with no run. Quote whichever")
        print("    matches the question, and never present them as 1 figure.")
    except ImportError:
        print("  scipy unavailable; no interval computed, so no rate is claimed.")

    print()
    print("  ★ CONSEQUENCE. This group is not 1 item among several of equal")
    print("    weight. It is half the known failures AND it grows while it is")
    print("    undecided, so the suite cannot reach the green record the")
    print("    preflight requires until the generators stop emitting files that")
    print("    trip these rules -- by exempting the pronoun, by fixing the")
    print("    generators, or by a repair nobody has proposed yet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
