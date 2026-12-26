# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f41b189ee360fc4b5b3a2ae33ca6d5153aea44674f8ffea7eae13ab06f87c983
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION A (a) and (b): the repaired test of the unattended loop, called by hand.

The REAL test module and the REAL producer are imported. Nothing of either is
retyped. Made-up runs are planted in a temporary directory OUTSIDE the tree and
shown to the test through the same 2 methods the test itself uses on `mod.LOGS`
(`is_dir`, `iterdir`). No pytest run is started: the test function is called.

usage: python3 -B put_the_fault_back_loop_test.py <tree>
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import pathlib
import shutil
import sys
import tempfile
import time
import types

TREE = pathlib.Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
import pytest  # noqa: E402  (for MonkeyPatch only; no test session is started)

T = TREE / "bench/tests/test_the_unattended_loop_producer_2026-11-04.py"
P = TREE / "scripts/the_unattended_loop_has_never_been_reachable_2026-11-04.py"


def load(path, name):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


test_mod = load(T, "_loop_test")
mod = load(P, "_loop")
REAL_LOGS = mod.LOGS
real_entries = list(REAL_LOGS.iterdir())


class Capsys:
    def readouterr(self):
        return ("", "")


def view(extra):
    """The archive as the test sees it: every real entry plus the planted ones."""
    entries = real_entries + list(extra)
    return types.SimpleNamespace(is_dir=lambda: True, iterdir=lambda: iter(entries))


def new_form(extra):
    """Call the repaired test function itself. True = green, str = its red message."""
    mod.LOGS = view(extra)
    mp = pytest.MonkeyPatch()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            test_mod.TestTheRealArchive().test_the_deciding_predicate_is_still_zero(
                mod, mp, Capsys())
        return True
    except AssertionError as e:
        return "RED: " + str(e).split(".")[0][:90]
    finally:
        mp.undo()
        mod.LOGS = REAL_LOGS


def old_form(extra):
    """The form before the repair, word for word: `real["cfg_true"] == 0` over all."""
    mod.LOGS = view(extra)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            real = mod.section_2_the_archive()
        return real["cfg_true"]
    finally:
        mod.LOGS = REAL_LOGS


def plant(root, name):
    d = root / name
    d.mkdir(parents=True)
    (d / "runner_state.json").write_text(
        json.dumps({"config": {"hil_review": True}}), encoding="utf-8")
    return d


t0 = time.time()
base_old = old_form([])
print(f"real archive, old form: cfg_true = {base_old}   ({time.time() - t0:.0f} s)")
t0 = time.time()
print(f"real archive, new form: {new_form([])}   ({time.time() - t0:.0f} s)")

CASES = [
    # name, what it is, what the new form OUGHT to say
    ("made_up_20261224T235959Z", "a run of 24 December 2026", "RED"),
    ("made_up_2026-11-04", "a run of 4 November 2026, day written with hyphens", "RED"),
    ("made_up_without_a_day", "a folder whose name tells no day", "RED"),
    ("made_up_24-12-2026", "a run of 24 December, day written day first", "RED"),
    ("made_up_20261225T000000Z", "a run of 25 December 2026 (allowed by design)", "GREEN"),
    ("made_up_seed20301939_20260901T101010Z",
     "a run of 1 September 2026 whose label holds the number 20301939", "RED"),
    ("copy_2026-12-27_of_exp35_pe_20260406T152126Z",
     "an April run in a folder whose name begins with the day it was copied", "RED"),
    ("made_up_20261301T000000Z", "a name whose first 8 digits are no calendar day", "RED"),
]
tmp = pathlib.Path(tempfile.mkdtemp(prefix="fable_joint_loop_"))
let_through = []
try:
    print(f"\n{'planted folder':48} | old form | new form")
    for name, what, ought in CASES:
        d = plant(tmp, name)
        o = old_form([d]) - base_old
        n = new_form([d])
        got = "GREEN" if n is True else "RED"
        caught_old = "RED" if o >= 1 else "GREEN"
        mark = ""
        if caught_old == "RED" and got == "GREEN" and ought == "RED":
            let_through.append((name, what))
            mark = "   <-- LET THROUGH"
        print(f"{name:48} | {caught_old:8} | {got}{mark}\n    ({what})")
        shutil.rmtree(d)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"\ninputs the old form caught and the new one lets through, "
      f"other than a run of 25 December or later: {len(let_through)}")
for name, what in let_through:
    print(f"   {name}: {what}")
if let_through:
    print("FALSIFIED: the day is read from the first 8 digits beginning 20 in the name, "
          "whatever they are")
