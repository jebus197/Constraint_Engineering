# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0cc445aef2a0fd6ef2500044aad46060fec5719493e63bd34a100ba1a488c49d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B item 3: attack 'at least 122 of the archive's 1,138 tests' with the note's own code.
Imports the evidence script's functions (it prints its parts 1-3 on import; we discard that) and walks
the same 1,138 tests. Looks for (1) a counted test with a path to REFUTED and (2) an uncounted test
that cannot say no. Usage: python3 -B b_attack_the_122.py REPO"""
import ast, io, contextlib, importlib.util, json, pathlib, re, sys, collections
REPO = pathlib.Path(sys.argv[1]).resolve()
EV = REPO / "experimental_notes/evidence/the_orchestrator_run_2026-12-26/tests_that_can_only_confirm.py"
sys.path[:0] = [str(REPO), str(REPO / "bench")]
spec = importlib.util.spec_from_file_location("only", EV)
E = importlib.util.module_from_spec(spec)
SHOW = "--show" in sys.argv[2:]
sys.argv = [sys.argv[0]]  # no COPY: parts 1 and 3 only
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(E)
hits = {(r, i): x for r, i, x, _ in E.hits}
print("counted by the note's rule:", len(hits), "of", E.total)

SAFE_CM = re.compile(r"^(open|io\.open|tempfile\.\w+|mock\.patch|patch|unittest\.mock\.patch|warnings\.catch_warnings|"
                     r"np\.errstate|numpy\.errstate|threading\.Lock|lock|pathlib\.Path|os\.fdopen|gzip\.open|"
                     r"contextlib\.redirect_stderr|redirect_stderr|sqlite3\.connect|decimal\.localcontext|localcontext)\b")
# (1a) form (a) through a with-block whose manager may swallow an exception or capture stdout
swallow = []
for (r, i), x in hits.items():
    t = ast.parse(x["falsifier_code"])
    fns = {f.name: f for f in t.body if isinstance(f, ast.FunctionDef)}
    for s in E.always_run(t.body, fns):
        if isinstance(s, ast.With):
            for it in s.items:
                cm = ast.unparse(it.context_expr)
                if not SAFE_CM.match(cm) and any(E.says_word(n) for n in E.always_run(s.body, fns)):
                    swallow.append((r, i, cm))
print("(1a) counted, word printed inside a with-block of an unknown manager:", swallow)

# (1b) form (b): does the failing branch fail on EVERY path? Not if its assertion can hold.
def branch_always_fails(branch, test):
    for s in branch:
        if isinstance(s, ast.Raise) and s.exc is not None and "AssertionError" in ast.unparse(s.exc):
            return True
        if isinstance(s, ast.Assert):
            c = ast.unparse(s.test)
            if c in ("False", "0", "None") or c == ast.unparse(test):   # implied false by the branch
                return True
    return False
formb = []
for (r, i), x in hits.items():
    code = x["falsifier_code"]
    if E.only_confirms(code):
        continue
    t = ast.parse(code)
    # re-derive the branch pair as either_way does
    for n in t.body:
        if isinstance(n, ast.If) and n.orelse:
            def word(b): return any(isinstance(m, ast.Call) and getattr(m.func, "id", "") == "print" and any(
                isinstance(c, ast.Constant) and isinstance(c.value, str) and E.WORD.search(c.value) for c in ast.walk(m)) for s in b for m in ast.walk(s))
            for a, b in ((n.body, n.orelse), (n.orelse, n.body)):
                if word(a) and not word(b):
                    formb.append((r, i, ast.unparse(n.test)[:70], [ast.unparse(s)[:90] for s in b][:3], branch_always_fails(b, n.test)))
print("(1b) form (b) tests:", len(formb))
for f in formb:
    print("    ", f[0][:40], f[1], "| if", f[2], "| other branch:", f[3], "| always fails:", f[4])

# (2) uncounted, word printed unconditionally on every non-raising path, no exit / NOT FALSIFIED / other raise
def plain_word(node):
    if not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and getattr(node.value.func, "id", "") == "print"):
        return False
    if any(k.arg == "file" for k in node.value.keywords):
        return False
    first = node.value.args[0] if node.value.args else None
    lits = [first] if isinstance(first, ast.Constant) else (first.values if isinstance(first, ast.JoinedStr) else [])
    return any(isinstance(c, ast.Constant) and isinstance(c.value, str) and E.WORD.search(c.value) for c in lits)
missed = collections.Counter(); examples = {}
for rep in sorted((REPO / "bench/logs").glob("*/*_report.json")):
    if "harvest" in str(rep): continue
    try: d = json.loads(rep.read_text(errors="replace"))
    except ValueError: continue
    reg = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
    for i, x in (reg.items() if isinstance(reg, dict) else []):
        code = (x.get("falsifier_code") or "") if isinstance(x, dict) else ""
        if not code.strip() or (rep.parent.name, i) in hits: continue
        if re.search(r"NOT[\s_-]?FALSIFIED", code, re.I): continue
        try: t = ast.parse(code)
        except (SyntaxError, ValueError): continue
        if any((isinstance(n, ast.Raise) and "AssertionError" not in ast.unparse(n)) or (isinstance(n, ast.Call) and (
                getattr(n.func, "id", "") in ("exit", "quit") or getattr(n.func, "attr", "") in ("exit", "_exit"))) for n in ast.walk(t)):
            continue
        fns = {f.name: f for f in t.body if isinstance(f, ast.FunctionDef)}
        run = list(E.always_run(t.body, fns))
        if any(plain_word(s) for s in run):
            why = "no assertion before it" if not any(isinstance(n, ast.Assert) for n in ast.walk(t)) else \
                  ("a subscript/choice inside the print" if not any(E.says_word(s) for s in run) else "other")
            missed[why] += 1; examples.setdefault(why, (rep.parent.name, i, x.get("falsifier_verdict"),
                [ast.unparse(s)[:100] for s in run if plain_word(s)][:1]))
print("(2) not counted, word printed on every path that does not raise:", dict(missed))
for k, v in examples.items(): print("    e.g.", k, "->", v)

# show the 6: why the note's rule leaves each out
if SHOW:
    for rep in sorted((REPO / "bench/logs").glob("*/*_report.json")):
        if "harvest" in str(rep): continue
        try: d = json.loads(rep.read_text(errors="replace"))
        except ValueError: continue
        reg = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
        for i, x in (reg.items() if isinstance(reg, dict) else []):
            code = (x.get("falsifier_code") or "") if isinstance(x, dict) else ""
            if not code.strip() or (rep.parent.name, i) in hits or re.search(r"NOT[\s_-]?FALSIFIED", code, re.I): continue
            try: t = ast.parse(code)
            except (SyntaxError, ValueError): continue
            if any((isinstance(n, ast.Raise) and "AssertionError" not in ast.unparse(n)) or (isinstance(n, ast.Call) and (
                    getattr(n.func, "id", "") in ("exit", "quit") or getattr(n.func, "attr", "") in ("exit", "_exit"))) for n in ast.walk(t)):
                continue
            fns = {f.name: f for f in t.body if isinstance(f, ast.FunctionDef)}
            run = list(E.always_run(t.body, fns))
            words = [s.lineno for s in run if plain_word(s)]
            if words:
                asserts = [(n.lineno, ast.unparse(n)[:80], E._only_availability(n.test)) for n in ast.walk(t) if isinstance(n, ast.Assert)]
                print("\n#", rep.parent.name, i, x.get("falsifier_verdict"), "| word on line", words, "| asserts:", asserts[:4])

# dedupe as the note does, by (test, description): which of the uncounted are copies of a counted one?
counted_keys = {(x["falsifier_code"], x.get("description")) for x in hits.values()}
for run, cid in [("exp44_evidence_locationkey_live_20260727T002705Z", "C0029"), ("sim45_memory_20260901T003907Z", "C0007"),
                 ("sim45_postfix_20260901T231824Z_20260901T231827Z", "C0002"), ("sim45_postfix_20260901T231824Z_20260901T231827Z", "C0019"),
                 ("sim45_postfix_20260901T231824Z_20260901T231827Z", "C0026"), ("sim45_postfix_20260901T231824Z_20260901T231827Z", "C0027")]:
    rep = next((REPO / "bench/logs" / run).glob("*_report.json"))
    x = json.loads(rep.read_text(errors="replace"))["registry"]["entries"][cid]
    key = (x["falsifier_code"], x.get("description"))
    print(run[:46], cid, "| copy of a counted test:", key in counted_keys,
          "| E.cannot_say_no:", bool(E.cannot_say_no(x["falsifier_code"])))
