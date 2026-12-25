# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6f619cdc1a47702324875516a0b6bbf709fd198af404bfd1b103d98863fa9a05
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f1b30fcdc64ccdd9bd5d789c30a0b98d9430c38651fa013cc1d30d1af10bb3a3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Question A: realistic replies read by the REAL reader, bench/runner_core.py:parse_findings."""
import sys, pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
for p in (str(REPO), str(REPO / "bench")):
    sys.path.insert(0, p)
import runner_core as rc
rc._log = lambda *a, **k: None

def show(name, reply, seat="Fable-SIM"):
    found = rc.parse_findings(seat, 1, reply)
    old = rc._falsifiers_by_key_or_position(found, rc._normalise_field_labels(reply))
    print(f"--- {name}")
    out = {}
    for f, o in zip(found, old):
        mark = lambda c: (c.split("MARK_")[1].split()[0] if "MARK_" in (c or "") else ("-" if not c else "?"))
        out[f.finding_id] = (mark(o), mark(f.falsifier_code or ""))
        print(f"   {f.finding_id:22s} sev={getattr(f,'severity',None)!s:6} old={mark(o):6s} new={mark(f.falsifier_code or '')}")
    return out

F = lambda n, sev="CRITICAL": f"FINDING_ID: F00{n}\nSEVERITY: {sev}\nFLAW_CLASS: 1\nDESCRIPTION: defect number {n} in recall of bench/dm/_memory.py line {100+n}\nPROPOSED_FIX: guard number {n}\n"
T = lambda n: f"```python\n# MARK_F00{n}\nfrom bench.dm._memory import ImmuneMemory\nassert False, 'defect {n}'\n```\n"

# 1. All findings first, the tests after them in one appendix under bare labels.
r1 = F(1) + "\n" + F(2) + "\n## Runnable falsifiers\n\nFALSIFIER:\n" + T(1) + "\nFALSIFIER:\n" + T(2)
a1 = show("1 appendix, bare labels", r1)

# 2. The same, each label saying in words whose it is.
r2 = F(1) + "\n" + F(2) + "\n## Runnable falsifiers\n\nFALSIFIER for F001:\n" + T(1) + "\nFALSIFIER for F002:\n" + T(2)
a2 = show("2 appendix, 'FALSIFIER for F001:'", r2)

# 3. F001 non-critical without a test; F002's section has a heading that mentions F001.
r3 = F(1, "LOW") + "\n" + F(2) + "\n### FOLLOW: what the fix for F001 does to this path\nIt does not cover it.\n\nFALSIFIER:\n" + T(2)
a3 = show("3 heading inside F002 that names F001", r3)

# 4. A heading inside the finding that carries a line number or a hash name.
r4 = F(1) + "\n### Evidence (L212, SHA-256 of the entry)\n\nFALSIFIER:\n" + T(1)
a4 = show("4 heading with L212 / SHA-256", r4)

# 5. An id with an addition beside the id itself.
r5 = ("FINDING_ID: F201\nSEVERITY: CRITICAL\nDESCRIPTION: first defect in recall of bench/dm/_memory.py\n\nFALSIFIER:\n" + T(1)
      + "\nFINDING_ID: F201_B\nSEVERITY: CRITICAL\nDESCRIPTION: second defect in store of bench/dm/_memory.py\n\nFALSIFIER: F201_B\n" + T(2))
a5 = show("5 F201 and F201_B", r5)

# 6. Later round: a new finding, then a quoted registry entry before its test.
r6 = (F(1) + "\nThis is the same root cause as the registry entry:\n\n> FINDING: F007 (ChatGPT-SIM) recall ignores decay\n\nFALSIFIER:\n" + T(1))
a6 = show("6 a quoted FINDING line of another reviewer", r6)

# 7. Later round: verdict on a registry entry with a test of its own, then the new finding.
r7 = ("## VERDICTS\n<<<CDSFL_FIELD field=VERDICT id=C0014>>>CHALLENGE<<<CDSFL_FIELD_END>>>\n"
      "<<<CDSFL_FIELD field=VERDICT_EVIDENCE id=C0014>>>\nIt does not reproduce.\nFALSIFIER:\n" + T(9).replace("F009", "C0014")
      + "<<<CDSFL_FIELD_END>>>\n\n## DISCOVERY\n" + F(1) + "\nFALSIFIER:\n" + T(1))
a7 = show("7 verdict test for C0014, then F001", r7)

# 8. New finding F001, then inside it a CORROBORATION envelope naming a registry entry, then the test.
r8 = (F(1) + "\n<<<CDSFL_FIELD field=CORROBORATION id=C0013>>>\nSame mechanism as C0013.\n<<<CDSFL_FIELD_END>>>\n\nFALSIFIER:\n" + T(1))
a8 = show("8 envelope naming C0013 inside F001", r8)

# 9. Two tests under one finding: the first a setup check, the second the real one named by the label.
r9 = (F(1) + "\nFALSIFIER (precondition, must pass):\n```python\n# MARK_PRE\nassert True\n```\n\nFALSIFIER:\n" + T(1))
a9 = show("9 two tests under one finding", r9)
