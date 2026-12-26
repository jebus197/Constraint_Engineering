# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: db39205e0b7da2483452ca089ddd529c11e7d69c975c253c87f87d7f9830fddc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Does score_o2 (the lines changed on 25 December) call a run HOLDS only when both stop rules agreed?

Imports the REAL scorer and runs score_o2 on every archived run folder. For each it compares the verdict with the report's own
convergence_reason. FALSIFIED is printed when at least 1 run is scored HOLDS although its report names an end that is no
agreement of both stop rules (a halt, a stall, a churn stop, used-up rounds). Reads only; starts nothing."""
import collections, importlib.util, json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("scorer", REPO / "scripts/score_the_orchestrator_arm_2026-11-03.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
kinds, wrong, several = collections.Counter(), [], 0
for run in sorted(p for p in m.LOGS.glob("*") if p.is_dir()):
    o = m.score_o2(run)
    if o["verdict"] == "NOT SCORABLE": kinds["NOT SCORABLE", "-"] += 1; continue
    reason = str(o.get("ended") or "")
    kind = (re.match(r"[A-Z_ ]+", reason) or [""])[0].strip()[:34] if reason else "(no reason)"
    kinds[o["verdict"], kind] += 1
    several += len(list(run.glob("*_report.json"))) > 1
    if o["verdict"] == "HOLDS" and not reason.startswith("BOTH GATES AGREE"):
        wrong.append((run.name, o["converged_at"], reason[:110]))
for (v, k), n in sorted(kinds.items()): print(f"  {v:13s} | {k:36s} | {n}")
print("run folders with more than 1 *_report.json:", several)
print("scored HOLDS although the report's reason is not BOTH GATES AGREE:", len(wrong))
for w in wrong[:12]: print("   ", w)
if wrong: print("FALSIFIED")
