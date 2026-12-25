# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_item12_and_item9_2026-12-13', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 40fd950b351532d05affc9240e0ce20a90d47a38357b91350d6ef37eac5a359d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- panel brief `joint_item12_and_item9_2026-12-13`,
# REQUIRED SECTION 2: "WHAT WAS DONE WITH YOUR BLIND VERDICTS, SO YOU CAN REFUTE IT".
"""FALSIFIER: does anything CALL `FindingRegistry.released_on_rk_proof`?

The brief states part P3 of entry B143 as applied: the reader "names, per round,
the entries released by this door". A reader names nothing in a round unless the
round loop calls it. This walks the REAL module's syntax tree, counts the call
sites of `released_on_rk_proof` that lie OUTSIDE the method's own body, and
separately counts the files under `bench/tests` that name it.

Prints FALSIFIED if and only if the reader has 0 callers in the runner or 0
committed tests -- that is, if the release it exists to report is still silent.
Exits cleanly otherwise. `--runner PATH` reads another copy of the runner, which
is how the state as dispatched is reproduced after the wiring has landed.
"""
from __future__ import annotations

import argparse
import ast
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[2]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runner", default=str(REPO / "bench" / "reference_runner_v3.py"))
    ap.add_argument("--tests", default=str(REPO / "bench" / "tests"))
    a = ap.parse_args()
    src = pathlib.Path(a.runner).read_text(encoding="utf-8")
    tree = ast.parse(src)
    own = next(n for n in ast.walk(tree)
               if isinstance(n, ast.FunctionDef) and n.name == "released_on_rk_proof")
    calls = [n.lineno for n in ast.walk(tree)
             if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr == "released_on_rk_proof"
             and not (own.lineno <= n.lineno <= own.end_lineno)]
    tests = sorted(p.name for p in pathlib.Path(a.tests).glob("test_*.py")
                   if "released_on_rk_proof" in p.read_text(encoding="utf-8", errors="replace"))
    print(f"runner read                         : {a.runner}")
    print(f"reader defined at                   : line {own.lineno}")
    print(f"call sites outside its own body     : {len(calls)} {calls}")
    print(f"files under bench/tests that name it: {len(tests)} {tests}")
    if not calls or not tests:
        print("FALSIFIED: `released_on_rk_proof` is reached by "
              f"{len(calls)} caller(s) and {len(tests)} committed test(s); the R_k-proof "
              "release is not reported in any round.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
