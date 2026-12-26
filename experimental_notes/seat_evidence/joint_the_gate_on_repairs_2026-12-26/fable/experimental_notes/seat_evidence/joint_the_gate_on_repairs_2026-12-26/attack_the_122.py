# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d07444958349ddfb497f542492a70c97cdc734905bdd0d3e79daeada44b8e6bd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION B 3: "At least 122 of the archive's 1,138 tests". Attack from both sides.

The note's own script is IMPORTED (its functions and its walk of the archive are
used as they are); nothing of it is retyped. Side 1 looks among the 122 counted
for a path that can say no. Side 2 looks among the 1,016 not counted for a test
that has no such path.

usage: python3 -B attack_the_122.py <tree> [--show]
"""
import ast, contextlib, importlib.util, io, pathlib, re, sys
TREE = pathlib.Path(sys.argv[1]).resolve()
SHOW = "--show" in sys.argv
sys.dont_write_bytecode = True
src = TREE / "experimental_notes/evidence/the_orchestrator_run_2026-12-26/tests_that_can_only_confirm.py"
spec = importlib.util.spec_from_file_location("only_yes", src)
m = importlib.util.module_from_spec(spec)
argv, sys.argv = sys.argv, [str(src)]
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    spec.loader.exec_module(m)
sys.argv = argv
print("the note's script, rerun:", [l for l in buf.getvalue().splitlines() if l.startswith("3.")][0][:120])
counted = {(x["falsifier_code"], x.get("description")) for _, _, x, _ in m.hits}
where = {(x["falsifier_code"], x.get("description")): (run, i) for run, i, x, _ in m.hits}
print("counted:", len(counted), "| all:", m.total, "| not counted:", m.total - len(counted))

WORD = m.WORD
NOTW = re.compile(r"NOT[\s_-]?FALSIFIED", re.I)

# ---------------------------------------------------------------- side 1
def word_prints(tree):
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "print" and any(
                isinstance(c, ast.Constant) and isinstance(c.value, str) and WORD.search(c.value) for c in ast.walk(n)):
            yield n

side1 = []
for code, desc in counted:
    tree = ast.parse(code)
    why = []
    for p in word_prints(tree):
        if any(k.arg == "file" for k in p.keywords):
            why.append("the word goes to a file= target")
        # something variable is printed BEFORE the word in the same call
        first = p.args[0] if p.args else None
        if isinstance(first, ast.JoinedStr):
            seen_value = False
            for part in first.values:
                if isinstance(part, ast.FormattedValue):
                    seen_value = True
                elif isinstance(part, ast.Constant) and WORD.search(str(part.value)):
                    if seen_value and not WORD.search(str(part.value)).start():
                        why.append("a value is printed directly before the word (f-string)")
                    break
        if isinstance(first, ast.BinOp) and not (isinstance(first.left, ast.Constant)):
            why.append("something is joined in front of the word")
        if len(p.args) > 1 and not isinstance(p.args[0], (ast.Constant, ast.JoinedStr)):
            why.append("a value is printed before the word (1st argument)")
    for n in ast.walk(tree):
        if isinstance(n, ast.With) and re.search(r"suppress|raises|redirect_stdout", ast.unparse(n.items[0].context_expr)):
            if any(True for _ in word_prints(n)) or re.search(r"suppress|raises", ast.unparse(n.items[0].context_expr)):
                why.append("a `with` that swallows or redirects: " + ast.unparse(n.items[0].context_expr)[:50])
        if isinstance(n, (ast.Assign, ast.FunctionDef)) and "print" in (
                [t.id for t in getattr(n, "targets", []) if isinstance(t, ast.Name)] + [getattr(n, "name", "")]):
            why.append("`print` is bound anew")
    if any(isinstance(c, ast.Constant) and isinstance(c.value, str) and re.fullmatch(r"\s*NOT\s*", c.value, re.I)
           for c in ast.walk(tree)):
        why.append("holds the text NOT by itself")
    if why:
        side1.append((where[(code, desc)], sorted(set(why)), code))
print(f"\nSIDE 1. counted tests with a mark that could give them a way to say no: {len(side1)}")
for (run, i), why, code in sorted(side1, key=lambda t: t[0]):
    print(f"   {run} {i}: {why}")

# the 7 of form (b): is the assertion of the other branch one that MUST fail?
print("\n   form (b), the branch that is said to fail an assertion:")
must, may = 0, []
for run, i, x, _ in m.hits:
    code = x["falsifier_code"]
    if m.only_confirms(code):
        continue
    tree = ast.parse(code)
    for n in tree.body:
        if isinstance(n, ast.If) and n.orelse:
            for a, b in ((n.body, n.orelse), (n.orelse, n.body)):
                has_word = any(True for s in a for _ in word_prints(s))
                other_word = any(True for s in b for _ in word_prints(s))
                if has_word and not other_word:
                    # does EVERY path of b raise AssertionError?  (last statement is assert False / raise AssertionError,
                    # or an assert of the negation is not decidable here: printed for reading)
                    last = b[-1]
                    sure = (isinstance(last, ast.Raise) or
                            (isinstance(last, ast.Assert) and isinstance(last.test, ast.Constant) and not last.test.value))
                    must += sure
                    if not sure:
                        may.append((run, i, ast.unparse(n.test)[:60], [ast.unparse(s)[:110] for s in b]))
print(f"   the other branch ends with `raise` or `assert False`: {must} | otherwise: {len(may)}")
for run, i, test, b in may:
    print(f"   {run} {i}: if {test} ... other branch: {b}")

# ---------------------------------------------------------------- side 2
def unconditional_word(node):
    """A print whose word-holding text is not itself inside a choice (IfExp, BoolOp) or an index."""
    if not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and getattr(node.value.func, "id", "") == "print"):
        return False
    chosen = set()
    for n in ast.walk(node.value):
        if isinstance(n, (ast.IfExp, ast.BoolOp, ast.Subscript)):
            chosen |= {id(c) for c in ast.walk(n)}
    return any(isinstance(c, ast.Constant) and isinstance(c.value, str) and WORD.search(c.value) and id(c) not in chosen
               for c in ast.walk(node.value))

def has_assert_before(tree, line):
    return any(isinstance(n, ast.Assert) and n.lineno < line and not m._only_availability(n.test)
               and not m.SURROUNDINGS.search(ast.unparse(n.msg) if n.msg else "") for n in ast.walk(tree))

side2 = {"an index or a choice elsewhere in the same print": [], "the only exit call is sys.exit(main()) or stands after the word": [],
         "the text NOT FALSIFIED stands only in a comment or docstring": []}
for code, desc in m.seen:
    if (code, desc) in counted:
        continue
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        continue
    functions = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}
    run_always = list(m.always_run(tree.body, functions))
    lines = [n.lineno for n in run_always if unconditional_word(n)]
    raises_other = any(isinstance(n, ast.Raise) and "AssertionError" not in ast.unparse(n) for n in ast.walk(tree))
    exits = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and (
        getattr(n.func, "id", "") in ("exit", "quit") or getattr(n.func, "attr", "") in ("exit", "_exit"))]
    strings = " ".join(c.value for c in ast.walk(tree) if isinstance(c, ast.Constant) and isinstance(c.value, str))
    docs = {ast.get_docstring(n) or "" for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef))}
    live = strings
    for d in docs:
        live = live.replace(d, "") if d else live
    says_not_live = bool(NOTW.search(live))
    if not lines or raises_other or not has_assert_before(tree, max(lines)):
        continue
    plain = [n.lineno for n in run_always if m.says_word(n)]
    if not exits and not NOTW.search(code) and not plain:
        side2["an index or a choice elsewhere in the same print"].append((desc, code))
    elif exits and not NOTW.search(code) and all(e.lineno >= max(lines) for e in exits) and all(
            getattr(e.func, "attr", "") == "exit" for e in exits):
        side2["the only exit call is sys.exit(main()) or stands after the word"].append((desc, code))
    elif NOTW.search(code) and not says_not_live and not exits:
        side2["the text NOT FALSIFIED stands only in a comment or docstring"].append((desc, code))
print("\nSIDE 2. not counted, yet the word is printed on every path that does not raise, after an assertion:")
tot = 0
for k, v in side2.items():
    print(f"   {k}: {len(v)}")
    tot += len(v)
print(f"   together: {tot}")
if SHOW:
    for k, v in side2.items():
        for desc, code in v[:2]:
            print("\n---", k, "|", (desc or "")[:80])
            print("\n".join(code.splitlines()[-14:]))
