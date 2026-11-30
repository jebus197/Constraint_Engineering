#!/usr/bin/env python3
"""A PRONOMINAL `one` IS NOT A COUNT -- producer, 2026-11-30.

FIND. The full suite refuses 9 generated report files through
`bench/tests/test_note_standard_v17_enforced_2026-08-26.py::TestTheRealNotes::test_v17_notes_obey_rules_27_and_28`.
Asked for the actual hits, **every one of the 47 is the single token `one`** in
3 casings, and there are **0** rule-28 hits at all. Reading the clauses splits
them: most are PRONOUNS -- "what can overturn one", "until one does", "has been
given one" -- where the guard accuses correct English. A real minority are
COUNTS -- "One seat", "ONE call", "one rule", "One real condition" -- which his
`no-word-numbers` ruling requires in digits.

SO THERE ARE 2 DEFECTS, NOT 1, AND THEY NEED OPPOSITE REPAIRS.
  1. The 4 genuine counts are authored in
     `experimental_notes/data/morning_report_decisions.json` and are fixed there.
  2. The lint's pronoun exemption is INCOMPLETE. It is not absent:
     `_PRONOUN_ONE_WITH_MODIFIER`, added 2026-11-03, already forgives `the
     expensive one` and `an inherited one`, but it requires an ARTICLE plus a
     modifier, so a bare pronominal `one` after a verb or as a clause subject
     was never in scope.

THE CANDIDATE, AND WHY IT CANNOT HIDE A NUMBER. A COUNT use of `one` is
`one <noun>`. A PRONOUN use is followed by punctuation, a conjunction, a
relative, a preposition or an auxiliary. The pattern below matches only the
token `one` in that second position, so a spelled `two`, `three` or higher is
untouched by construction -- which is the same safety argument, and the same
check, that the 2026-11-03 addition states in its own comment: run it over the
corpus and list every token it silenced.

THIS IS A LIVE GATE CHANGE and is therefore NOT LANDED by this script. It
measures the proposal so a free panel can judge it. The project's standing goal
requires anything that changes WHEN A LIVE GATE REFUSES to go to the panel
regardless of size.
"""
from __future__ import annotations
import collections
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

CANDIDATE = re.compile(
    r"\bone(?=\s*(?:[,.;:)\]”\"']|$)"
    r"|\s+(?:which|that|both|does|do|did|is|was|were|are|has|have|had|will|"
    r"would|can|could|should|may|might|must|and|or|but|so|because|rather|"
    r"from|than|though|while|after|before|if|unless|when|where|yet)\b)",
    re.I)


def _iv(k: int, n: int):
    if n == 0:
        return (0.0, 1.0), (0.0, 1.0), 0.0
    lo, hi = proportion_confint(k, n, alpha=0.05, method="wilson")
    z = mp.mpf("1.959963984540054235524594430520551527955")
    ph = mp.mpf(k) / n
    den = 1 + z**2 / n
    cen = (ph + z**2 / (2 * n)) / den
    half = (z / den) * mp.sqrt(ph * (1 - ph) / n + z**2 / (4 * n * n))
    wl2, wh2 = float(cen - half), float(cen + half)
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
    dis = max(abs(lo - wl2), abs(hi - wh2), abs(cl - cl2), abs(ch - ch2))
    return (max(0.0, lo), hi), (cl, ch), dis


def measure() -> None:
    import note_vagueness_lint as lint

    notes = sorted(set(pathlib.Path(REPO / "experimental_notes").rglob("*.md")))
    notes = [p for p in notes
             if "/logs/" not in str(p) and "sandbox_harvest" not in str(p)]
    print(f"note files scanned: {len(notes)}")

    total = silenced = 0
    sil_tok, kept_tok = collections.Counter(), collections.Counter()
    cleared = []
    for p in notes:
        try:
            hits = [t for _, k, t, *_ in lint.blocking(p) if "SPELLED NUMBER" in k]
        except Exception:
            continue
        if not hits:
            continue
        after = 0
        for t in hits:
            if CANDIDATE.match(t) and t.lower() == "one":
                sil_tok[t] += 1
            else:
                kept_tok[t] += 1
                after += 1
        total += len(hits)
        silenced += len(hits) - after
        if after == 0:
            cleared.append(p.name)

    print(f"spelled-number BLOCKING findings: {total}")
    print(f"  the candidate silences: {silenced}")
    print(f"  it leaves standing:     {total - silenced}")

    print("\n★ TOKENS SILENCED -- must be `one` and nothing else")
    for t, c in sil_tok.most_common():
        print(f"   {c:4d}x  {t!r}")
    offenders = sorted({t for t in sil_tok if t.lower() != "one"})
    print(f"  non-`one` tokens silenced: {len(offenders)} "
          f"{offenders if offenders else '-- NONE, as required'}")
    assert not offenders, f"the pattern silenced a real number word: {offenders}"

    print("\n★ A SAMPLE OF WHAT IS STILL REPORTED, so the gate is not gutted")
    for t, c in kept_tok.most_common(12):
        print(f"   {c:4d}x  {t!r}")

    #: DISTINCT files, not occurrences. `rglob` can yield the same note twice
    #: when a path is reachable by 2 routes, and `len(cleared)` then reports 12
    #: where 11 files exist -- an instrument whose count disagrees with its own
    #: list. Counted after the de-duplication that the listing already does.
    uniq = sorted(set(cleared))
    print(f"\n★ DISTINCT files that would go fully clean: {len(uniq)}")
    for f in uniq:
        print(f"   {f}")

    (wl, wh), (cl, ch), dis = _iv(silenced, total)
    print(f"\nshare of spelled-number findings silenced: "
          f"{silenced} of {total} = {silenced / total:.6f}")
    print(f"    Wilson 95% [{wl:.6f}, {wh:.6f}]  "
          f"Clopper-Pearson 95% [{cl:.6f}, {ch:.6f}]")
    print(f"    2-route disagreement {dis:.3e}")
    print("\nDONE")


if __name__ == "__main__":
    answer_help(__doc__, __file__, takes_no_arguments=True)
    measure()
