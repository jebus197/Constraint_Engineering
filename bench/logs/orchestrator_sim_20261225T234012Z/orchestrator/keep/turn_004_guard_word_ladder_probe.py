"""Turn 4 probe (Orchestrator-SIM). Read-only on the run; writes only under its own cwd/scratch.
Q: for every registry entry that is not CONFIRMED by its falsifier, was the ERROR produced by the guard-word rule
   (bench/falsifier_verify.py:1634-1636)?  Runs the entry's own falsifier AND the last ladder falsifier on record
   (routing_history[-1].last_falsifier_code_full) against the unchanged target and the entry's corrected copy, and reads
   each with the REAL _read_verdict and with the turn-2 candidate repair (pf:93ec621daba0).
   Section C counts, per round, falsifiers whose assert MESSAGE holds one of the 3 words (static, from round files).
usage: python3 -I -B keep/turn_004_guard_word_ladder_probe.py <run_root> <logs_dir>
"""
import ast, glob, json, os, re, subprocess, sys
RUN, LOGS = sys.argv[1], sys.argv[2]
here = os.getcwd()
src = open(RUN + "/bench/falsifier_verify.py", encoding="utf-8").read()
want = {"_only_availability", "_failing_assert_is_availability_probe", "_read_verdict"}
body = [n for n in ast.parse(src).body if (isinstance(n, ast.FunctionDef) and n.name in want)
        or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "_AVAILABILITY_CALLS" for t in n.targets))]
ns = {"re": re, "os": os, "ast": ast}
exec(compile(ast.Module(body, []), "falsifier_verify(real)", "exec"), ns)
real = ns["_read_verdict"]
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
state = json.load(open(LOGS + "/runner_state.json"))
E = state["registry"]["entries"]
pristine = open(RUN + "/bench/dm/_memory.py", encoding="utf-8").read()
env = dict(os.environ, TMPDIR=here + "/scratch/tmp", PYTHONDONTWRITEBYTECODE="1")
os.makedirs(here + "/scratch/tmp", exist_ok=True)
WRAP = here + "/scratch/wrap_fals4.py"
open(WRAP, "w").write('''import sys, types, importlib.util
mem, snip = sys.argv[1], sys.argv[2]
for name in ("bench", "bench.dm"):
    m = types.ModuleType(name); m.__path__ = []; sys.modules[name] = m
spec = importlib.util.spec_from_file_location("bench.dm._memory", mem)
mod = importlib.util.module_from_spec(spec); sys.modules["bench.dm._memory"] = mod
spec.loader.exec_module(mod); sys.modules["bench.dm"]._memory = mod
sys.argv = [snip]
code = open(snip, encoding="utf-8").read()
exec(compile(code, snip, "exec"), {"__name__": "__main__", "__file__": snip})
''')
def run(code, text, name):
    d = f"{here}/scratch/g4/{name}"; os.makedirs(d, exist_ok=True)
    open(d + "/_memory.py", "w", encoding="utf-8").write(text)
    code = code.replace(staged, d)
    snip = d + "/snippet_fals.py"; open(snip, "w", encoding="utf-8").write(code)
    p = subprocess.run([sys.executable, "-B", WRAP, d + "/_memory.py", snip], capture_output=True, text=True, cwd=d, env=env, timeout=90)
    return code, snip, p
print("completed_round", state["completed_round"])
print("A. entries whose falsifier verdict is not CONFIRMED")
for cid in sorted(E):
    e = E[cid]
    if (e.get("falsifier_verdict") or "") == "CONFIRMED": continue
    print(f" {cid} status={e['status']} verdict={e.get('falsifier_verdict')} sev={e.get('severity')} source={e.get('source_model')} "
          f"round={e.get('open_since_round')} error_routed={e.get('error_routed')} routing_deferred={e.get('routing_deferred')} "
          f"rungs_tried={[h.get('rungs_tried') for h in e.get('routing_history') or []]}")
    cands = [("own falsifier", e.get("falsifier_code") or "")]
    for h in e.get("routing_history") or []:
        cands.append((f"last ladder falsifier (r{h.get('round')}, {h.get('model_used')})", h.get("last_falsifier_code_full") or ""))
    for label, code in cands:
        if not code.strip(): print(f"   {label}: none on record"); continue
        for name, text in (("orig", pristine), ("corr", e.get("corrected_copy") or "")):
            if not text: print(f"   {label} target={name}: no corrected copy"); continue
            c2, snip, p = run(code, text, f"{cid}_{name}")
            last = (p.stderr.strip().splitlines() or [""])[-1][:120]
            print(f"   {label:42s} target={name:4s} rc={p.returncode} real={real(p.stdout, p.stderr, p.returncode, c2, snip):9s} "
                  f"candidate={patched(p.stdout, p.stderr, p.returncode, c2, snip):9s} | {last}")
print("C. falsifiers per round whose assert message holds setup|precondition|guard (static)")
for fn in sorted(glob.glob(LOGS + "/round_*.json")):
    rnd = json.load(open(fn)); n = hits = 0; who = []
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
                    hits += 1; who.append(x["finding_id"]); break
    print(f"   {os.path.basename(fn)}: {hits} of {n} {who}")
