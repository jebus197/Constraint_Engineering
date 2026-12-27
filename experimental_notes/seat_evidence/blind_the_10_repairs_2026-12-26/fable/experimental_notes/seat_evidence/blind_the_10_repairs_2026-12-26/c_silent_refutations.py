# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c3c074a40524b6b65656fb85dc0ccf3cd5f51a080cc3331a6f254774862b71e3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""C(b): the 22 archived texts that the number check used to refute and is silent on now. For
each, every comparison of 2 plain numbers that the text really writes out (number, sign, number,
with any of >= <= > < and their words), and whether it is false. A text that writes a false
comparison out and does not call it false was RIGHTLY refuted. Complete list, from the brief's
own program (`old`, `new`, `verdict`). Run: python3 <this file>"""
import importlib.util, json, pathlib, re, sys
P = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location(
    "comparisons", P / "experimental_notes/evidence/the_10_repairs_2026-12-26/comparisons.py")
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
NUM = C._NUMBER
WRITTEN = re.compile(rf"(?<![\w.])({NUM})\s*(>=|<=|>|<|≥|≤)\s*({NUM})(?![\w.])")
seen, rows = set(), []
for f in sorted({f.resolve() for f in (P / "bench/logs").glob("*/*_report.json")}):
    try:
        entries = json.loads(f.read_text(errors="replace"))["registry"]["entries"]
    except (ValueError, KeyError, TypeError):
        continue
    for cid, e in entries.items() if isinstance(entries, dict) else ():
        text = e.get("description") if isinstance(e, dict) else None
        if not isinstance(text, str) or text in seen:
            continue
        seen.add(text)
        if C.verdict(C.old, text) == "does not hold" and C.verdict(C.new, text) == "nothing":
            rows.append((f.parent.name[-34:], cid, text))
print(len(rows), "texts that were refuted and are passed over in silence now")
hits = 0
for run, cid, text in rows:
    a, sign, b = C.old(text)
    false_ones = []
    for m in WRITTEN.finditer(text):
        x, s, y = float(m[1]), m[2], float(m[3])
        holds = {">=": x >= y, "≥": x >= y, "<=": x <= y, "≤": x <= y, ">": x > y, "<": x < y}[s]
        if not holds:
            false_ones.append((m[0], " ".join(text[max(0, m.start() - 70):m.end() + 50].split())))
    hits += bool(false_ones)
    print(f"\n{run} {cid}: the old reading was {a} {sign} {b}")
    for written, around in false_ones[:2]:
        print(f"    WRITES OUT {written!r}: ...{around}...")
print(f"\ntexts among them that write out a false comparison of 2 plain numbers: {hits}")
