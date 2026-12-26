# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f19363f1b1de0cc726525449c2fd56083fc9d505e2159a65b23bd4c9d43e3392
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Q3 pair 2: the declaration guard. Uses the REAL envelope parser (bench/field_envelope.fields_by_owner) on the 36 replies,
then 3 rules on every owner that carries a DESCRIPTION:
  NOW  : the live guard at bench/runner_core.py:2045, r"\\W{0,4}CONVERGED\\b"
  A    : the pattern of pf:024bc9103187, r"\\W{0,4}CONVERG(?:ED\\b|ENCE\\s+DECLAR)"
  B    : description begins with CONVERG (r"\\W{0,4}CONVERG") AND the owner carries no SEVERITY, no PROPOSED_FIX and no falsifier field
plus hand-built cases that each rule must get right."""
import sys, json, re, pathlib, collections
sys.path.insert(0, "bench")
from field_envelope import fields_by_owner
NOW = re.compile(r"\W{0,4}CONVERGED\b"); A = re.compile(r"\W{0,4}CONVERG(?:ED\b|ENCE\s+DECLAR)"); PRE = re.compile(r"\W{0,4}CONVERG", re.I)
FALS = ("FALSIFIER", "FALSIFIER_CODE", "FALSIFICATION")
def rule_B(f):
    d = f.get("DESCRIPTION", "")
    return bool(PRE.match(d)) and not any(k in f for k in ("SEVERITY", "PROPOSED_FIX") + FALS)
rules = {"NOW": lambda f: bool(NOW.match(f.get("DESCRIPTION", ""))), "A": lambda f: bool(A.match(f.get("DESCRIPTION", ""))), "B": rule_B}
seen = []
for p in sorted(pathlib.Path("bench/logs/orchestrator_sim_20261225T234012Z").glob("r[0-9]_*.json")):
    for owner, f in (fields_by_owner(json.loads(p.read_text())["response"]) or {}).items():
        if "DESCRIPTION" in f: seen.append((p.name.split("_2026")[0], owner, f))
print("owners with a DESCRIPTION envelope in the 36 replies:", len(seen))
for name, r in rules.items():
    hit = [(n, o, f["DESCRIPTION"][:50]) for n, o, f in seen if r(f)]
    print(f"  {name}: stands down {len(hit)}:", hit)
print("  field sets of the owners rule A or B stands down:", [sorted(f) for n, o, f in seen if rules["A"](f) or rules["B"](f)])
CASES = [  # (fields, is a declaration)
    ({"DESCRIPTION": "CONVERGENCE DECLARATION: nothing material remains"}, True),
    ({"DESCRIPTION": "CONVERGENCE DECLARED for this reviewer"}, True),
    ({"DESCRIPTION": "CONVERGED: no new defect"}, True),
    ({"DESCRIPTION": "Convergence: I have nothing further"}, True),
    ({"DESCRIPTION": "CONVERGENCE REACHED for this reviewer; nothing new"}, True),
    ({"DESCRIPTION": "CONVERGENCE DECLARATION is accepted by the parser even when a test fails", "SEVERITY": "0.6", "PROPOSED_FIX": "x"}, False),
    ({"DESCRIPTION": "CONVERGENCE of the CUSUM never resets after load", "SEVERITY": "0.5"}, False),
    ({"DESCRIPTION": "CONVERGED flag is set although the gate failed", "SEVERITY": "0.7"}, False),
]
for name, r in rules.items():
    wrong = [c[0]["DESCRIPTION"][:45] for c in CASES if r(c[0]) != c[1]]
    print(f"  {name}: {len(CASES) - len(wrong)} of {len(CASES)} hand-built cases right; wrong on {wrong}")
