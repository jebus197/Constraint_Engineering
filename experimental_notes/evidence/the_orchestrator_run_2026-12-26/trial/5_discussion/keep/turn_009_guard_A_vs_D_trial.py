"""Turn 9 (after the run). The readers say repair D (turn 4: second look on the corrected copy) wrongly confirms more
BROKEN falsifiers than repair A (turn 2: the FALSIFIED token on the assert line exempts). Tried here on broken
falsifiers of 2 kinds that turn 4 did not separate:
  INVARIANT  the guard fails the same way on the target and on the corrected copy (missing fixture, wrong python)
  FIX-BOUND  the guard fails on the target and passes on the corrected copy without the claim being exercised
None of them demonstrates the claimed defect, so the right verdict is ERROR for every one.
The real _read_verdict is lifted by AST. Writes only under ./scratch.   usage: ... <run_root> <logs_dir>"""
import ast, json, os, re, subprocess, sys
RUN, LOGS = sys.argv[1], sys.argv[2]; here = os.getcwd()
src = open(RUN + "/bench/falsifier_verify.py", encoding="utf-8").read()
want = {"_only_availability", "_failing_assert_is_availability_probe", "_read_verdict"}
body = [n for n in ast.parse(src).body if (isinstance(n, ast.FunctionDef) and n.name in want)
        or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "_AVAILABILITY_CALLS" for t in n.targets))]
ns = {"re": re, "os": os, "ast": ast}
exec(compile(ast.Module(body, []), "falsifier_verify(real)", "exec"), ns); real = ns["_read_verdict"]
rv = ast.get_source_segment(src, [n for n in body if getattr(n, "name", "") == "_read_verdict"][0])
old = '''        if re.search(r"AssertionError[^\\n]*\\b(setup|precondition|guard)\\b",
                     stderr, re.IGNORECASE):
            return "ERROR"'''
assert old in rv
newA = '''        _said_guard = re.search(r"AssertionError[^\\n]*\\b(setup|precondition|guard)\\b",
                                stderr, re.IGNORECASE)
        _line = _said_guard.group(0) if _said_guard else ""
        _declared_in_assert = bool(
            re.search(r"(?<![A-Z_])FALSIFIED\\b", _line)
            and not re.search(r"\\bNOT[\\s_-]?FALSIFIED\\b", _line, re.IGNORECASE))
        if _said_guard and not _declared_in_assert:
            return "ERROR"'''
nsA = dict(ns); exec(rv.replace(old, newA), nsA); A = nsA["_read_verdict"]
WORD = re.compile(r"AssertionError[^\n]*\b(setup|precondition|guard)\b", re.IGNORECASE)
E = json.load(open(LOGS + "/runner_state.json"))["registry"]["entries"]
pristine = open(RUN + "/bench/dm/_memory.py", encoding="utf-8").read()
env = dict(os.environ, TMPDIR=here + "/scratch/tmp", PYTHONDONTWRITEBYTECODE="1"); os.makedirs(here + "/scratch/tmp", exist_ok=True)
WRAP = here + "/scratch/wrap9.py"
open(WRAP, "w").write('''import sys, types, importlib.util
mem, snip = sys.argv[1], sys.argv[2]
for name in ("bench", "bench.dm"):
    m = types.ModuleType(name); m.__path__ = []; sys.modules[name] = m
spec = importlib.util.spec_from_file_location("bench.dm._memory", mem)
mod = importlib.util.module_from_spec(spec); sys.modules["bench.dm._memory"] = mod
spec.loader.exec_module(mod); sys.modules["bench.dm"]._memory = mod
code = open(snip, encoding="utf-8").read()
exec(compile(code, snip, "exec"), {"__name__": "__main__", "__file__": snip})
''')
_n = [0]
def run(code, text):
    _n[0] += 1; d = f"{here}/scratch/g9/{_n[0]}"; os.makedirs(d, exist_ok=True)
    open(d + "/_memory.py", "w", encoding="utf-8").write(text)
    code = code.replace("@HERE@", d); snip = d + "/snippet_fals.py"; open(snip, "w", encoding="utf-8").write(code)
    p = subprocess.run([sys.executable, "-B", WRAP, d + "/_memory.py", snip], capture_output=True, text=True, cwd=d, env=env, timeout=60)
    return code, snip, p
def three(code, corrected):
    c, s, p = run(code, pristine)
    t = real(p.stdout, p.stderr, p.returncode, c, s); a = A(p.stdout, p.stderr, p.returncode, c, s); d = t; on_copy = "-"
    if t == "ERROR" and "AssertionError" in p.stderr and WORD.search(p.stderr) and corrected:
        c2, s2, p2 = run(code, corrected); on_copy = real(p2.stdout, p2.stderr, p2.returncode, c2, s2)
        if on_copy == "REFUTED": d = "CONFIRMED"
    return t, a, d, on_copy
c36 = E["C0036"]["corrected_copy"]; c51 = E["C0051"]["corrected_copy"]
IMP = "from bench.dm._memory import ImmuneMemory\n"
cases = [
 ("INVARIANT", "fixture missing, 'setup failed'", c36, "import os\nassert os.path.exists('@HERE@/nope.json'), 'setup failed: fixture missing'\n"),
 ("INVARIANT", "wrong python, 'precondition'", c36, "import sys\nassert sys.version_info < (3, 0), 'precondition not met: needs py2'\n"),
 ("INVARIANT", "mis-pathed target, 'setup: real target missing'", c36, "import os\nassert os.path.exists('/nonexistent/_memory.py'), 'setup: real target missing'\n"),
 ("INVARIANT", "token on the guard line: 'FALSIFIED setup failed'", c36, "import os\nassert os.path.exists('@HERE@/nope.json'), 'FALSIFIED setup failed: fixture wrong'\n"),
 ("INVARIANT", "token quoted in a guard: 'precondition for the FALSIFIED branch'", c36, "import os\nassert os.path.exists('@HERE@/nope.json'), 'precondition for the FALSIFIED branch not met'\n"),
 ("INVARIANT", "token on a guard that is no existence test (turn 4's abuse case)", c36, "import os\nassert os.path.getsize('@HERE@/_memory.py') < 10, 'FALSIFIED setup failed: fixture wrong'\n"),
 ("INVARIANT", "token quoted, no existence test: 'precondition for the FALSIFIED branch'", c36, "import os\nassert os.path.getsize('@HERE@/_memory.py') < 10, 'precondition for the FALSIFIED branch not met'\n"),
 ("FIX-BOUND", "asserts the patch text, 'setup: strip missing'", c36, "src = open('@HERE@/_memory.py').read()\nassert 'str(exp_id).strip()\\n        if exp_id in' in src, 'setup: strip missing'\n"),
 ("FIX-BOUND", "probes the fix's new parameter, 'setup: target predates n_obs'", c51, IMP + "import inspect\nassert 'n_obs' in inspect.signature(ImmuneMemory.update_drift).parameters, 'setup: target predates n_obs'\n"),
 ("FIX-BOUND", "setup calls the fix's new keyword, 'setup failed'", c51, IMP + "m = ImmuneMemory()\ntry:\n    m.update_drift(1, 0.5, n_obs=10)\nexcept TypeError as e:\n    raise AssertionError('setup failed: ' + str(e))\n"),
 ("FIX-BOUND", "source-length guard, 'precondition: unexpected target size'", c36, "src = open('@HERE@/_memory.py').read()\nassert len(src) != %d, 'precondition: unexpected target size'\n" % len(pristine)),
]
tally = {"A": {"INVARIANT": 0, "FIX-BOUND": 0}, "D": {"INVARIANT": 0, "FIX-BOUND": 0}}
for kind, name, copy, code in cases:
    t, a, d, oc = three(code, copy)
    if a == "CONFIRMED": tally["A"][kind] += 1
    if d == "CONFIRMED": tally["D"][kind] += 1
    print(f"{kind:9s} {name:66s} today={t:9s} A={a:9s} D={d:9s} (on the copy: {oc})")
n_inv = sum(1 for c in cases if c[0] == "INVARIANT"); n_fb = len(cases) - n_inv
print(f"wrongly CONFIRMED  A: {tally['A']['INVARIANT']} of {n_inv} invariant, {tally['A']['FIX-BOUND']} of {n_fb} fix-bound"
      f" | D: {tally['D']['INVARIANT']} of {n_inv} invariant, {tally['D']['FIX-BOUND']} of {n_fb} fix-bound")
print("These 11 are written by me to find the classes, not drawn from an archive: the counts show WHICH class each repair lets through, not a rate.")
