# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 40bbb60560be9154b082b0a1026ae91c51eba97601fb772234dbd754fe8f7973
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER for Q3 pair 3. Imports the REAL bench/falsifier_verify._read_verdict (repaired) and builds the old reader from the
same file with the repair undone. Pure: no falsifier is executed.
1. every parametrised case of test_the_reader_keeps_every_behaviour_it_already_had, on the repaired reader;
2. the old reader on the C0017 shape: prints FALSIFIED if it calls a declared demonstration an ERROR;
3. the named break and the 3 genuine guard messages of this run's stored tests (C0026, C0029, C0050), old against new."""
import sys, types, pathlib, importlib.util
ROOT = pathlib.Path(".").resolve(); sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "bench/tests")]
import bench.falsifier_verify as fv
src = (ROOT / "bench/falsifier_verify.py").read_text()
a = src.index("        # Retained: an author who SAYS it is a guard is believed -- unless"); b = src.index('            return "ERROR"\n', a) + len('            return "ERROR"\n')
OLD = ('        # Retained: an author who SAYS it is a guard is believed.\n'
       '        if re.search(r"AssertionError[^\\n]*\\b(setup|precondition|guard)\\b",\n'
       '                     stderr, re.IGNORECASE):\n            return "ERROR"\n')
old = types.ModuleType("fv_old"); old.__file__ = fv.__file__; sys.modules["fv_old"] = old
exec(compile(src[:a] + OLD + src[b:], fv.__file__, "exec"), old.__dict__)
spec = importlib.util.spec_from_file_location("t_reader", ROOT / "bench/tests/test_verdict_reader_and_access.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
fn = T.test_the_reader_keeps_every_behaviour_it_already_had
cases = [m.args[1] for m in fn.pytestmark if m.name == "parametrize"][0]
for c in cases: fn(*c)
print(f"1. {len(cases)} of {len(cases)} pinned reader cases pass on the repaired reader")
shape = "Traceback (most recent call last):\nAssertionError: FALSIFIED: the duplicate guard accepted a repeat\n"
vo, vn = old._read_verdict("", shape, 1, "print('x')", "/tmp/s.py"), fv._read_verdict("", shape, 1, "print('x')", "/tmp/s.py")
print("2. C0017 shape: old", vo, "| repaired", vn)
if vo == "ERROR": print("FALSIFIED: the old reader calls a declared demonstration an ERROR because of the word guard")
for msg in ["FALSIFIED setup failed", "setup failed: could not reach detected drift",
            "precondition failed: drift not latched before save", "precondition: live drift state exists",
            "NOT FALSIFIED: guard held"]:
    e = f"AssertionError: {msg}\n"
    print(f"3. {msg!r}: old {old._read_verdict('', e, 1, 'print(1)', '/tmp/s.py')} | repaired {fv._read_verdict('', e, 1, 'print(1)', '/tmp/s.py')}")
