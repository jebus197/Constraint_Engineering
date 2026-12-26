#!/usr/bin/env python3
"""What the 2 free seats disagreed about in the 2026-12-09 blind round.

MATERIAL-IMPACT: DIRECTED

WHY THIS SCRIPT EXISTS. The joint round's brief quotes 9 numeric claims, and
`measured-rate-travels-with-its-script` says a cited proportion must have its
producer committed beside it. This is that producer.

WHY ITS FIGURES ARE **NOT** DECLARED AS `<!-- figure: -->` ROWS IN THE BRIEF.
`scripts/panel_brief_validate.py` RE-EXECUTES a declared figure, and it executes
it BARE -- which means against HEAD. The round replies this script reads
(`bench/logs/batch_todays_fixes_2026-12-09_joint/{cc2,fable}.json`) are
UNCOMMITTED at the time the brief is dispatched, so a declared figure would run
a producer against a revision where its inputs do not exist and fail for a
reason unrelated to the figure's truth. The project's own instruction covers
this case in as many words: a figure true only of the working tree may not be
declared; state it with its revision named instead. So the brief names the
provenance in prose and this script is the committed route to the numbers.

THE PAIRING IS DECLARED, NOT INFERRED. `SUBJECT_PATTERNS` is a hand-written map
from a subject key to the substrings that identify it in a seat's TRIAGE title,
and every pair it forms is PRINTED so a reader can audit it. A subject matching
a different number of findings in the 2 seats is reported as UNPAIRED rather
than guessed at -- which is what happens to the C1 digest, where `fable` raised
2 findings and `cc2` raised 1.

TWO ROUTES FOR EVERY INTERVAL, per the 21 Apr 2026 rule. Wilson comes from
statsmodels and from a NumPy closed form; Clopper-Pearson from
`scipy.stats.beta.ppf` and from an mpmath bisection with an asserted sign change
and an asserted domain. THE mpmath ROUTE CAUGHT A REAL ERROR WHEN IT WAS WRITTEN:
the first version put `alpha/2` on the upper bound and `1-alpha/2` on the lower,
and returned the inverted interval [0.805880, 0.194120]. The domain assertion is
what found it, not the solver.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROUND = "batch_todays_fixes_2026-12-09_joint"
SEATS = ("cc2", "fable")
TRIAGE = re.compile(
    r"^TRIAGE\s*\|\s*(?P<title>.*?)\s*\|\s*severity=(?P<sev>\S+)\s*\|\s*"
    r"escalate=(?P<esc>\S+)", re.M)

#: subject key -> substrings (lowercased) that identify it in a TRIAGE title.
SUBJECT_PATTERNS = {
    "quarantine_nonliteral": ("non-literal quarantine",),
    "c1_digest": ("c1 digest",),
    "interaction_caller": ("interaction_record",),
    "falsifier_read": ("read-producer", "falsifier read"),
    "guard_deleted": ("board guard deleted", "board guard could be deleted"),
}


def repo() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parent.parent


def seat_findings(round_name: str = ROUND) -> dict:
    """{seat: [(title, severity, escalation), ...]} from the landed replies."""
    out = {}
    base = repo() / "bench" / "logs" / round_name
    for seat in SEATS:
        f = base / f"{seat}.json"
        if not f.is_file():
            raise SystemExit(
                f"REFUSED: {f.relative_to(repo())} is absent. This producer "
                f"reads an UNCOMMITTED round; run it in the working tree that "
                f"holds the round, not against a bare revision.")
        body = json.loads(f.read_text(encoding="utf-8"))["response"]
        out[seat] = [(m.group("title"), m.group("sev"), m.group("esc"))
                     for m in TRIAGE.finditer(body)]
    return out


def subject_of(title: str) -> str | None:
    low = title.lower()
    for key, pats in SUBJECT_PATTERNS.items():
        if any(p in low for p in pats):
            return key
    return None


def pairs(findings: dict) -> tuple[list, list]:
    """(paired, unpaired_keys). A subject pairs only at 1 finding per seat."""
    paired, unpaired = [], []
    for key in SUBJECT_PATTERNS:
        per = {s: [r for r in findings[s] if subject_of(r[0]) == key]
               for s in SEATS}
        if all(len(v) == 1 for v in per.values()):
            paired.append((key, per[SEATS[0]][0], per[SEATS[1]][0]))
        else:
            unpaired.append((key, {s: len(v) for s, v in per.items()}))
    return paired, unpaired


def wilson_two_routes(x: int, n: int) -> tuple:
    from statsmodels.stats.proportion import proportion_confint
    import numpy as np
    a = proportion_confint(x, n, alpha=0.05, method="wilson")
    z = 1.959963984540054
    ph, den = x / n, 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    hw = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return (float(a[0]), float(a[1])), (c - hw, c + hw)


def cp_two_routes(x: int, n: int, alpha: float = 0.05) -> tuple:
    from scipy.stats import beta as sbeta
    import mpmath as mp
    mp.mp.dps = 40
    a = (0.0 if x == 0 else float(sbeta.ppf(alpha / 2, x, n - x + 1)),
         1.0 if x == n else float(sbeta.ppf(1 - alpha / 2, x + 1, n - x)))

    def root(a_, b_, target):
        g = lambda p: mp.betainc(a_, b_, 0, p, regularized=True) - target
        lo, hi = mp.mpf("1e-15"), mp.mpf(1) - mp.mpf("1e-15")
        assert g(lo) * g(hi) < 0, "NO SIGN CHANGE: the bracket holds no root"
        return float(mp.findroot(g, (lo, hi), solver="bisect",
                                 tol=mp.mpf("1e-30")))

    # LOWER: alpha/2 on Beta(x, n-x+1). UPPER: 1-alpha/2 on Beta(x+1, n-x).
    lo = 0.0 if x == 0 else root(x, n - x + 1, alpha / 2)
    hi = 1.0 if x == n else root(x + 1, n - x, 1 - alpha / 2)
    assert 0.0 <= lo <= hi <= 1.0, f"DOMAIN VIOLATED: [{lo}, {hi}]"
    return a, (lo, hi)


def main(argv=None) -> int:
    #: ★ --help ANSWERED BEFORE ANY WORK, 2026-12-09. Without this the flag
    #: was ignored and the whole measurement ran, which
    #: `test_help_is_answered_2026-09-11.py` refuses. Caught by chunk 9 of
    #: the commit board. The helper returns immediately on an empty argv, so
    #: a plain run reaches exactly the code it reached before.
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from _cli_help import answer_help
    answer_help(__doc__, __file__, takes_no_arguments=True)
    argv = list(sys.argv[1:] if argv is None else argv)
    f = seat_findings()
    tot = sum(len(v) for v in f.values())
    crit = sum(1 for v in f.values() for r in v if r[1] == "CRITICAL")
    paired, unpaired = pairs(f)
    disagree = [k for k, a, b in paired if a[1] != b[1]]

    print(f"round: {ROUND}  (UNCOMMITTED working-tree artefact)")
    for s in SEATS:
        print(f"  {s}: {len(f[s])} findings, "
              f"{sum(1 for r in f[s] if r[1] == 'CRITICAL')} CRITICAL")
    print(f"\nPAIRED SUBJECTS ({len(paired)}), pairing declared in "
          f"SUBJECT_PATTERNS and printed for audit:")
    for k, a, b in paired:
        mark = "  <-- SEVERITY DISAGREEMENT" if a[1] != b[1] else ""
        print(f"  {k}{mark}")
        print(f"      {SEATS[0]:6s} [{a[1]:12s}] {a[0]}")
        print(f"      {SEATS[1]:6s} [{b[1]:12s}] {b[0]}")
    for k, counts in unpaired:
        print(f"  UNPAIRED {k}: {counts} -- not 1 per seat, so NOT paired")

    for x, n, label in ((len(disagree), len(paired),
                         "severity disagreement on paired subjects"),
                        (crit, tot, "CRITICAL share of all findings")):
        w1, w2 = wilson_two_routes(x, n)
        c1, c2 = cp_two_routes(x, n)
        print(f"\n{label}: {x} of {n} = {x / n:.6f}")
        print(f"   Wilson statsmodels [{w1[0]:.6f}, {w1[1]:.6f}] | "
              f"NumPy [{w2[0]:.6f}, {w2[1]:.6f}] "
              f"agree {max(abs(w1[0]-w2[0]), abs(w1[1]-w2[1])):.2e}")
        print(f"   CP     scipy       [{c1[0]:.6f}, {c1[1]:.6f}] | "
              f"mpmath [{c2[0]:.6f}, {c2[1]:.6f}] "
              f"agree {max(abs(c1[0]-c2[0]), abs(c1[1]-c2[1])):.2e}")

    seen_once = tot - 2 * len(paired)
    print(f"\n{seen_once} findings were seen by only 1 seat "
          f"({tot} total - 2 x {len(paired)} paired)")
    if "--check" in argv and not disagree:
        print("\n--check: 0 disagreements, so a joint round buys no resolution")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
