# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c4294d797afa46f1d27e26c7d91fbe9b4b1993b4bd192abf9e9a4129c312902a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A, attack 2: bold words that end right before a bracket or a number, `**Impact**(high)`, in the archive.

`_without_bold` keeps 2 stars between a word and `(` or a digit as the stars of a power, so the closing mark of such a bold
span stays in the words: `Impact**(high)`.  Counted over every stored answer, each once: the spans of that form outside
backticks, the answers that hold one, and the findings of this copy's reader whose words keep the mark.
Nothing is written into the project."""
import json
import pathlib
import re
import sys

import reader

sys.path.insert(0, str(reader.REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
from registers import answers  # noqa: E402

NOW = reader.load("now", reader.REPO / "bench/runner_core.py")
SPAN = re.compile(r"(?<![\w)\]*`])\*\*(?=[^\s*])([^*\n`]*?[\w)\]])\*\*(?=-?[\d(])")
spans = holders = kept = since = 0
shown = []
paths = answers()
for path in paths:
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply = d.get("response") or ""
    if not isinstance(reply, str):
        continue
    found = [m for m in SPAN.finditer(re.sub(r"`[^`\n]+`", "", reply))]
    if not found:
        continue
    spans += len(found)
    holders += 1
    words = [f.description for f in reader.quiet(NOW, d.get("model_label") or "X", reply)[0]]
    n = sum(any(f"{m.group(1)}**" in w for m in found) for w in words)
    kept += n
    since += n and (re.search(r"20\d{4}", path.split("/logs/")[1]) or ["0"])[0] >= "202609"
    if n and len(shown) < 5:
        shown.append((pathlib.Path(path).parent.name[:40], found[0].group()[:50]))
print(f"{len(paths)} stored answers: {spans} bold spans end right before a bracket or a number, in {holders} answers; "
      f"{kept} findings keep that mark in their words, in answers since September: {since}")
for row in shown:
    print("   ", row)
