# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c328fe5aa97f5e2e29afdd02dad58e3674bc5c4cb64c2a2415b2a6b6d8df0599
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(f): archived answers that the present reader takes as "it found nothing new" (no finding and
no verdict read, the words of `_NOTHING_NEW_RE` present, no severity under its label) and that
nevertheless carry the signs of a finding: a repair block, a test, FLAW_CLASS, FIND:, or the word
severity in a form the label pattern does not take (a table cell, a dash, brackets).

Counts each archived answer once. Prints each such answer's run, seat, the words that were taken
for "nothing new" and the signs. Nothing is written. Needs CDSFL_SHADOW_LOG_DIR.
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
import runner_core  # noqa: E402

SIGNS = {"repair block": re.compile(r"^<{4,}", re.M), "a test": re.compile(r"FALSIFIER|^\s*assert ", re.M),
         "FLAW_CLASS": re.compile(r"FLAW_CLASS", re.I), "FIND:": re.compile(r"^\W*FIND\b", re.M),
         "severity, other form": re.compile(r"\bsev(?:erity)?\b[^\n:=]{0,12}\d\.\d", re.I)}
n = taken = 0
with_signs, since_count = [], collections.Counter()
for path in answers():
    p = pathlib.Path(path)
    try:
        d = json.loads(p.read_text(errors="replace"))
    except (OSError, ValueError):
        continue
    reply = d.get("response")
    name = re.fullmatch(r"r(\d+)_(.+)_\d{8}T\d{6}Z?\.json", p.name)
    if not isinstance(reply, str) or not name:
        continue
    n += 1
    seat, rnd = d.get("model_label") or name[2], int(name[1])
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        found = runner_core.parse_findings(seat, rnd, reply)
        verdicts = R._parse_verdicts(reply, seat, rnd)
    if found or verdicts or len(reply) < 200:
        continue
    words = R._NOTHING_NEW_RE.search(reply)
    if not words or R._SEVERITY_LABEL_RE.search(reply):
        continue
    taken += 1
    since = (re.search(r"20\d{6}", p.name) or ["0"])[0] >= "20260901"
    since_count[since] += 1
    signs = [k for k, rx in SIGNS.items() if rx.search(reply)]
    if signs:
        ctx = reply[max(0, words.start() - 60):words.end() + 40].replace("\n", " ")
        with_signs.append((p.parent.name[:40], seat, rnd, len(reply), signs, ctx))
print(f"{n} stored answers; {taken} are taken as 'nothing new' with no finding and no verdict read "
      f"({since_count[True]} since September, {since_count[False]} before)")
print(f"of them {len(with_signs)} carry signs of a finding:")
for row in with_signs[:40]:
    print("  ", row[:5], "|", row[5][:150])
