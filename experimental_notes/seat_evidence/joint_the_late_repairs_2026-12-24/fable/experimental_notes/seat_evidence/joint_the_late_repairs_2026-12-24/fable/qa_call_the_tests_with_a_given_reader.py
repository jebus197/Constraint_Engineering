# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9c95a48b3831fdf9b0aced7bce408ebfed177a01bf27303268bce46d09c05587
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Call the test functions of a test file WITHOUT pytest, against the runner_core.py named.

usage: qa_call_the_tests_with_a_given_reader.py <runner_core.py> <test file> [<name part> ...]

Loads the reader named under the module name `runner_core` BEFORE the test file imports it, then
hands over to the caller the `cc2` seat left (call_test_functions.py: parametrize expanded,
tmp_path and monkeypatch supplied, anything needing another fixture reported UNRUN). A `capsys`
of 4 lines is supplied here, since 2 tests of this subject read what the reader said on stderr.
"""
import contextlib, importlib.util, io, pathlib, runpy, sys, types
ROOT = pathlib.Path(__file__).resolve().parents[4]
reader = pathlib.Path(sys.argv[1]).resolve()
sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "bench" / "tests")]
spec = importlib.util.spec_from_file_location("runner_core", reader)
mod = importlib.util.module_from_spec(spec); sys.modules["runner_core"] = mod
spec.loader.exec_module(mod)
import bench
bench.runner_core = mod
sys.modules["bench.runner_core"] = mod
HELPER = (ROOT / "experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/cc2/"
          "experimental_notes/seat_evidence/joint_the_repairs_since_the_last_review_2026-12-24/call_test_functions.py")
src = HELPER.read_text().replace(
    '    if name == "monkeypatch":\n        return mp\n',
    '    if name == "monkeypatch":\n        return mp\n    if name == "capsys":\n        return _CAPSYS\n')
assert "_CAPSYS" in src
class _Capsys:
    def __init__(self):
        self.err = io.StringIO(); self._real = sys.stderr; sys.stderr = self.err
    def readouterr(self):
        got = self.err.getvalue(); self.err.seek(0); self.err.truncate()
        return types.SimpleNamespace(out="", err=got)
glob = {"__name__": "__main__", "__file__": str(HELPER), "_CAPSYS": _Capsys()}
sys.argv = [str(HELPER)] + sys.argv[2:]
import os; os.chdir(ROOT)
try:
    exec(compile(src, str(HELPER), "exec"), glob)
finally:
    sys.stderr = glob["_CAPSYS"]._real
    print(f"(reader: {mod.__file__})")
