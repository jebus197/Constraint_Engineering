# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 83eec18eb205941ccd928fd12cc0a1a1075cbdad363c881ce525b035e27527ac
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Apply my 2-line change to the repaired loop test (the Edit tool is refused here).
A folder is left out only when EVERY calendar day its name tells is 25 December 2026
or later. usage: python3 -B apply_the_day_reading.py <tree>"""
import pathlib, sys
f = pathlib.Path(sys.argv[1]) / "bench/tests/test_the_unattended_loop_producer_2026-11-04.py"
s = f.read_text(encoding="utf-8")
old = '''        def earlier(d):
            day = re.search(r"20\\d\\d-?[01]\\d-?[0-3]\\d", d.name)
            return day is None or day[0].replace("-", "") < "20261225"
'''
new = '''        def earlier(d):
            days = re.findall(r"20\\d\\d-?(?:0[1-9]|1[0-2])-?(?:0[1-9]|[12]\\d|3[01])", d.name)
            return not days or min(x.replace("-", "") for x in days) < "20261225"
'''
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
old_doc = '''        every folder of an earlier day, and every folder whose name tells no day."""
'''
new_doc = '''        every folder of an earlier day, and every folder whose name tells no day.
        A folder is left out only when every calendar day in its name is that late:
        a label holding another number, or an earlier day, keeps it under the test."""
'''
assert s.count(old_doc) == 1
s = s.replace(old_doc, new_doc)
f.write_text(s, encoding="utf-8")
print("applied")
