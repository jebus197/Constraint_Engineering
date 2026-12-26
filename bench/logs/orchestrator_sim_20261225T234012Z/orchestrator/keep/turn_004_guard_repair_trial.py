"""Turn 4 trial (Orchestrator-SIM). Read-only on the run; writes only under its own cwd/scratch.
Three candidate repairs of the guard-word rule (bench/falsifier_verify.py:1634-1636), each tried on every guard-word
falsifier this run has on record and on falsifiers written to break them. The REAL _read_verdict is taken by AST.
  today: ERROR when setup|precondition|guard appears anywhere on the AssertionError line
  A    : as today, unless that line itself carries the FALSIFIED token            (on record as pf:93ec621daba0)
  B    : ERROR only when the word LEADS the message ("setup failed: ...", "precondition: ...", "guard: ...")
  D    : as today, then a SECOND LOOK: an ERROR the word rule produced becomes CONFIRMED only if the same falsifier
         goes quiet (REFUTED) on the entry's corrected copy; with no corrected copy the ERROR stands
usage: python3 -I -B keep/turn_004_guard_repair_trial.py <run_root> <logs_dir>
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
rv = ast.get_source_segment(src, [n for n in body if getattr(n, "name", "") == "_read_verdict"][0])
old = '''        if re.search(r"AssertionError[^\\n]*\\b(setup|precondition|guard)\\b",
                     stderr, re.IGNORECASE):
            return "ERROR"'''
assert old in rv, "SEARCH text does not match the real file"
newA = '''        _said_guard = re.search(r"AssertionError[^\\n]*\\b(setup|precondition|guard)\\b",
                                stderr, re.IGNORECASE)
        _line = _said_guard.group(0) if _said_guard else ""
        _declared_in_assert = bool(
            re.search(r"(?<![A-Z_])FALSIFIED\\b", _line)
            and not re.search(r"\\bNOT[\\s_-]?FALSIFIED\\b", _line, re.IGNORECASE))
        if _said_guard and not _declared_in_assert:
            return "ERROR"'''
newB = '''        if re.search(r"AssertionError:[ \\t]*[^\\w\\n]{0,3}(setup|precondition|guard)\\b",
                     stderr, re.IGNORECASE):
            return "ERROR"'''
nsA = dict(ns); exec(rv.replace(old, newA), nsA); A = nsA["_read_verdict"]
nsB = dict(ns); exec(rv.replace(old, newB), nsB); B = nsB["_read_verdict"]
WORD = re.compile(r"AssertionError[^\n]*\b(setup|precondition|guard)\b", re.IGNORECASE)
staged = "/Users/georgejackson/CDSFL_review_targets/orchestrator_sim_20261225T234012Z"
state = json.load(open(LOGS + "/runner_state.json")); E = state["registry"]["entries"]
pristine = open(RUN + "/bench/dm/_memory.py", encoding="utf-8").read()
env = dict(os.environ, TMPDIR=here + "/scratch/tmp", PYTHONDONTWRITEBYTECODE="1")
os.makedirs(here + "/scratch/tmp", exist_ok=True)
WRAP = here + "/scratch/wrap_fals6.py"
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
_n = [0]
def run(code, text):
    _n[0] += 1
    d = f"{here}/scratch/g6/{_n[0]}"; os.makedirs(d, exist_ok=True)
    open(d + "/_memory.py", "w", encoding="utf-8").write(text)
    code = code.replace(staged, d).replace("@HERE@", d)
    snip = d + "/snippet_fals.py"; open(snip, "w", encoding="utf-8").write(code)
    p = subprocess.run([sys.executable, "-B", WRAP, d + "/_memory.py", snip], capture_output=True, text=True, cwd=d, env=env, timeout=90)
    return code, snip, p
def four(code, corrected):
    c, s, p = run(code, pristine)
    t = real(p.stdout, p.stderr, p.returncode, c, s); a = A(p.stdout, p.stderr, p.returncode, c, s); b = B(p.stdout, p.stderr, p.returncode, c, s)
    d = t
    if t == "ERROR" and "AssertionError" in p.stderr and WORD.search(p.stderr) and corrected:
        c2, s2, p2 = run(code, corrected)
        if real(p2.stdout, p2.stderr, p2.returncode, c2, s2) == "REFUTED": d = "CONFIRMED"
    return t, a, b, d, (p.stderr.strip().splitlines() or [""])[-1][:88]
# 1. every falsifier on record: registry own, ladder last, in-round blocks of every reply file
cases = []
for cid in sorted(E):
    e = E[cid]
    if (e.get("falsifier_code") or "").strip(): cases.append((f"{cid} registry", e["falsifier_code"], e.get("corrected_copy") or ""))
    for h in e.get("routing_history") or []:
        if (h.get("last_falsifier_code_full") or "").strip(): cases.append((f"{cid} ladder-last r{h.get('round')}", h["last_falsifier_code_full"], e.get("corrected_copy") or ""))
for fn in sorted(glob.glob(LOGS + "/round_*.json")):
    for x in json.load(open(fn))["findings"]:
        if (x.get("falsifier_code") or "").strip(): cases.append((f"{x['finding_id']} as-filed", x["falsifier_code"], ""))
for fn in sorted(glob.glob(LOGS + "/r[0-9]*_*.json"), key=os.path.getmtime):
    d_ = json.load(open(fn))
    for m in re.finditer(r"FALSIFIER:\s*(C\d{4})\s*```(?:python)?\s*\n(.*?)```", d_.get("response") or "", re.S):
        cases.append((f"{m.group(1)} in-round {os.path.basename(fn)[:14]}", m.group(2).strip(), (E.get(m.group(1)) or {}).get("corrected_copy") or ""))
seen = set(); moved = []; n = 0
print("1. this run's falsifiers on record, unchanged target (only rows where any variant differs from today are shown)")
for label, code, corr in cases:
    if code in seen: continue
    seen.add(code); n += 1
    t, a, b, d, last = four(code, corr)
    if len({t, a, b, d}) > 1:
        moved.append((t, a, b, d)); print(f"   {label:38s} today={t:9s} A={a:9s} B={b:9s} D={d:9s} | {last}")
print(f"   {n} distinct falsifiers run; verdict moved by A on {sum(1 for m in moved if m[1]!=m[0])}, by B on {sum(1 for m in moved if m[2]!=m[0])}, by D on {sum(1 for m in moved if m[3]!=m[0])}")
# 2. falsifiers written to break the variants (executed, not synthetic strings)
fix_text = (E.get("C0036") or {}).get("corrected_copy") or ""
brk = {
 "env guard, says 'setup failed' (must stay ERROR)":
   "import os\nassert os.path.exists('@HERE@/no_such_file.json'), 'setup failed: fixture missing'\n",
 "env guard, word mid-sentence (must stay ERROR)":
   "import os\nassert os.path.getsize('@HERE@/_memory.py') < 10, 'fixture too large, test setup is wrong'\n",
 "env guard dressed as a finding: 'FALSIFIED setup failed'":
   "import os\nassert os.path.getsize('@HERE@/_memory.py') < 10, 'FALSIFIED setup failed: fixture wrong'\n",
 "precondition phrased mid-sentence, env only":
   "import sys\nassert sys.version_info < (3, 0), 'needs py2: precondition not met'\n",
 "self-detecting guard: asserts the PATCH TEXT is present, says setup":
   "src = open('@HERE@/_memory.py').read()\nassert 'str(exp_id).strip()\\n        if exp_id in' in src, 'setup: strip missing'\n",
 "real demonstration, no word (must stay CONFIRMED)":
   "from bench.dm._memory import ImmuneMemory\nm = ImmuneMemory(decay_rate=0.0)\nm.record_experiment('e', {1: (10, 2)})\nm.record_experiment('e ', {1: (10, 2)})\nassert m._records[1].confirmed == 10.0, 'double count'\n",
}
print("2. falsifiers written to break them (corrected copy = C0036's)")
for k, code in brk.items():
    t, a, b, d, last = four(code, fix_text)
    print(f"   {k:62s} today={t:9s} A={a:9s} B={b:9s} D={d:9s}")
