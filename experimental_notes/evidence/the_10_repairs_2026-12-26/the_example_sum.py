"""The worked example of the remaining risk in every reviewer's question, and what it did.

From 14 April to 26 December 2026 the question showed how to state the remaining risk R_k:

    R_old=0.50, eta=0.80, d=0.70, p=0.60, S_k=0.75, nu_eff=0.15
    R_k = 0.50 x (1 - 0.80x0.70x0.60) x 0.75 + 0.15 = 0.32

1. The sum itself, by SymPy and by mpmath: by the example's own line, and by the model (section 1.1 of docs/MATHEMATICAL_APPENDIX.md, which the system
   prompt gives as well and by which the harness checks each reviewer).
2. Every stored answer: the statements of R_k that the harness calls wrong, and how many of them are right by the example's line (within 0.01, the
   harness's own tolerance for a pass).
Run from the project folder; about 10 seconds. Nothing is written into the project."""
import collections
import json
import os
import pathlib
import re
import sys
import tempfile

import mpmath as mp
import sympy as sp
from scipy.stats import binomtest

if not os.environ.get("CDSFL_SHADOW_LOG_DIR"):
    os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.mkdtemp(prefix="cdsfl_example_")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, answers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
import reference_runner_v3 as R  # noqa: E402

o, e, d, p, s, n = sp.symbols("o e d p s n")
by_the_line = o * (1 - e * d * p) * s + n
found = o * (1 - e * d * p) / (1 - e * d * p * o)
by_the_model = (s * found + (1 - s) * o) * (1 - n) + n
given = dict(zip((o, e, d, p, s, n), map(sp.Rational, ("0.50", "0.80", "0.70", "0.60", "0.75", "0.15"))))
q = mp.mpf("0.80") * mp.mpf("0.70") * mp.mpf("0.60")
print("the example says 0.32; its own line gives", sp.N(by_the_line.subs(given), 4), "=", mp.nstr(mp.mpf("0.5") * (1 - q) * mp.mpf("0.75") + mp.mpf("0.15"), 4))
rest = mp.mpf("0.75") * mp.mpf("0.5") * (1 - q) / (1 - q / 2) + mp.mpf("0.25") * mp.mpf("0.5")
print("the model gives", sp.N(by_the_model.subs(given), 4), "=", mp.nstr(rest * mp.mpf("0.85") + mp.mpf("0.15"), 4))


# The line of q and the value that ends it. The harness read q so until 2026-12-29.
Q_LINE = re.compile(r"^\s*q\s*[=:].*$", re.MULTILINE)
TRAILING_FLOAT = re.compile(r"[=\u2248\u2243]\s*\**\s*`?\s*([0-9]*\.?[0-9]+)(?![0-9])(?!\.[0-9])(?!\s*[*\u00d7x+\-/]\s*[0-9])"
                            r"(?!.*[=\u2248\u2243]\s*\**\s*`?\s*[0-9])")


def number(pattern, text):
    m = pattern.search(text)
    return float(m.group(1)) if m else None


called, right_by_the_line, months, runs = collections.Counter(), 0, collections.Counter(), collections.Counter()
for path in answers():
    f = pathlib.Path(path)
    text = json.loads(f.read_text(errors="replace"))["response"] or ""
    for section, _ in R._corroboration_sections_by_owner(text).values():
        verdict, stated, _ = R._validate_rk_computation(section)
        called[verdict] += 1
        if verdict != "FAIL":
            continue
        try:
            old, sk, nu = (number(r, section) for r in (R._RK_RE_R_OLD, R._RK_RE_SK, R._RK_RE_NU_EFF))
            line = Q_LINE.search(section)
            trail = TRAILING_FLOAT.search(line.group()) if line else None
            product = float(trail.group(1)) if trail else None
            if product is None:
                product = number(R._RK_RE_ETA, section) * number(R._RK_RE_D, section) * number(R._RK_RE_P, section)
            same = abs(old * (1 - product) * sk + nu - stated) <= 0.0101
        except (TypeError, ValueError):
            continue
        if same:
            right_by_the_line += 1
            runs[f.parent.name] += 1
            months[f.name.rsplit("_", 1)[-1][:6]] += 1
wrong = called["FAIL"]
w = binomtest(right_by_the_line, wrong).proportion_ci(method="wilson")
print("statements of R_k with an owner:", dict(called))
print(f"called wrong: {wrong}; right by the example's line: {right_by_the_line} = {right_by_the_line / wrong:.3f}, Wilson [{w.low:.3f}, {w.high:.3f}],",
      f"in {len(runs)} runs; by month: {dict(sorted(months.items()))}")
print("the orchestrator run:", runs.get("orchestrator_sim_20261225T234012Z", 0))
