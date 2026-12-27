# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: da28ee211d0300a083f79bd77a09f665d962c1be3a934405c89c557ebf50025a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B2(b): does `_repair_beside_the_marks` (bench/runner_core.py) give a new finding made of field
marks the repair that the same reply sends for ANOTHER finding of the register? 2 realistic forms:
the answer to the request to send a repair again (`PROPOSED_FIX: C0012`, the form that
bench/dm/_sk_format.py asks for), and a corrected repair written under a CHALLENGE of C0012.
Prints FALSIFIED if the new finding F1 is stored with a repair the reply sent for C0012."""
import contextlib, io, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    import runner_core as rc
    from field_envelope import FIELD_BEGIN_PREFIX, FIELD_END_TOKEN
def marked(name, field, words):
    return f"{FIELD_BEGIN_PREFIX} field={field} id={name}>>>\n{words}\n{FIELD_END_TOKEN}\n"
F1 = (marked("F1", "DESCRIPTION", "`c` is set to 3 where the spec asks for 30")
      + marked("F1", "SEVERITY", "0.8"))
BLOCK = "<<<< SEARCH m.py\nc = 3\n====\nc = 30\n>>>> REPLACE\n"
bad = 0
for title, tail in (
        ("answer to the request for a repair of C0012", f"\nPROPOSED_FIX: C0012\n{BLOCK}"),
        ("corrected repair under a CHALLENGE of C0012",
         f"\n### CHALLENGE C0012 | its repair edits the wrong line\nFIX:\n{BLOCK}")):
    reply = F1 + tail
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        found = rc.parse_findings("S", 2, reply)
    mine = [f for f in found if f.finding_id == "S_F1"]
    fix = mine[0].proposed_fix if mine else None
    sent = rc.repair_sent_for("C0012", reply)
    print(f"{title}: F1 stored with repair: {bool(fix)} | repair_sent_for(C0012): {bool(sent)}")
    if fix:
        bad += 1
if bad:
    print(f"FALSIFIED: in {bad} of 2 forms the new finding F1 took the repair sent for C0012")
