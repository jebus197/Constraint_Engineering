# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d1f61ad8fecafeb71461caf628e303693c55a8861da1b6e0e21513cac22428e3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`, question C: 4 replies whose finding is made of field marks, read by the present reader.
C1 its own FIX below the marks; C2 a verdict line between the marks and its own FIX; C3 its FIX and then a 2nd finding in
lines with a FIX of its own; C4 no repair of its own, a sentence that names a finding of the register, then a block."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from a_show import show
from bench.field_envelope import FIELD_BEGIN_PREFIX as B, FIELD_END_TOKEN as E
mark = lambda field, name, value: f"{B} field={field} id={name}>>>{value}{E}\n"   # noqa: E731
BLOCK = "<<<< SEARCH a.py\nx = f(**kw)\n==== REPLACE\nx = f(1, **kw)\n>>>>\n"
base = mark("DESCRIPTION", "F001", "the call drops its 1st argument") + mark("SEVERITY", "F001", "0.8") + mark("FLAW_CLASS", "F001", "2")
show("C1 marks, then its own FIX", "CC2-SIM", base + "\nFIX:\n" + BLOCK)
show("C2 marks, a verdict line, then its own FIX", "CC2-SIM", base + "\nCONFIRM C0003: reproduced, the same call.\n\nFIX:\n" + BLOCK)
show("C3 marks, its FIX, then a 2nd finding in lines with a FIX", "CC2-SIM",
     base + "\nFIX:\n" + BLOCK + "\nFINDING_ID: F002\nSEVERITY: 0.5\nDESCRIPTION: second.\nPROPOSED_FIX:\n" + BLOCK.replace("a.py", "b.py"))
show("C4 marks, a sentence that names the register, then a block", "CC2-SIM", base + "\nThe repair of C0012 below is wrong, it should be:\nFIX:\n" + BLOCK)
