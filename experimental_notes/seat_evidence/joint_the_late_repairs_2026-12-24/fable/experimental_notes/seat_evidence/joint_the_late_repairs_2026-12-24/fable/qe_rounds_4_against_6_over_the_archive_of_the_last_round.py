# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5abf357ef6d0e17145cc07aab2026f6c31a95a59df253605a2eb24e693199f10
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: dbda10ee0711b83b2a391faded551581a9d8f2661e2e961aef4d7d2d729e9fae
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B(c). What 4 rounds against 6 changes, replayed over the archived stand-in runs.
For every *_report.json with stand-in seats: at which round the run ended (converged, halted
or its own cap), and at which round the review gate's stall clause would first fire if the run
had been given max_rounds = 4 and = 6 (bench/hil_review_trigger.py:assess on the run's own
gamma series, threshold 0.41, earliest round 3; the mechanical clause is not replayed: its
inputs are not in a report).  Reads only; prints counts with Wilson intervals."""
import json, math, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "bench"))
import hil_review_trigger as H
def wilson(k, n, z=1.959964):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return (round(c-h, 4), round(c+h, 4))
runs = {}
for base in ("bench/logs", "bench/logs_quarantine"):
    for rp in sorted((REPO / base).glob("*/*_report.json")):
        try: r = json.loads(rp.read_text())
        except Exception: continue
        if not isinstance(r, dict) or not isinstance(r.get("rounds"), list) or not r["rounds"]: continue
        if not any(str(m).endswith("-SIM") for m in (r.get("models") or [])): continue
        series = []
        for rd in r["rounds"]:
            g = rd.get("gamma_critical", rd.get("gamma_alt"))
            if not isinstance(g, (int, float)):
                g = (rd.get("hil_measured") or {}).get("gamma_critical")
            series.append(g)
        key = (str(r.get("target_file", "")), tuple(series), len(r["rounds"]))   # copies of 1 run count once
        runs.setdefault(key, dict(run=rp.parent.name, tgt=str(r.get("target_file", "")), series=series,
                                  n=len(r["rounds"]), conv=r.get("converged_at"), halted=bool(r.get("halted")),
                                  cap=r.get("max_rounds")))
rows = list(runs.values())
usable = [x for x in rows if all(isinstance(g, (int, float)) for g in x["series"])]
print(f"distinct archived stand-in runs: {len(rows)}; with a gamma value in every round: {len(usable)}")
def first_pause(x, max_rounds):
    for i in range(min(x["n"], max_rounds)):
        v = H.assess(H.RunEvidence(round_idx=i, max_rounds=max_rounds, gamma_critical=float(x["series"][i]),
                                   gamma_critical_threshold=0.41, earliest_round=3,
                                   gamma_critical_history=tuple(float(g) for g in x["series"][:i + 1])))
        if v.should_pause: return i
    return None
for name, pop in (("all targets", usable), ("bench/dm/_memory.py", [x for x in usable if x["tgt"].endswith("dm/_memory.py")])):
    n = len(pop)
    ended_by_3 = sum(1 for x in pop if x["n"] <= 3)            # never reaches round 3, the first a stall can be called
    reach = [x for x in pop if x["n"] >= 4]
    p4 = [x for x in pop if first_pause(x, 4) is not None]
    p6 = [x for x in pop if first_pause(x, 6) is not None]
    left6 = [x for x in p6 if first_pause(x, 6) < 5]
    print(f"{name}: {n} runs; ended within 3 rounds {ended_by_3} of {n} Wilson {wilson(ended_by_3, n)}; played a 4th round {len(reach)}")
    print(f"   stall pause under max_rounds=4: {len(p4)} of {n} Wilson {wilson(len(p4), n)}  (always at round 3, the last: the carried-on leg only closes)")
    print(f"   stall pause under max_rounds=6: {len(p6)} of {n} Wilson {wilson(len(p6), n)}  at rounds {sorted(first_pause(x, 6) for x in p6)}; with a round left to carry on into: {len(left6)}")
    longer = sum(1 for x in pop if x["n"] > 4)
    print(f"   runs whose own record goes past 4 rounds (so 6 can be replayed in full): {longer}")
