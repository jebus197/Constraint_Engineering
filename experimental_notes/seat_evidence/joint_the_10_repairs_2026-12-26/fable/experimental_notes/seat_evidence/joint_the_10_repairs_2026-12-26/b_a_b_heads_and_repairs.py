# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 35b791247833abc3825e83c833eefd5d05b09d6c5b08f2154d88ff031b55a354
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B(a) and B(b), on made-up but realistic replies, through `parse_findings` itself.

B(a): which line forms begin a finding now, and which join it to the one before.
B(b): whether a finding made of field marks takes, from under a plain line FIX, a repair that
      belongs to the NEXT finding (written without marks) or that is a quotation of another's.
Prints FALSIFIED where a finding gets a repair that is not its own. Needs CDSFL_SHADOW_LOG_DIR."""
import contextlib
import io
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
import runner_core as rc  # noqa: E402
from field_envelope import FIELD_BEGIN_PREFIX as BEG, FIELD_END_TOKEN as END  # noqa: E402

BODY = "SEVERITY: 0.7\nFLAW_CLASS: 1\nABSTRACTION_INDEX: 0.3\nDESCRIPTION: {} is wrong in its own way, see line {}\n"


def parse(reply):
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        return rc.parse_findings("S", 1, reply)


print("B(a): 2 findings written with this head on the 2nd one; how many are read")
for head in ("FINDING_ID: F002", "### FINDING_ID: F002", "2. FINDING_ID: F002", "(2) FINDING_ID: F002",
             "**FINDING_ID:** F002", "Finding 2 - FINDING_ID: F002", "DISCOVERY - FINDING_ID: F002",
             "B. FINDING_ID: F002", "| FINDING_ID | F002 |", "[NEW] FINDING_ID: F002",
             "R1 FINDING_ID: F002", "FINDING_ID: `F002`", "FINDING_ID: S-F002", "Finding ID: F002"):
    reply = "FINDING_ID: F001\n" + BODY.format("a", 1) + "\n" + head + "\n" + BODY.format("b", 2)
    got = parse(reply)
    print(f"  {head!r:34} -> {[f.finding_id for f in got]}")

A = "<<<< SEARCH m.py\na = 1\n====\na = 10\n>>>> REPLACE\n"
B = "<<<< SEARCH m.py\nb = 2\n====\nb = 20\n>>>> REPLACE\n"


def marked(name, words, field="DESCRIPTION"):
    return f"{BEG} field={field} id={name}>>>\n{words}\n{END}\n"


print("B(b): the repair each finding is filed with")
cases = {
    "F1 in marks without a repair, F2 plain with its FIX":
        marked("F001", "a is wrong") + marked("F001", "0.7", "SEVERITY")
        + "\nFINDING_ID: F002\n" + BODY.format("b", 2) + "FIX:\n" + B,
    "F1 in marks, then it quotes the repair of an earlier finding":
        marked("F001", "a is wrong") + marked("F001", "0.7", "SEVERITY")
        + "\nFor comparison, the registry's C0011 has this.\nFIX of C0011 (not mine):\n" + B,
    "F1 in marks with its own FIX below (the case the repair is for)":
        marked("F001", "a is wrong") + marked("F001", "0.7", "SEVERITY") + "\nFIX:\n" + A,
}
for name, reply in cases.items():
    got = parse(reply)
    rows = [(f.finding_id, "b = 20" in (f.proposed_fix or ""), "a = 10" in (f.proposed_fix or "")) for f in got]
    print(f"  {name}:")
    for fid, has_b, has_a in rows:
        print(f"     {fid}: repair of b {has_b}, repair of a {has_a}")
    f1 = [r for r in rows if r[0].endswith("F001")]
    if f1 and f1[0][1]:
        print("     FALSIFIED: F001, which names a, is filed with the repair of b")
