# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2ebd71df72fe10fb2043efcb18ab13e3db93c01674c1e20d772cf583fa9012e7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: an unescaped quotation mark inside a value of JSON that Python cannot read (finding 1).
# Fails if and only if the reader does not store the words to the letter. 1st argument, optional: a folder
# that holds another runner_core.py (the one dispatched), put first on the path.
import json, os, pathlib, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_last_shadow")
root = next(p for p in [pathlib.Path.cwd(), *pathlib.Path.cwd().parents] if (p / "bench/runner_core.py").exists())
sys.path[:0] = sys.argv[1:2] + [str(root / "bench"), str(root)]
from runner_core import parse_findings
row = {"finding_id": "F001", "severity": 0.8, "flaw_class": 5, "find": 'it prints "x" and stops',
       "fix": "say so", "verified": "TRUE"}
reply = json.dumps([row], indent=2).replace('\\"', '"')      # as a model sends it: the marks not escaped
words = [f.description.split("\nFIX:")[0] for f in parse_findings("S", 0, reply)]
assert words == ['it prints "x" and stops'], f"FALSIFIED: the words are stored as {words!r}"
print("the words are stored to the letter")
