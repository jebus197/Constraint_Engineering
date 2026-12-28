# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 15ec85886749f0460faddec582068fc49e1ffb3f2c0df8c5666aef86ce6c0fbd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable` (fork C_E), question C. What a reviewer is sent, composed in 1 state of the tree.

    python3 -B compose_in_a_state.py <tree root>

<tree root> is either the repository as dispatched (the waiting patch ON) or a private copy with
`runner_waiting_new.patch` taken back (the state that is committed now). Imports the runner of THAT
tree and calls pure functions. Starts nothing, pays nothing. Prints, for each of the 4 carriers of
decision 1, which of the new sentences and which of the old hold-back phrases it carries.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(sys.argv[1]).resolve()
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.mkdtemp(prefix="fable_CE_shadow_")
sys.path.insert(0, str(ROOT))

import bench.reference_runner_v3 as rr                                  # noqa: E402
from bench.dm import _round_context as rc                                # noqa: E402
from bench.cdsfl_registry import composer                                # noqa: E402

for mod in (rr, rc, composer):
    assert Path(mod.__file__).resolve().is_relative_to(ROOT), (mod.__file__, ROOT)

NEW = (  # the sentences decision 1 brings
    "Every defect you have seen is filed",
    "one that is only mentioned in a remark is counted nowhere",
    "What you have already seen is still filed",
    "nor whether it is filed",
    "File EVERY fault you find, MEDIUM and LOW ones too",
    "File every new fault that is not in the registry yet, small ones too",
    "file EVERY new fault you find, small ones too",
    "COMPLETE RECORD",
)
OLD = (  # the hold-back phrases it takes away
    "Ignore LOW entirely",
    "only if quick to fix",
    "report only *material* defects",
    "MUST NOT be emitted as material findings",
    "continue to enumerate immaterial findings",
    "File genuinely new findings only if not already in the registry",
    "Only then file new DISCOVERY findings",
    "The goal this phase is CONVERGENCE, not exhaustive search",
    "Shift emphasis from surfacing new findings",
)


def flat(text: str) -> str:
    return " ".join(text.split())


uni = ROOT / "bench" / "directives" / "universal"
carriers = {
    "1 system prompt as main() builds it (cdsfl_core_formal.md + cdsfl_operational.md)":
        (uni / "cdsfl_core_formal.md").read_text(encoding="utf-8") + "\n\n"
        + (uni / "cdsfl_operational.md").read_text(encoding="utf-8"),
    "1b reduced form (composer._render_universal_minimal)": composer._render_universal_minimal(),
    "2 the question, round 1 (_POC_CONTEXT_INSTRUCTION)": rr._POC_CONTEXT_INSTRUCTION,
    "3 a middle round (_build_change_focus_instruction)": rr._build_change_focus_instruction(
        SimpleNamespace(entries={
            "C0001": {"status": "OPEN", "description": "an off-by-one in the window", "verdicts": []},
            "C0002": {"status": "CONFIRMED", "description": "a wrong default",
                      "verdicts": [{"verdict": "CONFIRM"}]}}), 5),
    "4 the last rounds (build_consolidation_preamble)": rc.build_consolidation_preamble(
        round_idx=15, max_rounds=16, consolidation_rounds=3),
}
whole = flat("\n".join(carriers.values()))
print(f"tree: {ROOT}")
print(f"runner: {Path(rr.__file__).resolve()}")
for name, text in carriers.items():
    f = flat(text)
    print(f"\n### {name}: {len(f)} chars")
    print("   new  :", [s for s in NEW if s in f] or "none")
    print("   old  :", [s for s in OLD if s in f] or "none")
n_new = sum(s in whole for s in NEW)
n_old = sum(s in whole for s in OLD)
print(f"\nSUMMARY new sentences carried: {n_new} of {len(NEW)} | hold-back phrases carried: {n_old} of {len(OLD)}")
print(f"ask_whole is a setting of this runner: {hasattr(rr.RunnerConfig(), 'ask_whole')}")
if n_new and n_old:
    print("FALSIFIED: 1 dispatch of this state carries both orders")
