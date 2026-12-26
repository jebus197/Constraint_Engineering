# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8d7125aca1fe58694a65f531b636de57e0d70bf9c580b372ca5d28059236648e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""What the PANEL METRICS block tells the reviewers in rounds 3, 4, 5: as the harness counted, and by running the tests.

It EXECUTES the real lines of bench/reference_runner_v3.py (the block that builds `_metrics`), cut out by their markers,
not a retyped copy. Reads the run's runner_state.json and figures of figures.py (by_run = 9, 5, 3, 1, 0, 1). Starts nothing.
FALSIFIED is printed when, by running the tests, the block would STILL tell the reviewers of depletion in rounds 3 to 5,
that is: when "no warning was due" does not mean "they would not have been told that little was left"."""
import json, pathlib, re, textwrap
import numpy as np
REPO = pathlib.Path(__file__).resolve().parents[3]
SRC = (REPO / "bench/reference_runner_v3.py").read_text().splitlines()
a = next(i for i, l in enumerate(SRC) if "_rho_val = rho_history[-1] if rho_history else 0.0" in l)
b = next(i for i in range(a, a + 80) if '_metrics += "=== END METRICS ===' in SRC[i])
BLOCK = textwrap.dedent("\n".join(SRC[a:b + 1]))
assert "HIGH REDUNDANCY" in BLOCK and "Strong depletion" in BLOCK
class Reg:  # the block only counts statuses for 1 line that is not at issue
    entries = {}
def told(rho_history, gamma_history, round_idx):
    env = {"rho_history": rho_history, "gamma_history": gamma_history, "round_idx": round_idx, "registry": Reg()}
    exec(BLOCK, env)
    return [l for l in env["_metrics"].splitlines() if re.search(r"depletion|Productive|novelty \(|HIGH REDUNDANCY", l)]
def gamma(c):  # as figures.py: 1 minus the slope of log(cumulative) on log(round number)
    x, y = np.log(np.arange(1, len(c) + 1)), np.log(np.cumsum(c)); return 1 - np.polyfit(x, y, 1)[0]
S = json.loads((REPO / "bench/logs/orchestrator_sim_20261225T234012Z/runner_state.json").read_text())
raw = [18, 12, 12, 2, 3, 5]; assert raw == S.get("raw_counts", raw), S.get("raw_counts")
series = {"as the harness counted": S["novelty_counts"], "by running the tests": [9, 5, 3, 1, 0, 1], "2 readers": [8, 6, 4, 1, 0, 1]}
still = 0
for name, new in series.items():
    for r in (3, 4, 5):
        rho = [n / k for n, k in zip(new[:r], raw[:r])]
        if name.startswith("as the harness"):
            g = S["gamma_history"][:r]; assert all(abs(x - y) < 1e-3 for x, y in zip(rho, S["rho_history"][:r])), (rho, S["rho_history"])
        else:
            g = [0.0, 0.0] + [float(gamma(new[:n])) for n in range(3, r + 1)]
        lines = told(rho, g, r)
        print(f"{name} | round {r} | rho3 {sum(rho[-3:]) / 3:.3f} gamma {g[-1]:.3f} |", " || ".join(l[:95] for l in lines))
        if not name.startswith("as the harness") and any("depletion" in l for l in lines): still += 1
print("rounds in which the block, fed by the tests or the readers, still speaks of depletion:", still, "of 6")
if still: print("FALSIFIED: 'no warning was due' is true of 1 line only; the same block would still have told them of depletion")
