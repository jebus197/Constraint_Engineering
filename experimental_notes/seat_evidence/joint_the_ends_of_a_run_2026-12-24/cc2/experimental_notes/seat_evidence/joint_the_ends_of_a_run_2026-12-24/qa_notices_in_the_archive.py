# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6dc548359d7ec31dbed571e9fa330754cd5a807f30b7040979dfeb7934dacdbf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# Archived answers (bench/logs/*/r*_*.json) that are a notice of the Claude program, not an answer,
# put through the REAL checks of the runner's two routes. Reads only; no model is asked.
import collections, json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
from experiment_11_orchestrator import stalled_mid_stream, verdict_is_substantive  # the real ones
NOTICE = re.compile(r"API Error|hit your|usage limit|session limit|Prompt is too long|Execution error|"
                    r"Reached max turns|Credit balance|Invalid API key|/login|rate.limit|Overloaded|"
                    r"usage credits|spend limit|does not support this model|OAuth", re.I)
seen = collections.Counter()
rows = []
for f in sorted((REPO / "bench/logs").glob("*/r[0-9]*_*.json")):
    try:
        j = json.loads(f.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        continue
    if not isinstance(j, dict) or not isinstance(j.get("response"), str):
        continue
    t = j["response"].strip()
    if len(t) < 2000 and NOTICE.search(t):
        rows.append((f.parent.name[:44], f.name, len(t), bool(stalled_mid_stream(t)),
                     verdict_is_substantive(t), " ".join(t.split())[:150]))
for r in rows:
    print(r)
print(f"{len(rows)} short archived answers mention a notice")
