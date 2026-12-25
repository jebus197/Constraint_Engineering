# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ba41ed996f373ecfc47c20435b538f5693003db8c86bceae5b35a840bf4485d4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`: `bench/runner_core.py:_parse_flaw_class` ends in the built-in hash() of a string, which
Python salts per process. usage: python3 -B <this file> <REPO>; prints FALSIFIED iff 2 processes disagree."""
import os, pathlib, subprocess, sys
REPO = pathlib.Path(sys.argv[1]).resolve()
CODE = ("import sys; sys.path[:0]=[%r, %r]; import runner_core as R; "
        "print([R._parse_flaw_class('FLAW_CLASS: ' + w) for w in ('a class nobody listed', 'drift of the prior', 'zzz')])"
        % (str(REPO), str(REPO / "bench")))
out = [subprocess.run([sys.executable, "-B", "-c", CODE], capture_output=True, text=True,
                      env={**os.environ, "PYTHONHASHSEED": seed}).stdout.strip().splitlines()[-1:]
       for seed in ("1", "2", "3")]
print(out)
print("FALSIFIED: the same text gets another flaw class in another process" if len({str(o) for o in out}) > 1
      else "NOT FALSIFIED: 3 processes agree")
