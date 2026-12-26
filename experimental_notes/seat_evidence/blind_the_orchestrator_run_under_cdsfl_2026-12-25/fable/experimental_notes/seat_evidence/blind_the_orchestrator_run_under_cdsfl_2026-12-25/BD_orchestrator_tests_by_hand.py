# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cec0e437b15c61c65cdd7efed321933f1f61fdaa191721fd06642491f459784c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Calls the 2 tests added to class TestATurnOfTheOrchestrator by hand, without pytest, against
the repository's orchestrator_sim.py or the one named.   python3 BD_orchestrator_tests_by_hand.py [path]"""
import importlib.util, pathlib, sys, tempfile, traceback, types

# A copy kept as `.py.txt` beside these scripts has no loader of its own: give it the one of a source file.
import importlib.machinery as _machinery
_spec_of = importlib.util.spec_from_file_location
importlib.util.spec_from_file_location = lambda name, path, **kw: _spec_of(
    name, path, **{"loader": _machinery.SourceFileLoader(name, str(path)), **kw})
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m)
    return m
T = load("_guard", REPO / "bench/tests/test_the_actuator_holds_its_contract_2026-11-03.py")
SIM = load("_orchestrator_guard", sys.argv[1] if len(sys.argv) > 1 else REPO / "bench/tools/orchestrator_sim.py")
SIM.ROOT = REPO
class Patch:
    def __init__(self): self.undo = []
    def setattr(self, obj, name, value):
        self.undo.append((obj, name, getattr(obj, name))); setattr(obj, name, value)
    def back(self):
        for obj, name, old in reversed(self.undo): setattr(obj, name, old)
failed = 0
for name in ("test_the_copy_under_review_is_closed_to_it_as_well",
             "test_it_is_not_told_what_the_experiment_hopes_to_see"):
    run = pathlib.Path(tempfile.mkdtemp(prefix="orch_by_hand_")) / "run"; run.mkdir()
    patch = Patch()
    try:
        getattr(T.TestATurnOfTheOrchestrator(), name)(SIM, types.SimpleNamespace(run=run), patch)
        print("passed   ", name)
    except Exception:
        failed += 1
        print("FAILED   ", name, "\n   ", traceback.format_exc().strip().splitlines()[-1][:300])
    finally:
        patch.back()
print(f"{2 - failed} passed, {failed} failed")
sys.exit(1 if failed else 0)
