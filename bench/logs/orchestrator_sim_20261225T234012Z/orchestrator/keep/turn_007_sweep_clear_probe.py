"""Turn 7 probe (Orchestrator-SIM): what did the closing sweep attach to the 2 convergence declarations C0048, C0049?
For each: run ITS falsifier on every other entry's registry corrected copy (which corrections silence it?), and run
every other entry's falsifier on ITS corrected copy (which known defects does its correction cure?).
Reuses scratch/wrap_fals.py written by keep/turn_007_end_audit.py (run that first).
usage: python3 -I -B keep/turn_007_sweep_clear_probe.py <run_root> <logs_dir>
"""
import ast, json, os, re, subprocess, sys
RUN, LOGS = sys.argv[1], sys.argv[2]; here = os.getcwd()
src = open(RUN + "/bench/falsifier_verify.py", encoding="utf-8").read()
want = {"_only_availability", "_failing_assert_is_availability_probe", "_read_verdict"}
body = [n for n in ast.parse(src).body if (isinstance(n, ast.FunctionDef) and n.name in want)
        or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "_AVAILABILITY_CALLS" for t in n.targets))]
ns = {"re": re, "os": os, "ast": ast}; exec(compile(ast.Module(body, []), "fv", "exec"), ns); real = ns["_read_verdict"]
staged = "/Users/georgejackson/CDSFL_review_targets/orchestrator_sim_20261225T234012Z"
E = json.load(open(LOGS + "/runner_state.json"))["registry"]["entries"]
pristine = open(RUN + "/bench/dm/_memory.py", encoding="utf-8").read()
env = dict(os.environ, TMPDIR=here + "/scratch/tmp", PYTHONDONTWRITEBYTECODE="1"); WRAP = here + "/scratch/wrap_fals.py"
def run(code, text, tag):
    d = f"{here}/scratch/s/{tag}"; os.makedirs(d, exist_ok=True)
    open(d + "/_memory.py", "w", encoding="utf-8").write(text)
    code = code.replace(staged, d); snip = d + "/fals.py"; open(snip, "w", encoding="utf-8").write(code)
    try:
        p = subprocess.run([sys.executable, "-B", WRAP, d + "/_memory.py", snip], capture_output=True, text=True, cwd=d, env=env, timeout=60)
        return real(p.stdout, p.stderr, p.returncode, code, snip)
    except subprocess.TimeoutExpired: return "TIMEOUT"
for D in ("C0048", "C0049"):
    e = E[D]; code = e["falsifier_code"]
    print(f"{D}: by {e.get('resolved_by_sweep')}; corrected copy from {e.get('corrected_copy_source')}; on the unchanged target: {run(code, pristine, D+'_o')}")
    sil = [c for c in sorted(E) if c != D and E[c].get("corrected_copy") and run(code, E[c]["corrected_copy"], f"{D}_on_{c}") == "REFUTED"]
    print(f"   its falsifier goes QUIET on the corrected copy of: {sil}")
    cc = e.get("corrected_copy")
    if cc:
        cur = [c for c in sorted(E) if c != D and E[c].get("falsifier_code") and run(E[c]["falsifier_code"], cc, f"{c}_on_{D}") == "REFUTED"]
        print(f"   its corrected copy SILENCES the falsifier of: {cur}")
        print(f"   own falsifier on own corrected copy: {run(code, cc, D+'_self')}")
