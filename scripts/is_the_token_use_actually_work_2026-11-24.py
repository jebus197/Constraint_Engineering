#!/usr/bin/env python3
"""Is the rise in token use MORE WORK, or a BIGGER CONTEXT re-read each turn?

HIS QUESTION, 2026-11-24: healthier token use is visible on the Max plan, and
the inference offered was that the fixes worked and less time is spent idle.

★ THE INFERENCE HAS A CONFOUND AND THAT IS WHY THIS SCRIPT EXISTS.
A rise in billed tokens has 3 mechanically distinct causes, and only 1 of them
is "more useful work":

  (a) OUTPUT tokens rise  -> more work actually produced.
  (b) CACHE-READ tokens rise -> the same work re-reads a BIGGER context each
      turn. `an-identifier-never-travels-alone` records that the OPEN-entry
      roster injected into every turn GROWS WITH THE BACKLOG without bound:
      863 characters when written, 2,809 measured 2026-11-13, a 3.2549x drift.
      That is billed every turn and is NOT more work.
  (c) TURNS PER HOUR rise -> less wall-clock spent waiting, which IS his claim.

Only (a) and (c) support the inference. (b) would look identical on a usage
dashboard while meaning the opposite. So all 3 are measured separately.

IDLE is measured as the gap between consecutive transcript entries. A 50-minute
commit board leaves a 50-minute hole with no entries in it, so the holes ARE the
waiting, and their share of wall-clock is the quantity his claim is about.

INSTRUMENT VALIDATION, because a regex over 1.34 GB is an instrument and not a
reading: the fast path extracts `timestamp` and `output_tokens` by regex, and
`--validate` re-reads a prefix with a full `json.loads` and demands the 2 routes
agree exactly. Lines carrying MORE than 1 match are counted and reported, since
a pasted transcript inside a message would contaminate the count.

Every proportion carries 2 interval routes. Run:
    python3 scripts/is_the_token_use_actually_work_2026-11-24.py
    python3 scripts/is_the_token_use_actually_work_2026-11-24.py --validate 200000
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

LONDON = ZoneInfo("Europe/London")
TRANSCRIPT_DIR = pathlib.Path.home() / ".claude/projects/-Users-georgejackson-Developer-Projects"

#: `output_tokens_details` must NOT match, so the colon is followed by a digit.
RE_OUT = re.compile(rb'"output_tokens"\s*:\s*(\d+)')
RE_CACHE = re.compile(rb'"cache_read_input_tokens"\s*:\s*(\d+)')
RE_TS = re.compile(rb'"timestamp"\s*:\s*"([0-9T:.Z+-]{19,32})"')

IDLE_GAP_SECONDS = 60.0


def parse_ts(raw: str) -> datetime | None:
    try:
        d = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if d.tzinfo is None:                      # naive means UTC in this transcript
        d = d.replace(tzinfo=timezone.utc)
    return d


def stream(path: pathlib.Path):
    """Yield (datetime, output_tokens, cache_read_tokens, n_matches) per line."""
    with path.open("rb") as fh:
        for line in fh:
            mt = RE_TS.search(line)
            if mt is None:
                continue
            outs = RE_OUT.findall(line)
            if not outs:
                continue
            caches = RE_CACHE.findall(line)
            d = parse_ts(mt.group(1).decode("ascii", "replace"))
            if d is None:
                continue
            yield (d, int(outs[0]), int(caches[0]) if caches else 0, len(outs))


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1.0 + z * z / n
    cen = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, cen - half), min(1.0, cen + half))


def collect(paths):
    per_day_out = defaultdict(int)
    per_day_cache = defaultdict(int)
    per_day_turns = defaultdict(int)
    per_day_span = defaultdict(float)
    per_day_idle = defaultdict(float)
    per_day_gaps = defaultdict(int)
    per_day_long = defaultdict(int)
    multi = 0
    rows = []
    for p in paths:
        last = None
        for d, out, cache, nm in stream(p):
            if nm > 1:
                multi += 1
            key = d.astimezone(LONDON).date().isoformat()
            per_day_out[key] += out
            per_day_cache[key] += cache
            per_day_turns[key] += 1
            rows.append((d, out, cache))
            if last is not None and d >= last:
                gap = (d - last).total_seconds()
                lk = last.astimezone(LONDON).date().isoformat()
                if lk == key:                       # attribute a gap to 1 day only
                    per_day_span[key] += gap
                    per_day_gaps[key] += 1
                    if gap > IDLE_GAP_SECONDS:
                        per_day_idle[key] += gap
                        per_day_long[key] += 1
            last = d
    return dict(out=per_day_out, cache=per_day_cache, turns=per_day_turns,
                span=per_day_span, idle=per_day_idle, gaps=per_day_gaps,
                long=per_day_long, multi=multi, rows=rows)


def validate(path: pathlib.Path, limit: int) -> int:
    """Re-read a prefix with full JSON and demand the 2 routes agree EXACTLY."""
    import itertools
    agree = disagree = 0
    with path.open("rb") as fh:
        for line in itertools.islice(fh, limit):
            m = RE_OUT.search(line)
            try:
                o = json.loads(line)
            except Exception:
                continue
            msg = o.get("message")
            truth = None
            if isinstance(msg, dict) and isinstance(msg.get("usage"), dict):
                truth = msg["usage"].get("output_tokens")
            if truth is None and m is None:
                continue
            if truth is not None and m is not None and int(m.group(1)) == int(truth):
                agree += 1
            elif truth is not None or m is not None:
                disagree += 1
    print(f"  INSTRUMENT VALIDATION over the first {limit} lines")
    print(f"    regex and json.loads agree : {agree}")
    print(f"    disagree                   : {disagree}")
    if disagree:
        print("    ** the regex is NOT a reading of this file; do not quote it **")
    return 0 if disagree == 0 else 4


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--validate", type=int, default=0,
                    help="re-read N lines with full JSON and compare routes")
    ap.add_argument("--since", default="2026-11-01")
    a = ap.parse_args()

    paths = sorted(TRANSCRIPT_DIR.glob("*.jsonl"), key=lambda p: p.stat().st_size)
    if not paths:
        print(f"no transcripts under {TRANSCRIPT_DIR}", file=sys.stderr)
        return 2
    if a.validate:
        return validate(paths[-1], a.validate)

    r = collect(paths)
    days = sorted(k for k in r["out"] if k >= a.since)
    if not days:
        print("no days in window", file=sys.stderr)
        return 2

    print("=" * 78)
    print("  IS THE TOKEN USE MORE WORK, OR A BIGGER CONTEXT PER TURN?")
    print("=" * 78)
    print(f"  transcripts        : {len(paths)}")
    print(f"  lines with >1 match: {r['multi']}  (contamination; 0 is clean)")
    print()
    print(f"  {'day':<12} {'turns':>6} {'out_tok':>10} {'cache_tok':>12} "
          f"{'out/turn':>9} {'cache/turn':>11} {'idle_share':>11}")
    for k in days:
        span = r["span"][k]
        idle = r["idle"][k] / span if span > 0 else float("nan")
        print(f"  {k:<12} {r['turns'][k]:>6} {r['out'][k]:>10} {r['cache'][k]:>12} "
              f"{r['out'][k]/max(1,r['turns'][k]):>9.1f} "
              f"{r['cache'][k]/max(1,r['turns'][k]):>11.0f} {idle:>11.4f}")

    # ---- the 3 causes, each as its own answer -------------------------------
    print()
    print("  (a) OUTPUT TOKENS PER TURN -- is more work being produced?")
    print("  (b) CACHE-READ PER TURN    -- is the SAME work re-reading more?")
    print("  (c) IDLE SHARE OF CLOCK    -- is less time spent waiting?")
    print()
    latest, prior = days[-1], days[-2] if len(days) > 1 else days[-1]
    for label, key in (("out", "out"), ("cache", "cache")):
        a_v = r[key][prior] / max(1, r["turns"][prior])
        b_v = r[key][latest] / max(1, r["turns"][latest])
        ratio = b_v / a_v if a_v else float("nan")
        print(f"  {label:<6} per turn  {prior} = {a_v:10.1f}   {latest} = {b_v:10.1f}"
              f"   ratio {ratio:6.4f}")

    # idle, as a proportion of GAPS (a count, so an interval applies)
    kl, nl = r["long"][latest], r["gaps"][latest]
    lo, hi = wilson(kl, nl)
    print()
    print(f"  long gaps (>{IDLE_GAP_SECONDS:.0f}s) on {latest}: "
          f"{kl}/{nl} = {kl/nl if nl else float('nan'):.6f}")
    print(f"    Wilson 95% (route 1, closed form) : [{lo:.6f}, {hi:.6f}]")
    try:
        from statsmodels.stats.proportion import proportion_confint
        lo2, hi2 = proportion_confint(kl, nl, method="wilson")
        print(f"    Wilson 95% (route 2, statsmodels) : [{lo2:.6f}, {hi2:.6f}]")
        print(f"    the 2 routes agree to: {max(abs(lo-lo2), abs(hi-hi2)):.3e}")
    except Exception as exc:                                     # pragma: no cover
        print(f"    route 2 unavailable: {exc}")
    print(f"  idle SHARE of wall-clock on {latest}: "
          f"{r['idle'][latest]/r['span'][latest] if r['span'][latest] else float('nan'):.6f}")
    print(f"  idle SHARE of wall-clock on {prior}: "
          f"{r['idle'][prior]/r['span'][prior] if r['span'][prior] else float('nan'):.6f}")
    print()
    print("  WHAT THIS DOES NOT CLAIM: it measures tokens and clock, never whether")
    print("  the work was CORRECT. A session producing more output faster can be")
    print("  producing more WRONG output faster. The idle share is also sensitive to")
    print("  the day's COMPOSITION: a day with fewer commit boards waits less with no")
    print("  fix at all, and at n = 4 days that confound cannot be separated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
