# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3be92430982f34c25c9dc13979c229c2ea8538905d0d7d4f41233c478576338b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`, question C. What a reviewer is told in the state that lands now, WITHOUT the runner's
half: the runner of that state (argv 1, a private copy with runner_waiting_new.patch taken back)
against the system prompt that lands now. Reads 2 texts, imports nothing, starts nothing.
Prints FALSIFIED when 1 dispatch carries both orders."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
runner = Path(sys.argv[1]).read_text(encoding="utf-8")
system = " ".join((ROOT / "bench/directives/universal/cdsfl_core_formal.md").read_text(encoding="utf-8").split())
poc = re.search(r"_POC_CONTEXT_INSTRUCTION = \((.*?)\n\)", runner, re.S).group(1)
poc = " ".join("".join(re.findall(r'"((?:[^"\\]|\\.)*)"', poc)).replace("\\n", " ").split())
focus = runner[runner.index("def _build_change_focus_instruction"):runner.index("def _itc_build_recovery_prompt")]
print("the question, until the patch is in:", poc)
print("the focus redirect, until the patch is in:", re.findall(r'"(\d\. [^"]*)', focus))
print("the system prompt, from today:", re.search(r"\*\*Every defect you have seen.*?included\.\*\*", system).group(0))
both = "Ignore LOW entirely" in poc and "small ones included" in system
print("FALSIFIED: 1 dispatch says 'small ones included' and 'Ignore LOW entirely'" if both else
      "the 2 texts agree")
