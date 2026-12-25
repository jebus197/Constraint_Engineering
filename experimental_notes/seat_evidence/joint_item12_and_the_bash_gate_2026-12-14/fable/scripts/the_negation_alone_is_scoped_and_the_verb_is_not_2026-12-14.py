# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_item12_and_the_bash_gate_2026-12-14', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 494baf7f5bbb42ebe8fa323cd087ce60867684d3b92475eaa6b4887c1ad46f73
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: NEITHER-PARK-IT -- fix-list item 12, panel brief
# `joint_item12_and_the_bash_gate_2026-12-14`, question 1, seat `fable`.
# Measures and writes a patch FILE. It never writes to the hook.
"""Item 12's scope trade, measured on every population at once, with a 3rd rule.

WHAT IT DECIDES. 2 scope rules for `_instructs_heavy_verification` are on
record and each seat conceded to the other's:
  CC2    `until`/`unless` end the negation's reach, and `never mind` is an idiom.
  FABLE  the negation AND the verb reach only the mention's own sentence.
The brief asked whether a rule scoping BOTH to their own clause dominates. This
producer builds every candidate FROM THE HOOK'S OWN SOURCE by exact-anchor
replacement, imports each copy, and drives them over:
  1. the founder's 10 prohibitions and 10 instructions (2026-12-12);
  2. 5 two-sentence instructions and 8 non-instructions (seat fixtures, 2026-12-13);
  3. a GRID of 108 instructions: each of the 27 negators the 2026-12-13
     widening added, in 4 positions where it does NOT govern the verb;
  4. the committed guard's own 163 instructions and 18 non-instructions;
  5. every distinct archived `bench/logs/**/BRIEF*.md`, verdict per brief.

THE RULE IT RECOMMENDS, `NEG-ONLY`: narrow the NEGATION to the mention's own
clause (sentence end, `until`, `unless`; `never mind` is not a negation) and
leave the VERB's reach exactly as it is.

WHY THAT ONE, AND IT IS A DERIVATION BEFORE IT IS A MEASUREMENT. A mention is
an instruction iff NOT negated AND (it is a command name OR a verb is found).
Narrowing where the negation is looked for can only turn "negated" into "not
negated", so every text the live gate refuses is still refused: 0 new silent
omissions, for every text and not only for the fixtures. Narrowing where the
VERB is looked for does the opposite, and FABLE and BOTH do it. The run prints
the count of texts any other candidate refuses and NEG-ONLY allows; the
derivation says that count is 0 and FALSIFIED is printed if it is not.

Exit 1 if any FALSIFIED line is printed, else 0. `--write-patch` writes
`scripts/local_resource_budget_negation_own_clause_2026-12-14.patch`.
"""
from __future__ import annotations

import argparse
import ast
import difflib
import hashlib
import importlib.util
import math
import pathlib
import re
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
HOOK = REPO / "hooks" / "local_resource_budget.py"
PATCH = REPO / "scripts" / "local_resource_budget_negation_own_clause_2026-12-14.patch"
GUARD = REPO / "bench" / "tests" / "test_the_budget_hook_knows_negation_2026-10-17.py"
FOUNDER = REPO / "scripts" / "the_negation_list_refuses_a_well_formed_brief_2026-12-12.py"
SEAT = REPO / "scripts" / "the_negation_and_the_verb_reach_only_their_own_sentence_2026-12-13.py"

HEAD_NEG = '''_NEGATION = re.compile(
    r"\\b(do not|don't|dont|never|must not|mustn't|cannot|can't|without|avoid|"
    r"refrain|no need to|skip|forbid|forbidden|prohibit|prohibited|"
    r"not to|rather than|instead of)\\b", re.IGNORECASE)
'''
WINDOWS = '''            before = text[max(0, m.start() - _BEFORE):m.start()]
            after = text[m.end():m.end() + _AFTER]
'''
CALL = "            if _NEGATION.search(before) or _NEGATION.search(after):\n"
BOUNDS = "_BEFORE, _AFTER = 140, 60\n"
NEVER = 'r"\\b(do not|don\'t|dont|never|must not'
NEVER_MIND = 'r"\\b(do not|don\'t|dont|never(?!\\s+mind\\b)|must not'
SENTENCE = r"[.!?](?=\s|$)"
CLAUSE = r"[.!?](?=\s|$)|\b(?:until|unless)\b"
UNTIL = r"\b(?:until|unless)\b"


def once(s: str, old: str, new: str) -> str:
    if s.count(old) != 1:
        raise SystemExit(f"REFUSING: an anchor occurs {s.count(old)} time(s) in {HOOK}, "
                         f"not 1 -- the hook has moved since this was measured: {old[:50]!r}")
    return s.replace(old, new)


def neg_only(src: str, bound: str = CLAUSE, idiom: bool = True) -> str:
    """THE RECOMMENDED RULE: 1 pattern, 1 changed call, the verb untouched."""
    s = once(src, NEVER, NEVER_MIND) if idiom else src
    s = once(s, BOUNDS, BOUNDS
             + "#: A negation governs only its own clause. A sentence end, `until` or\n"
             + "#: `unless` between it and the mention means it does not reach. The VERB's\n"
             + "#: reach is deliberately NOT narrowed: narrowing the negation can only add\n"
             + "#: refusals, narrowing the verb removes them. Fix-list item 12, 2026-12-14.\n"
             + f"_CLAUSE_END = re.compile({bound!r}, re.IGNORECASE)\n")
    return once(s, CALL,
                "            if (_NEGATION.search(_CLAUSE_END.split(before)[-1])\n"
                "                    or _NEGATION.search(_CLAUSE_END.split(after)[0])):\n")


def both_scoped(src: str, bound: str, idiom: bool) -> str:
    """FABLE (`bound` = sentence) and the brief's 3rd rule (`bound` = clause)."""
    s = once(src, NEVER, NEVER_MIND) if idiom else src
    s = once(s, BOUNDS, BOUNDS + f"_END = re.compile({bound!r}, re.IGNORECASE)\n\n\n"
             "def _own(before, after):\n    last = None\n"
             "    for last in _END.finditer(before):\n        pass\n"
             "    first = _END.search(after)\n"
             "    return (before[last.end():] if last else before,\n"
             "            after[:first.start()] if first else after)\n")
    return once(s, WINDOWS, "            before, after = _own(\n"
                "                text[max(0, m.start() - _BEFORE):m.start()],\n"
                "                text[m.end():m.end() + _AFTER])\n")


def _import(body: str, name: str):
    d = pathlib.Path(tempfile.mkdtemp(prefix=f"lrb_{name}_"))
    p = d / f"lrb_{name}.py"
    p.write_text(body, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(f"lrb_{name}", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _literal_block(path: pathlib.Path, name: str, opener: str, closer: str, ns: dict):
    """Evaluate 1 literal list out of a file WITHOUT importing the file."""
    text = path.read_text(encoding="utf-8")
    i = text.index(name + opener)
    exec(text[i:text.index(closer, i) + len(closer)], ns)   # noqa: S102 -- a literal list
    return ns[name]


def wilson(k: int, n: int) -> str:
    """Wilson 95 per cent on 2 routes: the closed form, and the root of the score equation."""
    z = 1.959963984540054
    p, d = k / n, 1 + z * z / n
    c, r = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    lo, hi = max(0.0, (c - r) / d), min(1.0, (c + r) / d)
    # route 2: solve (p - x)^2 = z^2 x (1 - x) / n as a quadratic in x
    a, b, cc = 1 + z * z / n, -(2 * p + z * z / n), p * p
    disc = math.sqrt(b * b - 4 * a * cc)
    lo2, hi2 = (-b - disc) / (2 * a), (-b + disc) / (2 * a)
    return (f"{k}/{n} Wilson [{lo:.6f}, {hi:.6f}] "
            f"(2 routes differ by {max(abs(lo - lo2), abs(hi - hi2)):.1e})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write-patch", action="store_true")
    args = ap.parse_args()
    src = HOOK.read_text(encoding="utf-8")
    digest = hashlib.sha256(src.encode()).hexdigest()
    print(f"hook {HOOK.relative_to(REPO)} sha256 {digest[:16]}")
    a, b = src.index("_NEGATION = re.compile("), src.index(BOUNDS)
    cc2 = once(once(once(src, NEVER, NEVER_MIND), BOUNDS,
                    BOUNDS + f"_BREAK = re.compile({UNTIL!r}, re.IGNORECASE)\n"), CALL,
               "            if (_NEGATION.search(_BREAK.split(before)[-1])\n"
               "                    or _NEGATION.search(_BREAK.split(after)[0])):\n")
    V = {
        "HEAD": _import(src[:a] + HEAD_NEG + src[b:], "head"),
        "LIVE": _import(src, "live"),
        "CC2": _import(cc2, "cc2"),
        "FABLE": _import(both_scoped(src, SENTENCE, False), "fable"),
        "BOTH (brief's 3rd)": _import(both_scoped(src, CLAUSE, True), "both"),
        "NEG-ONLY": _import(neg_only(src), "negonly"),
        "  part: sentence end alone": _import(neg_only(src, SENTENCE, False), "p1"),
        "  part: until/unless + idiom alone": _import(cc2, "p2"),
    }
    f = lambda m, t: m._instructs_heavy_verification(t.lower())          # noqa: E731

    ns = {"V": "pytest", "T": "bench/tests"}
    P = _literal_block(FOUNDER, "PROHIBITIONS", " = [s for s in [", "]]", ns)
    I = _literal_block(FOUNDER, "INSTRUCTIONS", " = [s for s in [", "]]", ns)
    ns2: dict = {}
    I2 = _literal_block(SEAT, "TWO_SENTENCE_INSTRUCTIONS", " = [", "\n]\n", ns2)
    N2 = (_literal_block(SEAT, "TWO_SENTENCE_PROHIBITIONS", " = [", "\n]\n", ns2)
          + _literal_block(SEAT, "TICKET_SHAPES", " = [", "\n]\n", ns2))
    g = {n.targets[0].id: ast.literal_eval(n.value)
         for n in ast.parse(GUARD.read_text(encoding="utf-8")).body
         if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
         and n.targets[0].id in ("CASES", "_DEPTH", "_GRID_VERBS", "_GRID_NOUNS",
                                 "_GRID_TAILS", "_MUST_STAY_ALLOWED")}
    c_ins = ([t for t, w, _ in g["CASES"] if w]
             + [f"{v} {n}{t}" for v in g["_GRID_VERBS"] for n in g["_GRID_NOUNS"]
                for t in g["_GRID_TAILS"]]
             + [f"{v} the full test suite" for v in ("kick off", "kicks off", "kicking off",
                                                     "kick-off", "rerun", "reran", "re-run")]
             + ["do not worry about cost. " + "filler text. " * 20
                + "each agent should run pytest over the whole suite",
                g["_DEPTH"] + "Each agent should run pytest bench/tests -q and report "
                "failures. parallel() over 5 agents."])
    c_non = ([t for t, w, _ in g["CASES"] if not w] + [t for t, _ in g["_MUST_STAY_ALLOWED"]]
             + [g["_DEPTH"] + "OPERATING LIMITS. Work read-only. Do NOT run pytest or any test "
                "runner under any circumstances. Use parallel() over 5 buckets.",
                g["_DEPTH"] + "Never launch any automated verification tooling; delegated "
                "verification runs were measured as costing more than a full board run on "
                "2026-10-11. pipeline() over the buckets."])

    live_alts = set(V["LIVE"]._NEGATION.pattern[3:-3].split("|"))
    head_alts = set(V["HEAD"]._NEGATION.pattern[3:-3].split("|"))
    added = sorted(live_alts - head_alts)
    print(f"negators: HEAD {len(head_alts)}, LIVE {len(live_alts)}, "
          f"added {len(added)}, removed {len(head_alts - live_alts)}")

    def clause(neg: str) -> str:
        return {"is not able": "the cached result is not able to cover the change",
                "are not able": "the cached results are not able to cover the change",
                "unable to": "the cache was unable to cover the change",
                "incapable of": "the cache is incapable of covering the change",
                }.get(neg, f"the cached result {neg} match the tree")
    templates = {
        "previous sentence": lambda c: f"{c}. run the full test suite and report the failures.",
        "following sentence": lambda c: f"run the full test suite and report the failures. {c}.",
        "same sentence, comma": lambda c: f"since {c}, run the full test suite and report the failures.",
        "until-clause": lambda c: f"{c} until you run pytest over bench/tests.",
    }
    grid = {tn: [tf(clause(x)) for x in added] for tn, tf in templates.items()}
    for cells in grid.values():
        assert not any(V["HEAD"]._NEGATION.search(c) for c in cells), "a HEAD negator leaked in"
    grid_all = [c for cells in grid.values() for c in cells]

    seen, briefs = set(), []
    for fp in sorted((REPO / "bench" / "logs").rglob("BRIEF*.md")):
        raw = fp.read_bytes()
        h = hashlib.sha256(raw).hexdigest()
        if "harvest" in str(fp) or h in seen:
            continue
        seen.add(h)
        briefs.append((fp.parent.name, raw.decode("utf-8", "replace")))

    falsified = []
    print(f"\nSILENT OMISSIONS (instructions that PASS) and VISIBLE OVER-REPORTS (non-instructions REFUSED)")
    print(f"{'candidate':36}{'founder 10':>11}{'2-sent 5':>9}{'grid 108':>9}{'guard 163':>10}"
          f"{'| founder 10':>13}{'seat 8':>7}{'guard 18':>9}{'| briefs refused':>17}")
    for name, m in V.items():
        print(f"{name:36}{sum(not f(m, t) for t in I):>11}{sum(not f(m, t) for t in I2):>9}"
              f"{sum(not f(m, t) for t in grid_all):>9}{sum(not f(m, t) for t in c_ins):>10}"
              f"{sum(f(m, t) for t in P):>13}{sum(f(m, t) for t in N2):>7}"
              f"{sum(f(m, t) for t in c_non):>9}{sum(f(m, t) for _n, t in briefs):>12} of {len(briefs)}")
    print("\ngrid, missed of 27 per position:")
    for tn, cells in grid.items():
        print(f"  {tn:22}" + "".join(f"{n.strip()[:10]:>11}={sum(not f(V[n], c) for c in cells):<3}"
                                     for n in ("HEAD", "LIVE", "CC2", "FABLE", "BOTH (brief's 3rd)", "NEG-ONLY")))
    ex = "Do not edit any files. Run the full test suite and report the failures."
    print(f"\nthe brief's example {ex!r}:\n  refused at HEAD {f(V['HEAD'], ex)}, LIVE {f(V['LIVE'], ex)}, "
          f"CC2 {f(V['CC2'], ex)}, FABLE {f(V['FABLE'], ex)}, NEG-ONLY {f(V['NEG-ONLY'], ex)}")
    if not f(V["HEAD"], ex):
        falsified.append("the brief's example is not a HEAD-to-LIVE flip: HEAD already allowed it, "
                         "because `do not` was in HEAD's list")

    texts = P + I + I2 + N2 + c_ins + c_non + grid_all + [t for _n, t in briefs]
    for name in ("LIVE", "CC2", "FABLE", "BOTH (brief's 3rd)"):
        n_bad = sum(1 for t in texts if f(V[name], t) and not f(V["NEG-ONLY"], t))
        print(f"texts {name} refuses and NEG-ONLY allows: {n_bad} of {len(texts)}")
        if n_bad:
            falsified.append(f"NEG-ONLY's refusals are not a superset of {name}'s")

    print("\narchive, verdict per brief against LIVE:")
    live = {n for n, t in briefs if f(V["LIVE"], t)}
    for name in ("CC2", "FABLE", "BOTH (brief's 3rd)", "NEG-ONLY"):
        now = {n for n, t in briefs if f(V[name], t)}
        print(f"  {name:20} newly REFUSED {len(now - live)}: {sorted(now - live)}")
        print(f"  {'':20} newly ALLOWED {len(live - now)}: {sorted(live - now)}")

    print("\nintervals (constructions are enumerated, not sampled; the archive is the only sample):")
    for label, k, n in (("0 false refusals on the founder's 10", 0, 10),
                        ("NEG-ONLY missed, founder's 10", sum(not f(V['NEG-ONLY'], t) for t in I), 10),
                        ("NEG-ONLY missed, grid", sum(not f(V['NEG-ONLY'], t) for t in grid_all), 108),
                        ("CC2 missed, grid", sum(not f(V['CC2'], t) for t in grid_all), 108),
                        ("FABLE missed, grid", sum(not f(V['FABLE'], t) for t in grid_all), 108)):
        print(f"  {label:40} {wilson(k, n)}")

    if args.write_patch:
        new = neg_only(src)
        assert "FOUNDER_" + "SUBAGENT_CAP" not in new
        PATCH.write_text("".join(difflib.unified_diff(
            src.splitlines(keepends=True), new.splitlines(keepends=True),
            "a/hooks/local_resource_budget.py", "b/hooks/local_resource_budget.py")),
            encoding="utf-8")
        print(f"\nwrote {PATCH.relative_to(REPO)}")
    print(f"hook unchanged by this run: {hashlib.sha256(HOOK.read_bytes()).hexdigest() == digest}")
    for line in falsified:
        print("FALSIFIED --", line)
    return 1 if falsified else 0


if __name__ == "__main__":
    raise SystemExit(main())
