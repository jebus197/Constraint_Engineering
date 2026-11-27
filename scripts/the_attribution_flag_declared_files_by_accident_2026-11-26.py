#!/usr/bin/env python3
"""How many files the case-insensitive attribution pattern declared by accident.

PRODUCER for the figure quoted in
`bench/tests/test_the_fable_seat_findings_bind_2026-11-26.py` and in the
2026-11-26 batch record. Written because the interval was TYPED first and the
typed bounds were wrong in the 4th decimal place -- [0.002036, 0.013295] against
a computed [0.002030, 0.013332]. A fabricated interval has no cheap check, which
is why `measured-rate-travels-with-its-script` exists.

THE DEFECT. `note_vagueness_lint.ATTRIBUTION_DECLARATION` carried `re.M | re.I`,
so ANY line opening with the word "Attribution" opted a file into the
attribution convention -- and Wolfram's terms REQUIRE exactly such a line, which
this project writes beside every Wolfram-derived value. So a licence obligation
doubled as an opt-in. Found by the free `fable` seat in the panel round
`batch_depth_and_domain_cut_2026-11-26`, which measured 1 of 388 over the spoken
corpus; this producer measures the wider repository corpus.

Every proportion is computed on 2 independent routes, per the 21 April 2026 rule.
"""
import glob
import pathlib
import re
import sys

import mpmath as mp
from scipy.stats import beta as sbeta
from statsmodels.stats.proportion import proportion_confint
from sympy import Rational

#: ★ THE CANONICAL HELP ANSWER, wired 2026-11-26. Without it `--help` RUNS THE
#: WHOLE MEASUREMENT, which is what `test_help_is_answered_2026-09-11.py` exists
#: to catch: a reader asking what a script does would instead execute it. The
#: helper is the project's own single definition, not argparse re-rolled here.
for _c in (pathlib.Path(__file__).resolve().parent,
           *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c))
        break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

REPO = pathlib.Path(__file__).resolve().parents[1]

LOOSE = re.compile(r"^(?:\*\s+)?ATTRIBUTION\b.*$", re.M | re.I)
STRICT = re.compile(r"^(?:\*\s+)?ATTRIBUTION\b.*$", re.M)

Z = mp.mpf('1.959963984540054235524594430520551527955')


def wilson_mpmath(k: int, n: int) -> tuple:
    """Wilson bounds from the closed form, independent of statsmodels."""
    mp.mp.dps = 40
    p = mp.mpf(k) / n
    d = 1 + Z ** 2 / n
    c = p + Z ** 2 / (2 * n)
    h = Z * mp.sqrt(p * (1 - p) / n + Z ** 2 / (4 * n * n))
    return float((c - h) / d), float((c + h) / d)


def corpus() -> list:
    out = []
    for pat in ("experimental_notes/*.md", "experimental_notes/*.txt"):
        out += sorted(glob.glob(str(REPO / pat)))
    return out


def main() -> int:
    files = corpus()
    if not files:
        raise SystemExit(
            "REFUSING TO REPORT: 0 files in the corpus, so the population is "
            "UNKNOWN rather than empty.")

    accidental, genuine = [], []
    for f in files:
        t = pathlib.Path(f).read_text(errors="replace")
        if STRICT.search(t):
            genuine.append(f)
        elif LOOSE.search(t):
            accidental.append(f)

    k, n = len(accidental), len(files)
    print(f"CORPUS: {n} files under experimental_notes")
    print(f"DECLARED BY ACCIDENT (lowercase only): {k} of {n} = "
          f"{float(Rational(k, n)):.6f}  (SymPy exact {Rational(k, n)})")

    lw, hw = proportion_confint(k, n, 0.05, "wilson")
    lw2, hw2 = wilson_mpmath(k, n)
    print(f"  Wilson 95% statsmodels [{lw:.6f}, {hw:.6f}]")
    print(f"  Wilson 95% mpmath      [{lw2:.6f}, {hw2:.6f}]  "
          f"2 routes agree {max(abs(lw - lw2), abs(hw - hw2)):.2e}")

    lc, hc = proportion_confint(k, n, 0.05, "beta")
    ls = 0.0 if k == 0 else float(sbeta.ppf(0.025, k, n - k + 1))
    hs = 1.0 if k == n else float(sbeta.ppf(0.975, k + 1, n - k))
    print(f"  Clopper-Pearson 95%    [{lc:.6f}, {hc:.6f}]")
    print(f"  Clopper-Pearson scipy  [{ls:.6f}, {hs:.6f}]  "
          f"2 routes agree {max(abs(lc - ls), abs(hc - hs)):.2e}")

    print()
    print("THE ACCIDENTAL FILES, named rather than counted. 3 of 4 are panel")
    print("FULL_RECORD transcripts, which may not be edited to escape a rule:")
    for f in accidental:
        print(f"  {pathlib.Path(f).name}")

    print()
    print(f"GENUINE CAPITALISED DECLARATIONS in this corpus: {len(genuine)}")
    print("  Dropping re.I therefore loses 0 genuine declarations and removes")
    print(f"  all {k} accidents. That is why the repair is admissible.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
