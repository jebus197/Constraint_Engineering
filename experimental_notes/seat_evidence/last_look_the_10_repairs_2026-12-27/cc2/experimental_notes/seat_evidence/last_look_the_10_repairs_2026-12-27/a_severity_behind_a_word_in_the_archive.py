# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e3ca2298c01a13ecff59a0e62bc9d7536d4e78a1ce37a57bff384116372ec6b0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: every severity in the stored answers written behind a word, `HIGH (0.75)`, and
the number in its brackets. The new rule (bench/runner_core.py, sev_match) reads that number;
the reader clamps it to [0, 1], so a number above 1 is filed as 1.0, whatever the word says.

Counts over every stored answer once (registers.answers). Prints each form found and its count,
and FALSIFIED if any such number lies above 1. Nothing is written.
    python3 <this file>
"""
import collections, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
from registers import answers  # noqa: E402

FORM = re.compile(r'\*{0,2}[Ss][Ee][Vv][Ee][Rr][Ii][Tt][Yy]\*{0,2}\s*[:=\-][\s*`]*([A-Za-z]+)\s*\((\d*\.?\d+)([^)\n]{0,12})')
seen, above, n = collections.Counter(), [], 0
for path in answers():
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    n += 1
    for m in FORM.finditer(d.get("response") or ""):
        seen[(m.group(1).lower(), m.group(2) + m.group(3).strip())] += 1
        if float(m.group(2)) > 1:
            above.append((path.split("/logs/")[-1], m.group(0)[:60]))
print(n, "stored answers;", sum(seen.values()), "severities behind a word in brackets")
for k, v in seen.most_common(40):
    print(f"  {v:4d}  {k}")
print(len(above), "of them above 1:")
for a in above[:20]:
    print("   ", a)
if above:
    print("FALSIFIED: a number above 1 behind a severity word is on record")
