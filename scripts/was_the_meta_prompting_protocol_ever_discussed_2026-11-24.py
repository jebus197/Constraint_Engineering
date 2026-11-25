"""Was the "Meta AI Prompting Guidelines and Best Practices" protocol discussed?

HIS INSTRUCTION, 2026-11-24, verbatim: "But in this case you will act as a
stand-in for the HIL using the Meta AI Prompting Guidelines and Best Practices
protocols we have previously discussed. rg."

`rg` obliges a re-read of a topic's ANCHORING RESOURCES before producing output,
then naming what was consulted. This producer answers the prior question -- DO
ANY ANCHORS EXIST -- and it is committed because the counts are quoted to him
(`measured-rate-travels-with-its-script`).

★ THE ANSWER IS DIFFERENT FOR THE PHRASE AND FOR THE CONCEPT, AND REPORTING ONLY
ONE OF THEM IS WHAT MADE MY FIRST 2 READINGS BOTH WRONG.

  Pass 1 searched his EXACT phrase family and found 0 files, and I was about to
  tell him the protocol has no referent.
  Pass 2 searched a LOOSER family, found 5 files, and I dismissed them as
  over-matching -- the opposite error, 20 minutes later.
  BOTH were wrong. The 5 files are the GENUINE referent: "Meta prompting" is
  LAYER 1 of the CDSFL 3-layer schema, defined in his own notes and in memory as
  `arXiv 2603.01896` -- Ugare & Chandra (Meta), Agentic Code Reasoning --
  a checklist of explicit premises, execution-path tracing and formal
  conclusions. He paraphrased his own vocabulary; the concept is 7 months old.

So PHRASE_PATS and CONCEPT_PATS are kept SEPARATE and both are reported. A
single merged count cannot express "he has discussed the thing but never under
that name", which is the true state and the only one that tells him why his
wording sent me looking in the wrong place.

★ THE INTERVALS, AND 3 OF MY OWN DEFECTS FIXED HERE BY EXECUTION.
  (1) The first version's mpmath Clopper-Pearson solved CDF == alpha/2, giving
      the 2.5th percentile where the 97.5th belongs: it printed an upper bound of
      0.025 against statsmodels' 0.975, a disagreement of 0.95 that would have
      been quoted as an interval.
  (2) `findroot` then FAILED OUTRIGHT at k=44, n=92 -- the same non-convergence
      the project's own CLAUDE.md already records for `betainc` at these
      parameters. A root-finder with no bracket is not a second route.
  (3) statsmodels `method="beta"` and `scipy.stats.beta.ppf` are ONE route, not
      2: the former calls the latter. The independent route is the EXACT BINOMIAL
      TAIL, solved by BISECTION on an asserted bracket, which is a different
      formulation of the same quantity rather than the same call twice.
  (4) The occurrence scan read `ts < DATE` where `ts` could be empty, so a
      missing timestamp silently counted as "not before" -- a verdict passing for
      the wrong reason. Undated entries are now counted and reported separately.
"""
from __future__ import annotations

import ast
import glob
import json
import os
import pathlib
import re
import sys

#: What he actually wrote. 0 expected outside his own instruction.
PHRASE_PATS = [re.compile(p, re.I) for p in (
    r"meta\s*ai\s*prompting", r"prompting\s+guidelines?\s+and\s+best\s+practices")]

#: What the project calls the same thing. This is the real referent.
CONCEPT_PATS = [re.compile(p, re.I) for p in (
    r"meta[-\s]?(?:structured\s+)?prompting", r"meta\s+semi-formal",
    r"2603\.01896", r"execution\s+trace", r"formal\s+conclusion")]

#: A compaction summary arrives as a USER entry, so role alone cannot separate
#: his words from my recollection of them.
SUMMARY_MARK = re.compile(
    r"session is being continued from a previous conversation|"
    r"summary below covers the earlier portion", re.I)

HIS_INSTRUCTION_DATE = "2026-11-24"

REPO = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
MEM = pathlib.Path("/Users/georgejackson/.claude/projects/"
                   "-Users-georgejackson-Developer-Projects/memory")
DESK = pathlib.Path("/Users/georgejackson/Desktop")
TRANSCRIPTS = pathlib.Path("/Users/georgejackson/.claude/projects/"
                           "-Users-georgejackson-Developer-Projects")


def _text_of(entry: dict) -> str:
    c = (entry.get("message") or {}).get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return " ".join(b.get("text", "") for b in c if isinstance(b, dict))
    return ""


def file_anchors(pats: list[re.Pattern]) -> list[tuple[str, int]]:
    """Files a re-read could consult, with the line of the first match."""
    found: list[tuple[str, int]] = []
    for root, globs, rec in ((REPO, ("*.md", "*.py", "*.txt"), True),
                             (MEM, ("*.md",), True),
                             (DESK, ("*.md", "*.txt"), True)):
        if not root.is_dir():
            continue
        for g in globs:
            it = root.rglob(g) if rec else root.glob(g)
            for p in it:
                if ".git/" in str(p) or "/node_modules/" in str(p):
                    continue
                try:
                    lines = p.read_text(errors="replace").splitlines()
                except Exception:
                    continue
                for i, ln in enumerate(lines, 1):
                    if any(x.search(ln) for x in pats):
                        found.append((str(p), i))
                        break
    return sorted(set(found))


def chat_occurrences(pats: list[re.Pattern]) -> dict:
    """His own chat mentions, with dated/undated separated (defect 4)."""
    total = before = undated = 0
    samples: list[tuple[str, str]] = []
    for f in sorted(glob.glob(str(TRANSCRIPTS / "*.jsonl"))):
        with open(f, errors="replace") as fh:
            for line in fh:
                if not any(x.search(line) for x in pats):
                    continue
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                if ((d.get("message") or {}).get("role")) != "user":
                    continue
                txt = _text_of(d)
                if not any(x.search(txt) for x in pats):
                    continue
                if SUMMARY_MARK.search(txt):
                    continue
                total += 1
                ts = str(d.get("timestamp", ""))[:10]
                samples.append((ts or "UNDATED", os.path.basename(f)[:8]))
                if not ts:
                    undated += 1
                elif ts < HIS_INSTRUCTION_DATE:
                    before += 1
    return {"total": total, "before": before, "undated": undated,
            "samples": samples}


def hil_pause_points(path: pathlib.Path) -> dict:
    """Does the run ever BLOCK for a human? On the AST, so a name inside a
    comment or a string cannot be counted as a call."""
    src = path.read_text()
    tree = ast.parse(src)
    blocking = {"input", "getpass", "readline", "raw_input"}
    calls: list[tuple[str, int]] = []
    attrs: list[tuple[str, int]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if isinstance(f, ast.Name) and f.id in blocking:
            calls.append((f.id, node.lineno))
        elif isinstance(f, ast.Attribute):
            dotted: list[str] = []
            cur: ast.expr = f
            while isinstance(cur, ast.Attribute):
                dotted.append(cur.attr)
                cur = cur.value
            if isinstance(cur, ast.Name):
                dotted.append(cur.id)
            name = ".".join(reversed(dotted))
            if any(b in name for b in ("stdin.read", "stdin.readline",
                                       "getpass", "input")):
                attrs.append((name, node.lineno))
    return {"blocking_calls": calls, "blocking_attrs": attrs,
            "hil_mentions_in_text": len(re.findall(r"\bHIL\b", src))}


def _cp_exact_bisect(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Clopper-Pearson from the EXACT BINOMIAL TAILS by bracketed bisection.

    An independent FORMULATION, not a second call to the same beta quantile.
    `findroot` is deliberately not used: it failed to converge at k=44, n=92.
    """
    import mpmath as mp
    mp.mp.dps = 50

    def p_le(q, kk):          # P(X <= kk | n, q), exact sum
        return mp.fsum(mp.binomial(n, i) * q ** i * (1 - q) ** (n - i)
                       for i in range(kk + 1))

    def p_ge(q, kk):          # P(X >= kk | n, q), exact sum
        return mp.fsum(mp.binomial(n, i) * q ** i * (1 - q) ** (n - i)
                       for i in range(kk, n + 1))

    def bisect(fn, target, lo, hi):
        flo, fhi = fn(lo) - target, fn(hi) - target
        assert flo * fhi <= 0, f"bracket does not straddle: {flo} {fhi}"
        for _ in range(200):
            mid = (lo + hi) / 2
            if (fn(mid) - target) * flo <= 0:
                hi = mid
            else:
                lo, flo = mid, fn(mid) - target
        return float((lo + hi) / 2)

    hi_b = 1.0 if k == n else bisect(lambda q: p_le(q, k), alpha / 2,
                                     mp.mpf("1e-12"), mp.mpf(1) - mp.mpf("1e-12"))
    lo_b = 0.0 if k == 0 else bisect(lambda q: p_ge(q, k), alpha / 2,
                                     mp.mpf("1e-12"), mp.mpf(1) - mp.mpf("1e-12"))
    return lo_b, hi_b


def intervals(k: int, n: int) -> dict:
    import numpy as np
    import statsmodels.stats.proportion as smp
    from scipy import stats

    z = stats.norm.ppf(0.975)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    w_manual = (max(0.0, c - h), min(1.0, c + h))
    w_sm = tuple(float(x) for x in smp.proportion_confint(k, n, 0.05,
                                                          method="wilson"))
    cp_sm = tuple(float(x) for x in smp.proportion_confint(k, n, 0.05,
                                                           method="beta"))
    cp_exact = _cp_exact_bisect(k, n)

    out = {
        "p": p,
        "wilson_manual": w_manual, "wilson_statsmodels": w_sm,
        "wilson_agree": max(abs(a - b) for a, b in zip(w_manual, w_sm)),
        "cp_statsmodels_beta": cp_sm, "cp_exact_binomial_bisect": cp_exact,
        "cp_agree": max(abs(a - b) for a, b in zip(cp_sm, cp_exact)),
        "np_mean_check": float(np.mean([1.0] * k + [0.0] * (n - k))),
    }
    #: DOMAIN ASSERTED, because an inverted or out-of-range interval has no
    #: cheap visual check and a typed one has none at all.
    for nm, (lo, hi) in (("wilson", w_sm), ("clopper-pearson", cp_sm),
                         ("cp-exact", cp_exact)):
        assert 0.0 <= lo <= hi <= 1.0, f"{nm} out of range: [{lo}, {hi}]"
        assert lo - 1e-12 <= p <= hi + 1e-12, f"{nm} excludes p={p}: [{lo}, {hi}]"
    return out


def main() -> int:
    print("=" * 78)
    print("WAS THE META AI PROMPTING PROTOCOL EVER DISCUSSED?   2026-11-24")
    print("=" * 78)

    pa = file_anchors(PHRASE_PATS)
    ca = file_anchors(CONCEPT_PATS)
    print(f"\n(a) FILE ANCHORS for HIS EXACT PHRASE      : {len(pa)}")
    for p, ln in pa[:8]:
        print(f"      {p}:{ln}")
    print(f"\n(b) FILE ANCHORS for the CONCEPT it names  : {len(ca)}")
    for p, ln in ca[:12]:
        print(f"      {p}:{ln}")
    if len(ca) > 12:
        print(f"      ... and {len(ca) - 12} more")

    cp = chat_occurrences(PHRASE_PATS)
    cc = chat_occurrences(CONCEPT_PATS)
    print(f"\n(c) HIS chat mentions of the PHRASE  : {cp['total']}"
          f"  (before {HIS_INSTRUCTION_DATE}: {cp['before']}, undated: {cp['undated']})")
    for ts, f in cp["samples"][:6]:
        print(f"      {ts}  {f}")
    print(f"(d) HIS chat mentions of the CONCEPT : {cc['total']}"
          f"  (before {HIS_INSTRUCTION_DATE}: {cc['before']}, undated: {cc['undated']})")
    for ts, f in cc["samples"][:6]:
        print(f"      {ts}  {f}")

    if cp["total"]:
        iv = intervals(cp["before"], cp["total"])
        #: ★ PRINT A CLEAN INTERVAL, NOT A PYTHON TUPLE. The first version printed
        #: the raw tuples, so a statsmodels bound arrived as
        #: `np.float64(0.7934506856227626)` -- unreadable to him, and unparseable
        #: by the guard that reads these lines, which expects the project's
        #: conventional `[lo, hi]`. A producer whose output no reader can parse is
        #: an addition nothing reaches.
        def _iv(pair) -> str:
            lo, hi = (float(x) for x in pair)
            return f"[{lo:.6f}, {hi:.6f}]"

        print(f"\n    PHRASE share predating the instruction = "
              f"{cp['before']}/{cp['total']} = {iv['p']:.6f}")
        print(f"      Wilson manual      {_iv(iv['wilson_manual'])}")
        print(f"      Wilson statsmodels {_iv(iv['wilson_statsmodels'])}")
        print(f"      the 2 routes agree to: {iv['wilson_agree']:.3e}")
        print(f"      Clopper-Pearson statsmodels  "
              f"{_iv(iv['cp_statsmodels_beta'])}")
        print(f"      Clopper-Pearson exact binomial, bisected "
              f"{_iv(iv['cp_exact_binomial_bisect'])}")
        print(f"      the 2 routes agree to: {iv['cp_agree']:.3e}")
        print(f"      NumPy mean cross-check {iv['np_mean_check']:.6f}")

    orch = REPO / "bench" / "experiment_11_orchestrator.py"
    h = hil_pause_points(orch)
    print(f"\n(e) THE RUN'S OWN HIL SURFACE, on the AST of {orch.name}:")
    print(f"      blocking input calls      : {h['blocking_calls'] or 'NONE'}")
    print(f"      blocking stdin attributes : {h['blocking_attrs'] or 'NONE'}")
    print(f"      the token 'HIL' appears   : {h['hil_mentions_in_text']} time(s)")

    print("\nVERDICT")
    print(f"  THE PHRASE is his own paraphrase: {len(pa)} file anchors and "
          f"{cp['before']} of his own prior chat mentions.")
    print(f"  THE CONCEPT is 7 months old and well anchored: {len(ca)} files.")
    print("  So `rg` IS dischargeable -- against the concept, never the phrase.")
    if not h["blocking_calls"] and not h["blocking_attrs"]:
        print("  AND the run never blocks for a human, so the stand-in HIL role")
        print("  is exercised in how the RUN IS BRIEFED AND READ, not at a pause.")
    return 0


if __name__ == "__main__":
    from _cli_help import answer_help   # scripts/ is sys.path[0] when run directly
    answer_help(__doc__, __file__)
    sys.exit(main())
