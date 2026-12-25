#!/usr/bin/env python3
"""Task A6, half I11: which tests assert on the SOURCE TEXT of a Python module?

`execute-do-not-grep` names one direction of this: a test that reads source can
miss a producer and a consumer that disagree, because each describes itself
correctly. I11 names the CONVERSE, and it is the one nobody had measured: such a
test BREAKS ON AN EDIT THAT CHANGES NOTHING IT ASSERTS, inventing a defect where
there is none.

THE CONVERSE IS NOT HYPOTHETICAL. On 2026-09-10 and 2026-09-11 it fired 4 times
in one day, every time on a CORRECT change:

  1. `test_panel_cwd_reaches_worker_threads` searched a 400-CHARACTER WINDOW of
     the runner for an assignment 8 lines away. A comment grew; the window
     stopped reaching; red while the wiring was right.
  2. `test_the_dispatcher_sets_the_cwd_per_worker_not_on_main` required the
     literal `set_panel_cwd(_PANEL_SANDBOX_CWD)`. Per-seat sandboxes renamed the
     argument; red while the behaviour improved.
  3. `test_the_seat_map_exists_and_is_read_by_dispatch` inspected one function's
     body. The confinement was extracted into a helper hours later; red.
  4. `test_branch_supplies_versions` required a paragraph the script prints only
     on 1 of its 2 paths.

Numbers 2 and 3 were written by the assistant the same day they broke.

WHAT THIS MEASURES. Per TEST FUNCTION, not per file: does it assert that a
string literal appears in the text of a `.py` file it read? That is the fragile
form. Reading a NOTE and asserting on it is not the same thing -- a note IS text,
and there is nothing else to execute.

WHAT IT DELIBERATELY DOES NOT DO. It does not call them defects. Some are the
only available check: a shell hook has no importable surface, and a ratchet on a
list that must not shrink is legitimately about the text. The census names them
so the class can be reasoned about; the companion script mutates a sample to find
out which ones actually break on an irrelevant edit.

EACH NAME IS LOOKED UP WHERE THE TEST ITSELF WOULD FIND IT, SINCE 2026-12-24.
Before that, a name that held source text in 1 test counted as source text in
every test of the same file, so tests that RUN a program and look at its answer
were listed as well. And `RUNNER.read_text()` was not seen when `RUNNER` held the
path, nor `inspect.getsource(f)`, nor `"x" in FILE.read_text()` without a name
between them. Both faults are repaired together, because repairing only the first
would have hidden tests that were listed by luck.

STILL NOT SEEN: text handed back by a helper function or a fixture, and names
bound by a `for` or a `with`. A check on the PARSED program is still listed.
"""
from __future__ import annotations

import ast
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
TESTS = REPO / "bench" / "tests"

#: A path expression that names Python SOURCE rather than a note or a fixture.
_SOURCE_HINT = (".py", ".sh", "reference_runner", "pre-commit", "hooks", "scripts")

#: Calls that only build a path. A value made by any other call is not a path.
_PATH_CALLS = {"Path", "PurePath", "resolve", "joinpath", "with_name",
               "with_suffix", "absolute", "str"}
_PATH_PARTS = (ast.Name, ast.Attribute, ast.Constant, ast.BinOp, ast.Div, ast.Load,
               ast.Subscript, ast.keyword, ast.IfExp, ast.Compare, ast.In)
_INNER = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)


def _mentions_source(node: ast.AST) -> bool:
    return any(isinstance(n, ast.Constant) and isinstance(n.value, str)
               and any(h in n.value for h in _SOURCE_HINT) for n in ast.walk(node))


def _builds_a_path(value: ast.AST) -> bool:
    for n in ast.walk(value):
        if isinstance(n, ast.Call):
            if (getattr(n.func, "attr", None)
                    or getattr(n.func, "id", None)) not in _PATH_CALLS:
                return False
        elif not isinstance(n, _PATH_PARTS):
            return False
    return True


def _own_assignments(scope: ast.AST) -> list[ast.Assign]:
    """The assignments of `scope` itself, not those of a function or class in it."""
    found, stack = [], list(ast.iter_child_nodes(scope))
    while stack:
        node = stack.pop()
        if isinstance(node, _INNER):
            continue
        if isinstance(node, ast.Assign):
            found.append(node)
        stack.extend(ast.iter_child_nodes(node))
    return found


def _key(node: ast.AST) -> str | None:
    """`X` for a plain name, `.X` for `self.X` or `SomeClass.X`."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return "." + node.attr
    return None


class _Names:
    """Which names hold a path to source, and which hold text taken from it."""

    def __init__(self) -> None:
        self.paths: set[str] = set()
        self.texts: set[str] = set()
        self.lists: set[str] = set()

    def is_source(self, node: ast.AST) -> bool:
        return _mentions_source(node) or any(_key(n) in self.paths for n in ast.walk(node))

    def is_text(self, node: ast.AST) -> bool:
        """THROUGH INTERMEDIATES, and that was not optional. A first version that
        followed only names bound directly to `read_text()` found 1 of 3 known
        instances. The 2 it missed are the commonest shapes there are:
            window = src[i:i + 400];        assert "lit" in window
            body   = src[src.index("x"):];  assert "lit" in body
        """
        for n in ast.walk(node):
            if _key(n) in self.texts or getattr(n, "attr", None) == "__doc__":
                return True
            func = getattr(n, "func", None)
            attr = getattr(func, "attr", None)
            if attr == "getsource" or (attr in ("read_text", "read_bytes")
                                       and self.is_source(func.value)):
                return True
        return False

    def learn(self, assignments: list[tuple[str, ast.Assign]]) -> None:
        """Go round until nothing new turns up: 1 value may rest on another."""
        changed = True
        while changed:
            changed = False
            for prefix, a in assignments:
                into = [self.lists] if _mentions_source(a.value) else []
                if self.is_text(a.value):
                    into.append(self.texts)
                elif _builds_a_path(a.value) and self.is_source(a.value):
                    into.append(self.paths)
                for t in a.targets:
                    if not isinstance(t, ast.Name):
                        continue
                    for names in into:
                        if prefix + t.id not in names:
                            names.add(prefix + t.id)
                            changed = True

    def learn_parameters(self, decorators: list[ast.expr]) -> None:
        """`@pytest.mark.parametrize("rel", FILES)`: `rel` is a path to source."""
        for d in decorators:
            if (getattr(getattr(d, "func", None), "attr", None) != "parametrize"
                    or len(d.args) < 2):
                continue
            known = self.lists | self.paths
            if _mentions_source(d.args[1]) or any(
                    _key(n) in known for n in ast.walk(d.args[1])):
                self.paths |= {p.strip() for n in ast.walk(d.args[0])
                               if isinstance(n, ast.Constant) and isinstance(n.value, str)
                               for p in n.value.split(",")}


def _literal_checks(fn: ast.FunctionDef) -> list[tuple[str, ast.expr]]:
    """`(literal, where it is looked for)` for each `"literal" in X` in an assertion."""
    return [(c.left.value, c.comparators[0])
            for a in ast.walk(fn) if isinstance(a, ast.Assert)
            for c in ast.walk(a) if isinstance(c, ast.Compare)
            and any(isinstance(o, (ast.In, ast.NotIn)) for o in c.ops)
            and isinstance(c.left, ast.Constant)
            and isinstance(c.left.value, str) and c.left.value]


def survey():
    """`(rows, total)`; a row is `(file, test, line, [literals])`."""
    out = []
    total_fns = 0
    for path in sorted(TESTS.glob("test_*.py")):
        try:
            module = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        top = [("", a) for a in _own_assignments(module)]
        home = {fn: c for c in ast.walk(module) if isinstance(c, ast.ClassDef) for fn in c.body}
        for fn in ast.walk(module):
            if not isinstance(fn, ast.FunctionDef) or not fn.name.startswith("test"):
                continue
            total_fns += 1
            checks = _literal_checks(fn)
            if not checks:
                continue
            cls = home.get(fn)
            around = top + [(".", a) for a in (_own_assignments(cls) if cls else [])]
            names = _Names()
            names.learn(around)
            names.learn_parameters(fn.decorator_list + (cls.decorator_list if cls else []))
            names.learn(around + [("", a) for a in ast.walk(fn) if isinstance(a, ast.Assign)])
            hits = [literal[:60] for literal, where in checks if names.is_text(where)]
            if hits:
                out.append((path.name, fn.name, fn.lineno, hits))
    return out, total_fns


def main() -> int:
    rows, total = survey()
    print(f"test functions scanned                 : {total}")
    print(f"asserting a literal is in Python SOURCE: {len(rows)}")
    by_file: dict[str, int] = {}
    for name, _fn, _ln, _h in rows:
        by_file[name] = by_file.get(name, 0) + 1
    ranked = sorted(by_file.items(), key=lambda kv: -kv[1])
    shown = ranked[:12]
    print(f"across {len(by_file)} file(s); the heaviest {len(shown)}:")
    for name, n in shown:
        print(f"    {n:3d}  {name}")
    if len(ranked) > len(shown):
        # A LIST CUT TO N UNDER A HEADING THAT READS AS COMPLETE IS A SILENT
        # FALSEHOOD. The project's own guard says so and caught this one.
        rest = sum(n for _f, n in ranked[len(shown):])
        print(f"    ... and {len(ranked) - len(shown)} more file(s) carrying "
              f"{rest} further assertion(s), not shown")

    if not total:
        return 0
    from statsmodels.stats.proportion import proportion_confint
    k = len(rows)
    lo, hi = proportion_confint(k, total, method="wilson")
    lo_c, hi_c = proportion_confint(k, total, method="beta")
    from scipy.stats import beta as sbeta
    hi_s = 1.0 if k == total else sbeta.ppf(0.975, k + 1, total - k)
    print(f"\n  {k}/{total} = {k / total:.4%}")
    print(f"  Wilson 95%          : [{lo:.4%}, {hi:.4%}]  (statsmodels)")
    print(f"  Clopper-Pearson 95% : [{lo_c:.4%}, {hi_c:.4%}]  (statsmodels/beta)")
    print(f"  Clopper-Pearson 95% : [{lo_c:.4%}, {hi_s:.4%}]  (scipy cross-check, "
          f"upper agrees to {abs(hi_s - hi_c):.1e})")
    print("\nTHIS IS A CENSUS, NOT A VERDICT. Some of these are the only check "
          "available -- a\nshell hook has no importable surface. Which of them "
          "break on an IRRELEVANT edit is\nthe question, and it is answered by "
          "mutation, not by counting.")
    return 0


if __name__ == "__main__":
    from _cli_help import answer_help   # scripts/ is sys.path[0] when run directly
    answer_help(__doc__, __file__)
    raise SystemExit(main())
