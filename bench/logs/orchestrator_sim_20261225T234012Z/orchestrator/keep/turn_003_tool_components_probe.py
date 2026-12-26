"""Turn 3 probe B (Orchestrator-SIM). Read-only on the run; writes only under its own cwd/scratch.
Q: how many DISTINCT defects did each round open, judged by tools instead of by text similarity?
   For every ordered pair (i, j) of registry entries, run i's registry falsifier on j's registry corrected copy.
   cures(j, i)  :=  i's falsifier is CONFIRMED on the unchanged target and REFUTED (clean exit) on j's corrected copy.
   Two entries are tool-linked when either cures the other (generous: an overlap counts as one defect).
   A defect is a connected component; it is counted in the round of its earliest member (the harness's own
   rule in _corroborated_discounts, reference_runner_v3.py:11658-11770, with the edge source swapped).
   An entry that no correction silences and whose correction silences nothing stays a component of 1.
   LIMITS: an entry with no corrected copy can only be linked through its own falsifier; an ERROR is no evidence.
usage: python3 -I -B keep/turn_003_tool_components_probe.py <run_root> <logs_dir>
"""
import ast, json, os, re, subprocess, sys, time
RUN, LOGS = sys.argv[1], sys.argv[2]
here = os.getcwd()
src = open(RUN + "/bench/falsifier_verify.py", encoding="utf-8").read()
want = {"_only_availability", "_failing_assert_is_availability_probe", "_read_verdict"}
body = [n for n in ast.parse(src).body if (isinstance(n, ast.FunctionDef) and n.name in want)
        or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "_AVAILABILITY_CALLS" for t in n.targets))]
ns = {"re": re, "os": os, "ast": ast}
exec(compile(ast.Module(body, []), "falsifier_verify(real)", "exec"), ns)
real = ns["_read_verdict"]
staged = "/Users/georgejackson/CDSFL_review_targets/orchestrator_sim_20261225T234012Z"
state = json.load(open(LOGS + "/runner_state.json"))
E = state["registry"]["entries"]
pristine = open(RUN + "/bench/dm/_memory.py", encoding="utf-8").read()
env = dict(os.environ, TMPDIR=here + "/scratch/tmp", PYTHONDONTWRITEBYTECODE="1")
os.makedirs(here + "/scratch/tmp", exist_ok=True); os.makedirs(here + "/scratch/m", exist_ok=True)
WRAP = here + "/scratch/wrap_fals.py"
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
copies = {"orig": pristine}
for c, e in E.items():
    if e.get("corrected_copy"): copies[c] = e["corrected_copy"]
for k, text in copies.items():
    os.makedirs(f"{here}/scratch/m/{k}", exist_ok=True)
    open(f"{here}/scratch/m/{k}/_memory.py", "w", encoding="utf-8").write(text)
def verdict(i, k):
    code = E[i].get("falsifier_code") or ""
    if not code: return "NONE"
    d = f"{here}/scratch/m/{k}"
    code = code.replace(staged, d)
    snip = f"{d}/fals_{i}.py"; open(snip, "w", encoding="utf-8").write(code)
    try:
        p = subprocess.run([sys.executable, "-B", WRAP, d + "/_memory.py", snip], capture_output=True, text=True, cwd=d, env=env, timeout=60)
        return real(p.stdout, p.stderr, p.returncode, code, snip)
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
ids = sorted(E); t0 = time.time(); n = 0
# results are cached in keep/ by (sha of falsifier text, sha of target text), so a later turn only runs new pairs
import glob, hashlib
sha = lambda t: hashlib.sha256((t or "").encode()).hexdigest()[:16]
CACHE = {}
for fn in glob.glob(here + "/keep/turn_003_matrix_after_round_*.json"):
    CACHE.update(json.load(open(fn)).get("by_sha", {}))
V = {}; BY = {}
for i in ids:
    for k in copies:
        key = sha(E[i].get("falsifier_code")) + "|" + sha(copies[k])
        if key in CACHE: V[(i, k)] = CACHE[key]
        else: V[(i, k)] = verdict(i, k); n += 1
        BY[key] = V[(i, k)]
print(f"{n} new falsifier runs in {time.time()-t0:.0f} s ({len(V)-n} reused from keep/); {len(ids)} entries, {len(copies)-1} with a corrected copy")
base_bad = [i for i in ids if V[(i, "orig")] != "CONFIRMED"]
print("falsifier NOT CONFIRMED on the unchanged target (cannot be tested):", base_bad or "none")
self_bad = [i for i in ids if i in copies and V[(i, i)] != "REFUTED"]
print("own corrected copy does NOT silence own falsifier:", [(i, V[(i, i)]) for i in self_bad] or "none")
cures = {(j, i) for i in ids for j in copies if j not in ("orig", i) and V[(i, "orig")] == "CONFIRMED" and V[(i, j)] == "REFUTED"}
parent = {i: i for i in ids}
def find(x):
    while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
    return x
for j, i in cures: parent[find(i)] = find(j)
comp = {}
for i in ids: comp.setdefault(find(i), []).append(i)
rnd = lambda c: E[c]["open_since_round"]
maxr = max(rnd(c) for c in ids)
tool = [0] * (maxr + 1)
print("tool-linked components (earliest member first):")
for members in sorted(comp.values(), key=lambda m: min(m)):
    members.sort(key=lambda m: (rnd(m), m)); tool[rnd(members[0])] += 1
    print(f"   r{rnd(members[0])}  " + " ".join(f"{m}(r{rnd(m)})" for m in members))
raw = state["raw_counts"]; har = state["novelty_counts"]
print("per round  raw registrations:", raw, " harness novelty (gate reads this):", har, " tool-linked distinct defects:", tool)
# the harness's own links, checked against the same matrix
print("harness co-discovery links vs the matrix:")
tally = {}
for t in ids:
    for o in E[t].get("occasions") or []:
        d_ = o.get("from_canonical")
        if o.get("via") != "codiscovery" or not d_ or d_ == t: continue
        a = (t, d_) in cures; b = (d_, t) in cures
        dt = V.get((d_, t), "NO_COPY"); td = V.get((t, d_), "NO_COPY")
        if a or b: r = "SUPPORTED (one correction silences the other's falsifier)"
        elif dt == "CONFIRMED" and td == "CONFIRMED": r = "CONTRADICTED both ways (each still fires on the other's correction)"
        elif "CONFIRMED" in (dt, td): r = "contradicted one way, other way not testable"
        else: r = "not testable"
        tally[(o.get("round"), r.split(" (")[0])] = tally.get((o.get("round"), r.split(" (")[0]), 0) + 1
        print(f"   r{o.get('round')} {d_} -> {t} sim={o.get('similarity'):.2f}  D on T-corr={dt:9s} T on D-corr={td:9s} {r}")
print("tally:", {f"r{k[0]} {k[1]}": v for k, v in sorted(tally.items())})
json.dump({"V": {f"{i}|{k}": v for (i, k), v in V.items()}, "by_sha": BY, "tool_per_round": tool, "harness": har, "raw": raw},
          open(here + "/keep/turn_003_matrix_after_round_%02d.json" % state["completed_round"], "w"), indent=0)
