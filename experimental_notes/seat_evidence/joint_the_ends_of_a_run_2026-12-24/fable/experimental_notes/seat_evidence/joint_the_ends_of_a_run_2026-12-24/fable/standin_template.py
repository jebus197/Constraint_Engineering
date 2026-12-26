# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4840703ac4a05d6bcede1938464b6c490cb8d29929abcb8c9ae92770b51ba170
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# Stands in for the Claude program, as CLAUDE does in the test. What each seat does in each round is
# decided by WHAT(seat, rnd, how), which the line below defines for 1 scenario:
#   "notice1"/"notice0"  the allowance notice, with exit code 1 / 0
#   "crit"               a critical finding whose test shows that it is real (as in `steady`)
#   "small"              a small finding, as CLAUDE gives in rounds 0 and 1
#   "none"               NO FINDINGS, as CLAUDE says
#   any other text       printed as it is, exit code 0
import os, sys
seat, rnd = int(sys.argv[sys.argv.index("--model") + 1]), int(os.environ["PLAYED_ROUND"])
how = os.environ["PLAYED_HOW"]
#WHAT#
what = WHAT(seat, rnd, how)
if what in ("notice1", "notice0"):
    print("You've hit your session limit · resets 3am (Europe/London)")
    raise SystemExit(int(what[-1]))
if what not in ("crit", "small", "none"):
    print(what)
    raise SystemExit(0)
for c in range(1, 2 * rnd + 1):
    print(f"CONFIRM C{c:04d} | read again")
if what in ("crit", "small"):
    severity, shows = (0.9, "FALSIFIED") if what == "crit" else (0.3, "NOT FALSIFIED")
    n = 10 * rnd + seat
    print(f"FINDING_ID: F{n}\nFLAW_CLASS: 1\nSEVERITY: {severity}\nTARGET_FILE: bench/dm/_types.py\n"
          f"DESCRIPTION: definition {n} promises what it does not hold, number {n * 7919 % 101}\n"
          f"PROPOSED_FIX: say what definition {n} holds\nFALSIFIER:\n```python\nprint('{shows}')\n```")
else:
    print("NO FINDINGS: the target was read from its first line to its last, and nothing is new.")
