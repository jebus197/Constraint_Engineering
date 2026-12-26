# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8169cfb975922114afd97ccbcd8bdfac020f3f761157ed69430b8f273298f2eb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Print the full text of tickets by id. Reads the local store, starts nothing."""
import sys, pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from bench.ticket_store import TicketStore
s = TicketStore(); s.load() if not s.all() else None
for tid in sys.argv[1:]:
    t = s.get(tid)
    print("=" * 20, tid, "|", getattr(t, "status", None), "|", getattr(t, "title", None))
    if t is None: continue
    d = t.__dict__
    for k, v in d.items():
        if k in ("title", "status", "tid"): continue
        if v in (None, "", [], {}): continue
        print(f"-- {k}: {v}")
