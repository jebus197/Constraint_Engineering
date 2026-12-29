"""The sums of the remaining risk R_k that reviewers state: read by the reader before 29 December 2026 (commit 0798b448) and by the present one.

A reviewer states the inputs of R_k and its result with each finding, and the harness works the sum out again. A sum that it calls wrong (FAIL) or doubtful
(WARN) is held against its author in the next question ("it is your own arithmetic"); one called wrong or not judged (SKIP) is asked for again, and a
finding below critical whose test has settled nothing is not released by it.
Printed are:
  1. over every stored answer: each verdict of the old reader against that of the present one;
  2. the old reader's remarks: how many were false (the sum is right), had no ground (an input was never stated), or stand;
  3. both readers on the paid reviewers' answers of July 2026;
  4. what the present reader calls wrong: how many of the stated results a known wrong formula gives, first of all the line of the example that every
     question showed until 26 December;
  5. made-up sums, right and wrong ones, in 19 ways of writing that stand in the archive. The right result is worked out by mpmath and by exact fractions.
Run from the project folder; 4 processes, about half a minute. Nothing is written into the project."""
import collections
import json
import math
import multiprocessing
import os
import pathlib
import random
import re
import subprocess
import sys
import tempfile
import typing
from fractions import Fraction

import mpmath as mp
from scipy.stats import beta, binomtest

if not os.environ.get("CDSFL_SHADOW_LOG_DIR"):
    os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.mkdtemp(prefix="cdsfl_risks_")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "the_10_repairs_2026-12-26"))
from registers import ROOT, answers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
import reference_runner_v3 as NOW  # noqa: E402

_text = subprocess.run(["git", "-C", str(ROOT), "show", "0798b448:bench/reference_runner_v3.py"], capture_output=True, text=True, check=True).stdout
BEFORE = {"re": re, "math": math, **{n: getattr(typing, n) for n in ("Dict", "List", "Optional", "Tuple")}}
exec(_text[_text.index("_RK_RE_R_OLD = re.compile"):_text.index("def _extract_corroboration_sections(")], BEFORE)
before = BEFORE["_validate_rk_computation"]


def judged(path):
    """(reviewer, month, verdict before, verdict now, what is read now, the passage) of each passage of an answer."""
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    month = (re.search(r"_(\d{6})\d\dT\d{6}Z\.json$", path) or [0, "?"])[1]
    return [(d["model_label"], month, before(s), NOW._validate_rk_computation(s), NOW._rk_sum(s), s)
            for s in NOW._extract_corroboration_sections(d["response"] or "")]


def share(k, n):
    """k of n with the intervals of Wilson and of Clopper and Pearson, each from 2 tools."""
    w, z = binomtest(k, n).proportion_ci(method="wilson"), mp.sqrt(2) * mp.erfinv(mp.mpf("0.95"))
    middle, half = (mp.mpf(k) / n + z**2 / (2 * n)) / (1 + z**2 / n), z * mp.sqrt(mp.mpf(k) * (n - k) / n**3 + z**2 / (4 * mp.mpf(n)**2)) / (1 + z**2 / n)
    assert abs(middle - half - w.low) < 1e-9 and abs(middle + half - w.high) < 1e-9
    c = binomtest(k, n).proportion_ci(method="exact")
    assert abs((beta.ppf(0.025, k, n - k + 1) if k else 0) - c.low) < 1e-6 and abs((beta.ppf(0.975, k + 1, n - k) if k < n else 1) - c.high) < 1e-6
    return f"{k} of {n} = {k / n:.4f}, Wilson [{w.low:.4f}, {w.high:.4f}], Clopper-Pearson [{c.low:.4f}, {c.high:.4f}]"


def wrong_formulas(R, q, S, nu):
    """The results of the wrong formulas seen in the archive, the one of the example first."""
    det = R * (1 - q) / (1 - q * R)
    base = S * det + (1 - S) * R
    return {"R_old*(1-q)*S_k + nu, the line of the example": R * (1 - q) * S + nu, "R_old*(1-q*S_k) + nu": R * (1 - q * S) + nu, "R_det*S_k + nu": det * S + nu,
            "without the sum of S_k": det * (1 - nu) + nu, "without nu": base, "R_old*(1-q) + nu": R * (1 - q) + nu, "R_det + nu": det + nu,
            "R_old*(1-q*S_k)": R * (1 - q * S), "R_old*(1-q)*S_k": R * (1 - q) * S, "R_det alone": det, "R_old*(1-q)": R * (1 - q), "R_det*S_k": det * S,
            "R_base + nu": base + nu, "R_old*(1-q)*S_k*(1-nu) + nu": R * (1 - q) * S * (1 - nu) + nu, "R_old*(1-q*S_k)*(1-nu) + nu": R * (1 - q * S) * (1 - nu) + nu,
            "R_old*(1-q)*(1-nu) + nu": R * (1 - q) * (1 - nu) + nu, "R_det*S_k*(1-nu) + nu": det * S * (1 - nu) + nu, "R_det*(1-S_k) + nu": det * (1 - S) + nu,
            "R_old*(1-S_k) + nu": R * (1 - S) + nu, "R_old*(1-q)*(1-S_k) + nu": R * (1 - q) * (1 - S) + nu}


# ---- 5. made-up sums -------------------------------------------------------------------------------------------------------------------------------------
def drawn(rng):
    """The inputs, the steps between and the right result, as strings of 2 and 4 digits."""
    R, e, d, p, S = (Fraction(rng.randint(a, b), 100) for a, b in ((20, 60), (30, 100), (40, 97), (40, 97), (50, 99)))
    nb, nf = Fraction(rng.randint(1, 6), 100), Fraction(rng.randint(2, 20), 100)
    q = e * d * p
    det = R * (1 - q) / (1 - q * R)
    base, nu = S * det + (1 - S) * R, 1 - (1 - nb) * (1 - (1 - S) * nf)
    right = base * (1 - nu) + nu
    m = [mp.mpf(x.numerator) / x.denominator for x in (R, e, d, p, S, nb, nf)]
    mq = m[1] * m[2] * m[3]
    mdet = m[0] * (1 - mq) / (1 - mq * m[0])
    again = 1 - (1 - (m[4] * mdet + (1 - m[4]) * m[0])) * (1 - m[5]) * (1 - (1 - m[4]) * m[6])
    assert abs(again - mp.mpf(right.numerator) / right.denominator) < mp.mpf("1e-12")
    two = {k: f"{float(v):.2f}" for k, v in dict(R=R, e=e, d=d, p=p, S=S, nb=nb, nf=nf).items()}
    return {**two, **{k: f"{float(v):.4f}" for k, v in dict(q=q, det=det, base=base, nu=nu, one=1 - S, n1=1 - nu).items()}}, float(right)


WAYS = {
    "1 line of inputs, then 1 line a step": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}\nq = {e}×{d}×{p} = {q}\nR_det = {R}×(1 - {q}) / (1 - {q}×{R}) = {det}\n"
                                            "R_base = {S}×{det} + (1 - {S})×{R} = {base}\nR_k = {base}×(1 - {nu}) + {nu} = {rk}",
    "a remark in brackets": "R_old={R} (default prior), η={e} (nothing like it filed), d={d}, p={p}, S_k={S}, ν_eff={nu} (from ν_b={nb}, ν_f={nf})\nq = {q}\nR_k = {rk}",
    "over several lines, a plain hyphen": "R_old = {R}\nη = {e}\nd = {d}\np = {p}\nq = η · d · p\n  = {e} · {d} · {p}\n  = {q}\n\nS_k = {S}\nν_b = {nb}\nν_f = {nf}\n\n"
                                          "ν_eff = 1 - (1 - ν_b) · (1 - (1 - S_k) · ν_f)\n      = 1 - {n1}\n      = {nu}\n\nR_k = R_base · (1 - ν_eff) + ν_eff\n    = {base} · {n1} + {nu}\n    = {rk}",
    "over several lines, the minus sign": "R_old = {R}\nη     = {e}\nd     = {d}\np     = {p}\nS_k   = {S}\nν_b   = {nb}\nν_f   = {nf}\n\nν_eff = 1 − (1 − ν_b)·(1 − (1 − S_k)·ν_f)\n"
                                          "      = 1 − {n1}\n      = {nu}\n\nR_k = R_base·(1 − ν_eff) + ν_eff\n    = {base}·{n1} + {nu}\n    = {rk}",
    "all on 1 line": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_b={nb}, ν_f={nf}. q=η×d×p={e}×{d}×{p}={q}. R_base={S}×{det}+(1-{S})×{R}={base}. "
                     "ν_eff=1-(1-{nb})×(1-(1-{S})×{nf})={nu}. R_k={base}×(1-{nu})+{nu}={rk}. So S_k={S} is above break-even.",
    "a bullet each, names in backticks": "- `R_old` = {R}\n- `η` = {e}\n- `d` = {d}\n- `p` = {p}\n- `S_k` = {S}\n- `ν_eff` = {nu}\n- `R_k` = {rk}",
    "bold names": "**R_old** = {R}, **η** = {e}, **d** = {d}, **p** = {p}, **S_k** = {S}, **ν_eff** = {nu}\n**R_k** = **{rk}**",
    "dots between": "R_old={R} · η_int={e}, c_ext=0 → η_combined={e} · d={d} · p={p} · q={q} · S_k={S} · ν_eff={nu} · **R_k={rk}**",
    "arrows": "R_old={R}, η={e}, d={d}, p={p} → q = {e}×{d}×{p} = **{q}** → R_det = {det}. S_k={S} → R_base = {base}. ν_b={nb}, ν_f={nf} → ν_eff = {nu}. **R_k = {base}×{n1} + {nu} = {rk}.**",
    "nu_b and nu_f, and no nu_eff": "R_old={R}, eta={e}, d={d}, p={p}, S_k={S}, nu_b={nb}, nu_f={nf}\nR_k = {rk}",
    "S_k as a product": "R_old={R}, η={e}, d={d}, p={p}\nS_k = A·E = 1 × {S} = {S}\nν_eff = {nu}\nR_k = {rk}",
    "S_k as a mean": "R_old={R}, η={e}, d={d}, p={p}; S_k = A·E = 1 × mean(probe quiet = 1, no new errors = 1, rest = 0.5) = {S}; ν_eff = {nu}; R_k = {rk}",
    "the difference behind it": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}\nR_k = {base}·{n1} + {nu} = **{rk}**. ΔR = R_old − R_k = 0.1500",
    "what it replaces": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}\nR_k = {rk}\n(Supersedes the prior R_k=0.9100, which did not reproduce.)",
    "a forecast behind it": "R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}\nR_k = {rk}. If the fix lands next round, R_k = 0.9500.",
    "colons": "R_old: {R}\neta: {e}\nd: {d}\np: {p}\nS_k: {S}\nnu_eff: {nu}\nR_k: {rk}",
    "a table": "| Quantity | Value |\n|---|---|\n| R_old | {R} |\n| η | {e} |\n| d | {d} |\n| p | {p} |\n| q | {q} |\n| S_k | {S} |\n| ν_eff | {nu} |\n| **R_k** | **{rk}** |",
    "TeX": "$R_{{old}} = {R}$\n$\\eta = {e}$, $d = {d}$, $p = {p} \\rightarrow q={e}\\times{d}\\times{p}={q}$\n$S_k = {S}$\n$\\nu_b = {nb}, \\nu_f = {nf} \\rightarrow \\nu_{{eff}} = {nu}$\n"
           "$R_k = {base} \\times {n1} + {nu} = {rk}$",
    "JSON": "\": \"R_old={R}, η={e}, d={d}, p={p}, S_k={S}, ν_eff={nu}\\nq = {e} × {d} × {p} = {q}\\nR_det = {det}\\nR_k = {base} × (1 - {nu}) + {nu} = {rk}\",\n    \"ADMISSIBILITY\": \"",
}


def made_up(seed, each=300):
    """{(way, kind): the verdicts of both readers} over right sums, sums that are 0.03 off and sums that are 0.1 off."""
    rng, seen = random.Random(seed), collections.defaultdict(lambda: (collections.Counter(), collections.Counter()))
    for way, text in WAYS.items():
        for _ in range(each):
            values, right = drawn(rng)
            for kind, off in (("right", 0.0), ("0.03 off", 0.03), ("0.10 off", 0.10)):
                stated = right + off if right + off < 1 else right - off
                s = text.format(**values, rk=f"{stated:.4f}")
                seen[way, kind][0][before(s)[0]] += 1
                seen[way, kind][1][NOW._validate_rk_computation(s)[0]] += 1
    return dict(seen)


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        rows = [r for some in pool.imap_unordered(judged, answers(), 40) for r in some]
    print(f"passages with a sum of R_k: {len(rows)}")
    moved = collections.Counter((old[0], new[0]) for _, _, old, new, _, _ in rows)
    for (old, new), k in sorted(moved.items()):
        print(f"   {old:4} -> {new:4} {k}")

    remarks = [r for r in rows if r[2][0] in ("FAIL", "WARN")]
    now = collections.Counter(r[3][0] for r in remarks)
    print("the old reader's remarks: false", share(now["PASS"], len(remarks)))
    print("                          without a ground", share(now["SKIP"], len(remarks)))
    print("                          they stand", share(now["FAIL"] + now["WARN"], len(remarks)))
    print("new remarks on sums that had passed:", moved["PASS", "WARN"] + moved["PASS", "FAIL"])

    for reviewer in ("ChatGPT", "Codex", "DeepSeek", "Gemini", "CC2"):
        july = [r for r in rows if r[0] == reviewer and r[1] == "202607"]
        judged_sums = sum(r[3][0] != "SKIP" for r in july)
        false = sum(r[2][0] in ("FAIL", "WARN") and r[3][0] == "PASS" for r in july)
        print(f"July, {reviewer}: before {dict(sorted(collections.Counter(r[2][0] for r in july).items()))}, now {dict(sorted(collections.Counter(r[3][0] for r in july).items()))};"
              f" false remarks {share(false, judged_sums)}")

    left, by, nearest = [r for r in rows if r[3][0] in ("FAIL", "WARN")], collections.Counter(), 0
    for _, _, _, (_, stated, _), read, _ in left:
        hits = [n for n, v in wrong_formulas(*list(read.values())[:4]).items() if abs(v - stated) <= 0.006]
        by[hits[0] if hits else "no formula of the list"] += 1
    print("still called wrong:", len(left), "- by a formula of the list", share(len(left) - by["no formula of the list"], len(left)))
    for name, k in by.most_common():
        print(f"   {k:4} {name}")

    with multiprocessing.Pool(4) as pool:
        plays = pool.map(made_up, range(1, 5))
    total = collections.defaultdict(lambda: [collections.Counter(), collections.Counter()])
    for play in plays:
        for key, both in play.items():
            for i in (0, 1):
                total[key][i].update(both[i])
    wanted = {"right": "PASS", "0.03 off": "WARN", "0.10 off": "FAIL"}
    for i, reader in enumerate(("the old reader", "the present one")):
        good, n = sum(c[i][wanted[kind]] for (_, kind), c in total.items()), sum(sum(c[i].values()) for c in total.values())
        print(f"made-up sums judged rightly by {reader}: {good} of {n}")
    for way in WAYS:
        print(f"   {way}:", "; ".join(f"{kind} {dict(total[way, kind][0])} -> {dict(total[way, kind][1])}" for kind in wanted))
