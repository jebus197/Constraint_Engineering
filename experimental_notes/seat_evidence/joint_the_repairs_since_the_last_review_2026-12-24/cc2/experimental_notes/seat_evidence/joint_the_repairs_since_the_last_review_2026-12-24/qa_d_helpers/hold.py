# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6c392fba74f27c8c19f5488cd430061f8069547f6a56b70be2953c79fa0791ec
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import sys, time
b = bytearray(int(sys.argv[1]) << 20)
b[::4096] = b"x" * len(b[::4096])
time.sleep(60)
