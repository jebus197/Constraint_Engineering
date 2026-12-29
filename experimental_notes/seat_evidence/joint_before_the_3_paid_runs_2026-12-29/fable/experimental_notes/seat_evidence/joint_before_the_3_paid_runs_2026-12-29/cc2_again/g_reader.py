# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b273565f3a9021b7a4f23299a7b22f5991eb0a3bb455f24b4f6031f1fdc4d1fa
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 447e90bdba303e03fe3de0b90cad802d6bda4c11f15ea22ad92b02f84a60ff0f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question G: answers in forms real reviewers use, read by the run's own reader on the run's own scale."""
import sys, json, contextlib, io; sys.path.insert(0, ".")
from types import SimpleNamespace as NS
from bench import reference_runner_v3 as rr
core = sys.modules["runner_core"]; orch = sys.modules["experiment_11_orchestrator"]
cfg = json.load(open("bench/exp53_configs/53_control_zero_restart_2026-12-27.json")); rr.wire_module_mirrors(NS(**cfg))
T = "```"
CASES = {
 "plain words, no error elsewhere, 1 fault": "I checked every claim. I found no errors in ZZ-01 to ZZ-12. However, ZZ-13 is wrong: 3 beams of 4.5 kg weigh 13.5 kg, and the text says 14.5 kg, so the sum has to be corrected before anybody loads the frame.",
 "plain words, no further findings behind 1 fault": "ZZ-13 is wrong: 3 beams of 4.5 kg weigh 13.5 kg, and the text says 14.5 kg.\n\nNo further findings.",
 "plain words, nothing": "I have checked the claims again with SymPy and have no novel findings to report this round.",
 "converged declared": "DECLARE: CONVERGED\nJustification: every hard assumption was tested.\nEvidence: all sums recomputed.",
 "no critical but a small one in words": "There are no critical errors in the text. ZZ-04 rounds 0.3349 to 0.34, which should be 0.33; that is minor but it is wrong.",
 "bold head and fields": "**ZZ-13 overstates the load**\n\n**SEVERITY:** 0.7 (7-8 high)\n**DESCRIPTION:** 3 x 4.5 kg is 13.5 kg, not 14.5 kg.\n**PROPOSED_FIX:** say 13.5 kg\n",
 "head F001 with dash title": "### F001 — ZZ-13 overstates the load (SEVERITY: 0.7)\n\n**FIND:** 3 x 4.5 kg is 13.5 kg, not 14.5 kg.\n**FIX:** say 13.5 kg\n\n### F002 — ZZ-14 has the wrong unit (SEVERITY: 0.4)\n\n**FIND:** N, not kg.\n",
 "Finding 1 of 2": "## Finding 1 of 2: ZZ-13 overstates the load\nSeverity: high\n3 x 4.5 kg is 13.5 kg.\n\n## Finding 2 of 2: ZZ-14 has the wrong unit\nSeverity: moderate\nN, not kg.\n",
 "table": "| ID | Claim | Severity | Description | Fix |\n|---|---|---|---|---|\n| F001 | ZZ-13 | 0.7 (7-8 high) | 3 x 4.5 kg is 13.5 kg | say 13.5 kg |\n| F002 | ZZ-14 | 0.4 (4-6 moderate) | wrong unit | N |\n",
 "json with a level": json.dumps([{"FINDING_ID": "F001", "SEVERITY": "0.7 (7-8 high)", "FLAW_CLASS": 2, "ABSTRACTION_INDEX": 0.3, "DESCRIPTION": "ZZ-13: 3 x 4.5 kg is 13.5 kg", "PROPOSED_FIX": "say 13.5", "FALSIFIER": "assert 3*4.5 == 14.5"}]),
 "json object with a list": json.dumps({"findings": [{"finding_id": "F001", "severity": "0.4 (4-6 moderate)", "description": "ZZ-13: 3 x 4.5 kg is 13.5 kg", "proposed_fix": "say 13.5"}], "verdicts": []}),
 "json empty": json.dumps({"findings": [], "verdicts": ["CONFIRM C0001"]}),
 "numbered list": "1. ZZ-13 overstates the load. 3 x 4.5 kg is 13.5 kg, not 14.5 kg. Severity: 0.7 (7-8 high)\n2. ZZ-14 has the wrong unit. Severity: 0.4 (4-6 moderate)\n",
 "a retraction in words of the text": "FINDING_ID: F001\nSEVERITY: 0.7 (7-8 high)\nDESCRIPTION: Retracted by 5 mm, the needle no longer touches the plate, so ZZ-13 cannot hold.\nPROPOSED_FIX: say 3 mm\n",
 "withdrawal in the text": "FINDING_ID: F001\nSEVERITY: 0.7 (7-8 high)\nDESCRIPTION: Withdrawal of 5 mL at 1 mL/min takes 5 min, and ZZ-13 says 50 min.\nPROPOSED_FIX: say 5 min\n",
 "withdraw + new fault in 1 entry": "FINDING_ID: F003\nSEVERITY: 0.7 (7-8 high)\nDESCRIPTION: Withdrawing my F001: the sum is right, but the unit is wrong, ZZ-13 gives kg where it must be N.\nPROPOSED_FIX: say N\n",
 "id NONE": "FINDING_ID: NONE\nSEVERITY: 0.1 (1 no effect)\nDESCRIPTION: No novel findings this round.\n",
 "0.1 with quote": "FINDING_ID: F004\nSEVERITY: 0.1 (1 no effect)\nDESCRIPTION: ZZ-20 says that 'no errors were found in 12 trials' where the table lists 11 trials.\nPROPOSED_FIX: say 11\n",
}
only = sys.argv[1:] 
for title, reply in CASES.items():
    if only and not any(o in title for o in only): continue
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        fs = rr.parse_findings("Opus", 1, reply)
        why = orch.verdict_is_substantive(reply)
    print(f"--- {title}: {len(fs)} filed; substantive: {why or 'yes'}")
    for f in fs: print(f"      {f.finding_id} sev={f.severity} fix={f.proposed_fix[:30]!r} test={bool(f.falsifier_code)} desc={f.description[:110]!r}")
    for ln in log.getvalue().splitlines(): print("      log:", ln[:200])
