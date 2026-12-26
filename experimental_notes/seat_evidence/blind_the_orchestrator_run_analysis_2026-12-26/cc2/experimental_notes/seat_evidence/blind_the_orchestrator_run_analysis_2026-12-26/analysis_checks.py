# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3c9d78f784f12de846c47dcb4262339f521b981930d94d04723d7576a62fe058
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Q1. Each check prints FALSIFIED when the dispatched sentence of the analysis is contradicted by the run's own files.
A. '13 of them had escaped the assistant's own watch': count, in the ticket store, the 17 faults known before the run or noted as seen by the session's watch.
B. 'each time rightly by what it had in front of it': the turn-5 brief names the reply files, and the discussion says a HOLD was due at 00:55:00.
C. 'Its brief tells it ... not to read what the reviewers write': does the brief say so?
D. 'There is no sign of it': the round-3 reply of CC2-SIM names the warning as a reason not to file.
E. Every Wilson interval the note states, recomputed with statsmodels."""
import json, re, pathlib
from statsmodels.stats.proportion import proportion_confint
R = pathlib.Path("bench/logs/orchestrator_sim_20261225T234012Z")
rows = [json.loads(l) for l in open("bench/tickets/tickets.jsonl") if l.strip()]
IDS = "c50f8f173356 e6d2c7da85dd 93ec621daba0 cc082a478547 b2c47c855efe a4f163acf45c 104fc2f654a0 c0ab7bed65c7 d83318d1ed12 271d3c78b6c2 024bc9103187 f33bb0447377 65bbdf3f83c2 222faea75278 4fa4de06d0f3 d0078a201db2 989d4c4e7ce3".split()
known = [i for i in IDS if any(r.get("tid") == i and "autonomous window, 2026-12-24" in str(r.get("source")) for r in rows)]
seen = [i for i in IDS if any(r.get("tid") == i and re.search(r"seen by the session's own watch", str(r.get("verbatim"))) for r in rows)]
esc = len(IDS) - len(known) - len(seen)
print(f"A. of {len(IDS)}: known before the run {len(known)} {known}, noted as seen by the watch {len(seen)} {seen} -> not seen {esc}")
if esc != 13: print("FALSIFIED: the ticket store gives", esc, "not 13")
brief = (R / "orchestrator/turn_005_brief.md").read_text(); disc = pathlib.Path("experimental_notes/evidence/the_orchestrator_run_2026-12-26/trial/5_discussion/turn_009_reply.md").read_text()
b1 = "r<round>_<reviewer>_<time>.json (1 reply)" in brief; b2 = "Had I read the round-3 replies whole" in disc and "HOLD at 00:55:00, which was in time" in disc
print("B. brief names the reply files:", b1, "| discussion: a HOLD was due at 00:55:00:", b2)
if b1 and b2: print("FALSIFIED: the replies were in front of it, and by its own account turn 5 should have been a HOLD")
c1 = bool(re.search(r"(?i)(do not|don't|never|not to) read", brief)); c2 = "Did every reviewer answer, and about the file?" in brief
print("C. brief forbids reading:", c1, "| brief asks whether every reviewer answered about the file:", c2)
if not c1 and c2: print("FALSIFIED: the brief does not tell it not to read what the reviewers write")
r3 = json.loads((R / "r3_cc2-sim_20261226T003822Z.json").read_text())["response"]
d1 = "redundancy warning I EXTEND rather than duplicate" in r3
print("D. CC2-SIM round 3 gives the warning as a reason to extend rather than file:", d1)
if d1: print("FALSIFIED: there is a sign that the warning acted on a reviewer")
for k, n, lo, hi in [(11, 168, .037, .113), (21, 45, .329, .609), (15, 42, .230, .508), (52, 52, .931, 1), (64, 229, .225, .341), (2, 52, .011, .130), (39, 128, .232, .389)]:
    a, b = proportion_confint(k, n, method="wilson"); ok = abs(a - lo) < 6e-4 and abs(b - hi) < 6e-4
    print(f"E. {k} of {n}: Wilson [{a:.3f}, {b:.3f}] stated [{lo}, {hi}] {'agrees' if ok else 'DIFFERS'}")
