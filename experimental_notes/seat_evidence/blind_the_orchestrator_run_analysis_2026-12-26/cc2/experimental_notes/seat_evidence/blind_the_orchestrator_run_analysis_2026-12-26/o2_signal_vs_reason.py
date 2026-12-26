# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7b271ff00b7608d2803e127f7512d594bad4fd03b951ac7d5396dee2394129f8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Q4: for every archived run whose report carries converged_at, set the report's reason beside the harness's own
completion_signal.json status, to choose between a negative list, a positive reason test and the signal."""
import json, pathlib, collections
tab = collections.Counter()
for st in sorted(pathlib.Path("bench/logs").glob("*/runner_state.json")):
    r = st.parent; rep = {}
    for pat in ("*_report.json", "*report*.json"):
        fs = sorted(r.glob(pat))
        if fs:
            try: rep = json.loads(fs[0].read_text(errors="replace")); break
            except Exception: pass
    if rep.get("converged_at") is None: continue
    try: sig = json.loads((r / "completion_signal.json").read_text()).get("status")
    except Exception: sig = "NO SIGNAL FILE"
    reason = str(rep.get("convergence_reason") or "")
    tab[(sig, reason.split(":")[0].split(" (")[0].split(" at ")[0][:30])] += 1
for k, v in sorted(tab.items(), key=str): print(v, k)
