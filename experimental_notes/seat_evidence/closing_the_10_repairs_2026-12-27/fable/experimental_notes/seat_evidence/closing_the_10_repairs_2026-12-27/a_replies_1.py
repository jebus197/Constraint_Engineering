# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3bedd8b2ceaf136f7f4c4825f7cbd20e6a62c31ece4e859dd7ad2a181af6a911
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`: question A, replies as a paid model would send them, part 1 (JSON forms)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from a_show import show

FIX = "<<<< SEARCH bench/x.py\ndef f(**kw):\n    return g(**kw)\n==== REPLACE\ndef f(**kw):\n    return g(*a, **kw)\n>>>>"
import json
TEST = "FALSIFIER:\n```python\nfrom bench.x import f\nassert f(a=1) == 1\n```"

# 1. ChatGPT: a whole JSON list, words round it, FIX and a test
r1 = "Here are my findings.\n\n```json\n" + json.dumps([
    {"finding_id": "F001", "title": "kwargs dropped", "severity": 0.9, "flaw_class": 2, "abstraction_index": 0.4,
     "find": "g is called without the positional arguments, see [0, 1) of the interval.", "fix": FIX, "falsification": TEST, "verified": True},
    {"finding_id": "F002", "title": "second", "severity": "high", "flaw_class": "3 (boundary)", "abstraction_index": 0.5,
     "find": "The bound is **inclusive** where it must be exclusive.", "fix": "Change <= to <."},
], indent=2) + "\n```\n\nCONFIRM C0003: reproduced.\n"
show("1 ChatGPT whole list", "ChatGPT", r1, full=True)

# 2. the same, 2 lists: critical first, others second
a = [{"finding_id": "F001", "severity": 0.9, "flaw_class": 2, "find": "first list, critical one.", "fix": FIX}]
b = [{"finding_id": "F002", "severity": 0.4, "flaw_class": 3, "find": "second list, the lesser one."},
     {"finding_id": "F003", "severity": 0.8, "flaw_class": 1, "find": "second list, a grave one.", "fix": FIX.replace("x.py", "y.py")}]
r2 = "## Critical\n```json\n" + json.dumps(a, indent=2) + "\n```\n\n## Other\n```json\n" + json.dumps(b, indent=2) + "\n```\n"
show("2 two lists in 1 reply", "ChatGPT", r2)

# 3. 1 object: {"findings": [...], "more_findings": [...]}
r3 = json.dumps({"critical_findings": a, "other_findings": b}, indent=2)
show("3 one object, 2 lists", "Codex", r3)

# 4. a list that breaks off, key order id, title, severity
r4 = json.dumps([
    {"finding_id": "F001", "title": "kwargs dropped", "severity": 0.9, "flaw_class": 2, "find": "g is called without the positional arguments.", "fix": FIX},
    {"finding_id": "F002", "title": "second", "severity": 0.6, "flaw_class": 3, "find": "The bound is inclusive where it must be exclusive and the reply breaks off right he"},
], indent=2)[:-12]
show("4 breaks off; id, title, severity", "Gemini", r4)

# 5. the same with severity right after the name
r5 = json.dumps([
    {"finding_id": "F001", "severity": 0.9, "title": "kwargs dropped", "flaw_class": 2, "find": "g is called without the positional arguments.", "fix": FIX, "falsification": TEST},
    {"finding_id": "F002", "severity": 0.6, "title": "second", "flaw_class": 3, "find": "The bound is inclusive where it must be exclusive and the reply breaks off right he"},
], indent=2)[:-12]
show("5 breaks off; id, severity", "Gemini", r5, full=True)

# 6. a comma too many, TRUE in capitals
r6 = json.dumps([
    {"finding_id": "F001", "severity": 0.9, "flaw_class": 2, "find": "g is called without the positional arguments.", "fix": FIX, "verified": True},
    {"finding_id": "F002", "severity": 0.6, "flaw_class": 3, "find": "The bound is inclusive."},
], indent=2).replace("true", "TRUE").replace('"\n  }', '",\n  }')
show("6 comma too many and TRUE", "DeepSeek", r6, full=True)

# 7. single objects, each in its own fence (no list), title between name and severity
one = lambda d: "```json\n" + json.dumps(d, indent=2) + "\n```\n"
r7 = "Finding 1\n" + one({"finding_id": "F001", "title": "t1", "severity": 0.9, "flaw_class": 2, "find": "first.", "fix": FIX}) + \
     "\nFinding 2\n" + one({"finding_id": "F002", "title": "t2", "severity": 0.5, "flaw_class": 1, "find": "second."})
show("7 single objects in fences, title between", "ChatGPT", r7)
r7b = "Finding 1\n" + one({"finding_id": "F001", "severity": 0.9, "flaw_class": 2, "find": "first.", "fix": FIX}) + \
     "\nFinding 2\n" + one({"finding_id": "F002", "severity": 0.5, "flaw_class": 1, "find": "second."})
show("7b single objects in fences, severity next", "ChatGPT", r7b)
