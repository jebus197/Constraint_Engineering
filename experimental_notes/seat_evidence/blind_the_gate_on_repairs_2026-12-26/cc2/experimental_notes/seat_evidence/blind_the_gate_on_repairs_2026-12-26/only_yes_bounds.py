# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8b96a70caefc1db666b2b601071b786653e4ff89c95b08049518aefa37e2a850
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Does the static rule of tests_that_can_only_confirm.py count exactly the tests that cannot say no?

    python3 -B only_yes_bounds.py            from the repository root

It imports the analysis's own rule (only_confirms) and the checker's own reader (_read_verdict), and looks for
  A. tests the rule COUNTS that CAN say no: the FALSIFIED print goes somewhere the checker does not read (a `file=`
     keyword), so on a clean exit the checker says REFUTED;
  B. tests the rule does NOT count that CANNOT say no: a FALSIFIED print reached on every path that does not raise --
     in a `with` block, under `if __name__ == "__main__"`, or in a top-level function called at top level with no
     `return` before the print -- with no exit, no other raise and no NOT FALSIFIED text.
It changes nothing.
"""
import ast
import collections
import contextlib
import io
import json
import pathlib
import re
import sys

ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experimental_notes/evidence/the_orchestrator_run_2026-12-26"))
sys.argv = [sys.argv[0]]
with contextlib.redirect_stdout(io.StringIO()):
    import tests_that_can_only_confirm as T  # noqa: E402  (its parts 1 and 3 run silently; no COPY given)
from bench.falsifier_verify import _read_verdict  # noqa: E402

NAME = "orchestrator_sim_20261225T234012Z"


def is_call_stmt(st, funcs):
    return (isinstance(st, ast.Expr) and isinstance(st.value, ast.Call)
            and getattr(st.value.func, "id", "") in funcs)


def straight(body, funcs, depth=0):
    """Statements run on every path through `body` that does not raise: into `with`, the main guard, and the body of
    a top-level function called as a bare statement, up to the first statement holding a `return`."""
    for st in body:
        yield st
        if isinstance(st, ast.With):
            yield from straight(st.body, funcs, depth)
        elif (isinstance(st, ast.If) and isinstance(st.test, ast.Compare)
              and getattr(st.test.left, "id", "") == "__name__" and not st.orelse):
            yield from straight(st.body, funcs, depth)
        elif is_call_stmt(st, funcs) and depth < 3:
            for inner in straight(funcs[st.value.func.id].body, funcs, depth + 1):
                if any(isinstance(n, ast.Return) for n in ast.walk(inner)):
                    break
                yield inner


def cannot_say_no(code):
    """True when a FALSIFIED print to stdout is reached on every non-raising path, by the wider reading above."""
    if re.search(r"NOT[\s_-]?FALSIFIED", code, re.I):
        return False
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return False
    for n in ast.walk(tree):
        if isinstance(n, ast.Raise) and "AssertionError" not in ast.unparse(n):
            return False
        if isinstance(n, ast.Call) and (getattr(n.func, "id", "") in ("exit", "quit")
                                        or getattr(n.func, "attr", "") in ("exit", "_exit")):
            return False
    funcs = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}
    return any(T.says_word(st) and not any(k.arg == "file" for k in st.value.keywords)
               for st in straight(tree.body, funcs))


def file_word(code):
    """The rule counts it, but its top-level FALSIFIED print carries a file= keyword."""
    tree = ast.parse(code)
    return [ast.unparse(n) for n in tree.body if T.says_word(n) and any(k.arg == "file" for k in n.value.keywords)]


seen, counted, wider, file_hits, total = set(), [], [], [], 0
for rep in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
    if "harvest" in str(rep):
        continue
    try:
        d = json.loads(rep.read_text(errors="replace"))
    except ValueError:
        continue
    reg = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
    for i, x in reg.items() if isinstance(reg, dict) else []:
        if not isinstance(x, dict) or not (x.get("falsifier_code") or "").strip():
            continue
        key = (x["falsifier_code"], x.get("description"))
        if key in seen:
            continue
        seen.add(key); total += 1
        code = x["falsifier_code"]
        if T.only_confirms(code):
            counted.append((rep.parent.name, i))
            s = file_word(code)
            if s:
                file_hits.append((rep.parent.name, i, s, x.get("falsifier_verdict")))
        elif cannot_say_no(code):
            wider.append((rep.parent.name, i, x.get("falsifier_verdict")))

print("total tests", total, "| counted by the analysis's rule", len(counted))
print("A. counted, but the FALSIFIED print carries file=:", len(file_hits))
for h in file_hits[:5]:
    print("   ", h[0], h[1], h[2][0][:110], "| stored verdict", h[3])
print("   the checker when the word goes to stderr and the exit is clean:", _read_verdict("", "FALSIFIED: x\n", 0))
print("B. not counted, but a FALSIFIED print is reached on every non-raising path:", len(wider))
print("   by run:", dict(collections.Counter(r for r, _, _ in wider).most_common()))
print("   stored verdicts:", dict(collections.Counter(str(v) for *_, v in wider)))
print("   in the orchestrator run:", [i for r, i, _ in wider if r == NAME])
for r, i, _ in wider[:6]:
    print("   e.g.", r, i)
