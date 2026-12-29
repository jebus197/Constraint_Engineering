# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1aee58405b30a02a6a55993751b698e328b94d35aca222d1bb90d3e3db36a0cb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c4589b7d3d2dd9af2785dc4ddf6dd91bc76e6e38dabb8a910d1f9ca23df213d8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B (a): levels as reviewers write them, read on the scale of the 3 runs."""
import sys; sys.path.insert(0, ".")
from bench import ordinal_gate as og
D = "engineering"
print(og._severity(D)); print(og.level_codes(D), og.critical_cut(D)); print(og.severity_field(D, True))
FORMS = ["0.7 (7-8 high)", "0.70", "0.7", ".7", "7", "8", "7/10", "7 / 10", "8/10", "9/10", "10/10", "1.0", "1", "1.0 (9-10 hazardous)", "0.9", "0.95", "9", "10",
 "high", "HIGH", "High (7)", "7-8 high", "7-8", "critical", "CRITICAL", "Critical (0.9)", "medium", "Medium", "moderate", "moderate (0.5)", "low", "minor",
 "0.4 (4-6 moderate)", "0.4", "4", "0.5", "5", "6", "0.6", "0.65", "0.69", "0.3", "3", "2", "0.2 (2-3 minor)", "0.1", "0.1 (1 none)", "none", "None", "N/A", "0", "0.0", "0.00",
 "high - as it stands the rod would break", "not high", "0.4 (moderate), high if the load doubles", "moderate to high", "low/medium", "severity 7 of 10",
 "70%", "70 %", "0,7", "S7", "S=7", "SEV-2", "P1", "major", "severe", "hazardous", "catastrophic", "blocker", "very high", "extremely high", "FMEA 7", "FMEA severity 8 (high)",
 "7.5", "8.5", "6.5", "3.5", "0.75", "0.85", "0.7-0.8", "7–8 (high)", "0.7 – 7-8 high", "**0.7 (7-8 high)**", "`0.7`", "~0.7", "≥0.7", "<0.7", "0.7 (high)", "0.4 (high)", "0.7 (moderate)", "0.9 (7-8 high)"]
for f in FORMS:
    lv = og.read_level(f, D); print(f"{f!r:55} level={lv and lv[0]}  counted={og.counted_severity(f, D)}")
