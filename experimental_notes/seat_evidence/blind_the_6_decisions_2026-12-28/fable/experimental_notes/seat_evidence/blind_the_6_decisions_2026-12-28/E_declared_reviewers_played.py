# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 68a9f0220650caf4c44cf200c2a610e3b359e810d96a4d71fe89b153e5ab87b8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question E(c): `bench/paid_start.declared_reviewers` played on the real panel and
the 4 arm files of experiment 56. Starts nothing, asks nobody, imports no launcher.
Run: python3 -B experimental_notes/seat_evidence/blind_the_6_decisions_2026-12-28/E_declared_reviewers_played.py
"""
import json, sys, os
from pathlib import Path
from types import SimpleNamespace
REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_seat_shadow")
from bench import paid_start
import experiment_11_orchestrator as seats

def play(names):
    exp = seats.load_default_config()
    try:
        paid = paid_start.declared_reviewers(exp, SimpleNamespace(models=names))
    except SystemExit as e:
        return f"REFUSED ({str(e)[:110]})"
    return {"paid": paid, "roster": [(m.label, m.role, m.api, m.model_id, m.secondary_api, m.secondary_model_id)
                                     for m in exp.models]}

for f in sorted((REPO / "bench" / "exp56_configs").glob("*.json")):
    names = json.loads(f.read_text())["models"]
    r = play(names)
    print(f"\n{f.name}: names {names}")
    if isinstance(r, str):
        print("  ", r)
    else:
        print("   costs money:", r["paid"])
        for row in r["roster"]:
            print("   ", row)
print("\nATTACKS")
for names in (["CC2", "CC2"], ["Kimi"], [], ["CC2b"], ["Fable"], ["CC2-SIM"], "CC2", ["Codex", "ChatGPT"], ["CC2", "Fable"]):
    r = play(names)
    print(f"  names {names!r}: ", r if isinstance(r, str) else (r["paid"], [(x[0], x[4], x[5]) for x in r["roster"]]))
