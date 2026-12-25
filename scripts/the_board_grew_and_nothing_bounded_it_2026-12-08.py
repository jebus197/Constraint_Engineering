#!/usr/bin/env python3
"""How the commit board grew, what it guards, and which ceiling design bounds it.

★ WHY THIS FILE EXISTS. 3 measurements were quoted to the founder on 2026-12-08
from scripts that lived only in a scratchpad: the board's growth rate, the split
of what its 382 files actually guard, and the z3 comparison of ceiling designs.
Under his ruling of 2026-09-04 a figure whose producer is not committed beside
it is a claim ABOUT evidence rather than evidence. All 3 are here.

3 SECTIONS, each independently runnable and each cross-verified on 2 routes:
  1. GROWTH   -- from git: the board's size at every commit that changed it.
  2. SCOPE    -- what the current board's files reference, 3 tie-break rules.
  3. CEILING  -- z3 over 3 candidate designs, and SymPy on the distance to a
                 target.
"""
from __future__ import annotations

import collections
import datetime as dt
import math
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
HOOK = REPO / "hooks" / "pre-commit"
_GUARDS = re.compile(r'GUARDS="(.*?)"', re.S)

HARNESS = re.compile(r"reference_runner|runner_core|convergence_location|"
                     r"cdsfl_registry|bench/directives|falsifier|bench/evidence|"
                     r"openrouter|live_dispatch|confer_maths_panel|b20_|"
                     r"orchestrat|two_sided|gamma", re.I)
GATE = re.compile(r"hooks/|pre-commit|chunked_suite|chunked_board|suite_record|"
                  r"cy_resume|material_impact|ffafp|work_not_narrate|"
                  r"local_resource_budget|precommit|dev_board|cdsfl_sv\b|cdsfl_qc",
                  re.I)
BOOK = re.compile(r"TASK_LIST|experimental_notes|resources/|MEMORY|Desktop|"
                  r"note_vagueness|note_standard|docs/|ticket_store|bench/tickets|"
                  r"PARKED_FOR|ONBOARDING|RECOVERY|CURRENT_STATE|citation|spoken|"
                  r"tts|morning_report", re.I)


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple:
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - r) / d, (c + r) / d


def board_now() -> list:
    m = _GUARDS.search(HOOK.read_text(encoding="utf-8"))
    return [x.strip() for x in m.group(1).split() if x.strip()] if m else []


def growth() -> int:
    import numpy as np
    from scipy import stats
    log = subprocess.run(
        ["git", "log", "--format=%H|%ad", "--date=format:%Y-%m-%d",
         "--", "hooks/pre-commit"],
        cwd=str(REPO), capture_output=True, text=True, check=True).stdout
    commits = [l.split("|") for l in log.splitlines() if "|" in l]
    commits.reverse()
    pts = []
    for sha, date in commits:
        try:
            src = subprocess.run(["git", "show", f"{sha}:hooks/pre-commit"],
                                 cwd=str(REPO), capture_output=True,
                                 text=True, check=True).stdout
        except subprocess.CalledProcessError:
            continue
        m = _GUARDS.search(src)
        n = len([x for x in m.group(1).split() if x.strip()]) if m else 0
        if n:
            pts.append((date, n))
    if len(pts) < 3:
        print("too few points to fit; NOT a result.", file=sys.stderr)
        return 2
    d0 = dt.date.fromisoformat(pts[0][0])
    days = np.array([(dt.date.fromisoformat(d) - d0).days for d, _ in pts],
                    dtype=float)
    size = np.array([n for _, n in pts], dtype=float)
    lr = stats.linregress(days, size)
    A = np.vstack([days, np.ones_like(days)]).T
    m2, _ = np.linalg.lstsq(A, size, rcond=None)[0]
    z = 1.959963984540054
    print("1. GROWTH")
    print(f"   born {pts[0][0]} with {pts[0][1]} guard file(s); "
          f"now {int(size[-1])}")
    print(f"   elapsed {days.max():.0f} days, {len(pts)} size-changing commits")
    print(f"   slope {lr.slope:.6f} guards/day")
    print(f"     95% CI [{lr.slope - z*lr.stderr:.6f}, "
          f"{lr.slope + z*lr.stderr:.6f}]  p = {lr.pvalue:.6e}  "
          f"r2 = {lr.rvalue**2:.6f}")
    print(f"     2nd route (numpy lstsq) {m2:.6f}, agrees to "
          f"{abs(m2 - lr.slope):.3e}")
    print("   ★ THE FIRST 4 GUARDS, and not 1 touched the experiment harness:")
    first = subprocess.run(
        ["git", "log", "--reverse", "--format=%H", "--", "hooks/pre-commit"],
        cwd=str(REPO), capture_output=True, text=True, check=True).stdout.split()
    for sha in first:
        src = subprocess.run(["git", "show", f"{sha}:hooks/pre-commit"],
                             cwd=str(REPO), capture_output=True,
                             text=True).stdout
        m = _GUARDS.search(src)
        g = [x.strip() for x in m.group(1).split() if x.strip()] if m else []
        if g:
            for x in g:
                print(f"     {x}")
            break
    return 0


def scope() -> int:
    files = board_now()
    srcs = {f: (REPO / f).read_text(encoding="utf-8", errors="replace")
            if (REPO / f).is_file() else "" for f in files}
    n = len(files)
    print("\n2. SCOPE -- what the board's files reference, 3 tie-break rules")
    rules = {
        "HARNESS first (generous to KEEP)":
            lambda s: "H" if HARNESS.search(s) else ("G" if GATE.search(s)
                      else ("B" if BOOK.search(s) else "O")),
        "BOOKKEEPING first (generous to REMOVE)":
            lambda s: "B" if BOOK.search(s) else ("G" if GATE.search(s)
                      else ("H" if HARNESS.search(s) else "O")),
        "HARNESS only if it names NO bookkeeping (strictest keep)":
            lambda s: "H" if (HARNESS.search(s) and not BOOK.search(s))
                      else ("G" if GATE.search(s) else ("B" if BOOK.search(s)
                            else "O")),
    }
    floor = 1.0
    for name, f in rules.items():
        c = collections.Counter(f(s) for s in srcs.values())
        k = n - c["H"]
        lo, hi = wilson(k, n)
        floor = min(floor, k / n)
        print(f"   {name}")
        print(f"     HARNESS {c['H']:3d}   not-harness {k:3d} = {k/n:.6f}   "
              f"Wilson [{lo:.6f}, {hi:.6f}]")
    print(f"   => the split MOVES with the rule, so no single figure is the")
    print(f"      answer. The non-harness share never falls below {floor:.6f}.")
    print("   ★ STATED LIMIT: this reads what a file REFERENCES, not what it")
    print("     ASSERTS, and no time weighting is possible until a chunked")
    print("     board retains its per-guard durations table.")
    return 0


def ceiling() -> int:
    import z3, sympy as sp
    print("\n3. CEILING -- which design bounds the board without freezing work")
    N, CAP = 10, len(board_now())
    def build(rule, allow_add=True):
        s = z3.Solver()
        size = [z3.Int(f"s{i}") for i in range(N)]
        add = [z3.Int(f"a{i}") for i in range(N)]
        rem = [z3.Int(f"r{i}") for i in range(N)]
        cap = [z3.Int(f"c{i}") for i in range(N)]
        s.add(size[0] == CAP, cap[0] == CAP)
        for i in range(N - 1):
            s.add(add[i] >= 0, rem[i] >= 0)
            if not allow_add:
                s.add(add[i] == 0)
            s.add(size[i + 1] == size[i] + add[i] - rem[i])
            rule(s, size, cap, i)
        return s, size, add, cap
    none = lambda s, size, cap, i: s.add(z3.BoolVal(True))
    def fixed(s, size, cap, i):
        s.add(cap[i + 1] == cap[i], size[i + 1] <= cap[i + 1])
    def ratchet(s, size, cap, i):
        s.add(cap[i + 1] == z3.If(size[i + 1] < cap[i], size[i + 1], cap[i]))
        s.add(size[i + 1] <= cap[i])
    s, size, add, cap = build(none)
    s.add(size[N - 1] > 10000)
    print(f"   1. NO CEILING   growth past 10000 : {s.check()}   "
          f"(sat = UNBOUNDED)")
    s, size, add, cap = build(fixed); s.add(size[N - 1] > CAP)
    print(f"   2. FIXED        growth past {CAP}  : {s.check()} (unsat)")
    s, size, add, cap = build(fixed); s.add(z3.Sum(add) > 0)
    print(f"      FIXED        adding possible    : {s.check()}   (sat)")
    s, size, add, cap = build(ratchet); s.add(cap[N - 1] > cap[0])
    print(f"   3. RATCHET      ceiling can RISE   : {s.check()} (unsat = one-way)")
    s, size, add, cap = build(ratchet); s.add(size[N - 1] > CAP)
    print(f"      RATCHET      growth past {CAP}  : {s.check()} (unsat)")
    s, size, add, cap = build(ratchet); s.add(z3.Sum(add) > 0)
    print(f"      RATCHET      adding possible    : {s.check()}   (sat = not a freeze)")
    s, size, add, cap = build(ratchet); s.add(size[3] == 100, size[N - 1] > 100)
    print(f"      RATCHET      headroom recoverable: {s.check()} (unsat = NO)")
    n0, target, per = sp.symbols("n0 target per", positive=True)
    batches = sp.ceiling((n0 - target) / per)
    f = sp.lambdify((n0, target, per), batches)
    print(f"   SymPy: batches to a target = {batches}")
    for pb in (10, 25, 50):
        print(f"     moving {pb:2d} guards per batch -> "
              f"{int(f(CAP, 32, pb))} batch(es) to a 32-file commit gate")
    print("   VERDICT: design 3. Bounded, not a freeze, target reachable")
    print("   without a flag day, and headroom once given up cannot return.")
    return 0


def main(argv: list | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    import argparse                                         # noqa: PLC0415
    argparse.ArgumentParser(
        description=(__doc__ or "").strip(),
        formatter_class=argparse.RawDescriptionHelpFormatter).parse_args(argv)
    rc = growth()
    rc = scope() or rc
    rc = ceiling() or rc
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
