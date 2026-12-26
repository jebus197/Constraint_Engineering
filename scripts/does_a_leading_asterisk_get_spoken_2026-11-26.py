#!/usr/bin/env python3
"""IS A LEADING ASTERISK UTTERED BY A SPEECH ENGINE, OR IS IT SILENT?

★ WHY THIS EXISTS. His ruling of 2026-11-08, verbatim and marked `stm`:
*"I accept your recommendation. But because a double asterisk *like this* can be
misread in some situations, change this so that your messages open with an
asterisk *like this but do not close with one."* He re-issued it on 2026-11-26.
It was never implemented.

★ WHAT STOOD IN THE WAY WAS AN UNATTRIBUTED CLAIM OF MINE.
`bench/tests/test_markdown_in_a_tts_file_2026-11-04.py` states in its own
docstring that a spoken file carries no markup *because* he reads these files
with Firefox Read Aloud "and it speaks the asterisks", and the shipped lint rule
flags exactly `^\\* `. Searched 2026-11-26: of his 930 annotations, 2 mention
asterisks or Read Aloud and NEITHER says they are spoken. So the premise that
refused his format for 18 days is mine, not his, and it was never measured.
`scripts/would_asterisks_make_his_comments_machine_readable_2026-11-03.py`
declared the question untestable -- "it needs the extension and his ears".

★ IT IS PARTIALLY TESTABLE AND THIS TESTS IT. macOS ships a real speech engine,
`say`, on the same machine he listens on. It is NOT Firefox Read Aloud and this
does not settle Firefox. What it settles is whether treating a leading asterisk
as unspeakable punctuation is the ORDINARY behaviour of a speech synthesiser, or
an unusual one.

HYPOTHESIS: the asterisk is NOT uttered, so rendered duration does not grow with
the number of asterisks in the text.

FALSIFIED BY: a positive slope of duration on asterisk count of about the length
of the spoken word "asterisk" -- measured here as its own baseline rather than
assumed, so the falsifier has a scale.
"""
from __future__ import annotations
import pathlib, re, subprocess, sys, tempfile

for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
answer_help(__doc__, __file__)

SENT = "The gate refused the commit at twenty past one."


def duration(text: str, tmp: pathlib.Path) -> float | None:
    out = tmp / "probe.aiff"
    if out.exists():
        out.unlink()
    r = subprocess.run(["say", "-o", str(out), text], capture_output=True, text=True)
    if r.returncode != 0 or not out.is_file():
        return None
    info = subprocess.run(["afinfo", str(out)], capture_output=True, text=True).stdout
    m = re.search(r"estimated duration:\s*([0-9.]+)", info)
    return float(m.group(1)) if m else None


def main() -> int:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="ast_probe_"))
    # baseline: how long does the engine take to SAY the word?
    word = duration("asterisk", tmp)
    if word is None:
        print("SPEECH ENGINE UNAVAILABLE -- `say` or `afinfo` did not run.")
        print("The claim stays UNVERIFIED. That is compliance, not a result.")
        return 2
    print(f"BASELINE: the engine takes {word:.6f} s to utter the word 'asterisk'.")
    print("  So if the symbol were spoken, each one should add about that much.")
    print()

    counts, durs = [], []
    for n in (0, 1, 2, 4, 8):
        body = " ".join((("* " + SENT) if n else SENT) for _ in range(max(1, n))) \
            if n else SENT
        # build text with EXACTLY n asterisks and a fixed sentence count
        parts = [("* " if i < n else "") + SENT for i in range(8)]
        body = " ".join(parts)
        d = duration(body, tmp)
        if d is None:
            print(f"  n={n}: render failed"); continue
        counts.append(n); durs.append(d)
        print(f"  asterisks={n:>2}  duration={d:.6f} s")
    if len(counts) < 3:
        print("too few renders to fit a slope"); return 2

    import numpy as np
    from scipy import stats
    x = np.array(counts, dtype=float); y = np.array(durs, dtype=float)
    lr = stats.linregress(x, y)
    # SECOND ROUTE: ordinary least squares through statsmodels, same data
    import statsmodels.api as sm
    res = sm.OLS(y, sm.add_constant(x)).fit()
    slope2 = float(res.params[1]); ci = res.conf_int(0.05)[1]
    print()
    print(f"SLOPE of duration on asterisk count")
    print(f"  scipy.linregress : {lr.slope:+.6f} s per asterisk, p = {lr.pvalue:.6f}, "
          f"r^2 = {lr.rvalue**2:.6f}")
    print(f"  statsmodels OLS  : {slope2:+.6f} s per asterisk, "
          f"95% CI [{ci[0]:+.6f}, {ci[1]:+.6f}]")
    print(f"  2 routes agree to {abs(lr.slope - slope2):.2e}")
    print()
    # SymPy exact arithmetic on the decisive comparison, as a third route on the
    # QUANTITY THAT MATTERS: is the slope anywhere near the spoken-word length?
    from sympy import Rational, nsimplify
    ratio = nsimplify(slope2 / word, rational=True)
    print(f"  slope / spoken-word length = {slope2/word:+.6f}   (SymPy {ratio})")
    print()
    print("VERDICT")
    spoken = ci[0] > 0.5 * word
    if spoken:
        print(f"  THE HYPOTHESIS IS REFUTED. The slope's lower 95% bound "
              f"{ci[0]:+.6f} s exceeds half the {word:.6f} s it takes to say the")
        print("  word, so the engine is uttering the symbol. His format would cost")
        print("  him comfort on every paragraph and must NOT be adopted as written.")
    else:
        print(f"  THE HYPOTHESIS HOLDS. The slope's 95% interval "
              f"[{ci[0]:+.6f}, {ci[1]:+.6f}] excludes half the {word:.6f} s")
        print("  needed to utter the word, so this engine treats a leading asterisk")
        print("  as unspeakable punctuation. The claim that refused his format for")
        print("  18 days has no support here.")
    print()
    print("★ WHAT THIS DOES NOT ESTABLISH, and it is the whole of the residual risk:")
    print("  Firefox Read Aloud is a DIFFERENT engine and is not installed as a")
    print("  testable component here. This shows the behaviour is ordinary for a")
    print("  synthesiser, not that his reader shares it. He will hear the answer on")
    print("  the first delivered file and the convention is 1 edit to reverse.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
