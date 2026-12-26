"""Turn 7 repair trial (Orchestrator-SIM). Read-only on the run; nothing is imported from the harness as a module:
the REAL functions parse_search_replace_blocks, apply_fix_blocks and _apply_back_promote are lifted out of
bench/reference_runner_v3.py by AST and executed here on the registry the close started from. Only the suite gate is
a stand-in (it replays the 2 refusals console.log recorded; I may not run the suite).
A = today.  B = the repair: (1) name the finding on every refusal, as :14139 already does for a gate refusal;
(2) put the fold's own lists in the report with the CLOSED entries it never saw.
usage: python3 -I -B keep/turn_007_fold_record_trial.py <run_root> <logs_dir>
"""
import ast, json, re, sys, hashlib
from pathlib import Path
from typing import List, Optional, Tuple, Any, Dict
RUN, LOGS = sys.argv[1], sys.argv[2]
SRC = open(RUN + "/bench/reference_runner_v3.py", encoding="utf-8").read()
tree = ast.parse(SRC)
want = {"FixBlock", "_looks_like_fix_path", "parse_search_replace_blocks", "apply_fix_blocks", "_apply_back_promote"}
segs = {n.name: ast.get_source_segment(SRC, n) for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in want}
# decorators are not in get_source_segment for classes on some versions: take them from the node
for n in tree.body:
    if isinstance(n, ast.ClassDef) and n.name == "FixBlock" and n.decorator_list:
        segs["FixBlock"] = "\n".join("@" + ast.get_source_segment(SRC, d) for d in n.decorator_list) + "\n" + segs["FixBlock"]
print("lifted from the real file:", sorted(segs))
state = json.load(open(LOGS + "/runner_state.json"))
before = (state.get("registry_before_the_close") or state["registry"])["entries"]
final = state["registry"]["entries"]
con = open(LOGS + "/console.log", encoding="utf-8", errors="replace").read()
gate_rej = dict(re.findall(r"apply-back REJECT (C\d{4}): (.*?) \(stays CLOSED", con))
promoted = re.findall(r"apply-back PROMOTE (C\d{4})", con)
pristine = open(RUN + "/bench/dm/_memory.py", encoding="utf-8").read()
working = open(LOGS + "/working/_memory.py", encoding="utf-8").read()
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()
class Reg:  # the one attribute _apply_back_promote reads
    def __init__(self, entries): self.entries = entries
def build(promote_src):
    logs = []
    import dataclasses
    ns = {"re": re, "Path": Path, "List": List, "Optional": Optional, "Tuple": Tuple, "Any": Any, "Dict": Dict,
          "dataclass": dataclasses.dataclass, "dataclasses": dataclasses, "NamedTuple": __import__("typing").NamedTuple,
          "_log": logs.append, "os": __import__("os")}
    for k in ("FixBlock", "_looks_like_fix_path", "parse_search_replace_blocks", "apply_fix_blocks"):
        if k in segs: exec(compile(segs[k], k, "exec"), ns)
    ns["_apply_back_gate"] = lambda mod, rel, test_cmd, finding=None, domain="": ((False, gate_rej[finding["canonical_id"]]) if finding["canonical_id"] in gate_rej else (True, "ok"))
    class P:  # write nowhere
        def write_text(self, *a, **k): pass
    ns["_APPLY_BACK_CTX"] = {"enabled": True, "applied": [], "rejected": [], "cumulative_source": pristine,
                             "rel_target": "bench/dm/_memory.py", "test_cmd": "", "working_path": P(), "archive_path": None, "domain": "statistics"}
    exec(compile(promote_src, "_apply_back_promote", "exec"), ns)
    return ns, logs
# ---------------- A: today
ns, logs = build(segs["_apply_back_promote"])
out = ns["_apply_back_promote"](Reg(before), 6); ctx = ns["_APPLY_BACK_CTX"]
namedA = {m for l in logs for m in re.findall(r"C\d{4}", l) if "PROMOTE" not in l}
print(f"A today : applied {len(ctx['applied'])} (== console PROMOTE list: {ctx['applied'] == promoted}), rejected {len(ctx['rejected'])}, "
      f"bytes == the run's working copy: {out == working}")
print(f"          refusals whose finding is NAMED in the log: {len(namedA)} of {len(ctx['rejected'])} {sorted(namedA)}; in the report: 0 (no key holds them)")
# ---------------- B: the repair, made on the lifted text of the real function
srcB = segs["_apply_back_promote"]
a1 = '''            _APPLY_BACK_CTX["rejected"].append((cid, "no_parseable_block"))
'''
a2 = '''            _APPLY_BACK_CTX["rejected"].append(
                (cid, f"apply:{err or 'failed'}"))
'''
assert a1 in srcB and a2 in srcB, "the lines the repair edits are not where I read them"
srcB = srcB.replace(a1, a1 + '''            _log(f"  apply-back REFUSE {cid}: no_parseable_block "
                 f"(stays CLOSED in registry; not applied to artefact)")
''').replace(a2, a2 + '''            _log(f"  apply-back REFUSE {cid}: apply:{err or 'failed'} "
                 f"(stays CLOSED in registry; not applied to artefact)")
''')
nsB, logsB = build(srcB)
outB = nsB["_apply_back_promote"](Reg(before), 6); ctxB = nsB["_APPLY_BACK_CTX"]
namedB = {m for l in logsB for m in re.findall(r"C\d{4}", l) if "PROMOTE" not in l}
def report_block(ctx, entries):   # what the repair adds to `result` beside the "apply-back CLOSE" line (:23206-23214)
    seen = set(ctx["applied"]) | {c for c, _ in ctx["rejected"]}
    return {"applied": list(ctx["applied"]), "rejected": [list(x) for x in ctx["rejected"]],
            "closed_never_offered": sorted(c for c, e in entries.items() if e["status"] == "CLOSED" and c not in seen),
            "reviewed_sha256": sha(pristine), "folded_sha256": sha(ctx["cumulative_source"])}
blk = report_block(ctxB, final)
print(f"B repair: applied {len(ctxB['applied'])}, rejected {len(ctxB['rejected'])}, bytes == working copy: {outB == working}, same lists as A: {ctxB['applied'] == ctx['applied'] and ctxB['rejected'] == ctx['rejected']}")
print(f"          refusals NAMED in the log: {len(namedB)} of {len(ctxB['rejected'])}; in the report: {len(blk['rejected'])} with a reason each")
print(f"          report block accounts for {len(blk['applied'])} + {len(blk['rejected'])} + {len(blk['closed_never_offered'])} = "
      f"{len(blk['applied']) + len(blk['rejected']) + len(blk['closed_never_offered'])} of {sum(1 for e in final.values() if e['status'] == 'CLOSED')} CLOSED entries")
print("          closed_never_offered:", blk["closed_never_offered"])
import collections; print("          reasons:", dict(collections.Counter(r.split(":")[0] + (":" + r.split(":")[1][:16] if r.startswith("apply") else "") for _, r in blk["rejected"])))
print("          lines A does not print and B does:", len(logsB) - len(logs))
# ---------------- try to break B
# 1. a second call (the function is idempotent across calls): must add no line and no entry
n0 = len(logsB); nsB["_apply_back_promote"](Reg(before), 6)
print("break 1, called twice: new log lines", len(logsB) - n0, "| lists unchanged:", len(ctxB["applied"]) == 23 and len(ctxB["rejected"]) == 21)
# 2. the block is built from the registry AT THE CLOSE; built from the FINAL registry instead it must still add up
b2 = report_block(ctxB, before)
print("break 2, block built before the settle and sweep: closed_never_offered =", b2["closed_never_offered"], "-> misses the", len(blk["closed_never_offered"]) - len(b2["closed_never_offered"]), "entries closed after the fold; so it must be built where the report is written, not at :23206")
json.dump(blk, open("keep/turn_007_fold_record_as_the_repair_would_write_it.json", "w"), indent=1)
