# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 068a81096aa3260c95528195339108362c0d4f362966f11c305b0c55c216b5ab
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`, question F(a): 1 fault of my own, put into a module IN MEMORY, and EVERY test of the named test files
called by hand (call_tests_by_hand.py). usage: f_own_fault_whole_file.py <module file> <old> <new> <test file> [...]
old and new are Python string literals; old must stand in the module exactly once. A fault that 0 calls notice is one
that these files do not cover; whether another file of the suite notices it is NOT TESTED here."""
import ast, os, pathlib, runpy, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_closing_shadow")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import f_fault_in_memory as F  # noqa: E402
rel, old, new, files = sys.argv[1], ast.literal_eval(sys.argv[2]), ast.literal_eval(sys.argv[3]), sys.argv[4:]
src = (F.REPO / rel).read_text(encoding="utf-8")
assert src.count(old) == 1, (src.count(old), old[:60])
F.with_fault(rel, old, new)
print(f"fault in {rel}: {old[:70]!r} -> {new[:70]!r}")
sys.argv = ["call_tests_by_hand.py", *files]
runpy.run_path(str(pathlib.Path(__file__).resolve().parent / "call_tests_by_hand.py"), run_name="__main__")
