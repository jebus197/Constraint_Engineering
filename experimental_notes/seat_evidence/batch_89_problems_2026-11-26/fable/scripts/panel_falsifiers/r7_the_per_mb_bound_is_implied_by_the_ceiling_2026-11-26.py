# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_89_problems_2026-11-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d7d42b0f199f7dcca430e1398566d8562eef0394baf86f2a0db1ea362ebdf254
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""FALSIFIER, panel seat 2026-11-26, repair R7.

CLAIM UNDER TEST: `SECONDS_PER_MB_BOUND` in
`bench/tests/test_a_png_named_md_is_not_his_writing_2026-11-03.py` can fire
while the 100 s ceiling passes. Prints FALSIFIED when it cannot, on the bounds
READ FROM THE REAL TEST CLASS and the corpus size the batch measured.
"""
import importlib.util, pathlib, sys
from z3 import Real, Solver, sat

REPO = pathlib.Path(__file__).resolve().parents[2]
p = REPO / "bench/tests/test_a_png_named_md_is_not_his_writing_2026-11-03.py"
spec = importlib.util.spec_from_file_location("g", p)
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
cls = next(v for v in vars(g).values()
           if isinstance(v, type) and hasattr(v, "SECONDS_PER_MB_BOUND"))
ceiling = cls.SHELL_GUARD_TIMEOUT_S * cls.READER_SHARE
rate = cls.SECONDS_PER_MB_BOUND
MEASURED_MB = 24.52          # the batch's own declared figure
el, mb = Real("el"), Real("mb")
s = Solver()
s.add(el > 0, mb >= MEASURED_MB, el < ceiling, el / mb >= rate)
verdict = s.check()
print(f"ceiling {ceiling:.1f} s, rate {rate} s/MB, crossover corpus {ceiling/rate:.2f} MB")
print(f"rate bound fires while ceiling passes, corpus >= {MEASURED_MB} MB: {verdict}")
if verdict != sat:
    print("FALSIFIED: the per-MB assertion is implied by the ceiling at this "
          "corpus and every larger one; it is unreachable")
    sys.exit(1)
