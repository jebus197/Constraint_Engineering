# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d6adb32d99c955b9f62f6ea6f4f9997e8968325711bd4da8fe5cc35a983a09d9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER: a name behind a tag whose line holds only its fields, the other fields on the lines below (finding 2).
# Fails if and only if the 2 findings written are not stored as 2 findings, each with its repair.
import os, pathlib, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_last_shadow")
root = next(p for p in [pathlib.Path.cwd(), *pathlib.Path.cwd().parents] if (p / "bench/runner_core.py").exists())
sys.path[:0] = sys.argv[1:2] + [str(root / "bench"), str(root)]
from runner_core import parse_findings
reply = ("[NEW] FINDING_ID: F001 | SEVERITY: 0.7 | FLAW_CLASS: 5 | ABSTRACTION_INDEX: 0.4\n"
         "TARGET_FILE: m.py\nDESCRIPTION: a is wrong\nFIX:\n<<<< SEARCH m.py\na = 1\n==== REPLACE\na = 2\n>>>>\n\n"
         "[NEW] FINDING_ID: F002 | SEVERITY: 0.6 | FLAW_CLASS: 5 | ABSTRACTION_INDEX: 0.4\n"
         "TARGET_FILE: m.py\nDESCRIPTION: b is wrong\nFIX:\n<<<< SEARCH m.py\nb = 1\n==== REPLACE\nb = 3\n>>>>\n")
stored = [(f.finding_id, [new for new in ("a = 2", "b = 3") if new in (f.proposed_fix or "")]) for f in parse_findings("S", 0, reply)]
assert stored == [("S_F001", ["a = 2"]), ("S_F002", ["b = 3"])], f"FALSIFIED: 2 findings written, stored {stored!r}"
print("2 findings written, 2 stored, each with its repair")
