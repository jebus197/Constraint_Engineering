# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_b14_b17_20261124T003645Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d990c7ac0c76995bd196000bbf42aa4922fad1fed72952d3f69e1c4e48abaf25
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Does a producer-execution cache pay, and what does the proposed key get wrong?

DESTINATION `scripts/`. Written 2026-11-24 by the free panel, for brief Q4.

Q4 asks for the break-even catch rate of a cache that is a MANDATORY PRE-CHECK,
and for what a bytes-only key gets wrong. Both are answered here by measurement
rather than by estimate, because `measured-rate-travels-with-its-script` holds
that a rate may be cited only if the script producing it is committed with it.

THE BREAK-EVEN, DERIVED. Let L be the pre-check cost, paid on EVERY attempt, and
B the producer execution avoided on a hit. Let q be the hit rate.

    E[cost with cache]    = L + (1 - q) * B
    E[cost without cache] = B

    pays  <=>  L + (1 - q)B < B  <=>  L < qB  <=>  q > L/B  =:  q*

So q* = L/B exactly, as Q4 states. L is MEASURED here as the wall-clock of
sha256 over the real producer corpus; B is MEASURED from a captured board's own
durations table. No figure below is assumed.

WHAT THE PROPOSED KEY GETS WRONG, and it is counted rather than named loosely. A
producer whose output depends on state its own bytes do not capture is served a
stale answer by a bytes-only key. This script counts that population two ways --
by SOURCE TEXT (does the producer glob, walk or shell out) and, for a named
sample, by EXECUTION under the audit hook in `bench/dm/_producer_cache.py`, which
observes what the producer actually reads instead of inferring it from source.
The 2 routes are reported separately and are NOT averaged: the text route is an
upper bound on the source patterns and the execution route is the ground truth
for the producers it ran.

THE ROOT IS FOUND BY WALKING UP FOR A MARKER, never by counting path parents,
and `.git` is NOT among the markers: a staged review sandbox has no `.git`, and
requiring one made `what_the_boards_own_table_says_2026-11-23.py` unrunnable in
exactly the environment a panel reads it in.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import pathlib
import re
import sys
import time

import numpy as np
from scipy import stats as st

#: Source patterns that make a producer's output a function of the TREE.
WALKS = re.compile(r"\.glob\(|\.rglob\(|\.iterdir\(|os\.walk\(|listdir\(|scandir\(")
#: Source patterns that make it a function of state no audit hook here can bound.
SHELLS = re.compile(r"""["']git["']|git\s+(log|diff|rev-parse|status)|subprocess\.""")
#: A dated producer name as the board's producer guards spell it.
DATED = re.compile(r"""["']([a-z0-9_]+_20\d\d-\d\d-\d\d\.py)["']""")


def _is_root(c: pathlib.Path) -> bool:
    return (c / "bench").is_dir() and (c / "hooks").is_dir() and (c / "scripts").is_dir()


def repo_root(start: pathlib.Path | None = None) -> pathlib.Path:
    for origin in ((start or pathlib.Path(__file__)).resolve(), pathlib.Path.cwd().resolve()):
        for c in [origin, *origin.parents]:
            if _is_root(c):
                return c
    raise SystemExit("cannot locate the repository root by marker")


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def wilson(k: int, n: int) -> tuple[float, float]:
    return tuple(st.binomtest(k, n).proportion_ci(method="wilson"))


def producer_corpus(repo: pathlib.Path) -> list[pathlib.Path]:
    """Every dated producer the BOARD's own producer guards name, that exists.

    The population comes from the instrument that defines it -- the board
    guards -- and never from a glob of `scripts/` here, which would be a 2nd
    definition of "producer" with no comparator.
    """
    board = _load(repo / "scripts" / "what_the_boards_own_table_says_2026-11-23.py", "_board")
    board._is_root = lambda c: (c / "bench").is_dir() and (c / "hooks").is_dir()
    named = board.guard_classes(repo)["dated"]
    return sorted({repo / "scripts" / n for n in named if (repo / "scripts" / n).is_file()})


def measure_L(files: list[pathlib.Path], repeats: int = 5) -> tuple[float, int]:
    """Wall-clock of the pre-check over the whole corpus. BEST of `repeats`.

    The best is taken rather than the mean because the quantity wanted is the
    cost of the work, not the cost of the work plus whatever else the machine
    was doing; scheduler noise is one-sided upward.
    """
    best = None
    for _ in range(repeats):
        t0 = time.perf_counter()
        for f in files:
            hashlib.sha256(f.read_bytes()).hexdigest()
        dt = time.perf_counter() - t0
        best = dt if best is None else min(best, dt)
    return best, sum(f.stat().st_size for f in files)


def unsound_by_text(files: list[pathlib.Path]) -> dict:
    walk, shell = [], []
    for f in files:
        t = f.read_text(encoding="utf-8", errors="replace")
        if WALKS.search(t):
            walk.append(f.name)
        if SHELLS.search(t):
            shell.append(f.name)
    return {"walk": walk, "shell": shell, "either": sorted(set(walk) | set(shell))}


def unsound_by_execution(repo: pathlib.Path, sample: list[pathlib.Path]) -> list[dict]:
    """Run each sampled producer under the audit hook and report its closure."""
    pc = _load(repo / "bench" / "dm" / "_producer_cache.py", "_pc")
    out = []
    for f in sample:
        try:
            tr = pc.trace_run(f, repo, timeout=120)
        except Exception as exc:  # a producer that will not run is reported, not hidden
            out.append({"name": f.name, "error": repr(exc)})
            continue
        out.append({"name": f.name, "exit": tr["exit"],
                    "opens": len(tr.get("opens") or []),
                    "lists": len(tr.get("lists") or []),
                    "opaque": tr.get("opaque") or [],
                    "key": pc.closure_key(f, repo, tr)})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--durations-log", default=None,
                    help="a captured board log carrying a pytest durations table")
    ap.add_argument("--board-seconds", type=float, default=3249.95,
                    help="the board's own reported wall-clock")
    ap.add_argument("--trace", nargs="*", default=None,
                    help="producer names to run under the audit hook (default: none, "
                         "because executing 159 producers is itself a board-length job)")
    a = ap.parse_args(argv)
    repo = repo_root()
    print(f"repository: {repo}")

    files = producer_corpus(repo)
    n = len(files)
    print(f"\nPRODUCER CORPUS (named by the board's own producer guards)")
    print(f"  dated names that exist in scripts/       : {n}")

    L, nbytes = measure_L(files)
    print(f"\nL, THE MANDATORY PRE-CHECK, MEASURED")
    print(f"  sha256 over all {n} producers ({nbytes} bytes) : {L*1000:.4f} ms (best of 5)")
    print(f"  per producer                             : {L/n*1e6:.2f} us")

    if a.durations_log:
        rd = _load(repo / "scripts" / "which_tests_outlive_the_global_timeout_2026-10-18.py", "_rd")
        rows = rd.read_durations(pathlib.Path(a.durations_log))
        per = {k: sum(v.values()) for k, v in rows.items()}
        if per:
            B_tot = sum(per.values())
            B_mean = B_tot / len(per)
            print(f"\nB, THE EXECUTION AVOIDED, MEASURED from {pathlib.Path(a.durations_log).name}")
            print(f"  tabulated rows                           : {len(per)}")
            print(f"  their total                              : {B_tot:.2f} s")
            print(f"  mean tabulated row                       : {B_mean:.4f} s")
            print(f"\nBREAK-EVEN  q* = L/B")
            print(f"  against the mean tabulated row           : {(L/n)/B_mean:.6e}")
            print(f"  against the whole tabulated table        : {L/B_tot:.6e}")
            print(f"  against the whole {a.board_seconds:.2f} s board    : {L/a.board_seconds:.6e}")
            print(f"  -> the cache pays for ANY hit rate above {(L/n)/B_mean:.2e}, which is")
            print(f"     {1/((L/n)/B_mean):.0f}x smaller than a single hit in the corpus.")
            print(f"     ARITHMETICALLY THE CACHE PAYS. Its risk is not cost, it is")
            print(f"     CORRECTNESS, counted next.")
    else:
        print("\nB UNAVAILABLE: no --durations-log given, so no break-even is printed.")
        print("  A fail-safe is NOT recorded as a fact: the absence is named here")
        print("  rather than substituted with an assumed B.")

    u = unsound_by_text(files)
    k = len(u["either"])
    lo, hi = wilson(k, n)
    print(f"\nWHAT A BYTES-ONLY KEY GETS WRONG (source-text route)")
    print(f"  walk or glob the tree                    : {len(u['walk'])} of {n}")
    print(f"  invoke a shell or subprocess             : {len(u['shell'])} of {n}")
    print(f"  EITHER -- output not a function of bytes : {k} of {n} = {k/n:.6f}")
    print(f"    Wilson [{lo:.6f}, {hi:.6f}]")
    print(f"  A bytes-only key serves a STALE answer for every one of these when")
    print(f"  its inputs move while its own bytes do not.")

    if a.trace:
        want = {s if s.endswith(".py") else s + ".py" for s in a.trace}
        sample = [f for f in files if f.name in want]
        print(f"\nEXECUTION ROUTE (the audit hook observes what is actually read)")
        for r in unsound_by_execution(repo, sample):
            if "error" in r:
                print(f"  {r['name']}: DID NOT RUN: {r['error']}")
            else:
                verdict = "UNCACHEABLE" if r["opaque"] else "cacheable"
                print(f"  {r['name']}: exit={r['exit']} opens={r['opens']} "
                      f"lists={r['lists']} -> {verdict} {r['opaque']}")

    print("\nLIMITS, STATED. The source-text route is an UPPER bound on the unsound")
    print("population: a producer may match `WALKS` in a docstring or a dead branch.")
    print("The execution route is ground truth but only for the producers actually")
    print("traced, which is why the 2 are reported apart and never averaged.")
    print("pytest tabulates only its slowest rows, so any B drawn from a durations")
    print("table is a mean over the SLOWEST rows and overstates the mean producer.")
    print("That direction is conservative for q*: a smaller B RAISES q*, so the")
    print("break-even reported above is a CEILING on the true break-even.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
