# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 66e4cbcbb12ffbf30ba95f95cf38310bbe19cc64aba108061963b933f470d82e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Calls the test added to bench/tests/test_closing_an_entry_touches_all_three_surfaces_2026-11-02.py
directly (no pytest), and with it every other test function of that file, on the close tool as
it stands or on the file given as argv[1] (the dispatched one is qf_close_an_entry_2026-11-02.py.orig)."""
import importlib.machinery, importlib.util, inspect, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO), str(REPO / "scripts")]
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path, loader=importlib.machinery.SourceFileLoader(name, str(path)))
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
T = load(REPO / "bench/tests/test_closing_an_entry_touches_all_three_surfaces_2026-11-02.py", "the_close_tests")
tool = load(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else T.SCRIPT, "the_close_tool")
class Patch:
    def __init__(self): self.undo = []
    def setattr(self, obj, name, value): self.undo.append((obj, name, getattr(obj, name))); setattr(obj, name, value)
    def back(self):
        for obj, name, old in reversed(self.undo): setattr(obj, name, old)
n = {"PASSED": 0, "FAILED": 0, "SKIPPED": 0}
for name, fn in [(k, v) for k, v in vars(T).items() if k.startswith("test_") and callable(v)]:
    patch = Patch()
    args = [tool if p == "mod" else pathlib.Path(tempfile.mkdtemp(prefix="qf12_")) if p == "tmp_path" else patch
            for p in inspect.signature(fn).parameters]
    try:
        fn(*args); n["PASSED"] += 1; print("PASSED", name)
    except BaseException as exc:
        kind = "SKIPPED" if type(exc).__name__ == "Skipped" else "FAILED"
        n[kind] += 1; print(kind, name, "--", type(exc).__name__, str(exc)[:170].replace("\n", " "))
    finally:
        patch.back()
print(n)
