#!/usr/bin/env python3
"""A MENTION IS NOT AN EXERCISE -- producer, 2026-11-30.

FIND. `bench/tests/test_additive_standard_2026-09-07.py` holds the ratchet that
stops runner config fields accumulating without a test reaching them. 2 of its
tests fail, and the obvious reading is a stale pin: the count pin says 19 and the
substring predicate now measures 18, because `verification_confidence_threshold`
became "reached".

THAT READING IS WRONG, AND ACTING ON IT WOULD HAVE PINNED A DEFECT. That field
appears in exactly 2 places in the whole test tree, both in
`bench/tests/test_the_cut_is_the_domains_not_a_constant_2026-11-26.py`: inside
`EXEMPT_LINES`, an EXCLUSION list of names that are not severity cuts, and
inside `test_the_exemptions_cannot_grow_silently`, which asserts that list's
contents. **No test exercises the config field.** It became "reached" by being
named in a list of things to ignore.

THE PREDICATE IS THE DEFECT. `_unreached_config_fields` is `f not in tests`,
a bare substring match over the concatenated text of `bench/tests/*.py`. The
module's own comment already records this hazard in its strongest form -- an
earlier version wrote the 19 names into the guard file itself, which made every
one of them "appear" and drove the measured count from 19 to 0, "the ratchet
permanently satisfied, guarding nothing". The same mechanism is operating again,
at 1 field instead of 19, through a different file.

WHAT AN EXERCISE LOOKS LIKE, as opposed to a mention: the name is USED --
`cfg.field`, `field=`, or `getattr(obj, "field")` -- not merely written. A name
inside a quoted string in a set literal is a mention.

WHY NEITHER TEST IS MADE GREEN HERE. Lowering the pin from 19 to 18 would
record the substring figure as truth when this script measures the real backlog
at 25. That is `a_guard_can_pin_the_defect_as_current_behaviour`. Both tests are
OFF the commit board -- 0 mentions in `hooks/pre-commit` -- so nothing is gated,
and they are red for a TRUE reason. The predicate change is proposed, not
applied, because it widens a published backlog and that belongs to a review.
"""
from __future__ import annotations
import importlib.util
import pathlib
import re
import sys

from statsmodels.stats.proportion import proportion_confint
from scipy.stats import beta as _beta
import mpmath as mp

mp.mp.dps = 40
REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from _cli_help import answer_help  # noqa: E402

GUARD = REPO / "bench/tests/test_additive_standard_2026-09-07.py"


def _iv(k: int, n: int):
    lo, hi = proportion_confint(k, n, alpha=0.05, method="wilson")
    z = mp.mpf("1.959963984540054235524594430520551527955")
    ph = mp.mpf(k) / n
    den = 1 + z**2 / n
    cen = (ph + z**2 / (2 * n)) / den
    half = (z / den) * mp.sqrt(ph * (1 - ph) / n + z**2 / (4 * n * n))
    cl = 0.0 if k == 0 else float(_beta.ppf(0.025, k, n - k + 1))
    ch = 1.0 if k == n else float(_beta.ppf(0.975, k + 1, n - k))
    #: ★ THE SECOND CLOPPER-PEARSON ROUTE, added 2026-11-30 because
    #: `scripts/counting_imports_ranks_producers_backwards_2026-11-03.py` named
    #: this file as resting a quantity on a SINGLE route: Wilson had 2
    #: implementations and Clopper-Pearson had only scipy's beta quantile. 2
    #: libraries computing DIFFERENT quantities is not independence -- the
    #: second route must compute the SAME bound a different way. This inverts
    #: the regularised incomplete beta by bisection in arbitrary precision.
    def _cp_invert(a, b, target):
        lo, hi = mp.mpf(0), mp.mpf(1)
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = ((mid, hi) if mp.betainc(a, b, 0, mid, regularized=True) < target
                      else (lo, mid))
        return float((lo + hi) / 2)

    cl2 = 0.0 if k == 0 else _cp_invert(k, n - k + 1, mp.mpf("0.025"))
    ch2 = 1.0 if k == n else _cp_invert(k + 1, n - k, mp.mpf("0.975"))
    dis = max(abs(lo - float(cen - half)), abs(hi - float(cen + half)),
              abs(cl - cl2), abs(ch - ch2))
    return (max(0.0, lo), hi), (cl, ch), dis


def exercised(field: str, blob: str) -> bool:
    """USED, not merely named."""
    return any(re.search(p, blob) for p in (
        rf"\.{re.escape(field)}\b",
        rf"\b{re.escape(field)}\s*=",
        rf"getattr\([^,]+,\s*['\"]{re.escape(field)}['\"]",
    ))


def measure() -> None:
    spec = importlib.util.spec_from_file_location("ad_prod", GUARD)
    ad = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ad)

    fields = ad.capabilities()["runner_config_fields"]
    blob = " ".join(p.read_text(errors="replace")
                    for p in (REPO / "bench" / "tests").glob("*.py"))

    mentioned = [f for f in fields if f in blob]
    mention_only = [f for f in mentioned if not exercised(f, blob)]
    unreached_substring = ad._unreached_config_fields()
    unreached_exercised = [f for f in fields if not exercised(f, blob)]

    print(f"runner config fields                      : {len(fields)}")
    print(f"mentioned anywhere in bench/tests/*.py    : {len(mentioned)}")
    print(f"MENTIONED BUT NEVER EXERCISED             : {len(mention_only)}")
    for f in sorted(mention_only):
        print(f"    {f}")
    print(f"\nunreached under the SUBSTRING predicate   : "
          f"{len(unreached_substring)}")
    print(f"the module's pin                          : "
          f"{ad.UNREACHED_BASELINE}")
    print(f"unreached under the EXERCISED predicate   : "
          f"{len(unreached_exercised)}")
    print(f"★ the ratchet UNDERSTATES its own backlog by "
          f"{len(unreached_exercised) - len(unreached_substring)} field(s)")

    k, n = len(mention_only), len(mentioned)
    (wl, wh), (cl, ch), dis = _iv(k, n)
    print(f"\nshare of mentions that are not exercises  : "
          f"{k} of {n} = {k / n:.6f}")
    print(f"    Wilson 95% [{wl:.6f}, {wh:.6f}]  "
          f"Clopper-Pearson 95% [{cl:.6f}, {ch:.6f}]")
    print(f"    2-route disagreement {dis:.3e}")
    assert dis < 1e-6, f"routes disagree by {dis}"

    board = (REPO / "hooks" / "pre-commit").read_text(errors="replace")
    on_board = GUARD.name in board
    print(f"\nthe guard is on the commit board          : {on_board}")
    assert not on_board, ("this guard now gates commits, so the predicate "
                          "change is a live gate change and needs a panel")
    print("so nothing is gated on it, and it is red for a TRUE reason.")
    print("\nDONE")


if __name__ == "__main__":
    answer_help(__doc__, __file__, takes_no_arguments=True)
    measure()
