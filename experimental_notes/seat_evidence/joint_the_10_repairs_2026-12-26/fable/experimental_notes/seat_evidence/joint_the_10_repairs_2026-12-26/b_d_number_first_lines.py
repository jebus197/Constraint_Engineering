# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2ea1443c16ccac89e68043496864def38e76297ff28e9dcef4b5f10fb7f26c91
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(d): every archived line read by the NUMBER-FIRST form, and every table row read as a verdict,
printed whole so that each can be read by eye. Nothing is written."""
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
from registers import answers  # noqa: E402
import field_envelope as fe  # noqa: E402

seen = set()
for path in answers():
    try:
        d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    except (OSError, ValueError):
        continue
    reply = d.get("response")
    if not isinstance(reply, str):
        continue
    run = pathlib.Path(path).parent.name[:38]
    for form, pattern in (("N", fe._NUMBER_FIRST_RE), ("K", fe.VERDICT_LINE_RE)):
        for m in pattern.finditer(reply):
            end = reply.find("\n", m.start())
            line = reply[m.start():end if end >= 0 else len(reply)].strip()
            if form == "N" or line.startswith("|"):
                key = re.sub(r"C\d{4,}", "C#", line[:60])
                if key in seen:
                    continue
                seen.add(key)
                print(f"{form} {run:38} {line[:170]}")
