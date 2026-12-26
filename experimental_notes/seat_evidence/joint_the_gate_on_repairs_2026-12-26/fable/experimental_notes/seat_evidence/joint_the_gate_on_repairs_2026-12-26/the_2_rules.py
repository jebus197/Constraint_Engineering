# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f22050cad5f3515772cd466337ed948e737cedf7bdf7d4ce57b95035e704b0cb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION C: 1 rule for the 7th repair and 1 for the 8th, each as a function, run over
the archive's 1,138 tests and over the run's 45 decisions.

Both of the note's scripts are IMPORTED: the form of a test that can only say yes
(`tests_that_can_only_confirm.cannot_say_no`, which already joins the reading of the
paths by `cc2` with the 2nd shape found by `fable`), and the gate's model
(`gate_on_repairs.risk_after`, `.threshold`, `.decisions`, `.effect`).

usage: python3 -B the_2_rules.py <tree>
"""
import collections, contextlib, importlib.util, io, pathlib, sys, warnings
warnings.simplefilter("ignore")
TREE = pathlib.Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
D = TREE / "experimental_notes/evidence/the_orchestrator_run_2026-12-26"

def load(name):
    spec = importlib.util.spec_from_file_location(name, D / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [str(D / f"{name}.py")]
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    sys.argv = argv
    return m

yes = load("tests_that_can_only_confirm")
gate = load("gate_on_repairs")


# ------------------------------------------------------------------ THE 7TH
def rule_7(code: str, verdict: str) -> str:
    """Where: bench/falsifier_verify.py, reverify_falsifier, after _read_verdict.
    A CONFIRMED from a test that has no path that says no is sent back as ERROR,
    like a broken test. Every other verdict is left as it is."""
    if verdict == "CONFIRMED" and yes.cannot_say_no(code):
        return "ERROR"
    return verdict

moved, same = collections.Counter(), 0
flagged = 0
for code, desc in yes.seen:
    pass
by_verdict = collections.Counter()
entries_seen = set()
total = 0
for rep in sorted((TREE / "bench/logs").glob("*/*_report.json")):
    if "harvest" in str(rep):
        continue
    import json
    try:
        d = json.loads(rep.read_text(errors="replace"))
    except ValueError:
        continue
    reg = ((d.get("registry") or {}).get("entries") if isinstance(d, dict) else None) or {}
    for i, x in (reg.items() if isinstance(reg, dict) else []):
        if not isinstance(x, dict) or not (x.get("falsifier_code") or "").strip():
            continue
        key = (x["falsifier_code"], x.get("description"))
        if key in entries_seen:
            continue
        entries_seen.add(key); total += 1
        before = str(x.get("falsifier_verdict"))
        after = rule_7(x["falsifier_code"], before)
        flagged += bool(yes.cannot_say_no(x["falsifier_code"]))
        if after != before:
            moved[(before, after)] += 1
        else:
            same += 1
print("THE 7TH, over the archive's tests (the same finding with the same test once):", total)
print("   of the form:", flagged, "| verdict moved:", dict(moved), "| verdict as it was:", same)
run_entries = gate.entries
mine = sorted(i for i, x in run_entries.items() if rule_7(x.get("falsifier_code") or "", str(x.get("falsifier_verdict"))) != str(x.get("falsifier_verdict")))
print("   in the orchestrator run:", mine)


# ------------------------------------------------------------------ THE 8TH
def rule_8(e1, passes_by_score: bool) -> str:
    """Where: the run's call site of the gate (not inside compute_sk, whose other
    callers pass no trial and must stay as they are).
    e1 = what the repair's own trial said: 1.0 it silenced its test, 0.0 it did not,
    None it was not tried when judged.
    Only a cure may lower the risk: a cure is judged by score and threshold as today;
    an untried repair is held and the risk stays; one known not to cure is refused."""
    if e1 is None:
        return "held, risk unmoved"
    if float(e1) < 1.0:
        return "refused, risk unmoved"
    return "passes, risk lowered" if passes_by_score else "refused by its score"

out = collections.Counter()
risk = collections.defaultdict(lambda: 0.5)
risk_as_run = {}
for _, c, x in gate.judged:
    k = run_entries[c]["flaw_class"]
    e1 = gate.effect(x)
    # under the rule the risk of the class differs from the run's, so the score is held against the rule's own threshold
    passes = gate.risk_after(risk[k], x["sk"]) <= risk[k]
    verdict = rule_8(e1, passes)
    out[verdict] += 1
    if verdict == "passes, risk lowered":
        risk[k] = gate.risk_after(risk[k], x["sk"])
    risk_as_run[k] = gate.risk_after(x["gate_inputs"]["R_old"], x["sk"]) if x["passes_threshold"] else x["gate_inputs"]["R_old"]
print("\nTHE 8TH, over the run's", len(gate.judged), "decisions:", dict(out))
print("   as the run decided:", dict(collections.Counter("passes" if x["passes_threshold"] else "refused" for _, _, x in gate.judged)))
print("   remaining risk per class of fault at the end, as run -> under the rule:",
      {k: (round(risk_as_run[k], 3), round(risk[k], 3)) for k in sorted(risk_as_run)})

# the case that decides between "hold only" (fable, last round) and "refuse what is known not to cure" (cc2)
r, n = 0.5, 0
while gate.risk_after(r, 0.6) <= r and n < 1000:
    r = gate.risk_after(r, 0.6); n += 1
print("\nTHE CASE THAT DECIDES IT: repairs known not to cure (score 0.6), one after another in 1 class, judged by score alone")
print(f"   passed in a row before the first refusal: {n if n < 1000 else 'all 1000 that were tried'} | the risk went from 0.5 to {r:.4f}")
import sympy as sp
rr, s = sp.symbols("r s", positive=True)
q, nb, nf = sp.Rational(1, 2), sp.Rational(1, 20), sp.Rational(1, 5)
found = rr * (1 - q) / (1 - q * rr)
after = (s * found + (1 - s) * rr) * (1 - nb) * (1 - (1 - s) * nf) + 1 - (1 - nb) * (1 - (1 - s) * nf)
fix06 = [v for v in sp.solve(sp.Eq(after.subs(s, sp.Rational(3, 5)), rr), rr) if 0 < v < 1]
fix1 = sp.solve(sp.Eq(after.subs(s, 1), rr), rr)
print("   SymPy: the risk at which a score of 0.6 changes nothing:", [sp.nsimplify(v) for v in fix06], "=", [float(v) for v in fix06],
      "| at full marks:", fix1)
print("   so 0.6 is refused only where the risk is already below", round(float(fix06[0]), 4),
      "- that is, only after a repair with a higher score in the same class")
place, r = 1, 0.5
while gate.threshold(r) <= 0.99:
    r = gate.risk_after(r, 1.0); place += 1
print(f"   after full marks only, a score of 0.99 is refused from place {place} of a class on (threshold {gate.threshold(r):.5f})")
