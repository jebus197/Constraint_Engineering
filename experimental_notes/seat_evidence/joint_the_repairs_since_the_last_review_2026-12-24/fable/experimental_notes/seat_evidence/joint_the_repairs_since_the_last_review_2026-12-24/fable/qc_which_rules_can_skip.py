# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 15ea51fe8f3958cf43331870d9582273c9d6b382b381c5deb11baff5f48fd9b8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION C(b): which of the tests `ready_for_a_run` asks can end SKIPPED?

`rules()` reads only pytest's exit code, and pytest ends 0 when every test asked
PASSED OR WAS SKIPPED. So a rule whose test skips is counted as "in order". This
reads each test named in RULES and RULES_FOR_1_SCRIPT (ast, nothing is executed
and no pytest runs) and prints every way it can skip or be expected to fail:
in its own body, in a decorator, in a fixture it asks for (same file or
conftest.py), in a function of the same file that it calls, or by a module-wide
`pytestmark`.

    python3 -B qc_which_rules_can_skip.py [REPO]
"""
import ast
import importlib.util
import pathlib
import sys

REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else __file__).resolve()
if REPO.is_file():
    REPO = REPO.parents[4]
spec = importlib.util.spec_from_file_location(
    "ready", REPO / "scripts" / "ready_for_a_run_2026-12-23.py")
ready = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ready)

WORDS = ("skip", "xfail", "importorskip")


def mentions(node):
    """(line, text) of every call or attribute in `node` that skips or expects failure."""
    out = []
    for n in ast.walk(node):
        name = None
        if isinstance(n, ast.Attribute) and n.attr in ("skip", "skipif", "xfail", "importorskip"):
            name = n.attr
        elif isinstance(n, ast.Name) and n.id in ("skip", "skipif", "xfail", "importorskip"):
            name = n.id
        if name:
            out.append((n.lineno, name))
    return sorted(set(out))


conftest = ast.parse((REPO / "bench/tests/conftest.py").read_text(encoding="utf-8"))
conf_funcs = {n.name: n for n in ast.walk(conftest) if isinstance(n, ast.FunctionDef)}

rows, can = [], 0
for asked in (*ready.RULES, *ready.RULES_FOR_1_SCRIPT):
    path, *names = asked.split("::")
    tree = ast.parse((REPO / path).read_text(encoding="utf-8"))
    funcs = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    nodes, chain = tree.body, []
    for name in names:
        here = [n for n in nodes if getattr(n, "name", None) == name]
        if not here:
            chain = None
            break
        chain.append(here[0])
        nodes = getattr(here[0], "body", [])
    if chain is None:
        rows.append((asked, ["NOT FOUND"]))
        continue
    why = []
    test = chain[-1]
    for line, word in mentions(test):
        why.append(f"own body or decorator, line {line}: {word}")
    for cls in chain[:-1]:
        for dec in cls.decorator_list:
            for line, word in mentions(dec):
                why.append(f"class decorator, line {line}: {word}")
    for n in tree.body:                                   # module-wide mark
        if isinstance(n, ast.Assign) and any(
                getattr(t, "id", "") == "pytestmark" for t in n.targets):
            for line, word in mentions(n):
                why.append(f"pytestmark, line {line}: {word}")
    # fixtures it asks for, and same-file functions it calls (1 step, then their callees)
    seen, todo = set(), [a.arg for a in test.args.args if a.arg != "self"]
    todo += [n.func.id for n in ast.walk(test)
             if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
    todo += [n.func.attr for n in ast.walk(test)
             if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and isinstance(n.func.value, ast.Name) and n.func.value.id in ("self", "cls")]
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        for where, table in (("same file", funcs), ("conftest.py", conf_funcs)):
            f = table.get(name)
            if f is None:
                continue
            for line, word in mentions(f):
                why.append(f"{where} `{name}`, line {line}: {word}")
            todo += [n.func.id for n in ast.walk(f)
                     if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
            todo += [a.arg for a in f.args.args if a.arg not in ("self", "request")]
    rows.append((asked, why))
    can += bool(why)

for asked, why in rows:
    if why:
        print(asked.replace("bench/tests/test_", ""))
        for w in why:
            print("     ", w)
n = len(rows)
print(f"\n{can} of {n} tests that the step before a run asks have a way to end "
      f"SKIPPED or XFAIL; the other {n - can} can only pass or fail.")
