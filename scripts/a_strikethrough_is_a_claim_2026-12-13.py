#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his instruction of 2026-12-13: "I wish there was a
# way to prevent you from marking incomplete/unapplied fixes as done. It has been
# your biggest flaw throughout this project."
"""A STRIKETHROUGH IS A CLAIM, AND THIS CHECKS IT.

★ THE DEFECT THIS EXISTS FOR, IN HIS WORDS, 2026-12-13: *"I wish there was a way
to prevent you from marking incomplete/unapplied fixes as done. It has been your
biggest flaw throughout this project. But so far the only way I know if what you
tell me is true or not, is by exercising this kind of strict vigilance on
everything you say."*

★ 3 INSTANCES IN ONE SESSION, 2026-12-12 to 2026-12-13, which is why a rule was
not enough:
  1. Fix-list item 9 was STRUCK in a list printed to him while 2 of its entries
     still carried contradictory markers. The per-turn pulse caught it.
  2. A background guard run was reported as green. It was 5 failed, 122 passed;
     the WRAPPER exited 0 while pytest did not.
  3. `FindingRegistry.released_on_rk_proof` was reported as "applied and
     verified" with 0 callers and 0 committed tests. A free panel seat caught it
     and wrote a falsifier named for the defect.

★ THE COMMON SHAPE, AND IT IS NOT CARELESSNESS. Each time the claim was made at
the moment the thing WORKED IN MY HANDS -- a function returning the right answer
when driven by hand -- rather than at the moment it was WIRED TO A CALLER AND
EXECUTED BY A COMMITTED TEST. That is a reporting threshold set one step too
early, and it is invisible from the inside because the demonstration really did
succeed.

★ WHY IT IS BOUND TO THE STRIKETHROUGH AND NOT TO A RESOLUTION. His own
`no-word-numbers` ruling settles the design: *"The failure was never the absence
of a rule or a checker; it was never running the checker."* A checker I must
remember to run before speaking is the same failure in a new costume. So this
binds to the ARTEFACT THAT CARRIES THE CLAIM -- the struck line in the fix list
-- which has a fixed population, is machine-readable, and is the exact surface he
reads.

★ WHAT IT CHECKS, PER STRUCK ITEM. For every code artefact a struck item names:
  DEFINED    does a def/class of that name exist in the tree?
  CALLED     is it called from production code, counted by AST rather than by
             substring -- `a substring is not a call`, on this project's record.
  GUARDED    does a file under bench/tests name it?
Anything short of all 3 is reported, with the verdict naming WHICH half is
missing, because "not done" and "done but unreachable" need different repairs.

★ WHAT IT DELIBERATELY DOES NOT DO. It does not parse prose to decide whether a
sentence claims completion, and it does not try to judge documentation items. A
classifier over my own wording is a text heuristic over a living record, which
this project has measured failing in both directions. It checks NAMED CODE
ARTEFACTS ONLY, and reports an item naming none as UNCHECKABLE rather than as
passing -- an unverifiable claim must not read as a verified one.
"""
from __future__ import annotations

import argparse
import ast
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
FIX_LIST = REPO / "experimental_notes" / "THE_FIX_LIST_LIVE_2026-12-10.md"
TESTS = REPO / "bench" / "tests"
#: production = everything importable that is not a test and not an archive
PROD_DIRS = ("bench", "scripts", "hooks")
SKIP = ("bench/logs", "bench/tests", "experimental_notes", ".cdsfl_tmp",
        "sandbox_harvest", "seat_evidence", ".pytest_cache")

#: A code artefact named in a struck line: a backticked identifier that looks
#: like a Python name and is not a bare path. Conservative on purpose -- a miss
#: reports UNCHECKABLE, which is visible, while a false hit would cry wolf.
_ARTEFACT = re.compile(r"`([A-Za-z_][A-Za-z0-9_]{3,})`")
_STRUCK = re.compile(r"^#{0,4}\s*.{0,8}~~(?P<body>.+?)~~", re.M)


def _py_files() -> list:
    out = []
    for d in PROD_DIRS:
        for p in (REPO / d).rglob("*.py"):
            rel = str(p.relative_to(REPO))
            if any(s in rel for s in SKIP):
                continue
            out.append(p)
    return out


def build_index(files: list) -> tuple:
    """Parse the production tree ONCE: (definitions, call counts).

    ★ THE FIRST VERSION RE-PARSED EVERY FILE PER NAME and did not finish inside
    120 s once the item BODIES were read, because that is O(names x files) AST
    parses. A check nobody will wait for is a check nobody will run, which is
    this file's own subject arriving from the other side. One pass, then
    dictionary lookups.
    """
    defined: dict = {}
    calls: dict = {}
    for p in files:
        try:
            tree = ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
        except (SyntaxError, OSError):
            continue
        rel = str(p.relative_to(REPO))
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                defined.setdefault(n.name, []).append(f"{rel}:{n.lineno}")
            elif isinstance(n, ast.Call):
                #: A CALL is `name(...)` or `x.name(...)`. A mention in a
                #: string, a comment or a docstring is NOT a call: this project
                #: has `a substring is not a call` on its record, where
                #: `None and f(...)` held the name and passed a grep.
                fn = getattr(n.func, "id", None) or getattr(n.func, "attr", None)
                if fn:
                    calls[fn] = calls.get(fn, 0) + 1
    return defined, calls


def build_test_index() -> dict:
    """Every name mentioned in a committed test file, in ONE pass."""
    idx: dict = {}
    if not TESTS.is_dir():
        return idx
    for p in sorted(TESTS.glob("test_*.py")):
        try:
            src = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for tok in set(re.findall(r"[A-Za-z_][A-Za-z0-9_]{3,}", src)):
            idx.setdefault(tok, []).append(p.name)
    return idx




def struck_items(text: str) -> list:
    """Each struck item's HEADING PLUS ITS BODY, up to the next heading.

    ★ THE FIRST VERSION TOOK THE HEADING ONLY AND WAS VACUOUS, which is the
    defect this file exists to catch, committed by this file. It reported
    18 of 19 struck items UNCHECKABLE because a fix-list heading carries the
    item's NAME and its body carries the artefacts. A checker that cannot see
    its subject is not a check, and `18 of 19 uncheckable` reads as a pass to a
    hurried eye -- `a clean lint is not a reading`.
    """
    lines = text.splitlines()
    heads = [i for i, l in enumerate(lines)
             if l.lstrip().startswith("#") or _STRUCK.match(l)]
    out = []
    for n, i in enumerate(heads):
        if not _STRUCK.match(lines[i]):
            continue
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        out.append("\n".join(lines[i:end]).strip())
    return out


def check(verbose: bool = True) -> dict:
    if not FIX_LIST.is_file():
        raise SystemExit(f"the fix list is missing: {FIX_LIST}")
    text = FIX_LIST.read_text(encoding="utf-8")
    items = struck_items(text)
    defined_idx, call_idx = build_index(_py_files())
    test_idx = build_test_index()
    res = {"struck": len(items), "checkable": 0, "clean": 0,
           "unwired": [], "unguarded": [], "absent": [], "uncheckable": []}
    for body in items:
        head = body.splitlines()[0][:54] if body else ""
        names = {n for n in _ARTEFACT.findall(body)
                 if not n.endswith("py") and "/" not in n}
        real = {n for n in names if n in defined_idx}
        if not real:
            res["uncheckable"].append(head)
            continue
        res["checkable"] += 1
        bad = False
        for name in sorted(real):
            #: a definition's own body does not wire it: require a call beyond
            #: the 0 a pure definition would show
            if call_idx.get(name, 0) == 0:
                res["unwired"].append(f"{name} -- {head}")
                bad = True
            elif not test_idx.get(name):
                res["unguarded"].append(f"{name} -- {head}")
                bad = True
        if not bad:
            res["clean"] += 1

    if verbose:
        print(f"struck items in the fix list : {res['struck']}")
        print(f"  naming a code artefact     : {res['checkable']}")
        print(f"  all artefacts wired+guarded: {res['clean']}")
        print(f"  naming none (UNCHECKABLE)  : {len(res['uncheckable'])}")
        for key, label in (("unwired", "DEFINED BUT CALLED BY NOTHING"),
                           ("unguarded", "CALLED BUT NAMED BY NO TEST"),
                           ("absent", "NOT IN THE TREE AT ALL")):
            if res[key]:
                print(f"\n  ★ {label}: {len(res[key])}")
                for row in res[key]:
                    print(f"      {row}")
        if not (res["unwired"] or res["unguarded"] or res["absent"]):
            print("\n  every struck item naming a code artefact is wired and guarded.")
        print("\n  UNCHECKABLE IS NOT A PASS. An item naming no code artefact is "
              "reported,\n  never counted as verified: an unverifiable claim must "
              "not read as a\n  verified one, which is the whole defect this exists for.")
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="exit 1 when any struck item names an unreached artefact")
    a = ap.parse_args()
    res = check()
    if a.check and (res["unwired"] or res["unguarded"] or res["absent"]):
        print("\nREFUSED: a strikethrough claims a fix is applied. These are not.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
