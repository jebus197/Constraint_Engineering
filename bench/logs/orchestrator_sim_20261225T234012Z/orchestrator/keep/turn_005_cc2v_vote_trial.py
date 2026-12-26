"""Turn 5 trial (Orchestrator-SIM). Read-only on the run. Takes the REAL FindingRegistry.resolve and the status
constants from bench/reference_runner_v3.py by AST (module not imported) and replays the CC2v step's own call
(reference_runner_v3.py:15452-15456: registry.resolve(finding_id, "CONFIRMED", round_idx) -> adjudicator defaults
to "tool", :3839) on copies of this run's entries.
 today  : the call as written (a model's CONFIRM passed with tool authority)
 R1     : the same call with adjudicator="model" (what resolve's own comment at :3875-3881 asks of a caller
          relaying an attestation)
usage: python3 -I -B keep/turn_005_cc2v_vote_trial.py <run_root> <logs_dir>
"""
import ast, copy, json, sys
from typing import Any, Dict, List, Optional, Tuple
RUN, LOGS = sys.argv[1], sys.argv[2]
src = open(RUN + "/bench/reference_runner_v3.py", encoding="utf-8").read()
tree = ast.parse(src)
want = {"EQUIPMENT_FAILURE_VERDICTS", "TERMINAL_STATUSES", "FINDING_STATUS_VOCABULARY", "TOOL_ONLY_STATUSES",
        "MODEL_ASSERTION_SUBSTITUTE", "MODEL_ASSERTABLE_STATUSES", "LIVE_STATUSES"}
body = []
for n in tree.body:
    if isinstance(n, (ast.Assign, ast.AnnAssign)):
        ts = n.targets if isinstance(n, ast.Assign) else [n.target]
        if any(getattr(t, "id", "") in want for t in ts):
            body.append(n)
    if isinstance(n, ast.ClassDef) and n.name == "FindingRegistry":
        res = [m for m in n.body if isinstance(m, ast.FunctionDef) and m.name == "resolve"]
        body.append(ast.ClassDef(name="Reg", bases=[], keywords=[], body=res, decorator_list=[]))
mod = ast.Module(body, []); ast.fix_missing_locations(mod)
ns = {"Dict": Dict, "List": List, "Tuple": Tuple, "Any": Any, "Optional": Optional,
      "DUPLICATE_REPAIR_FLOOR": 0.0}
try:
    exec(compile(mod, "runner(real)", "exec"), ns)
except NameError as e:
    print("constant needs a name I did not take:", e); raise
print("CONFIRMED may be asserted by:", ns["FINDING_STATUS_VOCABULARY"]["CONFIRMED"]["who_may_assert"],
      "| equipment-failure verdicts:", sorted(ns["EQUIPMENT_FAILURE_VERDICTS"]))
state = json.load(open(LOGS + "/runner_state.json"))
E = state["registry"]["entries"]
def run(entry, verdict_on_entry, mode):
    e = copy.deepcopy(entry)
    e["status"] = "OPEN"; e["status_log"] = []; e["falsifier_verdict"] = verdict_on_entry
    for k in ("equipment_failure", "hil_reason", "refused_transitions", "attestation_count"): e.pop(k, None)
    e["escalated"] = False
    r = ns["Reg"](); r.entries = {e["canonical_id"]: e}
    if mode == "today" or (mode == "r2" and verdict_on_entry in ns["EQUIPMENT_FAILURE_VERDICTS"]):
        r.resolve(e["canonical_id"], "CONFIRMED", 3)
    else: r.resolve(e["canonical_id"], "CONFIRMED", 3, adjudicator="model", evidence="CC2v CONFIRM 0.97", mechanism="cc2v_vote")
    return e["status"], e.get("status_adjudicator"), bool(e.get("equipment_failure")), len(e.get("refused_transitions", []))
base = E["C0043"]
print("\nentry C0043 (copy), reset to OPEN as it stood before the CC2v step; the vote is CONFIRM at 0.97")
print(" R2     : R1, except an entry whose falsifier verdict is an equipment failure keeps today's call, so it still")
print("          lands UNCONFIRMED and is still offered under UNRESOLVED (build_summary: unresolved_statuses = UNCONFIRMED only)")
print("%-22s | %-24s | %-24s | %-24s" % ("falsifier verdict", "today (as written)", "R1 (always 'model')", "R2"))
for v in ("ERROR", "UNTOOLABLE", "", "NON_DISCRIMINATING", "INTEGRITY_VIOLATION", "REFUTED", "TIMEOUT"):
    a = run(base, v, "today"); b = run(base, v, "r1"); c = run(base, v, "r2")
    print("%-22s | %-24s | %-24s | %-24s" % (repr(v), "%s by %s" % a[:2], "%s by %s" % b[:2], "%s by %s" % c[:2]))
print("offered under UNRESOLVED next round (status UNCONFIRMED) for an ERROR entry:  today %s | R1 %s | R2 %s" % tuple(
    run(base, "ERROR", m)[0] == "UNCONFIRMED" for m in ("today", "r1", "r2")))
crit = copy.deepcopy(base); crit["severity"] = 0.8
print("a CRITICAL entry its own falsifier REFUTED, after a CC2v CONFIRM: today %s (not counted by open_crit_high_count, :4044) | R2 %s (counted, :4044)" % (
    run(crit, "REFUTED", "today")[0], run(crit, "REFUTED", "r2")[0]))
# every round's CC2v record against the registry (run this each turn; ALARM = a vote stood as a tool verdict)
print()
for rnd, rr in enumerate(state["report_so_far"]["rounds"]):
    ver = rr.get("verification") or {}
    if ver.get("skipped"):
        print("round %d: CC2v skipped (%s)" % (rnd, ver.get("reason"))); continue
    for cid in ver.get("batch_ids", []):
        act = (ver.get("verdicts", {}).get(cid) or {}).get("action", "no parsable verdict")
        conf = (ver.get("verdicts", {}).get(cid) or {}).get("confidence")
        logs = [x for x in E[cid].get("status_log", []) if x["round"] == rnd]
        first = logs[0] if logs else {"from": "?", "to": "(no transition)", "adjudicator": "-"}
        fv = E[cid].get("falsifier_verdict")
        alarm = (act == "CONFIRM" and first["to"] == "CONFIRMED" and first["from"] in ("OPEN", "CONTESTED"))
        print("round %d: CC2v %s %s @%s | report says confirmed=%s rejected=%s | registry that round: %s -> %s by %s | falsifier verdict now %s | status now %s%s" % (
            rnd, act, cid, conf, ver.get("confirmed"), ver.get("rejected"), first["from"], first["to"], first["adjudicator"], fv, E[cid]["status"],
            "   <<< ALARM: check whether a tool confirmed it that round" if alarm else ""))
