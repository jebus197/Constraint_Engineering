#!/usr/bin/env python3
"""Where did each reviewer's test go: the reader until 25 December 2026, and the reader since.

A reviewer writes a runnable test under a finding, and the program decides the
finding by running that test. Until 25 December 2026 the reader of the replies often
gave a test to another finding, or to none. `bench/runner_core.py:_attach_falsifiers`
now goes by the test's place in the reply, and this script says what that changed.

2 PARTS.
1. THE JUDGED BLOCKS (`--judged` prints this part alone). 6 readers who saw neither
   answer assigned 165 blocks from archived replies to a finding of the reply, or to
   none (`experimental_notes/data/whose_test_is_it_2026-12-25.json`). Both ways are
   scored against them, with Wilson intervals from 2 tools.
2. THE ARCHIVE. Every different reply under `bench/logs` that writes FALSIFIER: how many
   findings got a test before and since, and how many get something else.

THE LIMITS. 77 of the 165 blocks were judged because the 2 ways gave them to different
findings, 66 because only the new way handed them over, and 22 as controls. So the
shares describe the blocks on which the 2 ways differ, not all replies. Most replies
are not tracked by git: the script says how many of the judged ones it found.

It writes nothing and executes no test. RUN: python3 scripts/where_each_test_went_2026-12-25.py
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
LOGS = REPO / "bench" / "logs"
JUDGED = REPO / "experimental_notes" / "data" / "whose_test_is_it_2026-12-25.json"
WAYS = ("until 25 December", "since")


def reader():
    """`bench/runner_core.py`, the program's own reader of replies."""
    for p in (str(REPO), str(REPO / "bench")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import runner_core
    return runner_core


def bare(code: str) -> str:
    """A test without the label or fence lines the old reader left at its top."""
    return re.sub(r"\A(?:\s*(?:FALSIFIER:?[^\n]*|```[^\n]*)\n)+", "", code or "").strip()


def digest(code: str) -> str:
    return hashlib.sha256(bare(code).encode("utf-8")).hexdigest()[:16]


def reply_of(path: pathlib.Path):
    """(seat, text) of a saved reply, or None when the file is something else."""
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(d, dict) or not isinstance(d.get("response"), str):
        return None
    return str(d.get("model_label") or d.get("model_id") or d.get("model") or "X"), d["response"]


def both_ways(seat: str, text: str, old: bool = True):
    """[(finding id without the seat, test before, test since)] for 1 reply. The old way is slow
    on long replies, 4 minutes for the archive; without `old` it is left out."""
    rc = reader()
    found = rc.parse_findings(seat, 0, text)
    before = [""] * len(found)
    if old and "FALSIFIER:" in text.upper():
        before = rc._falsifiers_by_key_or_position(found, rc._normalise_field_labels(text))
    return [(rc._strip_redundant_vendor_prefix(f.finding_id, seat).upper(), b, f.falsifier_code or "")
            for f, b in zip(found, before)]


def score(old: bool = True):
    """({(way, kind of run, outcome): number}, judged replies found, judged replies in all)"""
    items = json.loads(JUDGED.read_text(encoding="utf-8"))["blocks"]
    by_reply = collections.defaultdict(list)
    for x in items:
        by_reply[x["reply"]].append(x)
    out, found = collections.Counter(), 0
    for name, blocks in sorted(by_reply.items()):
        got = reply_of(LOGS / name)
        if got is None:
            continue
        found += 1
        rows = both_ways(*got, old=old)
        kind = "simulated" if got[0].endswith("-SIM") else "live"
        for way, column in zip(WAYS, (1, 2)):
            for x in blocks:
                holders = {r[0] for r in rows if r[column] and digest(r[column]) == x["block"]}
                if x["finding"] in ("NONE", "UNCLEAR"):
                    what = "no test, yet handed over" if holders else "no test, left out"
                elif x["finding"] in holders:
                    what = "right"
                elif holders:
                    what = "to another finding"
                elif any(r[0] == x["finding"] and r[column] for r in rows):
                    what = "its finding has another of its tests"
                else:
                    what = "lost"
                out[way, kind, what] += 1
    return out, found, len(by_reply)


def share(way: str, kind: str, counts) -> tuple:
    """(right, decided) over the blocks a way hands over or rightly leaves out."""
    right = counts[way, kind, "right"] + counts[way, kind, "no test, left out"]
    wrong = counts[way, kind, "to another finding"] + counts[way, kind, "no test, yet handed over"]
    return right, right + wrong


def wilson(k: int, n: int) -> tuple:
    """The 95 per cent Wilson interval, computed with statsmodels and with scipy."""
    from scipy.stats import binomtest
    from statsmodels.stats.proportion import proportion_confint
    lo, hi = proportion_confint(k, n, method="wilson")
    ci = binomtest(k, n).proportion_ci(method="wilson")
    if abs(lo - ci.low) > 1e-9 or abs(hi - ci.high) > 1e-9:
        raise SystemExit("the 2 tools disagree on an interval")
    return lo, hi


def archive():
    """{(kind of run, what): number} over every different reply that names a FALSIFIER."""
    out, seen = collections.Counter(), set()
    for path in sorted(LOGS.rglob("*.json")):
        if {"sandbox_harvest", "seat_evidence"} & set(path.parts) or path.stat().st_size > 5_000_000:
            continue
        got = reply_of(path)
        if got is None or "FALSIFIER" not in got[1].upper():
            continue
        key = hashlib.sha256(got[1].encode("utf-8")).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        kind = "simulated" if got[0].endswith("-SIM") else "live"
        out[kind, "replies"] += 1
        for _, before, since in both_ways(*got):
            out[kind, "findings"] += 1
            out[kind, "test before"] += bool(before)
            out[kind, "test since"] += bool(since)
            out[kind, "same test"] += bool(since) and bare(before) == bare(since)
            out[kind, "another test than before"] += bool(before and since) and bare(before) != bare(since)
            out[kind, "a test for the first time"] += bool(since) and not before
            out[kind, "a test before and none since"] += bool(before) and not since
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--judged", action="store_true", help="only the blocks the 6 readers judged")
    a = ap.parse_args(argv)
    counts, found, all_ = score()
    print(f"THE JUDGED BLOCKS, from {found} of {all_} replies found here")
    for way in WAYS:
        for kind in ("simulated", "live"):
            k, n = share(way, kind, counts)
            if n:
                lo, hi = wilson(k, n)
                print(f"  {way:18s} {kind:9s} right {k} of {n} = {k / n:.4f}, Wilson [{lo:.4f}, {hi:.4f}];",
                      ", ".join(f"{w} {c}" for (y, r, w), c in sorted(counts.items())
                                if (y, r) == (way, kind) and w not in ("right", "no test, left out")))
    if not a.judged:
        print("THE ARCHIVE, a complete count and no sample")
        c = archive()
        for kind in ("simulated", "live"):
            print(f"  {kind:9s}", ", ".join(f"{w} {n}" for (k, w), n in c.items() if k == kind))
    return 0


if __name__ == "__main__":
    reader()._log = lambda *args, **kwargs: None    # only here: a caller of `main` keeps its log
    raise SystemExit(main())
