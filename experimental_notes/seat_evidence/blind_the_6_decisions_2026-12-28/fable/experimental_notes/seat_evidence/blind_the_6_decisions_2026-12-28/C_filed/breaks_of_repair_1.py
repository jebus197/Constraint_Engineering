# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: be7486eefddca70faf88749e4532de8b02b54de329ca5dc6ce1e0a9399bb352e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`, question G for repair (1). Breaks the repair as a later change would, IN MEMORY or
on a scratch copy, and calls the 2 covering tests of bench/tests/test_round_context.py directly.
No file at a real path is changed. No pytest, nothing started.

    python3 experimental_notes/seat_evidence/blind_the_6_decisions_2026-12-28/C_filed/breaks_of_repair_1.py
"""
from __future__ import annotations

import importlib
import importlib.util
import os
import shutil
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_C_shadow_"))
sys.path.insert(0, str(ROOT))
TEST = ROOT / "bench" / "tests" / "test_round_context.py"
real = importlib.import_module("bench.dm._round_context")
SRC = Path(real.__file__).read_text(encoding="utf-8")
from bench.cdsfl_registry import composer                  # noqa: E402

REAL_DIRECTIVES = composer.DIRECTIVES_DIR
FORMAL = (REAL_DIRECTIVES / "universal" / "cdsfl_core_formal.md").read_text(encoding="utf-8")
_n = [0]


def run(case: str) -> str:
    """Import the test file afresh and call 1 test of TestConsolidationPreamble."""
    _n[0] += 1
    spec = importlib.util.spec_from_file_location(f"_fable_trc_{_n[0]}", TEST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    try:
        getattr(mod.TestConsolidationPreamble(), case)()
        return "PASSES"
    except AssertionError as exc:
        return "FAILS (caught): " + " ".join(str(exc).split())[:110]


def clear_caches() -> None:
    for v in vars(composer).values():
        if callable(getattr(v, "cache_clear", None)):
            v.cache_clear()


def preamble_break(label: str, old: str, new: str) -> None:
    assert old in SRC, f"the text to break is not in the file: {old[:50]}"
    broken = types.ModuleType("bench.dm._round_context")
    broken.__file__ = real.__file__
    broken.__package__ = "bench.dm"
    sys.modules["bench.dm._round_context"] = broken
    try:
        exec(compile(SRC.replace(old, new), real.__file__, "exec"), broken.__dict__)
        print(f"  {label}: test_the_last_rounds_ask_for_every_new_fault_first "
              + run("test_the_last_rounds_ask_for_every_new_fault_first"))
    finally:
        sys.modules["bench.dm._round_context"] = real


def prompt_break(label: str, old: str, new: str) -> None:
    assert old in FORMAL, f"the text to break is not in the file: {old[:50]}"
    tmp = Path(tempfile.mkdtemp(prefix="fable_C_directives_")) / "directives"
    shutil.copytree(REAL_DIRECTIVES, tmp)
    (tmp / "universal" / "cdsfl_core_formal.md").write_text(FORMAL.replace(old, new), encoding="utf-8")
    composer.DIRECTIVES_DIR = tmp
    clear_caches()
    try:
        print(f"  {label}: test_no_system_prompt_tells_a_reviewer_to_hold_a_fault_back "
              + run("test_no_system_prompt_tells_a_reviewer_to_hold_a_fault_back"))
    finally:
        composer.DIRECTIVES_DIR = REAL_DIRECTIVES
        clear_caches()
        shutil.rmtree(tmp.parent, ignore_errors=True)


print("UNBROKEN:")
print("  test_the_last_rounds_ask_for_every_new_fault_first " + run("test_the_last_rounds_ask_for_every_new_fault_first"))
print("  test_no_system_prompt_tells_a_reviewer_to_hold_a_fault_back "
      + run("test_no_system_prompt_tells_a_reviewer_to_hold_a_fault_back"))

print("THE LAST 3 ROUNDS (bench/dm/_round_context.py), broken in memory:")
NEW = ('f"This is one of the final rounds of the experiment. Search exactly as in "\n'
       '        f"the rounds before, and file EVERY new fault you find, small ones too, "\n'
       '        f"each with its severity and evidence. IN ADDITION, answer what is open:\\n"')
preamble_break("P1 the old order comes back", NEW,
               'f"This is one of the final rounds of the experiment. Shift "\n'
               '        f"emphasis from surfacing new findings to CLOSING OPEN CHALLENGES. "\n'
               '        f"Priority order:\\n"')
preamble_break("P2 the new sentence stays, a 4th item holds small faults back in NEW words",
               'f"  3. Name genuine duplicates with MERGE verdicts.\\n"',
               'f"  3. Name genuine duplicates with MERGE verdicts.\\n"\n'
               '        f"  4. New findings below HIGH are left for a later run.\\n"')
preamble_break("P3 the filing sentence is moved behind the list of verdicts",
               'each with its severity and evidence. IN ADDITION, answer what is open:\\n"',
               'each with its severity and evidence. FIRST issue CONFIRM/CHALLENGE verdicts; then file. '
               'IN ADDITION, answer what is open:\\n"'.replace("Search exactly", "Search exactly"))
preamble_break("P4 'small ones too' is dropped",
               "file EVERY new fault you find, small ones too, ", "file EVERY new fault you find, ")

print("THE SYSTEM PROMPT (cdsfl_core_formal.md), broken on a scratch copy of bench/directives:")
prompt_break("S1 'report only *material* defects' comes back",
             "artefact correctly performs its specified function. **Every defect you\n"
             "have seen is filed, each as a finding of its own with its severity, small\n"
             "ones included.**",
             "artefact correctly performs its specified function and report only\n*material* defects.")
prompt_break("S2 the sentence on remarks is dropped",
             " A defect never goes there: one that is only mentioned in a\nremark is counted nowhere.", "")
prompt_break("S3 the old behavioural bullet comes back",
             "- Do NOT go on searching for immaterial defects once §6 criteria",
             "- Do NOT continue to enumerate immaterial findings once §6 criteria")
prompt_break("S4 guard 1 loses 'nor whether it is filed'",
             "   critical, nor whether it is filed.**", "   critical.**")
prompt_break("S5 'What you have already seen is still filed.' is dropped",
             " What you have already\n  seen is still filed.", "")
prompt_break("S6 a NEW sentence holds small faults back in other words",
             "ones included.**", "ones included.** Leave LOW-severity defects for the closing remark.")
