# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6b06853cde1cac7539d66c65033b7436e1dcd2f522bc05ba9c46476e9887b028
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER for Q4. Imports the REAL scorer, and the test module that covers it, without pytest.
1. every parametrised case of TestTheEndOfARunIsReadFromItsReport, against the repaired scorer;
2. the 25 December text of score_o2 (rebuilt by undoing the repair in memory) on the stalled report: prints FALSIFIED if it says HOLDS;
3. the archive: which verdicts the repair moves (expected: exactly exp35_pe_20260406T152126Z, HOLDS -> FALSIFIED)."""
import importlib.util, json, pathlib, tempfile, types, sys
ROOT = pathlib.Path(".").resolve(); SC = ROOT / "scripts/score_the_orchestrator_arm_2026-11-03.py"
def load(path, name, text=None):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); sys.modules[name] = m
    if text is None: spec.loader.exec_module(m)
    else: exec(compile(text, str(path), "exec"), m.__dict__)
    return m
new = load(SC, "sc_new")
src = SC.read_text()
REPAIR = src[src.index("    # A STALLED EXTENSION IS NOT CONVERGENCE"):src.index('    out["verdict"] = ("HOLDS" if converged')]
old_src = src.replace(REPAIR, "").replace('("HOLDS" if converged\n', '("HOLDS" if out["converged_at"] is not None\n')
old = load(SC, "sc_old", old_src)
T = load(ROOT / "bench/tests/test_the_orchestrator_scorer_rule_2026-11-03.py", "t_scorer")
cls = T.TestTheEndOfARunIsReadFromItsReport; fn = cls.test_converged_held_or_out_of_rounds
cases = [m.args[1] for m in fn.pytestmark if m.name == "parametrize"][0]
for report, verdict in cases:
    with tempfile.TemporaryDirectory() as d:
        fn(cls(), new, pathlib.Path(d), report, verdict)
print(f"1. {len(cases)} of {len(cases)} parametrised cases pass on the repaired scorer")
stalled = {"converged_at": 22, "convergence_reason": "EXTENSION_STALLED", "total_rounds": 23, "max_rounds": 21}
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / "runner_state.json").write_text(json.dumps({"gamma_history": [0.1], "gate_history": [False]}))
    (d / "x_report.json").write_text(json.dumps(stalled)); vo, vn = old.score_o2(d)["verdict"], new.score_o2(d)["verdict"]
print("2. stalled extension: 25 December text says", vo, "| repaired says", vn)
if vo == "HOLDS": print("FALSIFIED: the 25 December lines score a stalled extension as convergence")
moved = []
for st in sorted((ROOT / "bench/logs").glob("*/runner_state.json")):
    a, b = old.score_o2(st.parent)["verdict"], new.score_o2(st.parent)["verdict"]
    if a != b: moved.append((st.parent.name, a, b))
print("3. archived verdicts the repair moves:", moved)
assert vn == "FALSIFIED" and moved == [("exp35_pe_20260406T152126Z", "HOLDS", "FALSIFIED")]
