"""5 ways to keep a reviewer's declaration that it has finished from being filed as a finding, on 1 common set of cases.

Every reply goes through the real parser (parse_findings of bench/runner_core.py); only the rule itself is exchanged in the text that is loaded,
nothing is written. The rules: the live one of 24 December 2026; the orchestrator's pattern (turn 6); the branch of seat `cc2` and that of seat
`fable` (free panel, 26 December 2026, blind to each other); and the last 1 in place of the live rule instead of beside it. Run from the project."""
import contextlib, io, json, pathlib, re, sys, types
ROOT = pathlib.Path(__file__).resolve().parents[3]; RUN = ROOT / "bench/logs/orchestrator_sim_20261225T234012Z"
sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
TEXT = (ROOT / "bench/runner_core.py").read_text()
LIVE = '        if re.match(r"\\W{0,4}CONVERGED\\b", changes["description"]):\n'
PATTERN = LIVE.replace(r"CONVERGED\b", r"CONVERG(?:ED\b|ENCE\s+DECLAR)")
DOWN = "            declared += 1\n            continue\n"
CC2 = '''        if (re.match(r"\\W{0,4}CONVERGENCE\\b", changes["description"], re.I) and not has_falsif
                and not any((fields.get(k) or "").strip() for k in ("SEVERITY", "PROPOSED_FIX"))):
''' + DOWN
FABLE = '''        if (re.search(r"\\bCONVERG", " ".join(changes["description"].split()[:3]), re.I)
                and "SEVERITY" not in fields and not has_falsif
                and not (fields.get("PROPOSED_FIX") or "").strip()):
''' + DOWN
assert TEXT.count(LIVE) == 1, "the live rule has changed: this trial is about its text of 24 December 2026"
at = TEXT.index(DOWN, TEXT.index(LIVE)) + len(DOWN)
def load(name, text):
    m = types.ModuleType("rules_" + name); m.__file__ = str(ROOT / "bench/runner_core.py"); sys.modules["rules_" + name] = m; exec(compile(text, m.__file__, "exec"), m.__dict__); return m
RULES = {"live": load("live", TEXT), "orchestrator": load("orchestrator", TEXT.replace(LIVE, PATTERN)), "cc2": load("cc2", TEXT[:at] + CC2 + TEXT[at:]), "fable": load("fable", TEXT[:at] + FABLE + TEXT[at:]),
         "fable alone": load("alone", TEXT.replace(LIVE, FABLE.replace(DOWN, "")))}
def made(m, seat, rnd, reply):
    with contextlib.redirect_stderr(io.StringIO()): return m.parse_findings(seat, rnd, reply)
def reply(fields): return "\n".join(f"<<<CDSFL_FIELD field={k} id=F001>>>{v}<<<CDSFL_FIELD_END>>>" for k, v in fields.items())
CASES = [("CONVERGENCE DECLARATION: nothing material remains", {}, 0), ("CONVERGENCE DECLARED for this reviewer", {}, 0), ("CONVERGED: no new defect", {}, 0), ("Convergence: I have nothing further", {}, 0),
         ("CONVERGENCE REACHED for this reviewer; nothing new", {}, 0), ("DECLARE CONVERGED. Nothing new was found in this round", {}, 0), ("I declare convergence: no new defect", {}, 0), ("** CONVERGENCE ** nothing further", {}, 0),
         ("CONVERGENCE DECLARATION is accepted by the parser even when a test fails", {"SEVERITY": "0.6", "PROPOSED_FIX": "x"}, 1), ("CONVERGENCE of the CUSUM never resets after load", {"SEVERITY": "0.5"}, 1),
         ("CONVERGED flag is set although the gate failed", {"SEVERITY": "0.7"}, 1), ("The convergence gate accepts an empty list", {"SEVERITY": "0.7"}, 1), ("CONVERGENCE of the drift detector is never tested", {"FALSIFICATION": "assert False"}, 1),
         ("CONVERGENCE of the drift detector is never tested", {"PROPOSED_FIX": "add the test"}, 1), ("The update rule converges to the wrong mean", {}, 1), ("CONVERGENCE of the update rule is to the wrong mean", {}, 1)]
right = dict.fromkeys(RULES, 0); print(f"{'case':70s} finding?", " ".join(f"{k:>12s}" for k in RULES))
for text, more, want in CASES:
    row = []
    for k, m in RULES.items():
        ok = bool(made(m, "CC2-SIM", 5, reply({"DESCRIPTION": text, **more}))) == bool(want); right[k] += ok; row.append("right" if ok else "WRONG")
    print(f"{(text[:44] + (' + ' + ', '.join(sorted(more)).lower() if more else ''))[:70]:70s} {'yes' if want else 'no':8s}", " ".join(f"{v:>12s}" for v in row))
print("right of", len(CASES), right)
base = None
for k, m in RULES.items():
    got = set()
    for p in sorted(RUN.glob("r[0-9]_*.json")):
        d = json.loads(p.read_text()); got |= {(p.name[:14], f.finding_id) for f in made(m, d["model_label"], int(p.name[1]), d["response"])}
    base = base or got; print(f"the 36 replies of the run, {k}: {len(got)} findings, no longer made: {sorted(i for _, i in base - got)}, newly made: {sorted(got - base)}")
