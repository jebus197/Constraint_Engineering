# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: dc9e393c021544a3ba1fef0f6e93f0f655f1757b917cf9dc16fe914a07f8f9d1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Every deliberate fault of the board's list must still find its old text once in the files as they stand."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
data = json.loads((ROOT / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text(encoding="utf-8"))
n = lost = 0
for name, entry in data.items():
    for case in entry["cases"]:
        file, what, old, new, test = case[:5]
        n += 1
        text = (ROOT / file).read_text(encoding="utf-8")
        if text.count(old) != 1:
            lost += 1; print(f"  {text.count(old)}x  {name} | {file} | {what[:70]} | {test[:80]}")
print(f"{len(data)} entries, {n} faults, {lost} whose text does not stand there exactly 1 time")
