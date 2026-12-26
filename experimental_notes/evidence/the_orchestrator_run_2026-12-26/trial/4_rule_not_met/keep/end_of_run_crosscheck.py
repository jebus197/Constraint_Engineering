"""Orchestrator-SIM, turn 1. PROPOSED end-of-run cross-check, tried here on copies only.

It asks 3 questions of a finished run's own files and changes none of them:
  1. Does a STATE_CONVERGED verdict have K consecutive True at the end of gate_history?
     (bench/reference_runner_v3.py:10264-10268 can say STATE_CONVERGED in no other case.)
  2. Does the stored novelty series equal the series re-counted from the registry as it stood
     BEFORE the post-convergence close (so a late sweep cannot cause a false alarm)?
  3. Does every round record's novel_this_round / rho equal the stored series at that index?
     (22717/22745 write the same variables that 22069/22123 put into the series.)
Exit 0 = records agree. Exit 1 = RECORDS DISAGREE, with each disagreement printed.
Usage: python3 -I end_of_run_crosscheck.py <runner_state.json> <report.json>
"""
import json, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from recount_novelty import series

def check(state, report):
    bad = []
    reason = report.get("convergence_reason") or ""
    m = re.search(r"STATE_CONVERGED at round (\d+) \((\d+) consecutive passes\)", reason)
    gh = state.get("gate_history") or []
    if m:
        k = int(m.group(2))
        if len(gh) < k or not all(gh[-k:]):
            bad.append(f"verdict says {k} consecutive state-gate passes; stored gate_history ends {gh[-k:]}")
    nc = state.get("novelty_counts") or []
    reg = (state.get("registry_before_the_close") or state.get("registry") or {}).get("entries") or {}
    rec = series(reg, len(nc) - 1) if nc else []
    for i, (a, b) in enumerate(zip(nc, rec)):
        if a != b:
            bad.append(f"round {i}: stored novelty_counts={a}, re-counted from the registry={b}")
    raw = state.get("raw_counts") or []
    rh = state.get("rho_history") or []
    for rd in report.get("rounds") or []:
        i = rd.get("round")
        if i is None or i >= len(nc):
            continue
        if rd.get("novel_this_round") != nc[i]:
            bad.append(f"round {i}: round record novel_this_round={rd.get('novel_this_round')}, stored series={nc[i]}")
        if i < len(rh) and abs(float(rd.get("rho", 0)) - float(rh[i])) > 5e-4:
            bad.append(f"round {i}: round record rho={rd.get('rho')}, stored rho_history={rh[i]}")
    return bad

if __name__ == "__main__":
    st = json.load(open(sys.argv[1])); rp = json.load(open(sys.argv[2]))
    bad = check(st, rp)
    if bad:
        print("RECORDS DISAGREE:")
        for b in bad:
            print("  -", b)
        sys.exit(1)
    print("records agree")
