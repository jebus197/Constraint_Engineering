# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3b9c5f48f96a8077bc27ab584abb8bcf3e1df34b24692f02b805d6cf522a3c37
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(c): which archived answers does the substance test refuse, by route, and what do they say.
usage: python3 -B <this file>      from the project folder; reads bench/logs, asks no model."""
import json, pathlib, sys
ROOT = pathlib.Path.cwd()
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from experiment_11_orchestrator import verdict_is_substantive   # the REAL test, nothing retyped
for f in sorted((ROOT / "bench/logs").glob("*/r[0-9]*_*.json")):
    try:
        j = json.loads(f.read_text(encoding="utf-8"))
    except ValueError:
        continue
    if not isinstance(j, dict) or not isinstance(j.get("response"), str):
        continue
    why = verdict_is_substantive(j["response"])
    if why and j["response"].strip():
        again = j.get("decomposed") or (j.get("metadata") or {}).get("decomposed")
        who = "stand-in" if str(j.get("model_label", "")).endswith("-SIM") else "real"
        print(f"{who:8s} {'backup' if again else 'first '} {f.parent.name[:44]}/{f.name}: {why}\n"
              f"         {' '.join(j['response'].split())[:230]!r}")
# Honest short answers a seat might give in a late round, put to the same test.
for said in ("No new findings. Every finding above stands as written.",
             "Nothing new: I re-read the target and C0003 and C0007 stand.",
             "I have no further findings this round; I agree with the registry.",
             "CONVERGED. No material defect remains.",
             "No findings.", "None.", "NO NEW FINDINGS",
             "## Round 5\n\nNo new defects found; prior findings confirmed."):
    print(f"constructed: {verdict_is_substantive(said)!s:45s} <- {said!r}")
