"""Turn 2 probe (Orchestrator-SIM). Read-only on the run; writes only under its own cwd/scratch.
Q1: does intake keep every SEARCH/REPLACE block of a finding's fix?  (bench/runner_core.py:1092, re.search)
Q2: does the candidate repair (re.finditer + join) give a fix the REAL downstream parser/applier accept?
Q3: can the repair be broken?
The intake regex, parse_search_replace_blocks, apply_fix_blocks and FixBlock are taken from the run's
own source text by AST; nothing is retyped and neither module is imported.
usage: python3 -I -B turn_002_fix_truncation_probe.py <run_root> <logs_dir>
"""
import ast, dataclasses, glob, json, os, re, subprocess, sys
from typing import List, Optional, Tuple, Dict, Any
RUN, LOGS = sys.argv[1], sys.argv[2]
here = os.getcwd()
core = open(RUN + "/bench/runner_core.py", encoding="utf-8").read()
pat = lineno = None
for node in ast.walk(ast.parse(core)):
    if (isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "search" and node.args
            and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)
            and node.args[0].value.startswith("(?m)^<{4,}")):
        pat, lineno = node.args[0].value, node.lineno
        break
assert pat, "intake pattern not found"
FLAGS = re.DOTALL | re.MULTILINE
rv = open(RUN + "/bench/reference_runner_v3.py", encoding="utf-8").read()
want = {"FixBlock", "_looks_like_fix_path", "parse_search_replace_blocks", "apply_fix_blocks"}
body = [n for n in ast.parse(rv).body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in want]
ns = {"re": re, "List": List, "Optional": Optional, "Tuple": Tuple, "Dict": Dict, "Any": Any,
      "dataclass": dataclasses.dataclass, "field": dataclasses.field, "_log": lambda *a, **k: None, "os": os}
exec(compile(ast.Module(body, []), "runner(real)", "exec"), ns)
parse, apply_ = ns["parse_search_replace_blocks"], ns["apply_fix_blocks"]

def current(block):                       # what runner_core.py:1160-1167 builds today
    m = re.search(pat, block, FLAGS)
    if not m: return ""
    hint, old, new = (m.group(1) or "").strip(), m.group(2).strip(), m.group(3).strip()
    return (f"<<<< SEARCH {hint}\n{old}\n==== REPLACE\n{new}\n>>>>" if hint
            else f"<<<< OLD\n{old}\n==== NEW\n{new}\n>>>>")
def repaired(block):                      # the candidate: every block, same per-block format, joined
    out = []
    for m in re.finditer(pat, block, FLAGS):
        hint, old, new = (m.group(1) or "").strip(), m.group(2).strip(), m.group(3).strip()
        out.append(f"<<<< SEARCH {hint}\n{old}\n==== REPLACE\n{new}\n>>>>" if hint
                   else f"<<<< OLD\n{old}\n==== NEW\n{new}\n>>>>")
    return "\n\n".join(out)

print(f"intake pattern: bench/runner_core.py line {lineno}")
pristine = open(RUN + "/bench/dm/_memory.py", encoding="utf-8").read()
staged = "/Users/georgejackson/CDSFL_review_targets/orchestrator_sim_20261225T234012Z"
print("Q1. blocks written per finding vs blocks kept (every reply on disk; section = text between one")
print("    FINDING_ID marker / 'F00n' heading and the next, so the per-finding split is approximate)")
tot_multi = tot_lost = tot_f = 0
for fn in sorted(glob.glob(LOGS + "/r[0-9]*_*-sim_*.json")):
    j = json.load(open(fn)); resp, m = j["response"], j["model_label"]
    n_reply = len(list(re.finditer(pat, resp, FLAGS)))
    rnd = int(os.path.basename(fn).split("_")[0][1:])
    rf = LOGS + f"/round_{rnd:02d}.json"
    if not os.path.exists(rf):
        print(f"   r{rnd} {m:13s} blocks in reply={n_reply}  (round file not written yet)"); continue
    kept = [(f["finding_id"].split("_")[-1], f["proposed_fix"].count("<<<<")) for f in json.load(open(rf))["findings"] if f["model_id"] == m]
    nk = sum(k for _, k in kept)
    tot_f += sum(1 for _, k in kept if k); tot_lost += max(0, n_reply - nk)
    print(f"   r{rnd} {m:13s} blocks in reply={n_reply}  kept={nk}  lost={max(0, n_reply - nk)}  {kept}")
print(f"   total blocks lost: {tot_lost}")

print("Q2. the live case, CC2-SIM_F002 (registry C0008), round 0")
resp = json.load(open(glob.glob(LOGS + "/r0_cc2-sim_*.json")[0]))["response"]
sec = resp[resp.find("field=FINDING_ID id=F002"):]
env = dict(os.environ, TMPDIR=here + "/scratch/tmp", PYTHONDONTWRITEBYTECODE="1")
fals = [f for f in json.load(open(LOGS + "/round_00.json"))["findings"] if f["finding_id"] == "CC2-SIM_F002"][0]["falsifier_code"]
def run_fals(text, name):
    d = f"{here}/scratch/spot/{name}"; os.makedirs(d, exist_ok=True)
    open(d + "/_memory.py", "w", encoding="utf-8").write(text)
    p = subprocess.run([sys.executable, "-B", "-c", fals.replace(staged, d)], capture_output=True, text=True, cwd=d, env=env, timeout=120)
    return p.returncode, p.stdout.strip()[:40], (p.stderr.strip().splitlines() or [""])[-1][:90]
print("   unchanged target            ->", run_fals(pristine, "t0"))
for label, fn_ in (("fix as intake keeps it today", current), ("fix under the candidate repair", repaired)):
    fix = fn_(sec); blocks = parse(fix)
    mod, n, err = apply_(pristine, blocks, staged + "/_memory.py")
    ok = mod is not None
    try: compile(mod or "", "x", "exec"); comp = "compiles"
    except SyntaxError as e: comp = f"SyntaxError {e}"
    uses = ("self.drift_slack" in (mod or "")) and ("residual - self.drift_slack" in (mod or ""))
    print(f"   {label:30s}: parsed={len(blocks)} applied={n} err={err} {comp}; slack defined AND used={uses}")
    if ok: print("        falsifier on that file  ->", run_fals(mod, "t_" + fn_.__name__))

print("Q3. attempts to break the repair")
one = "<<<< SEARCH a.py\nx = 1\n====\nx = 2\n>>>> REPLACE\n"
print("   single-block finding unchanged vs today      :", repaired(one) == current(one))
print("   no block at all -> empty, as today            :", repaired("no fix here") == current("no fix here") == "")
dup = one + "\n```\n```\n" + one
print("   same block written twice -> parsed blocks     :", len(parse(repaired(dup))), "(second SEARCH no longer matches after the first applies:",
      apply_("x = 1\n", parse(repaired(dup)), "a.py")[1:], ")")
eq = "<<<< SEARCH a.py\ny = '===='\n====\ny = 0\n>>>> REPLACE\n"
print("   payload containing '====' text inside a line  :", len(parse(repaired(eq))), "block(s)")
other = "<<<< SEARCH a.py\nx = 1\n====\nx = 2\n>>>> REPLACE\nFALSIFIER:\n```python\ns = '''\n<<<< SEARCH b.py\nq\n====\nr\n>>>> REPLACE\n'''\n```\n"
print("   a block quoted inside a falsifier's string     :", len(parse(repaired(other))), "block(s) kept (today: 1) <- the repair would ALSO pick this up")
