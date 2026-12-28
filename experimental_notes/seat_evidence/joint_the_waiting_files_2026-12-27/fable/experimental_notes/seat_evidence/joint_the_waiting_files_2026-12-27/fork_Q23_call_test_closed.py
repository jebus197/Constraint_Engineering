# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 89b4bb2e2301ec2d0006fc3804c77061c9a8b4cf812591149e19cb10278647bc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, fork Q23. Calls `test_what_a_paid_run_closes_is_refused_here_too` by hand (no pytest run),
as delivered and under 3 deliberate breaks of `_reads_closed_history` made IN MEMORY (no file is edited):
  never  : the check never refuses            (the test must turn red)
  always : it refuses EVERY child in a paid run (does the test hold "a harmless child program still runs"?)
  nolist : it refuses git also outside a paid run (the test must turn red)"""
import importlib.util, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
from _pytest.monkeypatch import MonkeyPatch
spec = importlib.util.spec_from_file_location("t", REPO / "bench/tests/test_a_falsifier_cannot_read_the_evidence_2026-10-12.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
fv = t.fv
fv._announce_rejection = lambda *a, **k: None
GOOD = fv._OBSERVER_SOURCE
HEAD = 'def _reads_closed_history(text):\n'
assert GOOD.count(HEAD) == 1
names = [n for n in dir(t) if n.startswith("test_what_a_paid_run_closes") or n.startswith("test_a_folder_ABOVE")]
def call():
    out = {}
    for name in names:
        mp = MonkeyPatch()
        try:
            if "ABOVE" in name:
                import tempfile
                getattr(t, name)(mp, pathlib.Path(tempfile.mkdtemp(prefix="fork_Q23_t_")))
            else:
                getattr(t, name)(mp)
            out[name] = "passed"
        except AssertionError as e:
            out[name] = "FAILED"
        finally:
            mp.undo()
    return out
print("as delivered:", call())
for label, body in (("never", "    return False\n"), ("always", "    return any(u.endswith('/.git') for u in _CFG.get('unseen', ()))\n"),
                    ("nolist", "    return bool(re.search(r'(?:^|[\\s;|&(/])git(?:\\s|$)', text))\n")):
    fv._OBSERVER_SOURCE = GOOD.replace(HEAD, HEAD + body)
    print(f"broken ({label}):", call())
HEAD2 = 'def _reaches_closed_from_above(text, kid_cwd):\n'
if GOOD.count(HEAD2) == 1:
    for label, body in (("above: never", "    return False\n"), ("above: every child", "    return True\n")):
        fv._OBSERVER_SOURCE = GOOD.replace(HEAD2, HEAD2 + body)
        print(f"broken ({label}):", call())
    fv._OBSERVER_SOURCE = GOOD.replace('    if event == "os.system" or not re.fullmatch', '    return True\n    if event == "os.system" or not re.fullmatch')
    print("broken (a Python child counts as unobserved):", call())
fv._OBSERVER_SOURCE = GOOD
