# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3709fbe07aee11eb363464938cf6bf9e6bcaaa384ff05b44f4544e07aac962d9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import sys; sys.path[:0] = [".", "bench"]            # from the project's root
from bench.ordinal_gate import counted_severity
got = counted_severity("Grade 3 (CTCAE v6.0)", "engineering")       # critical in the words of exam 51's rules; engineering is its scale
print("filed at", got)
assert got is None or got >= 0.7, "FALSIFIED: a critical grade is filed below critical"
