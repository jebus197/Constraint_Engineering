# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 00f8a7d805b74172ffaa0ab329cd50eae584abfa8d726c6f638ebcbb4eb13d18
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: is the text of every recorded deliberate break still in its file? A break whose text is gone
turns a board red without a fault in the code. Run: python3 -B <this file>"""
import json, pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
d = json.loads((REPO / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text(encoding="utf-8"))
cases = gone = 0
for group, body in d.items():
    for file, name, find, *_ in body["cases"]:
        cases += 1
        if find not in (REPO / file).read_text(encoding="utf-8"):
            gone += 1
            print(f"GONE | {group} | {file} | {name} | {find[:110]!r}")
print(f"{len(d)} groups, {cases} cases, the text to break is in its file in {cases - gone} of {cases}")
