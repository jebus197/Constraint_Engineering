# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 989fc31f7b5a8394dbda437388da78335e4601bc5d1b81089b494585c991a951
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""After a change of RR: (1) re-resolve the line numbers that `CITATIONS` of the actuator holds
for RR (with `--write` they are corrected in the file, else only reported); (2) say for every row
of the deliberate breaks that names a file given here whether its text still stands exactly once.
"""
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
act = REPO / "bench/tools/cy_actuator_2026-11-03.py"
text = act.read_text(encoding="utf-8")
lines = {}
off = 0
for m in re.finditer(r'\("(bench/[\w./-]+)", (\d+),\s*\n?\s*"((?:[^"\\]|\\.)*)"\)', text):
    rel, n, sub = m[1], int(m[2]), m[3].encode().decode("unicode_escape")
    src = lines.setdefault(rel, (REPO / rel).read_text(encoding="utf-8").split("\n"))
    ok = 0 < n <= len(src) and sub in src[n - 1]
    if not ok:
        off += 1
        near = [i + 1 for i, ln in enumerate(src) if sub in ln]
        best = min(near, key=lambda i: abs(i - n)) if near else None
        print(f"  citation off: {rel}:{n} {sub!r} -> {best}")
        if "--write" in sys.argv and best:
            text = text.replace(f'("{rel}", {n},', f'("{rel}", {best},')
if "--write" in sys.argv and off:
    act.write_text(text, encoding="utf-8")
    print("  written")
print(f"citations off: {off}")

breaks = json.loads((REPO / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())
files = [a for a in sys.argv[1:] if not a.startswith("--")]
rows = bad = 0
for group, g in breaks.items():
    for case in g.get("cases", []):
        if case[0] in files:
            rows += 1
            n = (REPO / case[0]).read_text(encoding="utf-8").count(case[2])
            if n != 1:
                bad += 1
                print(f"  break row does not find its text once ({n}): {group} / {case[1]}")
print(f"break rows on {files}: {rows}, not found once: {bad}")
