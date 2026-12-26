"""Is the copy the run's folder, apart from what was taken out on purpose? Does its seal verify, and do the 42 files match it?"""
import filecmp, json, os, pathlib, sys
T = pathlib.Path(sys.argv[1]); N = "orchestrator_sim_20261225T234012Z"; R = T / "run/bench/logs" / N; H = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering/bench/logs") / N
os.environ["CDSFL_SHADOW_LOG_DIR"] = "/private/tmp/claude-501/s/120065207919/scratchpad/b20"; sys.path.insert(0, str(T / "run"))
from bench.evidence import EvidenceStore
import bench.verification_chain as VC
def text(x):
    if isinstance(x, float): return f"{x:.6g}"
    if isinstance(x, dict): return {k: text(w) for k, w in x.items()}
    if isinstance(x, list): return [text(w) for w in x]
    return x
v = EvidenceStore.from_chain_file(str(R / "experiment_chain.json")).verify(); seen = [0, 0]
for r in json.loads((R / "experiment_chain.json").read_text())["records"]:
    b = r["sealed_body"]; src = (b.get("metadata") or {}).get("source_file")
    if src: seen[VC.sha256_digest(VC.canonical_json(text(json.loads((R / src).read_text()))).encode()) == b["payload_hash"]] += 1
a = {str(f.relative_to(H)) for f in H.rglob("*") if f.is_file()}; b = {str(f.relative_to(R)) for f in R.rglob("*") if f.is_file()}
diff = sorted(x for x in a & b if not filecmp.cmp(H / x, R / x, shallow=False)); late = sorted(x for x in a & b if abs((H / x).stat().st_mtime - (R / x).stat().st_mtime) > 1)
print("seal:", v, "| files that match it:", seen[1], "of", sum(seen), "| missing:", len(a - b), sorted(x for x in a - b if not x.startswith("orchestrator/"))[:4], "| extra:", sorted(b - a)[:4], "| different:", diff, "| other time:", late[:6])
assert v[0] and seen == [0, 42]
