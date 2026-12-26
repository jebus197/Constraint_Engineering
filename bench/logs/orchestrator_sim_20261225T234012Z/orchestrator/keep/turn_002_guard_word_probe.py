"""Turn 2 probe (Orchestrator-SIM). Read-only on the run; writes only under its own cwd/scratch.
Q: why did the gate return ERROR on DeepSeek-SIM_F001's ORIGINAL falsifier (-> '1 -> HIL', C0017)?
Uses the REAL _read_verdict from bench/falsifier_verify.py, extracted by AST (the module is not imported).
usage: python3 -I -B turn_002_guard_word_probe.py <run_root> <logs_dir>
"""
import ast, json, os, re, subprocess, sys
RUN, LOGS = sys.argv[1], sys.argv[2]
here = os.getcwd()
src = open(RUN + "/bench/falsifier_verify.py", encoding="utf-8").read()
tree = ast.parse(src)
want = {"_only_availability", "_failing_assert_is_availability_probe", "_read_verdict"}
body = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in want)
        or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "_AVAILABILITY_CALLS" for t in n.targets))]
ns = {"re": re, "os": os, "ast": ast}
exec(compile(ast.Module(body, []), "falsifier_verify(real)", "exec"), ns)
real = ns["_read_verdict"]

# the candidate repair: same function, guard-word rule skipped when the AssertionError line itself
# carries the literal FALSIFIED token (and not NOT FALSIFIED)
patched_src = ast.get_source_segment(src, [n for n in body if getattr(n, "name", "") == "_read_verdict"][0])
old = '''        if re.search(r"AssertionError[^\\n]*\\b(setup|precondition|guard)\\b",
                     stderr, re.IGNORECASE):
            return "ERROR"'''
new = '''        _said_guard = re.search(r"AssertionError[^\\n]*\\b(setup|precondition|guard)\\b",
                                stderr, re.IGNORECASE)
        _line = _said_guard.group(0) if _said_guard else ""
        _declared_in_assert = bool(
            re.search(r"(?<![A-Z_])FALSIFIED\\b", _line)
            and not re.search(r"\\bNOT[\\s_-]?FALSIFIED\\b", _line, re.IGNORECASE))
        if _said_guard and not _declared_in_assert:
            return "ERROR"'''
assert old in patched_src, "SEARCH text does not match the real file"
ns2 = dict(ns); exec(patched_src.replace(old, new), ns2)
patched = ns2["_read_verdict"]

staged = "/Users/georgejackson/CDSFL_review_targets/orchestrator_sim_20261225T234012Z"
rnd = json.load(open(LOGS + "/round_00.json"))
state = json.load(open(LOGS + "/runner_state.json"))
f = [x for x in rnd["findings"] if x["finding_id"] == "DeepSeek-SIM_F001"][0]
pristine = open(RUN + "/bench/dm/_memory.py", encoding="utf-8").read()
corrected = state["registry"]["entries"]["C0017"]["corrected_copy"]
env = dict(os.environ, TMPDIR=here + "/scratch/tmp", PYTHONDONTWRITEBYTECODE="1")
def run(code, text, name):
    d = f"{here}/scratch/spot/{name}"; os.makedirs(d, exist_ok=True)
    open(d + "/_memory.py", "w", encoding="utf-8").write(text)
    code = code.replace(staged, d)
    snip = d + "/snippet_fals.py"; open(snip, "w", encoding="utf-8").write(code)
    p = subprocess.run([sys.executable, "-B", snip], capture_output=True, text=True, cwd=d, env=env, timeout=60)
    return code, snip, p
print("A. DeepSeek-SIM_F001 original falsifier, as the gate reads it")
for name, text in (("orig", pristine), ("corr", corrected)):
    code, snip, p = run(f["falsifier_code"], text, name)
    last = (p.stderr.strip().splitlines() or [""])[-1][:110]
    print(f"   target={name:4s} rc={p.returncode} real={real(p.stdout, p.stderr, p.returncode, code, snip):9s} "
          f"patched={patched(p.stdout, p.stderr, p.returncode, code, snip):9s} | {last}")
print("B. attempts to break the repair (synthetic stderr; verdict real -> patched)")
cases = {
 "env guard, says setup, no token":            ("", "Traceback...\nAssertionError: setup failed: target missing\n", 1),
 "env guard, says precondition, no token":     ("", "Traceback...\nAssertionError: precondition not met\n", 1),
 "says guard AND 'NOT FALSIFIED' in message":  ("", "Traceback...\nAssertionError: guard held, NOT FALSIFIED\n", 1),
 "token in message, says guard (the live case)":("", "Traceback...\nAssertionError: FALSIFIED: the duplicate guard accepted exp47 again\n", 1),
 "token on stdout, assert says guard":         ("FALSIFIED\n", "Traceback...\nAssertionError: duplicate guard bypassed\n", 1),
 "UNFALSIFIED-like word, says setup":          ("", "Traceback...\nAssertionError: UNFALSIFIED setup\n", 1),
 "plain demonstration, none of the words":     ("", "Traceback...\nAssertionError: load returned an empty memory\n", 1),
 "clean exit":                                 ("ok\n", "", 0),
 "FALSIFIED token + setup, deliberate abuse":  ("", "Traceback...\nAssertionError: FALSIFIED setup failed: target missing\n", 1),
}
for k, (o, e, rc) in cases.items():
    print(f"   {k:46s} {real(o, e, rc):9s} -> {patched(o, e, rc):9s}")
print("C. how many round-0 falsifiers put one of the 3 words inside an assert message (static)")
n = hits = 0
for x in rnd["findings"]:
    c = x.get("falsifier_code") or ""
    if not c.strip(): continue
    n += 1
    try: t = ast.parse(c)
    except SyntaxError: continue
    for node in ast.walk(t):
        if isinstance(node, ast.Assert) and node.msg is not None:
            seg = ast.get_source_segment(c, node.msg) or ""
            if re.search(r"\b(setup|precondition|guard)\b", seg, re.IGNORECASE):
                hits += 1; print("   ", x["finding_id"], "->", seg[:100].replace("\n", " ")); break
print(f"   {hits} of {n} falsifiers")
