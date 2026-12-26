"""How many CONFIRM votes of 1 model were written into the register as a tool's proof? Own count over the archive, written without reading the reader's."""
import collections, json, pathlib, re
L = pathlib.Path("bench/logs"); seen = {}; rows = []
def votes(x, r=None):
    if isinstance(x, dict):
        r = x.get("round", r) if isinstance(x.get("round", r), int) else r
        for k, v in x.items():
            if k == "verdicts" and isinstance(v, dict):
                for f, w in v.items():
                    if isinstance(w, dict) and w.get("action") == "CONFIRM" and "confidence" in w: yield r, f, w["confidence"]
            else: yield from votes(v, r)
    elif isinstance(x, list):
        for v in x: yield from votes(v, r)
def register(x):
    if isinstance(x, dict):
        if isinstance(x.get("entries"), dict) and any(isinstance(e, dict) and "status_log" in e for e in x["entries"].values()): return x["entries"]
        for v in x.values():
            g = register(v)
            if g: return g
    elif isinstance(x, list):
        for v in x[:3]:
            g = register(v)
            if g: return g
for d in sorted(p for p in L.rglob("*") if p.is_dir()):
    files = [f for f in d.glob("*.json") if f.name in ("runner_state.json",) or f.name.endswith("_report.json")]
    if not files: continue
    reg, got = None, set()
    for f in files + sorted(d.glob("round_*.json")):
        try: x = json.loads(f.read_text())
        except Exception: continue
        reg = reg or register(x); got |= {(r, a, round(c, 3)) for r, a, c in votes(x) if r is not None}
    if reg: rows += [(d.name, r, a, c, reg.get(a)) for r, a, c in got if c >= 0.7]
rows = {(n, r, a): (c, e) for n, r, a, c, e in rows if e and e.get("status_log")}
once = {}                                                       # some runs are stored in 2 folders: the same finding with the same text and history counts once
for (n, r, a), (c, e) in rows.items(): once.setdefault((r, a, c, " ".join(str(e.get("description")).split())[:300], json.dumps(e["status_log"], sort_keys=True)[:400]), (n, r, a, c, e))
rows = {(n, r, a): (c, e) for n, r, a, c, e in once.values()}
print("votes to confirm with confidence 0.7 or more, with an entry and its history:", len(rows)); k = collections.Counter(); where = collections.Counter(); end = collections.Counter()
for (n, r, a), (c, e) in rows.items():
    hit = [s for s in e["status_log"] if s.get("to") == "CONFIRMED" and s.get("round") == r and s.get("adjudicator") == "tool" and not s.get("evidence")]
    code = e.get("falsifier_code") or e.get("falsifier") or ""; fires = str(e.get("falsifier_verdict") or "") == "CONFIRMED"
    kind = "no such step" if not hit else "as a tool, its test fires" if fires else "as a tool, no test at all" if not str(code).strip() else "as a tool, its test does not fire"
    k[kind] += 1
    if hit and not fires: where[n] += 1; end[(e.get("status"), e.get("status_adjudicator"))] += 1
print(dict(k)); print("runs:", dict(where)); print("how these entries ended:", dict(end))
stand = sorted({(n, a) for (n, r, a), (c, e) in rows.items() if (e.get("status"), e.get("status_adjudicator")) == ("CONFIRMED", "tool") and str(e.get("falsifier_verdict") or "") != "CONFIRMED" and any(s.get("to") == "CONFIRMED" and s.get("round") == r and s.get("adjudicator") == "tool" and not s.get("evidence") for s in e["status_log"])})
print("still standing as confirmed by a tool without a test:", len(stand), "findings in", len({n for n, a in stand}), "runs", sorted({n for n, a in stand}))
from scipy.stats import binomtest; from mpmath import mp, mpf, sqrt
bad, all_ = k["as a tool, no test at all"] + k["as a tool, its test does not fire"], len(rows); ci = binomtest(bad, all_).proportion_ci(method="wilson"); z = mpf("1.959963984540054"); q = mpf(bad) / all_
m, h = (q + z**2 / (2 * all_)) / (1 + z**2 / all_), z * sqrt(q * (1 - q) / all_ + z**2 / (4 * mpf(all_)**2)) / (1 + z**2 / all_); assert abs(float(m - h) - ci.low) < 1e-12 and abs(float(m + h) - ci.high) < 1e-12
print(f"share {bad} of {all_} = {bad / all_:.4f} [{ci.low:.4f}, {ci.high:.4f}] (Wilson, SciPy and mpmath agree)")
