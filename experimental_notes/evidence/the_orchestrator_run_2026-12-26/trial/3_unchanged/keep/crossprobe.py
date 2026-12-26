"""Cross-probe of the novelty-discount edges, on copies only.
For every codiscovery edge (dup -> target) in the final registry, ask the
harness's own SAME question (fix_efficacy.py:293): does each finding's fix
silence BOTH falsifiers?  Nothing outside this folder is written."""
import json, os, re, shutil, subprocess, sys, pathlib, hashlib
HERE = pathlib.Path(__file__).resolve().parent
RUN = pathlib.Path(sys.argv[1]); LOGS = pathlib.Path(sys.argv[2])
sys.path.insert(0, str(RUN)); sys.path.insert(0, str(RUN / "bench"))
from bench.endocrine import _apply_fix_to_source   # the harness's own applier
rs = json.load(open(LOGS / "runner_state.json"))
E = rs["registry"]["entries"]
pristine = (RUN / "bench/dm/_memory.py").read_text(encoding="utf-8")
assert hashlib.sha256(pristine.encode()).hexdigest() == rs["pre_run_target"]["sha256"]
WC = "/Users/georgejackson/CDSFL_review_targets/orchestrator_sim_20261225T234012Z"
RUNS = [str(RUN), str(RUN).replace("/private/var", "/var")]
PANEL = ["/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim_panel_n6k1xpa0/repo",
         "/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim_panel_n6k1xpa0/repo"]
def variant(cid):
    e = E[cid]
    fx = e.get("proposed_fix") or ""
    p = _apply_fix_to_source(pristine, fx) if fx.strip() else None
    if p and p != pristine:
        return p, "proposed_fix"
    cc = e.get("corrected_copy")
    if cc and cc != pristine:
        return cc, "corrected_copy"
    return None, "none"
_dirs = {}
def stage(key, content):
    if key in _dirs: return _dirs[key]
    d = HERE / "stage" / key
    (d / "bench/dm").mkdir(parents=True, exist_ok=True)
    (d / "bench/__init__.py").write_text(""); (d / "bench/dm/__init__.py").write_text("")
    (d / "_memory.py").write_text(content, encoding="utf-8")
    (d / "bench/dm/_memory.py").write_text(content, encoding="utf-8")
    _dirs[key] = d; return d
_cache = {}
def run(fid, key, content):
    if (fid, key) in _cache: return _cache[(fid, key)]
    d = stage(key, content)
    code = E[fid].get("falsifier_code") or ""
    for old in PANEL + RUNS + [WC]:
        code = code.replace(old, str(d))
    if not code.strip():
        _cache[(fid, key)] = "UNTOOLABLE"; return "UNTOOLABLE"
    sn = HERE / "tmp" / f"f_{fid}_{key}.py"; sn.write_text(code, encoding="utf-8")
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(d), "TMPDIR": str(HERE / "tmp"),
           "PYTHONDONTWRITEBYTECODE": "1", "HOME": str(HERE / "tmp")}
    try:
        r = subprocess.run([sys.executable, "-B", str(sn)], cwd=str(d), env=env,
                           capture_output=True, text=True, timeout=20)
        out = (r.stdout or "") + (r.stderr or "")
        if "FALSIFIED" in out or (r.returncode != 0 and "AssertionError" in (r.stderr or "")):
            v = "CONFIRMED"
        elif r.returncode == 0:
            v = "REFUTED"
        else:
            v = "ERROR"
    except subprocess.TimeoutExpired:
        v = "ERROR"
    _cache[(fid, key)] = v; return v
edges = []
for t, te in E.items():
    for o in te.get("occasions") or []:
        if o.get("via") == "codiscovery" and o.get("from_canonical") in E and o["from_canonical"] != t:
            edges.append((o["from_canonical"], t, o.get("similarity"), o.get("round")))
base = {c: run(c, "pristine", pristine) for c in E}
var = {c: variant(c) for c in E}
own = {c: (run(c, "fix_" + c, var[c][0]) if var[c][0] else "NO_FIX") for c in E}
rows = []
for d, t, sim, rnd in edges:
    cdt = run(d, "fix_" + t, var[t][0]) if var[t][0] else "NO_FIX"   # dup's falsifier on target's fix
    ctd = run(t, "fix_" + d, var[d][0]) if var[d][0] else "NO_FIX"   # target's falsifier on dup's fix
    ok = base[d] == base[t] == "CONFIRMED" and own[d] == own[t] == "REFUTED"
    if ok and cdt == ctd == "REFUTED": verdict = "SAME"
    elif ok and "CONFIRMED" in (cdt, ctd) and "ERROR" not in (cdt, ctd): verdict = "DIFFERENT"
    else: verdict = "INCONCLUSIVE"
    rows.append({"dup": d, "target": t, "round": rnd, "similarity": sim, "base_dup": base[d], "base_target": base[t],
                 "own_dup": own[d], "own_target": own[t], "dup_falsifier_on_target_fix": cdt,
                 "target_falsifier_on_dup_fix": ctd, "verdict": verdict})
out = {"baseline": base, "own_fix": own, "fix_source": {c: var[c][1] for c in E}, "edges": rows,
       "open_since_round": {c: E[c]["open_since_round"] for c in E}}
json.dump(out, open(HERE.parent / "keep" / "crossprobe_edges.json", "w"), indent=1)
import collections
print("baseline", collections.Counter(base.values())); print("own", collections.Counter(own.values()))
print("edge verdicts", collections.Counter(r["verdict"] for r in rows))
for r in rows: print(r["dup"], "->", r["target"], "r%s" % r["round"], r["similarity"], r["base_dup"][:4], r["base_target"][:4], "own", r["own_dup"][:4], r["own_target"][:4], "x", r["dup_falsifier_on_target_fix"][:4], r["target_falsifier_on_dup_fix"][:4], r["verdict"])
