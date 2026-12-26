# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9d8b649fa3b0a5668e9fdc411e6a1a3534ce47f1b3259ed34f995f3c96ff0d80
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Q4: what the 25 December lines of score_o2 decide across every archived run that has a report.
Prints, per verdict, the distinct first words of convergence_reason, and flags HOLDS on a reason that is not convergence."""
import importlib.util, pathlib, collections, sys
spec = importlib.util.spec_from_file_location("sc", "scripts/score_the_orchestrator_arm_2026-11-03.py")
sc = importlib.util.module_from_spec(spec); spec.loader.exec_module(sc)
runs = sorted({p.parent for p in pathlib.Path("bench/logs").glob("*/runner_state.json")})
tab = collections.Counter(); odd = []; state_has = 0
for r in runs:
    o = sc.score_o2(r); st = sc._state(r)
    state_has += st.get("converged_at") is not None
    reason = str(o.get("ended") or "")[:40]
    tab[(o["verdict"], reason.split(":")[0].split(" [")[0][:32])] += 1
    if o["verdict"] == "HOLDS" and not any(w in reason.upper() for w in ("CONVERG", "AGREE")):
        odd.append((r.name, o.get("converged_at"), reason))
print("runs with runner_state.json:", len(runs), "| converged_at in runner_state.json:", state_has)
for k, v in sorted(tab.items()): print(v, k)
print("HOLDS on a reason that names no convergence:", odd)
