# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9b1f4d79607b328ca1eea52e0cc8af87f779d012cfa2e2d869a84a4e44d64764
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Call the guard of the integrity section by hand (no pytest run)."""
import os, sys, importlib, inspect
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_scratch_shadow")
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
mod = importlib.import_module("bench.tests.test_sim_naming_and_integrity_directive")
for name, cls in inspect.getmembers(mod, inspect.isclass):
    fn = getattr(cls, "test_integrity_directive_section_is_present", None)
    if fn:
        try:
            fn(cls()); print("passed", name, "test_integrity_directive_section_is_present")
        except AssertionError as e:
            print("FAILED", name, str(e)[:260])
