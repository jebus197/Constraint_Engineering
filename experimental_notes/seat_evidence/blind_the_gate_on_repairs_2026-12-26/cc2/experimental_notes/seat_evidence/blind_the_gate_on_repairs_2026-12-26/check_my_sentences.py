# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 37593bf6276b232962011c111ac57c37e4688a5316f943eac2e5602e12165cfa
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Falsifier for this seat's 3 corrected passages: each figure in them is recomputed by the seat's scripts, and the
check fails (AssertionError) if the analysis says anything else. Run from the repository root."""
import pathlib, re, subprocess, sys
D = "experimental_notes/seat_evidence/blind_the_gate_on_repairs_2026-12-26/"
run = lambda s: subprocess.run([sys.executable, "-B", D + s], capture_output=True, text=True, timeout=900).stdout
note = re.sub(r"\s+", " ", pathlib.Path("experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md").read_text())
a = run("earlier_refusals.py"); m = re.search(r"(\d+) REJECTED decisions in (\d+) earlier runs, (\d+) of them with A = 0", a)
total, a0 = int(m[1]), int(m[3])
assert f"its {total} refusals before were of repairs that did not apply or parse ({a0}) or added lint to a text ({total - a0})" in note
b = run("c0051_together.py")
assert "reviewed file: null runs with a false alarm within 300 steps, of 101: n=1 -> 101 | n=200 -> 0" in b
assert "repair: null runs with a false alarm within 300 steps, of 101: n=1 -> 101 | n=200 -> 101" in b
assert "a false alarm in 101 of 101 runs without drift, so the refusal was right" in note and "together they cure" not in note
c = run("only_yes_bounds.py"); k = int(re.search(r"counted by the analysis's rule (\d+)", c)[1]); w = int(re.search(r"every non-raising path: (\d+)", c)[1])
assert f"at least {k + w} of 1,138 are built so, {w} inside a block or a function" in note, (k, w)
g = pathlib.Path("experimental_notes/evidence/the_orchestrator_run_2026-12-26/gate_on_repairs.txt").read_text()
assert "threshold 0.5049: a repair that does not cure (0.6) passes" in g and "did not cure: 18 |" in g and "passed: 18" in g
assert "passes as the first of its class, 0.6 against 0.505: in September 18 of 18 did" in note
print("all corrected figures recomputed and found in the note:", total, a0, total - a0, "| 101 of 101 vs 0 | at least", k + w)
