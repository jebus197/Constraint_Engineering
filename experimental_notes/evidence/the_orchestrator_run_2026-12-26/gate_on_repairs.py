"""The gate that judges each proposed repair: what it decided in the orchestrator run, and in every run before it.

    python3 -B gate_on_repairs.py            from any folder; it finds the project above itself

Each repair gets a score between 0 and 1, and is refused when the project's mathematical model says that it would raise
the remaining risk of its class of fault instead of lowering it. The lowest score that does not raise it is the
threshold. A repair that cannot be put into the file, does not compile or worsens a text is turned away before that and
has no score that counts; these are listed apart. Here the threshold of every decision of the run is worked out again from that model with 2 tools (SciPy and
mpmath) and compared with what the run wrote down, and the decisions are read on 2 routes (the report and the log). The
script stops when 2 of them differ. It changes nothing.
"""
import collections
import hashlib
import json
import pathlib
import re

import mpmath as mp
from scipy.optimize import brentq
from scipy.stats import binomtest

HERE = pathlib.Path(__file__).resolve().parent
NAME = "orchestrator_sim_20261225T234012Z"
ROOT = next((p for p in [HERE, *HERE.parents] if (p / "bench/logs" / NAME).is_dir()), pathlib.Path.cwd())
LOGS = ROOT / "bench/logs"
UNCURED = "FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER"


def risk_after(r, s, q=0.5, nu_b=0.05, nu_f=0.20):
    """The model's 3 steps (detection, resolution, re-injection), as in the appendix of the project."""
    found = r * (1 - q) / (1 - q * r)
    base = s * found + (1 - s) * r
    new = 1 - (1 - nu_b) * (1 - (1 - s) * nu_f)
    return base * (1 - new) + new


def threshold(r):
    """The score at which the risk stays as it is; SciPy, then mpmath."""
    a = brentq(lambda s: risk_after(r, s) - r, 0.0, 1.0, xtol=1e-14) if risk_after(r, 1.0) < r else 1.0
    b = float(mp.findroot(lambda s: risk_after(mp.mpf(r), s) - mp.mpf(r), a)) if a < 1.0 else 1.0
    assert abs(a - b) < 1e-9, (r, a, b)
    return a


def share(k, n):
    """k of n with its Wilson interval at 95 per cent; SciPy and mpmath."""
    a = binomtest(k, n).proportion_ci(method="wilson"); z = mp.sqrt(2) * mp.erfinv(mp.mpf("0.95")); p = mp.mpf(k) / n
    m = (p + z**2 / (2 * n)) / (1 + z**2 / n); h = z / (1 + z**2 / n) * mp.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    assert abs(a.low - float(m - h)) < 1e-9 and abs(a.high - float(m + h)) < 1e-9
    return f"{k} of {n} = {k / n:.3f}, Wilson [{a.low:.3f}, {a.high:.3f}]"


def decisions(o):
    """Every decision of the gate below `o`, wherever the report keeps it."""
    if isinstance(o, dict):
        r = o.get("results")
        if isinstance(r, dict) and any(isinstance(x, dict) and "tristate" in x for x in r.values()):
            yield from ((k, x) for k, x in r.items() if isinstance(x, dict) and "tristate" in x)
        else:
            for k, v in o.items():
                if k != "registry":
                    yield from decisions(v)
    elif isinstance(o, list):
        for v in o:
            yield from decisions(v)


def effect(x):
    return ((x.get("gate_details") or {}).get("e1_efficacy") or {}).get("score", "no such part")


# ---------------------------------------------------------------------------------------------- the orchestrator run
report = json.loads((LOGS / NAME / "b20_memory_report.json").read_text())
entries = report["registry"]["entries"]
run = [(i, c, x) for i, r in enumerate(report["rounds"]) for c, x in decisions(r.get("sk_pipeline") or {})]
judged = [(i, c, x) for i, c, x in run if "passes_threshold" in x]
print("1. THE ORCHESTRATOR RUN")
print("   decisions", len(run), "on", len({c for _, c, _ in run}), "findings, by round",
      [sum(i == n for i, _, _ in run) for n in range(len(report["rounds"]))])
print("   passed on without a verdict, because the repair broke its own finding's test or gave none:",
      [c for _, c, x in run if "passes_threshold" not in x])
print("   turned away before the threshold:", [c for _, c, x in run if x["tristate"] == "REJECTED" and "passes_threshold" not in x])
print("   judged against a threshold", len(judged), "| refused", [c for _, c, x in judged if not x["passes_threshold"]])
log = (LOGS / NAME / "console.log").read_text(errors="replace")
said = re.findall(r"S_k \[(C\d+)\]: (ADMISSIBLE|REJECTED|ESCALATE)", log)
want = [(c, "REJECTED" if x.get("passes_threshold") is False else "ADMISSIBLE" if "passes_threshold" in x else "ESCALATE")
        for _, c, x in run]
assert said == want, "the log and the report tell 2 different stories"
print("   the log says the same,", len(said), "lines in the same order")
for _, c, x in judged:
    g = x["gate_inputs"]
    assert (g["nu_b"], g["nu_f"], g["q"], g["s_floor"]) == (0.05, 0.2, 0.5, 0.0), g
    t = threshold(g["R_old"])
    assert abs(t - x["s_star_effective"]) < 1e-6 and (risk_after(g["R_old"], x["sk"]) <= g["R_old"]) == x["passes_threshold"], c
print("   the threshold of all", len(judged), "worked out again with 2 tools: the same, and the same verdicts")
order = collections.defaultdict(list)
for _, c, x in judged:
    order[entries[c]["flaw_class"]].append((x["gate_inputs"]["R_old"], x["s_star_effective"], c))
for k, v in sorted(order.items()):
    print(f"   class of fault {k}: {len(v)} decisions, risk", " ".join(f"{r:.3f}" for r, _, _ in v[:10]), "| threshold",
          " ".join(f"{t:.3f}" for _, t, _ in v[:10]), "..." if len(v) > 10 else "", f"last {v[-1][1]:.3f}")
i, c, x = next(t for t in judged if not t[2]["passes_threshold"])
refused_one = c
print(f"   the refused repair: {c} in round {i}, score {x['sk']} against {x['s_star_effective']:.8f}; trial of the repair:",
      x["gate_details"]["e1_efficacy"]["detail"], "| the finding stands as", entries[c]["status"])
for line in log.splitlines():
    if c in line and ("fix-efficacy" in line or "S_k [" in line or "settle" in line):
        print("     ", line[:175])
untried = [(c, x) for _, c, x in judged if effect(x) is None]
later = collections.Counter((entries[c].get("fix_efficacy") or {}).get("outcome") for c, _ in untried)
print("   judged before the repair had been tried:", share(len(untried), len(judged)), "| their scores",
      dict(collections.Counter(x["sk"] for _, x in untried)))
print("   what the trial of these said later:", dict(later))
for c, x in untried:
    if (entries[c].get("fix_efficacy") or {}).get("outcome") == UNCURED:
        r = x["gate_inputs"]["R_old"]
        print(f"      {c}: passed at threshold {x['s_star_effective']:.3f}; with its trial it scores 0.6:",
              "refused" if risk_after(r, 0.6) > r else "passes")
print(f"   the first of a class has the risk 0.5 and the threshold {threshold(0.5):.4f}: a repair that does not cure (0.6)",
      "is refused" if risk_after(0.5, 0.6) > 0.5 else "passes")
r, place = 0.5, 1
while risk_after(r, 0.6) <= r:
    r = risk_after(r, 1.0); place += 1
print(f"   after repairs with full marks in the same class, the score of {refused_one} (0.6) is refused from place {place} on (threshold {threshold(r):.3f})")

# --------------------------------------------------------------------------------------------------- every run before
print("2. EVERY RUN BEFORE IT IN THE ARCHIVE")
seen, runs, twice = set(), [], 0
away, away_runs = collections.Counter(), set()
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
    whole = list(decisions(source))
    found = [(k, v) for k, v in whole if "passes_threshold" in v]
    if not whole:
        continue
    key = hashlib.sha256(json.dumps(whole, sort_keys=True, default=str).encode()).hexdigest()
    if key in seen:
        twice += len(found)
        continue
    seen.add(key)
    for _, v in whole:
        if v["tristate"] == "REJECTED" and "passes_threshold" not in v:
            g = v.get("gate_details") or {}
            away["it did not fit the file" if g.get("error") else "the file no longer compiled" if float(v.get("A") or 0) == 0
                 else "it added style faults to a text"] += 1
            away_runs.add(rep.parent.name)
    if not found:
        continue
    runs.append((str(d.get("start_time"))[:10], rep.parent.name, found))
every = [x for _, _, f in runs for _, x in f]
no = sum(str(x["passes_threshold"]) == "False" for x in every)
print("   runs with such decisions", len(runs), "| decisions", len(every), "| of runs that stand there twice, left out:", twice)
print("   refused by the threshold:", share(no, len(every)))
print("   the thresholds they were held against:", dict(collections.Counter(round(float(x.get("s_star_effective", x["s_star"])), 3) for x in every)),
      "(at 0 no score can fail)")
print("   turned away before the threshold:", sum(away.values()), "in", len(away_runs), "runs:", dict(away))
new = [(day, n, f) for day, n, f in runs if any("s_star_effective" in x for _, x in f)]
late = [x for _, _, f in new for _, x in f]
print("   decided by the corrected threshold (since 7 September 2026):", len(late), "in", len(new), "runs,",
      min(d for d, _, _ in new), "to", max(d for d, _, _ in new), "| thresholds",
      dict(collections.Counter(round(x["s_star_effective"], 3) for x in late)), "| lowest score", min(x["sk"] for x in late))
bad = [x for x in late if effect(x) == 0]
print("   of these, repairs that had been tried and did not cure:", len(bad), "| scores",
      dict(collections.Counter(round(x["sk"], 3) for x in bad)), "| passed:", sum(bool(x["passes_threshold"]) for x in bad))
print("   not tried when judged:", share(sum(effect(x) is None for x in late), len(late)))

# ------------------------------------------------------------------------------- a rule for untried and failed repairs
print("3. THE RULE THAT A REVIEWER (cc2) PROPOSED: only a repair whose own trial silenced its test may lower the risk")


def held(x):
    return "held, risk unmoved" if effect(x) is None else "refused" if effect(x) == 0 or not x["passes_threshold"] else "passes"


print("   the orchestrator run:", dict(collections.Counter(held(x) for _, _, x in judged)), "| September:", dict(collections.Counter(held(x) for x in late)))
print(f"   why the failed ones need it: as the first of its class a repair that does not cure (0.6) takes the risk from 0.5 to {risk_after(0.5, 0.6):.4f}")
