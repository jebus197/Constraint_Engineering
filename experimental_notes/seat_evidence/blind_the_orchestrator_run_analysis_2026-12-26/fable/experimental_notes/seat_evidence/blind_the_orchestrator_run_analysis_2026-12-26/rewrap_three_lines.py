# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 5e9d3f49b66970bfaf547696a34d115537533f33dd2c9455ae7fa8228ba0c655
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Bring the 3 corrected lines that came out over 120 characters back under it. Each old block must match exactly once."""
import pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
P = REPO / "experimental_notes/The_Orchestrator_Run_Analysis_2026-12-26.md"; t = P.read_text()
EDITS = [
("""from `figures.py` in `experimental_notes/evidence/the_orchestrator_run_2026-12-26/`, which works most of them out from
the run's files and the checks beside it, each interval with 2 tools. Intervals are 95 per cent. 7 independent readers checked the run after its
end, and 1 more tried to refute them: of 94 points 78 stand, and the other 16 are corrected in this text.""",
"""from `figures.py` in `experimental_notes/evidence/the_orchestrator_run_2026-12-26/`, which works most of them out from
the run's files, each interval with 2 tools. Intervals are 95 per cent. 7 independent readers checked the run after
its end, and 1 more tried to refute them: of 94 points 78 stand, and the other 16 are corrected in this text."""),
("""for turns 1 to 7; 1 of them and the refuter call the 8th arguable: the record it accepted holds 2 entries that are no faults.""",
"""for turns 1 to 7; 1 of them and the refuter call the 8th arguable: the accepted record holds 2 entries that are no faults."""),
("""Its repair holds on the 2 cases of this run; a rival exists.""", """Its repair holds on this run's 2 cases; a rival exists."""),
]
for old, new in EDITS:
    if new in t: continue
    assert t.count(old) == 1, old[:70]; t = t.replace(old, new)
P.write_text(t); lines = t.splitlines()
print("lines", len(lines), "| lines over 120:", [(i + 1, len(l)) for i, l in enumerate(lines) if len(l) > 120])
assert len(lines) <= 300
