"""Every figure of the note on the orchestrator run of 25 December 2026, worked out from its files.

    python3 -B figures.py            from any folder; it finds the project above itself

It reads the run's own folder and, beside itself, the results of the checks that take minutes (each made by the
script of the same name): pairs.json (every test run on every other finding's corrected copy), recheck.json (every
test run again on the reviewed file), folded.json (every test run on the corrected file), known_faults.json (the
list of known faults, sealed before the start), readers_findings_1.json and _2.json (2 independent readers).
Every interval and every slope is worked out with 2 tools, and the script stops when they differ.
"""
import collections
import datetime as dt
import hashlib
import json
import math
import pathlib
import re

import mpmath as mp
import numpy as np
from scipy.stats import binomtest, linregress

HERE = pathlib.Path(__file__).resolve().parent
NAME = "orchestrator_sim_20261225T234012Z"
ROOT = next(p for p in [HERE, *HERE.parents] if (p / "bench/logs" / NAME).is_dir()) if any(
    (p / "bench/logs" / NAME).is_dir() for p in [HERE, *HERE.parents]) else pathlib.Path.cwd()
R = ROOT / "bench/logs" / NAME
START = [0, 18, 30, 42, 44, 47]                                          # number of the last entry before each round


def load(name):
    return json.loads((HERE / name).read_text())


def rnd(c):
    return next(r for r in range(5, -1, -1) if int(c[1:]) > START[r])


def share(k, n, exact=False):
    """k of n with its 95 per cent interval: Wilson, or Clopper-Pearson when exact. SciPy and mpmath."""
    a = binomtest(k, n).proportion_ci(0.95, "exact" if exact else "wilson")
    if exact:
        f = lambda p, lo: mp.nsum(lambda i: mp.binomial(n, i) * p**i * (1 - p)**(n - i), [k, n] if lo else [0, k])
        for q, lo in ((a.low, True), (a.high, False)):
            if 0 < q < 1:
                assert abs(f(mp.mpf(q), lo) - mp.mpf("0.025")) < 1e-9, (k, n, q)
    else:
        z = mp.sqrt(2) * mp.erfinv(mp.mpf("0.95")); p = mp.mpf(k) / n; m = p + z**2 / (2 * n)
        h = z * mp.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)); d = 1 + z**2 / n
        assert abs((m - h) / d - a.low) < 1e-9 and abs((m + h) / d - a.high) < 1e-9, (k, n)
    return f"{k} of {n} = {k / n:.4f} [{a.low:.4f}, {a.high:.4f}]{' exact' if exact else ''}"


def gamma(c):
    """1 minus the slope of log(findings so far) on log(round number). SciPy and mpmath."""
    x, y = np.log(np.arange(1, len(c) + 1)), np.log(np.cumsum(c)); a = 1 - linregress(x, y).slope
    X, Y = [mp.log(i + 1) for i in range(len(c))], [mp.log(sum(c[:i + 1])) for i in range(len(c))]
    mx, my = mp.fsum(X) / len(X), mp.fsum(Y) / len(Y)
    b = 1 - mp.fsum((p - mx) * (q - my) for p, q in zip(X, Y)) / mp.fsum((p - mx)**2 for p in X)
    assert abs(a - float(b)) < 1e-12
    return round(float(a), 4)


rep, state = json.loads((R / "b20_memory_report.json").read_text()), json.loads((R / "runner_state.json").read_text())
E = state["registry"]["entries"]; log = (R / "console.log").read_text(); LINES = log.splitlines()
replies = {f.name[:-5]: json.loads(f.read_text()) for f in sorted(R.glob("r[0-5]_*.json"))}
ids = sorted(E); DECL = [c for c in ids if re.match(r"\W{0,4}CONVERGENCE DECLAR", E[c]["description"].strip())]
print("1. THE RUN")
raw = [sum(1 for c in ids if rnd(c) == r) for r in range(6)]
print("  entries", len(ids), "per round", raw, "| declarations of being finished", DECL, "| findings", len(ids) - len(DECL))
print("  status", dict(collections.Counter(e["status"] for e in E.values())), "| replies", share(len(replies), 36))
print("  seconds per round", re.findall(r"  Round \d: \d+ findings, ([\d.]+)s", log), "| calls of stand-ins", len(rep["_sim_dispatches"]))
print("  per reviewer", dict(collections.Counter(str(e.get("source_model") or e.get("model_id") or e.get("model")) for e in E.values())))
print("  gates", state["gate_history"], "| new by the harness", state["novelty_counts"])

print("2. HOW MANY SEPARATE FAULTS")
P = load("pairs.json"); known = {x["key"]: x for x in load("known_faults.json")["final"]}
maps = [{x["id"]: (x["fault"], x["verdict"]) for x in load(f"readers_findings_{i}.json")["entries"]} for i in (1, 2)]
print("  2 readers: same verdict", sum(maps[0][c][1] == maps[1][c][1] for c in ids), "of 52 | same fault", sum(maps[0][c][0] == maps[1][c][0] for c in ids), "of 52, and 50 with C0051, which the 2 readers call new under 2 different names")
for i, m in enumerate(maps, 1):
    first = {}
    for c in ids:
        first.setdefault(m[c][0], c)
    f = {k: m[c][1] for k, c in first.items() if c not in DECL}
    print(f"  reader {i}: entries", dict(collections.Counter(v for _, v in m.values())), "| separate", len(f), dict(collections.Counter(f.values())),
          "| new per round", [sum(1 for k in f if rnd(first[k]) == r) for r in range(6)], "| gamma of that", gamma([max(0, sum(1 for k in f if rnd(first[k]) == r)) for r in range(6)]))
real = {k for k, x in known.items() if x["verdict"] == "REAL"}
for i, m in enumerate(maps, 1):
    print("  known real faults", len(real), f"| filed again by the sorting of reader {i}", share(len(real & {v[0] for v in m.values()}), len(real), True), "| not filed", sorted(real - {v[0] for v in m.values()}))
per = {k: [P[k].get(str(r), 0) for r in range(6)] for k in ("either", "both")}
dec = {k: sum(1 for g in P["groups_" + k].values() if set(g) <= set(DECL)) for k in per}
print("  by running, linked when either correction silences the other's test", per["either"], "| only when both do", per["both"], "| of these only declarations", dec)
wrong = [x for x in P["links"] if x["reading"].startswith("DIFFERENT")]
print("  links by likeness of wording that the tests contradict", share(len(wrong), len(P["links"])), "| per round", [sum(1 for x in wrong if x["round"] == r) for r in range(6)],
      "| all readings", dict(collections.Counter(x["reading"] for x in P["links"])))

RUNS = {"1": ("30 August 16:12", 4, 0.62), "2": ("30 August 23:52", 4, 1.23), "3": ("1 September 00:39", 4, 0.78), "4": ("1 September 04:05", 7, 2.0),
        "5": ("1 September 14:56", 4, 1.13), "6": ("1 September 21:42", 1, 0.68), "7": ("1 September 23:18", 5, 1.88), "8": ("8 September 03:30", 4, 4.05)}  # rounds and hours: compare_runs.py on the folders bench/logs/sim45_*
KNOWN = {x["key"]: x for x in json.loads((HERE / "known_faults.json").read_text())["final"]}; none = every = 0
print("  THE 8 EARLIER RUNS ON THIS FILE, from the sealed list: entries, separate faults, real, arguable, entries that name no fault, rounds, hours")
for n, (when, rounds, hours) in RUNS.items():
    of = {k: [e for e in x["entries"] if e.startswith(n + "-")] for k, x in KNOWN.items()}; of = {k: e for k, e in of.items() if e}
    kind = {v: [k for k in of if KNOWN[k]["verdict"] == v] for v in ("REAL", "ARGUABLE", "NOT_A_FAULT")}
    empty = sum(len(of[k]) for k in kind["NOT_A_FAULT"]); total = sum(map(len, of.values())); none += empty; every += total
    print("   ", when, "|", total, "|", len(kind["REAL"]) + len(kind["ARGUABLE"]), "|", len(kind["REAL"]), "|", len(kind["ARGUABLE"]), "|", empty, "|", rounds, "|", hours)
print("  entries that name no fault: earlier runs", share(none, every), "| this run", share(2, len(ids)))
new = [sorted({v[0] for v in m.values() if v[1] == "REAL"} - set(KNOWN)) for m in maps]; apart = sorted(c for c in ids if maps[0][c][0] != maps[1][c][0])
print("  real faults of this run that no earlier run had: reader 1", new[0], "| reader 2", new[1], "| sorted differently:", {c: (maps[0][c][0], maps[1][c][0]) for c in apart})
print("  decided by running (new_fault.py) and by the refuter: C0022 and C0025 are a fault of their own, so reader 1 is right:", len(real & {v[0] for v in maps[0].values()}), "known real faults again,", len(new[0]), "new, not filed", len(real - {v[0] for v in maps[0].values()}))

print("3. WHAT THE REVIEWERS WERE TOLD ABOUT WHAT IS LEFT")
by_run = [9, 5, 3, 1, 0, 1]; assert [a - (dec["either"] if r == 5 else 0) for r, a in enumerate(per["either"])] == by_run, per
bar = lambda s, i: round(sum(s[j] / raw[j] for j in range(max(0, i - 3), i)) / min(3, i), 3)
print("  mean share of new findings, last 3 rounds: told in rounds 3, 4, 5", [bar(state["novelty_counts"], i) for i in (3, 4, 5)], "| by running", [bar(by_run, i) for i in (3, 4, 5)], "| the warning needs less than 0.25")
print("  gamma: shown", [round(g, 4) for g in state["gamma_history"]], "| by running before rounds 3, 4, 5 and at the end", [gamma(by_run[:n]) for n in (3, 4, 5, 6)], "| threshold 0.41")

phrase = lambda g: "strong depletion" if g >= 0.45 else "moderate depletion" if g >= 0.30 else "productive phase"       # bench/reference_runner_v3.py:20914-20930
print("  the same message in words, rounds 3, 4, 5: told", [phrase(g) for g in state["gamma_history"][2:5]], "| by running", [phrase(gamma(by_run[:n])) for n in (3, 4, 5)])

print("4. TESTS AND REPAIRS")
print("  every test again on the reviewed file", dict(collections.Counter(x["says_now"] for x in load("recheck.json"))))
F = load("folded.json"); fv = {c: F[f"folded|{c}"] for c in ids}
n = collections.Counter(v for c, v in fv.items() if c not in DECL)
print("  on the corrected file, 50 findings: silent", share(n["REFUTED"], 50), "| still fire", share(n["CONFIRMED"], 50), sorted(c for c, v in fv.items() if v == "CONFIRMED" and c not in DECL), "| no verdict", share(n["ERROR"], 50))
print("  repairs", dict(collections.Counter(str((e.get("fix_efficacy") or {}).get("outcome")) for e in E.values())))
closed, tried = {}, {}
for i, l in enumerate(LINES):
    m = re.search(r"CLOSED (C\d{4}): verified fix", l)
    if m:
        closed.setdefault(m[1], i)
    m = re.search(r"fix-efficacy (C\d{4}): ", l)
    if m:
        tried.setdefault(m[1], i)
print("  closed as verified fix before their repair was tried", share(sum(1 for c, i in closed.items() if tried.get(c, 10**9) > i), len(closed)))

print("5. THE ORCHESTRATOR")
O = R / "orchestrator"; D = [json.loads(x) for x in (O / "decisions.jsonl").read_text().splitlines()]
over = [dt.datetime.strptime(x, "%H:%M:%S") for x in re.findall(r"\[([\d:]+)\]   Round \d: \d+ findings", log)]
for d in D:
    print("  turn", d["turn"], d["decision"], d["at"], d["seconds"], "s", d["commands_it_ran"], "commands | words for the HIL", len(str(d.get("for_the_hil") or "").split()))
said = [dt.datetime.strptime(d["at"][11:19], "%H:%M:%S") for d in D]
late = [round((said[r + 1] - over[r]).total_seconds() % 86400 / 60, 1) for r in range(6)]
print("  its decision on rounds 0 to 5 came", late, "minutes after that round had closed; the next round closed", [round((b - a).total_seconds() % 86400 / 60, 1) for a, b in zip(over, over[1:])], "minutes after it")
print("  minutes", round(sum(d["seconds"] for d in D) / 60, 1), "| commands", sum(d["commands_it_ran"] for d in D), "| answers of the HIL", len((O / "hil.jsonl").read_text().splitlines()))
B = load("faults_seen_before.json")["faults"]; notes = (HERE / "watch_notes.md.txt").read_text().splitlines()
for b in B:                                                                    # each claim is held against the notes written during the run
    assert not b["watch"] or any(l.startswith(f"| {b['watch']} |") for l in notes), b
    assert b["watch"] or not any(b["ticket"] in l and not l.startswith(("| not seen by me |", "| known before")) for l in notes if l.startswith("|")), b
print("  faults of the harness it found by itself", len(B), "| in the ticket store before the run", sum(1 for b in B if b["store"]), "| of the others seen by the session's own watch too", sum(1 for b in B if b["watch"] and not b["store"]),
      "| neither", sum(1 for b in B if not b["watch"] and not b["store"]))
use = collections.Counter(); cost = 0.0; seen = []
for p in sorted(O.glob("turn_*_stream.jsonl")):
    for l in p.read_text(errors="replace").splitlines():
        try:
            x = json.loads(l)
        except ValueError:
            continue
        if x.get("type") == "result":
            use.update({k: v for k, v in (x.get("usage") or {}).items() if isinstance(v, int)}); cost += x.get("total_cost_usd") or 0
        c = (x.get("message") or {}).get("content")
        for b in c if isinstance(c, list) else []:
            if b.get("type") == "tool_result":
                k = b.get("content"); seen.append(k if isinstance(k, str) else "\n".join(y.get("text", "") for y in k if isinstance(y, dict)))
print("  tokens", {k: use[k] for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")}, "| at list prices", round(cost, 2), "US dollars, nothing charged")
blob = " ".join(" ".join(s.split()) for s in seen).replace('\\"', '"').replace("\\n", " "); blob = " ".join(blob.split()); hit = total = 0
for d in replies.values():
    for l in d["response"].splitlines():
        l = " ".join(l.split())
        if len(l) >= 50:
            total += 1; hit += l[:120] in blob
print(f"  lines of 50 characters or more in the 36 replies: {total}, seen on its screen {hit} = {hit / total:.3f} (a count of all, no interval)")
votes = [(i.strip(), " ".join(t.split())) for d in replies.values() for i, t in re.findall(r"<<<CDSFL_FIELD field=VERDICT id=([^>]*)>>>(.*?)<<<CDSFL_FIELD_END>>>", d["response"], re.S)]
print("  votes in envelopes", len(votes), "| dropped because of the label or a 2nd word", sum(1 for i, t in votes if not re.fullmatch(r"C\d{4}", i) or len(t.split()) != 1))

said = json.loads((HERE / "readers_statements.json").read_text())["claims"]; kind = collections.Counter(x["verdict"] for x in said); could = len(said) - kind["NOT_CHECKABLE"]
print("  statements checked by an independent reader", len(said), dict(kind), "| false", share(kind["FALSE"], could), "| fully true", share(kind["TRUE"], could))
sealed = next(x["sealed_body"]["payload"] for x in json.loads((R / "experiment_chain.json").read_text())["records"] if x["sealed_body"]["artifact_type"] == "experiment_report")
X = load("as_stored.json"); print("  the tests exactly as stored, after the end:", dict(collections.Counter(X["said"].values())), "| on the reviewed file 52 fire")
W = load("readers_refuter.json"); print("  the refuter:", dict(collections.Counter(x["verdict"] for x in W["items"])), "of", len(W["items"]), "| repairs of the orchestrator", len(load("readers_repairs.json")["repairs"]), dict(collections.Counter(x["holds"] for x in load("readers_repairs.json")["repairs"])))
print("  parts of the report inside the seal", len(set(rep) & set(sealed)), "of", len(rep))

print("6. THE 3 PREDICTIONS OF 3 NOVEMBER")
print("  O1 settled by tools", share(len(ids), len(ids)), "|", share(len(ids), len(ids), True), "| without the 2 declarations", share(50, 50), "|", share(50, 50, True))
print("  O2", rep["convergence_reason"][:230] if isinstance(rep.get("convergence_reason"), str) else rep.get("convergence_reason"))
print("  the reviewed file", hashlib.sha256((ROOT / "bench/dm/_memory.py").read_bytes()).hexdigest()[:16], "| sealed list", hashlib.sha256((HERE / "known_faults.json").read_bytes()).hexdigest()[:16])
