"""Is the behaviour the sweep demonstrated on C0048/C0049 (load() raising on non-dict JSON) cured by ANY registered fix?"""
import json, os, subprocess, sys, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
RUN = pathlib.Path(sys.argv[1]); LOGS = pathlib.Path(sys.argv[2])
sys.path.insert(0, str(RUN)); sys.path.insert(0, str(RUN / "bench"))
from bench.endocrine import _apply_fix_to_source
E = json.load(open(LOGS / "runner_state.json"))["registry"]["entries"]
pristine = (RUN / "bench/dm/_memory.py").read_text(encoding="utf-8")
def runf(code, content, tag):
    d = HERE / "st" / tag; (d / "bench/dm").mkdir(parents=True, exist_ok=True)
    for p in ("bench/__init__.py", "bench/dm/__init__.py"): (d / p).write_text("")
    for p in ("_memory.py", "bench/dm/_memory.py"): (d / p).write_text(content, encoding="utf-8")
    sn = HERE / "tmp" / f"{tag}.py"; sn.write_text(code, encoding="utf-8")
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(d), "TMPDIR": str(HERE / "tmp"), "PYTHONDONTWRITEBYTECODE": "1", "HOME": str(HERE / "tmp"), "CDSFL_TARGET_ROOT": str(d)}
    r = subprocess.run([sys.executable, "-B", str(sn)], cwd=str(d), env=env, capture_output=True, text=True, timeout=20)
    out = r.stdout + r.stderr
    return "CONFIRMED" if ("FALSIFIED" in out or (r.returncode and "AssertionError" in r.stderr)) else ("REFUTED" if r.returncode == 0 else "ERROR"), out.strip().splitlines()[0][:110] if out.strip() else ""
code = E["C0049"]["falsifier_code"]
print("pristine:", runf(code, pristine, "p"))
silencers = []
for c, e in E.items():
    fx = e.get("proposed_fix") or ""
    p = _apply_fix_to_source(pristine, fx) if fx.strip() else None
    src = "proposed_fix"
    if not p or p == pristine:
        p = e.get("corrected_copy"); src = "corrected_copy"
    if not p or p == pristine: continue
    v, first = runf(code, p, "x" + c)
    if v != "CONFIRMED": silencers.append((c, src, v, e.get("corrected_copy_source")))
print("registered fixes under which the C0049 falsifier stops firing:", silencers)
print("descriptions mentioning non-dict top level:", [c for c, e in E.items() if re.search(r"non-dict|not a (JSON )?(dict|object)|top-level|\[1, ?2, ?3\]|isinstance\(data, dict\)", e["description"])])
