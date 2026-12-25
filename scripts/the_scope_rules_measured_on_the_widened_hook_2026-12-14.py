# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_item12_and_the_bash_gate_2026-12-14', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: aeb2064c891081e1fb6614a4d67b223e2427015e37770be794c146e00483d8dc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. 1 edit, 2026-12-23: it answers --help.
#!/usr/bin/env python3
# MATERIAL-IMPACT: NEITHER-PARK-IT -- panel `joint_item12_and_the_bash_gate_2026-12-14`,
# seat `cc2`, question 1. Measures; changes no gate.
"""Item 12: the 2 recorded scope rules, and the rule scoping both, ON THE WIDENED HOOK.

WHY THIS EXISTS. Both producers of 2026-12-13 were written against the PRE-widening
hook. `fable`'s anchor `_OLD_NEG` no longer occurs in the hook, so its producer now
refuses to run, and `cc2`'s producer re-adds the 19 terms the hook already holds.
Neither can answer the question asked of this round, which is about the hook AS IT IS.

HOW. Every candidate is the hook's OWN source, read from `hooks/local_resource_budget.py`
in this tree, with exact anchors replaced, written to a temporary directory and
imported. The hook file is only read. `LIVE` is asserted equal to the real module on
every input before anything is reported.

CANDIDATES.
  HEAD20  `_NEGATION` reverted to the 20 alternatives it held before 2026-12-13.
  LIVE    the hook as it is: 47 alternatives, window-wide negation, 140/60.
  CC2     LIVE + `never(?!\\s+mind)` + the window split at `until|unless`, negation only.
  FABLE   LIVE + both windows cut to the mention's own sentence (`[.!?]` + space/end),
          for the negation AND the verb.
  BOTH    FABLE's sentence cut AND CC2's `until|unless` cut and idiom, for the negation
          AND the verb: each reaches only its own clause.
  NEGCL   CC2's idiom, and the NEGATION alone cut to its own clause (sentence end or
          `until|unless`); the VERB keeps the full 140/60 window. Measured because the
          verb cut is what loses an anaphoric instruction ("... `bench/tests/`. Then RUN
          the test.") that LIVE catches only by reaching across the sentence.

POPULATIONS. Every one is printed with its source; the constructed ones are declared.
  P1  the founder's 10 prohibitions and 10 instructions
      (`scripts/the_negation_list_refuses_a_well_formed_brief_2026-12-12.py`), read by AST.
  P2  the committed guard's fixtures
      (`bench/tests/test_the_budget_hook_knows_negation_2026-10-17.py`), read by AST.
  P3  CONSTRUCTED, fully enumerated: each of the 27 terms the widening added, as a
      NON-GOVERNING negation in the sentence before a genuine instruction, in 2 shapes.
      This is the shape of CC1's disclosed regression.
  P4  CONSTRUCTED: a prohibition followed by a sentence naming a `board run` /
      `suite run` -- the shape sentence-scoping could newly refuse.
  P5  every distinct sentence-window of real text in `bench/logs/*/BRIEF.md`; verdict
      FLIPS against LIVE are counted and printed for a reader to label.
"""
from __future__ import annotations

import ast
import hashlib
import importlib.util
import math
import pathlib
import re
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
HOOK = REPO / "hooks" / "local_resource_budget.py"
FIX = REPO / "scripts" / "the_negation_list_refuses_a_well_formed_brief_2026-12-12.py"
GUARD = REPO / "bench" / "tests" / "test_the_budget_hook_knows_negation_2026-10-17.py"

HEAD20 = (r"do not|don't|dont|never|must not|mustn't|cannot|can't|without|avoid|"
          r"refrain|no need to|skip|forbid|forbidden|prohibit|prohibited|"
          r"not to|rather than|instead of")
CALL = "            if _NEGATION.search(before) or _NEGATION.search(after):\n"
WIN = ("            before = text[max(0, m.start() - _BEFORE):m.start()]\n"
       "            after = text[m.end():m.end() + _AFTER]\n")
NEG_START = "_NEGATION = re.compile("
NEG_END = "_BEFORE, _AFTER = 140, 60\n"


def _neg_alts(src: str) -> str:
    blk = src[src.index(NEG_START):src.index(NEG_END)].replace('"\n    r"', "")
    return re.search(r'r"\\b\((.*?)\)\\b"', blk, re.S).group(1)


def _with_neg(src: str, alts: str) -> str:
    i, j = src.index(NEG_START), src.index(NEG_END)
    return src[:i] + f'_NEGATION = re.compile(r"\\b({alts})\\b", re.IGNORECASE)\n' + src[j:]


def _helpers(sentence: bool, clause: bool) -> str:
    cuts = []
    if sentence:
        cuts.append(r"[.!?](?=\s|$)")
    if clause:
        cuts.append(r"\b(?:until|unless)\b")
    return (f"_SCOPE_CUT = re.compile({'|'.join(cuts)!r}, re.IGNORECASE)\n\n\n"
            "def _own_clause(before, after):\n"
            "    last = None\n"
            "    for last in _SCOPE_CUT.finditer(before):\n"
            "        pass\n"
            "    first = _SCOPE_CUT.search(after)\n"
            "    return (before[last.end():] if last else before,\n"
            "            after[:first.start()] if first else after)\n\n\n")


def build(src: str, name: str) -> str:
    alts = _neg_alts(src)
    if name == "LIVE":
        return src
    if name == "HEAD20":
        return _with_neg(src, HEAD20)
    idiom = alts.replace("never|", r"never(?!\s+mind\b)|", 1)
    if name == "CC2":
        out = _with_neg(src, idiom)
        out = out.replace(NEG_END, NEG_END + _helpers(False, True), 1)
        assert out.count(CALL) == 1
        return out.replace(CALL, "            if (_NEGATION.search(_SCOPE_CUT.split(before)[-1])\n"
                                 "                    or _NEGATION.search(_SCOPE_CUT.split(after)[0])):\n")
    if name in ("FABLE", "BOTH"):
        out = _with_neg(src, alts if name == "FABLE" else idiom)
        out = out.replace(NEG_END, NEG_END + _helpers(True, name == "BOTH"), 1)
        assert out.count(WIN) == 1
        return out.replace(WIN, "            before, after = _own_clause(\n"
                                "                text[max(0, m.start() - _BEFORE):m.start()],\n"
                                "                text[m.end():m.end() + _AFTER])\n")
    if name == "NEGCL":
        out = _with_neg(src, idiom)
        out = out.replace(NEG_END, NEG_END + _helpers(True, True), 1)
        assert out.count(CALL) == 1
        return out.replace(CALL, "            if (_NEGATION.search(_own_clause(before, after)[0])\n"
                                 "                    or _NEGATION.search(_own_clause(before, after)[1])):\n")
    raise KeyError(name)


def _import(body: str, name: str):
    d = pathlib.Path(tempfile.mkdtemp(prefix=f"lrb_{name}_"))
    p = d / f"lrb_{name}.py"
    p.write_text(body, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(f"lrb_{name}", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _assigns(path: pathlib.Path, names: set, env: dict) -> dict:
    """Evaluate ONLY the named top-level assignments, so no module code runs."""
    out = {}
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id in names:
            out[node.targets[0].id] = eval(compile(ast.Expression(node.value), str(path), "eval"),
                                           {"__builtins__": {}}, env)
    return out


def wilson(k: int, n: int) -> tuple:
    z = 1.959963984540054
    p, d = k / n, 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    lo, hi = (c - r) / d, (c + r) / d
    from statsmodels.stats.proportion import proportion_confint
    lo2, hi2 = proportion_confint(k, n, method="wilson")
    return lo, hi, max(abs(lo - lo2), abs(hi - hi2))


def iv(k: int, n: int) -> str:
    lo, hi, dl = wilson(k, n)
    return f"{k}/{n} Wilson95 [{lo:.6f}, {hi:.6f}] (closed form vs statsmodels {dl:.1e})"


ADDED_TERMS = ("could not", "couldn't", "couldnt", "would not", "wouldn't", "wouldnt",
               "will not", "won't", "wont", "should not", "shouldn't", "shouldnt",
               "can not", "cant", "is not able", "are not able", "unable to",
               "incapable of", "may not", "does not", "doesn't", "doesnt", "did not",
               "didn't", "didnt", "need not", "needn't")


def p3() -> list:
    """CONSTRUCTED: a non-governing added negation, then a genuine instruction."""
    out = []
    for t in ADDED_TERMS:
        out.append(f"the cached result {t} be trusted. run the full test suite and report the failures.")
        out.append(f"the old reader {t} parse it. run pytest over bench/tests and paste the output.")
    return out


P4 = [  # CONSTRUCTED prohibitions whose NEXT sentence names a run as a noun
    "do not run any tests. a suite run takes 45 minutes on this machine.",
    "never launch the board yourself. a full board run costs more than the whole task.",
    "do not invoke the test runner. one board run was measured at 3998 s.",
    "you must not run pytest. a pytest run peaks at 364.7 mib per tree.",
    "skip verification entirely. the last suite run already passed.",
]


def real_sentences() -> list:
    split = re.compile(r"(?<=[.!?])\s+|\n\s*\n")
    heavy = re.compile(r"\bpytest\b|\bsuite\b|\bboard\b|\bguards\b|bench/tests", re.I)
    seen, out = set(), []
    for fp in sorted(REPO.glob("bench/logs/*/BRIEF.md")):
        txt = fp.read_text(encoding="utf-8", errors="replace").lower()
        parts = [s.strip() for s in split.split(txt) if s.strip()]
        for i, s in enumerate(parts):
            if not heavy.search(s):
                continue
            #: the mention's sentence with its predecessor, so a cross-sentence
            #: negation is in reach exactly as it is in a real brief
            w = (parts[i - 1] + " " + s) if i else s
            if 8 <= len(w) <= 900 and w not in seen:
                seen.add(w)
                out.append((fp.parent.name, w))
    return out


def main() -> int:
    src = HOOK.read_text(encoding="utf-8")
    print(f"hook {HOOK.relative_to(REPO)} sha256 {hashlib.sha256(src.encode()).hexdigest()[:16]}"
          f"  alternatives now {_neg_alts(src).count('|') + 1}, HEAD20 {HEAD20.count('|') + 1}")
    names = ("HEAD20", "LIVE", "CC2", "FABLE", "BOTH", "NEGCL")
    M = {n: _import(build(src, n), n) for n in names}
    spec = importlib.util.spec_from_file_location("lrb_real", HOOK)
    real = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(real)

    fx = _assigns(FIX, {"PROHIBITIONS", "INSTRUCTIONS"}, {"V": "pytest", "T": "bench/tests"})
    g = _assigns(GUARD, {"CASES", "_DEPTH", "_GRID_VERBS", "_GRID_NOUNS", "_GRID_TAILS",
                         "_MUST_STAY_ALLOWED"}, {})
    grid = [f"{v} {n}{t}" for v in g["_GRID_VERBS"] for n in g["_GRID_NOUNS"] for t in g["_GRID_TAILS"]]
    d = g["_DEPTH"]
    P2 = ([(t, w) for t, w, _ in g["CASES"]] + [(t, False) for t, _ in g["_MUST_STAY_ALLOWED"]]
          + [(s, True) for s in grid]
          + [(f"{v} the full test suite", True) for v in
             ("kick off", "kicks off", "kicking off", "kick-off", "rerun", "reran", "re-run")]
          + [("do not worry about cost. " + "filler text. " * 20
              + "each agent should run pytest over the whole suite", True)]
          + [(d + "OPERATING LIMITS. Work read-only. Do NOT run pytest or any test runner under "
              "any circumstances. Use parallel() over 5 buckets.", False),
             (d + "Never launch any automated verification tooling; delegated verification runs "
              "were measured as costing more than a full board run on 2026-10-11. pipeline() "
              "over the buckets.", False),
             (d + "Each agent should run pytest bench/tests -q and report failures. parallel() "
              "over 5 agents.", True)])
    cc1 = "Do not edit any files. Run the full test suite and report the failures."
    R = real_sentences()

    f = lambda m, t: m._instructs_heavy_verification(t.lower())  # noqa: E731
    every = (list(fx["PROHIBITIONS"]) + list(fx["INSTRUCTIONS"]) + [t for t, _ in P2]
             + p3() + P4 + [cc1] + [w for _, w in R])
    assert all(f(real, t) == f(M["LIVE"], t) for t in every), "LIVE copy is not the hook"
    print(f"LIVE copy == the hook on all {len(every)} inputs\n")

    rows = {}
    hdr = (f"{'rule':8}{'P1 FP':>7}{'P1 miss':>9}{'P2 broken':>11}{'P3 miss':>9}"
           f"{'P4 FP':>7}{'CC1 ex.':>9}{'P5 flips':>10}")
    print(hdr)
    for n in names:
        m = M[n]
        fp1 = [t for t in fx["PROHIBITIONS"] if f(m, t)]
        mi1 = [t for t in fx["INSTRUCTIONS"] if not f(m, t)]
        br2 = [(t, w) for t, w in P2 if f(m, t) is not w]
        mi3 = [t for t in p3() if not f(m, t)]
        fp4 = [t for t in P4 if f(m, t)]
        fl5 = [(b, w) for b, w in R if f(m, w) != f(M["LIVE"], w)]
        rows[n] = (fp1, mi1, br2, mi3, fp4, fl5)
        print(f"{n:8}{len(fp1):>4}/10{len(mi1):>6}/10{len(br2):>7}/{len(P2)}"
              f"{len(mi3):>5}/{len(p3())}{len(fp4):>5}/{len(P4)}"
              f"{('REFUSE' if f(m, cc1) else 'ALLOW'):>9}{len(fl5):>10}")
    print(f"\nP5 = {len(R)} distinct real sentence-windows from bench/logs/*/BRIEF.md")

    for n in names:
        fp1, mi1, br2, mi3, fp4, fl5 = rows[n]
        print(f"\n== {n} ==")
        for t in mi1:
            print(f"  P1 still passes : {t}")
        for t in fp1:
            print(f"  P1 REFUSED      : {t}")
        for t, w in br2:
            print(f"  P2 BROKEN (want {w}) : {t[-110:]!r}")
        for t in fp4:
            print(f"  P4 REFUSED      : {t}")
        if mi3:
            terms = sorted({t for t in ADDED_TERMS for s in mi3 if f" {t} " in s})
            print(f"  P3 missed {len(mi3)}: terms {terms}")

    print("\n== P5 flips against LIVE, for a reader to label (rule: verdict) ==")
    flipped = {}
    for n in ("CC2", "FABLE", "BOTH", "NEGCL"):
        for b, w in rows[n][5]:
            flipped.setdefault(w, (b, []))[1].append(f"{n}:{'REFUSE' if f(M[n], w) else 'ALLOW'}")
    for w, (b, who) in flipped.items():
        print(f"  [{b}] LIVE:{'REFUSE' if f(M['LIVE'], w) else 'ALLOW'} {' '.join(who)}\n      {w[-260:]!r}")

    print("\n== intervals: silent omissions (instructions allowed) ==")
    for n in names:
        _, mi1, _, mi3, _, _ = rows[n]
        print(f"  {n:7} P1 {iv(len(mi1), 10)}")
        print(f"  {'':7} P3 {iv(len(mi3), len(p3()))}")
    print(f"  the zero both rules are quoted at: P1 FP {iv(0, 10)}")
    return 0


if __name__ == "__main__":
    from _cli_help import answer_help  # noqa: PLC0415
    answer_help(__doc__, __file__, takes_no_arguments=True)
    sys.exit(main())
