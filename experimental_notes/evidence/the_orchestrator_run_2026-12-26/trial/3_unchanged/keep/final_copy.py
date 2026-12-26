"""Run every registered falsifier against the run's FINAL working copy (23 fixes folded in), on a copy here."""
import json, os, subprocess, sys, pathlib, collections
HERE = pathlib.Path(__file__).resolve().parent
RUN = pathlib.Path(sys.argv[1]); LOGS = pathlib.Path(sys.argv[2])
E = json.load(open(LOGS / "runner_state.json"))["registry"]["entries"]
final = (LOGS / "working/_memory.py").read_text(encoding="utf-8")
WC = "/Users/georgejackson/CDSFL_review_targets/orchestrator_sim_20261225T234012Z"
OLD = ["/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim_panel_n6k1xpa0/repo",
       "/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim_panel_n6k1xpa0/repo",
       str(RUN), str(RUN).replace("/private/var", "/var"), WC]
d = HERE / "stage_final"; (d / "bench/dm").mkdir(parents=True, exist_ok=True)
for p in ("bench/__init__.py", "bench/dm/__init__.py"): (d / p).write_text("")
for p in ("_memory.py", "bench/dm/_memory.py"): (d / p).write_text(final, encoding="utf-8")
res = {}
for c, e in E.items():
    code = e.get("falsifier_code") or ""
    for o in OLD: code = code.replace(o, str(d))
    sn = HERE / "tmp" / f"final_{c}.py"; sn.write_text(code, encoding="utf-8")
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(d), "TMPDIR": str(HERE / "tmp"),
           "PYTHONDONTWRITEBYTECODE": "1", "HOME": str(HERE / "tmp")}
    try:
        r = subprocess.run([sys.executable, "-B", str(sn)], cwd=str(d), env=env, capture_output=True, text=True, timeout=20)
        out = (r.stdout or "") + (r.stderr or "")
        res[c] = ("CONFIRMED" if ("FALSIFIED" in out or (r.returncode and "AssertionError" in r.stderr))
                  else "REFUTED" if r.returncode == 0 else "ERROR:" + (r.stderr.strip().splitlines() or ["?"])[-1][:90])
    except subprocess.TimeoutExpired:
        res[c] = "ERROR:timeout"
json.dump(res, open(HERE.parent / "keep" / "falsifiers_on_final_working_copy.json", "w"), indent=1)
print(collections.Counter(v.split(":")[0] for v in res.values()))
for c, v in res.items():
    if v != "REFUTED": print(c, E[c]["severity"], E[c]["source_model"], (E[c].get("fix_efficacy") or {}).get("outcome", "-"), "|", v)
