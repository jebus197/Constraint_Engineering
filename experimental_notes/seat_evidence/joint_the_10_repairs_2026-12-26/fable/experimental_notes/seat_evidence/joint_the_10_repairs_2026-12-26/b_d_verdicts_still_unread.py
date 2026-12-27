# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 03740de0fd33157178ebf0f651e2f7440ab1177c8a59ddf781d6d7ca9589d24a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(d), 2nd half: verdicts in archived answers that the present reader still passes over.

What it counts, each archived answer once: (1) verdicts written as a JSON object,
`"type": "CHALLENGE", "canonical_id": "C0034"` in either order of the 2 keys, whose (word, number)
the present reader does not return; (2) lines with a verdict word and a registry number on them,
at the head of a line behind `Verdict:`-like words in lower or mixed case (`Challenge C0012`,
`Verdict: challenge C0012`), that the reader does not return. By month. Nothing is written.
"""
import collections
import contextlib
import io
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
from registers import answers  # noqa: E402
import reference_runner_v3 as R  # noqa: E402

WORDS = "CONFIRM|CHALLENGE|EXTEND|MERGE|REOPEN"
AS_JSON = re.compile(
    rf'"(?:type|verdict)"\s*:\s*"({WORDS})"[^{{}}]{{0,200}}?"(?:canonical_id|id|target|finding)"\s*:\s*"(C\d{{4,}})"'
    rf'|"(?:canonical_id|id|target|finding)"\s*:\s*"(C\d{{4,}})"[^{{}}]{{0,200}}?"(?:type|verdict)"\s*:\s*"({WORDS})"')
MIXED = re.compile(rf"(?mi)^[^\w\n]*(?:verdict[^\w\n]+)?({WORDS})(?:ed|s|ing)?[^\w\n]+(C\d{{4,}})\b")
json_unread, mixed_unread, samples = collections.Counter(), collections.Counter(), []
for path in answers():
    p = pathlib.Path(path)
    try:
        reply = json.loads(p.read_text(errors="replace")).get("response")
    except (OSError, ValueError):
        continue
    if not isinstance(reply, str):
        continue
    month = (re.search(r"20\d{4}", p.name) or ["?"])[0]
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        read = {(w, c) for w, c, _ in R._parse_verdicts(reply, "X", 0)}
    for m in AS_JSON.finditer(reply):
        pair = (m[1] or m[4], m[2] or m[3])
        if pair not in read:
            json_unread[month, pair[0]] += 1
    for m in MIXED.finditer(reply):
        pair = (m[1].upper(), m[2])
        if pair not in read and m[1] != m[1].upper():
            mixed_unread[month, pair[0]] += 1
            if len(samples) < 12 and month >= "202609":
                end = reply.find("\n", m.start())
                samples.append((p.parent.name[:36], reply[m.start():end][:120].strip()))
print("written as JSON and not read, by month and word:")
for k, v in sorted(json_unread.items()):
    print("  ", k, v)
print("word in lower or mixed case at the head of a line, not read, by month and word:")
for k, v in sorted(mixed_unread.items()):
    print("  ", k, v)
for s in samples:
    print("    ", s)
