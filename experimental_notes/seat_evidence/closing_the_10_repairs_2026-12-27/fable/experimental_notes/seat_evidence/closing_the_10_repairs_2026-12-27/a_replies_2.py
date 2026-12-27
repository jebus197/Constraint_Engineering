# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 96032b5b1189be6e6e831ae6a82cff84930bf3de930d61574c181000317188e3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`: question A, part 2 (labelled lines, headings, repairs to the letter)."""
import sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from a_show import show, read

OLD = "def f(**kw):\n    \"\"\"**Bold** words.\n\n    ```python\n    f(a=1)\n    ```\n    \"\"\"\n    return g(**kw)"
NEW = OLD.replace("g(**kw)", "g(*a, **kw)")
BLOCK = f"<<<< SEARCH bench/x.py\n{OLD}\n==== REPLACE\n{NEW}\n>>>>"

# 8. DeepSeek: numbered headings, bold labels, words between heading and name
r8 = f"""### Finding 1: The kwargs are dropped

This one is grave.

**FINDING_ID:** F001
**SEVERITY:** 0.9
**FLAW_CLASS:** 2
**DESCRIPTION:** g is called without the positional arguments.
**PROPOSED_FIX:**
{BLOCK}

### Finding 2: The bound is inclusive

**SEVERITY:** 0.88
**FLAW_CLASS:** 3
**FIND:** The bound is inclusive where it must be exclusive.
**FIX:** Change `<=` to `<`.
"""
out = show("8 DeepSeek headings, words between heading and name", "DeepSeek", r8)
print("   repair to the letter:", any(f.proposed_fix == BLOCK for f in out))

# 9. Gemini: whole reply in ```text, the repair holds a fence and bold
r9 = f"""```text
FINDING_ID: F001
SEVERITY: 0.9
FLAW_CLASS: 2
ABSTRACTION_INDEX: 0.4
DESCRIPTION: g is called without the positional arguments.
PROPOSED_FIX:
{BLOCK}
VERIFIED: TRUE
```
"""
out = show("9 Gemini in a text fence", "Gemini", r9)
print("   repair to the letter:", any(f.proposed_fix == BLOCK for f in out))

# 10. Codex: the Aider form, 7 marks, the repair in a fence of its own
AIDER = f"bench/x.py\n```python\n<<<<<<< SEARCH\n{OLD}\n=======\n{NEW}\n>>>>>>> REPLACE\n```"
r10 = f"""FINDING_ID: F001
SEVERITY: 0.9
FLAW_CLASS: 2
FIND: g is called without the positional arguments.
FIX:
{AIDER}

FINDING_ID: F002
SEVERITY: 0.5.
FLAW_CLASS: boundary
FIND: second one, severity with a full stop.
"""
out = show("10 Codex, Aider blocks", "Codex", r10, full=True)

# 11. a repair whose old text is a line of 4 marks (a repair of the parser itself)
r11 = """FINDING_ID: F001
SEVERITY: 0.8
FLAW_CLASS: 1
FIND: the docs show the block form wrongly.
FIX:
<<<< SEARCH docs/FORMAT.md
Write **every** repair as:
<<<< SEARCH file
old
==== REPLACE
new
>>>>
==== REPLACE
Write **every** repair as 1 block.
>>>>

FINDING_ID: F002
SEVERITY: 0.6
FLAW_CLASS: 1
FIND: second, with a call `f(**kw)` in its words and **bold**.
"""
show("11 a repair of the format's own text", "CC2-SIM", r11, full=True)

# 12. verdicts and findings mixed, a quotation of a finding in a verdict
r12 = """CONFIRM C0003: reproduced, the bound is off by 1.
CHALLENGE C0004: the entry quotes "FINDING_ID: F003, sev 0.50" with no description.
SEVERITY: this is not a severity line of a finding.

NEW FINDINGS

FINDING_ID: F-GPT-001
SEVERITY: 0.7
FLAW_CLASS: 4
DESCRIPTION: a finding with a hyphenated name.
"""
show("12 verdicts and findings mixed", "ChatGPT", r12)

# 13. time: a long reply with rows of marks
row = "<" * 80 + "\n"
r13 = (row + "word " * 2000 + "\n") * 12 + "FINDING_ID: F001\nSEVERITY: 0.9\nFLAW_CLASS: 1\nDESCRIPTION: after rows of marks.\n"
out, log, secs = read("Gemini", r13)
print(f"=== 13 rows of 80 marks, {len(r13)} characters: {len(out)} finding(s), {secs:.2f}s")
r13b = ("<<<< SEARCH a.py\nold " + "x = [{ 1 }]\n" * 3000) + "FINDING_ID: F001\nSEVERITY: 0.9\nDESCRIPTION: unclosed block, many brackets.\n"
out, log, secs = read("Gemini", r13b)
print(f"=== 13b an unclosed block and 3000 '[{{': {len(r13b)} characters: {len(out)} finding(s), {secs:.2f}s")
import json
big = json.dumps([{"finding_id": f"F{i:03d}", "severity": 0.5, "find": "x [{ y " * 40, "nested": [{"a": [{"b": 1}]}]} for i in range(200)], indent=1)[:-40]
out, log, secs = read("ChatGPT", big)
print(f"=== 13c a cut-off list of 200, {len(big)} characters: {len(out)} finding(s), {secs:.2f}s")
