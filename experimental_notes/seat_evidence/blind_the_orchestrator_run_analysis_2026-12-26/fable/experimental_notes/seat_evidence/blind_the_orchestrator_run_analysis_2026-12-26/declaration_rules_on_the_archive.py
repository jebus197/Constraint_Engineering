# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 98f46bfddcf388bd61ed2dcd746611042960a27498521bfdf0ff482c9e6abe96
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 2 rival rules for a reviewer's declaration of being finished, measured on every archived reply that uses field envelopes.

Uses the REAL envelope reader (bench.runner_core.fields_by_owner, _envelope_field_changes). For every owner whose DESCRIPTION
begins with CONVERG (any case) it prints the first words and which fields the envelope carries, and what each rule says:
  NOW      re.match(r"\\W{0,4}CONVERGED\\b", d)                                   (bench/runner_core.py:2045)
  PATTERN  re.match(r"\\W{0,4}CONVERG(?:ED\\b|ENCE\\s+DECLAR)", d)                 (ticket 024bc9103187)
  BRANCH   NOW or (CONVERGENCE first and no SEVERITY, no FALSIFICATION, no PROPOSED_FIX in the envelope)   (the brief)
Reads only."""
import collections, json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(REPO))
from bench import runner_core as rc
NOW = lambda d, f: bool(re.match(r"\W{0,4}CONVERGED\b", d))
PATTERN = lambda d, f: bool(re.match(r"\W{0,4}CONVERG(?:ED\b|ENCE\s+DECLAR)", d))
BRANCH = lambda d, f: NOW(d, f) or (bool(re.match(r"\W{0,4}CONVERGENCE\b", d)) and "SEVERITY" not in f
                                    and not (f.get("FALSIFICATION") or "").strip() and not (f.get("PROPOSED_FIX") or "").strip())
rows, files, owners = [], 0, 0
for p in sorted((REPO / "bench/logs").glob("*/r[0-9]*_*.json")):
    try: resp = json.loads(p.read_text(errors="replace")).get("response") or ""
    except Exception: continue
    if not isinstance(resp, str) or rc.FIELD_BEGIN_PREFIX not in resp: continue
    files += 1
    for owner, f in (rc.fields_by_owner(resp) or {}).items():
        if "DESCRIPTION" not in f: continue
        owners += 1; d = rc._bounded_description(f["DESCRIPTION"])
        if re.match(r"\W{0,4}CONVERG", d, re.I):
            rows.append((p.parent.name[:34], p.name.split("_")[1][:12], owner[:22], sorted(k for k in f if k != "DESCRIPTION"), " ".join(d.split())[:74], NOW(d, f), PATTERN(d, f), BRANCH(d, f)))
print("replies with envelopes", files, "| owners with a DESCRIPTION", owners, "| of them beginning CONVERG", len(rows))
for r in rows: print(f"  {r[0]:34s} {r[1]:12s} {r[2]:22s} NOW={int(r[5])} PATTERN={int(r[6])} BRANCH={int(r[7])} | {r[3]} | {r[4]}")
print("stood down: NOW", sum(r[5] for r in rows), "| PATTERN", sum(r[6] for r in rows), "| BRANCH", sum(r[7] for r in rows))
