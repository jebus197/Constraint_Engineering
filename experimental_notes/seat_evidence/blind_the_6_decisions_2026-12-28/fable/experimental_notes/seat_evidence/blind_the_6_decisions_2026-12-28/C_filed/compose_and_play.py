# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bf5e21cd9dd85f8dbb90b185eb4d652089dc17f5c3c0652994bc75892314f531
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`, question C. Composes what a reviewer is told and plays the stop rules.

Run from the repository root:
    python3 experimental_notes/seat_evidence/blind_the_6_decisions_2026-12-28/C_filed/compose_and_play.py
Starts nothing and pays for nothing: it imports the runner and calls pure functions.
"""
from __future__ import annotations

import inspect
import os
import re
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[4]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_C_shadow_"))
sys.path.insert(0, str(ROOT))

import bench.reference_runner_v3 as rr                      # noqa: E402
from bench.dm._round_context import build_consolidation_preamble  # noqa: E402

LEAVE_OUT = re.compile(
    r"quality over quantity|most impactful|strongest area|only \*?material|report only|"
    r"only (?:report|file|raise|flag|surface)|(?:report|file|raise|flag) only|not exhaustive|"
    r"ignore (?:low|minor|small|medium)|new findings are ignored|only then file|only for bugs|"
    r"shift emphasis|to enumerate immaterial|minor observations is not progress|"
    r"not an unbounded enumeration|prioritise high-value|waste compute|"
    r"instead of duplicating|do not propose multiple|stop describing known bugs", re.I)


def scan(name: str, text: str) -> None:
    flat = " ".join(text.split())
    hits = [(m.start(), m.group(0)) for m in LEAVE_OUT.finditer(flat)]
    print(f"\n### {name}: {len(flat)} chars, {len(hits)} sentence(s) to read")
    for at, word in hits:
        print(f"   [{word}] ...{flat[max(0, at - 110):at + 150]}...")


# ---- the system prompt, as main() builds it -------------------------------------------
uni = ROOT / "bench" / "directives" / "universal"
system = (uni / "cdsfl_core_formal.md").read_text(encoding="utf-8") + "\n\n" + \
    (uni / "cdsfl_operational.md").read_text(encoding="utf-8")
scan("SYSTEM PROMPT (cdsfl_core_formal.md + cdsfl_operational.md)", system)
for must in ("Every defect you have seen is filed", "one that is only mentioned in a remark is counted nowhere",
             "What you have already seen is still filed", "nor whether it is filed"):
    print(f"   carries {must!r}: {must in ' '.join(system.split())}")

from bench.cdsfl_registry import composer                  # noqa: E402
minimal = composer._render_universal_minimal()
flat_min = " ".join(minimal.split())
print("\n### REDUCED FORM (_render_universal_minimal), what of section 10 it carries")
for must in ("Every defect you have seen is filed", "one that is only mentioned in a remark is counted nowhere",
             "What you have already seen is still filed", "nor whether it is filed",
             "NOTE FOR ANYONE COMPARING RUNS", "minor observations is not progress"):
    print(f"   {must!r}: {must in flat_min}")

# ---- round 1: the awareness preamble and the task text --------------------------------
src = inspect.getsource(rr)
task = src[src.index("    def _build_prompt(code_payload"):src.index("    base_prompt = _build_prompt(full_code)")]
round1 = rr._STAR_TOPOLOGY_INSTRUCTION + rr._POC_CONTEXT_INSTRUCTION + rr._MACHINE_COMMS_INSTRUCTION + \
    rr._GOOD_ENOUGH_INSTRUCTION
print("\n### _POC_CONTEXT_INSTRUCTION, verbatim\n" + rr._POC_CONTEXT_INSTRUCTION)
print("### _GOOD_ENOUGH_INSTRUCTION, verbatim\n" + rr._GOOD_ENOUGH_INSTRUCTION)
scan("ROUND 1: topology + POC + comms + good-enough", round1)
scan("ROUND 1: source of _build_prompt (the task text)", task)

# ---- a middle round ---------------------------------------------------------------------
reg = SimpleNamespace(entries={
    "C0001": {"status": "OPEN", "description": "an off-by-one in the window", "verdicts": []},
    "C0002": {"status": "CONFIRMED", "description": "a wrong default", "verdicts": [{"verdict": "CONFIRM"}]},
})
focus = rr._build_change_focus_instruction(reg, 5)
print("\n### _build_change_focus_instruction, verbatim\n" + focus)
scan("MIDDLE ROUND: focus redirect", focus)
metrics = src[src.index('                    f"\\n=== PANEL METRICS (Round'):src.index("            # Exp 40 fix 1D.1 / 1D.2 / 1D.4")]
scan("MIDDLE ROUND: source of the PANEL METRICS block", metrics)
star = src[src.index("        star_section = ("):src.index('        combined = f"{feedback_prefix}{focus_prefix}{star_section}"')]
print("\n### MIDDLE ROUND: star_section source\n" + star)

# ---- the last 3 rounds ------------------------------------------------------------------
print("\n### LAST ROUNDS: build_consolidation_preamble(max_rounds=16, consolidation_rounds=3)")
for r in range(11, 16):
    out = build_consolidation_preamble(round_idx=r, max_rounds=16, consolidation_rounds=3)
    print(f"   round_idx={r}: {'(empty)' if not out else out.splitlines()[0]}")
last = build_consolidation_preamble(round_idx=15, max_rounds=16, consolidation_rounds=3)
print(last)
scan("LAST ROUNDS: consolidation preamble", last)

# ---- the closing sweep ------------------------------------------------------------------
try:
    sweep = rr._sweep_prompt({"C0001": {"severity": 0.3, "status": "OPEN", "description": "small"}}, "x.py", "pass\n")
    scan("CLOSING SWEEP: _sweep_prompt", sweep)
except Exception as exc:                                    # noqa: BLE001
    print(f"\n### CLOSING SWEEP: could not compose ({type(exc).__name__}: {exc})")

# ---- text nobody reaches ----------------------------------------------------------------
print("\n### _itc_build_recovery_prompt: call sites in the runner besides its own def:",
      len(re.findall(r"_itc_build_recovery_prompt\(", src)) - 1)

# ---- the stop rules, played -------------------------------------------------------------
print("\n### STATE RULE, played on rr._check_state_convergence with nothing open and gamma 0.9")


class Quiet:
    """A register with nothing open, nothing contested: only the count of new findings varies."""
    entries: dict = {}

    def open_crit_high_count(self): return 0
    def contested_count(self, *a, **k): return 0
    def undemonstrated_subcritical_ids(self): return []


for name, per_round in (("3 new small findings in every round", [3] * 16),
                        ("2 new small findings in every round", [2] * 16),
                        ("3, 3, 3 then 0", [3, 3, 3] + [0] * 13),
                        ("2 and 3 in turn", [2, 3] * 8)):
    for need in (2, 3):
        cfg = rr.RunnerConfig()
        cfg.consecutive_rounds_required = need
        history: list = []
        ended = None
        for i, n in enumerate(per_round):
            ok, why = rr._check_state_convergence(i, Quiet(), n, 0.9, history, cfg, open_ch_history=[0, 0, 0])
            if ok:
                ended = (i, why[:90])
                break
        print(f"   {name}, {need} in a row (max_novel_findings={cfg.max_novel_findings}): "
              + (f"state rule passes at round index {ended[0]}: {ended[1]}" if ended else
                 f"never passes in {len(per_round)} rounds, so the run ends at max_rounds (finite)"))

print("\n### THE LOOP IS BOUNDED:",
      "for round_idx in range(start_round, loop_cap)" in src, "| extension_cap default",
      rr.RunnerConfig().extension_cap, "| max_rounds default", rr.RunnerConfig().max_rounds)

# ---- the halt on findings no instrument read, at ANY severity ----------------------------
print("\n### IRREDUCIBLE QUEUE: rr._irreducible_queue_split on small OPEN findings")
body = inspect.getsource(rr._routing_ladder_never_served)
code = [ln for ln in body.split('"""')[-1].splitlines() if ln.strip() and not ln.strip().startswith("#")]
print("   _routing_ladder_never_served, its code lines:\n      " + "\n      ".join(code[:14]))
shapes = {
    "no instrument trace at all (just filed)": {},
    "ladder had a turn, nothing came back (routing_history non-empty)": {"routing_history": [{"round": 2, "outcome": "NO_READING"}]},
    "ladder had a turn and deferred": {"routing_history": [{"round": 2}], "routing_deferred": True},
    "has falsifier code, not yet run": {"falsifier_code": "assert 1"},
}
for label, extra in shapes.items():
    for n in (2, 3, 6):
        entries = {f"C{i:04d}": dict({"status": "OPEN", "severity": 0.2, "description": "small", "verdicts": []},
                                     **extra) for i in range(n)}
        try:
            split = rr._irreducible_queue_split(entries)
        except Exception as exc:                            # noqa: BLE001
            split = f"{type(exc).__name__}: {exc}"
        bound = rr.RunnerConfig().max_irreducible_queue
        over = isinstance(split, tuple) and sum(split) > bound
        print(f"   {n} small findings, {label}: split={split}, bound={bound}, HALT={over}")
