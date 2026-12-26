"""Tests that can only say that the fault is there.

    python3 -B tests_that_can_only_confirm.py [COPY]      from any folder; it finds the project above itself

The checker of the harness (bench/falsifier_verify.py, _read_verdict) counts a finding as proven when its test prints
FALSIFIED or when an assertion fails. A test that asserts something first and then prints FALSIFIED under no condition is
read as proof either way: when the assertion holds the word is printed, and when it does not hold that counts as well.
So does one that prints the word in 1 branch and fails an assertion
in the other. Part 1 shows this on the checker's own reader. Part 2, with COPY = a copy of the project, runs such tests of the
orchestrator run on the reviewed file as it was given and on the same file with their fault repaired by hand. Part 3
counts them by their form in every archived run. The project itself is not changed.
The form (a): FALSIFIED is printed under no condition, at the outer level or in a `with` block, under the main guard or
in a function that the test calls there (these 3 after a check by the reviewer cc2, whose reading of the paths is used),
and an assertion stands before it. The form (b), after a check by the reviewer fable: an `if` at the outer level prints
the word in 1 branch and fails an assertion in the other. In both the assertion is not one that the checker takes for a
check of the surroundings, and nothing in the test ends it early, says NOT FALSIFIED, or raises another error by itself,
so that no path of it can say that the fault is absent. It can still end without a verdict, when the repaired program
itself raises an error: part 2 shows this for C0007. All this is on the safe side: a test with a path that could say no
is left out even if the path is never taken.
"""
import ast
import collections
import json
import os
import pathlib
import re
import subprocess
import sys

import mpmath as mp
from scipy.stats import binomtest

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
NAME = "orchestrator_sim_20261225T234012Z"
ROOT = next((p for p in [HERE, *HERE.parents] if (p / "bench/logs" / NAME).is_dir()), pathlib.Path.cwd())
sys.path.insert(0, str(ROOT))
from bench.falsifier_verify import _only_availability, _read_verdict  # noqa: E402

WORD = re.compile(r"(?<![A-Z_])FALSIFIED\b")
SURROUNDINGS = re.compile(r"\b(setup|precondition|guard)\b", re.I)
ABSENT = re.compile(r"absent|not present|not demonstrated|not reproduc|no defect|fixed", re.I)


def says_word(node):
    """A print of the word at the outer level, with nothing inside it that chooses between 2 texts."""
    if not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and getattr(node.value.func, "id", "") == "print"):
        return False
    inside = list(ast.walk(node.value))
    if any(isinstance(n, (ast.IfExp, ast.BoolOp, ast.Subscript)) for n in inside):
        return False
    return any(isinstance(n, ast.Constant) and isinstance(n.value, str) and WORD.search(n.value) for n in inside)


def always_run(body, functions, depth=0):
    """The statements that run on every path that does not raise."""
    for s in body:
        yield s
        if isinstance(s, ast.With):
            yield from always_run(s.body, functions, depth)
        elif isinstance(s, ast.If) and isinstance(s.test, ast.Compare) and getattr(s.test.left, "id", "") == "__name__" and not s.orelse:
            yield from always_run(s.body, functions, depth)
        elif (isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and getattr(s.value.func, "id", "") in functions and depth < 3):
            for inner in always_run(functions[s.value.func.id].body, functions, depth + 1):
                if any(isinstance(n, ast.Return) for n in ast.walk(inner)):
                    break
                yield inner


def only_confirms(code, inside=True):
    """The messages of the assertions that count as proof when they fail, or None if the test has a way to say no."""
    if re.search(r"NOT[\s_-]?FALSIFIED", code, re.I):
        return None
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return None
    functions = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}
    last = [n.lineno for n in (always_run(tree.body, functions) if inside else tree.body) if says_word(n)]
    if not last:
        return None
    for n in ast.walk(tree):
        if isinstance(n, ast.Raise) and "AssertionError" not in ast.unparse(n):
            return None
        if isinstance(n, ast.Call) and (getattr(n.func, "id", "") in ("exit", "quit") or getattr(n.func, "attr", "") in ("exit", "_exit")):
            return None
    out = [ast.unparse(n.msg) if n.msg else "" for n in ast.walk(tree) if isinstance(n, ast.Assert) and n.lineno < max(last)
           and not _only_availability(n.test) and not SURROUNDINGS.search(ast.unparse(n.msg) if n.msg else "")]
    out += [ast.unparse(n.exc) for n in ast.walk(tree) if isinstance(n, ast.Raise) and n.exc and n.lineno < max(last)]
    return out or None


def either_way(code):
    """The form (b): the messages of the branch that fails an assertion where the other one prints the word, or None."""
    if re.search(r"NOT[\s_-]?FALSIFIED", code, re.I):
        return None
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return None
    for n in ast.walk(tree):
        if isinstance(n, ast.Raise) and "AssertionError" not in ast.unparse(n):
            return None
        if isinstance(n, ast.Call) and (getattr(n.func, "id", "") in ("exit", "quit") or getattr(n.func, "attr", "") in ("exit", "_exit")):
            return None

    def word(branch):
        return any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "print" and any(
            isinstance(c, ast.Constant) and isinstance(c.value, str) and WORD.search(c.value) for c in ast.walk(n))
            for s in branch for n in ast.walk(s))

    def fails(branch):
        out = [ast.unparse(n.msg) if n.msg else "" for s in branch for n in ast.walk(s) if isinstance(n, ast.Assert) and not _only_availability(n.test)]
        out += [ast.unparse(n.exc) for s in branch for n in ast.walk(s) if isinstance(n, ast.Raise) and n.exc]
        return [m for m in out if not SURROUNDINGS.search(m)]

    for n in tree.body:
        if isinstance(n, ast.If) and n.orelse:
            for x, y in ((n.body, n.orelse), (n.orelse, n.body)):
                if word(x) and not word(y) and fails(y):
                    return fails(y)
    return None


def cannot_say_no(code):
    return only_confirms(code) or either_way(code)


def share(k, n):
    """k of n with its Wilson interval at 95 per cent; SciPy and mpmath."""
    a = binomtest(k, n).proportion_ci(method="wilson"); z = mp.sqrt(2) * mp.erfinv(mp.mpf("0.95")); p = mp.mpf(k) / n
    m = (p + z**2 / (2 * n)) / (1 + z**2 / n); h = z / (1 + z**2 / n) * mp.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    assert abs(a.low - float(m - h)) < 1e-9 and abs(a.high - float(m + h)) < 1e-9
    return f"{k} of {n} = {k / n:.3f}, Wilson [{a.low:.3f}, {a.high:.3f}]"


print("1. THE CHECKER'S READER: the word is printed ->", _read_verdict("FALSIFIED\n", "", 0),
      "| the assertion fails with the message 'defect absent' ->", _read_verdict("", "AssertionError: defect absent", 1))
entries = json.loads((ROOT / "bench/logs" / NAME / "b20_memory_report.json").read_text())["registry"]["entries"]
found = {i: cannot_say_no(x.get("falsifier_code") or "") for i, x in entries.items()}
found = {i: m for i, m in found.items() if m}
print("2. THE ORCHESTRATOR RUN: such tests by their form:", {i: m for i, m in sorted(found.items())})
settled = [i for i, x in entries.items() if i not in ("C0048", "C0049")]                     # the 2 declarations are no findings
print("   settled by a test that can also say no:", share(len(settled) - len(found), len(settled)))
if len(sys.argv) > 1:
    copy = pathlib.Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(HERE))
    sys.argv = [sys.argv[0], str(ROOT / "bench/logs" / NAME), str(copy)]
    from recheck_findings import ALONE, TARGET, fv, here  # noqa: E402
    sys.path[:0] = [str(copy / "bench"), str(copy)]
    from endocrine import _apply_fix_to_source  # noqa: E402

    file = copy / TARGET; given = file.read_text()

    def change(text, *pairs):
        for old, new in pairs:
            assert text.count(old) == 1, (text.count(old), old)
            text = text.replace(old, new)
        return text

    checked = change(given, ("self.drift_threshold = drift_threshold", "self.drift_threshold = drift_threshold if drift_threshold > 0 else 2.0"))
    slack = change(given, ("ds.cusum_pos + residual)", "ds.cusum_pos + residual - 0.1)"), ("ds.cusum_neg + residual)", "ds.cusum_neg + residual + 0.1)"))
    own = _apply_fix_to_source(given, entries["C0007"]["proposed_fix"])                     # the harness's own function puts it in
    REPAIRED = {"C0007": [("repaired by hand: another value is taken without a word", checked), ("repaired as the run proposed: the value is refused", own)],
                "C0008": [("repaired by hand: the sums have a slack of 0.1", slack)], "C0011": [("repaired by hand: the sums have a slack of 0.1", slack)],
                "C0016": [("with the same slack; a test that can say no, for comparison", slack)]}
    try:
        for i, changed in REPAIRED.items():
            for name, text in [("as given", given), *changed]:
                file.write_text(text); (ALONE / "_memory.py").write_text(text); code = here(entries[i]["falsifier_code"])
                r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, cwd=ALONE, timeout=300,
                                   env={**os.environ, "PYTHONPATH": str(copy)})
                last = ((r.stderr.strip() if r.returncode else r.stdout.strip()).splitlines() or ["(nothing)"])[-1]
                print(f"   {i} on the file {name}: the test ends with {last[:90]!r} | the harness's checker says",
                      fv.reverify_falsifier(code, repo_root=str(copy), cwd=str(copy)))
    finally:
        file.write_text(given); (ALONE / "_memory.py").write_text(given)
    print("   the file of the copy is as it was:", file.read_text() == given)

seen, total, hits, runs = set(), 0, [], collections.Counter()
for rep in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
    if "harvest" in str(rep):
        continue
    try:
        d = json.loads(rep.read_text(errors="replace"))
    except ValueError:
        continue
    register = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
    for i, x in register.items() if isinstance(register, dict) else []:
        if not isinstance(x, dict) or not (x.get("falsifier_code") or "").strip():
            continue
        key = (x["falsifier_code"], x.get("description"))
        if key in seen:
            continue
        seen.add(key); total += 1; m = cannot_say_no(x["falsifier_code"])
        if m:
            hits.append((rep.parent.name, i, x, m)); runs[rep.parent.name] += 1
outer = sum(bool(only_confirms(x["falsifier_code"], inside=False)) for _, _, x, _ in hits)
forked = sum(not only_confirms(x["falsifier_code"]) for _, _, x, _ in hits)
print("3. EVERY ARCHIVED RUN, the same finding with the same test once:", share(len(hits), total), "in", len(runs), "runs")
print("   form (a), the word at the outer level:", outer, "| form (a), in a block or a function:", len(hits) - outer - forked, "| form (b), 1 branch each:", forked)
print("   the verdicts of these tests:", dict(collections.Counter(str(x.get("falsifier_verdict")) for _, _, x, _ in hits)),
      "| of severity 0.7 and more:", sum(float(x.get("severity") or 0) >= 0.7 for _, _, x, _ in hits),
      "| with an assertion whose message says that the fault is absent:", sum(any(ABSENT.search(t) for t in m) for *_, m in hits))
print("   by run:", dict(runs.most_common()))
