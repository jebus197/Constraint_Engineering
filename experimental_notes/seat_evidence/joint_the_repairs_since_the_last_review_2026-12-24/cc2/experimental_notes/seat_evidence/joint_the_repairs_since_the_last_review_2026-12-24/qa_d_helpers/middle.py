# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 16399127aa30c2ba7abf2e1ef844b1cad63aacaab3cdfa0dfebd89b45916ca4d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
import subprocess, sys, time
p = subprocess.Popen([sys.executable, sys.argv[1], sys.argv[2]])
print(p.pid, flush=True)
if sys.argv[3] == "stay":
    time.sleep(60)
