# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8dc83349e671fa9f38f23985e23c245c7467572667a7996587aaae385b615f19
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Puts this seat's corrected sentences into the analysis; the note keeps exactly 300 lines.
    python3 -B edit_analysis.py            from the repository root
"""
import pathlib
P = pathlib.Path("experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md")
t = P.read_text(); width = max(map(len, t.splitlines()))
PAIRS = [
("""  while another test of the same fault falls silent. The 3 findings do not hang on this: both readers had checked them
  in another way, 1 is real and 2 are arguable. In the archive 102 of 1,138 tests are built so, 0.090, Wilson [0.074,
  0.108]; what they confirmed still needs a test that can fail.
""",
"""  while another test of the same fault falls silent. Both readers had checked the 3 another way: 1 real, 2 arguable.
  In the archive at least 116 of 1,138 are built so, 14 inside a block or a function: they prove nothing yet.
"""),
("""- **The gate on repairs refused a repair for the first time in this project, and half of it was missing.** 1 of 45
  decisions, against 0 of 1,989 in 34 earlier runs, Wilson [0, 0.002]. The harness had kept 1 of 2 parts for C0051;
  together they cure, as the orchestrator saw. All 3 repairs found not to cure are such parts. C0051 was closed anyway.
""",
"""- **The gate on repairs refused a repair by its threshold for the first time, and half of it was missing.** 1 of 45
  such decisions, against 0 of 1,989 in 34 earlier runs; its 319 refusals before were of repairs that did not apply or
  parse (307) or added lint to a text (12). The harness had kept 1 of 2 parts for C0051. Both silence its test only by
  a false alarm in 101 of 101 runs without drift, so the refusal was right. All 3 not cured are such parts; C0051 closed.
"""),
("""- **An untried repair has full marks at that gate** (`pf:7eea9948805b`). 36 of the 45 were judged so, 0.800, Wilson
  [0.662, 0.891], and each lowered the remaining risk. Tried later, 31 cured, 2 did not and 3 gave no verdict. A full
  score means only that the file can still be read and compiled: the project's tests were run for 0 of the 44
  (`pf:dc23f200aa49`). In September 18 of 18 repairs known not to cure had passed.
""",
"""- **An untried repair has full marks at that gate** (`pf:7eea9948805b`). 36 of the 45 were judged so, and each lowered
  the remaining risk. Tried later, 31 cured, 2 did not and 3 gave no verdict. A full score means only that the file
  still parses and compiles and 2 linters see nothing new: the project's tests ran for 0 of the 44 (`pf:dc23f200aa49`).
  And a repair known not to cure passes as the first of its class, 0.6 against 0.505: in September 18 of 18 did.
"""),
]
for old, new in PAIRS:
    assert t.count(old) == 1, old[:60]
    t = t.replace(old, new)
lines = t.splitlines()
assert len(lines) == 300, len(lines)
assert max(map(len, lines)) <= width, (max(map(len, lines)), width)
P.write_text(t)
print("written:", len(lines), "lines, widest", max(map(len, lines)), "of the", width, "the note had")
