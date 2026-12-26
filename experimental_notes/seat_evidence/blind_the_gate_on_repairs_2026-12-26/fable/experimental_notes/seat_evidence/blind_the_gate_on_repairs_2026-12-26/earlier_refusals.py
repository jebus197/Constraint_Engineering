# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ccecae3e1f71463d360a6b94c2c39818757e28a96787a71f63fd70dfafed90c4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Attack on "the gate on repairs refused a repair for the first time in this project" and "0 of 1,989 in 34 earlier runs".
Route 1: every decision of the gate in every archived report, WITH those that carry no threshold (gate_on_repairs.py drops them).
Route 2: the lines "S_k [C....]: REJECTED" of every console.log. The functions that read the reports are taken from
gate_on_repairs.py by its syntax tree. It changes nothing."""
import ast, collections, hashlib, json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
NAME = "orchestrator_sim_20261225T234012Z"
ROOT = next(p for p in HERE.parents if (p / "bench/logs" / NAME).is_dir())
LOGS = ROOT / "bench/logs"
SRC = (ROOT / "experimental_notes/evidence/the_orchestrator_run_2026-12-26/gate_on_repairs.py").read_text()
ns = {}
for node in ast.parse(SRC).body:
    if isinstance(node, ast.FunctionDef) and node.name in ("decisions", "effect"):
        exec(compile(ast.Module([node], []), "evidence", "exec"), ns)
decisions = ns["decisions"]


def why(x):
    if "passes_threshold" in x:
        return "judged by its score: " + ("passed" if x["passes_threshold"] else "REFUSED")
    g = x.get("gate_details") or {}
    one = (g.get("_prose_one_sided") or {}).get("outcome") if isinstance(g, dict) else None
    err = g.get("error") if isinstance(g, dict) else None
    return f"no threshold, tristate {x.get('tristate')}" + (f", could not be put in ({err})" if err else "") + (f", text file rule {one}" if one else "")


seen, rows, runs = set(), collections.Counter(), collections.defaultdict(collections.Counter)
for rep in sorted(LOGS.glob("*/*_report.json")):
    if "harvest" in str(rep):
        continue
    try:
        d = json.loads(rep.read_text(errors="replace"))
    except ValueError:
        continue
    if not isinstance(d, dict):
        continue
    source = d["rounds"] if isinstance(d.get("rounds"), (list, dict)) else d
    allof = list(decisions(source))
    if not allof:
        continue
    key = hashlib.sha256(json.dumps(allof, sort_keys=True, default=str).encode()).hexdigest()
    if key in seen:
        continue
    seen.add(key)
    side = "THIS RUN" if rep.parent.name == NAME else "earlier"
    for _, x in allof:
        rows[(side, why(x))] += 1; runs[(side, why(x))][rep.parent.name] += 1
print("ROUTE 1, the reports: every decision of the gate, a run that stands there twice counted once")
for (side, w), n in sorted(rows.items()):
    print(f"   {side:8s} {n:5d}  {w}  | in {len(runs[(side, w)])} runs")
earlier_refused = sum(n for (s, w), n in rows.items() if s == "earlier" and ("REJECTED" in w or "REFUSED" in w))
earlier_all = sum(n for (s, w), n in rows.items() if s == "earlier")
print(f"   earlier decisions of every kind {earlier_all}, of them refused {earlier_refused}")
print("ROUTE 2, the console logs: lines 'S_k [C....]: REJECTED', 1 log per run folder")
lines = collections.Counter(); folders = collections.defaultdict(set)
for log in sorted(LOGS.glob("*/console.log")):
    for m in re.finditer(r"S_k \[C\d+\]: REJECTED ([^\n]{0,60})", log.read_text(errors="replace")):
        t = m.group(1)
        k = ("its score below the threshold" if "Valley" in t else "could not be put in: " + re.search(r"'error': '(\w+)'", t).group(1)
             if "'error'" in t else "other (text file rule and the like)")
        side = "THIS RUN" if log.parent.name == NAME else "earlier"
        lines[(side, k)] += 1; folders[(side, k)].add(log.parent.name)
for (side, k), n in sorted(lines.items()):
    print(f"   {side:8s} {n:5d}  {k}  | in {len(folders[(side, k)])} run folders, first {sorted(folders[(side, k)])[0][:60]}")
