# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 06b91213943fbc21d589a98391045072f7db858fcf2f95189ef368f7557fafd4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(c): over every archived report with a register (complete list), the closures that stand on
a verified repair alone (`bugzilla_verified`, and the finding's own test never said CONFIRMED),
by month; and, in the runs since October, the findings that a vote would now leave CORROBORATED
with a repair that can be read: the ones the door is open for. Run: python3 <this file>"""
import collections, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[3]
door, closed, standing = collections.Counter(), collections.Counter(), collections.Counter()
votes = collections.Counter()
for f in sorted((ROOT / "bench/logs").glob("*/*_report.json")):
    try:
        entries = json.loads(f.read_text(errors="replace"))["registry"]["entries"]
    except Exception:
        continue
    month = (re.findall(r"(20\d{4})\d\dT", f.parent.name) or ["?"])[-1]
    for cid, e in entries.items():
        if not isinstance(e, dict):
            continue
        proven = e.get("falsifier_verdict") == "CONFIRMED"
        if e.get("status") == "CLOSED":
            closed[month] += 1
            if e.get("bugzilla_verified") and not proven:
                door[month] += 1
        if e.get("status") == "CORROBORATED" and "<<<<" in (e.get("proposed_fix") or ""):
            standing[month] += 1
        # a vote of CC2v recorded as a tool's CONFIRMED: since 2026-12-26 it lands as CORROBORATED
        for h in e.get("status_history") or e.get("history") or []:
            if isinstance(h, dict) and "CC2v:CONFIRM" in str(h.get("evidence") or ""):
                votes[month] += 1
                break
print("closures on a verified repair alone, by month:", sorted(door.items()), "of all closures", sum(closed.values()))
print("findings that ended CORROBORATED with a repair in block form, by month:", sorted(standing.items()))
print("findings with a CC2v CONFIRM vote in their history, by month:", sorted(votes.items()))
