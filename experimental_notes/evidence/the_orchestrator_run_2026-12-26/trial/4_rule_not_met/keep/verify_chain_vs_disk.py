"""Orchestrator-SIM, turn 1. Do the files on disk still hash to what the run sealed?

Re-derives each sealed payload hash the way bench/reference_runner_v3.py:23866-23899 made it
(floats as f"{x:.6g}" text, then sha256 of sorted compact JSON) and compares with
experiment_chain.json. Reads only; imports nothing from the harness.
Usage: python3 -I verify_chain_vs_disk.py <logs_dir>
"""
import json, hashlib, pathlib, sys

def text(x):
    if isinstance(x, float):
        return f"{x:.6g}"
    if isinstance(x, dict):
        return {k: text(v) for k, v in x.items()}
    if isinstance(x, list):
        return [text(v) for v in x]
    return x

def h(o):
    return "sha256:" + hashlib.sha256(
        json.dumps(o, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

d = pathlib.Path(sys.argv[1])
recs = json.load(open(d / "experiment_chain.json"))["records"]
same, differ = [], []
for r in recs:
    b = r["sealed_body"]
    if b.get("storage_mode") != "hash_only":
        continue
    fn = b["metadata"]["source_file"]
    on_disk = h(text(json.loads((d / fn).read_text(encoding="utf-8"))))
    (same if on_disk == b["payload_hash"] else differ).append(fn)
print("reply/round files sealed by hash:", len(same) + len(differ))
print("  still identical to what was sealed:", len(same))
print("  DIFFERENT from what was sealed:", len(differ), differ)
rep_sealed = recs[-1]["sealed_body"]["payload"]
rep_disk = text(json.load(open(d / "b20_memory_report.json")))
for k in ("rho_history", "rho_novelty_counts", "rho_raw_counts", "converged_at", "convergence_reason"):
    print(f"  report.{k}: sealed == disk ?", rep_sealed.get(k) == rep_disk.get(k), "| sealed:", str(rep_sealed.get(k))[:70])
print("  report.rounds: sealed == disk ?", rep_sealed.get("rounds") == rep_disk.get("rounds"))
for i, (a, b2) in enumerate(zip(rep_sealed.get("rounds", []), rep_disk.get("rounds", []))):
    dk = [k for k in set(a) | set(b2) if a.get(k) != b2.get(k)]
    if dk:
        print("    round", i, "keys differing:", dk)
