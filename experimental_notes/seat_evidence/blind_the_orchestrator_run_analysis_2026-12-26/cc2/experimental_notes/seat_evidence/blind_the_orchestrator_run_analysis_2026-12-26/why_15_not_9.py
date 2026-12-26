# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 99a9d7f948efb98307c0e0721e04f683f7ea10cade58750433931a60a31ceb3a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Q3 pair 1: why does the session count 15 contradicted links of 42 and the orchestrator's probe_pair 9?
probe_pair (bench/fix_efficacy.py:299-355) applies each entry's STORED proposed_fix and gives a verdict only when that fix
cures its own falsifier in both directions; pairs.py uses the stored corrected_copy. Read, for each of the session's 15
'DIFFERENT, both ways' links, whether both entries' stored fixes cure their own test (the run's own fix_efficacy)."""
import json, collections
s = json.load(open("bench/logs/orchestrator_sim_20261225T234012Z/runner_state.json"))["registry"]["entries"]
E = {e.get("canonical_id"): e for e in (s.values() if isinstance(s, dict) else s)}
eff = lambda i: ((E[i].get("fix_efficacy") or {}).get("outcome") if isinstance(E[i].get("fix_efficacy"), dict) else E[i].get("fix_efficacy"))
L = json.load(open("experimental_notes/evidence/the_orchestrator_run_2026-12-26/pairs.json"))["links"]
diff = [x for x in L if x["reading"] == "DIFFERENT, both ways"]
c = collections.Counter(); rows = []
for x in diff:
    a, b = eff(x["later"]), eff(x["earlier"]); ok = a == b == "FIX_CURES_ITS_OWN_FALSIFIER"
    c[ok] += 1; rows.append((x["later"], x["earlier"], x["round"], a, b))
print("session's DIFFERENT-both-ways links:", len(diff), "| both stored fixes cure their own test:", c[True], "| not:", c[False])
for r in rows: print("  ", r)
