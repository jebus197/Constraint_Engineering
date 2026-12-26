# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0869a2d913bb402135840b1a7dbcef729802b6bb4b9ac19b16e72dd3e90394de
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""F(c): every row of experimental_notes/data/deliberate_breaks_2026-12-23.json that names a file
I repaired: is its text still found in my repaired copy (the script counts it; 0 = 'lost')?"""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
d = json.loads((REPO / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())
mine = sorted(str(p.relative_to(HERE / "repaired")) for p in (HERE / "repaired").rglob("*") if p.is_file())
bad = n = 0
for group, g in d.items():
    for file, label, old, new, expect in g["cases"]:
        if file in mine:
            n += 1
            c = (HERE / "repaired" / file).read_text(encoding="utf-8").count(old)
            if c != 1:
                bad += 1
                print(f"  {c} times: {file} | {label}")
print(f"rows for my {len(mine)} files: {n}; found other than once: {bad}")
