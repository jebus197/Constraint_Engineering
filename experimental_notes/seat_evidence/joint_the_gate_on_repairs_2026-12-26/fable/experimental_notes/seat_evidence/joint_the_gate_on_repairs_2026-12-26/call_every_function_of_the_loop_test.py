# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 081c0d7850288ea215eeacd154ff43e788b86dd8832a5b04d2f04f2287632dd4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Every test function of the repaired loop-test file, called by hand (no pytest run),
on the file as it stands in <tree>. And: which of the 6 deliberate faults on the
project's list names the function that the repair changed?

usage: python3 -B call_every_function_of_the_loop_test.py <tree>
"""
import contextlib, importlib.util, io, pathlib, re, shutil, sys, tempfile
TREE = pathlib.Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
import pytest
def load(path, name):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m
T = load(TREE / "bench/tests/test_the_unattended_loop_producer_2026-11-04.py", "_loop_test")
mod = load(TREE / "scripts/the_unattended_loop_has_never_been_reachable_2026-11-04.py", "_loop")
class Capsys:
    def readouterr(self): return ("", "")
with contextlib.redirect_stdout(io.StringIO()):
    real = mod.section_2_the_archive()
green = red = 0
for cname, cls in vars(T).items():
    if not (isinstance(cls, type) and cname.startswith("Test")):
        continue
    for name in sorted(n for n in vars(cls) if n.startswith("test_")):
        import inspect
        want = list(inspect.signature(getattr(cls, name)).parameters)[1:]
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_call_")); mp = pytest.MonkeyPatch()
        have = {"mod": mod, "tmp_path": tmp, "capsys": Capsys(), "real": real, "monkeypatch": mp}
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                getattr(cls(), name)(*[have[w] for w in want])
            green += 1; out = "green"
        except AssertionError as e:
            red += 1; out = "RED " + str(e)[:80]
        finally:
            mp.undo(); shutil.rmtree(tmp, ignore_errors=True)
        print(f"   {cname}::{name}: {out}")
print(f"green {green} | red {red}")
muts = (TREE / "scripts/the_unattended_loop_guard_mutations_2026-11-04.py").read_text()
targets = re.findall(r'"(test_[a-z_0-9]+)"\)', muts)
print("the 6 deliberate faults name these functions:", sorted(set(targets)))
print("of them, the function the repair changed (test_the_deciding_predicate_is_still_zero):",
      targets.count("test_the_deciding_predicate_is_still_zero"), "of", len(targets))
