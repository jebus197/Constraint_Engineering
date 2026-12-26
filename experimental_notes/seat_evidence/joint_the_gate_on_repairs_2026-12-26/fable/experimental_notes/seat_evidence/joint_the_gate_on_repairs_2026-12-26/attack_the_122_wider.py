# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4f9e23097b14064ab3f7d9276c334bfbdc15173cd5205df76ec7d4da49a46418
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""2nd attack on "at least 122 of 1,138": WHY is each of the other 1,016 not counted,
and is there one among them with no path that says no?  The note's script is imported.
A test has a way to say no when some path ends quietly without the word: the word under
a condition, an exit, the text NOT FALSIFIED. Here every such way is looked for; a test
with NONE of them, whose word is printed in a place the note's rule does not follow
(a `try`, a loop, both branches of an `if`, a function reached otherwise), is printed.

usage: python3 -B attack_the_122_wider.py <tree>
"""
import ast, collections, contextlib, importlib.util, io, pathlib, re, sys, warnings
warnings.simplefilter("ignore")
TREE = pathlib.Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
src = TREE / "experimental_notes/evidence/the_orchestrator_run_2026-12-26/tests_that_can_only_confirm.py"
spec = importlib.util.spec_from_file_location("only_yes", src)
m = importlib.util.module_from_spec(spec)
argv, sys.argv = sys.argv, [str(src)]
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(m)
sys.argv = argv
counted = {(x["falsifier_code"], x.get("description")) for _, _, x, _ in m.hits}
NOTW = re.compile(r"NOT[\s_-]?FALSIFIED", re.I)

def is_word_print(n):
    return isinstance(n, ast.Call) and getattr(n.func, "id", "") == "print" and any(
        isinstance(c, ast.Constant) and isinstance(c.value, str) and m.WORD.search(c.value) for c in ast.walk(n))

def always(stmts, functions, depth=0):
    """True when EVERY path through `stmts` that does not raise prints the word.
    Wider than the note's rule: follows `try` (body, or `finally`), an `if` whose 2
    branches both do it, a `for`/`while` is NOT followed (it may run 0 times)."""
    for s in stmts:
        if isinstance(s, ast.Expr) and is_word_print(s.value) and not any(
                isinstance(x, (ast.IfExp, ast.BoolOp)) for x in ast.walk(s.value)):
            return True
        if isinstance(s, ast.With) and always(s.body, functions, depth):
            return True
        if isinstance(s, ast.If):
            if s.orelse and always(s.body, functions, depth) and always(s.orelse, functions, depth):
                return True
            if (isinstance(s.test, ast.Compare) and getattr(s.test.left, "id", "") == "__name__"
                    and always(s.body, functions, depth)):
                return True
        if isinstance(s, ast.Try):
            if always(s.finalbody, functions, depth):
                return True
            # body prints it, and every handler either prints it too or re-raises
            if always(s.body + s.orelse, functions, depth) and all(
                    always(h.body, functions, depth) or any(isinstance(x, ast.Raise) for x in h.body)
                    for h in s.handlers):
                return True
        call = s.value if isinstance(s, ast.Expr) else None
        if isinstance(call, ast.Call) and getattr(call.func, "id", "") in functions and depth < 3:
            f = functions[call.func.id]
            if not any(isinstance(x, ast.Return) for x in ast.walk(f)) and always(f.body, functions, depth + 1):
                return True
        if isinstance(s, (ast.Return,)):
            return False
    return False

why = collections.Counter()
found = []
for code, desc in m.seen:
    if (code, desc) in counted:
        continue
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        why["does not parse"] += 1
        continue
    if not any(is_word_print(n) for n in ast.walk(tree)):
        why["prints the word nowhere (it fails an assertion, or raises)"] += 1
        continue
    if NOTW.search(code):
        why["holds the text NOT FALSIFIED"] += 1
        continue
    exits = any(isinstance(n, ast.Call) and (getattr(n.func, "id", "") in ("exit", "quit")
                or getattr(n.func, "attr", "") in ("exit", "_exit")) for n in ast.walk(tree))
    if exits:
        why["has an exit call"] += 1
        continue
    if any(isinstance(n, ast.Raise) and "AssertionError" not in ast.unparse(n) for n in ast.walk(tree)):
        why["raises another error by itself"] += 1
        continue
    functions = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}
    if always(tree.body, functions):
        asserts = [n for n in ast.walk(tree) if isinstance(n, ast.Assert)]
        if asserts:
            why["WORD ON EVERY QUIET PATH, with an assertion: NOT COUNTED"] += 1
            found.append((desc, code))
        else:
            why["word on every quiet path, no assertion at all"] += 1
        continue
    why["the word stands under a condition (a way to say no)"] += 1
print("the 1,016 tests that are not counted, by the first reason that applies:")
for k, v in why.most_common():
    print(f"   {v:5}  {k}")
print(f"   {sum(why.values()):5}  together")
for desc, code in found[:6]:
    print("\n--- NOT COUNTED:", (desc or "")[:90].replace("\n", " "))
    print("\n".join("    " + l[:120] for l in code.splitlines()[-16:]))
