# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 246cc924500c1cf812a0516d3ff065e71ad044289aac0a35ea853564838d0d69
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Play the chain's tests by hand (stand-ins only, in a project of their own under a temporary folder)."""
import os, sys, importlib, tempfile, traceback
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
mod = importlib.import_module("bench.tests.test_arc_containment_gates_2026-09-08")
make = getattr(mod.chain, "__wrapped__", None) or mod.chain.__pytest_wrapped__.obj
ok = bad = 0
for name in sys.argv[1:]:
    fn = getattr(mod, name)
    cases = [()]
    for mark in getattr(fn, "pytestmark", []):
        if mark.name == "parametrize":
            cases = [c if isinstance(c, tuple) else (c,) for c in mark.args[1]]
    for case in cases:
        with tempfile.TemporaryDirectory() as t:
            try:
                fn(make(Path(t)), *case); ok += 1
            except BaseException as e:
                bad += 1; print("FAILED", name, case, type(e).__name__, str(e)[:900])
print(f"passed {ok}, failed {bad}")
