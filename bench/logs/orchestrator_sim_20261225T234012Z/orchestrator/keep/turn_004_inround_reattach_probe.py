"""Turn 4 probe (Orchestrator-SIM). Read-only on the run; writes only under its own cwd/scratch.
Q: the in-round `FALSIFIER: Cnnnn` blocks of a round (parse copied from reference_runner_v3.py:17850-17852):
   which got a verdict, and were the 'no verdict' ones stopped by the guard-word rule (falsifier_verify.py:1634)?
   Each block is run on the unchanged target and on the named entry's registry corrected copy, and read with the
   REAL _read_verdict and with the turn-2 candidate (pf:93ec621daba0).
usage: python3 -I -B keep/turn_004_inround_reattach_probe.py <run_root> <logs_dir> <round>
"""
import ast, glob, json, os, re, subprocess, sys
RUN, LOGS, RND = sys.argv[1], sys.argv[2], int(sys.argv[3])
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
WRAP = here + "/scratch/wrap_fals5.py"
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
    d = f"{here}/scratch/g5/{name}"; os.makedirs(d, exist_ok=True)
    open(d + "/_memory.py", "w", encoding="utf-8").write(text)
    code = code.replace(staged, d)
    snip = d + "/snippet_fals.py"; open(snip, "w", encoding="utf-8").write(code)
    p = subprocess.run([sys.executable, "-B", WRAP, d + "/_memory.py", snip], capture_output=True, text=True, cwd=d, env=env, timeout=90)
    return code, snip, p
tot = {}
for fn in sorted(glob.glob(f"{LOGS}/r{RND}_*.json"), key=os.path.getmtime):
    d = json.load(open(fn)); resp = d.get("response") or ""; who = d.get("model_label")
    ms = list(re.finditer(r"FALSIFIER:\s*(C\d{4})\s*```(?:python)?\s*\n(.*?)```", resp, re.S))
    print(f"{who}: reply {len(resp)} chars, '_memory' mentioned {resp.count('_memory')}x, in-round falsifier blocks {len(ms)}, "
          f"WITHDRAW lines {len(re.findall(r'WITHDRAW', resp))}, FINDING_ID {len(re.findall(r'FINDING_ID', resp))}, CONVERGED said {'CONVERGED' in resp}")
    for m in ms:
        cid, code = m.group(1), m.group(2).strip(); e = E.get(cid) or {}
        out = []
        for name, text in (("orig", pristine), ("corr", e.get("corrected_copy") or "")):
            if not text: out.append(f"{name}: no copy"); continue
            c2, snip, p = run(code, text, f"{who}_{cid}_{name}")
            r_, c_ = real(p.stdout, p.stderr, p.returncode, c2, snip), patched(p.stdout, p.stderr, p.returncode, c2, snip)
            last = (p.stderr.strip().splitlines() or [""])[-1][:140]
            out.append(f"{name}: real={r_} candidate={c_} rc={p.returncode} | {last}")
            if name == "orig": tot[(r_, c_)] = tot.get((r_, c_), 0) + 1
        print(f"   {cid} (registry status {e.get('status')}, verdict {e.get('falsifier_verdict')})")
        for o in out: print("      " + o)
print("on the unchanged target, (real, candidate) ->", tot)
