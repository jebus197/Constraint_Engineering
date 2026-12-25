# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bc12964b64efad7d43c6fc8d6da0a0a14de435382783375a52b688c9017b656b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION A (a), (b): replies as a stand-in under pattern `cdsfl` could write them, read by the
REAL reader (bench/runner_core.py:parse_findings).  old = the reader until 25 December, new = now.
A mark such as F002 under finding F001 means: F001 is judged by the test written for F002."""
import pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import runner_core as rc
rc._log = lambda *a, **k: None

def show(name, reply, seat="Fable-SIM"):
    found = rc.parse_findings(seat, 1, reply)
    old = rc._falsifiers_by_key_or_position(found, rc._normalise_field_labels(reply))
    mark = lambda c: (c.split("MARK_")[1].split()[0] if "MARK_" in (c or "") else ("-" if not c else "?"))
    print(f"--- {name}")
    for f, o in zip(found, old):
        own = f.finding_id.split("_")[-1]
        got = mark(f.falsifier_code or "")
        print(f"   {own}  severity {f.severity}  old={mark(o):5s} new={got:5s} {'WRONG TEST' if got not in ('-', own) else ''}")

F = lambda n, sev="CRITICAL": (f"FINDING_ID: F00{n}\nSEVERITY: {sev}\nFLAW_CLASS: 1\nDESCRIPTION: defect number {n} in "
                               f"recall of bench/dm/_memory.py line {100+n}\nPROPOSED_FIX: guard number {n}\n")
T = lambda n: f"```python\n# MARK_F00{n}\nfrom bench.dm._memory import ImmuneMemory\nassert False, 'defect {n}'\n```\n"

# 1. 3 findings, only the 1st critical; its 1 test stands at the end of the reply under a heading.
show("1 the only test, F001's, in an appendix below F003",
     F(1) + "\n" + F(2, "LOW") + "\n" + F(3, "LOW") + "\n## Runnable falsifier\n\nFALSIFIER:\n" + T(1))
# 2. Layer 3 of the pattern: a global pass over the whole output, with a heading that names an earlier finding.
show("2 a global P-pass heading that names F001, then the test of F002 re-run",
     F(1, "LOW") + "\n" + F(2) + "\n## GLOBAL P-PASS\n### Does F001 survive the fix for F002?\nYes.\n\nFALSIFIER:\n" + T(2))
# 3. FFAFP steps as headings inside each finding; none names an id.
show("3 FFAFP headings inside each finding",
     F(1) + "\n### FIND\nx\n### FOLLOW\ny\n### P-PASS\nz\n\nFALSIFIER:\n" + T(1) + "\n" + F(2) + "\n### FIND\nx\n\nFALSIFIER:\n" + T(2))
# 4. The label says in words whose test it is, tests together at the end.
show("4 'FALSIFIER for F001:' and 'FALSIFIER for F002:' at the end",
     F(1) + "\n" + F(2) + "\n## Runnable falsifiers\n\nFALSIFIER for F001:\n" + T(1) + "\nFALSIFIER for F002:\n" + T(2))
# 5. A registry entry answered in a bold paragraph BETWEEN a finding and its own test.
show("5 '**C0007** — the same root cause.' between F001's fields and F001's test",
     F(1) + "\n**C0007** — the same root cause as this one, corroborated.\n\nFALSIFIER:\n" + T(1))
