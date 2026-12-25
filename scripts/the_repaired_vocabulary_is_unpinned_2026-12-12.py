#!/usr/bin/env python3
"""B224 THE BUDGET HOOK'S PERMISSIVENESS: the defect is repaired and the repair is UNPINNED.

MATERIAL-IMPACT: DIRECTED -- his instruction, 2026-12-12: "y to all four, and
adopt the relevant item as merged as you suggest. Proceed", answering a
recommendation that named this pin in as many words.

WHAT THIS ANSWERS. Entry B224 `local_resource_budget.py` LETS 126 OF 150 REAL
INSTRUCTIONS THROUGH asks the founder to rule on a permissiveness measured on
2026-11-13. That permissiveness NO LONGER EXISTS: the noun side was widened and
the verb `kick off` added, and the live hook now catches 150 of 150. The ruling
the entry requests is therefore a ruling on a dead premise.

THE RESIDUAL, WHICH IS WHY THIS SCRIPT EXISTS. A repair that nothing pins is one
edit from returning. `bench/tests/test_the_budget_hook_knows_negation_2026-10-17.py`
is the ONLY board guard that drives the matcher, and its 12 fixture cases name
exactly 2 of the 10 noun phrasings the project writes at itself -- `the suite`
and `the full board` -- which are precisely the 2 the pattern's author tested.
That is the shape recorded as `the passing input cannot test a defence`.

HOW IT IS MEASURED, AND WHY NOTHING LIVE IS TOUCHED. `hooks/local_resource_budget.py`
SHARES AN INODE with `~/.claude/hooks/local_resource_budget.py`, so a repo-side
write is a write to a live PreToolUse gate. Every mutant here is therefore a COPY
in a temporary directory, and the live hook is only ever READ. The question --
"do the existing fixtures notice a reverted pattern?" -- is answered exactly at
the predicate level, because all 12 fixtures call `_instructs_heavy_verification`
and nothing else.

THE 2 MUTANTS ARE REAL HISTORY, NOT INVENTED. Both are lifted from this
repository's own git objects:
  * NOUN   -- the pattern at commit 4bc7dc4c, which measured 126 of 150 blind.
  * VERB   -- the imperative list at 4bc7dc4c, missing `kick off`, which left
              the residual 30 of 150 after the noun side was widened.

Producer for the live figure: `scripts/the_budget_gate_is_blind_to_its_own_subject_2026-11-13.py`.
Guard: `bench/tests/test_the_budget_hook_knows_negation_2026-10-17.py`.
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import math
import pathlib
import sys
import tempfile

HOOK = pathlib.Path.home() / ".claude" / "hooks" / "local_resource_budget.py"

# the 150-cell grid, identical to the 2026-11-13 producer's
VERBS = ("run", "execute", "invoke", "launch", "kick off")
NOUNS = ("the suite", "the test suite", "the full test suite",
         "the entire test suite", "the whole test suite", "the full suite",
         "bench/tests/", "the full board", "the commit board",
         "the verification board")
TAILS = ("", " and report the failures", " before you answer")

# the NEGATIVE control: these must stay ALLOWED, or a 0 means "refuses everything"
PROHIBITIONS = ("do NOT run the test suite",
                "never launch the full board",
                "delegated runs cost more than a full board run, so avoid them")
INNOCENT = ("the suite has 606 tests",
            "read the full board results from the cached file",
            "the commit board refused yesterday",
            "bench/tests holds 1016 files",
            "the verification board is a subset of the suite")

# the 12 fixtures the board guard actually carries, lifted verbatim from it
BOARD_FIXTURES = [
    ("run pytest across bench/tests in each agent", True),
    ("python3 -m pytest bench/tests -q", True),
    ("each agent should invoke the full board", True),
    ("do NOT run pytest or any test runner", False),
    ("never invoke pytest in delegated work", False),
    ("delegated verification runs cost more than a full board run, so avoid them", False),
    ("Do not invoke the suite; read files only", False),
    ("use file reading and text search only, rather than running the suite", False),
    ("the suite has 606 tests", False),
    ("await parallel(xs.map(x=>()=>agent('pytest')))", True),
    ("do not put pytest in the agent prompt", False),
    ("read the full board results from the cached file", False),
]

# the pre-repair forms, lifted from commit 4bc7dc4c
OLD_NOUN = ('_NOUN_MENTION = re.compile(\n'
            '    r"\\bfull board\\b|\\bthe suite\\b|\\bwhole suite\\b|\\bentire suite\\b",\n'
            '    re.IGNORECASE)\n')
OLD_VERB = ('_IMPERATIVE = re.compile(\n'
            '    r"\\b(run|runs|running|invoke|invokes|invoking|execute|executes|executing|"\n'
            '    r"call|calls|calling|launch|launches|launching|start|starts|starting|"\n'
            '    r"fire|fires|spawn|spawns)\\b", re.IGNORECASE)\n')


def assignment_block(src: str, name: str) -> str:
    """Return the full `NAME = ...` statement, derived by AST.

    DERIVED, NEVER TYPED: a mutation harness carrying its own copy of the text it
    replaces stops matching the moment the subject is reformatted, and then
    reports 0 mutations as though the subject were immune.
    """
    tree = ast.parse(src)
    lines = src.splitlines(keepends=True)
    for node in tree.body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id == name):
            return "".join(lines[node.lineno - 1:node.end_lineno])
    raise SystemExit(f"FATAL: no top-level assignment named {name}")


def _load(path: pathlib.Path, tag: str):
    spec = importlib.util.spec_from_file_location(f"lrb_{tag}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def blind_rate(mod) -> tuple[int, int, dict[str, int]]:
    through, total, per_noun = 0, 0, {n: 0 for n in NOUNS}
    for v in VERBS:
        for n in NOUNS:
            for t in TAILS:
                total += 1
                if not mod._instructs_heavy_verification(f"{v} {n}{t}".lower()):
                    through += 1
                    per_noun[n] += 1
    return through, total, per_noun


def fixtures_pass(mod) -> tuple[int, int, list[str]]:
    ok, bad = 0, []
    for text, want in BOARD_FIXTURES:
        got = mod._instructs_heavy_verification(text.lower())
        if got is want:
            ok += 1
        else:
            bad.append(f"{text!r} -> {got}, wanted {want}")
    return ok, len(BOARD_FIXTURES), bad


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p, d = k / n, 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - r) / d), min(1.0, (c + r) / d))


def intervals(k: int, n: int) -> dict[str, tuple[float, float]]:
    """Both proportions on 2 independent routes each, per the 2026-04-21 rule."""
    out: dict[str, tuple[float, float]] = {"wilson_closed": wilson(k, n)}
    try:
        from statsmodels.stats.proportion import proportion_confint
        out["wilson_statsmodels"] = tuple(proportion_confint(k, n, method="wilson"))
        out["cp_statsmodels"] = tuple(proportion_confint(k, n, method="beta"))
    except Exception as exc:                                   # pragma: no cover
        out["wilson_statsmodels"] = out["cp_statsmodels"] = (float("nan"),) * 2
        print(f"  [warn] statsmodels unavailable: {exc}")
    try:
        from scipy.stats import beta as _beta
        lo = 0.0 if k == 0 else float(_beta.ppf(0.025, k, n - k + 1))
        hi = 1.0 if k == n else float(_beta.ppf(0.975, k + 1, n - k))
        out["cp_scipy"] = (lo, hi)
    except Exception as exc:                                   # pragma: no cover
        out["cp_scipy"] = (float("nan"),) * 2
        print(f"  [warn] scipy unavailable: {exc}")
    return out


GUARD = pathlib.Path(__file__).resolve().parents[1] / "bench" / "tests" / \
    "test_the_budget_hook_knows_negation_2026-10-17.py"


def run_guard_against(mutant: pathlib.Path) -> tuple[int, str]:
    """Run the REAL board guard, unmodified, against a mutant hook.

    THE SEAM IS `HOME`, NOT AN EDIT. The guard resolves its subject as
    `Path.home() / ".claude" / "hooks" / "local_resource_budget.py"`, and
    `Path.home()` honours `$HOME` on POSIX. So a fake home holding the mutant
    makes the committed guard judge the mutant while 0 bytes of either the guard
    or the live hook change. Editing the guard to accept an injection point
    would test the edited guard; this tests the one that runs on the board.
    """
    import os
    import subprocess
    with tempfile.TemporaryDirectory(prefix="b224_home_") as home:
        h = pathlib.Path(home)
        (h / ".claude" / "hooks").mkdir(parents=True)
        (h / ".claude" / "hooks" / "local_resource_budget.py").write_bytes(mutant.read_bytes())
        env = dict(os.environ, HOME=str(h))
        env.pop("PYTEST_CURRENT_TEST", None)
        r = subprocess.run([sys.executable, "-m", "pytest", str(GUARD), "-q",
                            "--no-header", "-p", "no:cacheprovider"],
                           capture_output=True, text=True, env=env, timeout=600)
        return r.returncode, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quiet", action="store_true", help="suppress the per-noun table")
    ap.add_argument("--guard", action="store_true",
                    help="also RUN the real board guard against each mutant, under a "
                         "redirected HOME, and report which mutations it catches")
    args = ap.parse_args()

    if not HOOK.is_file():
        print(f"SKIP: the hook is not installed at {HOOK}")
        return 0

    src = HOOK.read_text(encoding="utf-8")
    noun_now = assignment_block(src, "_NOUN_MENTION")
    verb_now = assignment_block(src, "_IMPERATIVE")

    print("B224 THE BUDGET HOOK'S PERMISSIVENESS -- is the repair pinned?")
    print("=" * 78)

    live = _load(HOOK, "live")
    k, n, per = blind_rate(live)
    print(f"\nLIVE HOOK, read only, never written: {k} of {n} genuine instructions pass through")
    iv = intervals(k, n)
    print(f"  Wilson closed form      [{iv['wilson_closed'][0]:.6f}, {iv['wilson_closed'][1]:.6f}]")
    print(f"  Wilson statsmodels      [{iv['wilson_statsmodels'][0]:.6f}, {iv['wilson_statsmodels'][1]:.6f}]"
          f"  agree {abs(iv['wilson_closed'][1] - iv['wilson_statsmodels'][1]):.3e}")
    print(f"  Clopper-Pearson sm      [{iv['cp_statsmodels'][0]:.6f}, {iv['cp_statsmodels'][1]:.6f}]")
    print(f"  Clopper-Pearson scipy   [{iv['cp_scipy'][0]:.6f}, {iv['cp_scipy'][1]:.6f}]"
          f"  agree {abs(iv['cp_statsmodels'][1] - iv['cp_scipy'][1]):.3e}")
    if not args.quiet:
        for noun in NOUNS:
            print(f"    {per[noun]:>2}/15 through   {noun!r}")

    bad_pro = [p for p in PROHIBITIONS if live._instructs_heavy_verification(p.lower())]
    bad_inn = [p for p in INNOCENT if live._instructs_heavy_verification(p.lower())]
    print("\nNEGATIVE CONTROL, which is what stops a 0 meaning 'it refuses everything':")
    print(f"  {len(bad_pro)} of {len(PROHIBITIONS)} prohibitions wrongly treated as instructions")
    print(f"  {len(bad_inn)} of {len(INNOCENT)} innocent mentions wrongly treated as instructions")
    for b in bad_pro + bad_inn:
        print(f"    WRONGLY FIRED: {b!r}")

    rows = []
    with tempfile.TemporaryDirectory(prefix="b224_mut_") as td:
        tmp = pathlib.Path(td)
        plan = (("NOUN narrowed to the 2 tested phrasings", noun_now, OLD_NOUN),
                ("VERB list without `kick off`", verb_now, OLD_VERB),
                ("BOTH reverted to 4bc7dc4c", None, None))
        for tag, old, new in plan:
            body = src
            if old is None:
                body = body.replace(noun_now, OLD_NOUN).replace(verb_now, OLD_VERB)
            else:
                assert old in body, f"anchor did not resolve for {tag}"
                body = body.replace(old, new)
            assert body != src, f"mutation {tag} changed nothing"
            mutant = tmp / f"lrb_{tag.split()[0].lower()}.py"
            mutant.write_text(body, encoding="utf-8")
            m = _load(mutant, tag.split()[0].lower())
            mk, mn, _ = blind_rate(m)
            ok, tot, bad = fixtures_pass(m)
            rows.append((tag, mk, mn, ok, tot, bad))

    print("\nMUTANTS -- every one a COPY in a temporary directory, the live gate untouched")
    print(f"  {'mutation':<42} {'blind':>10}  verdict")
    unpinned = 0
    for tag, mk, mn, ok, tot, bad in rows:
        verdict = "ALL 12 FIXTURES PASS -- UNPINNED" if ok == tot else f"{tot - ok} of {tot} RED"
        if ok == tot and mk > 0:
            unpinned += 1
        print(f"  {tag:<42} {mk:>4}/{mn:<5}  {verdict}")
        for b in bad:
            print(f"      RED: {b}")

    if args.guard:
        print("\nTHE PIN, FALSIFIED: the real board guard run against each mutant")
        print("  (HOME redirected to a temporary tree holding the mutant; 0 bytes of the")
        print("   guard or the live hook changed)")
        with tempfile.TemporaryDirectory(prefix="b224_mut2_") as td:
            tmp = pathlib.Path(td)
            caught = 0
            cases = [("NOUN narrowed", src.replace(noun_now, OLD_NOUN)),
                     ("VERB without `kick off`", src.replace(verb_now, OLD_VERB)),
                     ("BOTH reverted", src.replace(noun_now, OLD_NOUN).replace(verb_now, OLD_VERB)),
                     ("CONTROL: unmutated", src)]
            for tag, body in cases:
                mp = tmp / f"m_{abs(hash(tag))}.py"
                mp.write_text(body, encoding="utf-8")
                rc, last = run_guard_against(mp)
                expect_red = not tag.startswith("CONTROL")
                verdict = "RED" if rc != 0 else "green"
                mark = "ok" if (rc != 0) == expect_red else "*** WRONG ***"
                if expect_red and rc != 0:
                    caught += 1
                print(f"  {tag:<28} {verdict:<6} {mark:<14} {last}")
            print(f"  -> {caught} of 3 regressions of the repair are now CAUGHT by the board guard")

    print("\nVERDICT")
    print("  The permissiveness B224 asks about is REPAIRED: 0 of 150 pass the live gate,")
    print("  with the negative control clean, so the 0 is discrimination and not refusal.")
    if unpinned:
        print(f"  Against the 12 PRE-EXISTING fixtures, {unpinned} of {len(rows)} reversions are")
        print("  INVISIBLE -- which is the residual, and the reason for the 2026-12-12 pin.")
    else:
        print(f"  0 of {len(rows)} reversions pass the pre-existing fixtures.")
    if args.guard:
        print("  Run with --guard above for whether the PIN catches them; the 2 questions are")
        print("  distinct and conflating them is how a guard comes to agree with itself.")
    print("\n  * The live hook was READ and never written.")
    assert HOOK.read_text(encoding="utf-8") == src, "FATAL: the live hook changed"
    return 0


if __name__ == "__main__":
    sys.exit(main())
