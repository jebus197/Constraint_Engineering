# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f45668d24a8b370ea032ffbfe4c00efc604748305da5f7a5a38abc0a4c180306
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Were there refusals of the gate on repairs before the orchestrator run?

    python3 -B earlier_refusals.py            from the repository root; changes nothing

Walks every *_report.json in bench/logs (depth 1, as gate_on_repairs.py does) and every dict that carries a `tristate`,
WHEREVER it sits (registry included), and every console/run log line `S_k [Cnnnn]: REJECTED`.
"""
import collections, json, pathlib, re
ROOT = pathlib.Path.cwd(); LOGS = ROOT / "bench/logs"; NAME = "orchestrator_sim_20261225T234012Z"


def walk(o, path=()):
    if isinstance(o, dict):
        if "tristate" in o:
            yield path, o
        for k, v in o.items():
            yield from walk(v, path + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + (i,))


per_run = collections.OrderedDict()
for rep in sorted(LOGS.glob("*/*_report.json")):
    if "harvest" in str(rep) or rep.parent.name == NAME:
        continue
    try:
        d = json.loads(rep.read_text(errors="replace"))
    except ValueError:
        continue
    rej = [(p, o) for p, o in walk(d) if o.get("tristate") == "REJECTED"]
    if rej:
        per_run[rep.parent.name] = rej
print("reports (not the orchestrator run) with a REJECTED tristate anywhere:", len(per_run))
for name, rej in per_run.items():
    where = collections.Counter("registry" if "registry" in p else "rounds" if "rounds" in p else str(p[:1]) for p, _ in rej)
    pt = collections.Counter(repr(o.get("passes_threshold", "absent")) for _, o in rej)
    sk = sorted({round(o.get("sk", -1), 3) for _, o in rej if isinstance(o.get("sk"), (int, float))})
    star = sorted({round(o.get("s_star_effective", o.get("s_star", -1)) or -1, 3) for _, o in rej})
    print(f"  {name}: {len(rej)} REJECTED | where {dict(where)} | passes_threshold {dict(pt)} | sk {sk[:6]} | S* {star[:4]}")
lines = collections.Counter()
for f in LOGS.rglob("*.log"):
    if NAME in str(f) or "harvest" in str(f):
        continue
    try:
        n = len(re.findall(r"S_k \[C\d+\]: REJECTED", f.read_text(errors="replace")))
    except OSError:
        continue
    if n:
        lines[str(f.relative_to(ROOT))] = n
print("log files (not the orchestrator run) with `S_k [Cnnnn]: REJECTED` lines:", dict(lines))

# The same walk as gate_on_repairs.py (its decisions(), rounds only, runs that stand twice left out), but keeping the
# decisions it drops because they carry no `passes_threshold`.
import hashlib, sys
sys.path.insert(0, str(ROOT / "experimental_notes/evidence/the_orchestrator_run_2026-12-26"))
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import gate_on_repairs as G
seen, runs, allrej, a0 = set(), 0, 0, 0
for rep in sorted(LOGS.glob("*/*_report.json")):
    if "harvest" in str(rep) or rep.parent.name == NAME:
        continue
    try:
        d = json.loads(rep.read_text(errors="replace"))
    except ValueError:
        continue
    if not isinstance(d, dict):
        continue
    source = d["rounds"] if isinstance(d.get("rounds"), (list, dict)) else d
    found = list(G.decisions(source))
    key = hashlib.sha256(json.dumps(found, sort_keys=True, default=str).encode()).hexdigest()
    if not found or key in seen:
        continue
    seen.add(key)
    rej = [x for _, x in found if x.get("tristate") == "REJECTED"]
    if rej:
        runs += 1; allrej += len(rej); a0 += sum(float(x.get("A") or 0) == 0 for x in rej)
print(f"by gate_on_repairs.py's own walk, keeping what it drops: {allrej} REJECTED decisions in {runs} earlier runs,"
      f" {a0} of them with A = 0 (the repair did not apply or did not parse)")
