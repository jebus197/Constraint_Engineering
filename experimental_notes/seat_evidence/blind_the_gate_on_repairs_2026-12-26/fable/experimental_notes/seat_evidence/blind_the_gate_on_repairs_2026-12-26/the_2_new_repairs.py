# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 276724914edb18bf08c7dff534c0fde5c21409b301e312155cf35e6531c4d966
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 8th repair (an untried repair has full marks), tried on the run's own 45 decisions with the harness's own functions.
usage: the_2_new_repairs.py COPY      COPY = a copy of the project outside the repository tree; nothing is written.
1. The replay is first checked against the run: it must give back the recorded risk before each of the 45 decisions.
2. Then 4 rules: as run | HOLD (an untried repair gets no score, the risk stays) | TRY FIRST (every repair is tried before it is
   judged, score 0.6 when it does not cure, as C0051 was scored) | TRY FIRST after the 6th repair (whole repairs, see whole_repairs.txt).
3. The fixed point of the risk: how far a class can go before even a full score is refused."""
import collections, json, os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
NAME = "orchestrator_sim_20261225T234012Z"
ROOT = next(p for p in HERE.parents if (p / "bench/logs" / NAME).is_dir())
COPY = pathlib.Path(sys.argv[1]).resolve()
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", str(COPY / "scratch"))
sys.path[:0] = [str(COPY / "bench"), str(COPY)]; sys.dont_write_bytecode = True
import reference_runner_v3 as rr  # noqa: E402
Q, NB, NF = 0.5, 0.05, 0.2
report = json.loads((ROOT / "bench/logs" / NAME / "b20_memory_report.json").read_text())
E = report["registry"]["entries"]
run = []
for i, r in enumerate(report["rounds"]):
    for c, x in ((r.get("sk_pipeline") or {}).get("results") or {}).items():
        run.append((i, c, x))
judged = [(i, c, x) for i, c, x in run if "passes_threshold" in x]
assert len(run) == 47 and len(judged) == 45
CURES, NOT, BROKEN = "FIX_CURES_ITS_OWN_FALSIFIER", "FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER", "INDETERMINATE_PROBE_BROKEN_AFTER_BASELINE"
WHOLE = {"C0029": CURES, "C0051": CURES, "C0008": NOT}     # whole_repairs.txt: C0029 and C0051 go quiet; C0008's test can only say yes


def replay(rule):
    risk = collections.defaultdict(lambda: 0.5); out = []
    for i, c, x in judged:
        k = E[c]["flaw_class"]; r = risk[k]
        tried_then = ((x.get("gate_details") or {}).get("e1_efficacy") or {}).get("score") is not None
        later = (E[c].get("fix_efficacy") or {}).get("outcome")
        if rule == "as run":
            sk = x["sk"]
        elif rule == "HOLD":
            sk = x["sk"] if tried_then else None
        else:
            o = WHOLE.get(c, later) if rule.startswith("TRY FIRST, whole") else later
            o = {1.0: CURES, 0.0: NOT}.get(((x.get("gate_details") or {}).get("e1_efficacy") or {}).get("score"), o) if c not in WHOLE or rule == "TRY FIRST" else o
            sk = 1.0 if o == CURES else 0.6 if o == NOT else "escalate" if o == BROKEN else None
        if sk is None:
            out.append((c, k, r, "NO SCORE", None)); continue
        if sk == "escalate":
            out.append((c, k, r, "ESCALATE", None)); continue
        ok, eff = rr.check_sk_threshold_corrected(sk, NB, NF, Q, r)
        out.append((c, k, r, "passed" if ok else "REFUSED", sk))
        if ok:
            risk[k] = rr.compute_rk(r, Q, sk, NB, NF)
    return out, dict(risk)


base, _ = replay("as run")
worst = max(abs(r - x["gate_inputs"]["R_old"]) for (_, _, r, _, _), (_, _, x) in zip(base, judged))
same = all((v == "passed") == x["passes_threshold"] for (_, _, _, v, _), (_, _, x) in zip(base, judged))
print(f"1. THE REPLAY AGAINST THE RUN: largest difference of the risk before a decision {worst:.2e}, the same 45 verdicts: {same}")
assert worst < 1e-9 and same
print("2. THE 45 DECISIONS UNDER 4 RULES")
for rule in ("as run", "HOLD", "TRY FIRST", "TRY FIRST, whole repairs (after the 6th repair)"):
    out, risk = replay(rule)
    n = collections.Counter(v for _, _, _, v, _ in out)
    print(f"   {rule:48s} {dict(n)} | refused {[c for c, _, _, v, _ in out if v == 'REFUSED']} | escalated {[c for c, _, _, v, _ in out if v == 'ESCALATE']}")
    print(f"   {'':48s} risk at the end by class {({k: round(v, 3) for k, v in sorted(risk.items())})} | the risk was moved by an untried repair:",
          sum(1 for (c, _, _, v, _), (_, _, x) in zip(out, judged) if v == "passed" and rule == "as run"
              and ((x.get("gate_details") or {}).get("e1_efficacy") or {}).get("score") is None))
    for c, k, r, v, sk in out:
        if c in ("C0008", "C0029", "C0051"):
            print(f"   {'':48s} {c}: class {k}, risk before {r:.4f}, threshold {rr.check_sk_threshold_corrected(1.0, NB, NF, Q, r)[1]:.4f}, score {sk} -> {v}")
print("3. THE FIXED POINT: repairs of 1 class, each with the full score 1.0, one after the other")
r, first = 0.5, None
for n in range(1, 201):
    ok, eff = rr.check_sk_threshold_corrected(1.0, NB, NF, Q, r)
    if n in (1, 2, 5, 10, 20, 29, 40, 50, 55, 60) or (not ok and first is None):
        print(f"   decision {n:3d}: risk before {r!r}, threshold {eff!r}, a full score {'passes' if ok else 'IS REFUSED'}; 0.99 {'passes' if rr.check_sk_threshold_corrected(0.99, NB, NF, Q, r)[0] else 'is refused'}")
    if not ok and first is None:
        first = n
    if ok:
        r = rr.compute_rk(r, Q, 1.0, NB, NF)
print(f"   the first decision of a class at which a repair with the full score is refused: {first} | the risk ends at {r!r}")
