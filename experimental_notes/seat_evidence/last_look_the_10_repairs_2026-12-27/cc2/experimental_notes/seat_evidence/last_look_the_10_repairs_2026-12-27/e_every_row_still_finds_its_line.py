# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fd494a02b852524341e7026d1fa58adb968b5eb530aa9ca68ab870554aeb0634
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E: after my repairs, does every deliberate-fault row still find its old text exactly
once, and does every line cited by bench/tools/cy_actuator_2026-11-03.py still hold its text?
A row that no longer finds its line, or a citation off its line, turns the board red.
    python3 <this file>
"""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[3]
rows = json.loads((ROOT / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())
n = bad = 0
for group, g in rows.items():
    for row in g["cases"]:
        n += 1
        p = ROOT / row[0]
        k = p.read_text().count(row[2]) if p.is_file() else -1
        if k != 1:
            bad += 1
            print(f"ROW OFF ({k}x): {group} | {row[1]}")
print(f"{n} rows, {bad} that do not find their text exactly once")
src = (ROOT / "bench/tools/cy_actuator_2026-11-03.py").read_text()
block = src[src.index("CITATIONS = {"):]
off = 0
cites = re.findall(r'"([^"]+)":\s*\("([^"]+)",\s*(\d+),\s*\n?\s*"((?:[^"\\]|\\.)*)"\)', block)
for key, path, line, text in cites:
    lines = (ROOT / path).read_text().splitlines()
    text = text.encode().decode("unicode_escape")
    if not (0 < int(line) <= len(lines) and text in lines[int(line) - 1]):
        off += 1
        print("CITATION OFF:", key, path, line, text)
print(f"{len(cites)} citations, {off} off their line")
