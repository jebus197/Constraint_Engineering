"""Turn 3 repair trial (Orchestrator-SIM). Read-only on the run; needs keep/turn_003_matrix_after_round_NN.json
(written by turn_003_tool_components_probe.py). Uses the REAL _corroborated_discounts and
_corroborated_novelty_series from bench/reference_runner_v3.py (taken by AST, module not imported).
 today    : the registry as it is
 repair A : a co-discovery link is not used as a discount when tools contradict it BOTH ways
            (D's falsifier CONFIRMED on T's corrected copy AND T's on D's) and BOTH falsifiers are shown able
            to go quiet (each REFUTED on its own corrected copy). Nothing is removed from `occasions`.
 repair A+B: A, plus a link between two entries of the same round rescued by A when one's correction
            silences the other's falsifier (so one new defect seen by 3 seats is not counted 3 times).
usage: python3 -I -B keep/turn_003_repair_trial.py <run_root> <logs_dir>
"""
import ast, copy, json, os, sys
from typing import Any, Dict, List, Optional, Tuple
RUN, LOGS = sys.argv[1], sys.argv[2]
here = os.getcwd()
rv = open(RUN + "/bench/reference_runner_v3.py", encoding="utf-8").read()
tree = ast.parse(rv)
want_f = {"_corroborated_discounts", "_corroborated_novelty_series", "_settled_novelty_series"}
want_a = {"_NON_NOVEL_TERMINAL_STATUSES"}
body = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in want_f)
        or (isinstance(n, (ast.Assign, ast.AnnAssign)) and any(getattr(t, "id", "") in want_a
            for t in (n.targets if isinstance(n, ast.Assign) else [n.target])))]
ns = {"Dict": Dict, "List": List, "Tuple": Tuple, "Any": Any, "Optional": Optional,
      "CRITICAL_SEVERITY_THRESHOLD": 0.7}   # only the critical series reads it; this trial reads the all-series
exec(compile(ast.Module(body, []), "runner(real)", "exec"), ns)
print("real names taken:", sorted(k for k in ns if k in want_f | want_a), "| non-novel statuses:", sorted(ns["_NON_NOVEL_TERMINAL_STATUSES"]))
state = json.load(open(LOGS + "/runner_state.json"))
R = state["completed_round"]
M = json.load(open(here + "/keep/turn_003_matrix_after_round_%02d.json" % R))["V"]
V = lambda i, k: M.get(f"{i}|{k}", "NO_COPY")
class Reg:                                   # the 1 attribute the real functions read
    def __init__(self, entries): self.entries = entries
E0 = state["registry"]["entries"]
series = lambda E: ns["_corroborated_novelty_series"](Reg(E), R)[0]
print("today      :", series(E0), " (runner_state novelty_counts:", state["novelty_counts"], ")")
assert series(E0) == state["novelty_counts"], "my extraction does not reproduce the run's own numbers"

def contradicted(d, t):
    return (V(d, "orig") == V(t, "orig") == "CONFIRMED" and V(d, t) == "CONFIRMED" and V(t, d) == "CONFIRMED"
            and V(d, d) == "REFUTED" and V(t, t) == "REFUTED")
def repair_a(E):
    E = copy.deepcopy(E); skipped = []
    for t, e in E.items():
        keep = []
        for o in e.get("occasions") or []:
            d = o.get("from_canonical")
            if o.get("via") == "codiscovery" and d and d != t and d in E and contradicted(d, t):
                skipped.append((d, t)); o = dict(o, via="codiscovery_tool_contradicted")   # stays on record, not an edge
            keep.append(o)
        e["occasions"] = keep
    return E, skipped
EA, skipped = repair_a(E0)
print("repair A   :", series(EA), " links not used:", " ".join(f"{d}->{t}" for d, t in sorted(skipped)))
def repair_ab(E, skipped):
    E = copy.deepcopy(E); added = []
    rescued = sorted({d for d, _ in skipped})
    for i in rescued:
        for j in rescued:
            if j < i and E[i]["open_since_round"] == E[j]["open_since_round"] and (
                    (V(i, j) == "REFUTED" and V(i, "orig") == "CONFIRMED") or (V(j, i) == "REFUTED" and V(j, "orig") == "CONFIRMED")):
                E[j].setdefault("occasions", []).append({"via": "codiscovery", "from_canonical": i, "round": E[i]["open_since_round"], "by": "tool"})
                added.append((i, j))
    return E, added
EAB, added = repair_ab(EA, skipped)
print("repair A+B :", series(EAB), " tool links added:", " ".join(f"{d}->{t}" for d, t in added))
print("gate limit : novel <= 2 (RunnerConfig.max_novel_findings, reference_runner_v3.py:1818; test at :10078)")
print("ATTEMPTS TO BREAK repair A")
# 1. it can only raise a count, never lower one
a0, a1 = series(E0), series(EA)
print("   never lowers any round's count              :", all(y >= x for x, y in zip(a0, a1)))
# 2. nothing leaves the registry or the overlap record
print("   entries and occasions all still present     :", len(EA) == len(E0) and all(len(EA[c].get("occasions") or []) == len(E0[c].get("occasions") or []) for c in E0))
# 3. an INVERTED / always-firing falsifier must not rescue itself (C0008's own copy does not silence it)
print("   always-firing falsifier (no quiet on own copy) rescued? :", any(V(d, d) != "REFUTED" for d, _ in skipped))
# 4. links where one side cannot be tested are left as today
untest = [(o["from_canonical"], t) for t, e in E0.items() for o in e.get("occasions") or []
          if o.get("via") == "codiscovery" and o.get("from_canonical") != t and "NO_COPY" in (V(o["from_canonical"], t), V(t, o["from_canonical"]))]
print("   links with a side that cannot be tested     :", len(untest), "-> all still discount:", not any(u in skipped for u in untest))
# 5. KNOWN BREAK: a falsifier that keys on its own correction's TEXT fires on every other correction
print("   KNOWN BREAK: a falsifier that checks for its own patch text contradicts every link it is on; "
      "the count then errs HIGH (run goes on longer), never low")
