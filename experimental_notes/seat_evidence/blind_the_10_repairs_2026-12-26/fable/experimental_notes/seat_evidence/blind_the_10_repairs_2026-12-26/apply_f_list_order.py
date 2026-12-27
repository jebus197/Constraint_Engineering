# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 531dd45312da92d78d6eaac500651e6ff5103cd1493c7d663bb5dd80e40b1894
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Applies the order of the list for a person (`findings_for_a_person`) and its test.
Exact-match, once; a 2nd run changes nothing."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
f = ROOT / "bench/reference_runner_v3.py"
s = f.read_text(encoding="utf-8")
old = '''    marks alone do not do either: a finding that no tool ever settled carries none.
    """
    waiting = []
'''
new = '''    marks alone do not do either: a finding that no tool ever settled carries none.

    THE GRAVEST STANDS FIRST (seat `fable`, 2026-12-26), and among equals the one a tool handed
    over with a reason. Over the archive the list has up to 124 rows and 2 of 3 say only that
    nothing settled the finding; in the order of the register the gravest stood first in 21 of
    56 runs, and at place 69 of 124 at worst
    (experimental_notes/seat_evidence/blind_the_10_repairs_2026-12-26/f_list_order.py).
    """
    def _grave(row):
        try:
            return float(row["severity"] or 0)
        except (TypeError, ValueError):
            return 0.0

    waiting = []
'''
old2 = '''            or f"it ended {status}, and its own test said {verdict or 'nothing'}"})
    return waiting
'''
new2 = '''            or f"it ended {status}, and its own test said {verdict or 'nothing'}"})
    # Stable, so that equals keep the order of the register.
    waiting.sort(key=lambda row: (-_grave(row), not registry.entries[row["finding"]].get(
        "hil_escalated")))
    return waiting
'''
if "THE GRAVEST STANDS FIRST" not in s:
    assert s.count(old) == 1 and s.count(old2) == 1, (s.count(old), s.count(old2))
    f.write_text(s.replace(old, new).replace(old2, new2), encoding="utf-8"); print("runner: repaired")
else:
    print("runner: already repaired")

t = ROOT / "bench/tests/test_status_vocabulary_catalogue.py"
s = t.read_text(encoding="utf-8")
add = '''
    def test_the_gravest_stands_first_and_then_the_one_a_tool_handed_over(self):
        """Seat `fable`, 2026-12-26: a list of up to 124 rows is read from the top, and in the
        order of the register the gravest finding stood at place 69 of 124 at worst."""
        reg, ids = _registry(n=4, severity=0.3)
        for cid, fields in zip(ids, (
                {"status": "UNCONFIRMED"},
                {"status": "UNCONFIRMED", "severity": 0.9},
                {"status": "CLOSED", "falsifier_verdict": "CONFIRMED", "severity": 0.9,
                 "hil_escalated": True, "hil_reason": "the control crashed"},
                {"status": "OPEN", "severity": None})):
            reg.entries[cid].update(fields)
        listed = [w["finding"] for w in rr.findings_for_a_person(reg)]
        assert listed == [ids[2], ids[1], ids[0], ids[3]], listed
'''
if "test_the_gravest_stands_first" not in s:
    t.write_text(s.rstrip() + "\n" + add, encoding="utf-8"); print("test: added")
else:
    print("test: already there")
