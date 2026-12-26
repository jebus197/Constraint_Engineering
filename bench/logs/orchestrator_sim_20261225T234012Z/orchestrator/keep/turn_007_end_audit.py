"""Turn 7 end audit (Orchestrator-SIM). Read-only on the run; writes only under its own cwd (scratch/, keep/).
Q1: which CLOSED fixes did the closing fold (reference_runner_v3.py:14105-14159) put into LOGS/working/_memory.py,
    which did it refuse and why? The harness keeps those lists in memory only (_APPLY_BACK_CTX, never written to the
    report) and prints an id for gate refusals alone, so this REPLAYS the fold without the suite gate: the gate's
    2 refusals are taken from console.log. Check of the replay: its bytes must equal the working copy.
Q2: THE HONEST-END MEASUREMENT. Every registry falsifier is run on the unchanged target and on the folded copy.
    A defect is "still demonstrable" when its falsifier is CONFIRMED on both.
usage: python3 -I -B keep/turn_007_end_audit.py <run_root> <logs_dir>
"""
import ast, json, os, re, subprocess, sys, hashlib, glob, collections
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
E_now = state["registry"]["entries"]
E = (state.get("registry_before_the_close") or state["registry"])["entries"]   # the registry the fold read
pristine = open(RUN + "/bench/dm/_memory.py", encoding="utf-8").read()
working = open(LOGS + "/working/_memory.py", encoding="utf-8").read()
sha = lambda t: hashlib.sha256((t or "").encode()).hexdigest()
print("pristine sha", sha(pristine)[:12], " working sha", sha(working)[:12], " registry_before_the_close present:", "registry_before_the_close" in state)
con = open(LOGS + "/console.log", encoding="utf-8", errors="replace").read()
promoted = re.findall(r"apply-back PROMOTE (C\d{4})", con)
gate_rej = dict(re.findall(r"apply-back REJECT (C\d{4}): (.{0,60})", con))
# ---- Q1 replay
def parse_blocks(text):
    # line-for-line the state machine of parse_search_replace_blocks (reference_runner_v3.py:15501-15573), without
    # the path heuristic (every stored block here names the staged _memory.py) and without the shadow fallback
    out = []; lines = text.split("\n"); i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith("<<<<") and "SEARCH" in ln.upper():
            i += 1; s = []; ok = False
            while i < len(lines):
                st = lines[i].rstrip()
                if st == "====" or st.startswith("==== "): i += 1; ok = True; break
                s.append(lines[i]); i += 1
            if not ok: continue
            r = []; ok = False
            while i < len(lines):
                if lines[i].strip().startswith(">>>>"): i += 1; ok = True; break
                r.append(lines[i]); i += 1
            if not ok: continue
            if "\n".join(s): out.append(("\n".join(s), "\n".join(r)))
        else: i += 1
    return out
cur = pristine; fold = {}
for cid in sorted(E):
    e = E[cid]
    if e["status"] != "CLOSED": fold[cid] = "NOT OFFERED (status %s when the fold ran)" % e["status"]; continue
    pf = e.get("proposed_fix") or ""
    if not pf: fold[cid] = "SKIPPED, no stored fix (silent: not counted, not logged)"; continue
    blocks = parse_blocks(pf)
    if not blocks: fold[cid] = "REFUSED no_parseable_block (id not logged)"; continue
    mod = cur; why = None
    for s, r in blocks:
        if s not in mod: why = "search_not_found"; break
        if mod.count(s) > 1: why = "search_ambiguous"; break
        mod = mod.replace(s, r, 1)
    if why: fold[cid] = "REFUSED %s (id not logged)%s" % (why, "" if s in pristine else " [search text is not in the unchanged target either]"); continue
    if cid in gate_rej: fold[cid] = "REFUSED by the gate: " + gate_rej[cid]; continue
    cur = mod; fold[cid] = "FOLDED"
mine = [c for c in sorted(fold) if fold[c] == "FOLDED"]
print("replay folded", len(mine), "| console PROMOTE", len(promoted), "| same ids:", mine == promoted, "| replay bytes == working copy:", cur == working)
tal = collections.Counter(v.split(" (")[0].split(":")[0] for v in fold.values()); print("fold tally:", dict(tal))
# ---- Q2 falsifiers on both
env = dict(os.environ, TMPDIR=here + "/scratch/tmp", PYTHONDONTWRITEBYTECODE="1")
os.makedirs(here + "/scratch/tmp", exist_ok=True)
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
def run(code, text, tag):
    d = f"{here}/scratch/e/{tag}"; os.makedirs(d, exist_ok=True)
    open(d + "/_memory.py", "w", encoding="utf-8").write(text)
    code = code.replace(staged, d); snip = d + "/fals.py"; open(snip, "w", encoding="utf-8").write(code)
    try:
        p = subprocess.run([sys.executable, "-B", WRAP, d + "/_memory.py", snip], capture_output=True, text=True, cwd=d, env=env, timeout=60)
        return real(p.stdout, p.stderr, p.returncode, code, snip), (p.stdout + p.stderr).strip().splitlines()[-1:] or [""]
    except subprocess.TimeoutExpired:
        return "TIMEOUT", [""]
rows = []; out = {}
for cid in sorted(E_now):
    e = E_now[cid]; code = e.get("falsifier_code") or ""
    if not code: rows.append((cid, "NONE", "NONE", "")); continue
    a, _ = run(code, pristine, cid + "_orig"); b, last = run(code, working, cid + "_work")
    rows.append((cid, a, b, last[0][:110]))
print("\nid     status-now  fold-outcome | falsifier on unchanged target -> on folded copy")
still = []; cured = []; other = []
for cid, a, b, last in rows:
    e = E_now[cid]; f = fold.get(cid, "?")
    print(f"{cid} {e['status'][:11]:11s} r{e['open_since_round']} {a:9s} -> {b:9s} | {f[:70]}" + (f" | {last}" if b not in ("REFUTED", "CONFIRMED", "NONE") else ""))
    out[cid] = {"status": e["status"], "fold": f, "on_target": a, "on_folded": b}
    if a == "CONFIRMED" and b == "CONFIRMED": still.append(cid)
    elif a == "CONFIRMED" and b == "REFUTED": cured.append(cid)
    else: other.append((cid, a, b))
print(f"\nDEMONSTRABLE on the unchanged target: {sum(1 for r in rows if r[1]=='CONFIRMED')} of {len(rows)}")
print(f"SILENT on the folded copy (cured there): {len(cured)}")
print(f"STILL FIRES on the folded copy: {len(still)} -> {still}")
print(f"neither (no falsifier, or the falsifier breaks on the folded copy): {other}")
for lab, pred in (("FOLDED", lambda c: fold.get(c) == "FOLDED"), ("not folded", lambda c: fold.get(c) != "FOLDED")):
    ss = [c for c in still if pred(c)]; cc = [c for c in cured if pred(c)]
    print(f"  {lab:10s}: still fires {len(ss)} {ss} | cured {len(cc)}")
json.dump({"fold": fold, "falsifiers": out, "still_fires_on_folded": still, "cured_on_folded": cured, "other": other,
           "working_sha": sha(working), "pristine_sha": sha(pristine), "replay_equals_working": cur == working},
          open(here + "/keep/turn_007_end_audit.json", "w"), indent=1)
