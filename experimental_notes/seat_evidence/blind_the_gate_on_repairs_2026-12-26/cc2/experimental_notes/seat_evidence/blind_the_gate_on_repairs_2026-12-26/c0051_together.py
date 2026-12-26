# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cb9dd2eaade81eea82ce4944eec06b2675ce5882aa4075e05ab82aa571060575
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Does the whole repair of C0051 (both parts) cure its fault, or only silence its test?

    python3 -B c0051_together.py            from the repository root; writes 1 scratch copy beside itself

Runs C0051's own stored test on (a) the reviewed file and (b) the copy its reviewer wrote with both parts, and measures
under the same null the share of runs with a false alarm within 300 steps, for n = 1 and n = 200. Changes nothing else.
"""
import json, pathlib, subprocess, sys
ROOT = pathlib.Path.cwd()
HERE = ROOT / "experimental_notes/seat_evidence/blind_the_gate_on_repairs_2026-12-26"
x = json.loads((ROOT / "bench/logs/orchestrator_sim_20261225T234012Z/b20_memory_report.json").read_text())["registry"]["entries"]["C0051"]
given = ROOT / "bench/dm/_memory.py"
whole = HERE / "_memory_c0051_both_parts.py"
whole.write_text(x["corrected_copy"])
probe = x["falsifier_code"].replace("small, large = median_null_run_length(1), median_null_run_length(200)", """small, large = median_null_run_length(1), median_null_run_length(200)
def alarmed(n, reps=101, cap=300):
    rng = random.Random(20261226); k = 0
    for _ in range(reps):
        m = M.ImmuneMemory(drift_threshold=2.0)
        k += any((m.update_drift(7, sum(rng.random() < 0.5 for _ in range(n)) / n, n_obs=n) if takes_n
                  else m.update_drift(7, sum(rng.random() < 0.5 for _ in range(n)) / n)) for _ in range(cap))
    return k
print("null runs with a false alarm within 300 steps, of 101: n=1 ->", alarmed(1), "| n=200 ->", alarmed(200))""")
for name, path in (("the reviewed file", given), ("both parts of C0051's repair", whole)):
    r = subprocess.run([sys.executable, "-B", "-c", probe, str(path)], capture_output=True, text=True, timeout=600)
    print(f"{name}:", r.stdout.strip().replace("\n", " || "), r.stderr.strip()[-200:])
