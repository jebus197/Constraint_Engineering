# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b0b889905d3d33626d332f1c0735579dd9fa05333430930928c63711eccb7321
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C (and B item 4): 1 rule for the 7th repair, 1 for the 8th, as functions, run on the archive.
Imports the 2 evidence scripts of the analysis (their printing is discarded) and uses their own
reader, risk model and decision walk. Usage: python3 -B c_two_rules.py REPO"""
import ast, collections, contextlib, importlib.util, io, json, pathlib, re, sys
REPO = pathlib.Path(sys.argv[1]).resolve(); EVD = REPO / "experimental_notes/evidence/the_orchestrator_run_2026-12-26"
sys.path[:0] = [str(REPO), str(REPO / "bench")]; sys.argv = [sys.argv[0]]
def load(name):
    spec = importlib.util.spec_from_file_location(name, EVD / f"{name}.py"); m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(m)
    return m
E, G = load("tests_that_can_only_confirm"), load("gate_on_repairs")

# ------------------------------------------------------------------ the 7th: a test that cannot say no
def _word_to_stdout(s):
    """A print of the word to stdout whose text does not choose: the word is in a literal part of the 1st argument."""
    if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and getattr(s.value.func, "id", "") == "print"):
        return False
    if any(k.arg == "file" for k in s.value.keywords) or not s.value.args:
        return False
    a = s.value.args[0]
    parts = [a] if isinstance(a, ast.Constant) else a.values if isinstance(a, ast.JoinedStr) else \
            [a.left] if isinstance(a, ast.BinOp) and isinstance(a.left, ast.Constant) else []
    return any(isinstance(c, ast.Constant) and isinstance(c.value, str) and E.WORD.search(c.value) for c in parts)

def _always_fails(branch, fns):
    for s in E.always_run(branch, fns):
        if isinstance(s, ast.Raise) and s.exc is not None and "AssertionError" in ast.unparse(s.exc):
            return True
        if isinstance(s, ast.Assert) and isinstance(s.test, ast.Constant) and not s.test.value:
            return True
    return False

def draft_without_the_assertion_condition(code):
    """TRUE = send the test back (ERROR, re-ask): no path of it can end in REFUTED.
    Excluded first, as both seats had it: 'NOT FALSIFIED' text, an exit call, a raise of anything but AssertionError.
    Then (a) the word goes to stdout on every path that does not raise (outer level, a with-body, the main guard,
    an outer function called as a statement up to its first return), whatever the assertions before it are; or
    (b) an outer if/else prints it so in 1 branch and raises AssertionError unconditionally in the other."""
    if re.search(r"NOT[\s_-]?FALSIFIED", code, re.I):
        return False
    try:
        t = ast.parse(code)
    except (SyntaxError, ValueError):
        return False
    for n in ast.walk(t):
        if isinstance(n, ast.Raise) and "AssertionError" not in ast.unparse(n):
            return False
        if isinstance(n, ast.Call) and (getattr(n.func, "id", "") in ("exit", "quit") or getattr(n.func, "attr", "") in ("exit", "_exit")):
            return False
    fns = {f.name: f for f in t.body if isinstance(f, ast.FunctionDef)}
    if any(_word_to_stdout(s) for s in E.always_run(t.body, fns)):
        return True
    for n in t.body:
        if isinstance(n, ast.If) and n.orelse:
            for a, b in ((n.body, n.orelse), (n.orelse, n.body)):
                if any(_word_to_stdout(s) for s in E.always_run(a, fns)) and _always_fails(b, fns):
                    return True
    return False

def rule7(code):
    """THE RULE I WOULD BUILD. TRUE = send the test back (ERROR, re-ask). It is the analysis's own form, cannot_say_no,
    with form (b) made strict: the other branch must raise AssertionError on every path, not merely contain an assert.
    It keeps the condition that an assertion the checker takes for proof stands before the word: without it a test
    like exp44 C0029 is sent back, whose CONFIRMED comes only with the fault present (b_c0029_cannot_say_no.txt)."""
    if E.only_confirms(code):
        return True
    if not E.either_way(code):
        return False
    t = ast.parse(code); fns = {f.name: f for f in t.body if isinstance(f, ast.FunctionDef)}
    for n in t.body:
        if isinstance(n, ast.If) and n.orelse:
            for a, b in ((n.body, n.orelse), (n.orelse, n.body)):
                if any(E.says_word(s) for s in E.always_run(a, fns)) and _always_fails(b, fns):
                    return True
    return False

seen, total, mine, note, draft = set(), 0, set(), set(), set()
for rep in sorted((REPO / "bench/logs").glob("*/*_report.json")):
    if "harvest" in str(rep): continue
    try: d = json.loads(rep.read_text(errors="replace"))
    except ValueError: continue
    reg = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
    for i, x in (reg.items() if isinstance(reg, dict) else []):
        if not isinstance(x, dict) or not (x.get("falsifier_code") or "").strip(): continue
        key = (x["falsifier_code"], x.get("description"))
        if key in seen: continue
        seen.add(key); total += 1
        if rule7(x["falsifier_code"]): mine.add((rep.parent.name, i))
        if E.cannot_say_no(x["falsifier_code"]): note.add((rep.parent.name, i))
        if draft_without_the_assertion_condition(x["falsifier_code"]): draft.add((rep.parent.name, i))
print("7th rule:", len(mine), "of", total, "| the note's form:", len(note), "| only mine:", sorted(mine - note), "| only the note's:", sorted(note - mine))
print("   a draft without the assertion condition (as cc2 worded it in prose):", len(draft), "| only the draft's:",
      sorted(draft - note), "| missed by the draft:", sorted(note - draft))
print("   7th rule on the run's own 3: ", sorted(c for r, c in mine if r == G.NAME))
print("   share:", G.share(len(mine), total), "(a complete list, given for the instrument only)")

# ------------------------------------------------------------------ the 8th: only a cure may lower the risk
def rule8(x, r, variant):
    """Returns (verdict, risk after). e1 is the trial of the repair on its own test: None untried, 0 not cured, 1 cured."""
    e1 = G.effect(x)
    if e1 is None or e1 == "no such part":
        return "held", r
    if variant == "cc2" and e1 == 0:
        return "refused", r
    after = G.risk_after(r, x["sk"])
    return ("passes", after) if after <= r else ("refused", r)

for variant in ("cc2", "fable"):
    risk, out, names = collections.defaultdict(lambda: 0.5), collections.Counter(), collections.defaultdict(list)
    for _, c, x in G.judged:
        k = G.entries[c]["flaw_class"]; v, risk[k] = rule8(x, risk[k], variant); out[v] += 1; names[v].append(c)
    print(f"8th rule, {variant}'s form, over the run's {len(G.judged)} decisions:", dict(out), "| refused:", names["refused"])
print("   as run:", dict(collections.Counter("passes" if x["passes_threshold"] else "refused" for _, _, x in G.judged)))
sept = collections.Counter(); sept_f = collections.Counter()
for x in G.late:
    e1 = G.effect(x)
    sept["held" if e1 is None else "refused" if e1 == 0 else "passes" if G.risk_after(0.5, x["sk"]) <= 0.5 else "refused"] += 1
    sept_f["held" if e1 is None else "passes" if G.risk_after(0.5, x["sk"]) <= 0.5 else "refused"] += 1
print("   September's 592, each at the risk it was judged at (0.5): cc2", dict(sept), "| fable", dict(sept_f))
print("   the deciding case, a tried repair that does not cure as the 1st of its class: risk 0.5 ->",
      f"{G.risk_after(0.5, 0.6):.4f} at its score 0.6, -> {G.risk_after(0.5, 0.0):.4f} at the score its trial gives (0)")

# ------------------------------------------------------------------ B item 4: the threshold by place, full marks before
r, rows = 0.5, []
for place in range(1, 13):
    rows.append((place, G.threshold(r))); r = G.risk_after(r, 1.0)
print("threshold by place in a class after full marks:", " ".join(f"{p}:{t:.6f}" for p, t in rows))
print("   0.6 is first refused at place", next(p for p, t in rows if t > 0.6), "| 0.99 at place", next(p for p, t in rows if t > 0.99))
tried = [(c, x["sk"], G.effect(x)) for _, c, x in G.judged if G.effect(x) not in (None, "no such part")]
print("   the run's tried repairs (finding, score, trial):", tried)
