# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_class_and_the_sanity_question_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9bcdfdb39f98e9b67a4fc57f11d51b9ad4cc7026a87195b80a967466948a89de
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his instruction 2026-12-14 to run the applied fixes
# past a further panel; falsifier for fix 1 (item 12's negation scoping) in round
# joint_the_class_and_the_sanity_question_2026-12-15.
"""DOES THE COMMITTED GUARD KILL EVERY MUTANT OF ITEM 12's NEGATION SCOPING?

THE CLAIM UNDER TEST (THE_FIX_LIST_LIVE item 12): "5 of 5 mutations red against
fixtures that exercise every clause -- 2 of those mutations were green until the
fixtures were widened, which was a weak fixture set and not a hole."

WHAT IT DOES. Builds 5 mutants of the 2026-12-14 scoping FROM THE HOOK'S OWN
SOURCE, every anchor located by AST and never typed:
  M1 the `until`/`unless` alternative is dropped from `_CLAUSE_BREAK`;
  M2 the sentence-end alternative is dropped from `_CLAUSE_BREAK`;
  M3 the `never mind` lookahead is dropped from `_NEGATION`'s `never` alternative;
  M4 the BEFORE window is no longer scoped (`_CLAUSE_BREAK.split(before)[-1]` -> before);
  M5 the AFTER window is no longer scoped (`_CLAUSE_BREAK.split(after)[0]` -> after).
Each mutant is written to a temporary file, imported, and every test function in
the COMMITTED guard `bench/tests/test_the_budget_hook_knows_negation_2026-10-17.py`
is called against it with its own parametrize values -- no pytest runner, no board.
A mutant is KILLED when at least 1 committed test fails on it.

It also asserts the UNMUTATED hook passes the same tests, so a kill is a kill and
not a broken harness (anti-vacuity).

EXIT 1 and FALSIFIED if any mutant survives the committed guard; 0 otherwise.

    python3 scripts/the_negation_scope_mutants_the_committed_guard_misses_2026-12-15.py [--hook PATH] [--guard PATH]
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import inspect
import itertools
import pathlib
import re
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]


def _top_level_alternatives(p: str) -> list[str]:
    out, depth, cur, i = [], 0, "", 0
    while i < len(p):
        ch = p[i]
        if ch == "\\":
            cur += p[i:i + 2]; i += 2; continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "|" and depth == 0:
            out.append(cur); cur = ""
        else:
            cur += ch
        i += 1
    out.append(cur)
    return out


def _assign(tree: ast.Module, name: str) -> ast.Assign:
    for n in tree.body:
        if (isinstance(n, ast.Assign) and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name):
            return n
    raise LookupError(f"the hook no longer assigns {name}")


def _offsets(src: str, node: ast.AST) -> tuple[int, int]:
    starts = [0]
    for line in src.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    return (starts[node.lineno - 1] + node.col_offset,
            starts[node.end_lineno - 1] + node.end_col_offset)


def _replace(src: str, node: ast.AST, text: str) -> str:
    a, b = _offsets(src, node)
    return src[:a] + text + src[b:]


def _compiled_pattern(node: ast.Assign) -> tuple[ast.AST, str]:
    """The pattern-string node of `NAME = re.compile(<pattern>, flags)`."""
    call = node.value
    assert isinstance(call, ast.Call), "not a re.compile call"
    return call.args[0], ast.literal_eval(call.args[0])


def mutants(src: str) -> dict[str, str]:
    tree = ast.parse(src)
    out = {}
    # M1, M2 -- the clause-break alternatives
    cb_node, cb = _compiled_pattern(_assign(tree, "_CLAUSE_BREAK"))
    alts = _top_level_alternatives(cb)
    if len(alts) != 2:
        raise LookupError(f"_CLAUSE_BREAK has {len(alts)} top-level alternatives, not 2")
    word = [a for a in alts if re.search(r"[A-Za-z]{4,}", a.replace("\\b", ""))]
    punct = [a for a in alts if a not in word]
    if len(word) != 1 or len(punct) != 1:
        raise LookupError(f"cannot tell the word alternative from the punctuation one: {alts}")
    out["M1 until/unless dropped from _CLAUSE_BREAK"] = _replace(src, cb_node, repr(punct[0]))
    out["M2 sentence-end dropped from _CLAUSE_BREAK"] = _replace(src, cb_node, repr(word[0]))
    # M3 -- the `never` alternative's lookahead
    neg_assign = _assign(tree, "_NEGATION")
    seg = ast.get_source_segment(src, neg_assign)
    m = re.search(r"never\(\?![^)]*\)", seg)
    if not m:
        raise LookupError("_NEGATION's `never` alternative carries no lookahead to mutate")
    a, _ = _offsets(src, neg_assign)
    out["M3 never-mind lookahead dropped from _NEGATION"] = (
        src[:a + m.start()] + "never" + src[a + m.end():])
    # M4, M5 -- the scoped windows inside the predicate
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
              and n.name == "_instructs_heavy_verification")
    subs = {}
    for n in ast.walk(fn):
        if (isinstance(n, ast.Subscript) and isinstance(n.value, ast.Call)
                and isinstance(n.value.func, ast.Attribute) and n.value.func.attr == "split"
                and isinstance(n.value.func.value, ast.Name)
                and n.value.func.value.id == "_CLAUSE_BREAK"
                and len(n.value.args) == 1 and isinstance(n.value.args[0], ast.Name)):
            subs[n.value.args[0].id] = n
    if set(subs) != {"before", "after"}:
        raise LookupError(f"the predicate scopes {sorted(subs)}, not before and after")
    out["M4 BEFORE window unscoped"] = _replace(src, subs["before"], "before")
    out["M5 AFTER window unscoped"] = _replace(src, subs["after"], "after")
    for k, v in out.items():
        if v == src:
            raise LookupError(f"{k} did not change the source")
        ast.parse(v)
    return out


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_guard(guard, hook_path: pathlib.Path) -> tuple[int, int, list[str]]:
    """Call every test_* in the guard against the hook at `hook_path`."""
    guard.HOOK = hook_path
    mod = _load(hook_path, f"lrb_under_test_{abs(hash(str(hook_path)))}")
    ran = failed = 0
    names = []
    for fname, fn in sorted(vars(guard).items()):
        if not (fname.startswith("test_") and callable(fn)):
            continue
        params = list(inspect.signature(fn).parameters)
        marks = [mk for mk in getattr(fn, "pytestmark", []) if mk.name == "parametrize"]
        grids = []
        for mk in marks:
            argnames = [s.strip() for s in mk.args[0].split(",")] if isinstance(mk.args[0], str) else list(mk.args[0])
            rows = [r if len(argnames) > 1 else (r,) for r in mk.args[1]]
            grids.append([dict(zip(argnames, r)) for r in rows])
        for combo in (itertools.product(*grids) if grids else [()]):
            kw = {}
            for d in combo:
                kw.update(d)
            with tempfile.TemporaryDirectory() as td:
                for p in params:
                    if p == "mod":
                        kw[p] = mod
                    elif p == "tmp_path":
                        kw[p] = pathlib.Path(td)
                ran += 1
                try:
                    fn(**kw)
                except AssertionError:
                    failed += 1
                    names.append(fname)
    return ran, failed, names


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hook", type=pathlib.Path, default=REPO / "hooks" / "local_resource_budget.py")
    ap.add_argument("--guard", type=pathlib.Path,
                    default=REPO / "bench" / "tests" / "test_the_budget_hook_knows_negation_2026-10-17.py")
    a = ap.parse_args(argv[1:])
    src = a.hook.read_text(encoding="utf-8")
    guard = _load(a.guard, "negation_guard_under_test")
    with tempfile.TemporaryDirectory(prefix="cdsfl_neg_mut_") as td:
        base = pathlib.Path(td) / "unmutated.py"
        base.write_text(src, encoding="utf-8")
        ran, failed, names = run_guard(guard, base)
        print(f"guard: {a.guard.name}")
        print(f"UNMUTATED hook: {ran} test calls, {failed} failed {sorted(set(names))}")
        if failed:
            print("REFUSING: the unmutated hook fails the guard, so no kill below would mean anything")
            return 2
        survivors = []
        for label, body in mutants(src).items():
            p = pathlib.Path(td) / (re.sub(r"\W+", "_", label) + ".py")
            p.write_text(body, encoding="utf-8")
            ran, failed, names = run_guard(guard, p)
            killed = failed > 0
            survivors += [] if killed else [label]
            print(f"  {'KILLED  ' if killed else 'SURVIVES'} {label:48s} {failed} of {ran} failed"
                  f"{'  by ' + ', '.join(sorted(set(names))) if killed else ''}")
    if survivors:
        print(f"FALSIFIED: {len(survivors)} of 5 mutants of the 2026-12-14 scoping survive "
              f"the COMMITTED guard: {survivors}")
        return 1
    print("0 of 5 mutants survive the committed guard.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
