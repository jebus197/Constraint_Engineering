# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: a2c0ead0fad57a6ac52eb66421ebe580867dce9666ce81416f745166f71eb2bf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Stand-in for the `the copies on his Desktop` row: the REAL scripts/sync_desktop_mirrors.py
main(), with only its DESKTOP moved to a path that does not exist and is not under a
scratch root, so his real Desktop is never read or written. The checkout it runs from is
the panel's copy, which IS under a scratch root: the case of any clone or scratch copy."""
import sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "scripts"))
import sync_desktop_mirrors as S  # noqa: E402
S.DESKTOP = Path("/nonexistent_cc2_home/Desktop")
sys.argv = ["sync_desktop_mirrors.py"]
raise SystemExit(S.main())
