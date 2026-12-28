# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cf2bb6bffc6c1b98e234f3539b60fb6d9c474fc77cd894e52bb7dc1be22acb4a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable` (fork C_E), question E(a). What the runner's reply parser (`runner_core.parse_findings`)
files from 5 replies: does a remark that names no fault become a finding, and is a fault that is only
mentioned in a remark counted anywhere? Pure function calls; nothing is started.

    python3 -B E_remarks_and_the_parser.py
"""
import os, sys, tempfile, pathlib
os.environ["CDSFL_SHADOW_LOG_DIR"] = tempfile.mkdtemp(prefix="fable_CE_shadow_")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "bench"))
import runner_core as rc

FAULT = ("FINDING_ID: F001\nSEVERITY: 0.9\nFLAW_CLASS: 2\nABSTRACTION_INDEX: 0.5\n"
         "DESCRIPTION: the window is 1 too short, so the last round is never read\n"
         "PROPOSED_FIX: range(n) -> range(n + 1)\n")
STYLE = ("FINDING_ID: F002\nSEVERITY: 0.1\nFLAW_CLASS: 9\nABSTRACTION_INDEX: 0.2\n"
         "DESCRIPTION: the variable name `tmp2` is unclear; a longer name would read better\n"
         "PROPOSED_FIX: rename it\n")
replies = {
    "A  1 fault filed": FAULT,
    "B  1 fault filed, 1 style remark FILED as a LOW finding": FAULT + "\n" + STYLE,
    "C  1 fault filed, the style remark only in prose below it":
        FAULT + "\nEPISTEMIC NOTE: the variable name `tmp2` is unclear; no defect, a remark only.\n",
    "D  no finding filed; a FAULT only mentioned in a remark":
        "NO NEW FINDINGS this round.\n\nRemark: by the way, the divisor in line 40 can be 0 when the list "
        "is empty, which would raise ZeroDivisionError. I did not file it as it is small.\n",
    "E  no finding filed; a style remark only":
        "NO NEW FINDINGS this round.\n\nRemark: the variable name `tmp2` is unclear. No defect.\n",
}
for name, text in replies.items():
    got = rc.parse_findings("Codex", 4, text)
    print(f"{name}: {len(got)} finding(s) filed")
    for f in got:
        print(f"     {getattr(f, 'finding_id', '?')} severity {getattr(f, 'severity', '?')}: "
              f"{(getattr(f, 'description', '') or '')[:88]!r}")
