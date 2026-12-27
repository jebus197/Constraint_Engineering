# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bbfb07df67e56591bf5db4080a7d41521389be5a9423f1d33e8ebda65861104d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""D: the lines that stand between 2 blocks where `repair_of` ends a repair, over every archived
reply (complete list). Run: python3 <this file>"""
import json, os, re, sys, pathlib, collections
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from runner_core import _REPAIR_BLOCK, _same_repair, _NOT_THE_REPAIR
one, few = [], []
by_n = collections.Counter()
for f in sorted((ROOT / "bench/logs").glob("*/r[0-9]*_*_*.json")):
    try:
        text = json.loads(f.read_text(errors="replace")).get("response")
    except Exception:
        continue
    if not isinstance(text, str) or "<<<<" not in text:
        continue
    end = None
    for b in _REPAIR_BLOCK.finditer(text):
        if end is not None:
            between = text[end:b.start()]
            if not _same_repair(between):
                lines = [ln.strip() for ln in between.split("\n") if ln.strip(" \t\r`")]
                by_n[min(len(lines), 6)] += 1
                if len(lines) == 1:
                    one.append((f.parent.name[-32:], lines[0][:110]))
                elif len(lines) in (2, 3) and not any(map(_NOT_THE_REPAIR.match, lines)):
                    few.append((f.parent.name[-32:], [l[:70] for l in lines]))
        end = b.end()
print("lines of words between 2 blocks where a repair ends (6 = 6 or more):", sorted(by_n.items()))
print("\n1 line, which begins another field by the rule:")
for r in one:
    print("   ", r)
print(f"\n2 or 3 lines, none of which begins another field: {len(few)}")
for r in few[:14]:
    print("   ", r)
