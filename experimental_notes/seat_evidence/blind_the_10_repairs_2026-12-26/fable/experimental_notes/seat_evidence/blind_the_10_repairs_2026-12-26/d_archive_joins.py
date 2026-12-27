# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: fa7551363e0585e4eac3ace06e0baaabfb21c6201a0e41d724672c3490da2082
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""D: (1) the single lines between 2 blocks that `repair_of` JOINS into 1 repair, searched for
words of an alternative or of another finding; (2) the repairs cut at 1 sentence followed by a
fence that names a language (```python), by month. Complete list of archived replies.
Run: python3 <this file>"""
import json, re, sys, pathlib, collections
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from runner_core import _REPAIR_BLOCK, _same_repair, _NOT_THE_REPAIR
FENCE = re.compile(r"\s*`{3,}\s*\w*\s*")
SUSPECT = re.compile(r"\b(or|option|instead|variant|either|another|otherwise|second approach|"
                     r"C\d{4}|F\d{2,}|finding)\b", re.I)
joined, suspect, fenced = 0, [], collections.Counter()
fenced_rows = []
for f in sorted((ROOT / "bench/logs").glob("*/r[0-9]*_*_*.json")):
    try:
        text = json.loads(f.read_text(errors="replace")).get("response")
    except Exception:
        continue
    if not isinstance(text, str) or "<<<<" not in text:
        continue
    month = (re.findall(r"20\d{4}", f.parent.name) or ["?"])[-1]
    end = None
    for b in _REPAIR_BLOCK.finditer(text):
        if end is not None:
            between = text[end:b.start()]
            lines = [ln.strip() for ln in between.split("\n") if ln.strip(" \t\r`")]
            if _same_repair(between):
                joined += 1
                if lines and SUSPECT.search(lines[0]):
                    suspect.append((f.parent.name[-34:], f.name[:22], lines[0][:150]))
            else:
                words = [ln for ln in lines if not FENCE.fullmatch(ln)]
                if len(words) <= 1 and not any(map(_NOT_THE_REPAIR.match, words)):
                    fenced[month] += 1
                    fenced_rows.append((f.parent.name[-34:], lines))
        end = b.end()
print(f"pairs of blocks joined into 1 repair: {joined}")
print(f"of them with 1 line between that speaks of a choice or of a finding: {len(suspect)}")
for r in suspect[:40]:
    print("   ", r)
print("\nrepairs cut only because a fence names a language, by month:", sorted(fenced.items()),
      "total", sum(fenced.values()))
for r in fenced_rows[-6:]:
    print("   ", r)
