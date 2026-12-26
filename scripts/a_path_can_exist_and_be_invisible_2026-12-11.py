#!/usr/bin/env python3
"""F16: how many archived briefs name a path a seat sandbox cannot see?

THE QUESTION THIS ANSWERS IS NOT "IS THE DEFECT REAL". That was settled by
execution: a `.py` file written under `bench/logs/` is dropped by
`.gitignore:48` while `some_report.json` survives via the `!**/*report*.json`
negation at line 50, and a control outside `bench/logs/` is visible -- so the
probe is not vacuous.

THE QUESTION IS WHETHER THE NEW CHECK MAY REFUSE A BRIEF, and the standard for
that is `scripts/panel_brief_validate.py`'s own, stated in its prose: a check
shipped as a REFUSAL rejected 134 of 139 archived briefs = 0.964029 and
rejected the TEMPLATE ITSELF, and was reverted the same day. The module records
the accepted rate for a required check as the disagreement check's
12 of 95 = 0.126316. So the rate is measured FIRST and the refuse/report
decision follows the number rather than preceding it.

Every proportion carries a Wilson and a Clopper-Pearson interval on 2
independent routes, per the 21 April 2026 two-tool rule.
"""
from __future__ import annotations

import importlib.util
import math
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]


def _load():
    sp = importlib.util.spec_from_file_location(
        "_pbv", REPO / "scripts" / "panel_brief_validate.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_pbv"] = m
    sp.loader.exec_module(m)
    return m


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1.0 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def clopper(k: int, n: int, alpha: float = 0.05) -> tuple:
    """Exact interval from the BETA quantile, via scipy."""
    if n == 0:
        return (0.0, 1.0)
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - alpha / 2, k + 1, n - k))
    return (lo, hi)


def tail_route(k: int, n: int, alpha: float = 0.05) -> tuple:
    """SECOND ROUTE: solve the exact binomial tail equations by bisection,
    never calling the beta quantile, so an error in 1 route cannot hide."""
    from math import comb

    def upper_tail(p):      #: P(X >= k)
        return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))

    def lower_tail(p):      #: P(X <= k)
        return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))

    def bisect(f, target):
        lo, hi = 0.0, 1.0
        for _ in range(240):
            mid = (lo + hi) / 2
            if f(mid) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    lo = 0.0 if k == 0 else bisect(upper_tail, alpha / 2)
    hi = 1.0 if k == n else bisect(lambda p: -lower_tail(p), -alpha / 2)
    return (lo, hi)


def main() -> int:
    V = _load()
    briefs = sorted(REPO.glob("bench/logs/*/BRIEF.md"))
    tmpl = REPO / "bench" / "directives" / "universal" / "panel_brief_template.md"
    print(f"archived briefs found: {len(briefs)}")
    print(f"sandbox-visible paths: {len(V._sandbox_visible_set())}\n")

    hits, miss_only, both = [], [], []
    for b in briefs:
        try:
            t = b.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        inv = V.named_paths_a_sandbox_cannot_see(t)
        absent = V.named_paths_that_do_not_exist(t)
        if inv:
            hits.append((b.parent.name, [c for c, _ in inv]))
        if absent and not inv:
            miss_only.append(b.parent.name)
        if absent and inv:
            both.append(b.parent.name)

    n, k = len(briefs), len(hits)
    print(f"★ briefs naming a path that EXISTS but a sandbox CANNOT SEE: {k} of {n}")
    t_inv = []
    if n:
        wl, wh = wilson(k, n)
        cl, ch = clopper(k, n)
        tl, th = tail_route(k, n)
        print(f"  rate = {k / n:.6f}")
        print(f"  Wilson          [{wl:.6f}, {wh:.6f}]")
        print(f"  Clopper-Pearson [{cl:.6f}, {ch:.6f}]  (beta quantile)")
        print(f"  exact tails     [{tl:.6f}, {th:.6f}]  (bisection, 2nd route)")
        print(f"  the 2 exact routes agree to {max(abs(cl - tl), abs(ch - th)):.3e}")
    print(f"\n  briefs with an ABSENT path only (the old check's population): {len(miss_only)}")
    print(f"  briefs failing BOTH checks: {len(both)}")

    #: THE TEMPLATE TEST. The composability refusal was reverted because it
    #: refused the document that DEFINES a valid brief. Any new check must pass
    #: it, or an author following the template produces a refused brief.
    if tmpl.exists():
        t_inv = V.named_paths_a_sandbox_cannot_see(tmpl.read_text(encoding="utf-8"))
        print(f"\n★ THE TEMPLATE ITSELF: {len(t_inv)} finding(s) -- "
              f"{'PASSES' if not t_inv else 'REFUSED, which disqualifies a refusal'}")
        for c, why in t_inv:
            print(f"    {c}: {why}")

    if hits:
        print("\n  offenders:")
        for name, paths in hits[:10]:
            print(f"    {name}: {', '.join(paths[:3])}")
        if len(hits) > 10:
            print(f"    ... and {len(hits) - 10} more")

    #: THE DECISION RULE, STATED SO IT CAN FAIL.
    print("\n  DECISION RULE (fixed before the number was known):")
    print("    rate <= 0.126316 AND the template passes -> admissible as a REFUSAL")
    print("    otherwise -> REPORTED, never refused, like check_declared_figures")
    if n:
        ok = (k / n) <= 0.126316 and not t_inv
        print(f"    => {'REFUSAL' if ok else 'REPORT ONLY'}")
    return 0


if __name__ == "__main__":
    from _cli_help import answer_help  # noqa: PLC0415
    answer_help(__doc__, __file__, takes_no_arguments=True)
    raise SystemExit(main())
